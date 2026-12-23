"""A deterministic one-pass checker for row-ordered complete-matrix answers.

This module uses only the standard library. No sample, seed, transcript,
or search code is needed. The matrix ordering, prefix condition, fixed
oracles and strictness are input promises. See paper/journal/verifier.tex.
"""
from collections import Counter


class _Invalid(Exception):
    pass


def _minima(rows, cols, key, st):
    """Iterative SMAWK. Retain the first, third, ... rows for recursion."""
    answer = [None]*len(rows)
    ids, active, frames = list(range(len(rows))), cols, []
    while True:
        reduced = []
        for c in active:
            while reduced:
                r = rows[ids[len(reduced)-1]]
                st["comparisons"] += 1
                if not key(r, c) < key(r, reduced[-1]):
                    break
                reduced.pop()
            if len(reduced) < len(ids):
                reduced.append(c)
        if len(ids) == 1:
            answer[ids[0]] = reduced[0]
            break
        frames.append((ids, reduced))
        ids = ids[::2]
        active = reduced
    while frames:
        ids, red = frames.pop()
        left = 0
        for k in range(1, len(ids), 2):
            while red[left] != answer[ids[k-1]]:
                left += 1
            right = left
            if k+1 == len(ids):
                right = len(red)-1
            else:
                while red[right] != answer[ids[k+1]]:
                    right += 1
            r = rows[ids[k]]
            x = red[left]
            for t in range(left+1, right+1):
                st["comparisons"] += 1
                if key(r, red[t]) < key(r, x):
                    x = red[t]
            answer[ids[k]] = x
            left = right
    return answer


def _block(lo, hi, key, good, bounds, need_min, st):
    """Partition the matrix, stopping immediately on an overdrawn column.

    good is a prefix predicate. need_min requests the smallest omitted key.
    An empty set of omissions has value None. No coordinate list is kept.
    """
    rows, pending = list(range(lo, hi)), list(range(len(bounds)))
    seen = [0]*len(bounds)
    omitted = None

    def inspect(i, j):
        nonlocal omitted
        if good(i, j):
            st["yes"] += 1
            seen[j] += 1
            if seen[j] > bounds[j]:
                raise _Invalid("surplus")
            return True
        st["no"] += 1
        if need_min:
            x = key(i, j)
            if omitted is None or x < omitted:
                omitted = x
        return False

    def sweep(group, expand):
        """For light columns scan past unmarked misses. Otherwise peel."""
        winners = _minima(rows, group, key, st)
        marks = []
        pos = []
        k = 0
        for c in group:
            marks.append(k < len(winners) and c == winners[k])
            while k < len(winners) and c == winners[k]:
                pos.append(len(marks)-1 if expand else None)
                k += 1
        assert k == len(winners)
        if expand:
            order = group
        else:
            order = []
            for k, c in enumerate(winners):
                if k == 0 or c != winners[k-1]:
                    order.append(c)
                pos[k] = len(order)-1
        keep = []
        for i, slot in zip(rows, pos, strict=True):
            if not inspect(i, order[slot]):
                continue
            if not expand:
                keep.append(i)
            for step in (-1, 1):
                k = slot+step
                while 0 <= k < len(order):
                    if not inspect(i, order[k]):
                        if not expand or marks[k]:
                            break
                        st["unmarked_miss"] += 1
                    k += step
        if not expand:
            return keep, [c for c, marked in zip(group, marks, strict=True) if not marked]

    t = 0
    while rows and pending:
        st["stages"] += 1
        st["row_visits"] += len(rows)
        st["width"] += len(pending)
        light, heavy = [], []
        for j in pending:
            (light if bounds[j] <= t else heavy).append(j)
        if light:
            sweep(light, True)
        if not heavy:
            break
        rows, pending = sweep(heavy, False)
        t += 1
    if seen != bounds:
        raise _Invalid("degree")
    return omitted


def _check(m, n, key, pairs, st, *, hit=None, quotas=None, rank=None):
    """Read only one pending item across a block boundary."""
    if not callable(key) or any(type(x) is not int or x < 0 for x in (m, n)):
        raise ValueError("dimensions or key")
    if hit is not None and not callable(hit):
        raise ValueError("hit predicate")
    if quotas is not None and (len(quotas) != m or
            any(type(q) is not int or not 0 <= q <= n for q in quotas)):
        raise ValueError("quota vector")
    if rank is not None and (type(rank) is not int or not 0 <= rank <= m*n):
        raise ValueError("global request")
    source, stop = iter(pairs), object()
    item = next(source, stop)
    stamps = [-1]*n
    previous = -1
    greatest = least = None
    for lo in range(0, m, max(n, 1)):
        hi = min(m, lo+max(n, 1))
        sizes, worst, degree = [0]*(hi-lo), [None]*(hi-lo), [0]*n
        st["blocks"] += 1
        st["height"] = max(st["height"], hi-lo)
        while item is not stop:
            if type(item) not in (tuple, list) or len(item) != 2:
                raise _Invalid("format")
            i, j = item
            if type(i) is not int or type(j) is not int or not 0 <= i < m or not 0 <= j < n:
                raise _Invalid("bounds")
            if i < previous or i < lo:
                raise _Invalid("order")
            if i >= hi:
                break
            if stamps[j] == i:
                raise _Invalid("duplicate")
            previous, stamps[j] = i, i
            degree[j] += 1
            sizes[i-lo] += 1
            st["read"] += 1
            if hit is not None:
                if not hit(i, j):
                    raise _Invalid("miss")
            else:
                value = key(i, j)
                if worst[i-lo] is None or worst[i-lo] < value:
                    worst[i-lo] = value
                if rank is not None and (greatest is None or greatest < value):
                    greatest = value
            item = next(source, stop)
        if quotas is not None and any(sizes[i-lo] != quotas[i] for i in range(lo, hi)):
            raise _Invalid("quota")

        def prefix(i, j):
            bound = worst[i-lo]
            return bound is not None and not bound < key(i, j)

        value = _block(lo, hi, key, hit if hit is not None else prefix,
                       degree, rank is not None, st)
        if value is not None and (least is None or value < least):
            least = value
    if item is not stop:
        raise _Invalid("bounds")
    if rank is not None:
        if st["read"] != rank:
            raise _Invalid("size")
        if greatest is not None and least is not None and not greatest < least:
            raise _Invalid("exchange")


def _validate(m, n, key, pairs, stats, **task):
    st = Counter()
    try:
        _check(m, n, key, pairs, st, **task)
    except _Invalid as bad:
        st["reject_"+str(bad)] += 1
        accepted = False
    else:
        st["accepted"] = 1
        accepted = True
    if stats is not None:
        stats.update(st)
    return accepted


def check_report(m, n, key, hit, pairs, *, stats=None):
    """Accept exactly the full list of hits in nondecreasing row order."""
    if not callable(hit):
        raise ValueError("hit predicate")
    return _validate(m, n, key, pairs, stats, hit=hit)


def check_quotas(n, key, quotas, pairs, *, stats=None):
    """Check every prefix. The quota vector is a read-only sequence."""
    return _validate(len(quotas), n, key, pairs, stats, quotas=quotas)


def check_global(m, n, key, k, pairs, *, stats=None):
    """Use globally distinct keys. A key cannot be None."""
    if type(k) is not int:
        raise ValueError("global request")
    return _validate(m, n, key, pairs, stats, rank=k)
