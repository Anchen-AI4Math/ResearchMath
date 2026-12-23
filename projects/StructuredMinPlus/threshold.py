"""Las Vegas batched threshold reporting. See GUARDS.md.

Entries in each row have a strict key order with the TM implication.
The predicate hit(r, j) must define a prefix in that order.
"""
from collections import Counter
from random import Random

from product_bound import _smawk


class ReportLimitExceeded(Exception):
    """The report would exceed the supplied output budget. No partial result."""


def _merge(a, b):
    """Increasing disjoint subsequences."""
    i = j = 0
    out = []
    while i < len(a) and j < len(b):
        if a[i] < b[j]:
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1
    out.extend(a[i:])
    out.extend(b[j:])
    return out


def _winners(rows, cols, key):
    """Return distinct winners, their last row IDs and the index per row."""
    if not cols:
        return [], [], []
    ids = _smawk(len(rows), len(cols), lambda i, j: key(rows[i], cols[j]))
    winners, ends = [], []
    for i, j in enumerate(ids):
        x = cols[j]
        if not winners or x != winners[-1]:
            assert not winners or winners[-1] < x
            winners.append(x)
            ends.append(rows[i])
        else:
            ends[-1] = rows[i]
        ids[i] = len(ends)-1
    return winners, ends, ids


def _filter(rows, pending, guards, key, hit, by_col, st, emit):
    """Project winners onto pending columns, then test up to two rows each."""
    wins, ends, ids = _winners(rows, guards, key)
    if not wins:
        return [], pending
    starts = [rows[i] for i, j in enumerate(ids) if not i or j != ids[i-1]]
    k = 0
    survive = []
    for x in pending:
        while k < len(wins) and wins[k] < x:
            k += 1
        lo = k > 0
        hi = k < len(wins)
        if lo:
            i, a = ends[k-1], wins[k-1]
            if key(i, x) < key(i, a):
                survive.append(x)
                continue
        if hi:
            j, b = starts[k], wins[k]
            if key(j, x) < key(j, b):
                survive.append(x)
                continue
        # Each list includes all original row IDs hitting this guard.
        # A retired row can never hit an unprocessed column.
        st["covered"] += 1
        if lo:
            st["guard_entries"] += len(by_col[a])
            for r in by_col[a]:
                if r <= i and hit(r, x):
                    emit(x, r)
        if hi:
            st["guard_entries"] += len(by_col[b])
            for r in by_col[b]:
                if r >= j and hit(r, x):
                    emit(x, r)
    return wins, survive


def _layer(rows, cols, key, hit):
    """Yield the hits in one winner layer and return the residual rectangle."""
    wins, _, idx = _winners(rows, cols, key)
    active = []
    for r, k in zip(rows, idx, strict=True):
        if not hit(r, wins[k]):
            continue
        active.append(r)
        yield r, wins[k]
        for step in (-1, 1):
            j = k+step
            while 0 <= j < len(wins) and hit(r, wins[j]):
                yield r, wins[j]
                j += step
    rest = []
    p = 0
    for c in cols:
        if p < len(wins) and wins[p] == c:
            p += 1
        else:
            rest.append(c)
    assert p == len(wins)
    return active, rest


def _peel(rows, cols, key, hit, emit):
    layer = _layer(rows, cols, key, hit)
    while True:
        try:
            r, j = next(layer)
        except StopIteration as done:
            return done.value
        emit(j, r)


def report(m, n, key, hit, *, rng=None, stats=None, audit=None, limit=None,
           _schedule=None, _counts=None):
    """Return lists of qualifying column IDs by row, in arbitrary order.

    key(r,j) breaks ties before comparing. For standard leftmost TM data
    return (value, j). For Chan's weak rightmost convention use (value, -j).
    Only use hit functions downward closed for these exact keys.
    limit, if supplied, aborts before writing pair number limit+1.
    audit, if present, is a read-only test hook outside the running time.
    _schedule is internal, a field size and one hash per local column.
    _counts, if supplied, is an internal zeroed histogram. It includes
    successful writes even if a limit aborts the call.
    """
    if type(n) is not int or type(m) is not int or min(n, m) < 0:
        raise ValueError("dimensions")
    if limit is not None and (type(limit) is not int or limit < 0):
        raise ValueError("limit")
    if _counts is not None and len(_counts) != m:
        raise ValueError("histogram length")
    if _schedule is None:
        rng = Random() if rng is None else rng
    else:
        cutoff, labels = _schedule
        if cutoff < 1 or len(labels) != n:
            raise ValueError('schedule')
    st = Counter()
    by_col = [[] for _ in range(n)]

    used = 0

    def emit(x, r):
        nonlocal used
        if limit is not None and used >= limit:
            raise ReportLimitExceeded(used)
        by_col[x].append(r)
        if _counts is not None:
            _counts[r] += 1
        used += 1

    # Save only rows dropped on descent. Each row is in at most one frame.
    rr, cc = list(range(m)), list(range(n))
    frames = []
    while rr and cc:
        v = len(cc)
        st["node_rows"] += len(rr)
        st["node_cols"] += v
        if v == 1 or (_schedule is not None and cutoff == 1):
            st["leaf_tests"] += v*len(rr)
            for x in cc:
                for r in rr:
                    if hit(r, x):
                        emit(x, r)
            break
        winners = _smawk(len(rr), v, lambda i, j: key(rr[i], cc[j]))
        rows, dropped = [], []
        for r, j in zip(rr, winners, strict=True):
            (rows if hit(r, cc[j]) else dropped).append(r)
        if not rows:
            # rr still denotes this node's input, needed on return.
            break
        if _schedule is None:
            perm = list(range(v))
            rng.shuffle(perm)
            chosen = bytearray(v)
            for j in perm[:v//2]:
                chosen[j] = 1
            blue = [x for j, x in enumerate(cc) if chosen[j]]
            pending = [x for j, x in enumerate(cc) if not chosen[j]]
        else:
            cutoff //= 2
            blue = [x for x in cc if labels[x] < cutoff]
            pending = [x for x in cc if labels[x] >= cutoff]
            st["no_shrink"] += not pending
            st["empty_child"] += not blue
        # Child widths need not halve for a fixed hash. Save each column once.
        frames.append((pending, dropped))
        rr, cc = rows, blue

    while frames:
        pending, dropped = frames.pop()
        blue = cc
        cc = _merge(blue, pending)
        rows = rr

        # Group once by rounded sample column degree, preserving column order.
        buckets = [[] for _ in range(len(rows).bit_length()+1)]
        for x in blue:
            buckets[(max(1, len(by_col[x]))-1).bit_length()].append(x)
        active, prior = rows, []
        level = 0
        while active and pending:
            t = 1 << level
            guards = _merge(prior, buckets[level]) if level < len(buckets) else prior
            st["stages"] += 1
            st["guard_width"] += len(guards)
            st["weighted_before"] += t*len(pending)
            before = pending
            prior, pending = _filter(active, pending, guards, key, hit, by_col, st, emit)
            st["weighted_after"] += t*len(pending)
            if audit is not None:
                audit(rows, cc, blue, t, active, before, prior, pending, by_col)
            for _ in range(t):
                if not active or not pending:
                    break
                st["peels"] += 1
                st["peel_width"] += len(pending)
                st["peel_rows"] += len(active)
                active, pending = _peel(active, pending, key, hit, emit)
            level += 1

        rr = _merge(rows, dropped)
    assert len(rr) == m and len(cc) == n
    out = [[] for _ in range(m)]
    for j, rows in enumerate(by_col):
        for r in rows:
            out[r].append(j)
    st["outputs"] = used
    if stats is not None:
        stats.update(st)
    return out


def at_most(n, cost, limits, *, rightmost=False, **options):
    """Report all entries at or below the row's inclusive scalar threshold."""
    return report(len(limits), n, lambda r, j: (cost(r, j), -j if rightmost else j),
                  lambda r, j: cost(r, j) <= limits[r], **options)
