"""Independent audit of bucket repairs, epochs and prescribed ranks."""
from collections import Counter
from itertools import permutations
from math import isqrt
from random import Random
from time import perf_counter
import sys

from check_rank_short import orders, paths
from rank_bands import row_columns, _shape, _size, batch_oracle


class Audit:
    """Read columns directly and verify the proof after every repair."""
    def __init__(self):
        self.st = Counter()

    @staticmethod
    def weights(sw):
        floor, cap = sw.L-sw.b, sw.n-sw.R+sw.b+1
        return [min(cap,max(floor,r)) for r in range(1,sw.n+1)]

    def potential(self,sw):
        return self.optimum - sum((u+1)*sum(self.g[self.pos[x]] for x in c.members())
                                  for u,c in enumerate(sw.buckets))

    def order(self, sw, i):
        self.seq = sorted(range(sw.n),key=lambda j:sw.key(i,j))
        self.pos = [0]*sw.n
        for r,c in enumerate(self.seq):
            self.pos[c] = r

    def checked_state(self,sw,i):
        seen,ext = set(),[]
        for c in sw.buckets:
            cols = list(c.members())
            assert len(cols) == len(c) == len(set(cols))
            assert not seen.intersection(cols)
            seen.update(cols)
            p = [self.pos[x] for x in cols]
            lo,hi = min(p),max(p)
            assert c.low(i) == self.seq[lo] and c.high(i) == self.seq[hi]
            ext.append((lo,hi))
        assert len(seen) == sw.n
        return ext

    def __call__(self, event, sw, *args):
        t = self.st
        t[event] += 1
        if event == "start":
            self.order(sw,args[0])
            self.g = self.weights(sw)
            buckets = [j+1 for j,c in enumerate(sw.buckets) for _ in c.members()]
            self.optimum = sum(a*b for a,b in zip(buckets,self.g,strict=True))
            assert self.potential(sw) == 0
            self.last = 0
        elif event == "row":
            i, = args
            prev = self.seq
            self.order(sw,i)
            # Interpolate between the observed orders by adjacent swaps.
            # Each swap moves the column with larger id upward.
            old = list(prev)
            cost = 0
            for l,x in enumerate(self.seq):
                k = old.index(x,l)
                while k > l:
                    assert old[k-1] < x
                    cost += self.g[k]-self.g[k-1]
                    old[k],old[k-1] = old[k-1],old[k]
                    k -= 1
            assert old == self.seq
            change = self.potential(sw)-self.last
            assert abs(change) <= (len(sw.buckets)-1)*cost
            t["visible_swaps"] += cost
        elif event == "before":
            i,(l,r,x,z) = args
            bounds = self.checked_state(sw,i)
            bad = [(v-u,u,v) for u,(_,p) in enumerate(bounds)
                   for v,(q,_) in enumerate(bounds) if v-u >= 2 and p > q]
            assert (r-l,l,r) in bad and max(bad)[0] == r-l
            assert self.pos[x]+1 >= sw.L and self.pos[z]+1 <= sw.n-sw.R+1
            assert self.g[self.pos[x]] > self.g[self.pos[z]]
            t["distance_"+str(r-l)] += 1
            self.prior = self.potential(sw)
            mids = [self.pos[c]+1 for c in sw.buckets[l+1].members()]
            assert len(mids) == sw.b
            if min(mids) < sw.L-sw.b:
                t["left_clip"] += 1
            if max(mids) > sw.n-sw.R+sw.b+1:
                t["right_clip"] += 1
            if self.pos[x]-self.pos[z] == 1:
                t["adjacent_extremes"] += 1
        elif event == "after":
            self.checked_state(sw,args[0])
            pot = self.potential(sw)
            drop = self.prior-pot
            assert pot >= 0 and drop >= sw.b
            t["drop"] += drop
            t["minimum"] += int(drop == sw.b)
            t["charged"] += sw.b
        elif event == "stable":
            i,q = args
            bounds = self.checked_state(sw,i)
            for j,(_,p) in enumerate(bounds):
                assert all(p < low for low,_ in bounds[j+2:])
            if sw.L:
                assert bounds[0][1] < sw.a
            if sw.R:
                assert bounds[-1][0] >= sw.a+sw.b
            assert any(self.seq[q-1] in c.members() for c in sw.buckets[sw.first:sw.stop])
            self.last = self.potential(sw)
        elif event == "flush":
            cols,offset = args
            assert len(cols) <= 5*sw.b and sorted(set(cols)) == cols
            missing = set(range(sw.n))-set(cols)
            for i,q,index in sw.sleeping:
                seq = sorted(range(sw.n),key=lambda j:sw.key(i,j))
                before = set(seq[:sw.a])
                after = set(seq[sw.a+sw.b:])
                assert missing <= before | after
                assert len(missing & before) == offset
                assert sorted(cols,key=lambda j:sw.key(i,j))[q-offset-1] == seq[q-1]
                t["offset_tests"] += 1
        else:
            raise ValueError(event)


def sizing(full):
    t = perf_counter()
    cases = 0
    for n in range(1,66 if full else 14):
        probes = {n,1,2*n, n*n, n**3, max(1,n//3),max(1,isqrt(n))}
        for p in probes:
            for h in range(1,n+1):
                for common in (True,False):
                    b = _size(n,p,h,common)
                    assert 1 <= b <= h
                    r,s,d = ((n**6*h*h,p**6,5) if common else ((n*h)**2,p*p,3))
                    assert (b-1)**d*s < r and (b == h or b**d*s >= r)
                    cases += 1
        for b in range(1,n+1):
            for a in range(0,n,b):
                L,R,sizes = _shape(n,a,b)
                assert not L or sizes[0] == L
                assert not R or sizes[-1] == R
                assert 1 <= n-R-L <= 3*b and max(sizes[1:-1],default=b) == b
    print("band parameter tests",cases,f"{perf_counter()-t:.3f} s",flush=True)


def test(seq, b, audit, total, *, all_queries=True):
    n,m = len(seq[0]),len(seq)
    def key(i,j):
        return seq[i][j]
    if all_queries:
        ask = [(i,q) for i in range(m-1,-1,-1) for q in range(n,0,-1)]
    else:
        ask = [(i,a+1) for i in range(m) for a in range(0,n,b)]
    r,q = zip(*ask)
    st = Counter()
    out = row_columns(m,n,key,r,q,st=st,_band=b,_audit=audit,_base=1)
    assert all(seq[i][j] == t-1 for (i,t),j in zip(ask,out,strict=True))
    assert st["bands"] == (n+b-1)//b
    assert st["repairs"] <= st["exchanges"] <= 2*st["repairs"]
    assert st["epochs"] <= st["bands"]+st["exchanges"]//b
    assert st["epoch_volume"] <= 5*st["epochs"]*b
    assert st["chunks"] <= st["epochs"]+len(r)//isqrt(b)
    total["jobs"] += len(r)
    total["tests"] += 1
    total["max_same_row"] = max(total["max_same_row"],st["max_same_row"])
    total["empty_epochs"] += st["empty_epochs"]


def exhaustive(full):
    t = perf_counter()
    audit, total = Audit(), Counter()
    for n in range(1,7 if full else 5):
        # Initially identity, then every permutation. This generates
        # every assignment of ranks to fixed buckets, including those
        # with a large jump at the very first change row.
        for p in permutations(range(n)):
            for b in range(1,n+1):
                test([tuple(range(n)),p],b,audit,total)
    for m,n in ([(3,3),(3,4),(4,3)] if full else [(3,3)]):
        for seq in orders(m,n):
            for b in range(1,n+1):
                test(seq,b,audit,total)
    assert total["jobs"] == audit.st["offset_tests"]
    assert audit.st["charged"] <= 4*audit.st["visible_swaps"]
    print("permutations and row paths",dict(total),dict(audit.st),
          f"{perf_counter()-t:.3f} s",flush=True)


def large(full):
    rng = Random(90123)
    t = perf_counter()
    audit, total = Audit(), Counter()
    for n in ([9,16,23,47,56,101,133] if full else [12,19]):
        forward = list(range(n))
        for b in sorted({1,max(1,n//17),max(1,n//8),max(1,n//5),max(1,n//2)}):
            uniform = list(reversed(forward))
            test([forward,uniform],b,audit,total,all_queries=False)
            test(paths(7,n,rng),b,audit,total,all_queries=False)
    if full:
        assert audit.st["left_clip"] and audit.st["right_clip"] and total["empty_epochs"]
    print("large repairs",dict(total),dict(audit.st),f"{perf_counter()-t:.3f} s",flush=True)


def random_tests(full):
    rng = Random(623311)
    t = perf_counter()
    audit, counts = Audit(), Counter()
    for z in range(420 if full else 24):
        m,n = rng.randrange(1,24),rng.randrange(1,80)
        seq = paths(m,n,rng)
        key = lambda i,j:(seq[i][j],i,j)
        rows = [rng.randrange(m) for _ in range(rng.randrange(1,m*2+1))]
        q = [rng.randint(1,n) for i in rows]
        if z%2:
            q = [q[0]]*len(rows)
        st = Counter()
        got = row_columns(m,n,key,rows,q,st=st,_audit=audit)
        assert all(seq[i][j] == t-1 for i,t,j in zip(rows,q,got,strict=True))
        counts["requested"] += len(rows)
        if z%4 == 0:
            batch = batch_oracle(n,key)
            rr = sorted(rows)
            for direction in (False,True):
                out = batch(rr,q,direction)
                for i,r,entry in zip(rr,q,out,strict=True):
                    assert entry[0] == (n-r if direction else r-1)
                    counts["callback"] += 1
    print("native sizes",dict(counts),dict(audit.st),f"{perf_counter()-t:.3f} s",flush=True)


def failures():
    args = [(1,3,[0],[0]), (2,3,[0],[4]), (1,2,[1],[1]),
            (1,2,[0],[True]), (1,3,[False],[1]), (0,1,[],[]),
            (1,0,[],[]), (1,1,[0],[]), (1,2,[],[1])]
    for m,n,i,q in args:
        try:
            row_columns(m,n,lambda i,j: j,i,q)
        except ValueError:
            pass
        else:
            raise AssertionError((m,n,i,q))
    assert row_columns(2,3,lambda i,j: j,[],[]) == []
    print("malformed batch inputs rejected",len(args))


def main(full):
    failures()
    sizing(full)
    exhaustive(full)
    large(full)
    random_tests(full)


if __name__ == "__main__":
    main("--full" in sys.argv)
