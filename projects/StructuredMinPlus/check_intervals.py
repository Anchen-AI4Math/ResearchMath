"""Independent checks for partial matrices with contiguous columns."""
from collections import Counter
from itertools import combinations, permutations, product
from random import Random
from sys import argv

from check_partial import crossing
from check_stream_select import Fixed
from column_intervals import ColumnIntervals, _Layout
from short_seed import _prime
from threshold import ReportLimitExceeded


def rectangle_test(full):
    total = 0
    heights = [*range(1, 25), 33] + ([47, 63, 64, 65, 110, 127, 128, 129] if full else [])
    for m in heights:
        bounds = [(a, b) for a in range(m+1) for b in range(a, m+1)]
        for depth in [2, 3, 6, 20]:
            obj = _Layout(m, bounds, depth)
            fan = 1 << max(1, ((m-1).bit_length()+depth-1)//depth)
            for pad in (False, True):
                by_col = [[] for _ in bounds]
                work = row_work = 0
                for a, b, cols, blank in obj.rectangles(pad):
                    assert cols and 0 <= a < b <= m
                    assert all(u < v for u, v in zip(cols, cols[1:]))
                    assert pad or not blank
                    row_work += b-a
                    work += len(cols)
                    for j in cols:
                        by_col[j].append((a, b, blank))
                for (lo, hi), parts in zip(bounds, by_col, strict=True):
                    i = 0 if pad else lo
                    for a, b, blank in sorted(parts):
                        assert a == i
                        assert (b <= lo or hi <= a) if blank else (lo <= a and b <= hi)
                        i = b
                    assert i == (m if pad else hi)
                assert row_work <= 2*depth*m*fan*fan
                assert work <= 6*depth*len(bounds)
                total += len(bounds)
    print("all interval positions and padding modes", total)


def enumerate_three(full):
    n = m = 3
    tops = [row for t in range(n+1) for row in permutations(range(n), t)]
    systems = incompatible = pairs = calls = 0
    rng = Random(651223)
    for rows in product(tops, repeat=m):
        if any(j not in rows[1] for j in set(rows[0]) & set(rows[2])):
            continue
        if any(row.index(b) < row.index(a) and other.index(a) < other.index(b)
               for row, other in combinations(rows, 2) for a, b in combinations(range(n), 2)
               if a in row and b in row and a in other and b in other):
            continue
        systems += 1
        if not crossing(rows, list(combinations(range(n), 2))):
            incompatible += 1
        bounds = []
        for j in range(n):
            where = [i for i in range(m) if j in rows[i]]
            bounds.append((min(where), max(where)+1) if where else (1, 1))

        def key(i, j):
            return rows[i].index(j), i, j

        inst = ColumnIntervals(m, bounds, key)
        assert inst.capacity == tuple(map(len, rows))
        ordered = sorted(((i, j) for i, row in enumerate(rows) for j in row),
                         key=lambda xy: key(*xy))
        assert inst.total == len(ordered)
        quotas = (product(*(range(len(row)+1) for row in rows)) if full
                  else [tuple(rng.randrange(len(row)+1) for row in rows)])
        for q in quotas:
            want = sorted((i, j) for i, row in enumerate(rows) for j in row[:q[i]])
            assert sorted(inst.report(lambda i, j: rows[i].index(j) < q[i], rng=rng)) == want
            assert sorted(inst.quotas(q, rng=rng)) == want
            pairs += 1
        for k in (range(inst.total+1) if full else [rng.randrange(inst.total+1)]):
            assert sorted(inst.global_best(k, rng=rng)) == sorted(ordered[:k])
            calls += 1
    assert incompatible > 0
    print("3x3 interval systems", systems, "no blank-last completion", incompatible,
          "report/quota workloads each", pairs, "global ranks", calls)


def random_cases(full):
    rng = Random(238092)
    tests = 0
    for _ in range(160 if full else 25):
        m = rng.choice((1, 7, 24, 63, 71, 139, 271))
        n = rng.choice((1, 7, 33, 64, 131, 251, 307))
        t = rng.randrange(2)
        offsets = [rng.randrange(-n, n+1) for j in range(n)]
        shifts = sorted(rng.choices(range(n+1), k=m))
        bounds = [(0, m) if rng.randrange(6) == 0 else
                  tuple(sorted(rng.choices(range(m+1), k=2))) for j in range(n)]

        def key(i, j):
            a, b = bounds[j]
            assert a <= i < b, "read blank key"
            return abs(shifts[i]-j)+offsets[j], i, -j if t else j

        def hit(i, j):
            return key(i, j)[0] <= i-m//2

        inst = ColumnIntervals(m, bounds, key, depth=rng.choice((2, 3, 5, 6)))
        rows = [sorted([j for j, (lo, hi) in enumerate(bounds) if lo <= i < hi],
                       key=lambda j: key(i, j)) for i in range(m)]
        q = [rng.choice((0, len(row), rng.randrange(len(row)+1))) for row in rows]
        all_cells = [(i, j) for i, row in enumerate(rows) for j in row]
        truth = sorted(all_cells, key=lambda x: key(*x))
        w = (_prime(n)-1).bit_length()
        stats = Counter()
        assert sorted(inst.report(hit, rng=rng, stats=stats)) == sorted(
            (i, j) for i, j in all_cells if hit(i, j))
        assert stats["bits"] == (4*w if truth else 0)
        stats = Counter()
        assert sorted(inst.quotas(q, rng=rng, stats=stats)) == sorted(
            (i, j) for i, row in enumerate(rows) for j in row[:q[i]])
        assert stats["bits"] == (24*(w+5) if sum(q) else 0)
        assert stats["batches"] <= 1+sum(q)//n
        for k in {0, min(1, len(truth)), min(m, len(truth)), len(truth)//2, len(truth)}:
            stats = Counter()
            assert sorted(inst.global_best(k, rng=rng, stats=stats)) == sorted(truth[:k])
            assert stats["bits"] == (54*(w+6) if k else 0)
        tests += 1
    print("seeded rectangular instances", tests)


def rejections():
    # Top-ranked columns are absent in many rows. The pivotal child can
    # contain only blanks. It must still supply an exact full-order pivot.
    inst = ColumnIntervals(4, [(0, 0)]*3+[(1, 4)]*5+[(0, 2)]*4,
                           lambda i, j: (j, i))
    st = Counter()
    tape = [0, 0, 0, 0, 0, 1]+[0]*18
    assert sorted(inst.quotas([2, 2, 2, 2], rng=Fixed(12, tape), stats=st)) == [
        (0, 8), (0, 9), (1, 3), (1, 4), (2, 3), (2, 4), (3, 3), (3, 4)]
    assert st["pairs"] >= 4*2
    try:
        inst.layout.capped(inst._entry, lambda i, j: True, (1, 0, 0, 0), 47)
    except ReportLimitExceeded:
        pass
    else:
        raise AssertionError("overflow accepted")
    # Full production cap, followed by one deterministic fallback.
    n = 44000
    inst = ColumnIntervals(1, [(0, 1)]*(n-1)+[(1, 1)], lambda i, j: -j)
    st = Counter()
    assert sorted(inst.quotas([2], rng=Fixed(n, tape), stats=st)) == [(0, n-3), (0, n-2)]
    assert st["fallback"] == st["rejected"] == 1
    # A pivot containing blanks must be rejected by size.
    n = 149
    inst = ColumnIntervals(10, [(1, 10)]*n, lambda i, j: (i, j))
    st = Counter()
    assert sorted(inst.global_best(10, rng=Fixed(n, [0]*54), stats=st)) == [
        (1, j) for j in range(10)]
    assert st["oversize"] == st["rejected"] == st["fallback"] == 1
    bad = [lambda: ColumnIntervals(-1, [], None),
           lambda: ColumnIntervals(1, [(0, 2)], None),
           lambda: ColumnIntervals(1, [(1, 0)], None),
           lambda: ColumnIntervals(1, [(True, 1)], None),
           lambda: ColumnIntervals(1, [(0, 1)], None, depth=1),
           lambda: list(inst.quotas([1]*10)),
           lambda: list(inst.quotas([0])),
           lambda: list(inst.global_best(9*n+1)),
           lambda: list(inst.global_best(False))]
    for f in bad:
        try:
            f()
        except ValueError:
            continue
        raise AssertionError("invalid request accepted")
    for h, spans in ((0, []), (0, [(0, 0)]), (7, []), (9, [(4, 4)])):
        app = ColumnIntervals(h, spans, None)
        assert not list(app.report(None))
        assert not list(app.quotas([0]*h))
        assert not list(app.global_best(0))
    print("blank pivots, quota cap, fallback and invalid inputs", len(bad))


if __name__ == "__main__":
    big = "--full" in argv
    rectangle_test(big)
    rejections()
    enumerate_three(big)
    random_cases(big)
