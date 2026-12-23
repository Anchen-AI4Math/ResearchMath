"""Product-parameter convolution and degree-bounded masking of Monge arrays.

See PRODUCT.md. All matrix coordinates start at zero. Use finite exact values.
A hole iterator must be repeatable across calls for a column.
"""

from math import inf

from convolution import clean, validated


def _smawk(n, m, cost):
    """Complete totally monotone matrix. Ties go to the smaller column."""
    opt = [None] * n

    def recurse(rows, columns):
        if not rows:
            return
        keep = []
        for c in columns:
            while keep:
                r = rows[len(keep)-1]
                if cost(r, keep[-1]) <= cost(r, c):
                    break
                keep.pop()
            if len(keep) < len(rows):
                keep.append(c)
        recurse(rows[1::2], keep)
        start = 0
        for k in range(0, len(rows), 2):
            r = rows[k]
            end = start
            if k+1 == len(rows):
                end = len(keep)-1
            else:
                while keep[end] != opt[rows[k+1]]:
                    end += 1
            opt[r] = min(keep[start:end+1], key=lambda c: cost(r, c))
            start = end

    # Break the recursive closure's self-reference. A caller may need
    # many layers before Python runs its cyclic garbage collector.
    try:
        recurse(range(n), range(m))
    finally:
        del recurse
    return opt


def _block(rows, first, width, cost, blocked, pos, best):
    """Resolve all unmasked ranges of one block on sorted active rows."""
    excluded = [[] for _ in rows]
    for j in range(width):
        for r in blocked(first+j):
            if pos[r] >= 0:
                excluded[pos[r]].append(j)

    def update(row, c):
        old = best[row]
        if old is None or (cost(row, c), c) < (cost(row, old), old):
            best[row] = c

    # Prefix queries in each dyadic right child. Reverse both axes for left.
    groups = [[[] for _ in range(width)] for _ in range(2)]
    for t, skip in enumerate(excluded):
        l = 0
        for stop in skip + [width]:
            h = stop-1
            if l == h:
                update(rows[t], first+l)
            elif l < h:
                shift = (l ^ h).bit_length()-1
                mid = (h >> shift) << shift
                groups[0][mid].append((h, t))
                groups[1][width-mid].append((width-1-l, len(rows)-1-t))
            l = stop+1

    for reverse in range(2):
        order = rows[::-1] if reverse else rows

        def column(j):
            return first + (width-1-j if reverse else j)

        def beats(t, new, old):
            # Compare at actual row IDs, never at a compressed row index.
            r = order[t]
            x, y = column(new), column(old)
            return (cost(r, x), x) < (cost(r, y), y)

        for left, queries in enumerate(groups[reverse]):
            if not queries:
                continue
            ends = [[] for _ in range(max(h for h, _ in queries)-left+1)]
            if reverse:
                queries.reverse()
            for h, t in queries:
                ends[h-left].append(t)
            hull = []
            for j, targets in enumerate(ends, left):
                while hull and beats(hull[-1][0], j, hull[-1][1]):
                    hull.pop()
                if not hull:
                    hull.append((0, j))
                elif beats(len(order)-1, j, hull[-1][1]):
                    lo, old = hull[-1]
                    hi = len(order)-1
                    while hi-lo > 1:
                        mid = (hi+lo)//2
                        if beats(mid, j, old):
                            hi = mid
                        else:
                            lo = mid
                    hull.append((hi, j))
                cursor = 0
                for t in targets:
                    while cursor+1 < len(hull) and hull[cursor+1][0] <= t:
                        cursor += 1
                    update(order[t], column(hull[cursor][1]))


def masked_minima(n, m, cost, blocked, d):
    """Leftmost legal minimum index in each row or None.

    cost is an oracle for a complete finite Monge matrix (promised).
    blocked(c) enumerates distinct blocked row IDs in column c in any order.
    d bounds both row and column degrees. Check the masks on the first pass.
    """
    if min(n, m, d) < 0:
        raise ValueError("negative size or degree")
    if not m or not n:
        return [None] * n
    opt = _smawk(n, m, cost)
    best = opt.copy()
    seen, degree = [-1]*n, [0]*n
    for c in range(m):
        for count, r in enumerate(blocked(c), 1):
            if not 0 <= r < n or seen[r] == c:
                raise ValueError("invalid or duplicate row")
            seen[r] = c
            degree[r] += 1
            if degree[r] > d or count > d:
                raise ValueError("degree exceeded")
            if opt[r] == c:
                best[r] = None
    if not d:
        return best

    pos = [-1]*n

    def process(active, start, stop):
        if not active:
            return
        # At most d*d active rows. Balance rows with the per-column cost.
        width = (len(active)+d-1)//d
        for k, r in enumerate(active):
            pos[r] = k
        for c in range(start, stop, width):
            _block(active, c, min(width, stop-c), cost, blocked, pos, best)
        for r in active:
            pos[r] = -1

    winners, groups = [], []
    for r, c in enumerate(opt):
        if not winners or c != winners[-1]:
            if len(winners) % d == 0:
                groups.append([])
            winners.append(c)
        if best[r] is None:
            groups[-1].append(r)
    for g, active in enumerate(groups):
        # If a full neighboring group does not exist, keep the whole fringe.
        start = winners[(g-1)*d] if g else 0
        stop = winners[(g+2)*d-1]+1 if (g+2)*d <= len(winners) else m
        process(active, start, stop)
    return best


def mixed(a, g, x, y):
    """Indices in x from a, unmarked positions outside y from convex g."""
    n = len(a) + len(g) - 1
    if not x:
        return [inf]*n
    height = max(max(map(abs, a)), max(map(abs, g)))
    slope = 8*height + 1

    def cost(t, c):
        i = x[c]
        j = t-i
        if j < 0:
            return a[i] + g[0] - j*slope
        if j >= len(g):
            return a[i] + g[-1] + (j-len(g)+1)*slope
        return a[i] + g[j]

    def blocked(c):
        return (x[c]+j for j in y)

    best = masked_minima(n, len(x), cost, blocked, len(y))
    return [cost(t, c) if c is not None and 0 <= t-x[c] < len(g) else inf
            for t, c in enumerate(best)]


def solve(a, b, ra=None, rb=None):
    """Only the values are returned. Optional exact completions are validated."""
    f, x = validated(a, ra)
    g, y = validated(b, rb)
    out = [inf] * (len(a)+len(b)-1)
    clean(a, b, f, g, x, y, out)
    for i in x:
        for j in y:
            out[i+j] = min(out[i+j], a[i]+b[j])
    return list(map(min, out, mixed(a, g, x, y), mixed(b, f, y, x)))
