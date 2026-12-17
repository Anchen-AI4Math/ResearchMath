"""Checks for the short-seed appendix. No third-party dependencies."""
from collections import Counter
from itertools import combinations, permutations, product
from math import isqrt
from random import Random
from time import perf_counter

from check_quotas import generate
from short_seed import (window_key, _labels, _prime, _quota_attempt, short_global, short_quotas,
                        short_report)
from threshold import report, ReportLimitExceeded


class PrefixBits(Random):
    """Supply specified field coefficients, then use a seeded PRNG."""
    def __init__(self, values, seed=491):
        super().__init__(seed)
        self.values = iter(values)
        self.bits = 0

    def getrandbits(self, width):
        self.bits += width
        x = next(self.values, None)
        if x is None:
            return super().getrandbits(width)
        assert 0 <= x < 1 << width
        return x


def exact_small():
    for n in range(1, 300):
        p = _prime(n)
        assert n <= p <= 2*n
        assert all(p % j for j in range(2, isqrt(p)+1))
    p = 5
    labels = [_labels(p, p, a) for a in product(range(p), repeat=4)]
    for cols in combinations(range(p), 4):
        assert len({tuple(row[j] for j in cols) for row in labels}) == p**4

    # Verify the exact gap distribution as an integer histogram. First
    # light positions are in a fixed order independent of the cubic.
    for size in (p, p//2):
        gaps = Counter()
        for row in labels:
            gap = 0
            for x in row:
                if x < size//2:
                    break
                gap += x < size
            gaps[gap] += 1
        print("gap histogram", size, sorted(gaps.items()))

    count = 0
    perms = list(permutations(range(3)))
    for a, b in product(perms, repeat=2):
        if any(a[x] > a[y] and b[x] < b[y] for x, y in combinations(range(3), 2)):
            continue
        def key(r, x):
            return (a, b)[r][x]
        for qa, qb in product(range(4), repeat=2):
            def hit(r, x):
                return key(r, x) < (qa, qb)[r]
            truth = [[j for j in range(3) if hit(r, j)] for r in range(2)]
            for seed in product(range(3), repeat=4):
                assert short_report(2, 3, key, hit, coefficients=seed) == truth
                count += 1
    print("2x3 strict orders, prefix lengths, all cubics", count)

    # All quota hashes, including constant and non-shrinking paths.
    qtests = 0
    for n in (5, 7):
        def key(r, j):
            return j if not r else -j
        for a in product(range(n), repeat=4):
            loc = _labels(n, n, a)
            for q in range(2, n+1):
                rows = _quota_attempt(n, key, [(0, q), (1, q)], n, loc, loc[::-1],
                                      10**6, 10**6, Counter())
                assert sorted(rows[0]) == list(range(q))
                assert sorted(rows[1]) == list(range(n-q, n))
                qtests += 1
    print("all quota cubics at primes 5 and 7", qtests)


def parity_case(a):
    # Use one-based IDs in the proof. The inner blocks are even in length.
    l, x, y, r = [list(range(i*2*a, (i+1)*2*a)) for i in range(4)]
    x = x[::2]+x[1::2]
    y = y[1::2]+y[::2]
    z = [j for pair in zip(l, r) for j in pair]
    n = 8*a
    orders = [list(range(n)), x+y+z, y+x+z, list(reversed(range(n)))]
    ranks = [[0]*n for _ in orders]
    for i, order in enumerate(orders):
        for k, col in enumerate(order):
            ranks[i][col] = k
    if a <= 32:
        for s, t in zip(ranks, ranks[1:]):
            assert all(s[j] > s[i] or t[j] < t[i] for i, j in combinations(range(n), 2))

    def key(i, j):
        return ranks[i][j]

    def hit(i, j):
        return key(i, j) < a

    widths = []
    for order in orders:
        for offset in (0, 1):
            sample = set(order[offset::2])
            assert any(sample.isdisjoint(row[:a]) for row in orders)
            class Reference(Random):
                first = True

                def shuffle(self, cols):
                    if self.first:
                        self.first = False
                        cols.sort(key=lambda x: x not in sample)
                    else:
                        super().shuffle(cols)

            st = Counter()
            out = report(4, n, key, hit, rng=Reference(19), stats=st)
            assert out == [sorted(row[:a]) for row in orders]
            widths.append(st["peel_width"])
    lower = sum(range(a, 0, -4))
    assert min(widths) >= lower
    print("parity n, K, guaranteed root, min observed total", n, 4*a, lower, min(widths))


def forced():
    n = 521
    key = lambda r, j: (j, r)
    for c in (0, n-1):
        st = Counter()
        out = short_report(3, n, key, lambda r, j: j < 4,
                           coefficients=(c, 0, 0, 0), stats=st)
        assert out == [list(range(4))]*3
        if c == 0:
            assert st["no_shrink"] == n.bit_length()-1 and st["leaf_tests"] == 3*n
        else:
            assert st["empty_child"] == 1
    bits = PrefixBits([1023]*4)
    st = Counter()
    short_report(1, n, key, lambda r, j: j == 1, rng=bits, stats=st)
    assert st["bits"] == bits.bits == 40

    # For rank 16 with k=u, all draws first hit too few, then too many.
    st = Counter()
    bits = PrefixBits([0]*12+[2, 0, 0, 0, n-1, 0, 0, 0]+[0]*4)
    got = short_global(3, n, key, 3, rng=bits, stats=st)
    assert sorted(got) == [(r, 0) for r in range(3)]
    assert st["short"] and st["oversize"] and bits.bits == st["bits"]
    print("two rejected global draws then success", dict(st))

    # Deliberately smaller internal budgets for rejection tests, no retry loop.
    for cap, width in ((0, 1000), (1000, 31)):
        try:
            _quota_attempt(32, key, [(0, 2)], 37, list(range(32)), [0]*32,
                           cap, width, Counter())
        except ReportLimitExceeded:
            pass
        else:
            raise AssertionError("missing budget rejection")
    for invalid in [lambda: short_report(1, 3, key, None, coefficients=(3, 0, 0, 0)),
                    lambda: short_global(1, 3, key, -1),
                    lambda: short_quotas(5, key, [False])]:
        try:
            invalid()
        except ValueError:
            pass
        else:
            raise AssertionError("bad input")
    assert short_quotas(0, None, [1, 0]) == [[], []]
    assert short_global(0, 3, None, 1) == []
    assert short_report(0, 0, None, None, coefficients=(0,)*4) == []


def windows():
    def tm(rows):
        return all(not (s[j] < s[i] and t[i] < t[j])
                   for s, t in zip(rows, rows[1:]) for i, j in combinations(range(4), 2))

    def partial(first, second):
        return all(not (first[j] < first[i] and second[i] < second[j])
                   for i, j in combinations(sorted(set(first) & set(second)), 2))

    def orders(pair):
        return [dict(zip(cols, perm)) for cols in [range(*pair)] for perm in permutations(cols)]

    masks = list(combinations(range(5), 2))
    checked = failed = 0
    for a, b in product(masks, repeat=2):
        ok = a[0] <= b[0] and a[1] <= b[1]
        if not ok:
            try:
                window_key([a, b], 4, None)
            except ValueError:
                pass
            else:
                raise AssertionError("unrestricted window")
            # A pair must reverse for any completion putting blanks last.
            i, j = (b[0], a[0]) if b[0] < a[0] else (b[1]-1, a[1]-1)
            assert i < j and j in range(*a) and i in range(*b)
            assert i not in range(*a) or j not in range(*b)
            failed += 1
            continue
        for s, t in product(orders(a), orders(b)):
            if partial(s, t):
                k = window_key([a, b], 4, lambda r, j: (s, t)[r][j])
                assert tm([[k(r, j) for j in range(4)] for r in range(2)])
                checked += 1
    # The callback raises on any read through a blank.
    bounds = [(0, 6), (3, 8), (4, 10), (7, 12)]
    def key(r, j):
        assert bounds[r][0] <= j < bounds[r][1]
        return (abs(j-2*r), r, j)
    f = window_key(bounds, 12, key)
    valid = [[j for j in range(lo, hi)] for lo, hi in bounds]
    hits = short_report(4, 12, f, lambda r, j: f(r, j)[0] == 0, rng=Random(41))
    assert hits == valid
    q = [len(row)-1 for row in valid]
    got = short_quotas(12, f, q, rng=Random(42))
    assert all(sorted(got[r]) == sorted(sorted(row, key=lambda j: f(r, j))[:q[r]])
               for r, row in enumerate(valid))
    pairs = short_global(4, 12, f, sum(map(len, valid)), rng=Random(43))
    assert sorted(pairs) == [(r, j) for r, row in enumerate(valid) for j in row]
    print("partial orders completed, incompatible masks", checked, failed)


def stress():
    rng = Random(912018)
    reports, selections, globals_ = Counter(), Counter(), Counter()
    for case in range(240):
        m, n = rng.randrange(1, 14), rng.choice([7, 19, 38, 137, 269, 524, 719])
        table = generate(m, n, rng) if case % 4 else [[5]*n]*m
        right = case % 3 == 0
        if right:
            table = [r[::-1] for r in table[::-1]]

        def key(r, j):
            return (table[r][j], r, -j if right else j)

        def hit(r, j):
            return table[r][j] <= cut[r]

        cut = [rng.choice([min(row)-1, min(row), max(row), rng.choice(row)]) for row in table]
        truth = [[j for j in range(n) if hit(i, j)] for i in range(m)]
        bits = PrefixBits([], case)
        ans = short_report(m, n, key, hit, stats=reports, rng=bits)
        assert ans == truth and bits.bits == 4*(_prime(n)-1).bit_length()
        q = [rng.choice([0, 1, 2, 3, 9, n+1, rng.randrange(n)]) for i in range(m)]
        rows = short_quotas(n, key, q, rng=rng, stats=selections)
        for r in range(m):
            assert sorted(rows[r]) == sorted(sorted(range(n), key=lambda j: key(r, j))[:q[r]])
        pairs = sorted(product(range(m), range(n)), key=lambda pair: key(*pair))
        for k in (1, m, rng.randrange(1, m*n+2)):
            best = short_global(m, n, key, k, rng=rng, stats=globals_)
            assert sorted(best) == sorted(pairs[:k])
    assert selections["retry_rows"] > 0 and globals_["attempts"] > 0
    print("240 reports, 240 quota vectors, 720 global requests")
    for st in (reports, selections, globals_):
        print(dict(st))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    start = perf_counter()
    exact_small()
    forced()
    for a in (4, 8, 16, 32, 64, 128, 256):
        parity_case(a)
    windows()
    stress()
    print("seconds", round(perf_counter()-start, 3))
