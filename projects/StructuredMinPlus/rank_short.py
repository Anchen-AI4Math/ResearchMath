"""An online comparison algorithm for a short sequence of row queries.

The row numbers must be nondecreasing. The entire matrix is fixed
and supports random entry access, including to future rows. Running
time for p operations with n columns is soft O(n+p*p). No random
choices, numeric searches on keys or column-order preprocessing
outside this module and rank_envelopes are needed.
"""
from bisect import bisect_right
from collections import Counter

from rank_envelopes import Domain, Envelope


def _central(a, z):
    """Find a middle column with small possible drift, or return None.

    Lists a,z are permutations of the local column ids 0..s-1 at the
    endpoints of an interval. Count incident inversions using a Fenwick
    tree. Every possible rank change is covered, including cancellations.
    """
    s = len(a)
    final = [0]*s
    for j, x in enumerate(z):
        final[x] = j
    counts = [0]*(s+1)
    for j, x in enumerate(a):
        k = final[x]
        if s//3 <= j < s-s//3:
            p, both = k, 0
            while p:
                both += counts[p]
                p -= p & -p
            if 12*(j+k-2*both) <= s:
                return x
        p = k+1
        while p <= s:
            counts[p] += 1
            p += p & -p
    return None


class _Snapshot:
    """Central keys valid throughout an epoch of deletions."""
    __slots__ = ("size", "starts", "pivots")

    def __init__(self, group, i):
        cols = list(group.members())
        s = self.size = len(cols)
        ctx = group.ctx
        st, key = ctx.st, ctx.key
        starts, pivots = [], []
        st["snapshots"] += 1
        st["snapshot_volume"] += s

        def order(row):
            st["snapshot_orders"] += 1
            return sorted(range(s), key=lambda j: key(row, cols[j]))

        # For a fixed left endpoint the set of valid witnesses can
        # only shrink. Extend to the last endpoint with a witness.
        # Each failed extension uses > s^2/72 new pair inversions.
        # All those sets of pairs are disjoint across extensions.
        while i < ctx.m:
            start = order(i)
            lo, hi = i, ctx.m
            center = start[s//2]
            while lo+1 < hi:
                mid = (lo+hi)//2
                candidate = _central(start,order(mid))
                if candidate is None:
                    hi = mid
                else:
                    lo, center = mid, candidate
            starts.append(i)
            pivots.append(cols[center])
            i = hi
        assert len(pivots) <= 36
        st["snapshot_divisions"] += len(pivots)-1
        st["max_pieces"] = max(st["max_pieces"],len(pivots))
        self.starts, self.pivots = starts, pivots

    def at(self, i):
        k = bisect_right(self.starts, i)-1
        assert k >= 0
        return self.pivots[k]


class _Class:
    """One hit word, implicitly represented by its nonempty column set."""
    __slots__ = ("set", "snapshot")
    height = 1

    def __init__(self, columns):
        self.set, self.snapshot = columns, None

    @property
    def size(self):
        return len(self.set)

    @property
    def last(self):
        return self

    def pivot(self, i):
        group = self.set
        if len(group) <= 32:
            key = group.ctx.key
            return sorted(group.members(), key=lambda j: key(i,j))[len(group)//2]
        if self.snapshot is None or 8*len(group) <= 7*self.snapshot.size:
            self.snapshot = _Snapshot(group, i)
        return self.snapshot.at(i)

    def split(self, i, bound):
        """Leave the larger side in the current tree, charge the smaller."""
        group = self.set
        ctx = group.ctx
        key = ctx.key
        small, large = [], []
        while group:
            lo = group.low(i)
            if bound < key(i,lo):
                break
            hi = group.high(i)
            if not bound < key(i,hi):
                break
            group.drop(i,lo)
            group.drop(i,hi)
            small.append(lo)
            large.append(hi)
        if not small:
            return (None,self) if bound < key(i,lo) else (self,None)
        # The residual is homogeneous. On a tie retain the low part.
        left = not group or not bound < key(i,group.root.first)
        old, new = (small,large) if left else (large,small)
        for j in old:
            group.add(i,j)
        child = _Class(Envelope(ctx, i, sorted(new)))
        assert child.size <= self.size
        ctx.st["charged"] += child.size
        ctx.st["splits"] += 1
        return (self,child) if left else (child,self)


class _Pair:
    """An AVL concatenation of nonempty sequences of classes."""
    __slots__ = ("left", "right", "last", "height", "size")

    def __init__(self, a, b):
        assert abs(a.height-b.height) <= 1
        self.left, self.right, self.last = a, b, b.last
        self.height, self.size = 1+max(a.height,b.height), a.size+b.size


def _balance(a, b):
    if a.height > b.height+1:
        x, y = a.left, a.right
        if x.height >= y.height:
            return _Pair(x, _Pair(y,b))
        return _Pair(_Pair(x,y.left), _Pair(y.right,b))
    if b.height > a.height+1:
        x, y = b.left, b.right
        if y.height >= x.height:
            return _Pair(_Pair(a,x), y)
        return _Pair(_Pair(a,x.left), _Pair(x.right,y))
    return _Pair(a,b)


def _join(a, b):
    if a is None or b is None:
        return a if b is None else b
    if a.height > b.height+1:
        return _balance(a.left, _join(a.right,b))
    if b.height > a.height+1:
        return _balance(_join(a,b.left), b.right)
    return _Pair(a,b)


def _cut(node, i, bound, key):
    if node is None:
        return None,None
    if node.height == 1:
        return node.split(i,bound)
    if bound < key(i,node.left.last.set.high(i)):
        a,b = _cut(node.left,i,bound,key)
        return a,_join(b,node.right)
    a,b = _cut(node.right,i,bound,key)
    return _join(node.left,a),b


def _locate(node, k):
    """Class containing zero-based position k, and its start in this level."""
    base = 0
    assert 0 <= k < node.size
    while node.height > 1:
        if k < base+node.left.size:
            node = node.left
        else:
            base += node.left.size
            node = node.right
    return node,base


def _prefix(node, i, bound, key):
    """All current classes are homogeneous for this previous test in row i."""
    total = 0
    while node.height > 1:
        if bound < key(i,node.left.last.set.root.first):
            node = node.left
        else:
            total += node.left.size
            node = node.right
    return total if bound < key(i,node.set.root.first) else total+node.size


def _classes(root):
    if root is not None:
        if root.height == 1:
            yield root
        else:
            yield from _classes(root.left)
            yield from _classes(root.right)


def _active(segments):
    for node,begin,end in segments:
        while begin < end:
            block,base = _locate(node,begin)
            assert base == begin and base + block.size <= end
            yield from block.set.members()
            begin += block.size


def _weighted(items, k, key):
    """Return a column where the k-th unit of weight is reached."""
    items.sort(key=lambda x: key(x[0]))
    for j,w in items:
        if k <= w:
            return j
        k -= w
    raise AssertionError("insufficient weight")


class ShortRows:
    """Count keys <= thresholds or select columns at specified row ranks.

    Statistics are optional. If supplied, st is a collections.Counter
    to be incremented. The optional audit callback is for tests only.
    """
    def __init__(self, m, n, key, *, st=None, audit=None, base=64):
        if (type(m) is not int or m < 1 or type(n) is not int or n < 1 or
                not callable(key) or type(base) is not int or not 1 <= base <= 64):
            raise ValueError("invalid dimensions, key or direct limit")
        self.st = Counter() if st is None else st
        self.key, self.m, self.n = key, m, n
        self.i, self.levels, self.base, self.audit = 0, [], base, audit
        self.depth = 0
        self.ctx = Domain(m,n,key,self.st)
        self.st["short_width"] += n
        self.st["short_calls"] += 1

    def _move(self, i):
        if type(i) is not int or not self.i <= i < self.m:
            raise ValueError("queries require valid nondecreasing row indices")
        if not self.levels:
            self.levels = [(0,_Class(Envelope(self.ctx,i,range(self.n))))]
        self.i = i

    def groups(self):
        """Read-only diagnostic view for auditing the history invariant."""
        result = [[] for _ in range(self.depth+1)]
        for weight,level in self.levels:
            result[weight] = [tuple(block.set.members()) for block in _classes(level)]
        return result

    def count(self, i, bound):
        """Return the inclusive count and append a hit bit to each history."""
        self._move(i)
        self.st["thresholds"] += 1
        self.st["level_visits"] += len(self.levels)
        new, total = [], 0
        self.depth += 1
        for weight,level in self.levels:
            hits, misses = _cut(level,i,bound,self.key)
            if misses is not None:
                if new and new[-1][0] == weight:
                    new[-1] = (weight,_join(new[-1][1],misses))
                else:
                    new.append((weight,misses))
            if hits is not None:
                total += hits.size
                new.append((weight+1,hits))
        assert 1 <= len(new) <= min(self.n,self.depth+1)
        self.levels = new
        if self.audit is not None:
            self.audit("count", self, i, bound, total)
        return total

    def _segments(self, i, low, high):
        segments = []
        for _,level in self.levels:
            a = _prefix(level,i,low,self.key) if low is not None else 0
            b = _prefix(level,i,high,self.key) if high is not None else level.size
            if a < b:
                segments.append((level,a,b))
        return segments

    def select(self, i, q):
        """Return the column id of the q-th key in row i, using one-based q."""
        if type(q) is not int or not 1 <= q <= self.n:
            raise ValueError("rank outside row")
        self._move(i)
        self.st["short_selections"] += 1
        key = self.key
        def value(j):
            return key(i,j)
        low = high = None
        offset, end = 0, self.n
        while True:
            seg = self._segments(i,low,high)
            n = end-offset
            assert sum(b-a for root,a,b in seg) == n and offset < q <= end
            if n <= self.base:
                self.st["direct_keys"] += n
                return sorted(_active(seg), key=value)[q-offset-1]
            estimates = []
            for root,a,b in seg:
                mid,_ = _locate(root,(a+b)//2)
                estimates.append((mid.pivot(i),b-a))
            col = _weighted(estimates,(n+1)//2,value)
            pivot = value(col)
            if self.audit is not None:
                self.audit("pivot", self, i, list(_active(seg)), col)
            j = self.count(i,pivot)
            assert offset < j <= end
            assert 32*(j-offset) >= n and 32*(end-j+1) >= n
            if j == q:
                self.st["pivot_exact"] += 1
                return col
            if j < q:
                low, offset = pivot, j
            elif j < end:
                high, end = pivot, j
            else:
                # Only reachable with a nondefault direct limit.
                assert n <= 32
                seg = self._segments(i,low,high)
                self.st["direct_keys"] += n
                return sorted(_active(seg), key=value)[q-offset-1]
