"""Tests of the count-only and threshold versions of the lower bound."""
from itertools import combinations_with_replacement as multisets
from time import perf_counter
from random import Random
import sys

from check_profile_lower import probe
from profile_lower import (parameters,incidence,count_base,threshold_base,shift,
                           count_instance,incidence_rows)
from rank_profile import profile


def linear(full):
    start = perf_counter()
    cnt = row = col = thr = 0
    for m in range(1,8 if full else 5):
        for n in range(1,8 if full else 5):
            A,C = threshold_base(m,n)
            probe(A,1)
            assert min(map(min,A))>0
            for c in C:
                B = shift(A,c)
                probe(B,1)
                a = [sum(x<=0 for x in r) for r in B]
                assert sum(a)==(n if c[0]=="row" else 1)
                assert profile(n,a)<=(0 if c[0]=="row" else 1)
                thr += 1
            if m==1:
                continue
            for d in multisets(range(n+1),m):
                k = sum(d)
                if k in (0,m*n):
                    continue
                A,C = count_base(n,d)
                x,a,T = probe(A,k)
                assert sorted(a)==list(d) and len(set(C))==len(C)
                assert len({j for kind,j,v in C if kind=="row"})==m
                assert len({j for kind,j,v in C if kind=="col"})*2>=n-2
                for c in C:
                    B = shift(A,c)
                    y,b,U = probe(B,k)
                    assert a!=b and T!=U
                    if c[0]=="col":
                        assert sum(abs(p-q) for p,q in zip(a,b))==2
                        assert len(U-T)==len(T-U)==1
                        col += 1
                    else:
                        row += 1
                cnt += 1
    print("counts-only multisets",cnt,"row alternatives",row,"column alternatives",col,
          "threshold alternatives",thr,f"{perf_counter()-start:.3f} s",flush=True)


def grid(full):
    start = perf_counter()
    cases = transfers = threshold = 0
    for g in range(1,4 if full else 3):
        for a in range(1,5 if full else 3):
            for b in range(1,5 if full else 3):
                I = g*a*a*b*b
                if I<2:
                    continue
                r = 2*g*a*a*b
                # Leave slack even at small grid sizes. Padding has the
                # prescribed depth cap and can realize either rank tested.
                m,n = 2*r+3,2*g*a*b*b+4
                cap = a*b*b+1
                for rev in (False,True):
                    for k in (m*n//2-1,m*n//2):
                        w = incidence(m,n,k+1,g,a,b,reflect=rev,cap=cap)
                        A = w.matrix
                        x,d,S = probe(A,k)
                        y,e,T = probe(A,k+1)
                        sentinel = max(w.marks,key=lambda t:A[t[0]][t[1]])
                        assert S<T and T-S=={sentinel} and y==A[sentinel[0]][sentinel[1]]
                        assert max(min(c,n-c) for c in d)<=cap
                        alternatives = [p for p in w.marks if p[0]!=sentinel[0]]
                        assert len(alternatives)>=I-b and 2*len(alternatives)>=I
                        cases += 1
                        for p in alternatives:
                            i,j = p
                            assert p in S and w.unit<A[i][j]+w.unit<2*w.unit
                            # Sufficient local conditions on all such changes.
                            for s,t in ((i,j),(i-1,j-1)):
                                if 0<=s<m-1 and 0<=t<n-1:
                                    assert A[s][t]+A[s+1][t+1]+w.unit<A[s][t+1]+A[s+1][t]
                            f = tuple(c-(l==i) for l,c in enumerate(e))
                            assert sum(f)==k and f!=d and max(min(c,n-c) for c in f)<=cap
                            transfers += 1
                            if m*n<=1800 or p==alternatives[0]:
                                B = w.moved(p)
                                z,v,U = probe(B,k)
                                assert y==z and U==T-{p} and v==f
                                assert sum(w1!=w2 for a1,a2 in zip(A,B)
                                           for w1,w2 in zip(a1,a2))==1
                                assert tuple(sum(val<=w.unit for val in line) for line in B)==f
                                threshold += 1
    print("exchange grids",cases,"transfers",transfers,
          "full sorts and threshold checks",threshold,f"{perf_counter()-start:.3f} s",flush=True)


def sizes(full):
    rng = Random(71228)
    tests = 0
    for _ in range(50000 if full else 2000):
        m = rng.randrange(1,10**rng.randrange(1,13))
        n = rng.randrange(1,10**rng.randrange(1,13))
        k = rng.randrange(1,m*n+1)
        q = min(k,m*n-k)
        z = rng.randrange(1,m*q+1) if q else 0
        if n*z<(4*(m+n))**3:
            continue
        g,a,b = parameters(m,n,k,z)
        r,I = 2*g*a*a*b,g*a*a*b*b
        assert g>=2 and I-b>=I//2 and 2*(I-b)>=I
        assert a*b*b+1<=z//(m*m)
        assert 2*r*(a*b*b)<=q and q>=2
        if k*2<=m*n:
            assert k+1<=(m-r)*n
        else:
            assert r*n<k+1 and r*(a*b*b)<m*n-k
        tests += 1
    print("exchange parameter checks",tests,flush=True)


def stream():
    start = perf_counter()
    for m,n,k,cap in ((1024,1024,524288,512),(1536,2048,2100000,615)):
        z = m*m*cap
        g,a,b = parameters(m,n,k,z)
        rows,_,rev = incidence_rows(m,n,k+1,g,a,b,reflect=2*k>m*n,cap=cap)
        count = []
        unit = m*n+1
        byrow = {}
        prev = None
        for i,(row,marks) in enumerate(rows):
            v = sum(x<unit for x in row)
            count.append(v)
            assert min(v,n-v)<=cap
            if marks:
                assert min(v-1,n-(v-1))<=cap and v>=len(marks)
                byrow[i] = len(marks)
            assert all(x%unit==i*n+j+1 for j,x in enumerate(row))
            assert all(x<unit or x>2*unit for x in row)
            if prev:
                assert all(prev[j]+row[j+1]+unit<prev[j+1]+row[j] for j in range(n-1))
            prev = row
        assert sum(count)==k+1 and sum(byrow.values())==g*a*a*b*b
        sent = max(byrow)
        assert byrow[sent]<=b and rev==(2*k>m*n)
        print("exchange stream m,n,k,incidences,alternatives",m,n,k,sum(byrow.values()),
              sum(byrow.values())-byrow[sent],flush=True)
    print(f"exchange streams {perf_counter()-start:.3f} s",flush=True)


def bad():
    tests = [lambda:count_base(2,[2,2]),lambda:count_base(2,[2]),
             lambda:count_base(1,[]),lambda:count_base(2,[0,-1,2]),
             lambda:count_base(2,[0,0]),lambda:threshold_base(0,2),
             lambda:count_instance(5,5,1,4)]
    for f in tests:
        try:
            f()
        except ValueError:
            continue
        raise AssertionError("expected rejection")
    print("malformed or trivial count instances rejected",len(tests),flush=True)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    full = "--full" in sys.argv
    bad()
    sizes(full)
    linear(full)
    grid(full)
    if full:
        stream()
