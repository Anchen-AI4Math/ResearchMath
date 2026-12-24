"""Pad a monotone sequence of row requests to a common prescribed rank.

A plan exposes an implicitly enlarged totally monotone matrix. It can
be evaluated with an implementation of the common-rank procedure.
reference_common is an exact sorting oracle only. The padding is
symbolic, so the caller need not provide numerical sentinels.
"""
from bisect import bisect_left
from dataclasses import dataclass


def partition(pairs):
    """Shortest cover by chains of one shared orientation, in row order.

    For a cover by nondecreasing chains, compute the longest strictly
    decreasing subsequence ending at each item. Equal lengths form one
    chain. Also try the opposite orientation.
    """
    def split(sign):
        ends = []
        parts = []
        for i,q in pairs:
            v = sign*q
            j = bisect_left(ends,v)
            if j==len(ends):
                ends.append(v)
                parts.append([])
            else:
                ends[j] = v
            parts[j].append((i,q))
        return parts

    up = split(-1)
    down = split(1)
    return up if len(up)<=len(down) else down


@dataclass(frozen=True,eq=False)
class Label:
    band: int
    value: object
    reverse: bool

    def __lt__(self,other):
        if self.band!=other.band:
            return self.band<other.band
        if self.band==1 and self.reverse:
            return other.value<self.value
        return self.value<other.value


@dataclass(frozen=True)
class Chain:
    n: int
    rows: tuple
    ranks: tuple
    reverse: bool
    left: bool
    extra: int
    rank: int

    @classmethod
    def build(cls,n,pairs,reverse):
        if not pairs or type(n) is not int or n<1 or type(reverse) is not bool:
            raise ValueError("empty or invalid chain")
        rows,ranks = zip(*pairs)
        if (any(type(i) is not int or i<0 for i in rows)
                or any(i>=j for i,j in zip(rows,rows[1:]))
                or any(type(t) is not int or not 1<=t<=n for t in ranks)):
            raise ValueError("row or rank outside range")
        left = ranks[0]<=ranks[-1]
        if not all((a<=b if left else a>=b) for a,b in zip(ranks,ranks[1:])):
            raise ValueError("expected monotone requests")
        return cls(n,rows,ranks,reverse,left,max(ranks)-min(ranks),max(ranks))

    @property
    def width(self):
        return self.n+self.extra

    def read(self,key,i,j):
        """Entry at local (i,j). Requires one or zero original accesses."""
        if not 0<=i<len(self.rows) or not 0<=j<self.width:
            raise ValueError("chain indices")
        col = j-self.extra if self.left else j
        if 0<=col<self.n:
            q = self.n-1-col if self.reverse else col
            return Label(1,key(self.rows[i],q),self.reverse)
        dummy = j if self.left else j-self.n
        low = dummy<self.rank-self.ranks[i]
        return Label(0 if low else 2,(dummy,i),False)

    def decode(self,keys):
        seq = list(keys)
        if (len(seq)!=len(self.rows) or
                any(not isinstance(v,Label) or v.band!=1 or v.reverse!=self.reverse
                    for v in seq)):
            raise ValueError("wrong or dummy common-rank result")
        return [v.value for v in seq]


def reference_common(key):
    """Return transformed labels from the padded order, before decoding."""
    def oracle(plan):
        return [sorted(plan.read(key,i,j) for j in range(plan.width))[plan.rank-1]
                for i in range(len(plan.rows))]
    return oracle


def chain_batch(n,common):
    """Adapt one common-rank routine to arbitrary batches via chain covers."""
    def batch(rows,ranks,reverse):
        jobs = list(zip(rows,ranks,strict=True))
        if any(i>=j for i,j in zip(rows,rows[1:])):
            raise ValueError("expected increasing row indices")
        values = {}
        for part in partition(jobs):
            plan = Chain.build(n,part,reverse)
            answer = plan.decode(common(plan))
            values.update(zip(plan.rows,answer,strict=True))
        return [values[i] for i in rows]
    return batch
