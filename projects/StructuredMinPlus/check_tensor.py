"""Finite checks for TENSOR.md, using only integer arithmetic."""
from collections import defaultdict
from itertools import product
from time import perf_counter


def check(n, r):
    layers = defaultdict(list)
    for x in product(range(n), repeat=r):
        layers[sum(t*t for t in x)].append(x)
    s = max(layers.values(), key=len)
    assert len(s)*(1+r*(n-1)**2) >= n**r
    out = {tuple(2*t for t in x): x for x in s}
    for x in s:
        for y in s:
            z = tuple(a+b for a, b in zip(x, y))
            assert (z in out) == (x == y)
            if x == y:
                assert out[z] == x
    return len(s)**2


def irregular():
    # Nonuniform gaps and negative coordinates. Enumerate the largest
    # histogram class of index words and test the actual integer sums.
    cases = 0
    for a, b in [((-5, 3), (1, 9)), ((-7, 1, 3), (2, 4, 14)),
                 ((0, 2, 8), (-10, -4, -2)), ((-2, 1, 5, 9), (-6, -3, 2, 5))]:
        n = len(a)
        for r in range(1, 6):
            classes = defaultdict(list)
            for x in product(range(n), repeat=r):
                classes[tuple(x.count(j) for j in range(n))].append(x)
            s = max(classes.values(), key=len)
            assert len(s)*(r+1)**n >= n**r
            out = {tuple(a[i]+b[i] for i in z): z for z in s}
            assert len(out) == len(s)
            for x, y in product(s, repeat=2):
                key = tuple(a[i]+b[j] for i, j in zip(x, y))
                assert (key in out) == (x == y)
                if x == y:
                    assert out[key] == x
                cases += 1
    return cases


def lifts():
    # D -> D plus an even tensor. Check the whole projected tensor
    # on small products, including signs, off-support noise and all-zero noise.
    cases = 0
    for n, r in [(2, 4), (3, 3), (4, 2)]:
        layers = defaultdict(list)
        for x in product(range(n), repeat=r):
            layers[sum(i*i for i in x)].append(x)
        s = max(layers.values(), key=len)
        for noise in [-3, 0, 5]:
            for x, y, z in product(s, repeat=3):
                value = 1
                for i, j, l in zip(x, y, z):
                    value *= int(i+j == 2*l)+2*noise*(1+i-j+l)
                assert value % 2 == int(x == y == z)
                cases += 1
    return cases


def tropical():
    # A parity bit cannot indicate a nonzero coefficient of even multiplicity.
    assert (1+1) % 2 == 0
    # Carry-free radix extraction vs. a too-small radix on the same input.
    # A=B=[0,0], k=1 gives coefficient 2.
    assert 2 % 2 == 0 and 2 % 4 != 0
    count = 0
    for n in range(1, 5):
        radix = 1 << n.bit_length()
        seq = list(product(range(3), repeat=n))
        for a, b in product(seq, repeat=2):
            for k in range(2*n-1):
                sums = [a[i]+b[k-i] for i in range(n) if 0 <= k-i < n]
                value = sum(radix**x for x in sums)
                low = 0
                while value % radix == 0:
                    value //= radix
                    low += 1
                assert low == min(sums)
                count += 1
    return count


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    start = perf_counter()
    pairs = sum(check(n, r) for n in range(2, 7) for r in range(1, 6))
    print(f"layers=25 pairs={pairs} irregular_pairs={irregular()} lifted_entries={lifts()} radix_outputs={tropical()}")
    print(f"elapsed={perf_counter()-start:.3f}s")
