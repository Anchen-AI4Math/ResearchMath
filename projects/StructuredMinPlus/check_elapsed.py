"""Auxiliary repeated measurements, with no distinct-coordinate counter.

Measured times depend on the machine and scheduling. They are not fixed
reproduction targets. The rows are freshly computed for each algorithm.
"""
from collections import defaultdict
from statistics import median
from time import perf_counter, process_time
import gc
import platform
import sys

from check_band_tables import quadratic, reversal
from rank_bands import row_columns


def sorted_rows(n, key, ranks):
    return [sorted(range(n),key=lambda j:key(i,j))[q-1] for i,q in enumerate(ranks)]


def scheduled_rows(n, key, ranks):
    return row_columns(n,n,key,range(n),ranks)


def timing(n, family, entry, runs):
    ranks = [(n+1)//2]*n
    names = (sorted_rows, scheduled_rows)
    answer = None
    measurements = defaultdict(list)
    for j in range(runs):
        for method in names[::1 if j%2 == 0 else -1]:
            gc.collect()
            start, cpu = perf_counter(), process_time()
            result = method(n,entry,ranks)
            elapsed, used = perf_counter()-start, process_time()-cpu
            if answer is None:
                answer = result
            assert result == answer
            measurements[method].append((elapsed,used))
            print("seconds",n,family,j+1,method.__name__,
                  f"{elapsed:.6f}",f"{used:.6f}",flush=True)
    for method in names:
        raw = measurements[method]
        print("medians",n,family,method.__name__,runs,
              *(f"{median(col):.6f}" for col in zip(*raw)),flush=True)


def main(full):
    print(platform.python_version(),platform.machine(),platform.system(),flush=True)
    print("seconds n family trial algorithm wall cpu",flush=True)
    # Short warm-up for interpreter specialisation. Excluded from main results.
    timing(64,"warm",quadratic,2)
    for n in ((512,2048,8192) if full else (128,)):
        for family,entry in (("quadratic",quadratic),("flip",reversal(n))):
            timing(n,family,entry,4 if full else 2)


if __name__ == "__main__":
    main("--full" in sys.argv)
