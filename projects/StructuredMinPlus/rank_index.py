"""A deterministic index for arbitrary row ranks in a totally monotone matrix.

The keys must be globally distinct and comparable by <. Columns are named
by their original indices. A leaf represents one column, and each root
represents a complete sorted order for a consecutive range of rows.
No numerical geometry, random choices or caller-supplied row ranks are
used in construction. This is a separate algorithm from Chan's results.
"""
from bisect import bisect_right
from collections import Counter
from math import isqrt

from rank_aligned import _aligned_cut


class _Leaf:
    __slots__ = ("first","last","until")
    height = size = 1
    left = right = None

    def __init__(self,j,rows):
        self.first = self.last = j
        self.until = rows


class _Node:
    __slots__ = ("first","last","until","height","size","left","right")

    def __init__(self,x,y,expiry):
        assert abs(x.height-y.height)<=1
        self.first,self.last = x.first,y.last
        self.left,self.right = x,y
        self.size = x.size+y.size
        self.height = 1+max(x.height,y.height)
        self.until = min(expiry,x.until,y.until)


class _OverBudget(Exception):
    pass


def _at(node,position):
    """Zero-based select in a version, returning a column id."""
    if not 0<=position<node.size:
        raise ValueError("invalid position")
    while node.size>1:
        child = node.left
        if position<child.size:
            node = child
        else:
            position -= child.size
            node = node.right
    return node.first


class _Build:
    """The charge counter tracks new nodes, including transient nodes."""

    def __init__(self,owner,last,budget):
        self.owner = owner
        self.m = owner.m
        self.key = owner.key
        self.last = last
        self.budget = budget
        self.st = Counter()
        self.events = {}

    def expiry(self,i,x,y):
        # These two columns are sorted at i. If y<x, that win
        # persists. Otherwise compare them at the last row first.
        if y<x or self.last[x]<self.last[y]:
            return self.m
        pair = x,y
        if pair in self.events:
            stop = self.events[pair]
            assert stop>i
            return stop
        lo,hi = i,self.m-1
        assert lo<hi
        while hi-lo>1:
            mid = (lo+hi)//2
            if self.key(mid,y)<self.key(mid,x):
                hi = mid
            else:
                lo = mid
        self.events[pair] = hi
        self.st["searched"] += 1
        return hi

    def node(self,i,a,b):
        self.st["nodes"] += 1
        if self.budget is not None and self.st["nodes"]>self.budget:
            raise _OverBudget
        return _Node(a,b,self.expiry(i,a.last,b.first))

    def initial(self,seq,a,b):
        if b==a+1:
            return _Leaf(seq[a],self.m)
        j = (a+b)//2
        return self.node(0,self.initial(seq,a,j),self.initial(seq,j,b))

    def balance(self,i,a,b):
        if a.height>b.height+1:
            x,y = a.left,a.right
            if x.height>=y.height:
                return self.node(i,x,self.node(i,y,b))
            return self.node(i,self.node(i,x,y.left),self.node(i,y.right,b))
        if b.height>a.height+1:
            x,y = b.left,b.right
            if y.height>=x.height:
                return self.node(i,self.node(i,a,x),y)
            return self.node(i,self.node(i,a,x.left),self.node(i,x.right,y))
        return self.node(i,a,b)

    def join(self,i,a,b):
        if a is None:
            return b
        if b is None:
            return a
        if a.height>b.height+1:
            return self.balance(i,a.left,self.join(i,a.right,b))
        if b.height>a.height+1:
            return self.balance(i,self.join(i,a,b.left),b.right)
        return self.node(i,a,b)

    def cut(self,i,a,v):
        """Split a sorted sequence just before the first key above v."""
        if self.key(i,a.last)<v:
            return a,None
        if a.size==1:
            return None,a
        if self.key(i,a.left.last)<v:
            x,y = self.cut(i,a.right,v)
            return self.join(i,a.left,x),y
        x,y = self.cut(i,a.left,v)
        return x,self.join(i,y,a.right)

    def merge(self,i,a,b):
        """An entire prefix goes to the output between changes of source."""
        done = None
        while a is not None and b is not None:
            x,y = self.key(i,a.first),self.key(i,b.first)
            if y<x:
                a,b,y = b,a,x
            piece,a = self.cut(i,a,y)
            assert piece is not None
            done = self.join(i,done,piece)
            self.st["chunks"] += 1
        return self.join(i,done,b if a is None else a)

    def pieces(self,i,a,out):
        if a.until>i:
            out.append(a)
        else:
            assert a.size>1
            self.pieces(i,a.left,out)
            self.pieces(i,a.right,out)

    def group(self,seq):
        self.events.clear()
        root = self.initial(seq,0,len(seq))
        rows,roots = [0],[root]
        while root.until<self.m:
            i = root.until
            runs = []
            self.pieces(i,root,runs)
            assert len(runs)>1
            self.st["runs"] += len(runs)
            self.st["transitions"] += 1
            while len(runs)>1:
                new = [self.merge(i,runs[j-1],runs[j]) for j in range(1,len(runs),2)]
                if len(runs)%2:
                    new.append(runs[-1])
                runs = new
            root = runs[0]
            assert root.until>i and root.size==len(seq)
            rows.append(i)
            roots.append(root)
        return rows,roots

    def groups(self,seq,s):
        return [self.group(seq[c::s]) for c in range(s)]


class _Reader:
    def __init__(self,key,lists):
        self.key = key
        self.lists = lists
        self.st = Counter()

    def query(self,ask):
        values = {}
        for z,q in ask.items():
            i,root = self.lists[z]
            values[z] = self.key(i,_at(root,q-1))
        return values

    def cut(self,k):
        a = [0]*len(self.lists)
        b = [root.size for i,root in self.lists]
        d = _aligned_cut(self,k,a,b,None)
        best = None
        for z,t in enumerate(d):
            if t:
                i,root = self.lists[z]
                j = _at(root,t-1)
                val = self.key(i,j)
                if best is None or best[0]<val:
                    best = val,i,j
        return best,d

def _split_size(D,Q,n):
    if D==0:
        return 1
    return min(n,1+isqrt((D-1)//Q))


class RankIndex:
    """Exact row orders for an implicit matrix, in one or more groups.

    supply groups=s to force s round-robin groups. The default policy
    first tries a single group with a node budget depending on queries,
    the anticipated number of row queries (default m). If necessary it
    starts over with a predetermined group count using the displacement
    between the initial and final column permutations. More queries
    remain valid after the initial budget. Memoization is optional.
    """
    def __init__(self,m,n,key,*,queries=None,groups=None,memo=False):
        Q = m if queries is None else queries
        if (any(type(x) is not int or x<=0 for x in (m,n,Q)) or not callable(key)
                or groups is not None and (type(groups) is not int or not 1<=groups<=n)):
            raise ValueError("dimensions, number of queries or groups")
        self.m,self.n = m,n
        self.source = key
        self.cache = {} if memo else None
        self.stats = Counter()
        seq = sorted(range(n),key=lambda j:self.key(0,j))
        final = sorted(range(n),key=lambda j:self.key(m-1,j)) if m>1 else seq
        last = [0]*n
        for a,j in enumerate(final):
            last[j] = a
        D = sum(abs(p-last[j]) for p,j in enumerate(seq))
        self.stats["D"] = D
        s = _split_size(D,Q,n) if groups is None else groups
        self.stats["planned"] = s
        if groups is None and s>1:
            build = _Build(self,last,n+s*Q)
            try:
                data = build.groups(seq,1)
                s = 1
            except _OverBudget:
                self.stats["abandoned_nodes"] += build.st["nodes"]
                build = _Build(self,last,None)
                data = build.groups(seq,s)
        else:
            build = _Build(self,last,None)
            data = build.groups(seq,s)
        self.data = data
        self.groups = s
        self.stats.update(build.st)
        self.stats["build_probes"] = self.stats["probes"]
        self.stats["groups"] = s

    def key(self,i,j):
        st = self.stats
        st["requests"] += 1
        cell = i*self.n+j
        if self.cache is not None and cell in self.cache:
            return self.cache[cell]
        st["probes"] += 1
        v = self.source(i,j)
        if self.cache is not None:
            self.cache[cell] = v
        return v

    def _row(self,i):
        if type(i) is not int or not 0<=i<self.m:
            raise ValueError("invalid row")
        return [(i,roots[bisect_right(rows,i)-1]) for rows,roots in self.data]

    def locate(self,i,q,high=False):
        """One-based rank in row i, either end. Return key, original column."""
        if type(q) is not int or not 1<=q<=self.n or type(high) is not bool:
            raise ValueError("invalid rank or direction")
        v = self._row(i)
        if high:
            q = self.n+1-q
        if len(v)==1:
            j = _at(v[0][1],q-1)
            return self.key(i,j),j
        (x,_,j),_ = _Reader(self.key,v).cut(q)
        return x,j

    def batch(self,rows,ranks,reverse):
        return [self.locate(i,q,reverse)[0] for i,q in zip(rows,ranks,strict=True)]

    def through(self,i,y):
        """Number of keys at most y in row i."""
        total = 0
        for _,root in self._row(i):
            lo,hi = 0,root.size
            while lo<hi:
                p = (lo+hi)//2
                if y<self.key(i,_at(root,p)):
                    hi = p
                else:
                    lo = p+1
            total += lo
        return total

    def select(self,k):
        """One list per row and group, with O(m*s) transient storage."""
        if type(k) is not int or not 1<=k<=self.m*self.n:
            raise ValueError("invalid global rank")
        lists = [v for i in range(self.m) for v in self._row(i)]
        (x,_,_),counts = _Reader(self.key,lists).cut(k)
        s = self.groups
        return x,tuple(sum(counts[j:j+s]) for j in range(0,len(counts),s))

    def verify(self,k,x,counts):
        """Verify all contributions by threshold and check membership of x."""
        if (type(k) is not int or not 1<=k<=self.m*self.n
                or len(counts)!=self.m
                or any(type(d) is not int or not 0<=d<=self.n for d in counts)
                or sum(counts)!=k):
            return False
        seen = False
        for i,d in enumerate(counts):
            if self.through(i,x)!=d:
                return False
            if d and not seen:
                v,_ = self.locate(i,d)
                seen = not v<x
        return seen
