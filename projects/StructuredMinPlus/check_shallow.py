"""Direct tests of the optional shallow certificate and fallback."""
from collections import Counter
from itertools import product
from random import Random
import sys
from time import perf_counter

from check_band_tables import Meter
from check_global_entries import curves
from check_rank_direct import generated
from check_rank_short import paths
from check_deterministic import Opaque
from rank_shallow import _try, shallow


def exhaustive(full):
    start = perf_counter()
    s = Counter()
    for m,n in ([(1,8),(2,9),(3,7),(4,6),(5,5)] if full else [(2,5),(3,4)]):
        for d in product(range(n+1),repeat=m):
            k = sum(d)
            if not k:
                continue
            key = generated(n,d)
            goal = (0,max(i for i in range(m) if d[i])),d
            for h in range(1,n+1):
                ans = _try(m,n,k,key,s,h)
                s["tested"] += 1
                if max(min(a,n-a) for a in d)<h or 2*h>=n:
                    assert ans==goal
                    s["promised"] += 1
                if ans is not None:
                    assert ans==goal
    assert s["split_block"] and s["inside_gap"] and s["solved"]
    print("candidate depths",dict(s),f"{perf_counter()-start:.3f} s",flush=True)


def mixed(full):
    start = perf_counter()
    rng = Random(177123)
    st = Counter()
    for r in range(180 if full else 8):
        m,n = rng.randint(2,10),rng.randint(5,49)
        perm = paths(m,n,rng)
        shifts = rng.choices(range(-n,n),k=m)
        A = [[(v+shifts[i],i,j) for j,v in enumerate(row)] for i,row in enumerate(perm)]
        k = rng.randint(1,m*n)
        def read(i,j):
            return Opaque(A[i][j])
        target = sorted(v for row in A for v in row)[k-1]
        d = tuple(sum(v <= target for v in row) for row in A)
        value,counts = shallow(m,n,k,read,stats=st)
        assert value.x==target and counts==d
        st["tested"] += 1
    if full:
        assert st["fallback"] and st["solved"]
    print("fallback trials",dict(st),f"{perf_counter()-start:.3f} s",flush=True)


def large(full):
    print("early,label,n,depth,success,calls,cells",flush=True)
    for n in ([64,256,512,1024,4096] if full else [16,32]):
        for label,d in curves(n):
            k = n*n//2
            key = generated(n,d)
            meter = Meter(n,n,key)
            st = Counter()
            goal = (0,n-1),d
            start = perf_counter()
            if label in ("extreme","one"):
                assert shallow(n,n,k,meter,stats=st)==goal and not st["fallback"]
            else:
                result = _try(n,n,k,meter,st,2)
                assert result is None or result==goal
            print("early",label,n,2,st["solved"],meter.requests,meter.distinct,
                  sep=",",flush=True)
            print("instrumented seconds",f"{perf_counter()-start:.3f}",flush=True)


if __name__ == "__main__":
    full = "--full" in sys.argv
    exhaustive(full)
    mixed(full)
    large(full)
