"""Adaptive selection by two endpoint sweeps followed by aligned blocks.

aligned(m,n,k,batch) takes a correct row-selection routine. It groups
requests with either a general or a common prescribed rank using the two
published cost formulas. The supplied routine returns ORIGINAL values,
including when a rank is measured from the largest end.

aligned_direct(m,n,k,key) takes only a cell accessor, uses deterministic
SMAWK-based tails, and optionally returns the shorter-side column sets.
All row and column ids are zero based, all ranks one based.
"""
from collections import Counter
from math import isqrt

from rank_direct import _expose, _payload
from rank_profile import _GuessFailed
from rank_chains import Chain,partition
from rank_variation import improve


class _TooExpensive(Exception):
    pass


def _ceilroot(x,p):
    """Ceiling of x**(1/p), exactly, for x>0."""
    lo = 0
    hi = 1<<((x.bit_length()+p-1)//p)
    while lo+1<hi:
        v = (lo+hi)//2
        if v**p<x:
            lo = v
        else:
            hi = v
    return hi


def _reject(st,name):
    st[name] += 1
    raise _GuessFailed


class _Ranks:
    """Submit at most one position per row in one round."""

    def __init__(self,m,n,batch,U,T,st,common=None,variation=False):
        self.m,self.n,self.batch,self.U,self.T,self.st = m,n,batch,U,T,st
        self.front = [1]*m
        self.common = common
        self.variation = variation

    def prepare(self,rows,h):
        for i in rows:
            self.front[i] = h

    def _call(self,pairs,reverse,ans):
        rows = [i for i,d in pairs]
        ranks = [d for i,d in pairs]
        assert all(i<j for i,j in zip(rows,rows[1:]))
        self.st["calls"] += 1
        self.st["requests"] += len(rows)
        values = self.batch(rows,ranks,reverse)
        ans.update(zip(rows,values,strict=True))

    def query(self,positions):
        self.st["rounds"] += 1
        groups = {}
        n = self.n
        for i,j in positions.items():
            d = min(j,n+1-j)
            assert 1<=d<=self.front[i]
            groups.setdefault((d<j,(d-1).bit_length()),[]).append((i,d))
        result = {}
        for (reverse,b),pairs in groups.items():
            r = len(pairs)
            q = sum(d for i,d in pairs)
            if b:
                h = 1<<(b-1)
                assert r*r*h<=4*self.U and r*q<=8*self.U
            separate = {}
            for i,d in pairs:
                separate.setdefault(d,[]).append((i,d))
            self.st["max_distinct"] = max(self.st["max_distinct"],len(separate))
            general = r+n+_ceilroot(n*r*q,3)
            same = r+len(separate)*n
            if same<general:
                for d,ids in separate.items():
                    same += _ceilroot(len(ids)**2*n**3*d,5)
                    if same>=general:
                        break
            price = min(general,same)
            plans = []
            two_sided = False
            if self.common is not None and len(separate)>1:
                chains = partition(pairs)
                kprice = r+len(chains)*n
                if kprice<price:
                    for part in chains:
                        plan = Chain.build(n,part,reverse)
                        plans.append(plan)
                        kprice += plan.extra+_ceilroot(len(part)**2*plan.width**3*plan.rank,5)
                        if kprice>=price:
                            break
                if kprice<price:
                    price = kprice
                else:
                    plans.clear()
                if self.variation:
                    price,other = improve(n,pairs,reverse,price,_ceilroot)
                    if other:
                        plans,two_sided = other,True
            if self.T is not None and price>self.T:
                self.st["budget"] += 1
                raise _TooExpensive
            self.st["peak_price"] = max(self.st["peak_price"],price)
            self.st["total_price"] += price
            self.st["groups"] += 1
            if plans:
                self.st["padded"] += 1
                self.st["padded_calls"] += len(plans)
                if two_sided:
                    self.st["two_sided"] += 1
                    self.st["two_sided_calls"] += len(plans)
                self.st["calls"] += len(plans)
                self.st["requests"] += r
                for plan in plans:
                    values = plan.decode(self.common(plan))
                    result.update(zip(plan.rows,values,strict=True))
            elif same<general:
                self.st["common"] += 1
                self.st["common_calls"] += len(separate)
                for part in separate.values():
                    self._call(part,reverse,result)
            else:
                self.st["general"] += 1
                self._call(pairs,reverse,result)
        return result


class _Tails:
    def __init__(self,m,n,key,U,st,first):
        self.m,self.n,self.key,self.U,self.st = m,n,key,U,st
        self.cache = {}
        self.first = first

    def prepare(self,rows,h):
        if h==1:
            if not self.first:
                self.first.update(_expose(rows,self.n,1,self.key,self.st))
            self.cache.update(self.first)
        else:
            assert len(rows)*h<=4*self.U
            self.cache.update(_expose(rows,self.n,h,self.key,self.st))

    def query(self,positions):
        self.st["rounds"] += 1
        n = self.n
        ans = {}
        for i,j in positions.items():
            a = self.cache[i]
            assert 1<=j<=n and (len(a)==n or 2*min(j,n+1-j)<=len(a))
            ans[i] = a[j-1 if 2*j<=n+1 else j-1-n][0]
        return ans


def _windows(reader,k,linear,audit):
    m,n,st = reader.m,reader.n,reader.st
    low,high = [0]*m,[n]*m
    full = 0
    live = list(range(m))
    h = 1
    while live:
        reader.prepare(live,h)
        if 2*h>=n:
            break
        st["scales"] += 1
        r = len(live)
        B = (n-h)*reader.U//h if linear else isqrt(n*n*reader.U//h)
        a = max(0,(k-B+n-1)//n-full)
        b = min(r,(k+B)//n-full)
        if a>b:
            _reject(st,"range")
        assert (b-a)*n<=2*B
        x = reader.query(dict.fromkeys(live,h))
        y = reader.query(dict.fromkeys(live,n+1-h))
        P = set(sorted(live,key=x.__getitem__)[:b])
        Q = set(sorted(live,key=y.__getitem__)[:a])
        if audit is not None:
            audit("endpoints",h,full,live,B,x,y,a,b,P,Q)
        if not Q<=P:
            _reject(st,"nesting")
        for i in live:
            if i not in P:
                high[i] = h-1
            elif i in Q:
                low[i] = n-h+1
        full += a
        live = [i for i in live if i in P and i not in Q]
        assert len(live)==b-a
        h *= 2
    if not sum(low)<=k<=sum(high):
        _reject(st,"sum")
    if audit is not None:
        audit("windows",low,high)
    return low,high


def _aligned_cut(reader,k,a,b,audit):
    """One-based representative positions. Prefix lengths live in [a_i,b_i]."""
    st = reader.st
    while True:
        target = k-sum(a)
        N = sum(b)-sum(a)
        assert 0<=target<=N
        if target==0:
            return tuple(a)
        if target==N:
            return tuple(b)
        st["iterations"] += 1
        rows = []
        error = largest = 0
        grids = []
        for lo,hi in zip(a,b):
            t = hi-lo
            if t==0:
                rows.append([])
                grids.append(0)
                continue
            g = 1<<max(0,t.bit_length()-4)
            assert g<=t<16*g and (g==1 or g*8<=t)
            grids.append(g)
            error += g-1
            largest = max(largest,g)
            rows.append([(j,min(g,j-lo)) for j in range((lo//g+1)*g,hi+1,g)])
            assert 1<=len(rows[-1])<=16
        assert 8*error<=N
        if audit is not None:
            audit("grid",a,b,grids,rows)
        order = []
        for t in range(max(map(len,rows))):
            ask = {i:row[t][0] for i,row in enumerate(rows) if t<len(row)}
            v = reader.query(ask)
            order.extend((v[i],i,j,rows[i][t][1]) for i,j in ask.items())
        order.sort(key=lambda x:x[0])
        weight = 0
        for v,i,j,w in order:
            if weight>=target:
                b[i] = min(b[i],j-1)
            weight += w
            if weight<target-error:
                a[i] = j
            if not error and weight==target:
                a[i] = j
                assert sum(a)==k
                return tuple(a)
        if weight<target:
            st["no_pivot"] += 1
        assert error and sum(b)-sum(a)<=2*error+2*largest-1
        assert 4*(sum(b)-sum(a))<=3*N
        if audit is not None:
            audit("windows",a,b)


def _exact_cut(reader,k,a,b):
    """Explicit-tail finish by a single sort of the unresolved cells."""
    res = []
    for i,(lo,hi) in enumerate(zip(a,b)):
        data = reader.cache[i]
        if lo<hi:
            res.extend((p[0],i) for p in (data[-(hi-lo):] if lo else data[:hi]))
    assert len(res)==sum(b)-sum(a)
    reader.st["unresolved"] += len(res)
    res.sort(key=lambda t:t[0])
    for _,i in res[:k-sum(a)]:
        a[i] += 1
    return tuple(a)


def _certify(reader,k,d):
    assert sum(d)==k
    last = reader.query({i:q for i,q in enumerate(d) if q})
    nxt = reader.query({i:q+1 for i,q in enumerate(d) if q<reader.n})
    x = max(last.values())
    if nxt and not x<min(nxt.values()):
        _reject(reader.st,"boundary")
    return x,d


def _trial(reader,k,*,linear=False,audit=None):
    a,b = _windows(reader,k,linear,audit)
    if linear:
        d = _exact_cut(reader,k,a,b)
    else:
        d = _aligned_cut(reader,k,a,b,audit)
    return _certify(reader,k,d)


def _args(m,n,k,op,initial):
    if (any(type(q) is not int or q<1 for q in (m,n,k))
            or k>m*n or not callable(op)
            or (initial is not None and (type(initial) is not int or initial<0))):
        raise ValueError("dimensions, key, rank or initial guess")


def aligned(m,n,k,batch,*,common=None,stats=None,diversity=True,variation=False,_initial=None):
    """Return the selected key and all physical counts.

    diversity=True prices the two ways to batch each group and caps the
    price before a query is made. Pass common(plan) to enable monotone
    padding as an additional option. It returns the transformed labels.
    With variation=True the callback must also accept TwoSided plans.
    That option enables the total variation bound.
    The cap is independent of actual times.
    In the uncapped mode only the Z guarantee is used. _initial is a test
    hook that may start at zero.
    """
    _args(m,n,k,batch,_initial)
    if common is not None and not callable(common):
        raise ValueError("common-rank procedure")
    if variation and common is None:
        raise ValueError("two-sided padding needs a common-rank procedure")
    st = Counter()
    start = (m+n)**3//n if _initial is None else _initial
    T = 4*(m+n) if diversity else None
    while True:
        st["passes"] += 1
        U = start
        while True:
            st["attempts"] += 1
            st["last"] = U
            reader = _Ranks(m,n,batch,U,T,st,common,variation)
            try:
                ans = _trial(reader,k)
            except _GuessFailed:
                assert U<m*m*n
                start = max(start,max(1,2*U)) if U==start else start
            except _TooExpensive:
                assert T is not None
            else:
                if stats is not None:
                    stats.update(st)
                return ans
            if U>=m*m*n:
                break
            U = max(1,2*U)
        assert T is not None
        T *= 2


def aligned_direct(m,n,k,key,*,compact=False,memo=True,stats=None,_initial=None):
    """Use only matrix entries. With compact=True include shorter-side indices."""
    _args(m,n,k,key,_initial)
    st = Counter()
    first = {}
    cache = {}
    def read(i,j):
        st["requests"] += 1
        q = i*n+j
        if memo and q in cache:
            return cache[q]
        st["probes"] += 1
        x = key(i,j)
        if memo:
            cache[q] = x
        return x

    U = m+n if _initial is None else _initial
    while True:
        st["attempts"] += 1
        st["last"] = U
        reader = _Tails(m,n,read,U,st,first)
        try:
            x,d = _trial(reader,k,linear=True)
        except _GuessFailed:
            assert U<m*n
            U = max(1,2*U)
            continue
        if stats is not None:
            stats.update(st)
        return (x,d,_payload(n,d,reader.cache)) if compact else (x,d)
