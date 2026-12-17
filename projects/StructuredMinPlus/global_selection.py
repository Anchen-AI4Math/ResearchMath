"""Global K-selection using guarded threshold reporting on a complete TM matrix."""
from random import Random
from time import perf_counter

from product_bound import _smawk
from quotas import _nth, _take
from threshold import ReportLimitExceeded, report


def global_best(m, n, cost, count, *, rng=None, rightmost=False, stats=None):
    """Return (row, col) pairs, resolving ties by row and oriented column."""
    if any(type(z) is not int or z < 0 for z in (m, n, count)):
        raise ValueError("negative or non-integral size")
    k = min(count, m*n)
    if not k:
        return []
    rng = Random() if rng is None else rng

    def key(pair):
        r, j = pair
        return cost(r, j), r, -j if rightmost else j

    rows = list(range(m))
    if m > k:
        win = _smawk(m, n, lambda r, j: key((r, j)))
        rows = _take(rows, k, lambda r: key((r, win[r])))
    u = len(rows)
    if u*n <= 2*k:
        return _take([(r, j) for r in rows for j in range(n)], k, key)

    def entry(i, j):
        return key((rows[i], j))

    rank = (2*k+u-1)//u
    while True:
        # A draw index gives distinct selection keys even for repeated cells.
        draws = [(entry(rng.randrange(u), rng.randrange(n)), i) for i in range(n)]
        pivot = _nth(draws, rank-1)[0]
        try:
            hits = report(u, n, entry, lambda i, j: entry(i, j) <= pivot,
                          rng=rng, limit=16*k)
        except ReportLimitExceeded:
            if stats is not None:
                stats["budget_restarts"] = stats.get("budget_restarts", 0)+1
            continue
        candidates = [(r, j) for r, group in zip(rows, hits, strict=True) for j in group]
        if len(candidates) >= k:
            return _take(candidates, k, key)


if __name__ == "__main__":
    from check_quotas import generate
    if not __debug__:
        raise SystemExit("Assertions required")
    t = perf_counter()
    rng = Random(172072)
    tests = 0
    for i in range(300):
        m, n = rng.randrange(1, 40), rng.randrange(1, 90)
        a = generate(m, n, rng) if i % 5 else [[3]*n for _ in range(m)]
        for right in (False, True):
            tab = [row[::-1] for row in a[::-1]] if right else a
            pairs = [(tab[r][j], r, -j if right else j, j) for r in range(m) for j in range(n)]
            truth = [(r, j) for _, r, _, j in sorted(pairs)]
            for k in (0, 1, m//2, 2*m, m*n//2+1, m*n+3, rng.randrange(m*n+1)):
                got = global_best(m, n, lambda r, j: tab[r][j], k, rng=rng, rightmost=right)
                assert sorted(got) == sorted(truth[:k])
                tests += 1
    assert global_best(7, 0, None, 1) == []
    try:
        global_best(-1, 1, None, 2)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid shape")
    print("global cases", tests, "seconds", round(perf_counter()-t, 3))
