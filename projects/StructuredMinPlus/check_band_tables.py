"""Reproduce the entry counts for deterministic prescribed row ranks.

The external bit vector records distinct coordinates. It never supplies a
key to an algorithm. Both curves without and with the common-rank choice
run separately with no retained data. Row sorting supplies the answer.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
from time import perf_counter

from rank_bands import row_columns


class Meter:
    def __init__(self, m, n, key):
        self.n, self.key = n,key
        self.bits = bytearray((m*n+7)//8)
        self.requests = 0
        self.distinct = 0

    def __call__(self, i, j):
        self.requests += 1
        pos,mod = divmod(i*self.n+j,8)
        bit = 1 << mod
        if not self.bits[pos] & bit:
            self.bits[pos] |= bit
            self.distinct += 1
        return self.key(i,j)


def quadratic(i,j):
    t = j-i
    return 4*t*t+t


def reversal(n):
    def key(i,j):
        return j if i < n//2 else n-1-j
    return key


def latitudes(full):
    data = Path(__file__).with_name("latitudes.txt").read_bytes().replace(b"\r\n",b"\n")
    assert sha256(data).hexdigest() == "d316a10e8089b6fc9a88c55b101e1098ea6d50b734452290768854390e277382"
    lat = list(map(int,data.splitlines()))
    return lat if full else lat[::13]


def compare(n, key, label, sequence):
    t = perf_counter()
    q = [(n+1)//2]*n
    if sequence == "vary":
        q = [1 + (131*i % n) for i in range(n)]
    goal = [sorted(range(n),key=lambda j:key(i,j))[rank-1] for i,rank in enumerate(q)]
    print("sort",label,n,sequence,f"{perf_counter()-t:.3f}",flush=True)
    for mode in (("uniform","general") if sequence == "median" else ("general",)):
        measure = Meter(n,n,key)
        st = Counter()
        t = perf_counter()
        ans = row_columns(n,n,measure,range(n),q,st=st,_uniform=(mode == "uniform"))
        elapsed = perf_counter()-t
        assert ans == goal
        assert sum(b.bit_count() for b in measure.bits)==measure.distinct
        print("band",label,n,sequence,mode,st["min_b"],st["max_b"],st["bands"],
              st["repairs"],st["exchanges"],st["epochs"],st["chunks"],
              st["thresholds"],st["max_same_row"],measure.requests,
              measure.distinct,n*n,sep=",",flush=True)
        print("instrumented seconds",f"{elapsed:.3f}",flush=True)


def run(full):
    print("band,label,n,requests,schedule,min_b,max_b,bands,repairs,exchanges,epochs,"
          "chunks,thresholds,max_in_row,accesses,distinct,cells",flush=True)
    for n in ([128,512,2048,8192] if full else [64,128,256]):
        compare(n,quadratic,"quadratic","median")
        compare(n,reversal(n),"flip","median")
        if n <= 2048:
            compare(n,quadratic,"quadratic","vary")
    lat = latitudes(full)
    n = len(lat)
    for w in (30,1,0):
        u = w*1000000
        rows = [y//u*u+u//2 for y in lat] if w else lat
        def gap(i,j):
            return (abs(rows[i]-lat[j]),j)
        compare(n,gap,"latitude"+str(w),"median")


if __name__ == "__main__":
    run("--full" in sys.argv)
