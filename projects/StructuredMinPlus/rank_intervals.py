"""Selection with unequal list lengths and runs of defined cells in columns.

Coordinates start at zero. Every run (lo, hi) is half open. Columns may
have multiple disjoint runs and rows may be empty. All keys are globally
distinct. The matrix implication is required only on defined 2-by-2 sets.
A supplied batch procedure receives (rectangle, physical_rows, ranks, high)
where ranks are one based in rectangle.columns, measured from the high end
if high is True. It returns the original keys in physical_rows order.

The default method uses deterministic explicit tails. The separate rank
reduction is selected by supplying a batch procedure. reference_oracle
sorts rows directly and is only a test of the interface and the reduction.
"""
from collections import Counter
from dataclasses import dataclass
from math import isqrt

from rank_profile import _GuessFailed, _Views
from rank_direct import _expose


@dataclass(frozen=True)
class Rectangle:
    lo: int
    hi: int
    columns: tuple
    start: int      # first list index


class Layout:
    """A binary tree partition materialized only at nonempty nodes."""

    def __init__(self,m,runs):
        if type(m) is not int or m<=0:
            raise ValueError("row count")
        self.m = m
        domains = tuple(runs)
        self.n = len(domains)
        self.nruns = 0
        segments = {}
        for j,column in enumerate(domains):
            stop = 0
            for a,b in column:
                if type(a) is not int or type(b) is not int or not stop<=a<b<=m:
                    raise ValueError("expected sorted, disjoint nonempty runs")
                self.nruns += 1
                stop = b
                pending = [(0,m)]
                while pending:
                    l,u = pending.pop()
                    if a<=l and u<=b:
                        segments.setdefault((l,u),[]).append(j)
                    else:
                        mid = (l+u)//2
                        if mid>a:
                            pending.append((l,mid))
                        if mid<b:
                            pending.append((mid,u))
        self.rects = []
        self.lengths = []
        self.ids = []
        self.rows = []
        self.totals = [0]*m
        degree = [0]*m
        self.C = 0
        for (a,b),cols in sorted(segments.items()):
            assert all(i<j for i,j in zip(cols,cols[1:]))
            self.ids.extend([len(self.rects)]*(b-a))
            self.rects.append(Rectangle(a,b,tuple(cols),len(self.rows)))
            self.C += len(cols)
            self.lengths.extend([len(cols)]*(b-a))
            self.rows.extend(range(a,b))
            for i in range(a,b):
                self.totals[i] += len(cols)
                degree[i] += 1
        self.R = len(self.rows)
        self.rho = max(degree)
        self.size = sum(self.totals)
        levels = (m-1).bit_length()+1
        assert self.rho <= levels and self.R <= m*levels
        assert self.C <= 2*self.nruns*levels
        assert self.size==sum(self.lengths)

    def aggregate(self,parts):
        d = [0]*self.m
        for i,c in zip(self.rows,parts,strict=True):
            d[i] += c
        return tuple(d)


def reference_oracle(key):
    """Each requested physical row is sorted on its own column set."""
    def read(rect,rows,ranks,high):
        return [sorted(key(i,j) for j in rect.columns)[-p if high else p-1]
                for i,p in zip(rows,ranks,strict=True)]
    return read


def _allow(U,h,power):
    return U//h if power==1 else isqrt(U//h)


def _read(layout,batch,jobs,st):
    """At most one request per list, in list order."""
    tags = {}
    for i,(high,d) in jobs.items():
        assert 1<=d<=layout.lengths[i]
        z = layout.ids[i]
        tags.setdefault((z,high,(d-1).bit_length()),[]).append((i,d))
    values = {}
    for (z,high,_),pairs in tags.items():
        r = layout.rects[z]
        rows = [layout.rows[i] for i,d in pairs]
        assert all(i<j for i,j in zip(rows,rows[1:]))
        ranks = [d for i,d in pairs]
        st["calls"] += 1
        st["requests"] += len(rows)
        v = batch(r,rows,ranks,high)
        values.update(zip((i for i,d in pairs),v,strict=True))
    return values


class _Ragged(_Views):
    def __init__(self,layout,k,batch,key,U,st,audit):
        super().__init__(layout.R,max(layout.lengths),k,batch,U,st,audit)
        self.lengths = layout.lengths
        self.layout = layout
        self.power = 2 if batch is not None else 1
        self.key = key
        self.L = self.n.bit_length()
        self.cache = {}
        self.passed = Counter()

    def prepare(self,lists):
        if self.power==2:
            return
        subsets = {}
        for i in lists:
            subsets.setdefault((self.layout.ids[i],self.h[i]),[]).append(i)
        for (z,h),ids in subsets.items():
            r = self.layout.rects[z]
            rows = [self.layout.rows[i] for i in ids]
            assert all(i<j for i,j in zip(rows,rows[1:]))

            def key(i,j):
                self.st["probes"] += 1
                return self.key(i,r.columns[j])

            data = _expose(rows,len(r.columns),h,key,self.st)
            for i,p in zip(ids,rows,strict=True):
                self.cache[i] = data[p]

    def query(self,mids,fill):
        jobs = {}
        sizes = Counter()
        for i,j in mids.items():
            h,n = self.h[i],self.lengths[i]
            if h<=j<n-h:
                direction = self.side[i] or fill
                assert direction
                j = h-1 if direction<0 else n-h
            d = min(n-j,j+1)
            assert 1<=d<=h
            jobs[i] = (n-j<j+1,d)
            if d>1:
                sizes[1<<((d-1).bit_length()-1)] += 1
        for b,r in sizes.items():
            assert r<=self.passed[b]
        if self.power==1:
            return {i:self.cache[i][-d if high else d-1][0] for i,(high,d) in jobs.items()}
        return _read(self.layout,self.batch,jobs,self.st)

    def run(self):
        self.prepare(range(self.m))
        previous = 2*self.L
        L = self.L
        seen = set()
        while True:
            groups = {}
            for i,(n,h) in enumerate(zip(self.lengths,self.h)):
                if not self.side[i] and 2*h<n:
                    W = 1<<((n-2*h).bit_length()-1)
                    groups.setdefault((h,W),[]).append(i)
            if not groups:
                break
            self.st["steps"] += 1
            power = self.power

            def score(h,W):
                return power*(W.bit_length()-1)-(h.bit_length()-1)

            top = max(score(*pair) for pair in groups)
            assert -L<top<previous and len(groups)<=L**2
            previous = top
            E = sum((2*W-1)*min(len(ids),_allow(self.guess,h,power))
                    for (h,W),ids in groups.items())
            lo,_ = self.kth(-1)
            hi,_ = self.kth(1)
            assert not hi<lo
            if self.audit is not None:
                self.audit("bounds",self,groups,E,lo,hi)
            deeper = []
            for (h,W),ids in groups.items():
                if score(h,W)!=top:
                    continue
                assert (h,W) not in seen
                seen.add((h,W))
                self.st["groups"] += 1
                c = E//W
                assert c**power*h<=(2*len(groups))**power*self.guess
                a = self.query({i:h-1 for i in ids},0)
                b = self.query({i:self.lengths[i]-h for i in ids},0)
                left = {i for i in ids if not lo<a[i]}
                right = {i for i in ids if not b[i]<hi}
                left.update(sorted((i for i in ids if lo<a[i]),key=a.__getitem__)[:c])
                right.update(sorted((i for i in ids if b[i]<hi),key=b.__getitem__,reverse=True)[:c])
                both = left & right
                if self.audit is not None:
                    self.audit("prune",self,ids,h,W,c,a,b,lo,hi,left,right)
                if len(both)>3*c+1:
                    self.st["cap"] += 1
                    raise _GuessFailed
                if len(left | right)<len(ids):
                    self.st["contradiction"] += 1
                    raise _GuessFailed
                for i in ids:
                    if i not in left:
                        self.side[i],self.limit[i] = -1,a[i]
                    elif i not in right:
                        self.side[i],self.limit[i] = 1,b[i]
                    else:
                        self.h[i] = 2*h
                        deeper.append(i)
                self.passed[h] += len(both)
                assert max(0,self.passed[h]-L)**power*h <= (6*L**3)**power*self.guess
            self.prepare(sorted(deeper))
        x,d = self.kth(0)
        after = self.query({i:j for i,j in enumerate(d) if j<self.lengths[i]},0)
        if any(not x<v for v in after.values()):
            self.st["ties"] += 1
            raise _GuessFailed
        if any((s<0 and not x<v) or (s>0 and x<v)
               for s,v in zip(self.side,self.limit)):
            self.st["boundary"] += 1
            raise _GuessFailed
        return x,d


def interval_select(layout,k,*,key=None,batch=None,stats=None,_initial=None,_audit=None):
    """Supply exactly one of key (explicit tails) and batch (rank reduction)."""
    d = layout
    if (type(k) is not int or not 1<=k<=d.size or
            (key is None)==(batch is None) or
            not callable(batch if key is None else key) or
            (_initial is not None and (type(_initial) is not int or _initial<0))):
        raise ValueError("rank, method or budget")
    U = d.R+d.C if batch is None else (d.R+d.C)**3//d.C
    if _initial is not None:
        U = _initial
    st = Counter()
    while True:
        st["attempts"] += 1
        st["last"] = U
        try:
            x,parts = _Ragged(d,k,batch,key,U,st,_audit).run()
        except _GuessFailed:
            assert U<d.R**2*max(d.lengths)
            U = max(1,2*U)
            continue
        if stats is not None:
            stats.update(st)
        return x,d.aggregate(parts)

def verify_interval_counts(layout,k,x,counts,batch,*,stats=None):
    """Verify only physical counts, without a certificate for each piece.

    Binary-search the claimed smaller side of each row in every piece,
    truncating its count at the claimed total plus one. With a valid
    answer the boundary containing x must be queried at least once.
    """
    d = tuple(counts)
    lens = layout.totals
    if (len(d)!=layout.m or type(k) is not int or not 1<=k<=layout.size or
            any(type(v) is not int or not 0<=v<=n for v,n in zip(d,lens)) or sum(d)!=k):
        return False
    st = Counter()
    high = [t>n-t for t,n in zip(d,lens)]
    target = tuple(min(t,n-t) for t,n in zip(d,lens))
    a = [0]*layout.R
    b = [1+min(n,target[i]+1) for n,i in zip(layout.lengths,layout.rows)]
    match = False
    while True:
        jobs = {u:(high[i],(a[u]+b[u])//2)
                for u,i in enumerate(layout.rows) if a[u]+1<b[u]}
        if not jobs:
            break
        vals = _read(layout,batch,jobs,st)
        for u,(rev,mid) in jobs.items():
            v = vals[u]
            if not v<x and not x<v:
                match = True
            if (x<v)==rev:
                a[u] = mid
            else:
                b[u] = mid
    if stats is not None:
        stats.update(st)
    return match and layout.aggregate(a)==target
