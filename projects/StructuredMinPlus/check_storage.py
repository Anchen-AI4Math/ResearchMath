"""Storage and restart checks for the guarded selection routines."""
from collections import Counter
import gc
from random import Random
from time import perf_counter
import tracemalloc

from global_selection import global_best
from samples import select
from threshold import ReportLimitExceeded, at_most


class LastQuarter(Random):
    """A bad first quarter, then fresh pseudorandom draws."""
    def __init__(self, seed):
        super().__init__(seed)
        self.first = True

    def shuffle(self, a):
        if self.first:
            self.first = False
            a.reverse()
        else:
            super().shuffle(a)


class LastCell(Random):
    """Sample the maximum n times, then revert to pseudorandom draws."""
    def __init__(self, n):
        super().__init__(n)
        self.fixed = 2*n

    def randrange(self, stop):
        if self.fixed:
            self.fixed -= 1
            return stop-1
        return super().randrange(stop)


def peaks(fn):
    gc.collect()
    tracemalloc.start()
    try:
        result = fn()
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    return result, peak


def check():
    for m, n in [(1, 1), (2, 7), (8, 3), (12, 16), (33, 31)]:
        for bound in (0, 1, m*n//2, m*n-1, m*n, m*n+1):
            try:
                rows = at_most(n, lambda r, j: 0, [0]*m, limit=bound, rng=Random(11))
            except ReportLimitExceeded as err:
                assert bound < m*n and err.args == (bound,)
            else:
                assert bound >= m*n and rows == [list(range(n))]*m
    assert at_most(7, lambda r, j: 1, [0]*9, limit=0) == [[] for _ in range(9)]
    for invalid in [-1, True, 1.5]:
        try:
            at_most(7, None, [], limit=invalid)
        except ValueError:
            continue
        raise AssertionError("invalid limit")

    print("n old_row_L row_limit restarts old_global_L global_limit restarts row_peak_B global_peak_B")
    for n in (64, 128, 256, 512):
        def value(r, c):
            return c

        a, b = Counter(), Counter()
        rows, rp = peaks(lambda: select(n, value, [2]*n, guarded=True,
                                        rng=LastQuarter(n), stats=a))
        pairs, gp = peaks(lambda: global_best(n, n, value, n,
                                             rng=LastCell(n), stats=b))
        assert [sorted(row) for row in rows] == [[0, 1]]*n
        assert sorted(pairs) == [(r, 0) for r in range(n)]
        first = n*(3*n//4+1)
        assert bool(a["budget_restarts"]) == (first > 128*n)
        assert b["budget_restarts"] >= 1
        print(n, first, 128*n, a["budget_restarts"], n*n, 16*n,
              b["budget_restarts"], rp, gp)

    # The same column can appear at every nested sample depth.
    # Only one row array is needed, even if nobody drops before the base.
    class Prefix:
        @staticmethod
        def shuffle(a):
            pass

    for n in (1, 2, 31, 128, 1024):
        rows = at_most(n, lambda r, c: c, [0]*71, rng=Prefix())
        assert rows == [[0]]*71
        # Child with zero hits, followed by a parent with nonempty hits.
        rows = at_most(n, lambda r, c: -c, [1-n]*71, rng=Prefix())
        assert rows == [[n-1]]*71
    print("all caps, forced attempts and row restorations passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    t = perf_counter()
    check()
    print("seconds", round(perf_counter()-t, 3))
