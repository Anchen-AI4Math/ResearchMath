"""Differential checks for PRODUCT.md. All data generated locally."""

from itertools import accumulate, product
from random import Random
from time import perf_counter

from check import naive
from product_bound import masked_minima, mixed, solve


def matrix_case(n, m, oracle, holes, d):
    visits = [0]*m

    def blocked(c):
        visits[c] += 1
        return iter(holes[c])

    got = masked_minima(n, m, oracle, blocked, d)
    assert max(visits, default=0) <= 4, visits
    allow = [set(range(m)) for _ in range(n)]
    for c, rs in enumerate(holes):
        for r in rs:
            allow[r].remove(c)
    for r in range(n):
        want = min(allow[r], key=lambda c: (oracle(r, c), c), default=None)
        assert want == got[r], (n, m, d, holes, r, want, got[r])


def test_matrix(rng):
    exhaustive = 0
    for bits in range(1 << 12):
        holes = [[r for r in range(3) if bits >> (4*r+c) & 1] for c in range(4)]
        d = max([len(h) for h in holes] +
                [sum(r in h for h in holes) for r in range(3)])
        for fun in [lambda r, c: 0, lambda r, c: abs(r-c),
                    lambda r, c: (c-2*r)**2 + [2, -1, 0, 1][c]]:
            matrix_case(3, 4, fun, holes, d)
            exhaustive += 1
    # Looking just one physical column away from the blocked minimum fails.
    matrix_case(6, 5, lambda r, c: [0, 8, 9, 5, 1][c],
                [[3], [], [], [], []], 1)
    matrix_case(3, 0, None, [], 0)
    matrix_case(0, 3, None, [[], [], []], 0)
    # Monge with many repeated winners and masks aimed at each winner.
    for d in range(1, 10):
        for m in [3*d-1, 4*d, 6*d+1]:
            n = m*d + 1
            holes = [list(reversed(range(c*d, (c+1)*d))) for c in range(m)]
            matrix_case(n, m, lambda r, c: abs(c-r//d), holes, d)
    for _ in range(800):
        n, m = rng.randint(1, 75), rng.randint(1, 64)
        d = rng.choice([1, 2, 3, 4, 7, 8, 9, 18, 50])
        # All adjacent Monge inequalities by nonincreasing horizontal
        # differences in each column. Random column potentials break symmetry.
        deltas = rng.choices(range(-12, 30), k=m-1)
        a = []
        for r in range(n):
            if r and rng.random() < .6:
                deltas = [z-rng.randrange(3) for z in deltas]
            a.append(list(accumulate(deltas, initial=rng.randrange(4))))
        holes = [[] for _ in range(m)]
        for r in rng.sample(range(n), n):
            for c in sorted(range(m), key=a[r].__getitem__)[:rng.randint(1, d)]:
                if len(holes[c]) < d:
                    holes[c].append(r)
        matrix_case(n, m, lambda r, c: a[r][c], holes, d)
    rejected = 0
    for d, bad in [(2, [[3], []]), (2, [[-1], []]), (2, [[0, 0], []]),
                   (1, [[0], [0]]), (1, [[0, 1], []]), (-1, [[], []])]:
        try:
            masked_minima(3, 2, lambda r, c: r+c, bad.__getitem__, d)
        except ValueError:
            rejected += 1
        else:
            raise AssertionError("invalid exclusions accepted")
    print(f"matrix_exhaustive={exhaustive} targeted=30 random=800 rejected={rejected}")


def test_skew():
    # Many full batches. Each column is the unique winner in d rows and
    # forbidden in all d. The leftmost legal neighbor is known in closed form.
    for d in [1, 2, 3, 7, 16, 31]:
        m = 2048+3*d
        n = m*d
        calls, visits = 0, [0]*m

        def oracle(r, c):
            nonlocal calls
            calls += 1
            return abs(c-r//d)

        def blocked(c):
            visits[c] += 1
            return range(c*d, (c+1)*d)

        got = masked_minima(n, m, oracle, blocked, d)
        assert all(c == (r//d-1 if r >= d else 1) for r, c in enumerate(got))
        assert max(visits) <= 4
        print(f"rows={n} cols={m} degree={d} calls={calls} max_passes={max(visits)}")


def test_convolution(rng):
    seq = [a for n in range(1, 5) for a in product((-1, 0, 1), repeat=n)]
    for a, b in product(seq, repeat=2):
        assert solve(a, b) == naive(a, b)

    def sample(n, x):
        f = list(accumulate(sorted(rng.choices(range(-8, 9), k=n-1)), initial=1))
        a = f.copy()
        for i in x:
            a[i] += rng.choice([-10**26, -1, 0, 1, 10**26])
        return a, (f, x)

    def check(n, m, x, y):
        a, ra = sample(n, x)
        b, rb = sample(m, y)
        exact = naive(a, b)
        assert solve(a, b, ra, rb) == exact == solve(a, b)
        vals = mixed(a, rb[0], x, y)
        ref = [float("inf")] * (n+m-1)
        free = set(range(m)).difference(y)
        for i in x:
            for j in free:
                ref[i+j] = min(ref[i+j], a[i]+b[j])
        assert vals == ref

    masks = [[i for i in range(6) if code >> i & 1] for code in range(64)]
    for x, y in product(masks, repeat=2):
        check(6, 6, x, y)
    for _ in range(400):
        n, m = rng.randint(1, 80), rng.randint(1, 80)
        x = sorted(rng.sample(range(n), rng.randint(0, n)))
        y = sorted(rng.sample(range(m), rng.randint(0, min(9, m))))
        check(n, m, x, y)
    print(f"ternary={len(seq)**2} explicit_masks=4096 random_pairs=400")


def test_padding(rng):
    # Unequal lengths, overlapping last block, both signs, tight boundary values.
    total = 0
    for h in range(1, 15):
        a = rng.choices(range(-3, 4), k=h)
        b = rng.choices(range(-3, 4), k=h)
        for q in range(1, h+1):
            for up in [True, False]:
                def pad(seq):
                    base = [max(0, i-len(seq)+1)*15 if up else 13 for i in range(7*h)]
                    v = base.copy()
                    v[:len(seq)] = [s+(4 if up else 0) for s in seq]
                    for i in range(2*h, 2*h+3*len(seq), 3):
                        for j, delta in enumerate((0, 1, 0) if up else (-1, 0, -1)):
                            v[i+j] += delta
                        assert v[i]+v[i+2] < 2*v[i+1]
                    return v, (base, [i for i in range(len(v)) if v[i] != base[i]])
                va, ra = pad(a)
                out = [float("inf")] * (2*h-1)
                for offset in range(0, h, q):
                    shift = min(offset, h-q)  # last block may overlap
                    part = b[shift:shift+q]
                    vb, rb = pad(part)
                    ans = solve(va, vb, ra, rb)
                    for i in range(h+len(part)-1):
                        out[i+shift] = min(out[i+shift], ans[i]-(8 if up else 0))
                    total += 1
                assert out == naive(a, b)
    print(f"padding_calls={total} reconstructed=210")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    start = perf_counter()
    rng = Random(20261216)
    test_matrix(rng)
    test_skew()
    test_convolution(rng)
    test_padding(rng)
    print(f"elapsed={perf_counter()-start:.3f}s")
