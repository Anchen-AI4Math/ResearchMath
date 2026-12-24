"""Falsification tests for adaptive row ranks.

The auditor is external. It explicitly sorts every bucket at each
repair and never supplies answers to the solver. All ranks are one
based. Production bucket and column identifiers start at zero.
"""
from collections import Counter
from itertools import permutations
from math import isqrt
from random import Random
import sys
from time import perf_counter

from check_rank_short import orders, paths
from rank_adaptive import AdaptiveRows, _Shared, _Stage
from rank_envelopes import Domain
from rank_window import Window


def copies(bag):
    result = Counter()
    for k,data in enumerate(bag.levels):
        if data is not None:
            assert len(data.cols)==1<<k and sorted(data.cols)==data.cols
            result.update(data.cols)
    return result


def same_window(win, original):
    first,second = copies(win.pos),copies(win.neg)
    first.subtract(second)
    assert all(v in (0,1) for v in first.values())
    assert sorted(j for j,v in first.items() if v)==sorted(original)


def mutable_sets(full):
    rnd,st = Random(9855),Counter()
    start = perf_counter()
    for b in ([1,2,3,4,8,12,23,32,64,110,145,267,511] if full else [1,4,9,37]):
        for z in range(4):
            n = 4*b
            y = [rnd.randint(-n,n) for _ in range(n)]
            def key(i,j):
                return y[j]-j*i,j
            ctx = Domain(100,n,key,st)
            here = set(rnd.sample(range(n),rnd.randint(1,3*b)))
            away = set(range(n))-here
            w = Window(ctx,b,list(here),base=[1,64][z%2])
            for i in range(isqrt(b)):
                for _ in range((b-1)//isqrt(b)):
                    a,d = rnd.choice(sorted(here)),rnd.choice(sorted(away))
                    here.remove(a)
                    away.add(a)
                    here.add(d)
                    away.remove(d)
                    w.change(a,d)
                same_window(w,here)
                k = rnd.randint(1,len(here))
                assert w.select(i,k)==sorted(here,key=lambda x:key(i,x))[k-1]
                st["tested"] += 1
            assert w.spent
    # Leaving and returning repeatedly makes many identical copies.
    for n in ([8,36,100,256] if full else [8]):
        ctx = Domain(20,n,lambda i,j:-j,st)
        w = Window(ctx,n,[1,3,4,7],base=1)
        for i in range(1,n):
            w.change(1,2) if i%2 else w.change(2,1)
        same_window(w,[2,3,4,7])
        for t,q in enumerate(range(1,min(4,isqrt(n))+1)):
            assert w.select(t,q)==[7,4,3,2][q-1]
            st["tested"] += 1
    assert st["inactive_pivots"]>0
    print("signed windows",dict(st),f"{perf_counter()-start:.3f} s",flush=True)


class Audit:
    def __init__(self):
        self.st = Counter()

    def order(self,w,i):
        w.truth = sorted(range(w.ctx.n),key=lambda j:w.key(i,j))
        w.rank = [0]*w.ctx.n
        for pos,col in enumerate(w.truth,1):
            w.rank[col] = pos

    def check(self,w,i):
        seen,ext = set(),[]
        for c in w.buckets:
            cols = list(c.members())
            assert cols==sorted(set(cols)) and len(c)==len(cols)
            assert not seen.intersection(cols)
            seen.update(cols)
            p = [w.rank[x] for x in cols]
            lo,hi = min(p),max(p)
            assert c.low(i)==w.truth[lo-1] and c.high(i)==w.truth[hi-1]
            ext.append((lo,hi))
        assert len(seen)==w.ctx.n
        for k,win in enumerate(w.windows):
            if win is not None:
                a,b,_ = w._view(k)
                same_window(win,[j for c in w.buckets[a:b] for j in c.members()])
                self.st["live_checks"] += 1
        return ext

    def potential(self,w):
        # In a prefix of the prescribed size, the sorted prefix minimizes
        # each clamp sum. Use this dual formulation for the implementation.
        total = 0
        for k,c in enumerate(w.buckets):
            row = w.scores[k]
            total += sum(row[w.rank[j]] for j in c.members())
        return total-w.best

    def init(self,w,i):
        self.order(w,i)
        n,b = w.ctx.n,w.b
        size = len(w.buckets)
        bounds = []
        prefix = 0
        for j,c in enumerate(w.buckets[:-1]):
            prefix += len(c)
            if w.common:
                lo,hi = w.offset-b,w.offset+sum(len(z) for z in w.buckets[w.lo:w.hi])+b+1
            else:
                assert prefix==(j+1)*b
                lo,hi = prefix-2*b,prefix+2*b+1
            bounds.append((lo,hi))
        scores = [[0]*(n+1) for _ in range(size)]
        for t in range(size-2,-1,-1):
            lo,hi = bounds[t]
            for r in range(1,n+1):
                scores[t][r] = scores[t+1][r]+max(lo,min(hi,r))
        w.scores = scores
        w.weights = [sum(lo<=r<hi for lo,hi in bounds) for r in range(n)]
        assert max(w.weights)<=5
        if not w.common:
            assert not any(w.weights[w.h+4*b+1:])
        w.best = 0
        r = 0
        for t,c in enumerate(w.buckets):
            for _ in c.members():
                r += 1
                w.best += scores[t][r]
        assert self.potential(w)==0
        w.last = w.debt = 0

    def shift(self,w,i):
        old = w.truth.copy()
        self.order(w,i)
        cost = 0
        for index,col in enumerate(w.truth):
            pos = old.index(col,index)
            while pos>index:
                assert old[pos-1]<col
                cost += w.weights[pos]
                old[pos],old[pos-1] = old[pos-1],old[pos]
                pos -= 1
        assert old==w.truth
        assert abs(self.potential(w)-w.last)<=cost
        w.debt += cost
        self.st["crossing_charge"] += cost

    def __call__(self, name, w, i, *args):
        st = self.st
        st[name] += 1
        if name == "start":
            self.init(w,i)
        elif name == "row":
            self.shift(w,i)
        elif name == "defects":
            defects, = args
            ext = self.check(w,i)
            bad = [(l,j) for l,(_,a) in enumerate(ext)
                   for j in range(l+2,min(len(ext),l+4)) if a>ext[j][0]]
            assert sorted(defects)==bad
            st["expired"] += len(defects)
        elif name == "before":
            (l,r,x,z), = args
            ext = self.check(w,i)
            assert ext[l][1]==w.rank[x]>w.rank[z]==ext[r][0] and l+2<=r
            if w.common:
                assert not any(ext[a][1] > ext[j][0] for a in range(len(ext))
                               for j in range(a+r-l+1,len(ext)))
            else:
                assert w.rank[x]>=(l+1)*w.b and w.rank[z]<=(l+2)*w.b+1
                assert min(lo for lo,hi in ext[l+2:])==w.rank[z]
                assert all(ext[t][1]<min(lo for lo,hi in ext[t+2:]) for t in range(l))
                st["long"] += int(r-l>3)
                st["gap"] = max(st["gap"],r-l)
            w.was = self.potential(w)
        elif name == "after":
            now = self.potential(w)
            assert 0 <= now <= w.was-w.b
            w.debt -= w.b
            assert w.debt>=now
            st["drop"] += w.was-now
            st["payments"] += w.b
        elif name == "stable":
            q, = args
            ext = self.check(w,i)
            for l,(_,hi) in enumerate(ext):
                assert all(hi<low for low,_ in ext[l+2:])
            a,b,offset = w._view(0 if w.common else (q-1)//w.b)
            subset = sorted((w.rank[c] for z in w.buckets[a:b] for c in z.members()))
            assert 0<=q-offset-1<len(subset) and subset[q-offset-1]==q
            w.last = self.potential(w)
        else:
            raise ValueError(name)

def exhaustive(full):
    t = perf_counter()
    audit,stats = Audit(),Counter()
    def trial(seq):
        m,n = len(seq),len(seq[0])
        key = lambda i,j:seq[i][j]
        ctx = _Shared(m,n,key,stats)
        for b in range(1,n+1):
            stage = _Stage(ctx,0,n,b,False,base=1,audit=audit,tiny=0)
            for i in range(m):
                for q in range(1,n+1):
                    assert key(i,stage.select(i,q))==q-1
    for n in range(1,7 if full else 5):
        for perm in permutations(range(n)):
            trial([tuple(range(n)),perm])
    for m,n in ([(3,3),(3,4),(4,3)] if full else [(3,3)]):
        for seq in orders(m,n):
            trial(seq)
    if full:
        assert audit.st["stable"]==89790
    print("all ranks, all widths",dict(audit.st),dict(stats),
          f"{perf_counter()-t:.3f} s",flush=True)


def stage_tests(full):
    rng,st = Random(77521),Counter()
    audit = Audit()
    t = perf_counter()
    for n in ([7,16,41,64,98,127] if full else [7,21]):
        for b in sorted({1, max(1,n//18), max(1,n//6), max(1,n//3)}):
            flip = list(range(n))
            for seq in ([flip,flip[::-1]],paths(8,n,rng)):
                m = len(seq)
                key = lambda i,j:seq[i][j]
                ctx = _Shared(m,n,key,st)
                for h in sorted({b,(b+n)//2,n}):
                    for common in (True,False):
                        g = _Stage(ctx,0,h,b,common,base=1,audit=audit,tiny=0)
                        for i in range(m):
                            for q in ((h,) if common else range(1,h+1,b)):
                                assert key(i,g.select(i,q))==q-1
    if full:
        assert audit.st["long"] and audit.st["live_checks"]
    print("sparse and fixed",dict(audit.st),dict(st),f"{perf_counter()-t:.3f} s",flush=True)


def node_set(tree):
    if tree is None:
        return
    yield tree
    if tree.bits:
        yield from node_set(tree.left)
        yield from node_set(tree.right)


def check_space(solver):
    n = solver.n
    private = 0
    for ctx,groups in zip(solver.domains,solver.groups,strict=True):
        if ctx is None:
            continue
        shared = set(node_set(ctx.master))
        assert len(shared)==2*n-1
        for group in groups:
            if group is None:
                continue
            p,g = group
            assert p>0
            nodes = {node for bucket in g.buckets for node in node_set(bucket.root)}
            assert len(nodes)==2*n-len(g.buckets)
            exterior = g.buckets[-1]
            if len(exterior)>g.b and not g.common:
                missing = n-len(exterior)
                other = set(node_set(exterior.root))-shared
                assert len(other)<=2*sum(min(1<<k,missing) for k in range(n.bit_length()))+1
                for node in other:
                    if node.bits:
                        l = (node.first>>node.bits)<<node.bits
                        assert node.size < min(n,l+(1<<node.bits))-l
            private += len(nodes-shared)
    assert private <= 128*n
    return private


def mixed(full):
    rng,st = Random(771),Counter()
    t = perf_counter()
    audit = Audit()
    for z in range(120 if full else 12):
        m,n = rng.randint(2,15),rng.randint(1,68)
        seq = paths(m,n,rng)
        def key(i,j):
            return seq[i][j]
        fixed = rng.randint(1,n)
        band = None if z%3 else rng.randint(1,n)
        for common in (None,fixed):
            solver = AdaptiveRows(m,n,key,common=common,st=st,_band=band,
                                  _tiny=0 if z%4==1 else 64,_audit=audit)
            i = 0
            q = fixed
            while i<m:
                out = solver.select(i,q)
                assert key(i,out)==q-1
                st["checked_select"] += 1
                if common is None:
                    y = (out+i)%(n+1)-1
                    count = solver.count(i,y)
                    assert count==y+1
                    st["checked_count"] += 1
                    q = 1+(out+count+17*i)%n
                i += 1+int(out%7==1)
            check_space(solver)
    for n in ([32,97,256,1024,2048] if full else [16,70]):
        m = 6
        def key(i,j):
            return j if i<2 else n-1-j
        solver = AdaptiveRows(m,n,key,_band=2 if n<=256 else None,st=st)
        ds = sorted(set(min(n,2**e) for e in range(n.bit_length()+1)))
        for i in range(m):
            for d in ds:
                for q in (d,n+1-d):
                    assert key(i,solver.select(i,q))==q-1
                    st["checked_select"] += 1
            st["max_private_per_n_100"] = max(st["max_private_per_n_100"],
                                                 check_space(solver)*100//n)
    print("adaptive and shared",dict(audit.st),dict(st),f"{perf_counter()-t:.3f} s",
          flush=True)


def failures():
    s = AdaptiveRows(4,3,lambda i,j:-j)
    c = AdaptiveRows(4,3,lambda i,j:-j,common=2)
    assert s.select(2,2)==c.select(1,2)==1
    tests = [(s.select,(1,2)),(s.count,(1,4)),(s.select,(2,0)),(s.select,(2,4)),
             (s.select,(4,3)),(s.select,(2,True)),(s.count,(False,2)),
             (c.select,(2,1)),(c.count,(3,0)),(AdaptiveRows,(0,3,int)),
             (AdaptiveRows,(2,3,None))]
    for f,args in tests:
        try:
            f(*args)
        except ValueError:
            pass
        else:
            raise AssertionError(args)
    assert s.count(2,-1)==2 and c.select(1,2)==1
    print("invalid queries rejected",len(tests),flush=True)


def main(full):
    failures()
    exhaustive(full)
    stage_tests(full)
    mixed(full)
    mutable_sets(full)


if __name__=="__main__":
    main("--full" in sys.argv)
