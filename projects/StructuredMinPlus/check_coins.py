"""Finite checks for the restricted randomness lower bound.

For every tested chain construct a matrix on which that particular chain
incurs the claimed cost. A different matrix charges the average chain length.
"""
from collections import Counter
from itertools import product
from random import Random
from time import perf_counter

from short_seed import _labels, _prime
from streaming import stream_report
from threshold import report


def chain(p, labels):
    n = len(labels)
    c = list(range(n))
    layers = []
    while p > 1 and len(c) > 1:
        p //= 2
        delta = [j for j in c if labels[j] >= p]
        c = [j for j in c if labels[j] < p]
        layers.append(delta)
    return layers, c


def verify(p, labels):
    n = len(labels)
    layers, last = chain(p, labels)
    lengths = [len(d) for d in layers]
    st = Counter()
    ordinary = lambda i, j: j
    one_full = lambda i, j: i == 0
    out = report(n, n, ordinary, one_full, _schedule=(p, labels), stats=st)
    assert sum(map(len, out)) == n
    # Independent of column order. Singleton and empty sets do not split.
    entered = n
    widths = 0
    for d in lengths:
        widths += entered
        entered -= d
    assert st["node_cols"] == widths+len(last)
    if 2*len(last) >= n:
        target = last[0]
        st = Counter()
        out = report(n, n, lambda i, j: (j != target, j), lambda i, j: j == target,
                     _schedule=(p, labels), stats=st)
        assert out == [[target] for _ in range(n)]
        assert 2*st["leaf_tests"] >= n*n
        return 1, 0, 0
    remain = n
    tau = 0
    while 2*remain >= n:
        remain -= lengths[tau]
        tau += 1
    assert 2*widths >= n*tau
    keylist = [-1]*n
    for index, delta in enumerate(layers+[last]):
        for j in delta:
            keylist[j] = index
    assert min(keylist) >= 0
    st = Counter()
    out = report(n, n, lambda i, j: (keylist[j], j), one_full,
                 _schedule=(p, labels), stats=st)
    assert out == [list(range(n))]+[[] for _ in range(n-1)]
    assert st["covered"] == 0
    assert st["peel_width"] == sum(x*(x+1)//2 for x in lengths)
    assert 8*tau*st["peel_width"] >= n*n
    return 0, 1, tau


def main():
    start = perf_counter()
    checks, large, small, maxtau = 0, 0, 0, 0
    for n in (2, 3, 5, 7):
        p = _prime(n)
        for a in product(range(p), repeat=4):
            w, s, t = verify(p, _labels(p, n, a))
            checks += 1
            large += w
            small += s
            maxtau = max(maxtau, t)
    print("all cubics on 2,3,5,7 columns", checks, "wide and narrow", large, small)
    # Non-geometric and stagnant sample schedules. An arbitrary cutoff
    # is sufficient for this combinatorial statement.
    other = 0
    for n in range(2, 8):
        for labels in product((0, 1, 3, 9), repeat=n):
            w, s, t = verify(16, labels)
            maxtau = max(maxtau, t)
            other += 1
    rng = Random(61429)
    for n in (17, 37, 83, 139):
        for _ in range(36):
            p = 2**25
            labels = [rng.getrandbits(rng.randrange(26)) for j in range(n)]
            w, s, t = verify(p, labels)
            maxtau = max(maxtau, t)
            other += 1
    print("general schedules", other, "largest crossing depth", maxtau)
    # Constant-polynomial branch of the streaming implementation.
    n = 91
    calls = 0

    def hit(i, j):
        nonlocal calls
        calls += 1
        return j == 0

    assert list(stream_report(n, n, lambda i, j: j, hit, coefficients=(0,)*4)) == [
        (i, 0) for i in range(n)]
    assert calls == n*n
    print("constant scan", calls)
    print("OK", round(perf_counter()-start, 3), "s")


if __name__ == "__main__":
    main()
