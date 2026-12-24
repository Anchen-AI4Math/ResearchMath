"""A deterministic reduction from global selection to batched row selection.

batch(rows, ranks, reverse) supplies exact one-based ranks measured from
the smaller end if reverse is False, from the larger end otherwise. Row
indices are increasing. The verifier below never assumes sorted columns.
Use reference_batch for a correctness test, not a time-bound experiment.
"""
from collections import Counter
from math import isqrt


def reference_batch(n, key):
    """Test adapter. It sorts each requested row from scratch."""
    def batch(rows, ranks, reverse):
        return [sorted((key(i,j) for j in range(n)), reverse=reverse)[q-1]
                for i, q in zip(rows, ranks, strict=True)]
    return batch


def profile(n, counts):
    """Z from true counts. Used only by the experiments, never by the search."""
    e = sorted((min(d,n-d) for d in counts), reverse=True)
    return max((d*j*j for j,d in enumerate(e,1)), default=0)


class _GuessFailed(Exception):
    pass


class _Views:
    """A list of m virtual sorted lists, specified by O(m) endpoints."""

    def __init__(self, m, n, k, batch, guess, st, audit):
        self.m, self.n, self.k = m, n, k
        self.lengths = [n]*m
        self.batch, self.guess, self.st, self.audit = batch, guess, st, audit
        self.h = [1]*m
        self.side = [0]*m  # 0 active, -1 copy lower boundary, +1 copy upper
        self.limit = [None]*m

    def query(self, mids, fill):
        """mids maps row indices to zero-based virtual positions."""
        n = self.n
        buckets = {}
        for i in mids:
            j = mids[i]
            h = self.h[i]
            if h <= j < n-h:
                direction = self.side[i] or fill
                assert direction
                j = h-1 if direction < 0 else n-h
            rev = n-j < j+1
            d = n-j if rev else j+1
            assert 1 <= d <= h
            tag = rev, (d-1).bit_length()
            buckets.setdefault(tag, []).append((i,d))
        answer = {}
        for (rev, b), pairs in buckets.items():
            rows = [i for i,d in pairs]
            ranks = [d for i,d in pairs]
            assert all(i < j for i,j in zip(rows,rows[1:]))
            r = len(rows)
            if b:
                h = 1 << (b-1)
                assert r <= 3*isqrt(self.guess//h)+1
                assert r*sum(ranks) <= 32*self.guess+2*h
            self.st["max_mass"] = max(self.st["max_mass"],r*sum(ranks))
            self.st["calls"] += 1
            self.st["accesses"] += r
            self.st["reverse_calls"] += rev
            values = self.batch(rows, ranks, rev)
            answer.update(zip(rows, values, strict=True))
        return answer

    def kth(self, fill):
        """Stable virtual kth key and sizes of the k-element prefixes.

        Split each remaining interval into at most 8 consecutive blocks.
        The rank error of weighted block maxima is bounded deterministically.
        Equal keys are ordered by row and position using stable sorting.
        """
        L, R = [0]*self.m, self.lengths.copy()
        while True:
            self.st["rounds"] += 1
            N = sum(R)-sum(L)
            rank = self.k-sum(L)
            assert 1 <= rank <= N
            blocks = []
            error = 0
            for a,b in zip(L,R):
                if a==b:
                    blocks.append([])
                    continue
                size = (b-a+7)//8
                error += size-1
                blocks.append([(min(t+size,b)-1,min(size,b-t))
                               for t in range(a,b,size)])
            assert 8*error <= N
            values = {}
            for z in range(max(map(len,blocks))):
                ask = {i:row[z][0] for i,row in enumerate(blocks) if z<len(row)}
                for i,v in self.query(ask,fill).items():
                    values[i,ask[i]] = v
            order = [(i,j,w) for i,row in enumerate(blocks) for j,w in row]
            order.sort(key=lambda p:values[p[0],p[1]])
            weight = 0
            for i,j,w in order:
                weight += w
                if weight < rank-error:
                    L[i] = j+1
                if weight >= rank:
                    value = values[i,j]
                    break
            if not error:
                L[i] = j+1
                assert sum(L) == self.k
                return value,tuple(L)
            # Exclude the first strictly later representative in each
            # row and its successors. Keep its undecided block interior.
            weight = 0
            for i,j,w in order:
                if weight >= rank:
                    R[i] = min(R[i],j)
                weight += w
            assert 4*(sum(R)-sum(L)) <= 3*N

    def run(self):
        active = list(range(self.m))
        h = 1
        while active and 2*h < self.n:
            self.st["scales"] += 1
            budget = isqrt(self.guess//h)
            lo, _ = self.kth(-1)
            hi, _ = self.kth(1)
            assert not hi < lo
            a = self.query({i:h-1 for i in active}, 0)
            b = self.query({i:self.n-h for i in active}, 0)
            left = {i for i in active if not lo < a[i]}
            right = {i for i in active if not b[i] < hi}
            left.update(sorted((i for i in active if lo < a[i]),
                               key=a.__getitem__)[:budget])
            right.update(sorted((i for i in active if b[i] < hi),
                                key=b.__getitem__, reverse=True)[:budget])
            both = left & right
            if self.audit is not None:
                self.audit(self.guess,h,active,a,b,lo,hi,left,right,budget)
            if len(both) > 3*budget+1:
                self.st["cap"] += 1
                raise _GuessFailed
            if len(left | right) < len(active):
                self.st["contradiction"] += 1
                raise _GuessFailed
            for i in active:
                if i not in left:
                    self.side[i], self.limit[i] = -1, a[i]
                elif i not in right:
                    self.side[i], self.limit[i] = 1, b[i]
                else:
                    self.h[i] = 2*h
            active = [i for i in active if i in both]
            h *= 2
        x, inclusive = self.kth(0)
        outside = self.query({i:q for i,q in enumerate(inclusive) if q<self.n},0)
        if any(not x < y for y in outside.values()):
            self.st["ties"] += 1
            raise _GuessFailed
        for d,v in zip(self.side,self.limit):
            if (d == -1 and not x < v) or (d == 1 and x < v):
                self.st["boundary"] += 1
                raise _GuessFailed
        return x, inclusive


def global_order_statistic(m, n, k, batch, *, return_counts=False,
                           stats=None, _initial=None, _audit=None):
    """Find a global key without knowing any row's contribution to rank k.

    The callback returns values in the ORIGINAL ordering, also on a reverse
    call. Keys are globally distinct. With return_counts, also give the tuple
    of row counts through the selected key. _audit and _initial are test hooks.
    """
    if (any(type(y) is not int or y < 1 for y in (m,n,k)) or k > m*n or
            not callable(batch) or
            (_initial is not None and (type(_initial) is not int or _initial < 0))):
        raise ValueError("matrix, rank, callback or guess")
    guess = (m+n)**3//n if _initial is None else _initial
    st = Counter()
    while True:
        st["guesses"] += 1
        st["last"] = guess
        try:
            x, counts = _Views(m,n,k,batch,guess,st,_audit).run()
        except _GuessFailed:
            assert guess < n*m*m
            guess = max(1,2*guess)
            continue
        if stats is not None:
            stats.update(st)
        return (x, counts) if return_counts else x

def threshold_counts(n, thresholds, batch, *, stats=None):
    """All inclusive ranks for given thresholds in the original row order.

    Probe positions 1,2,4,... from both ends on the undetermined rows.
    In the first scale that settles a row's side, stay inside the two
    exposed tails. This function requires no guessed parameter.
    """
    thresholds = tuple(thresholds)
    m = len(thresholds)
    if type(n) is not int or n<1 or not m or not callable(batch):
        raise ValueError("matrix or callback")
    st = Counter()
    d = [None]*m
    active = list(range(m))
    h = 1

    def lookup(rows, ranks, reverse):
        if not rows:
            return {}
        assert all(i<j for i,j in zip(rows,rows[1:]))
        st["calls"] += 1
        st["requests"] += len(rows)
        st["max_mass"] = max(st["max_mass"],len(rows)*sum(ranks))
        return dict(zip(rows,batch(rows,ranks,reverse),strict=True))

    def settle(rows,rev):
        # The number of true probes lies in [0,h). A high-side probe is
        # true exactly when the returned key is strictly above the threshold.
        lo,hi = dict.fromkeys(rows,0),dict.fromkeys(rows,h)
        while rows:
            work = [i for i in rows if lo[i]+1 < hi[i]]
            if not work:
                break
            mid = [(lo[i]+hi[i])//2 for i in work]
            values = lookup(work,mid,rev)
            for i,p in zip(work,mid,strict=True):
                if (thresholds[i] < values[i]) == rev:
                    lo[i] = p
                else:
                    hi[i] = p
        for i in rows:
            d[i] = n-lo[i] if rev else lo[i]

    while active:
        assert h<=n
        st["scales"] += 1
        lo = lookup(active,[h]*len(active),False)
        hi = lookup(active,[h]*len(active),True)
        left, right, more = [], [], []
        for i in active:
            if thresholds[i] < lo[i]:
                left.append(i)
            elif not thresholds[i] < hi[i]:
                right.append(i)
            else:
                more.append(i)
        settle(left,False)
        settle(right,True)
        active = more
        h = min(n,2*h)
    if stats is not None:
        stats.update(st)
    return tuple(d)

def verify_prefixes(n,k,x,counts,batch,*,stats=None):
    """Check a claimed key and row counts using fresh, correct rank queries.

    This needs only original row boundaries. No search transcript, fill
    decisions or budget estimates enter the check. The ordering on keys
    is strict and global. Equivalence under this ordering identifies keys.
    """
    d = tuple(counts)
    if (not d or type(n) is not int or n<=0 or type(k) is not int or k<=0 or
            any(type(q) is not int or not 0<=q<=n for q in d) or sum(d)!=k):
        return False
    st = Counter()
    buckets = {}
    for i,t in enumerate(d):
        for outside in (False,True):
            j = t+int(outside)
            if not 1<=j<=n:
                continue
            reverse = n+1-j < j
            p = min(n+1-j,j)
            bucket = outside,reverse,(p-1).bit_length()
            buckets.setdefault(bucket,[]).append((i,p))
    matched = False
    for (outside,rev,_),jobs in buckets.items():
        rows,ranks = map(list,zip(*jobs))
        st["calls"] += 1
        st["requests"] += len(jobs)
        st["max_mass"] = max(st["max_mass"],len(rows)*sum(ranks))
        vals = batch(rows,ranks,rev)
        for i,y in zip(rows,vals,strict=True):
            if outside != (x<y):
                return False
            if not outside and not y<x:
                matched = True
    if stats is not None:
        stats.update(st)
    return matched
