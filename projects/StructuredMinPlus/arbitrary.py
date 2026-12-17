"""Offline row minima with arbitrary exclusions in a complete TM oracle.

See MASKED.md. Rows and columns are zero-based. Ties go to the smaller
column. Explicit stacks avoid Python recursion limits on nested gaps.
"""
from collections import Counter
from math import inf

from convolution import clean, validated
from product_bound import _smawk


def _by_row(rows, cols, masks, cost, relax, pos, mark, stats):
    """Bounded row degree. Only read lists of columns that win here."""
    pending = [(rows, 0, len(cols))]
    while pending:
        rr, lo, hi = pending.pop()
        if not rr or lo == hi:
            continue
        stats["row_width"] += hi-lo
        stats["row_visits"] += len(rr)
        wins = _smawk(len(rr), hi-lo, lambda i, j: cost(rr[i], cols[lo+j]))
        winners = []
        for t, j in enumerate(wins):
            if not winners or winners[-1] != lo+j:
                winners.append(lo+j)
            wins[t] = len(winners)-1
            pos[rr[t]] = t

        banned = [[] for _ in rr]
        for j in winners:
            for r in masks[j]:
                stats["row_holes_read"] += 1
                if pos[r] >= 0:
                    banned[pos[r]].append(cols[j])
        for r in rr:
            pos[r] = -1

        ends = [lo-1] + winners + [hi]
        gaps = [[] for _ in range(len(winners)+1)]
        for t, r in enumerate(rr):
            for c in banned[t]:
                mark[c] = True
            for side in (-1, 1):
                k = wins[t]
                while 0 <= k < len(winners):
                    c = cols[winners[k]]
                    if not mark[c]:
                        relax(r, c)
                        break
                    g = k + (side == 1)
                    if ends[g]+1 < ends[g+1]:
                        gaps[g].append(r)
                    k += side
            for c in banned[t]:
                mark[c] = False

        for j, group in enumerate(gaps):
            if group:
                pending.append((group, ends[j]+1, ends[j+1]))


def _peel(rows, cols, masks, cost, relax, pos, mark, stats):
    """Row bound, using global layers instead of separate gaps."""
    rr = rows
    remaining = list(range(len(cols)))
    while rr and remaining:
        stats["row_width"] += len(remaining)
        stats["row_visits"] += len(rr)
        wins = _smawk(len(rr), len(remaining),
                      lambda i, j: cost(rr[i], cols[remaining[j]]))
        layer, rest = [], []
        banned = [[] for _ in rr]
        for t, r in enumerate(rr):
            pos[r] = t
        # Partition the columns in order. Remap the sorted row winners
        # to indices in the layer in the same pass.
        t = 0
        for k, j in enumerate(remaining):
            if t == len(wins) or wins[t] != k:
                rest.append(j)
                continue
            while t < len(wins) and wins[t] == k:
                wins[t] = len(layer)
                t += 1
            layer.append(cols[j])
            for r in masks[j]:
                stats["row_holes_read"] += 1
                if pos[r] >= 0:
                    banned[pos[r]].append(cols[j])

        active = []
        for t, r in enumerate(rr):
            pos[r] = -1
            for c in banned[t]:
                mark[c] = True
            k = wins[t]
            if not mark[layer[k]]:
                relax(r, layer[k])
            else:
                active.append(r)
                for side in (-1, 1):
                    j = k+side
                    while 0 <= j < len(layer):
                        if not mark[layer[j]]:
                            relax(r, layer[j])
                            break
                        j += side
            for c in banned[t]:
                mark[c] = False
        rr, remaining = active, rest


def _by_col(rows, cols, masks, cost, relax, blocked, stats):
    """Bounded column degree. Sweep the gaps in both directions."""
    if not rows or not cols:
        return
    stats["col_width"] += len(cols)
    stats["col_rows"] += len(rows)
    wins = _smawk(len(rows), len(cols), lambda i, j: cost(rows[i], cols[j]))
    starts = [[] for _ in cols]
    for r, j in zip(rows, wins):
        starts[j].append(r)
    for order in (range(len(cols)), reversed(range(len(cols)))):
        live = []
        for j in order:
            for r in masks[j]:
                blocked[r] = True
            live.extend(starts[j])
            stats["sweep"] += len(live)
            for r in live:
                if not blocked[r]:
                    relax(r, cols[j])
            if starts[j]:
                live = [r for r in live if blocked[r]]
            for r in masks[j]:
                blocked[r] = False


def minima(n, m, cost, holes, stats=None, *, gaps=False):
    """Return the smallest legal minimizing columns or None.

    cost(r,c) must be defined and leftmost totally monotone even at
    forbidden positions. holes(c) yields distinct forbidden rows, in any
    order. It is called exactly once per column.
    """
    if min(n, m) < 0:
        raise ValueError("negative dimensions")
    if stats is None:
        stats = Counter()
    best = [None]*n
    seen, pos, blocked = [-1]*n, [-1]*n, [False]*n
    mark = [False]*m

    def relax(r, c):
        old = best[r]
        if old is None or (cost(r, c), c) < (cost(r, old), old):
            best[r] = c

    def level(d):
        return max(1, d).bit_length()-1

    def slab(left, masks):
        stats["slabs"] += 1
        degree = [0]*n
        for mask in masks:
            for r in mask:
                degree[r] += 1
        row_level = list(map(level, degree))
        size = 1+max(level(n), level(len(masks)))
        # Each task stores (row IDs, column IDs, local holes by column).
        row_jobs = [([], [], []) for _ in range(size)]
        col_jobs = [([], [], []) for _ in range(size)]
        for r, i in enumerate(row_level):
            row_jobs[i][0].append(r)
            for j in range(i):
                col_jobs[j][0].append(r)
        for c, mask in enumerate(masks, left):
            j = level(len(mask))
            col_jobs[j][1].append(c)
            col_jobs[j][2].append([])
            for i in range(j+1):
                row_jobs[i][1].append(c)
                row_jobs[i][2].append([])
            for r in mask:
                i = row_level[r]
                job = row_jobs[i] if i <= j else col_jobs[j]
                job[2][-1].append(r)

        for job in row_jobs:
            (_by_row if gaps else _peel)(*job, cost, relax, pos, mark, stats)
        for job in col_jobs:
            _by_col(*job, cost, relax, blocked, stats)

    batch, first, count = [], 0, 0
    for c in range(m):
        mask = []
        for r in holes(c):
            if not isinstance(r, int) or not 0 <= r < n or seen[r] == c:
                raise ValueError("invalid or duplicate forbidden row")
            seen[r] = c
            mask.append(r)
        if count+len(mask) > n+m:
            slab(first, batch)
            batch, first, count = [], c, 0
        count += len(mask)
        batch.append(mask)
    if batch:
        slab(first, batch)
    return best


def mixed(a, g, x, y, stats=None):
    if not x:
        return [inf]*(len(a)+len(g)-1)
    slope = 8*max(max(map(abs, a)), max(map(abs, g)))+1

    def cost(t, c):
        j = t-x[c]
        i = min(max(j, 0), len(g)-1)
        return a[x[c]]+g[i]+slope*abs(j-i)

    best = minima(len(a)+len(g)-1, len(x), cost,
                  lambda c: (x[c]+j for j in y), stats)
    return [cost(t, c) if c is not None and 0 <= t-x[c] < len(g) else inf
            for t, c in enumerate(best)]


def solve(a, b, ra=None, rb=None):
    f, x = validated(a, ra)
    g, y = validated(b, rb)
    out = [inf]*(len(a)+len(b)-1)
    clean(a, b, f, g, x, y, out)
    for i in x:
        for j in y:
            out[i+j] = min(out[i+j], a[i]+b[j])
    return list(map(min, out, mixed(a, g, x, y), mixed(b, f, y, x)))
