"""Measure live Python allocations with a streaming sink and disabled cyclic GC.

The comparative experiment reports peak bytes traced by tracemalloc. It
does not measure process RSS or prove a word-RAM complexity bound.
"""
from collections import Counter
import gc
from platform import python_implementation, python_version
from sys import argv
from time import perf_counter
import tracemalloc
import weakref

from product_bound import _smawk
from short_seed import _quota_attempt, short_report
from streaming import stream_report
from stream_select import stream_global, stream_quotas
from threshold import ReportLimitExceeded


class Key:
    def __call__(self, i, j):
        return j, i


def closure_checks():
    """CPython should release the oracles without relying on a GC cycle."""
    for trial in range(6):
        key = Key()
        ref = weakref.ref(key)
        if trial == 0:
            _smawk(10, 10, key)
        elif trial in (1, 2):
            try:
                _quota_attempt(8, key, [(0, 3)], 11, list(range(8)),
                               [0]*8, 1000 if trial == 1 else 0, 64, Counter())
            except ReportLimitExceeded:
                assert trial == 2
            else:
                assert trial == 1
        elif trial == 3:
            assert sum(1 for _ in stream_report(80, 80, key, lambda i, j: True,
                                              coefficients=(0, 1, 0, 0))) == 6400
        elif trial == 4:
            assert sum(1 for _ in stream_quotas(55, key, [6]*80, rng=Ones())) == 480
        else:
            assert sum(1 for _ in stream_global(80, 80, key, 800, rng=Ones())) == 800
        del key
        if python_implementation() == "CPython":
            assert ref() is None, trial
    print("six reference-release checks, cyclic GC disabled")


class Ones:
    def getrandbits(self, w):
        return 1


def run_case(n, dense, streamed):
    """Identical oracles, predicate and cubic for both methods."""
    coef = (9, 32, 23, 14)
    if dense:
        key = lambda i, j: j
        hit = lambda i, j: True
    else:
        key = lambda i, j: (abs(i-j), j)
        hit = lambda i, j: i == j
    want = n*n if dense else n
    st = Counter()
    gc.collect()
    tracemalloc.start(1)
    try:
        t = perf_counter()
        if streamed:
            iterator = stream_report(n, n, key, hit, coefficients=coef, stats=st)
        else:
            table = short_report(n, n, key, hit, coefficients=coef, stats=st)
            iterator = ((i, j) for i, cols in enumerate(table) for j in cols)
        count = 0
        for i, j in iterator:
            # The production implementation emits row-major lists for
            # these inputs. This test-specific property is not required
            # by the public interface.
            if dense:
                assert i*n+j == count
            else:
                assert i == j == count
            count += 1
        current, peak = tracemalloc.get_traced_memory()
        elapsed = perf_counter()-t
    finally:
        tracemalloc.stop()
    assert count == want and st["outputs"] == want
    return peak, current, elapsed, st["splits"]


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    print(python_implementation(), python_version())
    enabled = gc.isenabled()
    gc.collect()
    gc.disable()
    try:
        closure_checks()
        print("family,n,K,storage,peak_bytes,end_bytes,seconds,splits", flush=True)
        for n in ((128, 256, 512, 1024) if "--full" in argv else (128, 256)):
            for dense in (False, True):
                for streamed in (False, True):
                    peak, end, sec, splits = run_case(n, dense, streamed)
                    print("dense" if dense else "diagonal", n, n*n if dense else n,
                          "stream" if streamed else "lists", peak, end,
                          f"{sec:.3f}", splits, sep=",", flush=True)
    finally:
        if enabled:
            gc.enable()


if __name__ == "__main__":
    main()
