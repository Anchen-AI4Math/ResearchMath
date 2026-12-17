"""Las Vegas batched threshold reporting. See GUARDS.md.

Entries in each row have a strict key order with the TM implication.
The predicate hit(r, j) must define a prefix in that order.
"""
from collections import Counter
from random import Random

from product_bound import _smawk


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


def _filter(rows, pending, guards, key, hit, by_col, st):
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
                    by_col[x].append(r)
        if hi:
            st["guard_entries"] += len(by_col[b])
            for r in by_col[b]:
                if r >= j and hit(r, x):
                    by_col[x].append(r)
    return wins, survive


def _peel(rows, cols, key, hit, by_col):
    wins, _, idx = _winners(rows, cols, key)
    active = []
    for r, k in zip(rows, idx, strict=True):
        if not hit(r, wins[k]):
            continue
        active.append(r)
        by_col[wins[k]].append(r)
        for step in (-1, 1):
            j = k+step
            while 0 <= j < len(wins) and hit(r, wins[j]):
                by_col[wins[j]].append(r)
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


def report(m, n, key, hit, *, rng=None, stats=None, audit=None):
    """Return lists of qualifying column IDs by row, in arbitrary order.

    key(r,j) breaks ties before comparing. For standard leftmost TM data
    return (value, j). For Chan's weak rightmost convention use (value, -j).
    Only use hit functions downward closed for these exact keys.
    audit, if present, is a read-only test hook outside the running time.
    """
    if type(n) is not int or type(m) is not int or min(n, m) < 0:
        raise ValueError("dimensions")
    rng = Random() if rng is None else rng
    st = Counter()
    by_col = [[] for _ in range(n)]

    def solve(rr, cc):
        v = len(cc)
        if not rr or not v:
            return
        st["node_rows"] += len(rr)
        st["node_cols"] += v
        if v == 1:
            x = cc[0]
            by_col[x].extend(r for r in rr if hit(r, x))
            return
        winners = _smawk(len(rr), v, lambda i, j: key(rr[i], cc[j]))
        rows = [r for r, j in zip(rr, winners, strict=True) if hit(r, cc[j])]
        if not rows:
            return
        perm = list(range(v))
        rng.shuffle(perm)
        chosen = bytearray(v)
        for j in perm[:v//2]:
            chosen[j] = 1
        blue = [x for j, x in enumerate(cc) if chosen[j]]
        pending = [x for j, x in enumerate(cc) if not chosen[j]]
        solve(rows, blue)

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
            prior, pending = _filter(active, pending, guards, key, hit, by_col, st)
            st["weighted_after"] += t*len(pending)
            if audit is not None:
                audit(rows, cc, blue, t, active, before, prior, pending, by_col)
            for _ in range(t):
                if not active or not pending:
                    break
                st["peels"] += 1
                st["peel_width"] += len(pending)
                st["peel_rows"] += len(active)
                active, pending = _peel(active, pending, key, hit, by_col)
            level += 1

    solve(list(range(m)), list(range(n)))
    out = [[] for _ in range(m)]
    for j, rows in enumerate(by_col):
        for r in rows:
            out[r].append(j)
    st["outputs"] = sum(map(len, out))
    if stats is not None:
        stats.update(st)
    return out


def at_most(n, cost, limits, *, rightmost=False, **options):
    """Report all entries at or below the row's inclusive scalar threshold."""
    return report(len(limits), n, lambda r, j: (cost(r, j), -j if rightmost else j),
                  lambda r, j: cost(r, j) <= limits[r], **options)
