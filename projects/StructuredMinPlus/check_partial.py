"""Compare the completion criterion with exhaustive extension of top orders."""
from itertools import combinations, permutations, product
from random import Random
from sys import argv

from partial import column_runs, completed_key
from stream_select import stream_global, stream_quotas
from streaming import stream_report


def crossing(profile, pairs):
    """Direct pair test without using a total extension."""
    for a, b in pairs:
        right = False
        for row in profile:
            if a not in row and b not in row:
                continue
            if a not in row or (b in row and row.index(b) < row.index(a)):
                right = True
            elif right:
                return False
    return True


def masks_are_universal(mask):
    """An independent check via the intervals of nonempty columns."""
    cols = sorted(set().union(*mask))
    lo = hi = 0
    for row in mask:
        if not row:
            continue
        a, b = cols.index(min(row)), cols.index(max(row))
        if a < lo or b < hi or b-a+1 != len(row):
            return False
        lo, hi = a, b
    return True


def table(profile, n):
    m = len(profile)
    runs = [[] for _ in range(n)]
    rank = {}
    for i, row in enumerate(profile):
        for t, j in enumerate(row):
            rank[i, j] = (t, i, j)
            c = runs[j]
            if c and c[-1][1] == i:
                c[-1] = (c[-1][0], i+1)
            else:
                c.append((i, i+1))
    last, counts, total = column_runs(m, runs)
    assert counts == [len(row) for row in profile] and total == len(rank)
    # Raises KeyError if any operation ever reads an undefined entry.
    key = completed_key(last, lambda i, j: rank[i, j])
    order = [tuple(sorted(range(n), key=lambda j: key(i, j))) for i in range(m)]
    for i, row in enumerate(profile):
        assert order[i][:len(row)] == row
    assert len({key(i, j) for i in range(m) for j in range(n)}) == m*n
    return order, last, key, rank


def exhaustive(m, n, exercise):
    pairs = list(combinations(range(n), 2))
    tops = [t for h in range(n+1) for t in permutations(range(n), h)]
    # An extension exists iff some path of completed orders has a
    # nondecreasing inversion set. Do not use the history construction here.
    extensions = {t: [] for t in tops}
    for row in permutations(range(n)):
        inv = sum(1 << k for k, (a, b) in enumerate(pairs)
                  if row.index(a) > row.index(b))
        for h in range(n+1):
            extensions[row[:h]].append(inv)
    universal = {}
    yes = count = 0
    rng = Random(91725)
    for profile in product(tops, repeat=m):
        count += 1
        feasible = [0]
        for row in profile:
            feasible = [v for v in extensions[row] if any((u & v) == u for u in feasible)]
        ok = crossing(profile, pairs)
        assert bool(feasible) == ok, profile
        order, last, key, rank = table(profile, n)
        assert crossing(order, pairs) == ok
        mask = tuple(frozenset(row) for row in profile)
        partial_tm = all(row.index(b) > row.index(a) or other.index(b) < other.index(a)
                         for row, other in combinations(profile, 2) for a, b in pairs
                         if a in row and b in row and a in other and b in other)
        universal[mask] = universal.get(mask, True) and (ok or not partial_tm)
        if not ok:
            continue
        yes += 1
        if exercise:
            q = [rng.randrange(len(row)+1) for row in profile]
            k = rng.randrange(len(rank)+1)
            want = sorted((i, j) for i, row in enumerate(profile) for j in row[:q[i]])

            def hit(i, j):
                return last(i, j) == i and rank[i, j][0] < q[i]

            assert sorted(stream_report(m, n, key, hit, rng=rng)) == want
            assert sorted(stream_quotas(n, key, q, rng=rng)) == want
            target = sorted(rank, key=rank.__getitem__)[:k]
            assert sorted(stream_global(m, n, key, k, rng=rng)) == sorted(target)
    assert len(universal) == 1 << (m*n)
    for mask, ok in universal.items():
        assert masks_are_universal(mask) == ok
    print(f"{m}x{n} top orders {count}, extendable {yes}, masks {len(universal)}, "
          f"universal {sum(universal.values())}, stream checks {3*yes if exercise else 0}")


def invalid():
    fail = [lambda: column_runs(-1, []),
            lambda: column_runs(2, [[(0, 2), (1, 2)]]),
            lambda: column_runs(3, [[(0, 0)]]),
            lambda: column_runs(3, [[(1, 4)]]),
            lambda: column_runs(3, [[(True, 3)]]),
            lambda: completed_key(lambda r, j: r+1, None)(0, 0),
            lambda: completed_key(lambda r, j: -2, None)(1, 0),
            lambda: completed_key(lambda r, j: False, None)(1, 0)]
    for case in fail:
        try:
            case()
        except ValueError:
            continue
        raise AssertionError("malformed metadata accepted")
    print("rejected metadata", len(fail))


if __name__ == "__main__":
    invalid()
    exhaustive(3, 3, True)
    exhaustive(2, 4, True)
    if "--full" in argv:
        exhaustive(4, 3, True)
