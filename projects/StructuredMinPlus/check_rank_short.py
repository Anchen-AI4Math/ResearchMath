"""Independent invariant checks for the short deterministic solver."""
from collections import Counter
from itertools import permutations, product
from random import Random
import sys
from time import perf_counter

from rank_envelopes import Domain, Envelope
from rank_short import ShortRows, _Snapshot


def binary(full):
    """Enumerate binary arrays without two rows witnessing a reversal."""
    total = Counter()
    def run(m,n):
        words = range(1 << n)
        def allowed(a,b):
            left, right = a & ~b, b & ~a
            return not left or not right or left.bit_length() <= (right & -right).bit_length()
        good = {a:{b for b in words if allowed(a,b)} for a in words}
        def visit(depth,history,choices):
            levels = {}
            for j,w in enumerate(history):
                levels.setdefault(w.bit_count(),{}).setdefault(w,[]).append(j)
            for mask in choices:
                total["tried"] += 1
                for g in levels.values():
                    earlier, limit = [], 1
                    for w in sorted(g,reverse=True):
                        bits = [(mask>>j)&1 for j in g[w]]
                        assert max(bits) <= limit
                        limit = min(bits)
                        for y in g[w]:
                            for x in earlier:
                                total["forced"] += 1
                                assert x > y and history[x] & ~w and w & ~history[x]
                        earlier.extend(g[w])
                if depth+1 == m:
                    total["matrices"] += 1
                else:
                    new = [w | (((mask>>j)&1)<<depth) for j,w in enumerate(history)]
                    visit(depth+1,new,choices & good[mask])
        visit(0,[0]*n,set(words))
    for m,n in ([(1,6),(2,7),(3,5),(4,4),(5,4),(6,3),(7,2)] if full else
                [(1,4),(2,4),(3,3),(4,3)]):
        run(m,n)
    if full:
        assert total["matrices"] == 236773
    print("binary histories",dict(total),flush=True)


def orders(m,n):
    # Values within a row are the distinct integers 0 to n-1.
    # Enumerated independently of any sorting or geometric generator.
    perm = list(permutations(range(n)))
    def allowed(a,b):
        return all(a[j] < a[t] or b[t] < b[j]
                   for t in range(n) for j in range(t))
    nexts = {a:[b for b in perm if allowed(a,b)] for a in perm}
    def visit(rows):
        if len(rows) == m:
            yield tuple(rows)
            return
        for row in nexts[rows[-1]] if rows else perm:
            yield from visit(rows+[row])
    yield from visit([])


class HistoryAudit:
    def __init__(self, m, n, key):
        self.key = key
        self.m = m
        self.history = [0]*n
        self.time = 0
        self.pivots = 0

    def __call__(self, kind, solver, i, *args):
        key = self.key
        if kind == "count":
            bound, result = args
            groups, count = {}, 0
            for j,w in enumerate(self.history):
                if not bound < key(i,j):
                    w |= 1<<self.time
                    self.history[j] = w
                    count += 1
                groups.setdefault(w.bit_count(),{}).setdefault(w,[]).append(j)
            self.time += 1
            assert result == count
            expected = [[tuple(g[w]) for w in sorted(g,reverse=True)]
                        for g in (groups.get(t,{}) for t in range(self.time+1))]
            assert solver.groups() == expected
            for g in expected:
                for a,b in zip(g,g[1:]):
                    assert min(a) > max(b)
                    for r in {i,self.m-1}:
                        assert max(key(r,j) for j in a) < min(key(r,j) for j in b)
        elif kind == "pivot":
            active, col = args
            self.pivots += 1
            assert len(set(active)) == len(active) and col in active
            left = sum(not key(i,col) < key(i,j) for j in active)
            right = sum(not key(i,j) < key(i,col) for j in active)
            assert 32*min(left,right) >= len(active)
        else:
            raise ValueError(kind)


def exact(full):
    total = Counter()
    t = perf_counter()
    sizes = [(1,4),(2,3),(3,3)] + ([(2,4),(4,3)] if full else [])
    for m,n in sizes:
        for rows in orders(m,n):
            total["orders"] += 1
            def key(i,j):
                return rows[i][j]
            # Every vector of inclusive prefix lengths, including zero.
            for d in product(range(n+1),repeat=m):
                audit = HistoryAudit(m,n,key)
                solver = ShortRows(m,n,key,audit=audit,base=1)
                for i,take in enumerate(d):
                    assert solver.count(i,take-1) == take
                assert solver.st["charged"] <= n*(n.bit_length()-1)
                total["count_sets"] += 1
            # Same-row adaptive splits, including endpoint requests.
            for q in product(range(1,n+1),repeat=m):
                audit = HistoryAudit(m,n,key)
                solver = ShortRows(m,n,key,audit=audit,base=1)
                for i,take in enumerate(q):
                    j = solver.select(i,take)
                    assert key(i,j) == take-1
                    assert solver.count(i,key(i,j)) == take
                total["rank_sets"] += 1
                total["pivots"] += audit.pivots
                total["selections"] += m
    print("ordered classes",dict(total),f"{perf_counter()-t:.3f} s",flush=True)


def paths(m,n,rng):
    """A reduced sequence of adjacent exchanges sampled at m row times."""
    p = list(range(n))
    asc = {j for j in range(n-1)}
    order = []
    for i in range(m):
        if i:
            count = rng.randrange(1+max(3,n*n//m))
            for _ in range(count):
                if not asc:
                    break
                j = rng.choice(sorted(asc))
                p[j],p[j+1] = p[j+1],p[j]
                asc.remove(j)
                for x in (j-1,j+1):
                    if 0 <= x < n-1 and p[x] < p[x+1]:
                        asc.add(x)
        inverse = [0]*n
        for k,c in enumerate(p):
            inverse[c] = k
        order.append(inverse)
    return order


def exercise(full):
    rng = Random(931122)
    total,st = Counter(),Counter()
    t = perf_counter()
    for z in range(200 if full else 12):
        m,n = rng.randrange(2,21),rng.randrange(34,169)
        if z%3 == 0:
            table = paths(m,n,rng)
            key = lambda i,j: (table[i][j],i)
        elif z%3 == 1:
            y = sorted(rng.randrange(1000) for _ in range(m))
            p = [rng.randrange(10000) for _ in range(n)]
            key = lambda i,j:(p[j]-y[i]*j,i,j)
        else:
            key = lambda i,j:(j if i < m//2 else n-1-j,i)

        initial = sorted(rng.sample(range(n),rng.randrange(33,n+1)))
        env = Envelope(Domain(m,n,key,st),0,initial)
        snap = _Snapshot(env,0)
        present = set(initial)
        for i in range(m):
            j = snap.at(i)
            a = sum(key(i,k) < key(i,j) for k in initial)
            assert 4*min(a+1,len(initial)-a) >= len(initial)
            total["centers"] += 1
            for _ in range(rng.randrange(1,7)):
                k = rng.randrange(n)
                if k in present:
                    env.drop(i,k)
                    present.remove(k)
                else:
                    env.add(i,k)
                    present.add(k)
            for r in (i,rng.randrange(i,m)):
                assert list(env.members()) == sorted(present) and len(env) == len(present)
                if present:
                    assert env.low(r) == min(present,key=lambda j:key(r,j))
                    assert env.high(r) == max(present,key=lambda j:key(r,j))
                    total["extreme_tests"] += 1
        audit = HistoryAudit(m,n,key) if z%9 == 0 else None
        stats = Counter()
        solver = ShortRows(m,n,key,st=stats,audit=audit,base=(1,16,64)[z%3])
        for i in range(m):
            order = sorted(range(n),key=lambda j:key(i,j))
            k = rng.randrange(1,n+1)
            for q in (k, n+1-k):
                assert solver.select(i,q) == order[q-1]
                total["rank_checks"] += 1
            assert solver.count(i,key(i,order[k-1])) == k
            total["count_checks"] += 1
        assert stats["charged"] <= n*(n.bit_length()-1)
        assert stats["snapshot_volume"] <= n+9*stats["charged"]
        pieces = max(st["max_pieces"],stats["max_pieces"])
        st.update(stats)
        st["max_pieces"] = pieces
    print("snapshot and adaptive tests",dict(total),dict(st),f"{perf_counter()-t:.3f} s",flush=True)


def failures():
    s = ShortRows(2,3,lambda i,j: j)
    assert s.select(1,2) == 1
    wrong = [(s.count,(0,3)),(s.select,(2,2)),(s.select,(1,0)),(s.select,(1,4)),
             (s.select,(1,True)),(s.count,(False,0)),(ShortRows,(0,2,int))]
    for fun,params in wrong:
        try:
            fun(*params)
        except ValueError:
            pass
        else:
            raise AssertionError(params)
    assert s.select(1,3) == 2
    print("short malformed rejected",len(wrong),flush=True)


def main(full):
    failures()
    binary(full)
    exact(full)
    exercise(full)


if __name__ == "__main__":
    main("--full" in sys.argv)
