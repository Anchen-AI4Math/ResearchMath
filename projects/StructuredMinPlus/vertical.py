"""Search on interval columns via a discrete hierarchy of sampled minima.

All interfaces assume the strict row orders satisfy total monotonicity on
fully defined rectangles. The hierarchy and its record count are fixed by
the column labels. The reporting polynomial cannot affect either one.
See paper/journal/hierarchy.tex for the cost and finite-tape analysis.
"""
from collections import Counter
from dataclasses import dataclass, field
from math import isqrt
from random import Random

from bounded import _distinct_budget, _tape, _trials
from column_intervals import ColumnIntervals, _Layout
from product_bound import _smawk
from quotas import _take
from short_seed import _labels, _prime, _quota_attempt
from streaming import stream_report
from stream_select import _fallback_rank, _rank_attempt
from threshold import ReportLimitExceeded


def _rounds(v):
    return 1 + v.bit_length().bit_length()


def _alpha(n):
    """Pettie's alpha(n), with large Ackermann entries clipped at n."""
    if n <= 8:
        return 1
    limit = n.bit_length()
    row = [min(n, 1 << j) for j in range(limit+1)]
    height = 1
    while row[3] < n:
        nxt = [0, 2]
        for j in range(2, limit+1):
            t = nxt[j-1]
            nxt.append(n if t > limit else min(n, t*row[t]))
        row = nxt
        height += 1
    return height


def _factor(v, one_side=False):
    return _rounds(v)*(1 if one_side else _alpha(v))


def _one_side(m, bounds):
    return (all(a == 0 or a == b for a, b in bounds) or
            all(b == m or a == b for a, b in bounds))


def _schedule(v, prime):
    """Thresholds as counts of field elements. Last level includes all."""
    h = v.bit_length()-1
    while True:
        yield ((prime-1) >> h)+1
        if not h:
            break
        h = 4*h//5


class _Tape:
    """96 field coefficients for two independent depth-indexed labelings."""

    def __init__(self, prime, rng, st):
        self.p = prime
        w = (prime-1).bit_length()+7
        seed = [rng.getrandbits(w) for _ in range(96)]
        if any(type(x) is not int or not 0 <= x < 1 << w for x in seed):
            raise ValueError("invalid sampling word")
        self.seed = [x % prime for x in seed]
        st["bits"] += w*96

    def labels(self, v, depth, attempt):
        p = self.p
        assert 0 <= depth < p and 0 < v <= p and attempt in (0, 1)
        start = 48*attempt
        a = [(self.seed[i]+depth*self.seed[i+1]) % p
             for i in range(start, start+48, 2)]
        labels = []
        for j in range(v):
            val = 0
            for c in reversed(a):
                val = (val*j+c) % p
            labels.append(val)
        return labels


@dataclass
class _Cell:
    lo: int
    hi: int
    win: int | None
    candidates: list = field(default_factory=list)


def _append(out, a, b, win):
    if a == b:
        return
    if out and out[-1].win == win:
        assert out[-1].hi == a
        out[-1].hi = b
    else:
        out.append(_Cell(a, b, win))


def _slab(out, lo, hi, active, key, stride):
    """Emit maximal runs, inspecting gaps only between unequal winners."""
    if len(active) < 2:
        _append(out, lo, hi, active[0] if active else None)
        return
    marks = list(range(lo, hi, stride))
    if marks[-1] != hi-1:
        marks.append(hi-1)
    picks = _smawk(len(marks), len(active), lambda i, j: key(marks[i], active[j]))
    _append(out, lo, lo+1, active[picks[0]])
    for k in range(1, len(marks)):
        a, b = marks[k-1], marks[k]
        x, y = picks[k-1], picks[k]
        assert x <= y
        if x != y:
            inner = _smawk(b-a-1, y-x+1, lambda i, j: key(a+1+i, active[x+j]))
            for r, t in enumerate(inner, a+1):
                _append(out, r, r+1, active[x+t])
            _append(out, b, b+1, active[y])
        else:
            _append(out, a+1, b+1, active[x])


def _refine(old, labels, threshold, stride, bounds, key, st):
    """Return maximal runs in the NEW sample, gluing across old boundaries."""
    out = []
    for cell in old:
        cols = [j for j in cell.candidates if labels[j] < threshold]
        if cell.win is not None:
            cols.append(cell.win)
            cols.sort()
        a, b = cell.lo, cell.hi
        cuts = [a, b]
        for j in cols:
            lo, hi = bounds[j]
            if a < lo < b:
                cuts.append(lo)
            if a < hi < b:
                cuts.append(hi)
        cuts.sort()
        for x, y in zip(cuts, cuts[1:]):
            if x < y:
                live = [j for j in cols if bounds[j][0] <= x < bounds[j][1]]
                _slab(out, x, y, live, key, stride)
    st["runs"] += len(out)
    return out


def _events(m, bounds):
    """Sort inclusive endpoints once. Empty domains generate no events."""
    bins = [[] for _ in range(m)]
    for j, (a, b) in enumerate(bounds):
        if a < b:
            bins[a].append((a, 2*j))
            bins[b-1].append((b-1, 2*j+1))
    return [item for bucket in bins for item in bucket]


def _project(v, events, rows):
    """Convert original intervals to half-open ranks in an ordered subset."""
    ends = [0]*(2*v)
    k = 0
    for i, slot in events:
        while k < len(rows) and rows[k] < i:
            k += 1
        ends[slot] = k + int(slot % 2 == 1 and k < len(rows) and rows[k] == i)
    return ends


def _query(rows, old, events, width, key, hit, guard, st):
    """Run one group of row queries, batched by parent and by sqrt(width).

    hit accepts a position in rows and a local column. No key is read
    outside its domain. Returns (position in rows, local column).
    """
    if not rows:
        return
    ends = _project(width, events, rows)
    t = 0
    for cell in old:
        cols = cell.candidates
        u = t
        while u < len(rows) and rows[u] < cell.hi:
            u += 1
        if t < u and cols:
            step = isqrt(len(cols)-1)+1
            st["queries"] += u-t
            for a in range(t, u, step):
                b = min(u, a+step)
                def clip(x):
                    return min(b, max(a, x))-a

                local = [(clip(ends[2*j]), clip(ends[2*j+1])) for j in cols]
                layout = _Layout(b-a, local, 2)
                for i, x in layout.stream(lambda i, x: key(rows[a+i], cols[x]),
                                          lambda i, x: hit(a+i, cols[x]),
                                          guard, padded=False):
                    yield a+i, cols[x]
        t = u
    assert t == len(rows)


class _Full(Exception):
    """An attempted sample hierarchy would exceed its storage cap."""


def _conflicts(old, new, events, v, key, guard, remaining, st):
    """The four possible witnesses are endpoints of the two intervals.

    Check column ends by a sweep and cell ends by threshold reporting.
    Group witness events first by column so each final list is ordered.
    """
    by_column = [[] for _ in range(v)]

    def record(i, j):
        nonlocal remaining
        if not remaining:
            raise _Full()
        remaining -= 1
        by_column[j].append(i)

    k = 0
    for row, slot in events:
        while row >= new[k].hi:
            k += 1
        j, win = slot//2, new[k].win
        if win is None or key(row, j) < key(row, win):
            record(k, j)
            st["column_events"] += 1
    rows, ids = [], []
    for i, cell in enumerate(new):
        rows.append(cell.lo)
        ids.append(i)
        if cell.lo+1 < cell.hi:
            rows.append(cell.hi-1)
            ids.append(i)

    def beats(t, j):
        win = new[ids[t]].win
        return win is None or key(rows[t], j) < key(rows[t], win)

    for t, j in _query(rows, old, events, v, key, beats, guard, st):
        record(ids[t], j)
        st["cell_events"] += 1
    for j, targets in enumerate(by_column):
        for i in targets:
            out = new[i].candidates
            if not out or out[-1] != j:
                out.append(j)
                st["memberships"] += 1
    return remaining


def _build(m, bounds, key, events, p, labels, guard, cap, st, audit=None):
    """Budget every run, initial conflict and witness including duplicates."""
    v = len(bounds)
    all_cols = [j for j, (a, b) in enumerate(bounds) if a < b]
    old = [_Cell(0, m, None, all_cols)]
    remaining = cap-1-len(all_cols)
    if remaining < 0:
        raise _Full()
    levels = [old]
    if audit:
        audit(0, labels, old)
    for cutoff in _schedule(v, p):
        new = _refine(old, labels, cutoff, _rounds(v), bounds, key, st)
        remaining -= len(new)
        if remaining < 0:
            raise _Full()
        if cutoff < p:
            remaining = _conflicts(old, new, events, v, key, guard, remaining, st)
        if audit:
            audit(cutoff, labels, new)
        levels.append(new)
        old = new
    st["stored_bound"] = max(st["stored_bound"], cap-remaining)
    return levels


def _deliver(m, v, key, hit, levels, events, guard, st):
    """Each nonempty row belongs to its first sample with a hit."""
    active = range(m)
    for step in range(len(levels)-1, -1, -1):
        runs = levels[step]
        k = 0
        earlier, assigned = [], []
        for row in active:
            st["visits"] += 1
            while row >= runs[k].hi:
                k += 1
            win = runs[k].win
            if win is not None and hit(row, win):
                earlier.append(row)
            elif step+1 < len(levels):
                assigned.append(row)
        if assigned:
            st["assigned"] += len(assigned)
            for t, j in _query(assigned, runs, events, v, key,
                               lambda t, j: hit(assigned[t], j), guard, st):
                yield assigned[t], j
        active = earlier
        if not active:
            break
    assert not active


def _pieces(m, bounds, key, tape, guard, st, *, _cap=None, _group=None):
    """Yield one accepted hierarchy at a time or a singleton scan.

    Overflow depends only on labels. Sibling blocks may reuse all randomness.
    Reaching a child implies two failed trials at its fixed parent.
    """
    n = len(bounds)
    if not n or not m:
        return
    scale = _factor(min(n, m), _one_side(m, bounds))
    group = min(m, max(1, 8*m//scale)) if _group is None else _group
    cap = 64*m if _cap is None else _cap
    for start in range(0, n, group):
        stack = [(start, min(start+group, n), 0)]
        while stack:
            lo, hi, depth = stack.pop()
            st["depth"] = max(st["depth"], depth)
            if hi-lo == 1:
                st["singleton"] += 1
                yield lo, hi, None, None
                continue
            local = bounds[lo:hi]
            events = _events(m, local)
            for attempt in range(2):
                labels = tape.labels(hi-lo, depth, attempt)
                st["trials"] += 1
                try:
                    levels = _build(m, local, lambda i, j: key(i, lo+j), events,
                                    tape.p, labels, guard, cap, st)
                except _Full:
                    st["overflow"] += 1
                    continue
                st["accepted"] += 1
                yield lo, hi, levels, events
                del levels
                break
            else:
                st["splits"] += 1
                mid = (lo+hi)//2
                stack.extend([(mid, hi, depth+1), (lo, mid, depth+1)])


def _one_status(m, bounds, key, hit, tape, guard, st, *, minima=False, **limits):
    """One interval per column, no blank records passed to either oracle."""
    for a, b, levels, events in _pieces(m, bounds, key, tape, guard, st, **limits):
        if levels is None:
            for i in range(*bounds[a]):
                if minima or hit(i, a):
                    yield i, a
        elif minima:
            for cell in levels[-1]:
                if cell.win is not None:
                    for i in range(cell.lo, cell.hi):
                        yield i, a+cell.win
        else:
            for i, j in _deliver(m, b-a, lambda i, j: key(i, a+j),
                                 lambda i, j: hit(i, a+j), levels, events, guard, st):
                yield i, a+j
        del levels, events


class _FastLayout(_Layout):
    """Separate constant-status columns from those with a domain endpoint."""

    def __init__(self, m, bounds, tape, guard, st):
        super().__init__(m, bounds, 2)
        self.tape, self.guard, self.st = tape, guard, st

    def _copy(self, x):
        return _FastLayout(x.m, x.bounds, self.tape, self.guard, self.st)

    def restrict(self, keep):
        return self._copy(super().restrict(keep))

    def columns(self, old, new):
        return self._copy(super().columns(old, new))

    def block(self, lo, hi):
        return self._copy(super().block(lo, hi))

    def fragments(self, padded):
        yield self.bounds
        if padded:
            # A completely blank column, even if represented by an
            # interior empty interval, belongs to one complete rectangle.
            yield [(0, lo if lo < hi else 0) for lo, hi in self.bounds]
            yield [(hi if lo < hi else 0, self.m) for lo, hi in self.bounds]

    def parts(self, padded):
        for bounds in self.fragments(padded):
            full, partial = [], []
            for j, (a, b) in enumerate(bounds):
                if a < b:
                    (full if b-a == self.m else partial).append(j)
            if full:
                self.st["full_width"] += len(full)
                yield full, None
            if partial:
                self.st["partial_width"] += len(partial)
                yield partial, [bounds[j] for j in partial]

    def search(self, key, hit, padded):
        """Each nonempty part uses its column subsequence in input order."""
        for cols, bounds in self.parts(padded):
            def cost(i, x):
                return key(i, cols[x])

            def good(i, x):
                return hit(i, cols[x])

            if bounds is not None:
                result = _one_status(self.m, bounds, cost, good, self.tape, self.guard,
                                     self.st, minima=hit is None)
            elif hit is None:
                result = enumerate(_smawk(self.m, len(cols), cost))
            else:
                p = _prime(len(cols))
                result = stream_report(self.m, len(cols), cost, good,
                                       coefficients=tuple(a % p for a in self.guard))
            for i, x in result:
                yield i, cols[x]

    def minima(self, key):
        best = [None]*self.m
        for i, j in self.search(key, None, True):
            if best[i] is None or key(i, j) < key(i, best[i]):
                best[i] = j
        assert all(x is not None for x in best)
        return best

    def stream(self, key, hit, guard, padded=True):
        assert guard == self.guard
        yield from self.search(key, hit, padded)


def _setup(inst, rng, st, size=0):
    p = _prime(inst.n)
    if rng is None:
        rng = Random()
    tape = _Tape(p, rng, st)
    if size:
        schedule, guard = _tape(p, rng, st, params=size)
    else:
        w = (p-1).bit_length()+7
        words = [rng.getrandbits(w) for _ in range(4)]
        if any(type(x) is not int or not 0 <= x < 1 << w for x in words):
            raise ValueError("invalid guard word")
        guard = tuple(x % p for x in words)
        st["bits"] += 4*w
        schedule = None
    return _FastLayout(inst.m, inst.layout.bounds, tape, guard, st), schedule


class VerticalSearch(ColumnIntervals):
    """The sampled hierarchy for arbitrary column intervals.

    Inherit the input checks, capacity array and artificial order only.
    Each interface uses O(m+n) worst-case working words.
    """

    def __init__(self, m, bounds, key):
        super().__init__(m, bounds, key)

    def minima(self, *, rng=None, stats=None):
        """Return a column per row, with None exactly on empty rows."""
        if not self.total:
            return [None]*self.m
        st = Counter()
        layout, _ = _setup(self, rng, st)
        result = layout.minima(self._entry)
        if stats is not None:
            stats.update(st)
        return [j if c else None for j, c in zip(result, self.capacity)]

    def report(self, hit, *, rng=None, stats=None):
        """List all hits, without revealing artificial entries."""
        if not self.total:
            return
        if not callable(hit):
            raise ValueError("hit predicate")
        st = Counter()
        layout, _ = _setup(self, rng, st)
        for i, j in layout.stream(self.key, hit, layout.guard, padded=False):
            st["outputs"] += 1
            yield i, j
        if stats is not None:
            stats.update(st)

    def quotas(self, q, *, rng=None, stats=None):
        """Yield the first q[i] defined cells per row. Padded pivots count."""
        q = list(q)
        if len(q) != self.m or any(type(x) is not int or not 0 <= x <= self.capacity[i]
                                   for i, x in enumerate(q)):
            raise ValueError("quota")
        jobs = [(i, x) for i, x in enumerate(q) if x]
        if not jobs:
            return
        st = Counter()
        n = self.n
        layout, schedule = _setup(self, rng, st, 4)
        p = layout.tape.p
        pos = layout.restrict([i for i, _ in jobs])
        lo = 0
        while lo < len(jobs):
            hi, size = lo, 0
            while hi < len(jobs) and size < n:
                size += jobs[hi][1]
                hi += 1
            st["batches"] += 1
            st["max_demand"] = max(st["max_demand"], size)
            records = jobs[lo:hi]
            batch = pos.block(lo, hi)
            st["batch_partial"] += sum(0 < b-a < hi-lo for a, b in batch.bounds)
            for params in _trials(p, _distinct_budget(n, schedule), schedule):
                st["attempts"] += 1
                try:
                    ans = _quota_attempt(n, self._entry, records, p, _labels(p, n, params),
                                         batch.guard, (1 << 14)*size, 8*n, st, _layout=batch)
                    break
                except ReportLimitExceeded:
                    st["rejected"] += 1
            else:
                st["fallback"] += 1
                ans = [_take(list(range(n)), x, lambda j: self._entry(i, j))
                       for i, x in records]
            for (i, x), row in zip(records, ans, strict=True):
                assert len(row) == x
                for j in row:
                    st["outputs"] += 1
                    yield i, j
            del ans, row
            lo = hi
        if stats is not None:
            stats.update(st)

    def global_best(self, k, *, rng=None, stats=None):
        """Yield the k globally best cells, using linear workspace."""
        if type(k) is not int or not 0 <= k <= self.total:
            raise ValueError("global count")
        if not k:
            return
        st = Counter()
        whole, schedule = _setup(self, rng, st, 10)
        rows = list(range(self.m))
        if self.m > k:
            wins = whole.minima(self._entry)
            rows = _take(rows, k, lambda i: self._entry(i, wins[i]))
        layout = whole.restrict(rows)
        p, u, n = layout.tape.p, len(rows), self.n

        def key(i, j):
            return self._entry(rows[i], j)

        for params in _trials(p, _distinct_budget(n, schedule), schedule):
            st["attempts"] += 1
            value = _rank_attempt(u, n, key, k, u+n, p, params, layout.guard, st,
                                  _layout=layout)
            if value is not None:
                break
        else:
            st["fallback"] += 1
            value = _fallback_rank(u, n, key, k, u+n)
        for i, j in layout.stream(key, lambda i, j: key(i, j) <= value, layout.guard):
            st["outputs"] += 1
            yield rows[i], j
        assert st["outputs"] == k
        if stats is not None:
            stats.update(st)
