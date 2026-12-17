"""Small exhaustive checks for VALUATION.md, using exact integers."""
from itertools import product
from time import perf_counter


def vp(x, p):
    if not x:
        return None
    t = 0
    while x % p == 0:
        x //= p
        t += 1
    return t


def feasible(p, k, u, v, z):
    # Examine the middle output of the two-by-two convolution.
    for x, y, s, t in product(range(k+1), repeat=4):
        value = (z[0]*u[x]*v[s] + z[1]*u[x]*v[t] +
                 z[2]*u[y]*v[s] + z[3]*u[y]*v[t])
        if vp(value, p) != min(x+t, y+s):
            return False
    return True


def test():
    total = passed = 0
    for p in (2, 3):
        for u in product(range(1, 2*p+1), repeat=2):
            for v in product(range(1, 2*p+1), repeat=2):
                for z in product(range(p), repeat=4):
                    total += 1
                    if feasible(p, 1, u, v, z):
                        passed += 1
                        assert p == 3
                        assert [vp(x, p) for x in u] == [0, 1]
                        assert [vp(x, p) for x in v] == [0, 1]
                        assert not z[0] and not z[3] and z[1] and z[2]
    assert passed > 0
    print(f"restricted_codes={total} correct={passed}")

    checks = 0
    for p in [2, 3, 5, 7]:
        for k in range(1, p+1):
            for w in product(range(1, p), repeat=k):
                acc = {0}
                free = True
                for weight in w:
                    more = {(a+weight) % p for a in acc}
                    if 0 in more:
                        free = False
                        break
                    acc.update(more)
                if free:
                    assert k < p
                    if k == p-1:
                        assert len(set(w)) == 1
                checks += 1
    print(f"unit_lists={checks}")

    # Tight off-support valuation and the M=1 exception to saturation.
    for k in range(1, 6):
        code = [3**i for i in range(k+1)]
        assert feasible(3, k, code, code, (-3**k, 1, 1, 0))
    assert feasible(3, 1, (1, 3), (1, 6), (3, 1, 1, 3))
    assert not feasible(3, 2, (1, 3, 9), (1, 6, 12), (9, 1, 1, 9))

    # Small tests of the matching size obstruction on irregular supports.
    outputs = 0
    for a, b in [([0, 1, 2], [0, 1, 2]), ([-4, 0, 9], [-8, 1, 5]),
                 ([1, 3], [0, 4, 6]), ([2], [-9, 8])]:
        pairs = {}
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                pairs.setdefault(x+y, []).append((i, j))
        r = max(map(len, pairs.values()))
        for p in (2, 3, 5):
            ok = True
            for X in product(range(3), repeat=len(a)):
                for Y in product(range(3), repeat=len(b)):
                    for match in pairs.values():
                        vals = [X[i]+Y[j] for i, j in match]
                        ok &= vp(sum(p**e for e in vals), p) == min(vals)
                        outputs += 1
            assert ok == (p > r)
    print(f"ordinary_outputs={outputs} edge_cases=7")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    start = perf_counter()
    test()
    print(f"elapsed={perf_counter()-start:.3f}s")
