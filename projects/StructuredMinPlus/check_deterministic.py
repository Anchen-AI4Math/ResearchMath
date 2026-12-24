"""End-to-end selection with only the entry oracle, including rejections."""
from collections import Counter
from itertools import combinations
from random import Random
from time import perf_counter
import sys

from check_rank_short import orders, paths
from rank_bands import (deterministic, verify, common_oracle, batch_oracle,
                        rectangle_oracle)
from rank_chains import Chain, partition
from rank_intervals import Layout, interval_select, verify_interval_counts
from rank_profile import threshold_counts
from rank_variation import TwoSided


def interleaved(labels, m, n):
    if m == 1:
        yield (labels,)
        return
    for part in combinations(labels,n):
        tail = tuple(x for x in labels if x not in part)
        for rest in interleaved(tail,m-1,n):
            yield (part,)+rest


def transfer(i, counts, lengths):
    for t,d in enumerate(counts):
        if t != i and d < lengths[t]:
            other = list(counts)
            other[i] -= 1
            other[t] += 1
            return other
    return None


def strict(full):
    start = perf_counter()
    st = Counter()
    small = [(1,3),(2,2),(2,3)]
    for m,n in small+([(2,4),(3,2),(3,3)] if full else []):
        grids = list(orders(m,n))
        for ranklists in interleaved(tuple(range(m*n)),m,n):
            for grid in grids:
                mat = [tuple(ranklists[i][t] for t in grid[i]) for i in range(m)]
                def key(i,j):
                    return mat[i][j]
                st["matrices"] += 1
                d = [0]*m
                for k,(x,i) in enumerate(sorted((v,t) for t,row in enumerate(mat)
                                               for v in row),1):
                    d[i] += 1
                    assert deterministic(m,n,k,key) == (x,tuple(d))
                    assert verify(m,n,k,key,x,d)
                    assert not verify(m,n,k,key,x+0.5,d)
                    st["keys"] += 1
                    bad = transfer(i,d,[n]*m)
                    if bad is not None:
                        assert not verify(m,n,k,key,x,bad)
                        st["transfers"] += 1
        print("complete cumulative",m,n,dict(st),f"{perf_counter()-start:.3f} s",flush=True)
    if full:
        assert st["matrices"] == 71774 and st["keys"] == 633170
        assert st["transfers"]+st["keys"] == 1170684


def regions(m,n,defined):
    for j in range(n):
        runs = []
        i = 0
        while i < m:
            if (i,j) not in defined:
                i += 1
                continue
            a = i
            i += 1
            while i < m and (i,j) in defined:
                i += 1
            runs.append((a,i))
        yield runs


def partial(m,n,mat,s):
    def key(i,j):
        return mat[i,j]
    batch = rectangle_oracle(key)
    layout = Layout(m,regions(m,n,mat))
    s["masks"] += 1
    d = [0]*m
    for k,(x,i) in enumerate(sorted((x,i) for (i,j),x in mat.items()),1):
        d[i] += 1
        assert interval_select(layout,k,batch=batch) == (x,tuple(d))
        assert verify_interval_counts(layout,k,x,d,batch)
        assert not verify_interval_counts(layout,k,x+0.5,d,batch)
        s["keys"] += 1
        bad = transfer(i,d,layout.totals)
        if bad is not None:
            assert not verify_interval_counts(layout,k,x,bad,batch)
            s["transfers"] += 1


def masks(full):
    t = perf_counter()
    out = Counter()
    impossible = {(0,0):2,(0,1):1,(1,1):4,(1,2):3,(2,0):5,(2,2):6}
    partial(3,3,impossible,out)
    print("incomplete example",dict(out),flush=True)
    out.clear()
    for m,n in ([(3,3),(4,3),(3,4)] if full else [(2,3)]):
        for mask in range(1,1 << (m*n)):
            defined = {(i,j):m*n*((i-j)**2+3*((i+1)%3)-(j+2)%3)+i*n+j
                       for i in range(m) for j in range(n) if (mask>>(i*n+j))&1}
            partial(m,n,defined,out)
        print("partial cumulative",m,n,dict(out),f"{perf_counter()-t:.3f} s",flush=True)
    if full:
        assert out["masks"] == 8701 and out["keys"] == 51456


class Opaque:
    """No tie on distinct coordinates. Only < is supported."""
    __slots__ = ("x",)
    def __init__(self, x):
        self.x = x

    def __lt__(self, other):
        return self.x < other.x

    def __eq__(self, other):
        raise AssertionError("a key equality test is outside this interface")


def random_test(full):
    start = perf_counter()
    rng = Random(732901)
    total = Counter()
    for z in range(160 if full else 8):
        m,n = rng.randrange(2,20),rng.randrange(3,65)
        order = paths(m,n,rng)
        costs = rng.choices(range(-n,n),k=m)
        def numeric(i,j):
            return (order[i][j]+costs[i],i,j)
        def key(i,j):
            assert 0 <= i < m and 0 <= j < n
            return Opaque(numeric(i,j))
        sorted_rows = [sorted(numeric(i,j) for j in range(n)) for i in range(m)]
        k = rng.randint(1,m*n)
        target = sorted(v for r in sorted_rows for v in r)[k-1]
        counts = tuple(sum(v <= target for v in r) for r in sorted_rows)
        outer = Counter()
        x,d = deterministic(m,n,k,key,outer=outer,_initial=0 if z%2 == 0 else None)
        assert (x.x,d) == (target,counts)
        total["attempts"] += outer["attempts"]
        total["trials"] += 1
        assert verify(m,n,k,key,x,d)
        assert not verify(m,n,k,key,Opaque((target[0],target[1],target[2]+0.5)),d)
        assert not verify(m,n,k,key,x,d[:-1])
        assert not verify(m,n,k,key,x,tuple(v+1 for v in d))
        total["bad"] += 3
        counts = tuple(rng.randrange(n+1) for i in range(m))
        cuts = [Opaque(r[d-1] if d else (-3*n,0,0)) for r,d in zip(sorted_rows,counts)]
        assert threshold_counts(n,cuts,batch_oracle(n,key)) == counts
        total["threshold_rows"] += m
        pairs = [(i,rng.randint(1,n)) for i in range(m)]
        for rev in (False,True):
            plans = [TwoSided.build(n,pairs,rev)]
            plans.extend(Chain.build(n,part,rev) for part in partition(pairs))
            for plan in plans:
                ans = plan.decode(common_oracle(key)(plan))
                for i,q,v in zip(plan.rows,plan.ranks,ans,strict=True):
                    assert v.x == sorted_rows[i][-q if rev else q-1]
                    total["padded"] += 1
    print("opaque comparison keys",dict(total),f"{perf_counter()-start:.3f} s",flush=True)


def main(full):
    random_test(full)
    masks(full)
    strict(full)


if __name__ == "__main__":
    main("--full" in sys.argv)
