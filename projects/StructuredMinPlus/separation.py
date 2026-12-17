"""Finite regressions for PRIORITY.md. Generated instances, no dependencies."""
from math import isqrt
from time import perf_counter

from convolution import solve
from product_bound import solve as product_solve


def gaps(p):
    n = 8 * p * p
    first = list(range(3, 3 * p + 1, 3))
    second = list(range(6 * p, (6 + p) * p, p))
    return n, first + second


def family(p, c):
    n, edits = gaps(p)
    a = [c*i*i for i in range(n+1)]
    for i in edits:
        a[i] += n**4 + c*i**3
    return a


def check(p, c):
    assert p >= 5 and all(p % d for d in range(2, isqrt(p)+1))
    a = family(p, c)
    n, edits = gaps(p)
    assert len(edits) == 2*p and max(edits) <= n//2
    assert all(k - j >= 3 for j, k in zip(edits, edits[1:]))
    assert a[2] - 2*a[1] + a[0] == 2*c
    assert all(2*a[i] - a[i-1] - a[i+1] >= 2*(n**4 - c) for i in edits)
    assert min(a[i] for i in edits) > c*n*n
    # Progression of step 3, no internal point meets the endpoint chord.
    assert all((p+1)*a[3*j] > (p+1-j)*a[0] + j*a[3*(p+1)] for j in range(1, p+1))
    # Distinct negative Toeplitz mixed differences inside a square with g(j-i).
    assert sum(n-i for i in edits) >= p*n
    progressions = 0
    for d in range(1, p//3+1):
        counts = [0]*d
        for i in edits[p:]:
            assert a[i-d]+a[i+d] < 2*a[i]
            counts[i % d] += 1
        assert min(counts) >= p//d
        progressions += d
    return progressions


def main():
    start = perf_counter()
    primes = [5, 7, 11, 13, 17, 23, 31, 43, 53, 67]
    total = sum(check(p, c) for p in primes for c in [1, 2])
    for p in primes[:3]:
        a, b = family(p, 1), family(p, 2)
        got, _ = solve(a, b)
        exact = [min(a[i]+b[t-i] for i in range(max(0, t+1-len(b)), min(t+1, len(a))))
                 for t in range(len(a)+len(b)-1)]
        assert got == exact == product_solve(a, b)
    print(f"profiles={2*len(primes)} progressions={total} exact_pairs=3 "
          f"elapsed={perf_counter()-start:.3f}s")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to retain assertions.")
    main()
