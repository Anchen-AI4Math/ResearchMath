"""Count cost-oracle reads, widths and outputs. Timings are illustrative."""
from collections import Counter
from random import Random
from time import perf_counter

from frontier import frontier
from samples import select


def compare(tag, n, centers, q, trials=6):
    m = len(q)
    old, total = Counter(), Counter()
    count = 0

    def cost(i, j):
        nonlocal count
        count += 1
        return abs(j-centers[i])

    def check(row_lists):
        assert len(row_lists) == m
        for row, a, k in zip(row_lists, centers, q, strict=True):
            lo = a-k//2
            assert 0 <= lo and lo+k <= n
            assert sorted(row) == list(range(lo, lo+k))

    t = perf_counter()
    ans = frontier(n, cost, q, stats=old)
    elapsed = perf_counter()-t
    check(ans)
    baseline = count
    times = 0
    for seed in range(trials):
        st = Counter()
        count = 0
        t = perf_counter()
        ans = select(n, cost, q, stats=st, rng=Random(6170+seed))
        times += perf_counter()-t
        check(ans)
        assert not st["rescans"] and st["width"] <= 2*n
        st["reads"] = count
        total.update(st)

    print(tag, m, n, sum(q), old["awarded"], baseline, *(
        round(total[k]/trials, 1)
        for k in ("width", "reported", "retries", "reads")),
        round(elapsed, 3), round(times/trials, 3), flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    print("family m n Q assigned old_reads new_width reported retries new_reads old_s new_s")
    for h in (5, 7, 9, 10):
        a = [i*8*h+(2 << h) for i in range(1, 1 << h)]
        compare("tree", (8*h+4) << h, a, [i & -i for i in range(1, 1 << h)])
    for s in (12, 24, 36):
        a = [s*s*i+s*s//2 for i in range(s)]
        compare("sparse", s**3, a, [s]*s)
