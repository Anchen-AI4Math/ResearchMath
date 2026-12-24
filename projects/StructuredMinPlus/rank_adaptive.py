"""Online row ranks, with the full fixed matrix available for entry access.

The next query can depend on all previous answers. Row ids must be
nondecreasing. The upcoming matrix entries, as opposed to the upcoming
queries, may be inspected. All keys within a row are distinct under <.
"""
from collections import Counter

from rank_bands import _size, _shape, _Reverse
from rank_envelopes import Domain, Envelope
from rank_frontier import Calendar, Frontier
from rank_window import Window


class _Shared(Domain):
    """Canonical complete subtrees shared across geometric query scales."""
    __slots__ = ("master",)

    def __init__(self, m, n, key, st):
        super().__init__(m,n,key,st)
        self.master = None
        self.master = self.bulk(0,range(n))

    def combine(self, i, lo, hi):
        if self.master is not None and lo is not None and hi is not None:
            bits = (lo.first ^ hi.first).bit_length()
            a = (lo.first >> bits) << bits
            r = min(self.n,a+(1 << bits))
            if lo.size+hi.size == r-a:
                # These are all columns in this aligned subtree. The
                # switches of the master are valid on the entire domain.
                node = self.master
                while node.bits > bits:
                    node = node.right if a & (1 << (node.bits-1)) else node.left
                assert node.bits == bits and node.first == a and node.size == r-a
                self.st["shared"] += 1
                return node
        return super().combine(i,lo,hi)


class _Stage:
    """One width at one depth. Each window is materialized on demand."""
    def __init__(self, ctx, start, h, b, common, base=64, audit=None, tiny=64):
        assert 1 <= b <= h <= ctx.n
        self.ctx, self.key, self.st = ctx,ctx.key,ctx.st
        self.start, self.h, self.b, self.common = start,h,b,common
        self.base, self.audit, self.tiny = base,audit,tiny
        self.st["stages"] += 1
        self.st["initialized"] += ctx.n
        n = ctx.n
        self.a = (h-1)//b*b
        if common:
            L,R,sizes = _shape(n,self.a,b)
            self.lo, self.hi = int(L>0),len(sizes)-int(R>0)
            self.offset = L
            self.windows = [None]
        else:
            # One shared partition for all central bands up to h.
            stop = min(n,self.a+2*b)
            sizes = [min(b,stop-j) for j in range(0,stop,b)]
            if stop<n:
                sizes.append(n-stop)
            self.windows = [None]*((h+b-1)//b)
        assert sum(sizes) == n and all(s == b for s in sizes[1:-1])
        self.st["buckets"] += len(sizes)
        order = sorted(range(n),key=lambda j:self.key(start,j))
        self.buckets = []
        z = 0
        for length in sizes:
            self.buckets.append(Envelope(ctx,start,sorted(order[z:z+length])))
            z += length
        self.mark = bytearray(len(sizes))
        if not common:
            self.calendar = Calendar(ctx,self.buckets,start)
            self.frontier = Frontier(ctx,self.buckets)
        self.row = start
        if audit:
            audit("start",self,start)

    def _view(self, k):
        if self.common:
            return self.lo,self.hi,self.offset
        lo = max(0,k-1)
        return lo,min(len(self.buckets),k+2),lo*self.b

    def _change(self, k, outgoing, incoming):
        win = self.windows[k]
        if win is not None:
            win.change(outgoing,incoming)
            if win.spent:
                self.windows[k] = None

    def _depart(self, l, r, x, y):
        # These are exactly the windows containing l but not r.
        if self.common:
            if self.lo <= l < self.hi and not self.lo <= r < self.hi:
                self._change(0,x,y)
        else:
            for k in range(max(0,l-1),min(len(self.windows),l+2)):
                if abs(k-r)>1:
                    self._change(k,x,y)

    def _exchange(self, row, l, r, x, y):
        assert l < r and self.key(row,y) < self.key(row,x)
        self._depart(l,r,x,y)
        self._depart(r,l,y,x)
        A,B = self.buckets[l],self.buckets[r]
        A.drop(row,x)
        B.drop(row,y)
        A.add(row,y)
        B.add(row,x)
        self.st["exchanges"] += 1
        self.st["max_gap"] = max(self.st["max_gap"],r-l)

    def _repair(self, row, failure):
        l,r,x,z = failure
        assert r >= l+2 and self.key(row,z) < self.key(row,x)
        if self.audit:
            self.audit("before",self,row,failure)
        mid = l+1
        M = self.buckets[mid]
        assert len(M)==self.b
        top = M.high(row)
        if self.key(row,z) < self.key(row,top):
            self._exchange(row,mid,r,top,z)
        low = M.low(row)
        if self.key(row,low) < self.key(row,x):
            self._exchange(row,l,mid,x,low)
        self.st["repairs"] += 1
        if self.audit:
            self.audit("after",self,row)
        return l,mid,r

    def _single(self, row):
        B = self.buckets
        while True:
            failure = None
            for gap in range(len(B)-1,1,-1):
                for a in range(len(B)-gap):
                    d = a+gap
                    x,z = B[a].high(row),B[d].low(row)
                    if self.key(row,z) < self.key(row,x):
                        failure = a,d,x,z
                        break
                if failure is not None:
                    break
            if failure is None:
                return
            self._repair(row,failure)

    def _many(self, row):
        defects = list(self.calendar.expired(row))
        if self.audit:
            self.audit("defects",self,row,defects)
        if not defects:
            return
        self.frontier.start(row,defects)
        touched = []
        count = 0
        while True:
            failure = self.frontier.first(row)
            if failure is None:
                break
            changed = self._repair(row,failure)
            self.frontier.refresh(row,changed)
            count += 1
            for j in changed:
                if not self.mark[j]:
                    touched.append(j)
                    self.mark[j] = 1
        assert 0 < len(defects) <= 12*count
        assert all(self.mark[a] or self.mark[b] for a,b in defects)
        self.calendar.reset(row,touched)
        for j in touched:
            self.mark[j] = 0
        self.st["max_burst"] = max(count,self.st["max_burst"])

    def select(self, row, q):
        assert self.row <= row < self.ctx.m and 1 <= q <= self.h
        if self.audit:
            self.audit("row",self,row)
        if row>self.row:
            if self.common:
                self._single(row)
            else:
                self._many(row)
            self.row = row
        if self.audit:
            self.audit("stable",self,row,q)
        k = 0 if self.common else (q-1)//self.b
        left,right,offset = self._view(k)
        win = self.windows[k]
        if win is None:
            cols = [j for A in self.buckets[left:right] for j in A.members()]
            assert 1 <= q-offset <= len(cols) <= 3*self.b
            if len(cols) <= self.tiny:
                self.st["tiny"] += 1
                return sorted(cols,key=lambda j:self.key(row,j))[q-offset-1]
            win = self.windows[k] = Window(self.ctx,self.b,cols,self.base)
        ans = win.select(row,q-offset)
        if win.spent:
            self.windows[k] = None
        return ans

class AdaptiveRows:
    """Rank queries in nondecreasing row order, with no query count supplied.

    select(i,q) returns a zero-based column for a one-based rank.
    count(i,y) returns the number of row entries at most y. If a
    common rank was specified only requests for that rank are valid.
    The optional underscore arguments are test controls.
    """
    def __init__(self, m, n, key, *, common=None, st=None, _audit=None,
                 _base=64, _band=None, _tiny=64):
        if (type(m) is not int or m<1 or type(n) is not int or n<1
                or not callable(key)
                or (common is not None and (type(common) is not int or not 1<=common<=n))
                or type(_base) is not int or not 1<=_base<=64
                or (_band is not None and (type(_band) is not int or not 1<=_band<=n))
                or type(_tiny) is not int or not 0<=_tiny<=64):
            raise ValueError("invalid dimensions, accessor, rank or testing mode")
        self.m, self.n, self.key = m,n,key
        self.common = common
        self.i = 0
        self.audit, self.base, self.band, self.tiny = _audit,_base,_band,_tiny
        self.st = Counter() if st is None else st
        self.domains = [None,None]
        self.groups = [[None]*(n.bit_length()+1) for _ in self.domains]

    def _valid(self, i):
        if type(i) is not int or not self.i <= i < self.m:
            raise ValueError("nondecreasing row numbers required")

    def select(self, i, q):
        self._valid(i)
        n = self.n
        if type(q) is not int or not 1 <= q <= n or self.common not in (None,q):
            raise ValueError("invalid requested rank")
        self.i = i
        self.st["asked"] += 1
        reverse = 2*q > n+1
        if self.domains[reverse] is None:
            key = self.key
            if reverse:
                def read(r,j):
                    return _Reverse(key(r,n-1-j))
            else:
                read = key
            self.domains[reverse] = _Shared(self.m,n,read,self.st)
        d = n+1-q if reverse else q
        exponent = (d-1).bit_length()
        fixed = self.common is not None
        h = d if fixed else min(n,1 << exponent)
        group = self.groups[reverse][exponent]
        used, stage = group if group else (0,None)
        if not used or not (used & (used-1)):
            allowance = max(1,2*used)
            b = (min(self.band,h) if self.band is not None else
                 _size(n,allowance,h,fixed))
            if stage is None or b != stage.b:
                stage = _Stage(self.domains[reverse],i,h,b,fixed,self.base,self.audit,self.tiny)
        self.groups[reverse][exponent] = used+1,stage
        j = stage.select(i,d)
        return n-1-j if reverse else j

    def count(self, i, y):
        """Search from both ends and then narrow one bracket."""
        self._valid(i)
        if self.common is not None:
            raise ValueError("thresholds are unavailable in the fixed-rank mode")
        n = self.n
        self.st["count_calls"] += 1

        def hit(q):
            return not y < self.key(i,self.select(i,q))

        h = 1
        while True:
            if not hit(h):
                a,b = 0,h
                break
            if hit(n+1-h):
                a,b = n+1-h,n+1
                break
            h = min(2*h,n)
        while a+1 < b:
            j = (a+b)//2
            if hit(j):
                a = j
            else:
                b = j
        return a
