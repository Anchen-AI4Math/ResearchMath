"""Same-oracle comparison for arbitrary quotas. No clock-based assertions."""
from collections import Counter
from random import Random
from time import perf_counter

from frontier import frontier
from samples import select


def trial(family, n, q, cost, expected, seeds):
    for mode in ("frontier", "mask", "guard"):
        reads = 0

        def counted(i, j):
            nonlocal reads
            reads += 1
            return cost(i, j)

        times = 0
        metrics = Counter()
        trials = [None] if mode == "frontier" else seeds
        for seed in trials:
            st = Counter()
            start = perf_counter()
            if seed is None:
                got = frontier(n, counted, q, stats=st)
            else:
                got = select(n, counted, q, rng=Random(seed), stats=st, guarded=mode == "guard")
            times += perf_counter()-start
            metrics.update(st)
            assert [sorted(z) for z in got] == expected
        t = len(trials)
        print(family, len(q), n, sum(q), mode, t, round(reads/t, 1),
              round(metrics["reported"]/t, 1), round(metrics["scan_cells"]/t, 1),
              round(times/t, 4), flush=True)


def run():
    print("family m n Q backend trials reads reported rescan_cells seconds")
    for label, parameter in [("tree", 7), ("tree", 10), ("sparse", 24), ("sparse", 36)]:
        if label == "tree":
            h = parameter
            n = (8*h+4) << h
            a = [i*8*h+(2 << h) for i in range(1, 1 << h)]
            q = [i & -i for i in range(1, 1 << h)]
        else:
            s = parameter
            n = s**3
            a = [s*s*i+s*s//2 for i in range(s)]
            q = [s]*s
        want = [list(range(x-k//2, x-k//2+k)) for x, k in zip(a, q)]
        trial(label, n, q, lambda i, j: abs(j-a[i]), want, range(6170, 6173))
    for m in (255, 1023):
        n = 8*(m+1)
        q = [((i+1) & -(i+1))+(19*i+7) % 37 for i in range(m)]

        def scattered(i, j):
            return (j-8*i-5)**2 + 23*((53*j*j+97*j+701) % 2053)

        want = [sorted(sorted(range(n), key=lambda j: scattered(i, j))[:k])
                for i, k in enumerate(q)]
        trial("scattered", n, q, scattered, want, range(617, 620))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    run()
