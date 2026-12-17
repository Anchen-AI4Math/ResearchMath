"""Deterministic unsorted row quotas in a complete leftmost-TM matrix.

See QUOTAS.md. No comparison sorting except on constant-size groups.
Internal column numbers always increase in the direction of the search.
"""
from collections import Counter


def _nth(a, j):
    """Distinct comparable keys. Deterministic linear selection."""
    while len(a) > 24:
        med = [sorted(a[i:i+5])[2] for i in range(0, len(a)-4, 5)]
        p = _nth(med, len(med)//2)
        lo = [x for x in a if x < p]
        if j < len(lo):
            a = lo
        elif j == len(lo):
            return p
        else:
            j -= len(lo)+1
            a = [x for x in a if x > p]
    return sorted(a)[j]


def _take(items, k, key):
    if k == 0:
        return []
    if len(items) <= k:
        return items[:]
    limit = _nth([key(c) for c in items], k-1)
    return [c for c in items if key(c) <= limit]


def _shrink(rows, cols, q, key, stats):
    """Return a sorted subsequence covering all true answers, q nonincreasing."""
    m, n = len(q), len(cols)
    stats["width"] += n
    if n <= 3*sum(q):
        return cols
    bucket, pending = [[] for _ in q], [[] for _ in q]
    threshold = [None]*m
    stream = list(reversed(range(n)))
    depth = 0
    deleted = replayed = 0
    while stream:
        c = stream.pop()
        i = depth-1
        if depth:
            # threshold[i] was frozen when bucket i last reached size 2q[i].
            assert c > bucket[i][-1]
            if key(rows[i], cols[c]) < threshold[i]:
                assert not pending[i] or c > pending[i][-1]
                pending[i].append(c)
                if len(pending[i]) == q[i]:
                    k = q[i]
                    depth -= 1
                    bucket[i] = [x for x in bucket[i]
                                 if key(rows[i], cols[x]) <= threshold[i]]
                    assert len(bucket[i]) == k
                    stream.extend(reversed(pending[i]))
                    pending[i] = []
                    replayed += k
                    deleted += k
                    stats["pops"] += 1
                continue
        if depth == m:
            deleted += 1
            continue
        g = bucket[depth]
        assert not g or g[-1] < c
        g.append(c)
        if len(g) == 2*q[depth]:
            threshold[depth] = _nth([key(rows[depth], cols[x]) for x in g],
                                    q[depth]-1)
            depth += 1
            stats["pushes"] += 1
    alive = bytearray(n)
    for group in bucket+pending:
        for c in group:
            assert not alive[c]
            alive[c] = 1
    keep = [c for j, c in enumerate(cols) if alive[j]]
    assert replayed <= deleted == n-len(keep)
    assert len(keep) <= 3*sum(q)
    stats["replayed"] += replayed
    stats["dropped"] += deleted
    return keep


def _falling(rows, cols, q, key, stats, marked):
    """All quotas positive, feasible and nonincreasing in this orientation."""
    m = len(q)
    stats["mass"] += sum(q)
    cols = _shrink(rows, cols, q, key, stats)
    n = len(cols)
    assert n >= q[0]
    out = [None]*m

    def fill(start, stop, candidates):
        stats["candidate_cells"] += (stop-start)*len(candidates)
        for i in range(start, stop):
            out[i] = _take(candidates, q[i], lambda c: key(rows[i], c))
            assert len(out[i]) == q[i]

    # First four rows pay for the next block. Directly scan any short tail.
    fill(0, min(4, m), cols)
    if m < 8:
        fill(min(4, m), m, cols)
        return out
    starts = range(4, m-3, 4)
    asks = [min(n, 2*q[s]) for s in starts]
    assert 2*sum(asks) <= sum(q)
    # Preserve actual column labels so entry queries do not grow with depth.
    anchors = _falling([rows[s+3] for s in starts], cols, asks, key, stats, marked)
    # List of still live column positions. Only remove cells while scanning
    # from the head, so this is a singly linked list with a dummy head at n.
    nxt = list(range(1, n+1))+[0]
    for s, group in zip(starts, anchors):
        t = q[s]
        if len(group) == n:
            fill(s, s+4, cols)
            continue
        for c in group:
            marked[c] = True
        pivot = _nth(group, t-1)
        extra = []
        prev, pos = n, nxt[n]
        while pos < n and cols[pos] < pivot:
            c = cols[pos]
            stats["prefix_visits"] += 1
            if marked[c]:
                prev = pos
            else:
                extra.append(c)
                nxt[prev] = nxt[pos]
                stats["prefix_drops"] += 1
            pos = nxt[prev]
        fill(s, s+4, group+extra)
        for c in group:
            marked[c] = False
    fill(m-m%4, m, cols)
    return out

def report(n, cost, quotas, holes=(), stats=None):
    """Return lists of original column IDs, in arbitrary order.

    n columns, one nonnegative request per row, clipped at remaining width.
    holes is a flat iterable of distinct (row, column) pairs.
    """
    if type(n) is not int or n < 0:
        raise ValueError("width")
    m = len(quotas)
    if any(type(x) is not int or x < 0 for x in quotas):
        raise ValueError("quota")
    if stats is None:
        stats = Counter()
    marked = bytearray(n)
    denied = [[] for _ in quotas]
    for r, c in holes:
        if type(r) is not int or type(c) is not int or not (0 <= r < m and 0 <= c < n):
            raise ValueError("hole")
        denied[r].append(c)
    active, q = [], []
    out = [[] for _ in quotas]
    for r, mask in enumerate(denied):
        for c in mask:
            if marked[c]:
                raise ValueError("duplicate")
            marked[c] = True
        for c in mask:
            marked[c] = False
        if quotas[r] and len(mask) < n:
            active.append(r)
            q.append(min(n, quotas[r]+len(mask)))
    if not q:
        return out

    def envelope(seq):
        top = 0
        ans = []
        for z in reversed(seq):
            top = max(top, z)
            ans.append(top)
        return ans[::-1]

    # Choose either orientation of the monotone majorant, or independent
    # dyadic groups with the same row order inside each group.
    f, b = envelope(q), envelope(q[::-1])
    bins = [[] for _ in range(n.bit_length()+1)]
    for r, x in zip(active, q):
        bins[(x-1).bit_length()].append(r)
    plans = [(rr, [min(n, 1 << j)]*len(rr))
             for j, rr in enumerate(bins) if rr]
    price = sum(n+sum(z) for _, z in plans)
    reverse = False
    if n+min(sum(f), sum(b)) <= price:
        reverse = sum(b) < sum(f)
        plans = [(active[::-1], b)] if reverse else [(active, f)]
    stats["groups"] += len(plans)
    stats["inflated"] += sum(sum(z) for _, z in plans)

    def key(r, c):
        original = n-1-c if reverse else c
        return cost(r, original), original

    for rr, demands in plans:
        results = _falling(rr, list(range(n)), demands, key, stats, marked)
        for r, group in zip(rr, results):
            for c in denied[r]:
                marked[c] = True
            if reverse:
                group = [n-1-c for c in group]
            legal = [c for c in group if not marked[c]]
            k = min(quotas[r], n-len(denied[r]))
            out[r] = _take(legal, k, lambda c: (cost(r, c), c))
            assert len(out[r]) == k
            for c in denied[r]:
                marked[c] = False
    return out
