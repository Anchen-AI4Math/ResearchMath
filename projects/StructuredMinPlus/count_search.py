"""Output-sensitive search with a column histogram instead of answer lists.

The input is a complete, one-way totally monotone matrix with strict
comparisons. hit selects a prefix in each row. All oracles are fixed.
The optional ordered version streams in increasing (row, column) order.
The default and raw versions both use O(n) working words, including buffers.
"""
from collections import Counter
from random import Random

from product_bound import _smawk
from short_seed import _labels, _prime
from threshold import _layer, _merge, _winners


def _thin_group(rows, cols, key, hit, st):
    """List all hits in a group of columns. Stop at marked misses only.

    If each winning column has at most a hits, the unmarked columns
    have at most 2*a inspections each. No bound need be given to the code.
    """
    if not cols:
        return
    wins, _, which = _winners(rows, cols, key)
    locations = []
    marked = bytearray(len(cols))
    for j, c in enumerate(cols):
        if len(locations) < len(wins) and c == wins[len(locations)]:
            marked[j] = 1
            locations.append(j)
    assert len(locations) == len(wins)
    st["group_cols"] += len(cols)
    st["group_rows"] += len(rows)
    st["nonwinners"] += len(cols)-len(wins)
    for r, index in zip(rows, which, strict=True):
        mid = locations[index]
        if not hit(r, cols[mid]):
            st["stops"] += 1
            continue
        yield r, cols[mid]
        for step in (-1, 1):
            k = mid+step
            while 0 <= k < len(cols):
                st["unmarked"] += 1-marked[k]
                if hit(r, cols[k]):
                    yield r, cols[k]
                elif marked[k]:
                    st["stops"] += 1
                    break
                else:
                    st["skipped_miss"] += 1
                k += step


def _partition(rows, pending, guards, key, degree, st):
    """Test each pending column at the two guard boundaries."""
    wins, last, pos = _winners(rows, guards, key)
    if not wins:
        return [], pending, []
    first = [rows[k] for k, w in enumerate(pos) if not k or pos[k-1] != w]
    g = 0
    keep, thin = [], []
    for c in pending:
        while g < len(wins) and wins[g] < c:
            g += 1
        if g and key(last[g-1], c) < key(last[g-1], wins[g-1]):
            keep.append(c)
            continue
        if g < len(wins) and key(first[g], c) < key(first[g], wins[g]):
            keep.append(c)
            continue
        # Both available guards beat c. No locations of their hits are stored.
        if (g and degree[wins[g-1]]) or (g < len(wins) and degree[wins[g]]):
            thin.append(c)
        else:
            st["proved_zero"] += 1
    return wins, keep, thin


def _walk(rows, n, key, hit, p, labels, st, audit=None):
    """One full traversal on <= n rows. Each hit increments one counter once."""
    degree = [0]*n
    stack = []
    cols = list(range(n))
    cutoff = p
    st["walks"] += 1
    while rows and cols:
        st["rows"] += len(rows)
        st["cols"] += len(cols)
        if len(cols) == 1 or cutoff == 1:
            st["leaf_area"] += len(rows)*len(cols)
            for c in cols:
                for r in rows:
                    if hit(r, c):
                        degree[c] += 1
                        yield r, c
            break
        win = _smawk(len(rows), len(cols), lambda i, j: key(rows[i], cols[j]))
        live, gone = [], []
        for r, k in zip(rows, win, strict=True):
            (live if hit(r, cols[k]) else gone).append(r)
        if not live:
            break
        cutoff //= 2
        chosen = [c for c in cols if labels[c] < cutoff]
        other = [c for c in cols if labels[c] >= cutoff]
        st["same"] += not other
        st["empty"] += not chosen
        stack.append((gone, other))
        rows, cols = live, chosen
    while stack:
        gone, pending = stack.pop()
        sample = cols
        cols = _merge(sample, pending)
        active = rows
        bins = [[] for _ in range(len(rows).bit_length()+1)]
        for c in sample:
            bins[(max(1, degree[c])-1).bit_length()].append(c)
        former = []
        level = 0
        while active and pending:
            t = 1 << level
            guards = _merge(former, bins[level]) if level < len(bins) else former
            st["guard_cols"] += len(guards)
            st["stages"] += 1
            st["stage_rows"] += t*len(active)
            st["width_before"] += t*len(pending)
            before = pending
            former, pending, thin = _partition(active, pending, guards, key, degree, st)
            st["width_after"] += t*len(pending)
            st["allowance"] += 4*t*len(thin)
            if audit is not None:
                audit(rows, sample, t, active, before, former, pending, thin, degree)
            for r, c in _thin_group(active, thin, key, hit, st):
                degree[c] += 1
                assert degree[c] <= 2*t
                yield r, c
            for _ in range(t):
                if not active or not pending:
                    break
                st["peel_width"] += len(pending)
                it = _layer(active, pending, key, hit)
                while True:
                    try:
                        r, c = next(it)
                    except StopIteration as end:
                        active, pending = end.value
                        break
                    degree[c] += 1
                    yield r, c
            level += 1
        rows = _merge(rows, gone)
    assert len(cols) == n
    st["found"] += sum(degree)


def _emit_ordered(items, start, stop, n):
    """Counting sort pairs by column inside each row. No comparison sorting."""
    by_col = [[] for _ in range(n)]
    for r, c in items:
        by_col[c].append(r)
    by_row = [[] for _ in range(stop-start)]
    for c, rs in enumerate(by_col):
        for r in rs:
            by_row[r-start].append(c)
    for r, cs in enumerate(by_row, start):
        for c in cs:
            yield r, c


def _slabs(start, hist, n):
    """The partition depends only on the input. Zero rows can trail a slab."""
    first = start
    size = 0
    for r, count in enumerate(hist, start):
        assert 0 <= count <= n
        size += count
        if size >= n:
            assert size < 2*n
            yield first, r+1, size
            first, size = r+1, 0
    if size:
        yield first, start+len(hist), size


def _ordered(start, stop, walk, n, st):
    hist = [0]*(stop-start)
    buffer = []
    for r, c in walk(start, stop):
        hist[r-start] += 1
        if buffer is not None:
            if len(buffer) == 2*n:
                buffer = None
            else:
                buffer.append((r, c))
    if buffer is not None:
        st["buffer"] = max(st["buffer"], len(buffer))
        yield from _emit_ordered(buffer, start, stop, n)
        return
    st["recounted_blocks"] += 1
    st["buffer"] = 2*n
    for a, b, size in _slabs(start, hist, n):
        st["slabs"] += 1
        st["reread"] += size
        yield from _emit_ordered(walk(a, b), a, b, n)


def counted_report(m, n, key, hit, *, ordered=True, rng=None, stats=None,
                   coefficients=None, _audit=None):
    """Yield all hits, using no more than four w-bit words.

    With ordered=True, output is lexicographic by row then column index.
    With ordered=False there is no replay or pair buffer, and output can
    mix rows within a block. Supplying coefficients fixes the tape and
    removes the expectation guarantee. _audit is a read-only test hook.
    """
    if (any(type(x) is not int or x < 0 for x in (m, n)) or
            not callable(key) or not callable(hit) or type(ordered) is not bool):
        raise ValueError("dimensions, oracles or order")
    if not m or not n:
        return
    p = _prime(n)
    st = Counter()
    if coefficients is None:
        rng = Random() if rng is None else rng
        w = (p-1).bit_length()
        words = [rng.getrandbits(w) for _ in range(4)]
        if any(type(x) is not int or not 0 <= x < (1 << w) for x in words):
            raise ValueError("random word")
        coefficients = [x % p for x in words]
        st["bits"] = 4*w
    labels = _labels(p, n, coefficients)

    def walk(start, stop):
        return _walk(list(range(start, stop)), n, key, hit, p, labels, st, _audit)

    for start in range(0, m, n):
        stop = min(m, start+n)
        st["blocks"] += 1
        stream = _ordered(start, stop, walk, n, st) if ordered else walk(start, stop)
        for item in stream:
            st["outputs"] += 1
            yield item
    assert st["found"] == st["outputs"]+st["reread"]
    assert st["unmarked"] <= st["allowance"] and st["stops"] <= 2*st["group_rows"]
    if stats is not None:
        stats.update(st)
