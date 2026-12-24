"""Compare two exact union selectors under the same row-query reduction."""
from collections import Counter
from math import isqrt
from random import Random
import sys

from rank_profile import _Views, _GuessFailed, reference_batch


class Weighted(_Views):
    """Use a weighted median of row middle positions, then binary searches."""

    def boundary(self, L, R, pivot, fill, inclusive):
        """Simultaneous lower or upper bound, using batch calls only."""
        lo, hi = L.copy(), R.copy()
        while True:
            mids = {i:(a+b)//2 for i,(a,b) in enumerate(zip(lo,hi)) if a < b}
            if not mids:
                return lo
            for i, v in self.query(mids,fill).items():
                if (not pivot < v) if inclusive else (v < pivot):
                    lo[i] = mids[i]+1
                else:
                    hi[i] = mids[i]

    def kth(self, fill):
        """Return the kth virtual key and the stable prefix lengths."""
        L, R = [0]*self.m, [self.n]*self.m
        while True:
            self.st["medians"] += 1
            mids = {i:(a+b)//2 for i,(a,b) in enumerate(zip(L,R)) if a < b}
            table = self.query(mids,fill)
            order = sorted(mids, key=table.__getitem__)
            total = sum(R)-sum(L)
            weight = 0
            for i in order:
                weight += R[i]-L[i]
                if 2*weight >= total:
                    pivot = table[i]
                    break
            left = self.boundary(L,R,pivot,fill,False)
            if sum(left) >= self.k:
                R = left
            else:
                right = self.boundary(L,R,pivot,fill,True)
                if sum(right) >= self.k:
                    # Retain an exact stable k-prefix, even on a tie.
                    need = self.k - sum(left)
                    for t in range(len(left)):
                        add = min(need,right[t]-left[t])
                        left[t] += add
                        need -= add
                    assert need==0 and sum(left)==self.k
                    return pivot, tuple(left)
                L = right
            assert 4*(sum(R)-sum(L)) <= 3*total


def compare(m,n,k,batch,answer,small=False):
    def search(cls):
        stats = Counter()
        guess = 0 if small else (m+n)**3//n
        while True:
            try:
                x,counts = cls(m,n,k,batch,guess,stats,None).run()
            except _GuessFailed:
                assert guess<n*m*m
                guess = max(1,2*guess)
                continue
            assert x==answer and sum(counts)==k
            return counts,guess,stats
    d,g,a = search(Weighted)
    e,h,b = search(_Views)
    assert d==e and g==h
    return a["calls"],b["calls"],a["accesses"],b["accesses"]


def powers(full):
    print("profile,n,median_calls,block_calls,median_ranks,block_ranks")
    for n in ([16,32,64,128,256,512] if full else [16,32]):
        for case in ["separated","one","sparse","concentrated","balanced","skew"]:
            if case=="separated":
                a = [0]*(n//2)
            elif case=="one":
                a = [1]*(n//2)
            elif case=="sparse":
                a = [isqrt(n)]*(n//2)
            elif case=="concentrated":
                a = [n//2]*isqrt(n)+[0]*(n//2-isqrt(n))
            elif case=="balanced":
                a = [n//2]*(n//2)
            else:
                a = [max(1,n//(2*(i+1)**2)) for i in range(n//2)]
            d = a+[n-v for v in reversed(a)]
            def lookup(rows,ranks,rev):
                return [((n-q if rev else q-1)-d[i],i)
                        for i,q in zip(rows,ranks,strict=True)]
            print(case,n,*compare(n,n,sum(d),lookup,(-1,n-1)),sep=",",flush=True)


def random_test(full):
    rng = Random(24122026)
    jobs = 220 if full else 15
    observed = []
    for t in range(jobs):
        m,n = rng.randint(1,16),rng.randint(1,37)
        perm = list(range(m*n))
        rng.shuffle(perm)
        key = lambda i,j: perm[n*i+j]
        k = rng.randint(1,m*n)
        observed.append(compare(m,n,k,reference_batch(n,key),k-1,t%2))
    print("shuffled",jobs,*map(sum,zip(*observed)),sep=",",flush=True)
    print("fewer / equal / more block calls",
          sum(a>b for a,b,_,_ in observed),sum(a==b for a,b,_,_ in observed),
          sum(a<b for a,b,_,_ in observed),flush=True)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    full = "--full" in sys.argv
    powers(full)
    random_test(full)
