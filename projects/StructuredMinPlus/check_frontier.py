"""Differential and structural checks for the fifth review."""
from collections import Counter
from itertools import product, permutations
from random import Random
from time import perf_counter

from check_quotas import generate
from frontier import frontier, _Live, _plan


def check(a, n, q, mask=()):
    denied = [set() for _ in q]
    for r, c in mask:
        denied[r].add(c)
    ref = [sorted(range(n), key=row.__getitem__) for row in a]
    seen = set()
    quotas = [min(n, x+len(deny)) if x and len(deny) < n else 0
              for x, deny in zip(q, denied)]
    st = Counter()

    def inspect(r, chosen, cols):
        assert r not in seen and all(x < y for x, y in zip(cols, cols[1:]))
        seen.add(r)
        want = min(n, 2 << (quotas[r]-1).bit_length())
        assert sorted(chosen) == sorted(ref[r][:want]), (q, r, n, chosen, ref[r], cols)

    got = frontier(n, lambda r, c: a[r][c], q, iter(mask), st, inspect)
    assert seen == {i for i, k in enumerate(quotas) if k}
    for r, k in enumerate(q):
        expected = [j for j in ref[r] if j not in denied[r]][:k]
        assert sorted(got[r]) == sorted(expected), (r, q, got[r], expected)
    P = st["anchor_mass"]
    assert P <= 2*sum(quotas)
    assert st["awarded"] <= n*st["layers"]
    assert st["candidate_width"] == st["awarded"]+st["boundary"]
    assert st["boundary"] <= 8*P
    assert st["visited"] <= st["awarded"]+st["boundary"]
    assert st["prefix_cost"] <= 12*P
    assert st["layers"] <= st["strahler"] <= len(seen).bit_length()
    return st


def batch(seed, size):
    rng, stats = Random(seed), Counter()
    for i in range(size):
        m = rng.randrange(5, 56)
        n = rng.randrange(9, 116)
        if i % 4 == 0:
            centers = sorted(rng.randrange(n) for _ in range(m))
            a = [[(j-x)**2 for j in range(n)] for x in centers]
        elif i % 4 == 1:
            row = rng.choices(range(n//3+1), k=n)
            a = [row]*m
        else:
            a = generate(m, n, rng)
        q = [rng.randint(1, 1 << rng.randrange(n.bit_length())) for _ in range(m)]
        mask = []
        if i % 5 == 0:
            mask = [(r, c) for r in range(m) for c in range(n) if rng.randrange(11) == 0]
            rng.shuffle(mask)
        elif i % 5 == 1:
            q = [rng.choice([0, 1, 1, 2, n+1]) for _ in range(m)]
            mask = [(r, c) for r in range(m) for c in range(n)
                    if r == 2 or c == 1 and not r % 3]
        elif i % 5 == 2:
            q = [min(n, (r+1) & -(r+1)) for r in range(m)]
        st = check(a, n, q, mask)
        stats.update(st)
        stats.update(tests=1, cells=m*n, holes=len(mask),
                     ties=int(any(len(set(row)) < n for row in a)),
                     multiple=int(st["layers"] > 1))
    return dict(stats)


def schedules():
    count = 0
    for length in range(1, 10):
        for p in product([1, 2, 4], repeat=length):
            layers, s = _plan(p)
            assert len(layers) <= min(s, 3)
            active = set()
            for layer in layers:
                now = set()
                for root, a, b, left, right in layer:
                    assert root in left+right
                    assert all(p[x] >= p[y] for x, y in zip(left, left[1:]))
                    assert all(p[x] <= p[y] for x, y in zip(right, right[1:]))
                    assert a == -1 or a in active and p[a] >= 2*p[root]
                    assert b == length or b in active and p[b] >= 2*p[root]
                    assert p[root] == max(p[a+1:b])
                    for i in left+right:
                        assert a < i < b and i not in active and i not in now
                        now.add(i)
                active.update(now)
            assert len(active) == length
            count += 1
    return count


def successor():
    rng = Random(717)
    steps = 0
    for n in list(range(1, 67))+[127, 128, 129, 1023, 1024, 1025, 4099]:
        for pattern in range(3):
            live, free, order = _Live(n), list(range(n)), list(range(n))
            if pattern == 1:
                order.reverse()
            if pattern == 2:
                rng.shuffle(order)
            for c in order:
                live.delete(c)
                free.remove(c)
                for x in [c, rng.randrange(n+1)]:
                    assert live.first(x) == next((i for i in free if i >= x), n)
                    steps += 1
    return steps


def exhaustive():
    count = 0
    # All stable 3-row orders on three columns, plus all binary 2x3 masks.
    ranks = list(permutations(range(3)))
    inv = {p: {(i, j) for i in range(3) for j in range(i+1, 3) if p[i] > p[j]}
           for p in ranks}
    for a in product(ranks, repeat=3):
        if inv[a[0]] <= inv[a[1]] <= inv[a[2]]:
            for q in product(range(4), repeat=3):
                check(a, 3, q)
                count += 1
    for flat in product(range(2), repeat=6):
        a = [flat[:3], flat[3:]]
        if any(a[0][p] > a[0][j] and a[1][p] <= a[1][j]
               for p in range(3) for j in range(p+1, 3)):
            continue
        for mask in range(64):
            holes = [divmod(t, 3) for t in range(6) if mask >> t & 1]
            for q in product(range(4), repeat=2):
                check(a, 3, q, holes)
                count += 1
    return count


def stairs(L):
    # A falling staircase, then a higher separator, repeated L times.
    q = ([1 << j for j in reversed(range(L+1)) for _ in range(1 << (L-j))]
         + [2 << L])*L
    n = sum(q)
    stats = Counter()
    answer = frontier(n, lambda r, c: (c-r)**2, q, stats=stats)
    for r, k in enumerate(q):
        # A truncated parabola selects consecutive nearest indices.
        start = min(n-k, max(0, r-k//2))
        assert sorted(answer[r]) == list(range(start, start+k))
    assert stats["layers"] == stats["strahler"] == 2
    print("stair", L, len(q), n, stats["candidate_width"], stats["jobs"])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    start = perf_counter()
    print("successors", successor(), "schedules", schedules(), flush=True)
    print("exhaustive", exhaustive(), flush=True)
    print("random", batch(172001, 640), flush=True)
    for L in (2, 4, 6, 8):
        stairs(L)
    for m, n in [(0, 0), (9, 0), (0, 8), (72, 1)]:
        check([[0]*n for _ in range(m)], n, [2]*m)
    rejected = 0
    for n, q, h in [(-1, [], []), (2, [-1], []), (2, [True], []),
                    (3, [1], [(1, 0)]), (3, [2], [(0, -1)]),
                    (2, [0], [(0, 1), (0, 1)])]:
        try:
            frontier(n, lambda i, j: 0, q, h)
        except ValueError:
            rejected += 1
    assert rejected == 6
    print("rejected", rejected, "seconds", round(perf_counter()-start, 3))
