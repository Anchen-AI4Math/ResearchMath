"""Top witnesses for an arbitrary array against a convex array."""
from itertools import product
from random import Random
from time import perf_counter
from quotas import report


def witnesses(a, b, demands):
    """The returned lists contain indices in a, in arbitrary order."""
    if not a or not b or len(demands) != len(a)+len(b)-1:
        raise ValueError("shape")
    if any(x+z < 2*y for x, y, z in zip(b, b[1:], b[2:])):
        raise ValueError("nonconvex second operand")
    if any(type(k) is not int or k < 0 for k in demands):
        raise ValueError("demand")
    n, m = len(a), len(b)
    slope = 1+4*max(max(map(abs, a)), max(map(abs, b)))

    def entry(t, i):
        j = t-i
        edge = min(m-1, max(0, j))
        return a[i]+b[edge]+slope*abs(j-edge)

    q = [min(k, n, m, t+1, n+m-1-t) for t, k in enumerate(demands)]
    # Every nonzero run between turns is handled in the better orientation.
    answer = []
    lo = 0
    while lo < len(q):
        hi, sign = lo+1, 0
        while hi < len(q):
            delta = q[hi]-q[hi-1]
            if sign*delta < 0:
                break
            if delta:
                sign = 1 if delta > 0 else -1
            hi += 1
        answer.extend(report(n, lambda r, i: entry(lo+r, i), q[lo:hi]))
        lo = hi
    return answer


def check(a, b, q):
    for t, got in enumerate(witnesses(a, b, q)):
        order = sorted(range(max(0, t-len(b)+1), min(t+1, len(a))),
                       key=lambda i: a[i]+b[t-i])
        assert sorted(got) == sorted(order[:q[t]]), (a, b, q, t, got)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    start = perf_counter()
    count = 0
    for n, m in product(range(1, 5), repeat=2):
        for b in product((-1, 0, 1), repeat=m):
            if any(x+z < 2*y for x, y, z in zip(b, b[1:], b[2:])):
                continue
            for a in product((-1, 0, 1), repeat=n):
                k = n+m-1
                for q in ([2]*k, range(k), range(k-1, -1, -1)):
                    check(a, b, q)
                    count += 1
    rng = Random(4217)
    for t in range(500):
        n, m = rng.randint(1, 96), rng.randint(1, 58)
        a = [rng.randint(-100, 100) for _ in range(n)]
        b = [0]
        for d in sorted(rng.choices(range(-5, 6), k=m-1)):
            b.append(b[-1]+d)
        q = [rng.randrange(1+min(n, m)) for _ in range(n+m-1)]
        if t % 3:
            q.sort(reverse=t % 3 == 1)
        check(a, b, q)
    try:
        witnesses([0], [0, 1, 0], [1, 1, 1])
    except ValueError:
        pass
    else:
        raise AssertionError("accepted a nonconvex kernel")
    print("small", count, "random 500 rejected 1 elapsed", round(perf_counter()-start, 3))
