"""Small random seeds for TM reporting and selection. See paper/reporting.tex.

The cubic labels are NOT conditionally independent across recursions.
stats and explicit seeds allow adversarial testing. Indices are zero based.
"""
from collections import Counter
from random import Random

from product_bound import _smawk
from quotas import _nth, _take
from threshold import report, ReportLimitExceeded


def _prime(n):
    """First prime >= max(n,2), via the linear sieve."""
    if n < 0:
        raise ValueError("width")
    primes = []
    composite = bytearray(2*n+3)
    for j in range(2, len(composite)):
        if not composite[j]:
            if j >= n:
                return j
            primes.append(j)
        for p in primes:
            if p*j >= len(composite):
                break
            composite[p*j] = 1
            if j % p == 0:
                break
    raise AssertionError("Bertrand")


def _poly(x, p, a):
    return (((a[3]*x+a[2]) % p*x+a[1]) % p*x+a[0]) % p


def _draw(p, rng, st, exact=True):
    w = (p-1).bit_length()
    a = []
    while len(a) < 4:
        x = rng.getrandbits(w)
        st["bits"] += w
        if not exact or x < p:
            a.append(x % p)
    return tuple(a)


def _labels(p, n, a):
    if len(a) != 4 or any(type(x) is not int or not 0 <= x < p for x in a):
        raise ValueError("field coefficients")
    return [_poly(j, p, a) for j in range(n)]


def short_report(m, n, key, hit, *, rng=None, stats=None, coefficients=None,
                 limit=None, audit=None):
    """One cubic. With supplied coefficients, no randomness and no time promise."""
    if type(n) is not int or type(m) is not int or min(m, n) < 0:
        raise ValueError("dimensions")
    st = Counter()
    p = _prime(n)
    if coefficients is None:
        coefficients = _draw(p, Random() if rng is None else rng, st, exact=False)
    labels = _labels(p, n, coefficients)
    answer = report(m, n, key, hit, stats=st, limit=limit, audit=audit,
                    _schedule=(p, labels))
    if stats is not None:
        stats.update(st)
    return answer


def short_global(m, n, key, k, *, rng=None, stats=None):
    """key(i,j) is a distinct globally comparable key extending the row orders."""
    if any(type(x) is not int or x < 0 for x in (m, n, k)):
        raise ValueError("sizes")
    k = min(k, m*n)
    if not k:
        return []
    rows = list(range(m))
    if m > k:
        wins = _smawk(m, n, key)
        rows = _take(rows, k, lambda i: key(i, wins[i]))
    u = len(rows)
    if u*n <= 256*k:
        return _take([(i, j) for i in rows for j in range(n)], k, lambda x: key(*x))

    st = Counter()
    rng = Random() if rng is None else rng
    p = _prime(max(u, n))
    rank = (16*k+u-1)//u

    def entry(i, j):
        return key(rows[i], j)

    while True:
        st["attempts"] += 1
        a, b, c = (_draw(p, rng, st) for _ in range(3))
        sample = [(entry(_poly(j, p, a) % u, _poly(j, p, b) % n), j)
                  for j in range(n)]
        pivot = _nth(sample, rank-1)[0]
        try:
            hits = report(u, n, entry, lambda r, j: entry(r, j) <= pivot,
                          limit=256*k, _schedule=(p, _labels(p, n, c)))
        except ReportLimitExceeded:
            st["oversize"] += 1
            continue
        pairs = [(r, col) for r, group in zip(rows, hits, strict=True) for col in group]
        if len(pairs) >= k:
            if stats is not None:
                stats.update(st)
            return _take(pairs, k, lambda x: key(*x))
        st["short"] += 1


def _quota_attempt(n, key, requests, p, location, guard, budget, width_budget, st,
                   *, _layout=None):
    """One trial. With interval metadata, guard is the four reporter residues."""
    def solve(cols, jobs, lo, size, layout):
        nonlocal budget, width_budget
        w = len(cols)
        if w > width_budget:
            st["width_abort"] += 1
            raise ReportLimitExceeded("width")
        width_budget -= w
        st["widths"] += w
        st["demand"] += sum(q for r, q in jobs)
        answers = [None]*len(jobs)
        quarter = size//4
        left, right = [], []
        if quarter:
            for x in cols:
                if location[x] < lo+quarter:
                    left.append(x)
                elif location[x] < lo+2*quarter:
                    right.append(x)
        active, unit = [], []
        for i, (r, q) in enumerate(jobs):
            if q == 1:
                unit.append(i)
            elif min(len(left), len(right)) < (q+1)//2:
                answers[i] = _take(cols, q, lambda x: key(r, x))
                st["direct"] += w
            else:
                active.append(i)
        if unit:
            def unit_key(i, j):
                return key(jobs[unit[i]][0], cols[j])
            if layout is None:
                wins = _smawk(len(unit), w, unit_key)
            else:
                wins = layout.restrict(unit).minima(unit_key)
            for i, j in zip(unit, wins, strict=True):
                answers[i] = [cols[j]]

        for turn, child in enumerate((left, right)):
            if not active:
                break
            tasks = [(jobs[i][0], (jobs[i][1]+1)//2) for i in active]
            sub = None if layout is None else layout.restrict(active)
            child_layout = None if sub is None else sub.columns(cols, child)
            small = solve(child, tasks, lo+turn*quarter, quarter, child_layout)
            pivots = [max(key(r, x) for x in row)
                      for (r, _), row in zip(tasks, small, strict=True)]

            def entry(i, j):
                return key(tasks[i][0], cols[j])

            def eligible(i, j):
                return entry(i, j) <= pivots[i]
            if sub is None:
                batch = report(len(tasks), w, entry, eligible, limit=budget,
                               _schedule=(p, [guard[x] for x in cols]))
            else:
                batch = sub.capped(entry, eligible, guard, budget)
            retry = []
            for i, indices in zip(active, batch, strict=True):
                r, q = jobs[i]
                budget -= len(indices)
                st["pairs"] += len(indices)
                if len(indices) < q:
                    assert not turn
                    retry.append(i)
                    st["retry_rows"] += 1
                else:
                    answers[i] = _take([cols[j] for j in indices], q, lambda x: key(r, x))
            active = retry
        assert all(a is not None for a in answers)
        return answers

    # Release per-attempt arrays even if a limit interrupted recursion.
    try:
        return solve(list(range(n)), requests, 0, p, _layout)
    finally:
        del solve


def short_quotas(n, key, quotas, *, rng=None, stats=None):
    """One hash tree for all rows and a separate shared reporting seed per attempt."""
    if type(n) is not int or n < 0 or any(type(q) is not int or q < 0 for q in quotas):
        raise ValueError("sizes")
    jobs = [(i, min(n, q)) for i, q in enumerate(quotas) if n and q]
    out = [[] for _ in quotas]
    if not jobs:
        return out
    st = Counter()
    rng = Random() if rng is None else rng
    p = _prime(n)
    cap = (1 << 14)*sum(q for r, q in jobs)
    while True:
        st["attempts"] += 1
        a = _labels(p, n, _draw(p, rng, st))
        b = _labels(p, n, _draw(p, rng, st))
        try:
            answers = _quota_attempt(n, key, jobs, p, a, b, cap, 8*n, st)
            break
        except ReportLimitExceeded:
            st["restarts"] += 1
    for (r, q), items in zip(jobs, answers, strict=True):
        assert len(items) == q
        out[r] = items
    if stats is not None:
        stats.update(st)
    return out


def window_key(bounds, n, key):
    """Complete nonempty [lo,hi) windows. Defined keys must be partial TM.

    For global comparison, defined keys must already be globally distinct.
    """
    if type(n) is not int or n < 0:
        raise ValueError("width")
    prev = (0, 0)
    for lo, hi in bounds:
        if (type(lo) is not int or type(hi) is not int or
                not 0 <= lo < hi <= n or lo < prev[0] or hi < prev[1]):
            raise ValueError("window")
        prev = (lo, hi)

    def entry(r, j):
        lo, hi = bounds[r]
        if j < lo:
            return (1, r, -j)
        if j >= hi:
            return (2, r, j)
        return (0, key(r, j))

    return entry
