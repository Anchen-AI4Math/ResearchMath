"""Paired experiments on known cuts. Report counts, not oracle wall times."""
from collections import Counter
from math import isqrt
from random import Random
import sys
from time import perf_counter

from check_rank_direct import generated,brute
from check_rank_profile import ordered
from rank_profile import global_order_statistic,profile
from rank_aligned import aligned,aligned_direct
from rank_direct import direct


def curves(n):
    return [("separated",[0]*(n//2)),("one",[1]*(n//2)),
            ("spread",[isqrt(n)]*(n//2)),
            ("concentrated",[n//2]*isqrt(n)+[0]*(n//2-isqrt(n))),
            ("balanced",[n//2]*(n//2)),
            ("decaying",[max(1,n//(2*i*i)) for i in range(1,n//2+1)])]


def rank_trials(full):
    print("family,n,H,Z,D,calls_old,calls_new,ranks_old,ranks_new,"
          "groups_new,common_new,passes_new,attempts_new,price_max,price_sum",flush=True)
    for n in ([16,32,64,128,256,512,1024] if full else [16,32]):
        for name,v in curves(n):
            d = tuple(v+[n-q for q in reversed(v)])
            def cb(rows,qs,rev):
                return [((n-q if rev else q-1)-d[i],i)
                        for i,q in zip(rows,qs,strict=True)]
            old,new = Counter(),Counter()
            goal = (-1,n-1),d
            assert aligned(n,n,sum(d),cb,stats=new)==goal
            assert global_order_statistic(n,n,sum(d),cb,return_counts=True,stats=old)==goal
            print(name,n,2*sum(v),profile(n,d),len(set(d)),old["calls"],new["calls"],
                  old["accesses"],new["requests"],new["groups"],new["common"],
                  new["passes"],new["attempts"],new["peak_price"],new["total_price"],
                  sep=",",flush=True)


def shuffled(full):
    rng = Random(24122026)
    rows = []
    for t in range(220 if full else 15):
        m,n = rng.randint(1,16),rng.randint(1,37)
        perm = list(range(m*n))
        rng.shuffle(perm)
        k = rng.randint(1,m*n)
        rowsorted = tuple(tuple(sorted(perm[i*n:(i+1)*n])) for i in range(m))
        goal = k-1,tuple(sum(v<k for v in r) for r in rowsorted)
        cb = ordered(rowsorted)
        init = 0 if t%2 else None
        old,new = Counter(),Counter()
        assert aligned(m,n,k,cb,stats=new,_initial=init)==goal
        assert global_order_statistic(m,n,k,cb,return_counts=True,stats=old,_initial=init)==goal
        rows.append((old["calls"],new["calls"],old["accesses"],new["requests"]))
    print("shuffled,cases,calls_old,calls_new,ranks_old,ranks_new,fewer,equal,more")
    print("shuffled",len(rows),*map(sum,zip(*rows)),sum(a>b for a,b,c,d in rows),
          sum(a==b for a,b,c,d in rows),sum(a<b for a,b,c,d in rows),sep=",",flush=True)


def repeated(full):
    print("repeat,n,D,H,Z,peak_price,total_price,groups,common,general,"
          "batches,passes,aborts,attempts",flush=True)
    for n in ([128,256,512,1024,2048,4096] if full else [64,128]):
        for D in sorted({1,2,4,8,16,n//4}):
            # A square TM instance with D deep ranks on the low side.
            d = tuple(n//4+1+((i*131)%D)*(n//4)//D for i in range(n))
            def cb(rows,qs,rev):
                return [((n-q if rev else q-1)-d[i],i)
                        for i,q in zip(rows,qs,strict=True)]
            assert len(set(d))==D
            s = Counter()
            assert aligned(n,n,sum(d),cb,stats=s)==((-1,n-1),d)
            print("repeat",n,D,sum(d),profile(n,d),s["peak_price"],s["total_price"],
                  s["groups"],s["common"],s["general"],s["calls"],s["passes"],s["budget"],
                  s["attempts"],sep=",",flush=True)


def raw(full):
    print("direct,n,h,old_probes,new_probes,old_requests,new_requests,guesses,unresolved",flush=True)
    for n in ([32,64,128,256,512,1024,2048,4096] if full else [16,32,64]):
        for h in (0,1,4,n//2):
            if h==n//2 and n>512:
                continue
            d = (h,)*(n//2)+(n-h,)*(n//2)
            key = generated(n,d)
            goal = ((0,n-1),d)
            old,new = Counter(),Counter()
            x = direct(n,n,sum(d),key,stats=old,compact=True)
            y = aligned_direct(n,n,sum(d),key,stats=new,compact=True)
            assert x==y and x[:2]==goal
            if n<=128:
                assert brute(n,n,key,sum(d))==x
            for i,seq in enumerate(y[2]):
                assert len(seq)==len(set(seq))==h
                assert all(0<=j<n and (key(i,j)<=x[0])==(d[i]*2<=n) for j in seq)
            print("direct",n,h,old["probes"],new["probes"],old["requests"],new["requests"],
                  new["attempts"],new["unresolved"],sep=",",flush=True)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    start = perf_counter()
    full = "--full" in sys.argv
    shuffled(full)
    rank_trials(full)
    repeated(full)
    raw(full)
    print(f"paired comparisons {perf_counter()-start:.3f} s",flush=True)
