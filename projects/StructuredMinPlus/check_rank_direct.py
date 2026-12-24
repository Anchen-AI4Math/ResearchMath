"""Independent checks of the deterministic, direct-access selection procedure."""
from collections import Counter
from itertools import product,permutations
from random import Random
from time import perf_counter
import sys

from rank_direct import _minima, _tails, direct
from rank_profile import profile
from check_rank_profile import interleavings


def brute(m,n,key,k):
    cells = sorted((key(i,j),i,j) for i in range(m) for j in range(n))
    x = cells[k-1][0]
    d = tuple(sum(key(i,j)<=x for j in range(n)) for i in range(m))
    z = tuple(tuple(j for j in range(n) if (key(i,j)<=x)==(2*d[i]<=n))
              for i in range(m))
    return x,d,z


def examine(m,n,k,key,*,initial=None,memo=True):
    expected = brute(m,n,key,k)
    x,d,_ = expected
    e = sorted((min(q,n-q) for q in d),reverse=True)
    bmax = max(q*(j+1) for j,q in enumerate(e))
    touched = set()
    def read(i,j):
        assert 0<=i<m and 0<=j<n
        if memo:
            assert (i,j) not in touched
        touched.add((i,j))
        return key(i,j)
    def check(guess,h,rows,a,b,l,u,L,R,cap):
        if guess>=bmax:
            assert l<=x<=u
            assert all(i in L or x<a[i] for i in rows)
            assert all(i in R or b[i]<=x for i in rows)
            assert len(L&R)<=3*cap+1
            crossed = {i for i in rows if a[i]<=x<b[i]}
            assert len(crossed)<=cap and crossed<=L&R
            assert len(L&R)<=3*cap
    st = Counter()
    actual = direct(m,n,k,read,compact=True,stats=st,memo=memo,_initial=initial,_audit=check)
    assert actual==expected
    assert st["last"] <= max(m+n,2*bmax,1)
    assert st["attempts"] == 1+sum(st[a] for a in ("cap","contradiction","ties","boundary"))
    assert st["peak_records"] <= m*n
    if memo:
        assert st["probes"]==len(touched)
    else:
        assert st["requests"]==st["probes"]
    return st


def tm_orders(m,n):
    perm = list(permutations(range(n)))
    inversions = {p:frozenset((a,b) for a in range(n)
                              for b in range(a+1,n) if p[b]<p[a]) for p in perm}
    for rows in product(perm,repeat=m):
        if all(inversions[a]<=inversions[b] for a,b in zip(rows,rows[1:])):
            yield rows


def primitive(full):
    start = perf_counter()
    cases = batches = 0
    sizes = [(2,3),(3,3),(3,4)] + ([(2,5),(4,4)] if full else [])
    for m,n in sizes:
        for table in tm_orders(m,n):
            rows = list(range(m))
            key = lambda i,j:(table[i][j],i)
            cases += 1
            for high in (True,False):
                for h in range(1,n+1):
                    goals = _tails(rows,n,h,key,high,Counter())
                    for i in range(m):
                        assert goals[i] == sorted(((key(i,j),j) for j in range(n)),
                                                 reverse=high)[:h]
                    batches += 1
    print(f"primitive orders {cases} directional batches {batches} {perf_counter()-start:.3f} s",flush=True)


def exhaustive(full):
    start = perf_counter()
    cases = ranks = 0
    for m,n in ([(1,3),(2,2),(2,3),(2,4),(3,2)] + ([(3,3)] if full else [])):
        maps = list(tm_orders(m,n))
        for ranklists in interleavings(m,n):
            for perm in maps:
                key = lambda i,j: ranklists[i][perm[i][j]]
                cases += 1
                for k in range(1,m*n+1):
                    assert direct(m,n,k,key,compact=True)==brute(m,n,key,k)
                    ranks += 1
    print(f"all strict matrices {cases} rank and payload checks {ranks} {perf_counter()-start:.3f} s",
          flush=True)


def randomized(full):
    start = perf_counter()
    rng = Random(239105)
    stats = Counter()
    for trial in range(600 if full else 40):
        m,n = rng.randint(1,38),rng.randint(1,79)
        loc = sorted(rng.choices(range(n),k=m))
        weight = rng.choices(range(-2*n,2*n),k=n)
        shift = rng.choices(range(-3*n,3*n),k=m)
        if trial%4:
            key = lambda i,j:(abs(j-loc[i])+weight[j]+shift[i],i,(-1)**trial*j)
        else:
            # Arbitrary strictly increasing row transformations can break
            # the numerical Monge property, keeping the directional orders.
            factors = rng.sample(range(1,2*m+1),m)
            key = lambda i,j:((abs(j-loc[i])+weight[j])*factors[i]+shift[i],i,j)
        k = rng.choice([1,m*n,(m*n+1)//2,rng.randint(1,m*n)])
        stats.update(examine(m,n,k,key,initial=0 if trial%3 else None,memo=bool(trial%2)))
        sub = sorted(rng.sample(range(m),rng.randint(1,m)))
        cols = sorted(rng.sample(range(n),rng.randint(1,n)))
        for rev in (False,True):
            ans = _minima(sub,cols,key,rev)
            for i in sub:
                assert ans[i]==(max if rev else min)(cols,key=lambda j:key(i,j))
    print("random",trial+1,"with subsets",dict(stats),f"{perf_counter()-start:.3f} s",flush=True)
    if full:
        assert stats["early"] and stats["cap"] and stats["boundary"]


def generated(n,d):
    # Implicit integer Monge examples. The row permutation is determined
    # by increasing distance from i, with the left column first on a tie.
    def cost(t):
        return 4*t*t+t
    def offset(i,q):
        if q==0:
            return -1
        small = min(i,n-i-1)
        if q<=2*small+1:
            delta = q//2 if q%2 else -(q//2)
        else:
            delta = (q-small-1)*(1 if i<n-i-1 else -1)
        return cost(delta)
    base = [offset(i,q) for i,q in enumerate(d)]
    return lambda i,j:(cost(j-i)-base[i],i)


def sizes(full):
    start = perf_counter()
    print("profile,n,k,H,Z,probes,requests,scales,guesses,peak_records",flush=True)
    for n in ([32,64,128,256,512,1024,2048,4096] if full else [16,32,64]):
        for label,h in [("separated",0),("one",1),("four",4),("balanced",n//2)]:
            if n>512 and label=="balanced":
                continue
            d = (h,)*(n//2)+(n-h,)*(n//2)
            key = generated(n,d)
            target = (0,n-1)
            if n<=128:
                assert brute(n,n,key,sum(d))[:2]==(target,d)
            st = Counter()
            x,q,payload = direct(n,n,sum(d),key,compact=True,stats=st)
            assert (x,q)==(target,d)
            for i,seq in enumerate(payload):
                assert len(seq)==len(set(seq))==h
                assert all(0<=j<n and (key(i,j)<=x)==(d[i]*2<=n) for j in seq)
            assert st["probes"]<=n*n
            assert st["requests"]>=st["probes"]
            print(label,n,sum(d),n*h,profile(n,d),st["probes"],st["requests"],
                  st["scales"],st["attempts"],st["peak_records"],sep=",",flush=True)
    print(f"direct probes {perf_counter()-start:.3f} s",flush=True)


def malformed():
    calls = [(0,1,1),(1,-1,1),(1,3,0),(1,1,2),(1,True,1),(2,2,True)]
    bad = [lambda x=x: direct(*x,lambda i,j:j) for x in calls]
    bad += [lambda:direct(1,1,1,None),lambda:direct(3,4,7,lambda i,j:j,_initial=-2)]
    for f in bad:
        try:
            f()
        except ValueError:
            continue
        raise AssertionError("invalid direct query")
    print("malformed calls",len(bad),flush=True)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    full = "--full" in sys.argv
    malformed()
    sizes(full)
    primitive(full)
    randomized(full)
    exhaustive(full)
