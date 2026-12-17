"""Reference comparisons for QUOTAS.md. No input files or third-party code."""
from collections import Counter
from itertools import permutations, product
from random import Random
from time import perf_counter

from quotas import report, _falling


def run(a, n, q, masks=(), *, direct=False):
    denied = [set() for _ in q]
    for r, c in masks:
        denied[r].add(c)
    stats = Counter()
    key = lambda i, j: (a[i][j], j)
    if direct:
        assert not masks and min(q) > 0
        got = _falling(list(range(len(q))), list(range(n)), q, key, stats, bytearray(n))
        stats["groups"], stats["inflated"] = 1, sum(q)
    else:
        got = report(n, lambda i, j: a[i][j], q, iter(masks), stats)
    for i, k in enumerate(q):
        want = sorted((c for c in range(n) if c not in denied[i]),
                      key=lambda c: key(i, c))[:k]
        assert sorted(got[i]) == sorted(want), (i, n, q, a[i], got[i], want)
    assert stats["mass"] <= 2*stats["inflated"]
    assert stats["replayed"] <= stats["dropped"] <= stats["groups"]*n
    assert stats["width"] <= stats["groups"]*n+3*stats["mass"]
    assert stats["prefix_visits"] <= 4*stats["mass"]
    assert stats["candidate_cells"] <= 40*stats["mass"]
    return stats


def generate(m, n, rng):
    # Leftmost TM is exactly inclusion of inversions under stable row order.
    rank = list(range(n))
    rng.shuffle(rank)
    table = []
    for _ in range(m):
        for _ in range(rng.randrange(2*n+1)):
            if n < 2:
                break
            j = rng.randrange(n-1)
            if rank[j] < rank[j+1]:
                rank[j], rank[j+1] = rank[j+1], rank[j]
        row = [0]*n
        last = -1
        v = 0
        for c in rank:
            v += last > c or rng.randrange(3) == 0
            row[c], last = v, c
        table.append(row)
    return table


def batch(seed, count):
    rng = Random(seed)
    counters = Counter()
    for i in range(count):
        mode = i % 6
        if i % 3 == 0:
            m, n = rng.randrange(1, 18), rng.randrange(32, 480)
        else:
            m, n = rng.randrange(8, 71), rng.randrange(2, 65)
        if i % 4 == 0:
            # Also test wide inputs with many short-lived stack levels.
            centers = sorted(rng.randrange(n) for _ in range(m))
            a = [[(j-x)**2 for j in range(n)] for x in centers]
        else:
            a = generate(m, n, rng)
        q = sorted([rng.randint(1, min(n, 1+i%9)) for _ in a], reverse=True)
        masks = []
        if mode == 1:
            q.reverse()
        elif mode == 2:
            q = [rng.randint(0, n+3) for _ in a]
            masks = [(r, c) for r in range(m) for c in range(n)
                     if rng.randrange(5) == 0]
        elif mode == 3:
            q = [q[-1]]*m
        elif mode == 4:
            # Disjoint holes on the best columns, falling augmented demand.
            masks = [(r, c) for r in range(m)
                     for c in sorted(range(n), key=a[r].__getitem__)[:q[r]//2]]
            q = [k-k//2 for k in q]
        rng.shuffle(masks)
        st = run(a, n, q, masks, direct=mode == 5)
        counters.update(st)
        counters.update(tests=1, cells=m*n, holes=len(masks),
                        ties=int(any(len(set(row)) < n for row in a)))
    return dict(counters)


def exhaustive():
    count = 0
    for n, m in [(4, 2), (3, 3)]:
        ranks = list(permutations(range(n)))
        inv = {p: {(i, j) for i in range(n) for j in range(i+1, n) if p[i] > p[j]}
               for p in ranks}
        for a in product(ranks, repeat=m):
            if any(not inv[x] <= inv[y] for x, y in zip(a, a[1:])):
                continue
            for q in product(range(n+1), repeat=m):
                run(a, n, q)
                count += 1
    # Exhaust both cells and quotas on every two-row, binary 2x3 TM input.
    for flat in product(range(2), repeat=6):
        a = [flat[:3], flat[3:]]
        if any(a[0][p] > a[0][j] and a[1][p] <= a[1][j]
               for p in range(3) for j in range(p+1, 3)):
            continue
        for mask in range(64):
            holes = [divmod(t, 3) for t in range(6) if mask >> t & 1]
            for q in product(range(4), repeat=2):
                run(a, 3, q, holes)
                count += 1
    return count


def main():
    t = perf_counter()
    print("exhaustive", exhaustive())
    print("random", batch(271217, 960))
    for m, n in [(0, 0), (0, 13), (7, 0), (31, 1), (256, 2304), (1024, 513)]:
        a = [[(j*m-i*n)**2 for j in range(n)] for i in range(m)]
        q = [min(n, m//(i+1)) for i in range(m)]
        print("shape", m, n, run(a, n, q))
    # Ineligible pop on a rising quota: the first row drops col 0,
    # which is required in the last row. See FAILED.md.
    a = [[2, 1, 0, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]]*2
    wrong = _falling([0, 1], list(range(13)), [1, 3],
                     lambda i, j: (a[i][j], j), Counter(), bytearray(13))
    assert 0 not in wrong[1]
    run(a, 13, [1, 3])
    rejected = 0
    for n, q, h in [(-1, [], []), (2, [-1], []), (2, [True], []),
                    (3, [1], [(1, 0)]), (3, [2], [(0, -1)]),
                    (2, [1], [(0, 1), (0, 1)])]:
        try:
            report(n, lambda i, j: 0, q, h)
        except ValueError:
            rejected += 1
    assert rejected == 6
    print("rejected", rejected, "elapsed", round(perf_counter()-t, 3))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
