"""Independent exact sums for Sections 7 and 8 of the reporting draft."""
from itertools import combinations
from math import comb
from time import perf_counter


def rows():
    count = 0
    for v in range(4, 16):
        a = v//4
        choices = list(combinations(range(1, v+1), a))
        ranks = set(range(1, v+1))
        for q in range(2, 2*a+1):
            h = (q+1)//2
            total = first = second = demand = emits = 0
            for s in choices:
                x = s[h-1]
                for t in combinations(sorted(ranks.difference(s)), a):
                    y = t[h-1]
                    assert max(x, y) >= q
                    total += 1
                    first += x
                    second += y
                    demand += h*(1+(x < q))
                    emits += x+(y if x < q else 0)
            assert total == comb(v, a)*comb(v-a, a)
            assert first == second and first*(a+1) == total*h*(v+1)
            assert demand*6 <= 5*q*total
            assert emits*3 <= 16*q*total
            count += total
    return count


def global_pivots():
    count = 0
    for m in range(1, 13):
        for n in range(1, 21):
            for k in range(1, n*m+1):
                u = min(m, k)
                cells = u*n
                if cells <= 2*k:
                    continue
                s = (2*k+u-1)//u
                den = cells**n
                factors = [comb(n, i) for i in range(s)]
                # tails[j] is the number of draw tuples with pivot rank > j.
                tails = [sum(c * j**i * (cells-j)**(n-i)
                             for i, c in enumerate(factors)) for j in range(cells+1)]
                assert tails[0] == den and tails[-1] == 0
                assert 2*tails[k-1] > den
                assert (n+1)*sum(tails) <= (cells*s+n+1)*den
                large = tails[min(cells, 16*k)]
                assert 4*large <= den and 4*(tails[k-1]-large) >= den
                count += 1
    return count


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    start = perf_counter()
    print("ordered disjoint pairs with quotas", rows(), round(perf_counter()-start, 3))
    start = perf_counter()
    print("exact global triples", global_pivots(), round(perf_counter()-start, 3))
