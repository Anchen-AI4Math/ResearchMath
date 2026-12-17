"""Check the square distance-product reduction in LITERATURE.md.

Each product is evaluated naively. This validates the blocking and all
sums, without implementing any cited fast matrix multiplication algorithm.
"""
from itertools import product
from math import isqrt
from random import Random
from time import perf_counter

from check import naive


def blocked(a, b):
    h = max(len(a), len(b))
    s = 1+isqrt(h-1)
    high = 4*max(1, max(map(abs, a)), max(map(abs, b)))+1
    out = [high]*(len(a)+len(b)-1)

    def get(v, i):
        return v[i] if 0 <= i < len(v) else high

    left = [[get(a, p*s+r) for r in range(s)] for p in range(s)]
    for start in range(0, h+s-1, s):
        right = [[get(b, j-r) if j < h+s-1 else high for j in range(start, start+s)]
                 for r in range(s)]
        for p in range(s):
            for q in range(s):
                val = min(left[p][r]+right[r][q] for r in range(s))
                k = p*s+start+q
                if k < len(out):
                    out[k] = min(out[k], val)
    return out


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    t = perf_counter()
    seq = [a for n in range(1, 5) for a in product((-1, 0, 1), repeat=n)]
    for a, b in product(seq, repeat=2):
        assert blocked(a, b) == naive(a, b)
    rng = Random(20261216)
    for _ in range(250):
        a, b = [rng.choices([-10**27, -9, 0, 3, 10**27], k=rng.randint(1, 100))
                for _ in range(2)]
        assert blocked(a, b) == naive(a, b)
    print(f"exhaustive={len(seq)**2} random=250 elapsed={perf_counter()-t:.3f}s")
