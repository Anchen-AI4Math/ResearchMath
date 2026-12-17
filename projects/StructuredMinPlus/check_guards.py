"""Independent checks of the guarded reporting algorithm, including adaptive stages."""
from collections import Counter
import sys
from itertools import permutations, combinations, product
from math import comb
from random import Random
from time import perf_counter

from check_quotas import generate
from threshold import at_most, report
from samples import select, witnesses


class Forced:
    def __init__(self, *draws):
        self.draws = iter(draws)

    def shuffle(self, a):
        sample = next(self.draws)
        assert len(set(sample)) == len(a)//2
        a[:] = list(sample)+[x for x in a if x not in sample]


def inspect(a, n, limits, rng, right=False, trace=None):
    def key(r, c):
        return a[r][c], -c if right else c

    def hit(r, c):
        return a[r][c] <= limits[r]

    def audit(rows, cols, sample, t, active, before, wins, after, reports):
        degree = {r: sum(hit(r, c) for c in cols) for r in rows}
        eligible = [r for r in rows if degree[r] >= max(1, t-1)]
        assert set(active) <= set(eligible)
        for c in sample:
            assert sorted(reports[c]) == [r for r in rows if hit(r, c)]
        light = [j for j in sample if len(reports[j]) <= t]
        # Rebuild using ALL light columns, including the discarded guards.
        expected = {min(light, key=lambda c: key(r, c)) for r in active} if light else set()
        assert wins == sorted(expected)
        def beats(r, x):
            return all(key(r, x) < key(r, y) for y in light)
        assert after == [x for x in before if any(beats(r, x) for r in active)]
        for x in set(before)-set(after):
            assert sorted(reports[x]) == [r for r in rows if hit(r, x)]
        if trace is not None and len(cols) == n:
            small = [x for x in after if sum(hit(r, x) for r in rows) <= t]
            assert all(any(beats(r, x) for r in eligible) for x in small)
            trace[t] += len(small)
            trace["U"] += t*len(after)
            trace["V"] += t*len(before)

    st = Counter()
    result = report(len(a), n, key, hit, rng=rng, stats=st, audit=audit)
    assert result == [[c for c in range(n) if hit(r, c)] for r in range(len(a))]
    assert st["node_cols"] <= 2*n
    assert st["weighted_before"] <= 2*st["weighted_after"]+2*n
    assert st["peel_width"] <= st["weighted_after"]
    assert st["guard_entries"] <= 2*st["weighted_before"]
    return st


def check_weights(sums, draws, n, d):
    # Root contributions only, summing over draws including skipped stages.
    assert sums.pop("U", 0) <= draws*5*sum(d)
    assert sums.pop("V", 0) <= draws*(n+10*sum(d))


def tiny(m=2):
    count = matrices = 0
    for table in product(permutations(range(4)), repeat=m):
        if any(x[j] < x[i] and y[j] > y[i] for x, y in zip(table, table[1:])
               for i, j in combinations(range(4), 2)):
            continue
        matrices += 1
        for q in product(range(5), repeat=m):
            for second in ((0,), (1,)):
                sums = Counter()
                for first in combinations(range(4), 2):
                    inspect(table, 4, [k-1 for k in q], Forced(first, second), trace=sums)
                    count += 1
                check_weights(sums, 6, 4, q)
                for t, num in sums.items():
                    assert num*3 <= 6*2*sum(k >= max(1, t-1) for k in q)
    print(f"{m}x4 strict TM orders, complete sample paths with quotas", matrices, count)


def exact():
    rng = Random(1871)
    cases = tests = 0
    for _ in range(30):
        m, n = rng.randrange(2, 11), rng.randrange(5, 12)
        a = generate(m, n, rng)
        q = [rng.randrange(-1, max(row)+2) for row in a]
        sums = Counter()
        b = n//2
        for first in combinations(range(n), b):
            inspect(a, n, q, Forced(first, tuple(range(b//2)), tuple(range(b//4))),
                    trace=sums)
            tests += 1
        d = [sum(z <= limit for z in row) for row, limit in zip(a, q)]
        check_weights(sums, comb(n, b), n, d)
        for t, num in sums.items():
            assert num*(b+1) <= comb(n, b)*(n-b)*sum(k >= max(1, t-1) for k in d)
        cases += 1
    print("exact root means, root draws", cases, tests)


def stress():
    rng = Random(172071)
    st = Counter()
    for test in range(600):
        m, n = rng.choice([(3, 307), (108, 11), (27, 37), (19, 63)])
        if test % 3 == 0:
            row = rng.choices(range(9), k=n)
            a = [row]*m
        elif test % 3 == 1:
            a = generate(m, n, rng)
        else:
            shift = rng.choices(range(101), k=n)
            a = [[(abs(j-x)+shift[j])**2 for j in range(n)]
                 for x in sorted(rng.choices(range(n), k=m))]
        st["nonMonge"] += any(a[i][j]+a[i+1][j+1] > a[i][j+1]+a[i+1][j]
                              for i in range(m-1) for j in range(n-1))
        limits = [rng.choice([-1, min(row), max(row), rng.choice(row)]) for row in a]
        # Reverse both axes to obtain the weak rightmost convention.
        for right in (False, True):
            tab = [row[::-1] for row in a[::-1]] if right else a
            cap = limits[::-1] if right else limits
            res = inspect(tab, n, cap, rng, right)
            for k in ("outputs", "peels", "stages", "covered"):
                st[k] += res[k]
            cost = lambda r, j: tab[r][j]
            ref = [[j for j in range(n) if z[j] <= c] for z, c in zip(tab, cap)]
            assert at_most(n, cost, cap, rng=rng, rightmost=right) == ref
            order = lambda r, j: (cost(r, j), -j if right else j)
            qs = [rng.choice([0, 1, 2, 3, 7, n+1, rng.randrange(n)]) for _ in tab]
            ans = select(n, order, qs, rng=rng, guarded=True)
            assert [sorted(z) for z in ans] == [
                sorted(sorted(range(n), key=lambda j: order(i, j))[:k])
                for i, k in enumerate(qs)]
    print("600 matrices, both conventions, reports and quotas", dict(st))

    for _ in range(200):
        a = rng.choices(range(-10, 16), k=rng.randrange(1, 54))
        b = [0]
        for d in sorted(rng.choices(range(-7, 8), k=rng.randrange(35))):
            b.append(b[-1]+d)
        q = rng.choices(range(13), k=len(a)+len(b)-1)
        ans = witnesses(a, b, q, rng=rng, guarded=True)
        for t, k in enumerate(q):
            valid = range(max(0, t-len(b)+1), min(t+1, len(a)))
            assert sorted(ans[t]) == sorted(sorted(valid, key=lambda j: a[j]+b[t-j])[:k])
    print("200 witness cases")


def bad_inputs():
    assert at_most(0, None, [5, 3]) == [[], []]
    assert at_most(3, None, []) == []
    invalid = [lambda: report(-1, 4, None, None), lambda: report(3, True, None, None),
               lambda: at_most(-3, None, []),
               lambda: select(3, None, [1], bounds=[(0, 2)], guarded=True)]
    for f in invalid:
        try:
            f()
        except ValueError:
            continue
        raise AssertionError("invalid input")
    print("empty dimensions and invalid inputs", len(invalid))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    start = perf_counter()
    tiny()
    if "--full" in sys.argv:
        tiny(3)
    exact()
    stress()
    bad_inputs()
    print("seconds", round(perf_counter()-start, 3))
