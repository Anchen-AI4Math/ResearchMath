"""Oracle calls on two families with the same number of outputs.

No timing comparison. A probe is one call to key or hit. The control
uses exactly the same winner-removal implementation without sampling.
The grids below are deterministic and the random tapes are reproducible.
"""
from collections import Counter
from math import isqrt
from random import Random
from statistics import median
from sys import argv

from adaptive import adaptive_report
from short_seed import _prime
from streaming import stream_report
from threshold import _peel


def case(n, family, rng, algorithm=stream_report):
    g = isqrt(n)
    assert g*g == n and g % 2 == 0
    group = 1 if family == "diagonal" else g
    expected = bytearray(n)
    probes = 0

    def key(i, j):
        nonlocal probes
        probes += 1
        center = i - i % group + group//2
        return abs(j-center), j

    def hit(i, j):
        nonlocal probes
        probes += 1
        return i % group == 0 and i//group == j//group

    def emit(j, i):
        assert i == j-j % group and not expected[j]
        expected[j] = 1

    if rng is None:
        rows = cols = list(range(n))
        layers = 0
        while rows and cols:
            rows, cols = _peel(rows, cols, key, hit, emit)
            layers += 1
        assert not cols and layers == group
    else:
        st = Counter()
        for i, j in algorithm(n, n, key, hit, rng=rng, stats=st):
            emit(j, i)
        assert st["outputs"] == n
        if algorithm is adaptive_report:
            assert st["front_width"] <= n+st["front_hits"]
            assert bool(st["bits"]) == (family == "blocks")
    assert sum(expected) == n
    return probes


class NoBits:
    def getrandbits(self, width):
        raise AssertionError("deterministic phase drew coins")


def verify():
    for m, n in ((0, 0), (9, 0), (0, 14)):
        assert not list(adaptive_report(m, n, None, None, rng=NoBits()))
    for m, n in ((-1, 0), (0, -1), (True, 4)):
        try:
            list(adaptive_report(m, n, None, None))
        except ValueError:
            continue
        raise AssertionError("bad dimensions")
    for m, n, q in ((72, 72, 72), (73, 73, 0), (1, 51, 39), (129, 3, 1)):
        st = Counter()
        out = list(adaptive_report(m, n, lambda i, j: j, lambda i, j: j < q,
                                   rng=NoBits(), stats=st))
        assert len(out) == m*q and sorted(out) == [(i, j) for i in range(m) for j in range(q)]
        assert not st["bits"] and (m != 1 or st["residual_scan"] == n-1)
    rng = Random(82017)
    routes = Counter()
    for t in range(300):
        m, n = rng.randrange(1, 101), rng.randrange(1, 101)
        loc = sorted(rng.choices(range(n), k=m))
        offset = [rng.randrange(-2*n, 2*n) for _ in range(n)]
        rank = [rng.choice([-4*n, 0, 4*n, rng.randrange(-n, n)]) for _ in range(m)]
        def key(i, j):
            return abs(loc[i]-j)+offset[j], j if t % 2 else -j
        def hit(i, j):
            return key(i, j)[0] <= rank[i]
        st = Counter()
        out = list(adaptive_report(m, n, key, hit, rng=rng, stats=st))
        assert sorted(out) == [(i, j) for i in range(m) for j in range(n) if hit(i, j)]
        assert st["bits"] <= 4*(_prime(n)-1).bit_length()
        assert st["front_width"] <= n+st["front_hits"]
        assert st["residual_scan"] <= m+n+st["front_hits"]
        routes["sample" if st["bits"] else "scan" if st["residual_scan"] else "finish"] += 1
    assert len(routes) == 3
    print("adaptive routes", dict(routes))


def main():
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    big = "--full" in argv
    repetitions = 32 if big else 3
    verify()
    print("family,n,K,peel_calls,stream_min,stream_median,stream_max,"
          "adaptive_min,adaptive_median,adaptive_max,tapes")
    for family in ("diagonal", "blocks"):
        for n in ((64, 256, 1024, 4096) if big else (64, 256)):
            ref = case(n, family, None)
            calls = [case(n, family, Random(20261223+t)) for t in range(repetitions)]
            tuned = [case(n, family, Random(20261223+t), adaptive_report)
                     for t in range(repetitions)]
            if family == "diagonal":
                assert all(x == ref for x in tuned)
            print(family, n, n, ref, min(calls), median(calls), max(calls),
                  min(tuned), median(tuned), max(tuned),
                  repetitions, sep=",", flush=True)


if __name__ == "__main__":
    main()
