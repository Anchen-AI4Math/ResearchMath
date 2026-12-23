"""Replayable TM reporting with linear workspace and four random words.

The oracle must be fixed. A complete pass yields each qualifying pair
once, in arbitrary order. Successive passes with the same coefficients
have exactly the same order. See STREAMING.md for the adaptive analysis.
"""
from collections import Counter
from random import Random

from product_bound import _smawk
from short_seed import _draw, _labels, _prime
from threshold import ReportLimitExceeded, report


def _cuts(lo, counts, n):
    """Split at multiples of 2n observed hits, then at the row midpoint."""
    stops = [lo]
    seen = 0
    next_mass = 2*n
    for j, x in enumerate(counts, 1):
        assert 0 <= x <= n
        seen += x
        if next_mass < 32*n and seen >= next_mass:
            stops.append(lo+j)
            next_mass += 2*n
    assert seen == 32*n and len(stops) == 16
    stops.append(lo+len(counts))
    mid = lo + len(counts)//2
    if mid not in stops:
        for j, s in enumerate(stops):
            if s > mid:
                stops.insert(j, mid)
                break
    return list(zip(stops, stops[1:]))


def stream_report(m, n, key, hit, *, rng=None, stats=None, coefficients=None,
                  _audit=None):
    """Yield (row, column) pairs. Pass a Counter for diagnostics.

    The fixed coefficients and read-only _audit hook are for tests and
    reproducible replays. Iteration, not construction, invokes the oracles.
    The expectation is over random coefficients for a fixed input, not
    over arbitrary user-supplied coefficients.
    """
    if any(type(x) is not int or x < 0 for x in (m, n)):
        raise ValueError("dimensions")
    if not m or not n:
        return
    st = Counter()
    p = _prime(n)
    if coefficients is None:
        coefficients = _draw(p, Random() if rng is None else rng, st, exact=False)
    labels = _labels(p, n, coefficients)
    # Only a formally constant polynomial needs this special case.
    if not any(coefficients[1:]):
        st["constant_scan"] = 1
        for r in range(m):
            for j in range(n):
                if hit(r, j):
                    st["outputs"] += 1
                    yield r, j
    else:
        winners = _smawk(m, n, key)
        rows = [r for r, j in enumerate(winners) if hit(r, j)]
        del winners
        st["positive"] = len(rows)
        for start in range(0, len(rows), n):
            stack = [(start, min(start+n, len(rows)), 0)]
            st["blocks"] += 1
            while stack:
                lo, hi, depth = stack.pop()
                st["nodes"] += 1
                st["depth"] = max(st["depth"], depth)
                counts = [0]*(hi-lo)
                try:
                    out = report(hi-lo, n, lambda i, j: key(rows[lo+i], j),
                                 lambda i, j: hit(rows[lo+i], j),
                                 limit=32*n, _schedule=(p, labels), _counts=counts)
                except ReportLimitExceeded:
                    parts = _cuts(lo, counts, n)
                    st["splits"] += 1
                    st["discarded"] += 32*n
                    if _audit is not None:
                        _audit(rows, lo, hi, depth, counts, parts)
                    stack.extend((a, b, depth+1) for a, b in reversed(parts))
                else:
                    st["leaves"] += 1
                    if _audit is not None:
                        _audit(rows, lo, hi, depth, counts, [])
                    for i, cols in enumerate(out):
                        for j in cols:
                            st["outputs"] += 1
                            yield rows[lo+i], j
                    # No prior output block is needed by the next call.
                    del out, cols
                del counts
    if stats is not None:
        stats.update(st)
