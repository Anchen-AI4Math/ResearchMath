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
from count_search import counted_report


def stream_quotas(n, key, quotas, *, rng=None, stats=None, _fixed=None):
    """Read valid quotas once and keep at most one positive batch.

    A malformed later request can be detected after earlier batches have
    been written. Use an input sequence and validate it first if needed.
    """
    if type(n) is not int or n < 0:
        raise ValueError("width")
    st = Counter()
    fixed = _fixed
    jobs = enumerate(quotas)
    while True:
        local, requests = [], []
        size = 0
        for i, q in jobs:
            if type(q) is not int or not 0 <= q <= n:
                raise ValueError("quota")
            if q:
                local.append(i)
                requests.append(q)
                size += q
                if size >= n:
                    break
        if not local:
            break
        if fixed is None:
            fixed = _tape(_prime(n), rng, st)
        st["batches"] += 1
        st["max_batch"] = max(st["max_batch"], size)
        out = bounded_quotas(n, lambda i, j: key(local[i], j),
                             requests, stats=st, _fixed=fixed)
        # Order the answers within rows by a single linear-time transpose.
        by_column = [[] for _ in range(n)]
        for row, cols in enumerate(out):
            for j in cols:
                by_column[j].append(row)
            cols.clear()
        for j, ids in enumerate(by_column):
            for row in ids:
                out[row].append(j)
        for i, cols in zip(local, out, strict=True):
            for j in cols:
                yield i, j
        del out, cols, by_column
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
            return counted_report(u, n, key, lambda i, j: key(i, j) <= pivot,
                                  ordered=False, coefficients=reporter)
        length = 0
        for _ in cells():
            length += 1
            if length > 128*k:
                st["oversize"] += 1
                return None
        if length < k:
            st["short"] += 1
            return None
    return _reduce_candidates(cells, u, n, key, k, size, length, p, params, st)


def _reduce_candidates(cells, u, n, key, k, size, length, p, params, st):
    """Find an exact rank in a replayable set of distinct matrix coordinates."""
    assert size == u+n and 1 <= k <= length <= u*n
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


def _retained(m, n, key, k, st):
    """Maintain the smallest k row minima in original row order."""
    if m <= k:
        return range(m)
    live = []
    for base in range(0, m, n):
        height = min(m-base, n)
        wins = _smawk(height, n, lambda i, j: key(base+i, j))
        st["prune_blocks"] += 1
        for i, j in enumerate(wins, base):
            live.append((i, j))
            if len(live) == 2*k:
                live = _take(live, k, lambda cell: key(*cell))
    return [i for i, _ in _take(live, k, lambda cell: key(*cell))]


def _exact_rank(m, n, key, k, p, tape, reporter, st):
    """No output. Use one fixed set of quartics and one reporting cubic."""
    rows = _retained(m, n, key, k, st)
    u = len(rows)
    size = u+n

    def local(i, j):
        return key(rows[i], j)

    for params in _trials(p, _distinct_budget(n, tape), tape):
        st["attempts"] += 1
        threshold = _rank_attempt(u, n, local, k, size, p, params, reporter, st)
        if threshold is not None:
            return threshold
        st["rejected"] += 1
    st["fallback"] += 1
    return _fallback_rank(u, n, local, k, size)


def stream_global(m, n, key, k, *, rng=None, stats=None):
    """Yield the k smallest cells in (row, column) order.

    Keys may be comparable tuples or scalars, never None. A final exact
    threshold pass on the original matrix is the only pass to emit output.
    """
    if (any(type(x) is not int or x < 0 for x in (m, n, k)) or k > m*n):
        raise ValueError("dimensions or rank")
    if k == 0:
        return
    st = Counter()
    p = _prime(n)
    tape, reporter = _tape(p, rng, st, params=10)
    threshold = _exact_rank(m, n, key, k, p, tape, reporter, st)
    # The exact threshold is independent of the entire random tape.
    hit = lambda i, j: key(i, j) <= threshold
    if m*n <= 4*k:
        final = ((i,j) for i in range(m) for j in range(n) if hit(i, j))
    else:
        final = counted_report(m, n, key, hit, coefficients=reporter)
    for i, j in final:
        st["outputs"] += 1
        yield i, j
    assert st["outputs"] == k
    if stats is not None:
        stats.update(st)
