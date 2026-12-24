"""Serve adaptive queries in a small changing set of columns.

An epoch begins with at most 3b members. Up to b replacements and
floor(sqrt(b)) requests take soft O(b) time and O(b) words without
knowing the next changed column or requested row.
"""
from math import isqrt
from rank_short import ShortRows


class _Tagged:
    __slots__ = ("value", "tag")

    def __init__(self, value, tag):
        self.value, self.tag = value, tag

    def __lt__(self, other):
        if self.value < other.value:
            return True
        if other.value < self.value:
            return False
        return self.tag < other.tag


class _Block:
    """Immutable multiset. Its solver state advances with the requests."""
    __slots__ = ("cols", "solver")

    def __init__(self, ctx, cols, base):
        # Nondecreasing original column ids. Copies of the same column
        # are ordered by their position in this immutable block.
        key = ctx.key
        self.cols = cols

        def read(i,t):
            return _Tagged(key(i,cols[t]),t)

        self.solver = ShortRows(ctx.m,len(cols),read,st=ctx.st,base=base)
        ctx.st["block_width"] += len(cols)

    def select(self, row, q):
        return self.cols[self.solver.select(row,q)]

    def bounds(self, row, pivot):
        return (self.solver.count(row,_Tagged(pivot,-1)),
                self.solver.count(row,_Tagged(pivot,len(self.cols))))


class _Bag:
    """Insert-only, with at most one live block of each power-of-two size."""
    def __init__(self, ctx, cols, base):
        self.levels = []
        self.ctx, self.base = ctx, base
        cols = sorted(cols)
        off = 0
        for k in range(len(cols).bit_length()):
            if len(cols) & (1 << k):
                end = off+(1 << k)
                self.levels.append(_Block(ctx,cols[off:end],base))
                off = end
            else:
                self.levels.append(None)
        assert off == len(cols)

    def blocks(self):
        return (block for block in self.levels if block is not None)

    def insert(self, j):
        cols = [j]
        k = 0
        while k < len(self.levels) and self.levels[k] is not None:
            cols.extend(self.levels[k].cols)
            self.levels[k] = None
            k += 1
        if k == len(self.levels):
            self.levels.append(None)
        assert len(cols) == 1 << k
        self.levels[k] = _Block(self.ctx,sorted(cols),self.base)


class Window:
    """Live set represented by the difference of two insert-only bags.

    Call change only when one live column leaves and another enters.
    Discard this object when spent becomes true.
    """
    def __init__(self, ctx, b, cols, base=64):
        self.ctx, self.b = ctx, b
        self.size = len(cols)
        assert 1 <= self.size <= 3*b
        self.pos = _Bag(ctx,cols,base)
        self.neg = _Bag(ctx,[],base)
        self.changes = self.queries = 0
        ctx.st["window_starts"] += 1
        ctx.st["window_capacity"] += b

    @property
    def spent(self):
        return self.changes >= self.b or self.queries >= isqrt(self.b)

    def change(self, outgoing, incoming):
        assert not self.spent and outgoing != incoming
        self.neg.insert(outgoing)
        self.pos.insert(incoming)
        self.changes += 1
        self.ctx.st["window_changes"] += 1

    def select(self, i, q):
        """Find rank q in the difference via medians of positive blocks."""
        assert not self.spent and 1 <= q <= self.size
        self.queries += 1
        key = self.ctx.key
        positive = list(self.pos.blocks())
        lo = [0]*len(positive)
        hi = [len(w.cols) for w in positive]
        while True:
            self.ctx.st["window_iterations"] += 1
            estimates = []
            n = sum(hi)-sum(lo)
            assert 1 <= n <= self.size+self.changes
            for w,a,z in zip(positive,lo,hi,strict=True):
                if z > a:
                    estimates.append((w.select(i,a+(z-a+1)//2),z-a))
            estimates.sort(key=lambda item:key(i,item[0]))
            weight = 0
            for j,d in estimates:
                weight += d
                if 2*weight >= n:
                    break
            y = key(i,j)
            bounds = [w.bounds(i,y) for w in positive]
            lower = [a for a,z in bounds]
            upper = [z for a,z in bounds]
            assert all(a <= p <= r <= z for a,z,p,r in
                       zip(lo,hi,lower,upper,strict=True))
            assert 4*(sum(hi)-sum(lower)) >= n and 4*(sum(upper)-sum(lo)) >= n
            left, through = sum(lower),sum(upper)
            for w in self.neg.blocks():
                a,z = w.bounds(i,y)
                left -= a
                through -= z
            assert 0 <= left <= through <= self.size and through-left <= 1
            if left < q <= through:
                return j
            if through == left:
                self.ctx.st["inactive_pivots"] += 1
            if q <= left:
                hi = lower
            else:
                lo = upper
            assert 4*(sum(hi)-sum(lo)) <= 3*n
