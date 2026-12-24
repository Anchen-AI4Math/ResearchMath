"""Independent checks for the minimum-width two-sided padding and its prices."""
from collections import Counter
from itertools import combinations,product
from random import Random
from time import perf_counter
import sys

from check_rank_direct import brute,tm_orders
from rank_chains import Chain,Label,partition,reference_common
from rank_variation import TwoSided,pieces,grid_color,variation
from rank_profile import reference_batch,profile
from rank_aligned import _Ranks,_TooExpensive,aligned


def shortest(m,n):
    """Breadth-first search in rank difference vectors.

    Each extra column can switch sides relative to the real keys at
    most once. Try every direction and switch time without using the
    claimed optimum, also tracking the smallest initial number of lows.
    Including a constant column cannot improve either optimum.
    """
    wanted = {tuple(x0-x for x in v) for x0 in range(1,n+1)
              for v in product(range(1,n+1),repeat=m-1)}
    zero = (0,)*(m-1)
    start = {zero:0}
    answer = {}
    visited = set()
    depth = 0
    moves = [(tuple(sign*int(i>=s) for i in range(m-1)),int(sign<0))
             for sign in (-1,1) for s in range(m-1)]
    while wanted:
        assert start
        for q,lows in start.items():
            if q in wanted:
                wanted.remove(q)
                answer[q] = (depth,lows)
        visited.update(start)
        if not wanted:
            break
        level = {}
        for old,b in start.items():
            for step,c in moves:
                v = tuple(i+j for i,j in zip(old,step))
                if v not in visited:
                    level[v] = min(b+c,level.get(v,depth+2))
        start = level
        depth += 1
    return answer


def optimal(full):
    start = perf_counter()
    num = states = 0
    for m,n in [(1,5),(2,6),(3,4),(4,3)]+([(5,4),(6,2)] if full else []):
        ans = shortest(m,n)
        states += len(ans)
        for v in product(range(1,n+1),repeat=m):
            c = TwoSided.build(n,list(enumerate(v)),False)
            assert (c.extra,c.rank-v[0])==ans[tuple(v[0]-x for x in v[1:])]
            assert c.extra==variation(v)
            num += 1
    print("minimum widths and first-row low counts",num,"differences",states,
          f"{perf_counter()-start:.3f} s",flush=True)


def exhaustive(full):
    start = perf_counter()
    families = matrices = comparisons = both = 0
    shapes = [(1,4),(2,3),(3,3)]+([(2,5),(3,4),(4,3)] if full else [])
    for m,n in shapes:
        for A in tm_orders(m,n):
            families += 1
            key = lambda i,j:(A[i][j],i)
            for v in product(range(1,n+1),repeat=m):
                for reverse in (False,True):
                    c = TwoSided.build(n,list(enumerate(v)),reverse)
                    mat = [[c.read(key,i,j) for j in range(c.width)] for i in range(m)]
                    assert len({(z.band,z.value) for row in mat for z in row})==m*c.width
                    assert all(sum(z.band==0 for z in row)==c.rank-q
                               for row,q in zip(mat,v,strict=True))
                    for r,t in combinations(mat,2):
                        for j,l in combinations(range(c.width),2):
                            assert not r[l]<r[j] or t[l]<t[j]
                            comparisons += 1
                    got=c.decode([sorted(row)[c.rank-1] for row in mat])
                    assert got==[(n-q if reverse else q-1,i) for i,q in enumerate(v)]
                    both += int(c.rises>0 and c.falls>0)
                    matrices += 1
    print("two-sided orders",families,"matrices",matrices,"using both blocks",both,
          "four-cell comparisons",comparisons,f"{perf_counter()-start:.3f} s",flush=True)


def inheritance(full):
    rng = Random(2913)
    t = perf_counter()
    ntrials = 1000 if full else 80
    mixed = count = split = 0
    for _ in range(ntrials):
        n = 1<<rng.randrange(4,16)
        m = rng.randint(16,450)
        depths = []
        queries = []
        for i in range(m):
            j = rng.randrange(1,n+1)
            g = j & -j
            step = 1<<rng.randrange(g.bit_length())
            depths.append(rng.randint(max(0,j-16*step+1),min(n,j+16*step-1)))
            queries.append(j)
        for high in (False,True):
            pairs = [(i,n+1-j if high else j) for i,j in enumerate(queries)]
            parts = pieces(n,pairs,high,64)
            assert sorted(x for a in parts for x in a)==pairs
            buckets = {}
            for p in parts:
                assert variation([d for i,d in p])<=n
                classes = {grid_color(queries[i]) for i,_ in p}
                assert len(classes)==1
                buckets.setdefault(classes.pop(),[]).append(p)
            for c,group in buckets.items():
                jobs = [v for a in group for v in a]
                a = [d for i,d in jobs]
                b = [depths[i] for i,d in jobs]
                assert variation(a)<=2*variation(b)<=2*variation(depths)
                assert len(group)<=1+variation(a)//n
                count += 1
                mixed += int(len(set(a))>1)
                split += len(group)-1
    print("colored buckets",count,"nonconstant",mixed,"splits",split,
          f"{perf_counter()-t:.3f} s",flush=True)


def invalid():
    c=TwoSided.build(3,[(0,3),(2,1),(3,2)],False)
    bad=[lambda:TwoSided.build(3,[],False),
         lambda:TwoSided.build(3,[(0,1),(0,3)],False),
         lambda:TwoSided.build(3,[(1,4)],False),
         lambda:TwoSided.build(3,[(1,0)],False),
         lambda:TwoSided.build(3,[(1,1)],0),
         lambda:c.read(None,0,c.width),
         lambda:c.read(None,-1,0),
         lambda:c.decode([]),
         lambda:c.decode([Label(2,(1,2),False)]*3),
         lambda:c.decode([Label(1,9,True)]*3),
         lambda:c.decode([1,2,3]),
         lambda:grid_color(0),
         lambda:aligned(1,3,1,lambda *x:None,variation=True)]
    for f in bad:
        try:
            f()
        except ValueError:
            continue
        raise AssertionError("expected a rejected plan or label")
    print("two-sided bad calls and labels rejected",len(bad),flush=True)


def random_matrix(full):
    t = perf_counter()
    rng = Random(27183)
    for z in range(240 if full else 25):
        m,n = rng.randint(1,32),rng.randint(1,70)
        xs = sorted(rng.choices(range(1,2*n),k=m))
        slopes = rng.choices(range(-n,n+1),k=n)
        offsets = rng.choices(range(-n,n+1),k=m)
        key = lambda i,j:(abs(xs[i]-j)+slopes[j]+offsets[i],i,j)
        k = rng.randint(1,m*n)
        common = reference_common(key)
        st = Counter()
        cb = reference_batch(n,key)
        answer = aligned(m,n,k,cb,common=common,stats=st,variation=True,
                         _initial=0 if z%2==0 else None)
        assert answer==brute(m,n,key,k)[:2]
        assert st["calls"]==st["general"]+st["common_calls"]+st["padded_calls"]
    print("two-sided seeded searches",z+1,f"{perf_counter()-t:.3f} s",flush=True)


def example(n,t):
    """A decreasing run inside each increasing block, with repetitions."""
    assert n%(t*t)==0
    return [n//4+i*t+t-j for i in range(t) for j in range(t)
            for _ in range(n//(t*t))]


def experiments(full):
    t0 = perf_counter()
    print("variation,n,block,lambda,V,Z,old_price,new_price,padded_calls",flush=True)
    for n,t in ([(64,2),(512,4),(2048,8),(8192,16),(32768,32)] if full else
                [(64,2),(512,4),(4096,8)]):
        d = example(n,t)
        assert variation(d)==(t-1)*(3*t-1)
        assert len(partition(list(enumerate(d))))==t
        key = lambda i,j:(j-d[i],i)
        def cb(rows,ranks,high):
            return [key(i,n-q if high else q-1) for i,q in zip(rows,ranks,strict=True)]
        def common(c):
            result = []
            for i in range(len(c.rows)):
                if isinstance(c,TwoSided):
                    left,low = c.rises,c.low_left[i]+c.low_right[i]
                else:
                    assert isinstance(c,Chain)
                    left,low = c.extra if c.left else 0,c.rank-c.ranks[i]
                result.append(c.read(key,i,left+c.rank-1-low))
            if n<=64:
                assert c.decode(result)==c.decode(reference_common(key)(c))
            return result
        def request(enable,cap):
            st=Counter()
            reader=_Ranks(n,n,cb,profile(n,d),cap,st,common,enable)
            reader.prepare(list(range(n)),n)
            got=reader.query(dict(enumerate(d)))
            assert got=={i:(-1,i) for i in range(n)}
            return st
        old=request(False,None)
        new=request(True,None)
        cost=new["peak_price"]
        assert cost<=old["peak_price"] and new["groups"]==1
        try:
            request(True,cost-1)
        except _TooExpensive:
            pass
        else:
            raise AssertionError("price cap ignored")
        assert request(True,cost)==new
        print("variation",n,t,t,variation(d),profile(n,d),old["peak_price"],cost,
              new["two_sided_calls"],sep=",",flush=True)
        if n>=4096:
            assert new["two_sided_calls"] and cost<old["peak_price"]
        if n<=(2048 if full else 512):
            for enabled in (False,True):
                st=Counter()
                ans=aligned(n,n,sum(d),cb,common=common,stats=st,variation=enabled)
                assert ans==((-1,n-1),tuple(d))
                print("search",n,int(enabled),st["calls"],st["two_sided_calls"],
                      st["peak_price"],st["total_price"],sep=",",flush=True)
                if enabled and n>=2048:
                    assert st["two_sided_calls"]>0
    print(f"family prices {perf_counter()-t0:.3f} s",flush=True)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    full = "--full" in sys.argv
    invalid()
    optimal(full)
    experiments(full)
    random_matrix(full)
    inheritance(full)
    exhaustive(full)
