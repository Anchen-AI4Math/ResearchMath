"""Fixed-length coins for reporting, row-prefix selection and global selection.

The results are exact on every tape. Time bounds assume an input fixed before
independent fair bits are supplied. Indices are zero based. The rows
are ordered by strict keys, as specified in paper/reporting.tex. No operation
checks the total-monotonicity promise.
"""
from collections import Counter
from random import Random

from product_bound import _smawk
from quotas import _nth, _take
from short_seed import _labels, _poly, _prime, _quota_attempt, short_report
from threshold import ReportLimitExceeded, report


def _tape(p, rng, st, *, params=4):
    """One quartic per trial coordinate plus a separate reporting cubic.

    The ideal field elements are perturbed ONCE for the whole algorithm.
    Either of the two tape sizes keeps the density ratio below three.
    """
    if params not in (4, 10):
        raise ValueError("tape size")
    width = (p - 1).bit_length() + (5 if params == 4 else 6)
    rng = Random() if rng is None else rng
    words = tuple(rng.getrandbits(width) for _ in range(5*params+4))
    if any(type(x) is not int or not 0 <= x < 1 << width for x in words):
        raise ValueError("invalid random word")
    st["bits"] += len(words) * width
    coeff = tuple(x % p for x in words)
    return tuple(coeff[j:j+5] for j in range(0, 5*params, 5)), coeff[5*params:]


def _trials(p, n, tape):
    """Independent quartics in the attempt number, evaluated lazily."""
    if not 0 <= n <= p or len(tape) not in (4, 10) or any(len(t) != 5 for t in tape):
        raise ValueError("invalid trial schedule")
    for j in range(n):
        yield tuple((_poly(j, p, a[1:]) * j + a[0]) % p for a in tape)


def _distinct_budget(n, tape):
    """One attempt suffices if all the later ones are identical."""
    return 1 if all(not any(a[1:]) for a in tape) else n


def bounded_quotas(n, key, quotas, *, rng=None, stats=None, _fixed=None):
    """Return the q[r] best column IDs per row, in arbitrary order.

    Quotas must be in 0..n. Uses at most 24*(ceil(log2 p)+5) bits where
    p is the smallest prime >= max(n,2). A constant tape is legal.
    """
    quotas = list(quotas)
    if (type(n) is not int or n < 0 or
            any(type(q) is not int or not 0 <= q <= n for q in quotas)):
        raise ValueError("dimensions or quota")
    jobs = [(r, q) for r, q in enumerate(quotas) if q]
    out = [[] for _ in quotas]
    if not jobs:
        return out
    st = Counter()
    p = _prime(n)
    tape, reporter = _tape(p, rng, st) if _fixed is None else _fixed
    guard = _labels(p, n, reporter)
    cap = (1 << 14) * sum(quotas)
    for a in _trials(p, _distinct_budget(n, tape), tape):
        st["attempts"] += 1
        try:
            result = _quota_attempt(n, key, jobs, p, _labels(p, n, a),
                                    guard, cap, 8*n, st)
        except ReportLimitExceeded:
            st["rejected"] += 1
            continue
        for (r, _), row in zip(jobs, result, strict=True):
            out[r] = row
        break
    else:
        st["fallback"] += 1
        cols = list(range(n))
        for r, q in jobs:
            out[r] = _take(cols, q, lambda j: key(r, j))
    if stats is not None:
        stats.update(st)
    return out


def _block_pivot(u, n, entry, k, p, a):
    """Sample every column at a shared offset in each consecutive row block."""
    b = min(u, n)
    rank = (8*k + b - 1) // b
    cells = []
    for j in range(n):
        offset = _poly(j, p, a) % b
        for i in range(offset, u, b):
            cells.append(entry(i, j))
    # The full blocks alone supply at least rank distinct keys, even
    # on tall matrices where rank can exceed the number of columns.
    assert rank <= len(cells)
    return _nth(cells, rank - 1)


def _stream_best(rows, n, key, k):
    """At most 2k live candidates, even on the deterministic fallback."""
    buf = []
    score = lambda ij: key(*ij)
    for r in rows:
        for j in range(n):
            buf.append((r, j))
            if len(buf) == 2*k:
                buf = _take(buf, k, score)
    return _take(buf, k, score)


def bounded_global(m, n, key, k, *, rng=None, stats=None):
    """Return the first k cells under a strict global order extending each row."""
    if (any(type(x) is not int or x < 0 for x in (m, n, k)) or k > m*n):
        raise ValueError("dimensions or rank")
    if not k:
        return []
    rows = list(range(m))
    if m > k:
        winners = _smawk(m, n, key)
        rows = _take(rows, k, lambda r: key(r, winners[r]))
    u = len(rows)
    if u*n <= 128*k:
        return _stream_best(rows, n, key, k)
    st = Counter()
    p = _prime(n)
    tape, reporter = _tape(p, rng, st)
    guard = (p, _labels(p, n, reporter))

    def entry(i, j):
        return key(rows[i], j)

    for a in _trials(p, _distinct_budget(n, tape), tape):
        st["attempts"] += 1
        pivot = _block_pivot(u, n, entry, k, p, a)
        try:
            hits = report(u, n, entry, lambda i, j: entry(i, j) <= pivot,
                          limit=128*k, _schedule=guard)
        except ReportLimitExceeded:
            st["oversize"] += 1
            continue
        pairs = [(r, j) for r, group in zip(rows, hits, strict=True) for j in group]
        if len(pairs) >= k:
            result = _take(pairs, k, lambda ij: key(*ij))
            break
        st["short"] += 1
    else:
        st["fallback"] += 1
        result = _stream_best(rows, n, key, k)
    if stats is not None:
        stats.update(st)
    return result


# Reporting already admits four fixed-length coefficient words.
bounded_report = short_report
