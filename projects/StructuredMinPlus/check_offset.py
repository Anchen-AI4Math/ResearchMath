"""Exhaust a small offset/threshold model. See OFFSET.md."""
from itertools import product
from time import perf_counter


def value(n, p):
    if not n:
        return 10**9
    k = 0
    while n % p == 0:
        n //= p
        k += 1
    return k


def check(p):
    # Endpoints 0,1 form one perfect matching. Every coordinate participates.
    # Test cost range 0..1 and cap 2. Offset 1 requires residues mod p^3.
    residues = range(p**3)
    alpha, beta = (1, p), (1, p)
    good = 0
    for a, b, c, d in product(residues, repeat=4):
        def valid(x, y, z, w):
            t = (alpha[x]*(a*beta[z]+b*beta[w])
                 + alpha[y]*(c*beta[z]+d*beta[w]))
            return min(3, value(t, p)) == 1+min(x+z, y+w)
        if all(valid(*s) for s in product(range(2), repeat=4)):
            good += 1
            assert value(a, p) == value(d, p) == 1
            assert b % (p*p) == c % (p*p) == 0
    assert bool(good) == (p > 2)
    return len(residues)**4, good


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    t = perf_counter()
    for p in (2, 3):
        print(p, check(p))
    # Cap M (rather than M+1) cannot distinguish p^M from a zero input code.
    for x, y in product(range(4), repeat=2):
        u = [1, 2, 4, 0]
        assert min(3, value(u[x]*u[y], 2)) == min(3, x+y)
    print("cap boundary 16 elapsed", round(perf_counter()-t, 3))
