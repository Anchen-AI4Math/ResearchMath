"""Measure complete global searches, with fresh probes and no row oracle."""
from collections import Counter
from math import isqrt
from time import perf_counter
import sys
from check_band_tables import Meter
from check_rank_direct import generated, brute
from rank_bands import deterministic, verify
from rank_profile import profile


def curves(n):
    for name,a in (("extreme",[0]*(n//2)),("one",[1]*(n//2)),
                   ("spread",[isqrt(n)]*(n//2)),
                   ("concentrated",[n//2]*isqrt(n)+[0]*(n//2-isqrt(n))),
                   ("balanced",[n//2]*(n//2))):
        yield name,tuple(a+[n-t for t in reversed(a)])


def main(full):
    print("global,label,n,H,Z,attempts,calls,outer_ranks,peak,inner_repairs,evaluations,cells",flush=True)
    for n in ([64,256,512,1024] if full else [16,32]):
        for label,d in curves(n):
            k = n*n//2
            key = generated(n,d)
            goal = (0,n-1),d
            assert sum(d)==k
            if n<=256:
                assert brute(n,n,key,k)[:2]==goal
            else:
                # Independent full pass. Check the inclusive counts and equality.
                assert all(sum(key(i,j)<=goal[0] for j in range(n))==d[i] for i in range(n))
                assert any(key(n-1,j)==goal[0] for j in range(n))
            st,outer = Counter(),Counter()
            entry = Meter(n,n,key)
            t = perf_counter()
            assert deterministic(n,n,k,entry,st=st,outer=outer) == goal
            elapsed = perf_counter()-t
            assert sum(b.bit_count() for b in entry.bits) == entry.distinct
            print("global",label,n,sum(min(v,n-v) for v in d),profile(n,d),
                  outer["attempts"],outer["calls"],outer["requests"],outer["peak_price"],
                  st["repairs"],entry.requests,entry.distinct,sep=",",flush=True)
            print("instrumented seconds",f"{elapsed:.3f}",flush=True)
            if n<=256:
                assert verify(n,n,k,key,*goal)
                assert not verify(n,n,k,key,(0,n),d)


if __name__=="__main__":
    main("--full" in sys.argv)
