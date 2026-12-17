"""Independent differential test using verified leftmost TM orderings."""
from collections import Counter
from random import Random
from time import perf_counter

from arbitrary import minima


def check(n, m, i, rng, counts):
    mode, pattern = i % 3, i//3 % 6
    ranking = list(range(m))
    rng.shuffle(ranking)
    thresholds = sorted(rng.randrange(m+1) for _ in range(n))
    a = []
    for r in range(n):
        if mode == 0:
            factor = rng.randrange(1, 23)
            _ = rng.randrange(1, 9)  # Preserve the original seed stream.
            row = [factor*(c-thresholds[r])**2 for c in range(m)]
        elif mode == 1:
            row = [(m-c)*int(c < thresholds[r]) for c in range(m)]
        else:
            # Never remove a previous inversion. Introduce ties only
            # where the stable order still prefers the smaller column.
            for _ in range(rng.randrange(2*m+1)):
                if m < 2:
                    break
                j = rng.randrange(m-1)
                if ranking[j] < ranking[j+1]:
                    ranking[j], ranking[j+1] = ranking[j+1], ranking[j]
            row, last, v = [0]*m, -1, 0
            for c in ranking:
                if last > c or rng.randrange(4) == 0:
                    v += rng.randrange(1, 9)
                row[c], last = v, c
        a.append(row)

    old = [0]*m
    for row in a:
        before = 0
        for c in sorted(range(m), key=row.__getitem__):
            later_beating_c = before >> (c+1)
            assert old[c] & later_beating_c == old[c]
            old[c] = later_beating_c
            before |= 1 << c
    counts["nonMonge"] += any(
        a[r][c]+a[r+1][c+1] > a[r+1][c]+a[r][c+1]
        for r in range(n-1) for c in range(m-1))
    counts["ties"] += any(len(set(row)) < m for row in a)
    masks, ans = [[] for _ in range(m)], []
    for r, row in enumerate(a):
        order = sorted(range(m), key=row.__getitem__)
        k = (rng.randrange(m+1) if pattern == 0 else
             rng.randrange(min(m, 4)+1) if pattern == 1 else 0)
        denied = set(order[:k])
        for c in range(m):
            if (c in denied or
                    pattern == 2 and (r == n//2 or c == m//2) or
                    pattern == 3 and (r == 0 and c%2 == 0 or c == 0 and r%2 == 0) or
                    pattern == 4 and rng.randrange(1+(r^c)%8) == 0 or
                    pattern == 5 and rng.randrange(10) != 0):
                masks[c].append(r)
                denied.add(c)
        ans.append(next((c for c in order if c not in denied), None))
    for mask in masks:
        rng.shuffle(mask)
    h = sum(map(len, masks))
    counts.update(tests=1, cells=n*m, holes=h)
    for gaps in [False, True]:
        stats, seq = Counter(), []

        def holes(c):
            seq.append(c)
            return iter(masks[c])

        got = minima(n, m, lambda r, c: a[r][c], holes, stats, gaps=gaps)
        assert seq == list(range(m)) and got == ans, (i, n, m, mode, pattern, gaps)
        assert stats["slabs"]*max(1, n+m) <= max(1, n+m)+2*h
        assert stats["row_holes_read"] <= h


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    t = perf_counter()
    rng, counts = Random(270317), Counter()
    dims = [(0, 0), (0, 10), (10, 0), (1, 257), (257, 1), (3, 191),
            (191, 3), (31, 57), (57, 31), (55, 89), (89, 55), (32, 33)]
    for i in range(1800):
        n, m = (dims[(i//18) % len(dims)] if i < 432
                else (rng.randrange(1, 45), rng.randrange(1, 45)))
        check(n, m, i, rng, counts)
    print(counts, f"elapsed={perf_counter()-t:.3f}s")
