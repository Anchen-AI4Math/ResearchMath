"""Exact arithmetic checks for the fourth moment and three-wise obstruction.

All mask families in this file are finite. The stage checks charge only
pending light columns during the first M/2 root layers, never a recursive
child, a final direct scan, or the complete cost of the reporter.
"""
from collections import Counter
from itertools import product, combinations
from sys import argv

from short_seed import _labels
from threshold import report


def masks(n):
    assert n > 0 and n & (n-1) == 0
    for a, bit in product(range(n), range(2)):
        yield a, [((a & x).bit_count()+bit) % 2 for x in range(n)]


def threewise():
    n = 16
    rows = [bits for _, bits in masks(n)]
    for i, j, k in combinations(range(n), 3):
        counts = Counter((b[i], b[j], b[k]) for b in rows)
        assert len(counts) == 8 and set(counts.values()) == {4}
    assert all((b[0]+b[1]+b[2]+b[3]) % 2 == 0 for b in rows)
    # T is the number sampled. Its mean is exactly eight.
    fourth = sum((sum(b)-8)**4 for b in rows)
    rhs = len(rows)*(8+3*8**2)
    assert fourth > rhs
    print("all triples on 16 columns uniform, fourth moment and target",
          fourth//len(rows), rhs//len(rows))


def positive():
    checked = tapes = 0
    for p in (2, 3, 5, 7, 11):
        samples = [_labels(p, p, a) for a in product(range(p), repeat=4)]
        tapes += len(samples)
        for k in range(1, p+1):
            for weights in ([1]*p, list(range(p)), [j % 3 + 1 for j in range(p)]):
                cap = max(weights)
                # X_j = weight_j/cap times the indicator of a label below k.
                # The integer table is scaled by L = p*cap, E x_j = k*weight_j.
                L = p*cap
                mean = k*sum(weights)
                sums = [p*sum(w for w, x in zip(weights, sample) if x < k)
                        for sample in samples]
                assert sum(sums) == len(sums)*mean
                lhs = sum((s-mean)**4 for s in sums)
                rhs = len(sums)*(L**3*mean+3*L**2*mean**2)
                assert lhs <= rhs
                for r in (1, L, mean, mean//2+1):
                    assert sum(abs(s-mean) >= r for s in sums)*r**4 <= lhs
                checked += 1
    print("ideal cubic tapes, weighted moment cases", tapes, checked)


def obstruction(h):
    w = 1 << h
    n = w*w
    m = w-1
    key = lambda i, j: (int(j >= w), abs(j//w-(i+1)) if j >= w else 0, j)
    hit = lambda i, j: j < w
    k = m*w
    # Check all ordered pairs of column blocks. Within a block key order
    # is just index order. This check is independent of the sample.
    for a, b in combinations(range(0, n, w), 2):
        wins = [key(i, b) < key(i, a) for i in range(m)]
        assert wins == sorted(wins)
    total_gap = lower = used = 0
    for a, bits in masks(n):
        # A 1 is pending, a 0 belongs to the sample.
        prefix = []
        for i in range(1, w):
            j = i*w
            while j < (i+1)*w and bits[j]:
                prefix.append(j)
                j += 1
        low = a % w
        if low:
            scale = low & -low
            assert sum(bits[:w]) == w//2
            assert len(prefix) == scale*sum(bits[i*w] for i in range(1, w))
            total_gap += len(prefix)
            lower += len(prefix)*(w//2)

        def inspect(rows, cols, sample, t, active, before, guards, after, by_col):
            if low and len(cols) == n and t <= w//2:
                assert len(active) == m and all(j >= w for j in guards)
                assert set(prefix).issubset(after)

        st = Counter()
        # A direct scan in the child leaves exactly one filter/peel level.
        result = report(m, n, key, hit, stats=st, audit=inspect, _schedule=(2, bits))
        assert result == [list(range(w))]*m
        if low:
            assert st["peels"] >= w//2
            assert st["peel_width"] >= len(prefix)*(w//2)
        used += 1
    assert used == 2*n
    assert 4*total_gap == used*m*h
    assert 8*lower == used*k*h
    print("h, masks, K, exact mean light-column charge", h, used, k, lower/used)


if __name__ == "__main__":
    threewise()
    positive()
    for h in range(2, 6 if "--full" in argv else 4):
        obstruction(h)
