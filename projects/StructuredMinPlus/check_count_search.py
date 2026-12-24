"""Adversarial and exhaustive checks for the degree-only reporting algorithm."""
from collections import Counter
import gc
from itertools import product
from random import Random
from sys import argv
import tracemalloc

from check_verifier import enumerate_orders
from count_search import _slabs, _thin_group, counted_report
from short_seed import _prime
from streaming import stream_report
from verify_answers import check_report


def reviewer(key, hit):
    def inspect(rows, sample, t, active, before, former, after, thin, degrees):
        # No comparison from the guard construction is reused.
        eligible = [c for c in sample if sum(hit(r, c) for r in rows) <= t]
        assert all(degrees[c] == sum(hit(r, c) for r in rows) for c in sample)
        win = sorted({min(eligible, key=lambda c: key(r, c))
                      for r in active}) if eligible else []
        assert win == former
        expected = [x for x in before if any(
            all(key(r, x) < key(r, c) for c in eligible) for r in active)]
        assert after == expected
        drop = set(before)-set(after)
        assert thin == sorted(set(thin)) and set(thin) <= drop
        for c in drop:
            real = [r for r in rows if hit(r, c)]
            assert set(real) <= set(active)
            assert len(real) <= 2*t and (c in thin or not real)
    return inspect


def exact(m, n, key, hit, coefficients, audit, *, raw=False):
    want = [(r, c) for r in range(m) for c in range(n) if hit(r, c)]
    st = Counter()
    got = list(counted_report(m, n, key, hit, ordered=not raw,
                              coefficients=coefficients, stats=st,
                              _audit=reviewer(key, hit) if audit else None))
    assert (sorted(got) if raw else got) == want
    assert st["outputs"] == len(want)
    assert st["found"] <= 2*len(want)
    assert st["width_before"] <= st["cols"]+2*st["width_after"]
    assert st["peel_width"] <= st["width_after"]
    assert st["buffer"] <= 2*n
    assert st["slabs"] <= st["recounted_blocks"]+st["reread"]//n
    assert st["blocks"] == (m+n-1)//n
    if raw:
        assert st["reread"] == st["buffer"] == 0
    return st


def exhaustive(full):
    totals = Counter()
    # Every prescribed first sample occurs among the cubics on
    # three columns. Also vary every strict order and every threshold.
    sizes = ((2, 2), (2, 3), (3, 3)) if full else ((2, 2), (2, 3))
    for m, n in sizes:
        count = systems = groups = 0
        for rows in enumerate_orders(m, n):
            systems += 1
            key = lambda r, c: rows[r][c]
            for q in product(range(n+1), repeat=m):
                hit = lambda r, c: rows[r][c] < q[r]
                s = Counter()
                result = list(_thin_group(list(range(m)), list(range(n)), key, hit, s))
                want = [(r, c) for r in range(m) for c in range(n) if hit(r, c)]
                assert sorted(result) == want
                marks = {row.index(0) for row in rows}
                cap = max(sum(hit(r, c) for r in range(m)) for c in marks)
                assert s["unmarked"] <= 2*cap*(n-len(marks))
                groups += 1
                for a in product(range(_prime(n)), repeat=4):
                    if not full and a[0] != 1:
                        continue
                    st = exact(m, n, key, hit, a, True)
                    totals.update(st)
                    count += 1
        print("strict orders, prefix vectors, cubic tuples", m, n, systems, groups, count,
              flush=True)
        if full:
            assert count == systems*(n+1)**m*_prime(n)**4
    print("constant-width exhaustive walks", totals["walks"], "unchanged samples",
          totals["same"], "empty samples", totals["empty"])
    assert totals["same"] and totals["empty"] and totals["proved_zero"]


def marked_extremes(full):
    # Exercise the factor 2 in both the degree transfer and the visit count.
    # The two outer winning columns are hits in disjoint row halves. Every
    # unmarked middle column gets visited from both sides in all rows.
    for d in ([1, 2, 4, 19, 130] if full else [2, 4]):
        n = 2*d+3
        key = lambda i, j: j if i < d else -j
        hit = lambda i, j: j == (0 if i < d else n-1)
        s = Counter()
        out = list(_thin_group(list(range(2*d)), list(range(n)), key, hit, s))
        assert out == [(i, 0 if i < d else n-1) for i in range(2*d)]
        assert s["unmarked"] == 2*d*(n-2) == s["skipped_miss"]
        # The middle column wins neither insertion and hits all 2d rows.
        assert key(d-1, 0) < key(d-1, 1) and key(d, n-1) < key(d, 1)
        two = lambda i, j: j <= 1 if i < d else j >= 1
        assert [sum(two(i,j) for i in range(2*d)) for j in (0,1,n-1)] == [d,2*d,d]
    print("both two-sided bounds attained through", d)


def partitions(full):
    count = 0
    for n in range(1, 7 if full else 5):
        for q in product(range(n+1), repeat=n):
            parts = list(_slabs(11, q, n))
            for a, b, k in parts:
                assert 0 < k < 2*n and k == sum(q[a-11:b-11])
                assert [a,b,k] == list(parts[-1]) or k >= n
            assert all(x[1] == y[0] for x, y in zip(parts, parts[1:]))
            assert sum(k for a,b,k in parts) == sum(q)
            assert len(parts) <= sum(q)//n+1
            count += 1
    print("slab histograms", count)


class Coins:
    def __init__(self, n, val):
        self.w = (_prime(n)-1).bit_length()
        self.val = val
        self.calls = 0

    def getrandbits(self, w):
        self.calls += 1
        assert w == self.w and self.calls <= 4
        return self.val


def larger(full):
    rng = Random(33195)
    total = Counter()
    for k in range(180 if full else 20):
        m, n = rng.choice([(91, 7), (41, 79), (317, 23), (17, 131), (72, 72)])
        loc = sorted(rng.choices(range(n), k=m))
        add = rng.choices(range(n), k=n)
        sign = rng.choice([-1, 1])
        key = lambda i,j: (abs(loc[i]-j)+add[j], sign*j)
        q = [rng.choice([-1, 2*n, rng.randrange(2*n)]) for _ in range(m)]
        hit = lambda i,j: key(i,j)[0] <= q[i]
        coeff = [rng.randrange(_prime(n)) for _ in range(4)]
        s = exact(m, n, key, hit, coeff, k < 20)
        raw = exact(m, n, key, hit, coeff, False, raw=True)
        assert s["outputs"] == raw["outputs"]
        total.update(s)
    assert total["recounted_blocks"] and total["skipped_miss"]
    print("seeded matrices, pairs, non-stopping misses", k+1, total["outputs"],
          total["skipped_miss"])
    key = lambda r,c: (c,r)
    hit = lambda r,c: c == 0 or r % 7 == 2
    m, n = (65539, 31) if full else (423, 7)
    coin = Coins(n, (1 << (_prime(n)-1).bit_length())-1)
    st = Counter()
    source = counted_report(m, n, key, hit, rng=coin, stats=st)
    assert check_report(m, n, key, hit, source)
    assert coin.calls == 4 and st["bits"] == 4*coin.w and st["blocks"] == (m+n-1)//n
    print("tall one-tape blocks, pairs, bits", st["blocks"], st["outputs"], st["bits"])
    for a in [(0, 0, 0, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)]:
        for q in (0, 1, 2, 3, 37):
            st = exact(37, 37, key, lambda i,j: j < q, a, True)
            assert bool(st["reread"]) == (q > 2)
    print("constant maps and buffer boundary cases", 20)


def rejected():
    key, hit = lambda r,c: c, lambda r,c: True
    for m,n in [(0,0), (0,3), (7,0)]:
        assert list(counted_report(m,n,key,hit)) == []
    bad = [counted_report(-1,1,key,hit), counted_report(True,2,key,hit),
           counted_report(1,1,key,None), counted_report(2,1,None,hit),
           counted_report(1,2,key,hit,ordered=1),
           counted_report(1,3,key,hit,coefficients=[3,0,0,0]),
           counted_report(1,1,key,hit,coefficients=[0,0,0]),
           counted_report(1,5,key,hit,rng=Coins(5,8)),
           counted_report(3,3,key,hit,rng=Coins(3,-1))]
    for it in bad:
        try:
            list(it)
        except ValueError:
            continue
        raise AssertionError("invalid")
    print("rejected inputs and tapes", len(bad))


def measure(full):
    n = 32
    key = lambda i,j: (abs(j-min(i,n-1)), j)
    hit = lambda i,j: j == min(i,n-1)
    coeff = (7, 9, 4, 6)
    print("n,m,variant,hits,peak_bytes")
    for m in ((128, 2048, 32768, 131072) if full else (128,2048)):
        for name, alg in [("split",stream_report), ("counted",counted_report)]:
            gc.collect()
            tracemalloc.start(1)
            try:
                ans = 0
                for r, c in alg(m,n,key,hit,coefficients=coeff):
                    assert r == ans and hit(r,c)
                    ans += 1
                peak = tracemalloc.get_traced_memory()[1]
            finally:
                tracemalloc.stop()
            assert ans == m
            print(n,m,name,ans,peak,sep=",",flush=True)


if __name__ == "__main__":
    full = "--full" in argv
    rejected()
    partitions(full)
    marked_extremes(full)
    exhaustive(full)
    larger(full)
    was = gc.isenabled()
    gc.disable()
    try:
        measure(full)
    finally:
        if was:
            gc.enable()
