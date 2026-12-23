"""Test exact output, rejected trials, rank brackets and random-bit budgets."""
from collections import Counter
from itertools import product
from random import Random
from sys import argv
from time import perf_counter

from short_seed import _prime
from stream_select import _bracket, _fallback_rank, stream_global, stream_quotas


class Fixed:
    def __init__(self, n, words):
        self.width = (_prime(n)-1).bit_length()+(5 if len(words) == 24 else 6)
        self.used = 0
        self.words = words

    def getrandbits(self, w):
        assert w == self.width
        x = self.words[self.used]
        self.used += 1
        assert x < 1 << w
        return x


def trials(n, params):
    return Fixed(n, [x for p in params for x in (p, 0, 0, 0, 0)]+[0]*4)


def exact(m, n, key, k, rng):
    st = Counter()
    pairs = list(stream_global(m, n, key, k, rng=rng, stats=st))
    want = sorted(product(range(m), range(n)), key=lambda x: key(*x))[:k]
    assert len(pairs) == k and sorted(pairs) == sorted(want)
    assert st["bits"] == (54*((_prime(n)-1).bit_length()+6) if k else 0)
    if isinstance(rng, Fixed):
        assert rng.used == (54 if k else 0)
    return st


def batches(n, q, key, rng):
    st = Counter()
    out = [[] for _ in q]
    for i, j in stream_quotas(n, key, q, rng=rng, stats=st):
        out[i].append(j)
    for i, k in enumerate(q):
        assert sorted(out[i]) == sorted(sorted(range(n), key=lambda j: key(i, j))[:k])
    assert st["bits"] == (24*((_prime(n)-1).bit_length()+5) if sum(q) else 0)
    assert st["batches"] <= 1+sum(q)//n if n else not sum(q)
    assert st["max_batch"] < 2*n if n else not sum(q)
    return st


def paths():
    # One lower-tail rejection and one upper-tail rejection before success.
    n = 151
    rows = [0, 10, *range(1, 10)]
    words = [0]*54
    words[1] = 1
    st = exact(11, n, lambda i, j: (rows[i], j), 11, Fixed(n, words))
    assert st["attempts"] == 3 and st["short"] == st["oversize"] == 1
    print("both pivot tails", dict(st))
    # An exactly balanced sample by column, then a forced overflow and a
    # forced empty sample. Failure takes the deterministic multipass path.
    n = 277
    key = lambda i, j: i*n+j
    k = n*n//2
    for which, abc in (("success", (0, 1, 0)), ("sample_overflow", (0, 0, 0)),
                       ("sample_short", (0, 0, n-1)), ("miss", (1, 0, 0))):
        st = exact(n, n, key, k, trials(n, (0,)*4+abc+(0,)*3))
        print("bracket", which, dict(st))
        assert st["rounds"] == 1
        if which == "success":
            assert st["fallback"] == 0
        else:
            assert st[which] == st["fallback"] == 1
    st = exact(n, n, key, n*n//128+1, trials(n, (0,)*6+(n-1,)+(0,)*3))
    assert st["wide"] == st["fallback"] == 1
    print("bracket too wide", dict(st))
    # Ties in numeric costs and a short final quota batch. One tape only.
    n = 53
    q = [0, 53, 7, 3, 11, 52, 0, 1]*23
    key = lambda i, j: (abs(i//4-j), -j)
    coin = Fixed(n, [0]*24)
    st = batches(n, q, key, coin)
    assert coin.used == 24 and st["batches"] >= 40
    print("row batches", dict(st))


def arithmetic():
    # Verify both inclusive order statistics and rejection criterion
    # against an exactly ordered stream with inherited endpoints.
    u, n = 315, 223
    size = u+n
    p = _prime(n)
    key = lambda i, j: i*n+j
    cells = lambda: product(range(u), range(n))
    count = 0
    for low, high in ((0, u*n-1), (400, u*n-700), (6023, u*n-21567)):
        length = high-low+1
        assert length > 64*size
        for rank in (1, 3, length//2, length-1, length):
            for abc in ((0, 1, 0), (1, 37, 9), (173, 23, 51)):
                st = Counter()
                b = _bracket(cells, key, u, n, size, length, rank, low, high,
                             p, abc, st)
                if b is not None:
                    l, r, before, keep = b
                    assert before == l and keep == r-l+1
                    assert low <= l <= low+rank-1 <= r <= high
                    assert keep*keep*n <= 36*length*length
                    count += 1
    assert count >= 35
    print("brackets checked", count, "of", 45)
    # Small fallback buffers, arbitrary global extensions and last partial chunks.
    checks = 0
    for m, n in product(range(1, 10), repeat=2):
        key = lambda i, j: (abs(2*i-3*j), j, i)
        keys = sorted(key(i, j) for i, j in product(range(m), range(n)))
        for size in (1, 2, 5, m+n):
            for k, x in enumerate(keys, 1):
                assert _fallback_rank(m, n, key, k, size) == x
                checks += 1
    print("fallback ranks", checks)


def stress():
    rng = Random(287633)
    for n in (1, 2, 3, 7, 41, 129, 157, 313):
        for _ in range(9):
            m = rng.randrange(1, 2*n+2)
            offset = [rng.randrange(2*n) for _ in range(n)]
            key = lambda i, j: ((i//2-j)**2+offset[j], i, -j)
            q = [rng.randrange(n+1) for _ in range(m)]
            batches(n, q, key, rng)
            for k in (0, 1, min(n, m), m*n//3, m*n):
                exact(m, n, key, k, rng)
    print("row workloads", 72, "global workloads", 360)
    assert list(stream_quotas(0, None, [0, 0])) == []
    assert list(stream_global(0, 0, None, 0)) == []
    for bad in [stream_global(2, 3, None, 7), stream_global(2, 2, None, True),
                stream_quotas(1, None, [2]), stream_quotas(0, None, [-1]),
                stream_quotas(-1, None, [])]:
        try:
            next(bad)
        except ValueError:
            continue
        raise AssertionError("invalid request accepted")
    print("malformed requests rejected", 5)


def large():
    # More than 36 million cells, no reference table and no output storage.
    # The alphabet of a full prime row is sampled at fixed column offsets.
    # Scores are consecutive integers. The constant last reporter makes
    # streaming order deterministic, so the output is checked online.
    n = _prime(6050)
    k = n*n//2
    coin = trials(n, (0,)*4+(0, 1, 0)*2)
    st = Counter()
    key = lambda i, j: i*n+j
    count = 0
    for i, j in stream_global(n, n, key, k, rng=coin, stats=st):
        assert key(i, j) == count
        count += 1
    assert count == k and coin.used == 54 and st["rounds"] == 2
    assert st["attempts"] == 1 and st["fallback"] == 0
    print("two refinements", n, n, dict(st))


if __name__ == "__main__":
    start = perf_counter()
    paths()
    arithmetic()
    stress()
    if "--full" in argv:
        large()
    print("OK", round(perf_counter()-start, 3), "s")
