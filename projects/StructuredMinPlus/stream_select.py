"""Selections in a complete TM matrix with an append-only output sink.

All generators assume fixed oracles. No pair is yielded from a failed trial.
Read STREAM_SELECT.md for the bounds and the proof of exactness.
"""
from collections import Counter
from itertools import product
from math import isqrt

from bounded import _block_pivot, _distinct_budget, _tape, _trials, bounded_quotas
from product_bound import _smawk
from quotas import _nth, _take
from short_seed import _prime
from streaming import stream_report


def stream_quotas(n, key, quotas, *, rng=None, stats=None):
    """Yield the requested row prefixes using one tape shared by all batches."""
    quotas = list(quotas)
    if (type(n) is not int or n < 0 or
            any(type(q) is not int or not 0 <= q <= n for q in quotas)):
        raise ValueError("dimensions or quota")
    if not any(quotas):
        return
    st = Counter()
    fixed = _tape(_prime(n), rng, st)
    jobs = [i for i, q in enumerate(quotas) if q]
    lo = 0
    while lo < len(jobs):
        hi, size = lo, 0
        while hi < len(jobs) and size < n:
            size += quotas[jobs[hi]]
            hi += 1
        st["batches"] += 1
        st["max_batch"] = max(st["max_batch"], size)
        local = jobs[lo:hi]
        out = bounded_quotas(n, lambda i, j: key(local[i], j),
                             [quotas[r] for r in local], stats=st, _fixed=fixed)
        for i, cols in zip(local, out, strict=True):
            for j in cols:
                yield i, j
        del out, cols
        lo = hi
    if stats is not None:
        stats.update(st)


def _fallback_rank(u, n, key, k, size):
    """Return the kth key by scanning for at most size new keys per pass."""
    after = None
    while k:
        chunk = min(k, size)
        buf = []
        for i in range(u):
            for j in range(n):
                x = key(i, j)
                if after is None or after < x:
                    buf.append(x)
                    if len(buf) == 2*chunk:
                        cut = _nth(buf, chunk-1)
                        buf = [y for y in buf if y <= cut]
        after = _nth(buf, chunk-1)
        k -= chunk
    return after


def _bracket(cells, key, u, n, size, length, rank, low, high, p, coeff, st):
    """One rank refinement with two passes, or None on exact rejection.

    The bounds low and high are inclusive. None denotes an unbounded end.
    rank is one-based within the current interval. cells() replays the
    same ORIGINAL candidate set, independent of the sampling parameters.
    """
    assert length > 64*size and 1 <= rank <= length
    a, b, c = coeff
    cut = (64*size*p+length-1)//length
    spread = (u+n-1)//n
    margin = isqrt(6400*spread*size-1)+1
    sample = []
    for i, j in cells():
        if (a*(i % p)+b*j+c) % p >= cut:
            continue
        x = key(i, j)
        if (low is None or low <= x) and (high is None or x <= high):
            if len(sample) == 128*size:
                st["sample_overflow"] += 1
                return None
            sample.append(x)
    left = cut*rank//p-margin
    right = (cut*rank+p-1)//p+margin
    if left > len(sample):
        st["sample_short"] += 1
        return None
    if left > 0:
        low = _nth(sample, left-1)
    if right <= len(sample):
        high = _nth(sample, right-1)
    del sample
    # A low endpoint may be inherited. Count preceding cells in the
    # original candidate set, so the caller can subtract from GLOBAL k.
    before = remain = 0
    for i, j in cells():
        x = key(i, j)
        if low is not None and x < low:
            before += 1
        elif high is None or x <= high:
            remain += 1
    if remain*remain*n > 36*length*length:
        st["wide"] += 1
        return None
    return low, high, before, remain


def _rank_attempt(u, n, key, k, size, p, params, reporter, st, *, _layout=None):
    """One attempt at finding an exact global kth key without emitting it."""
    if u*n <= 128*k:
        def cells():
            return product(range(u), range(n))
        length = u*n
    else:
        pivot = _block_pivot(u, n, key, k, p, params[:4])

        def cells():
            if _layout is not None:
                return _layout.stream(key, lambda i, j: key(i, j) <= pivot, reporter)
            return stream_report(u, n, key, lambda i, j: key(i, j) <= pivot,
                                 coefficients=reporter)
        length = 0
        for _ in cells():
            length += 1
            if length > 128*k:
                st["oversize"] += 1
                return None
        if length < k:
            st["short"] += 1
            return None
    low = high = None
    rank = k
    for start in (4, 7):
        if length <= 64*size:
            break
        st["rounds"] += 1
        br = _bracket(cells, key, u, n, size, length, rank, low, high,
                      p, params[start:start+3], st)
        if br is None:
            return None
        low, high, before, length = br
        rank = k-before
        if not 1 <= rank <= length:
            st["miss"] += 1
            return None
    assert length <= 64*size
    keys = []
    for i, j in cells():
        x = key(i, j)
        if (low is None or low <= x) and (high is None or x <= high):
            keys.append(x)
    assert len(keys) == length
    return _nth(keys, rank-1)


def stream_global(m, n, key, k, *, rng=None, stats=None):
    """Yield the unordered k smallest cells under globally distinct keys.

    Keys may be comparable tuples or scalars, never None. A final exact
    threshold pass is the only pass to emit any output.
    """
    if (any(type(x) is not int or x < 0 for x in (m, n, k)) or k > m*n):
        raise ValueError("dimensions or rank")
    if k == 0:
        return
    rows = list(range(m))
    if m > k:
        wins = _smawk(m, n, key)
        rows = _take(rows, k, lambda i: key(i, wins[i]))
    u = len(rows)
    size = u+n
    st = Counter()
    p = _prime(n)
    tape, reporter = _tape(p, rng, st, params=10)

    def local(i, j):
        return key(rows[i], j)

    for params in _trials(p, _distinct_budget(n, tape), tape):
        st["attempts"] += 1
        threshold = _rank_attempt(u, n, local, k, size, p, params, reporter, st)
        if threshold is not None:
            break
        st["rejected"] += 1
    else:
        st["fallback"] += 1
        threshold = _fallback_rank(u, n, local, k, size)
    # The exact threshold is independent of the entire random tape.
    for i, j in stream_report(u, n, local, lambda i, j: local(i, j) <= threshold,
                              coefficients=reporter):
        st["outputs"] += 1
        yield rows[i], j
    assert st["outputs"] == k
    if stats is not None:
        stats.update(st)
