"""Adversarial, exhaustive and distribution-sensitive checks for the row-order index."""
from collections import Counter
from itertools import permutations
from random import Random
from time import perf_counter
import sys

from check_rank_direct import brute,tm_orders,generated
from check_rank_profile import interleavings
from rank_index import RankIndex,_at
from rank_direct import direct
from rank_aligned import aligned
from rank_profile import verify_prefixes


def measure(orders):
    old = set(zip(orders[0],orders[0][1:]))
    lost = events = 0
    for row in orders[1:]:
        now = set(zip(row,row[1:]))
        lost += len(old-now)
        events += int(old!=now)
        old = now
    return lost,events


def inversions(seq,pos):
    return sum(pos[x]>pos[y] for i,x in enumerate(seq) for y in seq[i+1:])


def displacement(full):
    start = perf_counter()
    cases = 0
    for n in range(1,9 if full else 7):
        for v in permutations(range(n)):
            D = sum(abs(i-p) for i,p in enumerate(v))
            for s in range(1,n+1):
                K = sum(inversions(list(range(j,n,s)),v) for j in range(s))
                assert s*K<=2*D
                cases += 1
    print("round-robin displacement tests",cases,f"{perf_counter()-start:.3f} s",flush=True)


def inspect(h,key):
    m,n,s = h.m,h.n,h.groups
    start = sorted(range(n),key=lambda j:key(0,j))
    final = sorted(range(n),key=lambda j:key(m-1,j))
    last = {j:p for p,j in enumerate(final)}
    changed = events = flips = 0
    for j,(rows,roots) in enumerate(h.data):
        cols = start[j::s]
        orders = [sorted(cols,key=lambda j:key(i,j)) for i in range(m)]
        A,B = measure(orders)
        K = inversions(cols,last)
        assert A<=3*K and B+1==len(rows)
        assert rows==[0]+[i for i in range(1,m) if orders[i]!=orders[i-1]]
        assert [root.until for root in roots]==rows[1:]+[m]
        assert all(root.size==len(cols) for root in roots)
        for i,root in zip(rows,roots,strict=True):
            assert [_at(root,p) for p in range(root.size)]==orders[i]
        changed += A
        events += B
        flips += K
    assert events==h.stats["transitions"]
    assert s*flips<=2*h.stats["D"]
    return changed


def root_orders(full):
    start = perf_counter()
    orders = choices = queries = 0
    shapes = [(1,4),(2,3),(3,3)]+([(3,4),(4,4),(2,5)] if full else [])
    for m,n in shapes:
        for table in tm_orders(m,n):
            orders += 1
            key = lambda i,j:(table[i][j],i)
            for s in range(1,n+1):
                h=RankIndex(m,n,key,groups=s)
                inspect(h,key)
                choices += 1
                for i in range(m):
                    for q in range(1,n+1):
                        ans = ((q-1,i),table[i].index(q-1))
                        assert h.locate(i,q)==ans==h.locate(i,n-q+1,True)
                        assert h.through(i,ans[0])==q
                        queries += 3
    print("indexed orders",orders,"group counts",choices,"queries",queries,
          f"{perf_counter()-start:.3f} s",flush=True)


def exhaustive(full):
    start = perf_counter()
    cases = tests = invalid = 0
    for m,n in ([(1,3),(2,2),(2,3),(2,4),(3,2)] + ([(3,3)] if full else [])):
        perms = list(tm_orders(m,n))
        for ranklists in interleavings(m,n):
            for perm in perms:
                key = lambda i,j:ranklists[i][perm[i][j]]
                cases += 1
                h = RankIndex(m,n,key)
                ds = [0]*m
                for k,(x,i) in enumerate(sorted((key(i,j),i)
                                              for i in range(m) for j in range(n)),1):
                    ds[i] += 1
                    d = tuple(ds)
                    assert h.select(k)==(x,d)
                    assert h.verify(k,x,d)
                    assert not h.verify(k,x+0.5,d)
                    tests += 1
                    invalid += 1
                    if m>1:
                        a = next((j for j in range(m) if j!=i and d[j]<n),None)
                        if a is not None:
                            wrong = list(d)
                            wrong[i] -= 1
                            wrong[a] += 1
                            assert not h.verify(k,x,wrong)
                            invalid += 1
    print("indexed strict matrices",cases,"rank tests",tests,"rejected",invalid,
          f"{perf_counter()-start:.3f} s",flush=True)


def wiring(rng,m,n):
    """Columns only swap in the direction allowed by total monotonicity."""
    seq = list(range(n))
    out = []
    for i in range(m):
        for _ in range(rng.randrange(1,5*n+1)):
            p = rng.randrange(n-1)
            if seq[p]<seq[p+1]:
                seq[p],seq[p+1] = seq[p+1],seq[p]
        rank = [0]*n
        for j,c in enumerate(seq):
            rank[c] = j
        out.append(rank)
    return lambda i,j:(out[i][j],i)


def random_cases(full):
    t = perf_counter()
    rng = Random(23571217)
    totals = Counter()
    for z in range(320 if full else 26):
        m,n = rng.randint(2,52),rng.randint(2,110)
        if z%3==0:
            key = wiring(rng,m,n)
        elif z%3==1:
            shift = rng.choices(range(-n,n+1),k=m)
            a = rng.choices(range(-n,n+1),k=n)
            coords = sorted(rng.choices(range(-n,2*n),k=m))
            key = lambda i,j:((coords[i]-j)**2+shift[i]+a[j],i,j)
        else:
            # Many simultaneous inversions. Equal coordinates are repeated rows.
            x = sorted(rng.choices(range(3),k=m))
            b = rng.choices(range(-2*n,2*n),k=n)
            key = lambda i,j:(b[j]-j*x[i],i,-j)
        k = rng.randint(1,m*n)
        target = brute(m,n,key,k)[:2]
        touched = set()
        def read(i,j):
            assert 0<=i<m and 0<=j<n
            if z%2:
                assert (i,j) not in touched
            touched.add((i,j))
            return key(i,j)
        num = [None,1,rng.randint(1,n),None][(z//3)%4]
        h = RankIndex(m,n,read,groups=num,queries=1 if z%5==0 else m,memo=bool(z%2))
        inspect(h,key)
        assert h.select(k)==target
        assert h.verify(k,*target)
        if z%7==0:
            assert aligned(m,n,k,h.batch,diversity=False)==target
            assert verify_prefixes(n,k,*target,h.batch)
        if z%2:
            assert len(touched)==h.stats["probes"]
        else:
            assert h.stats["requests"]==h.stats["probes"]
        totals.update(h.stats)
    assert totals["abandoned_nodes"] and totals["transitions"]
    print("indexed random cases",z+1,"with sweeps",1+z//7,
          f"{perf_counter()-t:.3f} s",flush=True)


def examples(full):
    t0 = perf_counter()
    print("index,n,family,D,A,groups,versions,build,select,explicit",flush=True)
    for n in ([64,128,512,1024] if full else [32,64]):
        d = (n//2,)*n
        for family in ("same","split","reverse","quadratic"):
            if family=="same":
                key=lambda i,j:((j*31)%n,i)
                A,D=0,0
            elif family=="split":
                key=lambda i,j:((j if i<n//2 else (j+n//2)%n),i)
                A,D=1,n*n//2
            elif family=="reverse":
                key=lambda i,j:((j if i<n//2 else n-1-j),i)
                A,D=n-1,n*n//2
            else:
                key=generated(n,d)
                D=n*n//2
                A=measure([sorted(range(n),key=lambda j:key(i,j)) for i in range(n)])[0]
            answer = ((0 if family=="quadratic" else n//2-1,n-1),d)
            if n<=128:
                assert brute(n,n,key,n*n//2)[:2]==answer
            if family!="quadratic":
                T = [sorted(range(n),key=lambda j:key(i,j)) for i in (0,n-1)]
                assert measure(T)[0]==A
            st = Counter()
            assert direct(n,n,n*n//2,key,stats=st)==answer
            h = RankIndex(n,n,key,memo=True)
            assert h.stats["D"]==D
            assert h.select(n*n//2)==answer
            print("index",n,family,D,A,h.groups,h.stats["transitions"]+h.groups,
                  h.stats["build_probes"],h.stats["probes"],st["probes"],sep=",",flush=True)
            if n<=64:
                assert aligned(n,n,n*n//2,h.batch,diversity=False)==answer
            if family=="split":
                assert h.groups==1 and h.stats["transitions"]==1
            del h
    print(f"index examples {perf_counter()-t0:.3f} s",flush=True)


def malformed():
    h=RankIndex(2,3,lambda i,j:(j,i))
    cases = [lambda:RankIndex(0,3,min),lambda:RankIndex(2,2,None),
             lambda:RankIndex(2,2,min,groups=3),lambda:RankIndex(2,2,min,queries=0),
             lambda:h.locate(-1,1),lambda:h.locate(0,4),lambda:h.locate(0,0),
             lambda:h.locate(2,1),lambda:h.locate(0,1,3),lambda:h.through(-1,0),
             lambda:h.batch([0,1],[2],True),lambda:h.select(7),lambda:h.select(0)]
    for f in cases:
        try:
            f()
        except ValueError:
            continue
        raise AssertionError("expected rejection")
    bad = [(0,0),(1,),(3,-1),(1.0,1),(True,1),(2,0),(0,2)]
    for d in bad:
        assert not h.verify(2,(0,1),d)
    print("index malformed inputs",len(cases),"bad vectors",len(bad),flush=True)


if __name__=="__main__":
    full = "--full" in sys.argv
    if not __debug__:
        raise SystemExit("Enable assertions.")
    malformed()
    examples(full)
    displacement(full)
    random_cases(full)
    root_orders(full)
    exhaustive(full)
