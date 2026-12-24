"""Earliest bad bucket via distance-two and distance-three comparisons.

Indexing is zero based. A reference to a key is (bucket, column).
Summaries are valid for one row. A good interval needs at most the
three buckets at either end to compute its four extreme values.
"""
from typing import NamedTuple


def _broken(key,row,x,z):
    return x is not None and z is not None and key(row,z[1]) < key(row,x[1])


def _smaller(key,row,a,b):
    if a is None:
        return b
    if b is not None and key(row,b[1]) < key(row,a[1]):
        return b
    return a


def _larger(key,row,a,b):
    if a is None:
        return b
    if b is not None and key(row,a[1]) < key(row,b[1]):
        return b
    return a


class _Summary(NamedTuple):
    low: tuple
    high: tuple
    no_first: tuple | None  # minimum after dropping first bucket
    no_last: tuple | None   # maximum before last bucket
    bad: bool


def _starts(key,row,a,b):
    """Does a violation have its left endpoint in a and end in a or b?"""
    return a.bad or (b is not None and (
        _broken(key,row,a.high,b.no_first) or _broken(key,row,a.no_last,b.low)))


def _merge(key,row,a,b):
    if b is None:
        return a
    return _Summary(_smaller(key,row,a.low,b.low), _larger(key,row,a.high,b.high),
                    _smaller(key,row,a.no_first,b.low),_larger(key,row,a.high,b.no_last),
                    b.bad or _starts(key,row,a,b))


class Calendar:
    """One expiry per pair at distance 2 or 3. An indexed min tree."""
    def __init__(self, ctx, buckets, row):
        self.ctx, self.buckets = ctx,buckets
        self.cap = 1 << (2*len(buckets)-1).bit_length()
        self.values = [ctx.m]*(2*self.cap)
        self.reset(row,range(len(buckets)))

    def _set(self, t, value):
        t += self.cap
        self.values[t] = value
        while t>1:
            t //= 2
            self.values[t] = min(self.values[2*t],self.values[2*t+1])

    def _until(self, left, right, row):
        a,b = self.buckets[left],self.buckets[right]
        key = self.ctx.key

        def bad(i):
            return key(i,b.low(i)) < key(i,a.high(i))

        # A pair separated at row can lose separation only once before
        # membership changes. All expiry tests start from separation.
        assert not bad(row)
        end = self.ctx.m
        if row+1 == end or not bad(end-1):
            return end
        top = end-1
        while row+1 < top:
            mid = (row+top)//2
            if bad(mid):
                top = mid
            else:
                row = mid
        return top

    def reset(self, row, touched):
        for j in touched:
            for k in (2,3):
                for l in (j-k,j):
                    if 0 <= l and l+k < len(self.buckets):
                        self._set(2*l+k-2,self._until(l,l+k,row))
                        self.ctx.st["expiry_tests"] += 1

    def expired(self, row):
        while self.values[1] <= row:
            t = 1
            while t < self.cap:
                t = 2*t if self.values[2*t] <= row else 2*t+1
            a = t-self.cap
            self._set(a,self.ctx.m)
            self.ctx.st["expired"] += 1
            yield (a//2,a//2+2+(a%2))


class Frontier:
    """Exact summaries only on paths from initial defects or changed leaves."""
    def __init__(self, ctx, buckets):
        self.key, self.st, self.buckets = ctx.key,ctx.st,buckets
        self.n = len(buckets)
        self.version = 0
        self.cache = [None]*(4*self.n)
        self.age = [-1]*(4*self.n)

    def _clean(self, row, a, b):
        key,bs = self.key,self.buckets

        def low(j):
            return (j,bs[j].low(row)) if j<b else None

        def high(j):
            return (j,bs[j].high(row)) if j>=a else None

        left = low(a+1)
        right = high(b-2)
        return _Summary(_smaller(key,row,low(a),left),
                        _larger(key,row,high(b-1),right),
                        _smaller(key,row,left,low(a+2)),
                        _larger(key,row,right,high(b-3)),False)

    def _get(self, row, p, a, b):
        if self.age[p] == self.version:
            return self.cache[p]
        return self._clean(row,a,b)

    def _update(self, row, j, p, a, b):
        if b == a+1:
            value = self._clean(row,a,b)
        else:
            c = (a+b)//2
            if j<c:
                self._update(row,j,2*p,a,c)
            else:
                self._update(row,j,2*p+1,c,b)
            left = self._get(row,2*p,a,c)
            right = self._get(row,2*p+1,c,b)
            value = _merge(self.key,row,left,right)
        self.cache[p],self.age[p] = value,self.version
        self.st["summary_updates"] += 1

    def refresh(self, row, buckets):
        for j in buckets:
            self._update(row,j,1,0,self.n)

    def start(self, row, defects):
        self.version += 1
        # Read the root only after all paths have been refreshed.
        self.refresh(row,(l for l,r in defects))

    def first(self, row):
        """Return i, j, x, z for the leftmost i and least possible z."""
        a,b,p,tail = 0,self.n,1,None
        if not self._get(row,p,a,b).bad:
            return None
        while a+1 < b:
            c = (a+b)//2
            left = self._get(row,2*p,a,c)
            right = self._get(row,2*p+1,c,b)
            suffix = _merge(self.key,row,right,tail)
            if _starts(self.key,row,left,suffix):
                p,b,tail = 2*p,c,suffix
            else:
                p,a = 2*p+1,c
        j,z = tail.no_first
        x = self.buckets[a].high(row)
        assert a+2 <= j and self.key(row,z) < self.key(row,x)
        return a,j,x,z
