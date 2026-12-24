"""Check the rank and threshold lower bounds under a ceiling on depths."""
from itertools import product
from random import Random
from time import perf_counter
import sys

from profile_lower import parameters, incidence, incidence_rows
from rank_adaptive import AdaptiveRows


def width(depths):
    return max((r*r*z for r,z in enumerate(sorted(depths,reverse=True),1)), default=0)


def check(A):
    n = len(A[0])
    assert len({v for r in A for v in r})==n*len(A)
    assert all(a[j]+b[j+1]<a[j+1]+b[j] for a,b in zip(A,A[1:]) for j in range(n-1))


def small(full):
    tested = marks = 0
    t = perf_counter()
    for n in range(1,32 if full else 6):
        for m in range(1,17 if full else 5):
            U = m*n+1
            A = [[2*(i+1)*(n+1-j)*U+i*n+j+1 for j in range(n)] for i in range(m)]
            check(A)
            assert min(map(min,A))>0
            for u in range(m+n):
                B = [list(row) for row in A]
                if u<m:
                    B[u] = [v-2*(m+1)*(n+2)*U for v in B[u]]
                else:
                    j = u-m
                    for r in B:
                        r[j] -= (2*(n+1-j)+1)*U
                check(B)
                d = [sum(v<=0 for v in row) for row in B]
                assert (d[u]==n and sum(d)==n) if u<m else (d[0]==1 and sum(d)==1)
                assert sum(a!=b for aa,bb in zip(A,B) for a,b in zip(aa,bb))==(n if u<m else m)
                assert min(map(min,B))<0
                assert width([min(c,n-c)+1 for c in d])<=max(m*m,2)
                marks += 1
            tested += 1
    print("linear families",tested,marks,f"{perf_counter()-t:.3f} s",flush=True)


def large_parameters(full):
    rng = Random(231221)
    good = 0
    runs = 100000 if full else 500
    for z in range(runs):
        m = rng.randint(1,10**rng.randint(2,14))
        n = rng.randint(1,10**rng.randint(2,14))
        w = rng.randint(m*m,m*m*(n//2+1))
        t = w//2
        k = m*n//2
        if n == 1:
            assert n*t < (4*(m+n))**3
            continue
        assert 0<=t<=m*k
        if n*t < (4*(m+n))**3:
            continue
        a,b,c = parameters(m,n,k,t)
        v = t//(m*m)
        assert t >= 64*m*m and t*3 >= w
        assert 0 < v and m*m*(v+2)<=w
        assert 1<=a and 1<=b and 1<=c and b*c*c<=v
        I = a*b*b*c*c
        assert 6*(256*I)**3>=n*w
        good += 1
    assert good
    print("depth arithmetic",runs,good,flush=True)


def local(full):
    start = perf_counter()
    cases = altered = rerun = 0
    for g,a,b in product(range(1,5 if full else 3),repeat=3):
        m,n = 4*g*a*a*b+3,g*a*b*b+3
        k = m*n//2
        W = incidence(m,n,k,g,a,b)
        A = W.matrix
        check(A)
        unit = W.unit
        d = [sum(v<=unit for v in row) for row in A]
        assert sum(d)==k
        q = [max(1,r) for r in d]
        ranks = [sorted(row)[j-1] for row,j in zip(A,q)]
        caps = max(min(c,n-c) for c in d)
        assert width([min(j,n+1-j) for j in q]) <= m*m*(caps+1)
        if n*m<=3000:
            ranks_off = AdaptiveRows(m,n,lambda i,j:A[i][j])
            for i,p in enumerate(q):
                assert A[i][ranks_off.select(i,p)]==ranks[i]
                assert ranks_off.count(i,unit)==d[i]
            rerun += 1
        for i,j in W.marks:
            assert d[i] >= 1
            row = W.moved((i,j))[i]
            assert sorted(row)[q[i]-1] == row[j] > ranks[i]
            assert sum(v<=unit for v in row)==d[i]-1
            assert min(d[i]-1,n-(d[i]-1))+1<=caps+2
            altered += 1
        cases += 1
    print("row alternatives",cases,altered,rerun,f"{perf_counter()-start:.3f} s",flush=True)


def stream():
    # Check the prescribed asymptotic parameters without storing n^2
    # multiword integers. Test all alternative rows by inequalities.
    start = perf_counter()
    for m,n,w in [(2048,2048,2048**2*1024),(1920,2304,1920**2*1152)]:
        t,k = w//2,m*n//2
        assert n*t >= (4*(m+n))**3
        g,a,b = parameters(m,n,k,t)
        v,unit = t//(m*m),m*n+1
        rows,_,_ = incidence_rows(m,n,k,g,a,b,cap=v)
        d = []
        marks = 0
        for index,(row,cells) in enumerate(rows):
            count = sum(y<=unit for y in row)
            assert min(count,n-count)<=v
            d.append(count)
            if not cells:
                continue
            low = max(y for y in row if y<=unit)
            high = min((y for y in row if y>unit),default=3*unit)
            assert all(i==index and 0 < row[j] <= low < row[j]+unit < high for i,j in cells)
            assert 1+min(count-1,n-count+1)<=v+2
            marks += len(cells)
        wp = width([min(max(1,c),n+1-max(1,c)) for c in d])
        wt = width([min(c,n-c)+1 for c in d])
        assert wp<=w and wt<=w and sum(d)==k and marks==g*a*a*b*b
        assert m*m*(v+2)<=w
        print("large row ceiling",m,n,w,wp,wt,marks,f"{perf_counter()-start:.3f} s",flush=True)


if __name__=="__main__":
    full = "--full" in sys.argv
    small(full)
    large_parameters(full)
    local(full)
    if full:
        stream()
