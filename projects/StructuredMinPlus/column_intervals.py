"""Thresholds, row quotas and global selection on a partial TM matrix.

Column j is defined on the half-open interval bounds[j]. The strict
TM implication is required only on fully defined 2 by 2 rectangles.
The algorithms never query a blank. See paper/journal/intervals.tex.
"""
from collections import Counter
from random import Random

from bounded import _distinct_budget, _tape, _trials
from product_bound import _smawk
from quotas import _take
from short_seed import _draw, _labels, _prime, _quota_attempt
from stream_select import _fallback_rank, _rank_attempt
from streaming import stream_report
from threshold import ReportLimitExceeded


class _Layout:
    """Row intervals in the current local row and column orders."""

    def __init__(self, m, bounds, depth):
        self.m, self.bounds, self.depth = m, bounds, depth

    def restrict(self, keep):
        # keep contains increasing local row indices. One rank array is
        # shared by ALL endpoints, with no binary search per column.
        ranks = [0]*(self.m+1)
        for i in keep:
            ranks[i+1] = 1
        for i in range(self.m):
            ranks[i+1] += ranks[i]
        return _Layout(len(keep), [(ranks[a], ranks[b]) for a, b in self.bounds],
                       self.depth)

    def block(self, lo, hi):
        def clip(x):
            return min(max(lo, x), hi)-lo
        return _Layout(hi-lo, [(clip(a), clip(b)) for a, b in self.bounds], self.depth)

    def columns(self, old, new):
        k = 0
        out = []
        for j, col in enumerate(old):
            if k < len(new) and col == new[k]:
                out.append(self.bounds[j])
                k += 1
        assert k == len(new)
        return _Layout(self.m, out, self.depth)

    def rectangles(self, padded=True):
        """Disjoint rectangles, each wholly defined or wholly blank.

        At each node group all complete children of one fragment together.
        Only the two partial end children can have further descendants.
        The ordered column list of every group is a subsequence of the input.
        """
        if not self.m or not self.bounds:
            return
        bits = (self.m-1).bit_length()
        shift = max(1, (bits+self.depth-1)//self.depth)
        fan = 1 << shift
        height = max(1, (bits+shift-1)//shift)
        span = 1 << (height*shift)
        initial = []
        for j, (a, b) in enumerate(self.bounds):
            if padded and a:
                initial.append((j, 0, a, 1))
            if a < b:
                initial.append((j, a, b, 0))
            if padded and b < self.m:
                initial.append((j, b, self.m, 1))
        stack = [(0, span, initial)]
        while stack:
            origin, span, fragments = stack.pop()
            step = span//fan
            assert step
            groups = [[] for _ in range(2*fan*fan)]
            tails = [[] for _ in range(fan)]
            for j, a, b, blank in fragments:
                first, left = divmod(a-origin, step)
                after, right = divmod(b-origin, step)
                start = first+bool(left)
                if start < after:
                    groups[(blank*fan+start)*fan+after-1].append(j)
                if left:
                    tails[first].append((j, a, min(b, origin+(first+1)*step), blank))
                if right and (not left or first != after):
                    tails[after].append((j, origin+after*step, b, blank))
            for k, cols in enumerate(groups):
                if cols:
                    tmp, last = divmod(k, fan)
                    blank, first = divmod(tmp, fan)
                    yield origin+first*step, origin+(last+1)*step, cols, blank
            for child, parts in enumerate(tails):
                if parts:
                    assert step > 1
                    stack.append((origin+child*step, step, parts))

    def minima(self, key):
        best = [None]*self.m
        for a, b, cols, _ in self.rectangles():
            wins = _smawk(b-a, len(cols), lambda i, j: key(a+i, cols[j]))
            for i, j in enumerate(wins, a):
                if best[i] is None or key(i, cols[j]) < key(i, best[i]):
                    best[i] = cols[j]
        assert all(x is not None for x in best)
        return best

    def stream(self, key, hit, guard, padded=True):
        for a, b, cols, _ in self.rectangles(padded):
            p = _prime(len(cols))
            local = tuple(c % p for c in guard)
            for i, j in stream_report(b-a, len(cols), lambda i, j: key(a+i, cols[j]),
                                      lambda i, j: hit(a+i, cols[j]), coefficients=local):
                yield a+i, cols[j]

    def capped(self, key, hit, guard, budget):
        out = [[] for _ in range(self.m)]
        for i, j in self.stream(key, hit, guard):
            if not budget:
                raise ReportLimitExceeded("interval report")
            budget -= 1
            out[i].append(j)
        return out


class ColumnIntervals:
    """Input with 0 <= left <= right <= m per column, empty windows allowed.

    key(i,j) is only called on a defined entry. It must be strict within
    each row, and globally strict when using global_best. depth is a fixed
    integer >= 2. More levels reduce fan-out and increase column copies.
    """

    def __init__(self, m, bounds, key, *, depth=6):
        if type(m) is not int or m < 0 or type(depth) is not int or depth < 2:
            raise ValueError("height or depth")
        windows = []
        delta = [0]*(m+1)
        for a, b in bounds:
            if type(a) is not int or type(b) is not int or not 0 <= a <= b <= m:
                raise ValueError("column interval")
            windows.append((a, b))
            delta[a] += 1
            delta[b] -= 1
        for i in range(1, m):
            delta[i] += delta[i-1]
        delta.pop()
        self.capacity = tuple(delta)
        self.total = sum(delta)
        self.m, self.n = m, len(windows)
        self.layout = _Layout(m, tuple(windows), depth)
        self.key = key

    def _entry(self, i, j):
        a, b = self.layout.bounds[j]
        if a <= i < b:
            return 0, self.key(i, j)
        return 1, i, j

    def report(self, hit, *, rng=None, stats=None):
        """Yield defined hits. hit must be a prefix of each defined row."""
        if not self.total:
            return
        st = Counter()
        guard = _draw(_prime(self.n), Random() if rng is None else rng, st,
                      exact=False)
        for ij in self.layout.stream(self.key, hit, guard, padded=False):
            st["outputs"] += 1
            yield ij
        if stats is not None:
            stats.update(st)

    def quotas(self, q, *, rng=None, stats=None):
        """Yield each row's requested number of best defined entries."""
        q = list(q)
        if len(q) != self.m or any(type(x) is not int or not 0 <= x <= self.capacity[i]
                                   for i, x in enumerate(q)):
            raise ValueError("quota")
        jobs = [(i, x) for i, x in enumerate(q) if x]
        if not jobs:
            return
        st = Counter()
        p = _prime(self.n)
        tape, guard = _tape(p, rng, st)
        pos = self.layout.restrict([i for i, x in jobs])
        lo = 0
        while lo < len(jobs):
            hi, size = lo, 0
            while hi < len(jobs) and size < self.n:
                size += jobs[hi][1]
                hi += 1
            st["batches"] += 1
            records = jobs[lo:hi]
            layout = pos.block(lo, hi)
            for params in _trials(p, _distinct_budget(self.n, tape), tape):
                st["attempts"] += 1
                try:
                    ans = _quota_attempt(self.n, self._entry, records, p,
                                         _labels(p, self.n, params), guard,
                                         (1 << 14)*size, 8*self.n, st, _layout=layout)
                    break
                except ReportLimitExceeded:
                    st["rejected"] += 1
            else:
                st["fallback"] += 1
                cols = list(range(self.n))
                ans = [_take(cols, x, lambda j: self._entry(i, j)) for i, x in records]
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
        """Yield the global first k defined cells."""
        if type(k) is not int or not 0 <= k <= self.total:
            raise ValueError("global count")
        if not k:
            return
        rows = list(range(self.m))
        if self.m > k:
            wins = self.layout.minima(self._entry)
            rows = _take(rows, k, lambda i: self._entry(i, wins[i]))
        layout = self.layout.restrict(rows)
        st = Counter()
        u, n = len(rows), self.n
        p = _prime(n)
        tape, guard = _tape(p, rng, st, params=10)

        def key(i, j):
            return self._entry(rows[i], j)

        for params in _trials(p, _distinct_budget(n, tape), tape):
            st["attempts"] += 1
            target = _rank_attempt(u, n, key, k, u+n, p, params, guard, st,
                                   _layout=layout)
            if target is not None:
                break
            st["rejected"] += 1
        else:
            st["fallback"] += 1
            target = _fallback_rank(u, n, key, k, u+n)
        for i, j in layout.stream(key, lambda i, j: key(i, j) <= target, guard):
            st["outputs"] += 1
            yield rows[i], j
        assert st["outputs"] == k
        if stats is not None:
            stats.update(st)
