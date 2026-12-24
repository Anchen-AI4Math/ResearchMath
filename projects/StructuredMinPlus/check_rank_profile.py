"""Tests for the rank reduction. The reference oracle is intentionally simple."""
from collections import Counter
from itertools import combinations
from math import isqrt, factorial
from random import Random
import sys
from time import perf_counter

from rank_profile import _Views, _GuessFailed, global_order_statistic, profile, reference_batch


def interleavings(m, n):
    """All assignments of distinct global ranks to m labeled sorted rows."""
    def choose(labels, more):
        if more == 1:
            yield (labels,)
        else:
            for take in combinations(labels,n):
                rest = tuple(x for x in labels if x not in take)
                for tail in choose(rest,more-1):
                    yield (take,)+tail
    yield from choose(tuple(range(m*n)),m)


def ordered(table):
    def read(rows, positions, reverse):
        return [table[i][-p if reverse else p-1] for i,p in zip(rows,positions,strict=True)]
    return read


def instrument(counts, n, x):
    z = profile(n,counts)
    def audit(guess,h,active,a,b,left,right,L,R,cap):
        if guess < z:
            return
        assert left <= x <= right
        cross = {i for i in active if a[i] <= x < b[i]}
        assert cross == {i for i in active if min(counts[i],n-counts[i]) >= h}
        assert len(cross) <= cap
        assert sum(left < a[i] <= x for i in active) <= len(cross)
        assert sum(x < b[i] < right for i in active) <= len(cross)
        assert all(i in L or x < a[i] for i in active)
        assert all(i in R or b[i] <= x for i in active)
        assert cross <= L & R and len(L & R) <= 3*cap+1
    return audit


def exhaustive(m, n):
    count = Counter()
    bad = Counter()
    samples = {}
    start = perf_counter()
    for tab in interleavings(m,n):
        count["orders"] += 1
        members = [0]*(m*n)
        for i, entries in enumerate(tab):
            for x in entries:
                members[x] = i
        d = [0]*m
        oracle = ordered(tab)
        for x,row in enumerate(members):
            d[row] += 1
            z = profile(n,d)
            audit = instrument(d,n,x)
            # The smallest sufficient budget, with intermediate invariants.
            st = Counter()
            assert _Views(m,n,x+1,oracle,z,st,audit).run() == (x,tuple(d))
            count["ranks"] += 1
            # Check the rejection rules even for grossly underestimated guesses.
            if z:
                st = Counter()
                try:
                    value = _Views(m,n,x+1,oracle,0,st,None).run()
                except _GuessFailed:
                    why, = [name for name in ("boundary","cap","ties","contradiction") if st[name]]
                    bad[why] += 1
                    samples.setdefault(why,(tab,x+1))
                else:
                    assert value == (x,tuple(d))
                    count["valid_early"] += 1
            else:
                count["zero"] += 1
    assert count["orders"] == factorial(m*n)//factorial(n)**m
    assert count["ranks"] == sum(bad.values())+count["zero"]+count["valid_early"]
    print(m,n,dict(count),"failed guesses",dict(bad),f"{perf_counter()-start:.3f} s",flush=True)
    if (m,n) == (2,5):
        print("small rejection examples",samples,flush=True)
    return count,bad


def random_cases(full):
    rng = Random(24122026)
    total = Counter()
    # The outer reduction itself only needs a correct batched callback.
    for t in range(220 if full else 15):
        m,n = rng.randint(1,16),rng.randint(1,37)
        perm = list(range(m*n))
        rng.shuffle(perm)
        key = lambda i,j: perm[n*i+j]
        k = rng.randint(1,m*n)
        d = [sum(key(i,j)<k for j in range(n)) for i in range(m)]
        z = profile(n,d)
        st = Counter()
        initial = 0 if t % 2 else None
        ans = global_order_statistic(m,n,k,reference_batch(n,key),stats=st,return_counts=True,
                                     _initial=initial,_audit=instrument(d,n,k-1))
        assert ans == (k-1,tuple(d))
        assert st["last"] <= max((m+n)**3//n,2*z,1)
        assert st["guesses"] == sum(st[f] for f in ("boundary","cap","ties","contradiction"))+1
        total.update(st)
    if full:
        assert all(total[f] for f in ("boundary","cap","ties","contradiction"))
    print("permuted matrix checks", t+1, dict(total),flush=True)
    # One-direction total monotonicity with arbitrary column weights,
    # arbitrary shifts per row and systematic numerical ties.
    for t in range(90 if full else 10):
        m,n = rng.randint(2,29),rng.randint(2,27)
        loc = sorted(rng.choices(range(n),k=m))
        a,b = rng.choices(range(-n,n),k=m),rng.choices(range(-n,n),k=n)
        key = lambda i,j: (abs(loc[i]-j)+a[i]+b[j],i,(-1)**t*j)
        k = rng.choice([1,m*n//2,m*n,rng.randint(1,m*n)])
        truth = sorted(key(i,j) for i in range(m) for j in range(n))[k-1]
        d = [sum(key(i,j)<=truth for j in range(n)) for i in range(m)]
        assert global_order_statistic(m,n,k,reference_batch(n,key),
                                      _audit=instrument(d,n,truth)) == truth
    print("unsorted TM checks", t+1,flush=True)


def edge():
    calls = [lambda m=m,n=n,k=k: global_order_statistic(m,n,k,lambda *a: [])
             for m,n,k in [(1,2,0),(1,2,3),(0,0,1),(1,1,True),(-1,3,1)]]
    calls += [lambda: global_order_statistic(2,2,2,None),
              lambda: global_order_statistic(1,2,1,lambda *a: []),
              lambda: global_order_statistic(1,2,1,lambda *a: [1,2]),
              lambda: global_order_statistic(2,2,1,lambda *a: [],_initial=-1)]
    for call in calls:
        try:
            call()
        except ValueError:
            continue
        raise AssertionError("invalid argument or wrong number of rank answers")
    print("malformed inputs or responses rejected",len(calls))


def powers(full):
    # A formula gives all ranks without constructing the matrix. Each row
    # is strictly increasing, so even arbitrary values of d are realizable.
    # Global rank sum(d) is attained at the final selected key.
    print("profile,n,k,Z,requests,batches,guesses,last_budget,max_batch_mass")
    for n in ([16,32,64,128,256,512] if full else [16,32]):
        for case in ["separated","one","sparse","concentrated","balanced","skew"]:
            if case == "separated":
                a = [0]*(n//2)
            elif case == "one":
                a = [1]*(n//2)
            elif case == "sparse":
                a = [isqrt(n)]*(n//2)
            elif case == "concentrated":
                a = [n//2]*isqrt(n)+[0]*(n//2-isqrt(n))
            elif case == "balanced":
                a = [n//2]*(n//2)
            else:
                a = [max(1,n//(2*(i+1)**2)) for i in range(n//2)]
            d = a+[n-v for v in reversed(a)]
            k = sum(d)
            assert k == n*n//2
            z = profile(n,d)
            target = (-1,n-1)
            def fast(rows,ranks,reverse):
                return [((n-q if reverse else q-1)-d[i],i)
                        for i,q in zip(rows,ranks,strict=True)]
            st = Counter()
            x = global_order_statistic(n,n,k,fast,stats=st,return_counts=True,
                                       _audit=instrument(d,n,target))
            assert x == (target,tuple(d))
            assert st["max_mass"] <= max(n*n,32*st["last"]+2*n)
            print(case,n,k,z,st["accesses"],st["calls"],st["guesses"],st["last"],
                  st["max_mass"],sep=",",flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    full = "--full" in sys.argv
    edge()
    random_cases(full)
    powers(full)
    total, bad = Counter(), Counter()
    sizes = [(1,1), (1,7), (2,1), (2,2), (2,3), (2,4), (2,5), (3,2)]
    if full:
        sizes += [(2,6), (2,7), (3,3), (3,4)]
    for shape in sizes:
        a,b = exhaustive(*shape)
        total.update(a)
        bad.update(b)
    print("totals",dict(total),dict(bad))
