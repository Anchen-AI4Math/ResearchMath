"""Deterministic prescribed row ranks in a totally monotone matrix.

Use a fixed entry accessor key(i,j). Entries in each row have distinct
keys under <. If a later column wins it stays smaller in all later rows.
rows and column ids use zero-based indexing. Ranks are one-based.
Only the two companion modules (rank_envelopes and rank_short) are needed
for prescribed ranks. Optional adapters connect to the profile algorithms.
"""
from collections import Counter
from itertools import groupby
from math import isqrt

from rank_envelopes import Domain, Envelope
from rank_short import ShortRows


def _size(n, p, h, common):
    # Exact ceiling of the 1/d-th power of x/y, clipped to [1,h].
    if common:
        x, y, d = n**6*h**2, p**6, 5
    else:
        x, y, d = (n*h)**2, p**2, 3
    l, r = 0, h
    while l+1 < r:
        mid = (l+r)//2
        if mid**d*y >= x:
            r = mid
        else:
            l = mid
    return r


def _shape(n, a, b):
    # The core requested band begins at zero-based position a.
    # Even a nonempty short bucket can only occur at an extreme.
    d = min(a+b, n)
    L, R = max(0, a-b), max(0, n-d-b)
    lengths = [w for w in (L,a-L,d-a,n-R-d,R) if w]
    assert 0 < len(lengths) <= 5 and sum(lengths) == n
    assert all(v == b for v in lengths[1:-1])
    return L,R,lengths


class _Sweep:
    """Exactly one band. An audit callback may inspect, but not change, state."""
    def __init__(self, ctx, start, a, b, answer, audit, base):
        self.ctx, self.key, self.st = ctx, ctx.key, ctx.st
        self.n, self.a, self.b = ctx.n, a, b
        self.answers, self.audit, self.base = answer, audit, base
        self.L, self.R, lengths = _shape(ctx.n,a,b)
        self.st["bands"] += 1
        self.st["initial_width"] += ctx.n
        self.st["band_sizes"] += b
        order = sorted(range(ctx.n), key=lambda j: ctx.key(start,j))
        self.buckets = []
        cursor = 0
        for w in lengths:
            self.buckets.append(Envelope(ctx,start,sorted(order[cursor:cursor+w])))
            cursor += w
        self.first = int(self.L > 0)
        self.stop = len(lengths) - int(self.R > 0)
        self._start()
        if audit:
            audit("start", self, start)

    def _start(self):
        # The first occurrence of a column records its initial side.
        self.st["epochs"] += 1
        self.log = [(j,False) for c in self.buckets[self.first:self.stop]
                    for j in c.members()]
        self.moves = 0
        self.sleeping = []

    def _flush(self):
        if not self.sleeping:
            self.st["empty_epochs"] += 1
            return
        # Stable sort by column. Dropping later occurrences is intentional.
        self.log.sort(key=lambda item:item[0])
        cols, left = [], 0
        for col, was_left in self.log:
            if not cols or col != cols[-1]:
                left += was_left
                cols.append(col)
        offset = self.L-left
        assert 0 <= offset <= self.L and 0 < len(cols) <= 5*self.b
        self.st["epoch_volume"] += len(cols)
        if self.audit:
            self.audit("flush", self, cols, offset)
        width = isqrt(self.b)
        for a in range(0,len(self.sleeping),width):
            pending = self.sleeping[a:a+width]
            self.st["chunks"] += 1
            self._answer(pending,cols,offset)

    def _answer(self, pending, cols, offset):
        if len(pending) == 1:
            i,q,id_ = pending[0]
            assert 1 <= q-offset <= len(cols)
            self.answers[id_] = sorted(cols,key=lambda j:self.key(i,j))[q-offset-1]
            self.st["single_width"] += len(cols)
            return

        def local(i,j):
            return self.key(pending[i][0],cols[j])

        solver = ShortRows(len(pending),len(cols),local,st=self.st,base=self.base)
        for t,(i,q,id_) in enumerate(pending):
            self.answers[id_] = cols[solver.select(t,q-offset)]

    def _exchange(self, i, l, r, x, y):
        assert l < r and self.key(i,y) < self.key(i,x)
        if self.moves == self.b:
            self._flush()
            self._start()
        self.log.extend(((x,l < self.first),(y,r < self.first)))
        B,C = self.buckets[l], self.buckets[r]
        B.drop(i,x)
        C.drop(i,y)
        B.add(i,y)
        C.add(i,x)
        self.st["exchanges"] += 1
        self.moves += 1

    def _violation(self, i):
        sets, key = self.buckets, self.key
        # Scan by decreasing gap. A maximum-gap violation is essential
        # to the bound on clipped positions.
        for gap in range(len(sets)-1,1,-1):
            for l in range(len(sets)-gap):
                r = l+gap
                x, z = sets[l].high(i), sets[r].low(i)
                if key(i,z) < key(i,x):
                    return l,r,x,z
        return None

    def step(self, i, q, id_):
        assert self.a < q <= self.a+self.b
        if self.audit:
            self.audit("row", self, i)
        count = 0
        while True:
            failure = self._violation(i)
            if failure is None:
                break
            l,r,x,z = failure
            mid = l+1
            M = self.buckets[mid]
            if self.audit:
                self.audit("before", self, i, failure)
            high = M.high(i)
            if self.key(i,z) < self.key(i,high):
                self._exchange(i,mid,r,high,z)
            low = M.low(i)
            if self.key(i,low) < self.key(i,x):
                self._exchange(i,l,mid,x,low)
            if self.audit:
                self.audit("after", self, i)
            count += 1
        self.st["repairs"] += count
        self.st["max_same_row"] = max(self.st["max_same_row"],count)
        self.sleeping.append((i,q,id_))
        if self.audit:
            self.audit("stable", self, i, q)

    def run(self, jobs):
        for i,q,id_ in jobs:
            self.step(i,q,id_)
        self._flush()


def _scale(ctx, jobs, h, common, answer, b, audit, base):
    if b is None:
        b = _size(ctx.n,len(jobs),h,common)
    if not 1 <= b <= ctx.n:
        raise ValueError("bad test band size")
    ctx.st["scales"] += 1
    ctx.st["single_rank_scales"] += int(common)
    ctx.st["min_b"] = min(ctx.st.get("min_b",b),b)
    ctx.st["max_b"] = max(ctx.st["max_b"],b)

    def start(item):
        return (item[1]-1)//b*b

    for a,parts in groupby(sorted(jobs,key=start),key=start):
        tasks = list(parts)
        if tasks[0][0] == tasks[-1][0] and audit is None:
            # The initial sort already answers every query in this band.
            i = tasks[0][0]
            seq = sorted(range(ctx.n),key=lambda j:ctx.key(i,j))
            for _,q,id_ in tasks:
                answer[id_] = seq[q-1]
            ctx.st["initial_only"] += 1
            ctx.st["bands"] += 1
            ctx.st["initial_width"] += ctx.n
            ctx.st["band_sizes"] += b
            continue
        sweep = _Sweep(ctx,tasks[0][0],a,b,answer,audit,base)
        sweep.run(tasks)


def row_columns(m, n, key, rows, ranks, *, st=None, _band=None,
                _audit=None, _base=64, _uniform=True):
    """Return the requested original column ids in input order.

    p queries have total rank Q. The deterministic bound is soft
    O(n+p+(pnQ)^(1/3)). When all ranks equal k the bound is soft
    O(n+p+(p^2 n^3 k)^(1/5)). Test hooks can force a band size or
    bypass the single-rank schedule. The former overrides the bound.
    """
    if (type(m) is not int or m < 1 or type(n) is not int or n < 1
            or not callable(key) or type(_base) is not int or not 1 <= _base <= 64
            or (_band is not None and (type(_band) is not int or not 1 <= _band <= n))):
        raise ValueError("invalid dimensions, key or test parameters")
    jobs = []
    for z,(i,q) in enumerate(zip(rows,ranks,strict=True)):
        if type(i) is not int or not 0 <= i < m or type(q) is not int or not 1 <= q <= n:
            raise ValueError("invalid row or rank")
        jobs.append((i,q,z))
    if not jobs:
        return []
    if st is None:
        st = Counter()
    ctx = Domain(m,n,key,st)
    answer = [None]*len(jobs)
    jobs.sort(key=lambda item:item[0])
    st["asked"] += len(jobs)
    st["batch_calls"] += 1
    k = jobs[0][1]
    if _uniform and all(q == k for i,q,z in jobs):
        _scale(ctx,jobs,k,True,answer,_band,_audit,_base)
    elif _band is not None:
        _scale(ctx,jobs,n,False,answer,_band,_audit,_base)
    else:
        def scale(item):
            return (item[1]-1).bit_length()
        for exponent,parts in groupby(sorted(jobs,key=scale),key=scale):
            sub = list(parts)
            same = _uniform and all(q == sub[0][1] for i,q,z in sub)
            h = sub[0][1] if same else min(1 << exponent,n)
            _scale(ctx,sub,h,same,answer,None,_audit,_base)
    assert all(j is not None for j in answer)
    return answer

class _Reverse:
    __slots__ = ("value",)

    def __init__(self, value):
        self.value = value

    def __lt__(self, other):
        return other.value < self.value


def batch_oracle(n, key, *, st=None):
    """Rank callback for one original complete matrix. No row sorting oracle."""
    if type(n) is not int or n < 1 or not callable(key):
        raise ValueError("invalid width or accessor")

    def answer(rows, ranks, high):
        rows, ranks = tuple(rows), tuple(ranks)
        if type(high) is not bool or any(type(i) is not int or i < 0 for i in rows):
            raise ValueError("invalid direction or row")
        if len(rows) != len(ranks):
            raise ValueError("wrong number of ranks")
        if not rows:
            return []
        if not all(i <= j for i,j in zip(rows,rows[1:])):
            raise ValueError("expected ordered rows")

        def read(i,j):
            if high:
                return _Reverse(key(rows[i],n-1-j))
            return key(rows[i],j)

        cols = row_columns(len(rows),n,read,range(len(rows)),ranks,st=st)
        return [key(i,n-1-j if high else j) for i,j in zip(rows,cols,strict=True)]
    return answer


def common_oracle(key, *, st=None):
    """Evaluate the implicit low/high columns of a padded request."""
    def answer(plan):
        def read(i,j):
            return plan.read(key,i,j)
        p = len(plan.rows)
        cols = row_columns(p,plan.width,read,range(p),[plan.rank]*p,st=st)
        return [read(i,j) for i,j in enumerate(cols)]
    return answer


def rectangle_oracle(key, *, st=None):
    """Call this only on rectangles consisting entirely of defined entries."""
    def answer(rect, rows, ranks, high):
        def read(i,j):
            return key(i,rect.columns[j])
        if not all(rect.lo <= i < rect.hi for i in rows):
            raise ValueError("row outside rectangle")
        return batch_oracle(len(rect.columns),read,st=st)(rows,ranks,high)
    return answer


def deterministic(m, n, k, key, *, st=None, outer=None, _initial=None):
    """Return the global key of rank k and all inclusive row counts.

    This uses both prescribed-rank algorithms above in the adaptive
    search. The caller supplies only the entry operation. The global
    problem requires a strict order across all cells.
    """
    from rank_aligned import aligned
    return aligned(m,n,k,batch_oracle(n,key,st=st),common=common_oracle(key,st=st),
                   variation=True,stats=outer,_initial=_initial)


def verify(m, n, k, key, candidate, counts, *, st=None):
    """Check a proposed global answer, using fresh entry accesses."""
    from rank_profile import verify_prefixes
    counts = tuple(counts)
    return (len(counts) == m and m >= 1 and
            verify_prefixes(n,k,candidate,counts,batch_oracle(n,key,st=st)))
