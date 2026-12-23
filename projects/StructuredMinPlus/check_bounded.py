"""Reproducible checks for the fixed-tape algorithms. Standard library only."""
from collections import Counter
from itertools import combinations, permutations, product
from random import Random
from time import perf_counter

from bounded import (_block_pivot, _stream_best, _tape, _trials, bounded_global,
                     bounded_quotas, bounded_report)
from short_seed import _prime
from threshold import ReportLimitExceeded


class Tape:
    """Refuse every read after the last supplied word."""
    def __init__(self, n, values):
        self.width = (_prime(n)-1).bit_length()+5
        self.words = iter(values)
        self.count = 0

    def getrandbits(self, w):
        assert w == self.width and self.count < 24
        self.count += 1
        return next(self.words)


def constants(a, b, c, d):
    return [a, 0, 0, 0, 0, b, 0, 0, 0, 0, c, 0, 0, 0, 0, d, 0, 0, 0, 0] + [0]*4


def check_field():
    # Every five positions recover the original degree-four polynomial.
    # Also check the conditioning step with arbitrary good subsets at p=5.
    count = 0
    for p in (5, 7):
        values = []
        for a in product(range(p), repeat=5):
            ref = tuple(sum(c*x**i for i, c in enumerate(a)) % p for x in range(p))
            got = tuple(v[0] for v in _trials(p, p, [a]*4))
            assert ref == got
            values.append(ref)
        for pos in combinations(range(p), 5):
            assert len({tuple(v[i] for i in pos) for v in values}) == p**5
            count += p**5
        if p == 5:
            for mask in range(1, 1 << p):
                bad = {x for x in range(p) if not (mask >> x & 1)}
                for j in range(1, p):
                    hist = Counter(v[j] for v in values if all(x in bad for x in v[:j]))
                    assert all(hist[x] == len(bad)**j*p**(4-j) for x in range(p))
    # Exact preimage counts for fixed-bit sampling, including the worst residue.
    for p in {_prime(n) for n in range(1, 1001)}:
        scale = 1 << ((p-1).bit_length()+5)
        assert (p*((scale+p-1)//p))**24 < 3*scale**24
        for b in range(1, p+1):
            assert 2*b*(p//b) >= p and b*((p+b-1)//b) <= 2*p
    print("interpolation projection checks", count, "conditioned histograms", 31*4)


def verify_rows(m, n, key, q, coin):
    st = Counter()
    got = bounded_quotas(n, key, q, rng=coin, stats=st)
    for i in range(m):
        want = sorted(range(n), key=lambda j: key(i, j))[:q[i]]
        assert sorted(got[i]) == sorted(want)
    assert st["bits"] == (24*((_prime(n)-1).bit_length()+5) if sum(q) else 0)
    assert st["attempts"] <= n
    return st


def verify_global(m, n, key, k, coin):
    st = Counter()
    got = bounded_global(m, n, key, k, rng=coin, stats=st)
    want = sorted(product(range(m), range(n)), key=lambda x: key(*x))[:k]
    assert sorted(got) == sorted(want)
    sampled = k > 0 and min(m, k)*n > 128*k
    assert st["bits"] == (24*((_prime(n)-1).bit_length()+5) if sampled else 0)
    assert st["attempts"] <= n
    if isinstance(coin, Tape):
        assert coin.count == (24 if sampled else 0)
    return st


def rejection():
    # On 11 x 151, offsets 0, 1 and 2 select rows of global priorities
    # 0, 10 and 1. Rank eight yields lengths 8, 1518 and 159.
    n = 151
    priority = [0, 10, *range(1, 10)]
    key = lambda i, j: (priority[i], j)
    words = constants(0, 0, 0, 0)
    words[1] = 1
    st = verify_global(11, n, key, 11, Tape(n, words))
    assert (st["short"], st["oversize"], st["attempts"]) == (1, 1, 3)
    print("global two failures then success", dict(st))

    # A constant tape always selects row zero.
    n = 149
    st = verify_global(10, n, lambda i, j: (i, j), 10, Tape(n, [0]*24))
    assert st["short"] == st["fallback"] == 1
    print("global constant tape", dict(st))

    # Force every attempt to fail using quadratic residues as offsets.
    n = 257
    residues = {i*i % n for i in range(n)}
    # The best 128 rows are never selected. Every pivot has rank >= 128*n+8.
    key = lambda i, j: (int(i in residues), i, j)
    words = constants(0, 0, 0, 0)
    words[2] = 1
    # The direct threshold is strict. K=n and the input has n*n entries.
    st = verify_global(n, n, key, n, Tape(n, words))
    assert st["oversize"] == st["attempts"] == n and st["fallback"] == 1
    print("global full tape exhaustion", dict(st))

    # More sample positions requested than there are columns. The shared
    # offset skips the incomplete block. No out-of-range entry is valid.
    m, n = 2185, 131
    rank = (8*m+n-1)//n
    assert rank > n and m % n < n-1
    def tall(i, j):
        assert 0 <= i < m and 0 <= j < n
        return j, i
    tape = Tape(n, constants(n-1, 0, 0, 0))
    st = verify_global(m, n, tall, m, tape)
    assert st["attempts"] == 1 and st["fallback"] == 0
    print("tall pivot rank / width", rank, n, dict(st))

    # A full-size quota overflow with the real 2^14 cap, no monkey-patching.
    n = 44000
    p = _prime(n)
    assert n - p//4 + 1 > 2**15
    coin = Tape(n, constants(0, 1, 0, 0))
    st = verify_rows(1, n, lambda i, j: -j, [2], coin)
    assert st["rejected"] == st["fallback"] == 1 and coin.count == 24
    print("quota overflow, uncapped length", n-p//4+1, dict(st))

    invalids = [
        lambda: bounded_global(1, 2, None, 3),
        lambda: bounded_global(2, 10, None, -1),
        lambda: bounded_quotas(3, None, [4]),
        lambda: bounded_quotas(3, None, [True]),
        lambda: bounded_quotas(3, None, [-1]),
        lambda: _tape(5, Tape(5, [-1]*24), Counter()),
        lambda: _tape(5, Tape(5, [256]*24), Counter()),
        lambda: list(_trials(5, 6, ((0,)*5,)*4)),
        lambda: bounded_report(2, 20, lambda i, j: j, lambda i, j: True,
                               limit=39, coefficients=(0,)*4)]
    for f in invalids:
        try:
            f()
        except (ValueError, ReportLimitExceeded):
            continue
        raise AssertionError("invalid input accepted")
    assert bounded_global(0, 3, None, 0) == []
    assert bounded_quotas(0, None, [0, 0]) == [[], []]
    print("rejected bad requests, tapes, limits", len(invalids))


def block_checks():
    rng = Random(72631)
    # The inverse rank in the sorted full table is an independent oracle.
    # Exercise every possible column label on small prime fields. The pivot
    # helper only needs its requested rank to fit in the first full block.
    tests = 0
    n = 11
    for u in (1, 3, 10, 11, 12, 21, 22, 23):
        b = min(n, u)
        k = u if u <= n else b
        table = list(range(u*n))
        rng.shuffle(table)
        def key(i, j):
            assert 0 <= i < u and 0 <= j < n
            return table[i*n+j]
        for a in product(range(n), repeat=4):
            sample = [key(i, j) for j in range(n) for i in range(u)
                      if i % b == (a[0]+a[1]*j+a[2]*j*j+a[3]*j**3) % n % b]
            v = sorted(sample)[(8*k-1)//b]
            assert _block_pivot(u, n, key, k, n, a) == v
            tests += 1
    print("block pivot identities", tests)


def exhaustive():
    count = 0
    for a, b in product(permutations(range(4)), repeat=2):
        if any(a[x] > a[y] and b[x] < b[y] for x, y in combinations(range(4), 2)):
            continue
        def key(r, j):
            return (a if r == 0 else b)[j], r
        for q in product(range(5), repeat=2):
            verify_rows(2, 4, key, q, Random(count))
            count += 1
        for k in range(1, 9):
            pairs = _stream_best([0, 1], 4, key, k)
            assert sorted(pairs, key=lambda x: key(*x)) == sorted(
                product(range(2), range(4)), key=lambda x: key(*x))[:k]
    print("two-row order/quota combinations", count)


def stress():
    rng = Random(150119)
    gs, qs = Counter(), Counter()
    shapes = [(1, 131), (3, 137), (24, 383), (9, 137), (136, 137),
              (137, 137), (138, 137), (274, 137), (275, 137), (913, 137),
              (937, 67), (19, 0), (0, 31), (7, 1), (67, 517), (200, 260)]
    for rep in range(8):
        for m, n in shapes:
            raw = [rng.randrange(max(1, n*n)) for _ in range(n)]
            shifts = sorted(rng.randrange(max(1, n)) for _ in range(m))
            # Arbitrary column offsets preserve the Monge inequality.
            def key(i, j):
                if rep == 0:
                    return 0, i, -j
                if rep == 1:
                    return j, -i, j
                return raw[j] + (j-shifts[i])**2, i, j
            q = [rng.choice([0, min(1, n), min(2, n), rng.randrange(n+1), n]) for _ in range(m)]
            qs.update(verify_rows(m, n, key, q, rng))
            for k in (0, min(1, m*n), min(m, m*n), rng.randrange(m*n+1)):
                gs.update(verify_global(m, n, key, k, rng))
    print("stress vectors, global requests", len(shapes)*8, len(shapes)*32)
    print("attempts rows, global", qs["attempts"], gs["attempts"])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    start = perf_counter()
    check_field()
    exhaustive()
    block_checks()
    rejection()
    stress()
    print("seconds", round(perf_counter()-start, 3))
