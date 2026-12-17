"""Exact finite checks of sampling estimates and differential tests."""
from collections import Counter
from itertools import combinations, product
from random import Random
from time import perf_counter

from check_quotas import generate
from samples import select, witnesses, _split


def moments():
    cases = pairs = 0
    for n in range(2, 14):
        b = n//4
        for q in range(2, n+1):
            k = (q+1)//2
            if k > b:
                continue
            cases += 1
            cnt = retry = rank = backup = 0
            ids = range(1, n+1)
            for s in combinations(ids, b):
                for t in combinations([j for j in ids if j not in s], b):
                    x, y = s[k-1], t[k-1]
                    assert max(x, y) >= q
                    cnt += 1
                    rank += x
                    retry += x < q
                    backup += y*(x < q)
            pairs += cnt
            assert rank*(b+1) == cnt*k*(n+1)
            assert backup <= 4*k*cnt
            assert k*retry*n <= cnt*(q-1)*b
            assert 6*k*(cnt+retry) <= 5*q*cnt
    # At n=4, q=2 a retry implies y is uniform on {2,3,4}.
    # Its conditional mean 3 exceeds the unconditional mean 5/2.
    assert cases == 26 and pairs == 277352
    print("uniform sample cases, ordered pairs", cases, pairs)


def compare(a, n, q, seed, bounds=None, both=False):
    m = len(q)
    spans = [(0, n)]*m if bounds is None else bounds
    want = [sorted(sorted(range(lo, hi), key=a[i].__getitem__)[:q[i]])
            for i, (lo, hi) in enumerate(spans)]

    def cost(r, j):
        assert spans[r][0] <= j < spans[r][1]
        return a[r][j]

    st = Counter()
    got = select(n, cost, q, rng=Random(seed), stats=st, bounds=bounds)
    assert [sorted(v) for v in got] == want, (seed, q, bounds, got, want)
    assert st["width"] <= 2*n and st["report_width"] <= 2*st["width"]
    if both:
        st2 = Counter()
        plain = select(n, cost, q, rng=Random(seed), stats=st2, certify=False)
        assert [sorted(v) for v in plain] == want
        for k in ("width", "demand", "retries", "reported", "depth"):
            assert st[k] == st2[k]
    return st


def exhaustive():
    matrices = tests = 0
    for x, y in product(product(range(2), repeat=4), repeat=2):
        if any(x[i] > x[j] and y[i] <= y[j] for i, j in combinations(range(4), 2)):
            continue
        matrices += 1
        for q in product(range(6), repeat=2):
            compare([x, y], 4, q, tests)
            tests += 1
    print("binary 2-by-4 leftmost TM, quota vectors tested", matrices, tests)


def random_cases():
    rng = Random(170617)
    totals = Counter()
    for n in range(101):
        s, t = _split(n, rng)
        assert len(s) == len(t) == n//4 and s == sorted(set(s)) and t == sorted(set(t))
        assert not set(s).intersection(t) and all(0 <= j < n for j in s+t)
    for trial in range(800):
        m, n = rng.choice([(4, 271), (91, 13), (12, 32), (31, 65)])
        if trial % 2:
            a = generate(m, n, rng)
        else:
            centers = sorted(rng.choices(range(n), k=m))
            shift = rng.choices(range(20), k=n)
            a = [[abs(j-x)+shift[j] for j in range(n)] for x in centers]
        quotas = [rng.choice([0, 1, 2, 3, 5, 8, 17, n+2, rng.randrange(n+1)])
                  for _ in a]
        violates = any(a[r][j]+a[r+1][j+1] > a[r+1][j]+a[r][j+1]
                       for r in range(m-1) for j in range(n-1))
        totals["non_Monge"] += violates
        totals["ties"] += any(len(set(row)) < n for row in a)
        st = compare(a, n, quotas, trial, both=True)
        totals["retries"] += st["retries"]
        totals["rescans"] += st["rescans"]
        totals["cells"] += m*n
        ends = sorted(rng.choices(range(n+1), k=m), reverse=True)
        bounds = [(0, h) if trial % 4 < 2 else (h, n) for h in ends]
        st = compare(a, n, quotas, trial, bounds)
        totals["short"] += st["short"]
    assert min(totals.values()) > 0
    print("800 full + 800 interval cases", dict(totals))

    for t in range(400):
        n, l = rng.randint(1, 65), rng.randint(1, 49)
        a = rng.choices(range(-35, 36), k=n)
        b = [0]
        for d in sorted(rng.choices(range(-4, 5), k=l-1)):
            b.append(b[-1]+d)
        q = rng.choices(range(min(l, n)+4), k=n+l-1)
        sol = witnesses(a, b, q, rng=rng)
        for u, found in enumerate(sol):
            legal = range(max(0, u-l+1), min(u+1, n))
            expected = sorted(legal, key=lambda j: a[j]+b[u-j])[:q[u]]
            assert sorted(found) == sorted(expected)
    print("400 convex witness arrays")


def reject():
    assert select(0, None, [0, 2]) == [[], []] and select(8, None, []) == []
    # The first sample hits column 0. The second must correct its rank.
    class Fixed:
        @staticmethod
        def shuffle(xs):
            pass

    st = {}
    assert sorted(select(4, lambda i, j: j, [2], rng=Fixed(), stats=st)[0]) == [0, 1]
    assert st["retries"] == 1
    try:
        witnesses([0], [0], [1], bounds=[(0, 0)])
    except TypeError:
        pass
    else:
        raise AssertionError("witness mask injection")
    bad = [lambda: select(-1, None, []), lambda: select(3, None, [True]),
           lambda: select(1, None, [-1]), lambda: select(4, None, [], bounds=[(0, 4)]),
           lambda: select(3, None, [0], bounds=[(2, 1)]),
           lambda: select(3, None, [1], bounds=[(0, 4)]),
           lambda: witnesses([], [0], []), lambda: witnesses([2], [0, 1, 0], [1]*3),
           lambda: witnesses([1], [2], [-1])]
    for run in bad:
        try:
            run()
        except ValueError:
            continue
        raise AssertionError("accepted invalid input")
    print("forced retry, empty cases and invalid inputs", 1+len(bad))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    start = perf_counter()
    moments()
    exhaustive()
    random_cases()
    reject()
    print("seconds", round(perf_counter()-start, 3))
