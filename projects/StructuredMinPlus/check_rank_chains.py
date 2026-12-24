"""Monotone subsequence grouping and padding for common-rank selection."""
from collections import Counter
from itertools import combinations_with_replacement,product,combinations
from random import Random
from time import perf_counter
import sys

from check_rank_direct import brute,tm_orders
from rank_chains import Chain,Label,partition,chain_batch,reference_common
from rank_aligned import aligned
from rank_profile import reference_batch,profile


def lengths(v):
    """Independent quadratic strict subsequence DP."""
    def solve(sign):
        out = []
        for i,c in enumerate(v):
            out.append(1+max((out[j] for j in range(i) if sign*v[j]<sign*c),default=0))
        return max(out,default=0)
    return solve(1),solve(-1)


def cover(full):
    total = batches = 0
    t = perf_counter()
    for m in range(1,9 if full else 6):
        for v in product(range(1,5),repeat=m):
            pl = partition(list(enumerate(v)))
            assert sorted(p for part in pl for p in part)==list(enumerate(v))
            assert min(lengths(v))==len(pl)
            plans = [Chain.build(4,part,False) for part in pl]
            assert all(p.left or p.extra==0 for p in plans) or all(
                not p.left or p.extra==0 for p in plans)
            total += 1
            batches += len(pl)
    print("partition vectors",total,"monotone chains",batches,f"{perf_counter()-t:.3f} s",flush=True)


def padded(full):
    t = perf_counter()
    orders = cases = cells = rectangles = 0
    dims = [(1,4),(2,3),(3,3)]+([(2,5),(3,4),(4,4)] if full else [])
    for m,n in dims:
        seq = list(combinations_with_replacement(range(1,n+1),m))
        seq.extend(s[::-1] for s in list(seq) if s[0]!=s[-1])
        for table in tm_orders(m,n):
            orders += 1
            key = lambda i,j:(table[i][j],i)
            for ranks in seq:
                for rev in (False,True):
                    c = Chain.build(n,list(enumerate(ranks)),rev)
                    assert c.rank==max(ranks) and c.width==n+max(ranks)-min(ranks)
                    mat = [[c.read(key,i,j) for j in range(c.width)] for i in range(m)]
                    assert len({(v.band,v.value) for r in mat for v in r})==m*c.width
                    assert all(sum(v.band==0 for v in r)==c.rank-q
                               for r,q in zip(mat,ranks,strict=True))
                    for x,y in combinations(mat,2):
                        for a,b in combinations(range(c.width),2):
                            assert not x[b]<x[a] or y[b]<y[a]
                            rectangles += 1
                    ans = c.decode([sorted(r)[c.rank-1] for r in mat])
                    assert ans==[(n-q if rev else q-1,i) for i,q in enumerate(ranks)]
                    cases += 1
                    cells += m*c.width
    print("padded local orders",orders,"matrices",cases,"entries",cells,
          "four-cell comparisons",rectangles,f"{perf_counter()-t:.3f} s",flush=True)


def arbitrary(full):
    rng = Random(173205)
    t = perf_counter()
    totals = Counter()
    for trial in range(260 if full else 25):
        m,n = rng.randint(2,40),rng.randint(2,80)
        shift = rng.choices(range(-2*n,2*n),k=m)
        xs = sorted(rng.choices(range(n),k=m))
        slopes = rng.choices(range(-n,n),k=n)
        scale = rng.choices(range(1,n+1),k=m)
        key = lambda i,j:((abs(xs[i]-j)+slopes[j])*scale[i]+shift[i],i,j)
        cb,common = reference_batch(n,key),reference_common(key)
        read = chain_batch(n,common)
        rows = sorted(rng.sample(range(m),rng.randint(1,m)))
        ranks = rng.choices(range(1,n+1),k=len(rows))
        for high in (False,True):
            assert read(rows,ranks,high)==cb(rows,ranks,high)
        k = rng.randint(1,m*n)
        st = Counter()
        ans = aligned(m,n,k,cb,common=common,stats=st,_initial=0 if trial%3 else None)
        assert ans==brute(m,n,key,k)[:2]
        assert st["calls"]==st["general"]+st["padded_calls"]+st["common_calls"]
        totals.update(st)
    print("seeded matrices",trial+1,"arbitrary rank batches",2*(trial+1),
          "padded calls in searches",totals["padded_calls"],f"{perf_counter()-t:.3f} s",flush=True)


def aligned_families(full):
    print("chain,n,shape,L,D,Z,padded_calls,calls,requests,passes,peak_price,sum_price",flush=True)
    for n in ([64,128,256,512,1024,2048] if full else [32,64]):
        for curve in ("increasing","decreasing","four","permuted","near","wide"):
            d = {"increasing": list(range(1,n+1)),
                 "decreasing": list(range(n,0,-1)),
                 "four": [i//4+1+(i%4)*(n//4) for i in range(n)],
                 "permuted": [(i*131)%n+1 for i in range(n)],
                 "near": [n//4+1+i//4 for i in range(n)],
                 "wide": [n//4+1+(i*131)%(n//4) for i in range(n)]}[curve]
            # The first four families have exactly the same multiset of
            # counts. The two remaining families have a second common one.
            if curve=="wide":
                assert sorted(d)==[n//4+1+i//4 for i in range(n)]
            elif curve!="near":
                assert sorted(d)==list(range(1,n+1))
            key = lambda i,j:(j-d[i],i)
            def ordinary(rows,ranks,high):
                return [key(i,n-q if high else q-1) for i,q in zip(rows,ranks,strict=True)]
            def common(c):
                # In this family the real columns are sorted in the
                # transformed order. Find the dummy prefix by binary search.
                results = []
                for i in range(len(c.rows)):
                    a,b = 0,c.extra
                    offset = 0 if c.left else n
                    while a<b:
                        z = (a+b)//2
                        if c.read(key,i,z+offset).band==0:
                            a = z+1
                        else:
                            b = z
                    j = c.rank-1-a+(c.extra if c.left else 0)
                    results.append(c.read(key,i,j))
                if n<=64:
                    assert c.decode(results)==c.decode(reference_common(key)(c))
                return results
            st = Counter()
            answer = aligned(n,n,sum(d),ordinary,common=common,stats=st)
            assert answer==((-1,n-1),tuple(d))
            L = len(partition(list(enumerate(d))))
            if curve in ("increasing","decreasing","near"):
                assert L==1
                if n>=512:
                    assert st["padded_calls"]>0
            print("chain",n,curve,L,len(set(d)),profile(n,d),st["padded_calls"],
                  st["calls"],st["requests"],st["passes"],st["peak_price"],
                  st["total_price"],sep=",",flush=True)


def invalid():
    c = Chain.build(4,[(0,1),(1,4)],False)
    bad = [lambda:Chain.build(4,[],False),lambda:Chain.build(4,[(1,1),(1,3)],True),
           lambda:Chain.build(4,[(0,2),(1,1),(2,2)],False),
           lambda:Chain.build(4,[(1,5)],False),lambda:Chain.build(4,[(1,0)],False),
           lambda:Chain.build(4,[(0,1)],1),lambda:c.read(None,0,c.width),
           lambda:c.decode([Label(0,None,False)]*2),lambda:c.decode([1,2]),
           lambda:c.decode([Label(1,4,True)]*2),lambda:c.decode([]),
           lambda:chain_batch(4,None)([1,0],[2,3],True),
           lambda:aligned(1,2,1,min,common=4)]
    for f in bad:
        try:
            f()
        except ValueError:
            continue
        raise AssertionError("invalid plan or returned key")
    print("malformed calls and padded responses rejected",len(bad),flush=True)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    start = perf_counter()
    full = "--full" in sys.argv
    invalid()
    cover(full)
    padded(full)
    arbitrary(full)
    aligned_families(full)
    print(f"chain comparisons {perf_counter()-start:.3f} s",flush=True)
