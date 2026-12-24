"""Pack varying row ranks into a two-sided common-rank matrix.

All columns have fixed positions. In each row every extra column is
below all input keys or above all input keys. Within this model, the
number of extra columns is minimal for the requested rank sequence.
The plan is implicit. Its arrays and its construction are linear in
the number of requests even when the resulting extra width is large.
"""
from dataclasses import dataclass
from rank_chains import Label


def variation(seq):
    return sum(abs(x-y) for x,y in zip(seq,seq[1:]))


@dataclass(frozen=True)
class TwoSided:
    n: int
    rows: tuple
    ranks: tuple
    reverse: bool
    rises: int
    falls: int
    low_left: tuple
    low_right: tuple
    rank: int

    @classmethod
    def build(cls,n,pairs,reverse):
        if not pairs or type(n) is not int or n<1 or type(reverse) is not bool:
            raise ValueError("invalid dimensions or direction")
        rows,ranks = zip(*pairs)
        if (any(type(i) is not int or i<0 for i in rows)
                or any(i>=j for i,j in zip(rows,rows[1:]))
                or any(type(q) is not int or not 1<=q<=n for q in ranks)):
            raise ValueError("invalid row or rank")
        rises = [0]
        falls = [0]
        for a,b in zip(ranks,ranks[1:]):
            rises.append(rises[-1]+max(b-a,0))
            falls.append(falls[-1]+max(a-b,0))
        up,down = rises[-1],falls[-1]
        low = tuple(up-t for t in rises)
        return cls(n,rows,ranks,reverse,up,down,low,tuple(falls),ranks[0]+up)

    @property
    def width(self):
        return self.n+self.extra

    @property
    def extra(self):
        return self.rises+self.falls

    def read(self,key,i,j):
        """Transformed key at an index in the local matrix."""
        if not 0<=i<len(self.rows) or not 0<=j<self.width:
            raise ValueError("padded index out of range")
        col = j-self.rises
        if 0<=col<self.n:
            index = self.n-1-col if self.reverse else col
            return Label(1,key(self.rows[i],index),self.reverse)
        low = j<self.low_left[i] if col<0 else col-self.n<self.low_right[i]
        return Label(0 if low else 2,(j,i),False)

    def decode(self,keys):
        seq = list(keys)
        if (len(seq)!=len(self.rows) or
                any(not isinstance(v,Label) or v.band!=1 or v.reverse!=self.reverse
                    for v in seq)):
            raise ValueError("wrong or dummy common-rank result")
        return [v.value for v in seq]


def grid_color(j,period=64):
    """The largest power of two dividing j and its odd quotient modulo period."""
    if j<=0 or period<=0:
        raise ValueError("positive position and period required")
    g = j & -j
    return (g,(j//g)%period)


def pieces(n,pairs,reverse,sep=None):
    """Split each position class greedily before its variation exceeds n.

    If sep is None, skip coloring. For sep=64 the price bound applies
    on a sufficient guess. All indices are in the original row order.
    """
    if not pairs:
        return []
    if sep is None:
        buckets = [pairs]
    else:
        classes = {}
        for i,d in pairs:
            j = n+1-d if reverse else d
            classes.setdefault(grid_color(j,sep),[]).append((i,d))
        buckets = classes.values()
    result = []
    for seq in buckets:
        start = total = 0
        for t in range(1,len(seq)):
            step = abs(seq[t][1]-seq[t-1][1])
            if total+step>n:
                result.append(seq[start:t])
                start = t
                total = 0
            else:
                total += step
        result.append(seq[start:])
    return result


def improve(n,pairs,reverse,limit,root):
    """Return a cheaper common-rank plan, or no plan at the old limit.

    Both partitions are computed from observed requests only. No cost
    decision depends on a key value or a random running time.
    """
    best = []
    for sep in (None,64):
        groups = pieces(n,pairs,reverse,sep)
        price = len(pairs)+len(groups)*n
        if price>=limit:
            continue
        plans = []
        for group in groups:
            plan = TwoSided.build(n,group,reverse)
            assert plan.width<=2*n
            plans.append(plan)
            price += plan.extra + root(len(group)**2*plan.width**3*plan.rank,5)
            if price>=limit:
                break
        if price<limit:
            limit,best = price,plans
    return limit,best
