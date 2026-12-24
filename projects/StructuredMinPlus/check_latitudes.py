"""Reproducible one-coordinate test using Natural Earth populated places."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
from time import perf_counter

from rank_index import RankIndex
from rank_profile import profile
from rank_direct import direct


def values():
    data = Path(__file__).with_name("latitudes.txt").read_bytes().replace(b"\r\n",b"\n")
    assert sha256(data).hexdigest()=="d316a10e8089b6fc9a88c55b101e1098ea6d50b734452290768854390e277382"
    lat = list(map(int,data.splitlines()))
    assert len(lat)==1251 and len(set(lat))==1242
    assert lat==sorted(lat) and all(-90000000<=x<=90000000 for x in lat)
    return lat


def expected(x,y,k):
    """Completely sort encoded pairs without using the index."""
    m,n = len(x),len(y)
    data = sorted(((abs(xi-yj)*m+i)*n+j)
                  for i,xi in enumerate(x) for j,yj in enumerate(y))
    val,col = divmod(data[k-1],n)
    gap,row = divmod(val,m)
    counts = [0]*m
    for u in data[:k]:
        counts[(u//n)%m] += 1
    return (gap,row,col),tuple(counts)


def lost(x,y):
    total = 0
    prev = None
    for xi in sorted(set(x)):
        seq = sorted(range(len(y)),key=lambda j:(abs(xi-y[j]),j))
        now = set(zip(seq,seq[1:]))
        if prev is not None:
            total += len(prev-now)
        prev = now
    return total


def run(full):
    y = values()
    if not full:
        y = y[::17]
    n = len(y)
    k = (n*n+1)//2
    print("latitude,n,step,centers,gap,i,j,H,Z,A,D,groups,build,select,direct",flush=True)
    for step in (30,1,0):
        t0 = perf_counter()
        unit = step*10**6
        x = [p//unit*unit+unit//2 for p in y] if unit else y
        def key(i,j):
            return abs(x[i]-y[j]),i,j
        A=lost(x,y)
        target=expected(x,y,k)
        (gap,row,col),d = target
        H = sum(min(q,n-q) for q in d)
        Z = profile(n,d)
        t1 = perf_counter()
        h=RankIndex(n,n,key,memo=True)
        st=h.stats
        groups=h.groups
        t2 = perf_counter()
        assert h.select(k)==target
        t3 = perf_counter()
        probes=st["probes"]
        assert h.verify(k,*target)
        assert not h.verify(k,(gap,row,col+0.5),d)
        del h
        t4 = perf_counter()
        direct_stats=Counter()
        assert direct(n,n,k,key,stats=direct_stats)==target
        t5 = perf_counter()
        print("latitude",n,step,len(set(x)),gap,row,col,H,Z,A,st["D"],groups,
              st["build_probes"],probes,direct_stats["probes"],sep=",",flush=True)
        print("wall seconds (reference,build,search,verification,direct)",
              *(round(t-s,3) for t,s in zip((t1,t2,t3,t4,t5),(t0,t1,t2,t3,t4))),flush=True)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    run("--full" in sys.argv)
