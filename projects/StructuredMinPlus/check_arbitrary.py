"""Checks of the arbitrary-mask theorem, with no external inputs."""
from collections import Counter
from itertools import product
from random import Random
from time import perf_counter

from check import naive
from arbitrary import _by_row, minima, solve


def verify(n, m, value, bans, known=None):
    stats = Counter()
    calls = [0]*m

    def holes(c):
        calls[c] += 1
        return iter(bans[c])

    def oracle(r, c):
        stats["eval"] += 1
        return value(r, c)

    got = minima(n, m, oracle, holes, stats)
    assert calls == [1]*m
    # Check the local recursive variant on exactly the same inputs.
    other = Counter()
    assert minima(n, m, value, bans.__getitem__, other, gaps=True) == got
    if known is None:
        denied = [set() for _ in range(n)]
        for c, mask in enumerate(bans):
            for r in mask:
                denied[r].add(c)
        known = [min((j for j in range(m) if j not in denied[r]),
                     key=lambda j: (value(r, j), j), default=None)
                 for r in range(n)]
    assert got == known, (n, m, bans, got, known)
    h = sum(map(len, bans))
    for st in (stats, other):
        check_work(n, m, h, st)
    return stats


def check_work(n, m, h, stats):
    assert stats["row_holes_read"] <= h
    assert stats["row_width"] <= 4*(m+h)
    assert stats["row_visits"] <= stats["slabs"]*n+2*h
    assert stats["sweep"] <= 4*m+6*h
    assert stats["slabs"]*(m+n) <= m+n+2*h


def all_small():
    total = 0
    for n, m, alphabet in [(2, 3, 3), (3, 3, 2)]:
        for a in product(range(alphabet), repeat=n*m):
            if any(a[r*m+q] < a[r*m+p] and a[(r+1)*m+q] >= a[(r+1)*m+p]
                   for p in range(m) for q in range(p+1, m) for r in range(n-1)):
                continue
            for bits in range(1 << (m*n)):
                bad = [[r for r in range(n) if bits >> (r*m+c) & 1] for c in range(m)]
                verify(n, m, lambda r, c: a[r*m+c], bad)
                total += 1
    return total


def random_matrices():
    gen = Random(20261217)
    for t in range(750):
        n, m = gen.randrange(1, 84), gen.randrange(1, 93)
        centers = sorted(gen.choices(range(-1, m+1), k=n))
        bias = gen.choices(range(-20, 21), k=m)
        scale = gen.choices([1, 2, 30, 100], k=n)

        def val(r, c):
            # Positive row scaling preserves the comparisons, not necessarily Monge.
            return scale[r]*(abs(c-centers[r])+bias[c])

        masks = [[] for _ in range(m)]
        for r in gen.sample(range(n), n):
            k = gen.choice([0, 1, 2, 4, m//3, m-1, gen.randrange(m+1)])
            cols = (sorted(range(m), key=lambda j: val(r, j))[:k] if t % 2
                    else gen.sample(range(m), min(m, k)))
            for j in cols:
                masks[j].append(r)
        verify(n, m, val, masks)


def boundaries():
    verify(0, 3, None, [[], [], []])
    verify(4, 0, None, [])
    for n, m, bad in [(2, 1, [[0, 0]]), (2, 1, [[2]]), (1, 1, [[-1]]),
                      (3, 1, [[0.5]]), (-1, 1, [[]]), (1, -1, [])]:
        try:
            minima(n, m, lambda r, c: r+c, bad.__getitem__)
        except ValueError:
            continue
        raise AssertionError((n, m, bad))

    # Extreme degree skew, long gaps and a repeated full winner.
    for n in [16, 64, 256, 1024]:
        for tag, bad, ans in [
            ("one_column", [range(n)]+[[] for _ in range(n-1)], [n-1]*n),
            ("one_row", [[0] for _ in range(n)], [None]+[0]*(n-1)),
            ("diagonal", [[j] for j in range(n)], [n-1]+[0]*(n-1))]:
            s = verify(n, n, lambda r, c: (n-c if c else 0), bad, ans)
            print(tag, n, s["eval"], s["sweep"], s["row_width"])
    # Both maximum degrees grow. The same dense square of bans thwarts
    # either of the two uniform strategies if used on its own.
    for d in [4, 8, 16, 32, 64, 128]:
        n = d*d
        s = verify(n, n, lambda r, c: c, [range(d)]*d + [() for _ in range(n-d)],
                   [d]*d+[0]*(n-d))
        print("square", d, n, s["eval"], s["sweep"], s["row_width"])
    # Deep nesting in the row primitive independently of slab boundaries.
    d = 1100
    stats = Counter()
    ans = [None]*d
    _by_row(range(d), range(d+1), [range(d)]*d + [[]], lambda r, c: c,
            lambda r, c: ans.__setitem__(r, c), [-1]*d, [False]*(d+1), stats)
    assert ans == [d]*d and stats["row_width"] == (d+1)*(d+2)//2
    assert stats["row_holes_read"] == d*d
    print("nested", d, stats["row_width"])


def convolution():
    seq = [a for n in range(1, 5) for a in product((-1, 0, 1), repeat=n)]
    for a in seq:
        for b in seq:
            assert solve(a, b) == naive(a, b)
    return len(seq)**2


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    start = perf_counter()
    print("TM matrix-mask pairs", all_small())
    random_matrices()
    boundaries()
    print("random=750 rejected=6 convolution=", convolution())
    print(f"elapsed={perf_counter()-start:.3f}s")
