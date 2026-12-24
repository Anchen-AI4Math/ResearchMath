"""Deterministic extremal columns of a changing subset.

m and n are the dimensions of a fixed strict totally monotone matrix.
All queries and updates use nondecreasing row numbers. A query may
inspect any future row. Only the strict comparison operation is needed.
"""
from bisect import bisect_left


class Domain:
    """A common comparison domain for multiple disjoint subsets."""
    __slots__ = ("m", "n", "key", "st")

    def __init__(self, m, n, key, st):
        self.m, self.n, self.key, self.st = m, n, key, st

    def _switch(self, i, left, right, high):
        # For minima the right wins on a suffix. For maxima the
        # equivalent predicate is "the left wins", again a suffix.
        key, upper = self.key, self.m

        def compare(a):
            return key(a, _extreme(right, a, high)) < key(a, _extreme(left, a, high))

        if compare(i):
            return i
        if i + 1 == upper or not compare(upper-1):
            return upper
        j = upper-1
        while i+1 < j:
            h = (i+j)//2
            if compare(h):
                j = h
            else:
                i = h
        return j

    def combine(self, i, lo, hi):
        # A compressed binary trie. The highest differing bit is
        # determined from the leftmost and rightmost leaves.
        if lo is None or hi is None:
            return hi if lo is None else lo
        self.st["branch_builds"] += 1
        return _Fork(lo, hi, self._switch(i, lo, hi, False),
                     self._switch(i, lo, hi, True))

    def bulk(self, i, cols):
        """Build on strictly increasing integer column ids."""
        def go(first, stop):
            if first+1 == stop:
                return _Tip(cols[first])
            a, b = cols[first], cols[stop-1]
            bit = 1 << ((a ^ b).bit_length()-1)
            fence = b - (b % bit)
            mid = bisect_left(cols, fence, first, stop)
            assert first < mid < stop
            return self.combine(i, go(first, mid), go(mid, stop))
        return go(0, len(cols)) if cols else None

    def insert(self, i, node, j):
        if node is None:
            return _Tip(j)
        level = (node.first ^ j).bit_length()
        if level > node.bits:
            leaf = _Tip(j)
            if j < node.first:
                return self.combine(i, leaf, node)
            return self.combine(i, node, leaf)
        assert node.bits, "inserting a duplicate"
        if j & (1 << (node.bits-1)):
            return self.combine(i, node.left, self.insert(i, node.right, j))
        return self.combine(i, self.insert(i, node.left, j), node.right)

    def remove(self, i, node, j):
        if node.bits == 0:
            assert node.first == j, "missing column"
            return None
        if j & (1 << (node.bits-1)):
            return self.combine(i, node.left, self.remove(i, node.right, j))
        return self.combine(i, self.remove(i, node.left, j), node.right)


class _Tip:
    __slots__ = ("first",)
    size = 1
    bits = 0

    def __init__(self, j):
        self.first = j


class _Fork:
    __slots__ = ("left", "right", "first", "size", "bits", "low", "high")

    def __init__(self, left, right, low, high):
        self.left, self.right = left, right
        self.first = left.first
        self.size = left.size + right.size
        self.bits = (left.first ^ right.first).bit_length()
        assert self.bits > max(left.bits, right.bits) and left.first < right.first
        self.low, self.high = low, high


def _extreme(node, i, high):
    if high:
        while node.bits:
            node = node.left if i >= node.high else node.right
    else:
        while node.bits:
            node = node.right if i >= node.low else node.left
    return node.first


def _members(node):
    if not node.bits:
        yield node.first
    else:
        yield from _members(node.left)
        yield from _members(node.right)


class Envelope:
    """Binary extrema trees with one leaf per active column."""
    __slots__ = ("ctx", "root")

    def __init__(self, ctx, i, cols):
        self.ctx = ctx
        self.root = ctx.bulk(i, cols)

    def __len__(self):
        return self.root.size if self.root is not None else 0

    def low(self, i):
        return _extreme(self.root, i, False)

    def high(self, i):
        return _extreme(self.root, i, True)

    def members(self):
        if self.root is not None:
            yield from _members(self.root)

    def add(self, i, j):
        self.root = self.ctx.insert(i, self.root, j)

    def drop(self, i, j):
        self.root = self.ctx.remove(i, self.root, j)
