"""Exhaustive small differential tests plus seeded adversarial examples."""
from itertools import product, combinations
from random import Random
from time import perf_counter
from convolution import repair, solve


def convex(a, idx):
    return all((a[j] - a[i]) * (k - j) <= (a[k] - a[j]) * (j - i)
               for i, j, k in zip(idx, idx[1:], idx[2:]))


def brute_edits(a):
    for drop in range(len(a)):
        if any(convex(a, idx) for idx in combinations(range(len(a)), len(a) - drop)):
            return drop


def naive(a, b):
    return [min(a[i] + b[t - i] for i in range(len(a)) if 0 <= t - i < len(b))
            for t in range(len(a) + len(b) - 1)]


def check(a, b, ra=None, rb=None):
    got, turns = solve(a, b, ra, rb)
    want = naive(a, b)
    assert got == want, (a, b, ra, rb, got, want)
    return turns


def run():
    start = perf_counter()
    for fake in (([0], []), ([0, 1, 0], []), ([0, 0, 0], []),
                 ([0, 0, 0], [1, 1]), ([0, 0, 0], [1, 0]), ([0, 0, 0], [1, 3])):
        try:
            solve([0, 1, 0], [0], ra=fake)
        except ValueError:
            continue
        raise AssertionError(("accepted", fake))
    probes = 0
    for n in range(1, 8):
        for a in product(range(-1, 2), repeat=n):
            c, x = repair(a)
            assert convex(c, range(n))
            assert all(a[i] == c[i] for i in range(n) if i not in x)
            assert len(x) <= 3 * brute_edits(a)
            probes += 1
    cases = [a for n in range(1, 5) for a in product(range(-1, 2), repeat=n)]
    for a, b in product(cases, repeat=2):
        check(a, b)
    masks = 0
    turns = 0
    for hx, hy in product(range(1 << 6), repeat=2):
        def sample(h, s):
            c = [(i - s) ** 2 for i in range(6)]
            bad = [i for i in range(6) if (h >> i) & 1]
            return [v + (7 * (-1)**i if i in bad else 0) for i, v in enumerate(c)], (c, bad)
        a, ra = sample(hx, 2)
        b, rb = sample(hy, 3)
        turns += check(a, b, ra, rb)
        masks += 1
    rng = Random(20261215)
    for trial in range(500):
        def draw():
            n = rng.randrange(1, 65)
            c = [rng.randrange(-20, 21)]
            for d in sorted(rng.choices(range(-10, 11), k=n - 1)):
                c.append(c[-1] + d)
            bad = sorted(rng.sample(range(n), rng.randrange(n + 1)))
            a = c.copy()
            for i in bad:
                a[i] += rng.choice([-1, 1]) * rng.choice([1, 2, 100, 10**50])
            return a, (c, bad)
        a, ra = draw()
        b, rb = draw()
        turns += check(a, b, ra, rb)
        check(a, b)
    assert turns > 0
    print(f"repair={probes} exhaustive_pairs={len(cases)**2} masks={masks} "
          f"seeded_pairs=500 (both modes) explicit_alternations={turns}")
    print(f"elapsed={perf_counter() - start:.3f}s")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to retain assertions.")
    run()
