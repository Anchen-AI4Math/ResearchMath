"""Independent checks of the integer matrices used in the access lower bound."""
from itertools import combinations_with_replacement as multisets
from random import Random
from time import perf_counter
import sys

from profile_lower import parameters, incidence, base, shift, cube_root, split_rows, incidence_rows
from rank_profile import profile, global_order_statistic


def probe(table,k):
    """Use adjacent rectangular inequalities, which telescope to all pairs."""
    rows = len(table)
    n = len(table[0])
    assert all(len(row)==n for row in table)
    assert all(a[j]+b[j+1] < a[j+1]+b[j] for a,b in zip(table,table[1:])
               for j in range(n-1))
    S = sorted(x for row in table for x in row)
    assert len(set(S)) == rows*n
    x = S[k-1]
    taken = frozenset((i,j) for i,row in enumerate(table)
                      for j,v in enumerate(row) if v<=x)
    d = tuple(sum(v<=x for v in row) for row in table)
    assert sum(d) == k
    return x,d,taken


def check_base(full):
    start = perf_counter()
    cases = moved = 0
    limit = 7 if full else 4
    for m in range(1,limit+1):
        for n in range(1,limit+1):
            for d in multisets(range(n+1),m):
                if not sum(d):
                    continue
                A,choices = base(n,d)
                x,a,_ = probe(A,sum(d))
                assert sorted(a) == list(d)
                assert {i for s,i,v in choices if s=="row"} == set(range(m))
                assert {i for s,i,v in choices if s=="col"} == set(range(n))
                for q in choices:
                    B = shift(A,q)
                    y,b,_ = probe(B,sum(d))
                    assert x!=y and sorted(b) == list(d)
                    assert profile(n,b) == profile(n,a)
                    assert all((e!=f)==((i if q[0]=="row" else j)==q[1])
                               for i,(v,w) in enumerate(zip(A,B))
                               for j,(e,f) in enumerate(zip(v,w)))
                    moved += 1
                cases += 1
    print(f"base {cases} profiles {moved} alternatives {perf_counter()-start:.3f} s",flush=True)


def check_grid(full):
    start = perf_counter()
    cases = moved = changes = ranks = maxbits = 0
    for g in range(1,5 if full else 3):
        for a in range(1,5 if full else 3):
            for b in range(1,5 if full else 3):
                r,c = 2*g*a*a*b,g*a*b*b
                m,n = 2*r+3,c+3
                # Independent formula via pair counts on one small grid.
                counts = [sum(s*x+t<=y for s in range(1,b+1) for t in range(1,a*b+1))
                          for x in range(1,a+1) for y in range(1,2*a*b+1)]
                K = g*sum(counts)
                marks = g*a*a*b*b
                for rev in [False,True]:
                    hsel = r*n-K+marks if rev else K
                    for k in sorted({hsel,hsel+1,hsel+(m-r)*n,m*n//2}):
                        if k<hsel or k>hsel+(m-r)*n:
                            continue
                        w = incidence(m,n,k,g,a,b,reflect=rev)
                        A = w.matrix
                        maxbits = max(maxbits,max(abs(v).bit_length() for row in A for v in row))
                        x,d,S = probe(A,k)
                        assert w.hard_selected == hsel and 0<x<w.unit
                        assert set(w.marks) == {(i,j) for i,row in enumerate(A)
                                                for j,v in enumerate(row) if 0<v<w.unit}
                        assert len(w.marks) == marks
                        assert sum(min(t,n-t) for t in d) <= r*(a*b*b)+n//2
                        if k==m*n//2:
                            sorted_rows = tuple(sorted(row) for row in A)
                            def read(rows,qs,rev):
                                return [sorted_rows[i][-q if rev else q-1]
                                        for i,q in zip(rows,qs,strict=True)]
                            ans = global_order_statistic(m,n,k,read,
                                                         return_counts=True)
                            assert ans == (x,d)
                            ranks += 1
                        cases += 1
                        # Recompute whole matrices on small instances. Exercise
                        # all positions on large ones via local strict slack and
                        # the unchanged extremes of the two parts of the order.
                        u = min((A[i][j] for i in range(m) for j in range(n)
                                 if (i,j) not in S),default=3*w.unit)
                        for i,j in w.marks:
                            assert x<A[i][j]+w.unit<u
                            for s,t in [(i,j),(i-1,j-1)]:
                                if 0<=s<m-1 and 0<=t<n-1:
                                    assert A[s][t]+A[s+1][t+1]+w.unit<A[s][t+1]+A[s+1][t]
                            changes += 1
                            if m*n <= 1800 or (i,j) == w.marks[0]:
                                B = w.moved((i,j))
                                y,e,T = probe(B,k)
                                assert y!=x and e==d and T==S and y==B[i][j]
                                assert sum(p!=q for row,v in zip(A,B)
                                           for p,q in zip(row,v)) == 1
                                assert sum(v<=w.unit for row in B for v in row) == k-1
                                moved += 1
    print(f"grid {cases} matrices {changes} local changes {moved} full rechecks",
          f"{ranks} search runs {maxbits} bits max {perf_counter()-start:.3f} s",flush=True)


def check_sizes(full):
    rng = Random(671101)
    start = perf_counter()
    tried = good = 0
    for i in range(100000 if full else 2000):
        a = rng.randrange(1,10**10)
        assert cube_root(a**3-1)==a-1 and cube_root(a**3)==a
        n = rng.randrange(1,10**rng.randrange(1,14))
        m = rng.randrange(1,10**rng.randrange(1,14))
        k = rng.randrange(1,m*n+1)
        q = min(k,m*n-k)
        if not q:
            continue
        z = rng.randrange(1,m*q+1)
        tried += 1
        if n*z < (4*(m+n))**3:
            continue
        g,a,b = parameters(m,n,k,z)
        cells = g*a*a*b*b
        r,c = 2*g*a*a*b,g*a*b*b
        assert min(g,a,b)>0 and 4*r<=m and 8*c<=n
        assert 32*m*r*(a*b*b)<=z and m*(r*(a*b*b)+n//2)<=z
        assert 8*m*m*(a*b*b)<=z and (m-r+1)*(z//(m*m))>=n
        assert 2*(256*cells)**3>=n*z
        assert r*(a*b*b)<=q and 2*(m-r)*n>=m*n
        good += 1
    assert good>0
    print(f"integer dimensions {tried} draws {good} in large regime",
          f"{perf_counter()-start:.3f} s",flush=True)


def reject():
    invalid = [lambda: base(1,[0]),lambda: base(1,[2]),lambda: cube_root(-1),
               lambda: incidence(3,4,3,2,2,2),lambda: incidence(5,5,1,1,1,2),
               lambda: parameters(3,3,1,9),lambda: parameters(3,3,1,0),
               lambda: incidence(7,7,5,1,1,1).moved((-1,0))]
    for f in invalid:
        try:
            f()
        except ValueError:
            continue
        raise AssertionError("bad certificate was accepted")
    print("malformed data rejected",len(invalid))


def quotas(full):
    hit = miss = 0
    for p in range(1,13 if full else 5):
        for n in range(1,22 if full else 10):
            for e in range(n//2+1):
                allowed = {i for i in range(n+1) if min(i,n-i)<=e}
                possible = {0}
                for _ in range(p):
                    possible = {q+i for q in possible for i in allowed}
                for k in range(p*n+1):
                    try:
                        d = split_rows(p,n,k,e)
                    except ValueError:
                        assert k not in possible
                        miss += 1
                    else:
                        assert k in possible and len(d)==p and sum(d)==k and set(d)<=allowed
                        hit += 1
    print("padding vectors constructed",hit,"infeasible rejected",miss,flush=True)


def large():
    t = perf_counter()
    print("m,n,k,z,groups,a,b,marks,Z,max_depth,max_bits",flush=True)
    for m,n,k,z in [(1024,1024,524288,536870912),
                    (1536,1536,1000000,1536**2*540),
                    (1536,2048,2100000,1536**2*615),
                    (2048,2048,2800000,2048**2*512)]:
        assert (4*(m+n))**3 <= n*z and z<=m*min(k,m*n-k)
        g,a,b = parameters(m,n,k,z)
        unit = m*n+1
        rows,_,rev = incidence_rows(m,n,k,g,a,b,cap=z//(m*m))
        d,marks,bits,prev = [],0,0,None
        for i,(line,cells) in enumerate(rows):
            assert len(line) == n
            assert all(x%unit == i*n+j+1 for j,x in enumerate(line))
            assert all(v<unit or v>2*unit for v in line)
            assert {(i,j) for j,x in enumerate(line) if 0<x<unit} == set(cells)
            d.append(sum(x<unit for x in line))
            if prev:
                # A slack of more than one unit survives any single change.
                assert all(prev[j]+line[j+1]+unit<prev[j+1]+line[j] for j in range(n-1))
            prev = line
            bits = max(bits,max(abs(x).bit_length() for x in line))
            marks += len(cells)
        assert len(d)==m and sum(d)==k and rev==(k*2>m*n)
        assert marks==g*a*a*b*b and profile(n,d)<=z
        depth = max(min(x,n-x) for x in d)
        assert m*m*depth<=z
        print(m,n,k,z,g,a,b,marks,profile(n,d),depth,bits,sep=",",flush=True)
    print(f"streamed integer instances {perf_counter()-t:.3f} s",flush=True)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    full = "--full" in sys.argv
    reject()
    check_sizes(full)
    quotas(full)
    check_base(full)
    check_grid(full)
    if full:
        large()
