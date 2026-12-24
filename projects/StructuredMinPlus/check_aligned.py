"""Independent replay of displacement, windows, aligned search and payloads."""
from collections import Counter
from itertools import combinations_with_replacement as multisets
from math import isqrt
from random import Random
import sys
from time import perf_counter

from rank_profile import _GuessFailed,profile,reference_batch
from rank_aligned import (_Ranks,_Tails,_trial,_ceilroot,_aligned_cut,_TooExpensive,
                          aligned,aligned_direct)
from check_rank_profile import interleavings,ordered
from check_rank_direct import tm_orders,brute

REASONS = ("range","sum","boundary","nesting")


def arithmetic(full):
    start = perf_counter()
    cases = rows = 0
    lim = 10 if full else 5
    for n in range(1,lim+1):
        for m in range(1,lim+1):
            for d in multisets(range(n+1),m):
                z = profile(n,d)
                e = [min(t,n-t) for t in d]
                k = sum(d)
                H = sum(e)
                psum = 0
                rows += 1
                for h in range(1,n//2+1):
                    S = sum(t>n-h for t in d)
                    T = sum(t>=h for t in d)
                    p = sum(j>=h for j in e)
                    assert T-S==p
                    psum += p
                    assert psum**2<=4*h*z
                    err = max(abs(n*T-k),abs(n*S-k))
                    mid = (n-2*h)*p+psum
                    assert err<=mid and mid**2*h<=n*n*z and mid*h<=(n-h)*H
                    cases += 1
    for p in [3,5]:
        for i in list(range(2,400))+[10**j for j in range(3,36)]:
            for off in (-1,0,1):
                assert _ceilroot(i**p+off,p)==i+(off>0)
    print("displacement multisets",rows,"checks",cases,f"{perf_counter()-start:.3f} s",flush=True)


def audit(d,n,x):
    k = sum(d)
    def check(stage,*data):
        if stage=="endpoints":
            h,F,live,B,a,b,l,u,P,Q=data
            S = {i for i in live if d[i]>n-h}
            T = {i for i in live if d[i]>=h}
            assert S=={i for i in live if b[i]<=x}
            assert T=={i for i in live if a[i]<=x}
            assert F+len(S)==sum(t>n-h for t in d)
            assert F+len(T)==sum(t>=h for t in d)
            assert abs(n*(F+len(S))-k)<=B and abs(n*(F+len(T))-k)<=B
            assert Q<=S<=T<=P and l<=len(S)<=len(T)<=u
        elif stage=="grid":
            a,b,g,jobs=data
            bystep = {}
            for i,requests in enumerate(jobs):
                assert a[i]<=d[i]<=b[i]
                for j,w in requests:
                    assert j%g[i]==0 and abs(j-d[i])<16*g[i] and 1<=w<=g[i]
                    bystep.setdefault(g[i],set()).add(j)
            assert all(len(keys)<=33*len(set(d)) for keys in bystep.values())
        else:
            a,b=data
            assert all(l<=t<=u for t,l,u in zip(d,a,b,strict=True))
    return check


def sweep(full):
    sizes = [(1,1),(1,7),(2,1),(2,2),(2,3),(2,4),(2,5),(3,2)]
    if full:
        sizes.extend([(2,6),(2,7),(3,3),(3,4)])
    total = Counter()
    examples = {}
    start = perf_counter()
    for m,n in sizes:
        for table in interleavings(m,n):
            total["orders"] += 1
            cb = ordered(table)
            who = [0]*(m*n)
            for i,row in enumerate(table):
                for v in row:
                    who[v] = i
            d = [0]*m
            for x,i in enumerate(who):
                d[i] += 1
                z = profile(n,d)
                v = _Ranks(m,n,cb,z,None,Counter())
                assert _trial(v,x+1,audit=audit(d,n,x))==(x,tuple(d))
                total["ranks"] += 1
                if z:
                    st = Counter()
                    try:
                        result = _trial(_Ranks(m,n,cb,0,None,st),x+1)
                    except _GuessFailed:
                        why, = [q for q in REASONS if st[q]]
                        total[why] += 1
                        examples.setdefault(why,(table,x+1))
                    else:
                        assert result==(x,tuple(d))
                        total["early"] += 1
                else:
                    total["zero"] += 1
    assert sum(total[s] for s in (*REASONS,"zero","early"))==total["ranks"]
    print("aligned sweep",dict(total),f"{perf_counter()-start:.3f} s",flush=True)
    print("failed trials",examples,flush=True)


def direct(full):
    sizes = [(1,3),(2,2),(2,3),(2,4),(3,2)] + ([(3,3)] if full else [])
    cases = ranks = 0
    start = perf_counter()
    for m,n in sizes:
        orders = list(tm_orders(m,n))
        for table in interleavings(m,n):
            for perm in orders:
                key = lambda i,j:table[i][perm[i][j]]
                cases += 1
                for k in range(1,m*n+1):
                    assert aligned_direct(m,n,k,key,compact=True)==brute(m,n,key,k)
                    ranks += 1
    print("aligned direct",cases,"matrices",ranks,"with payload",f"{perf_counter()-start:.3f} s",flush=True)


def arbitrary_windows(full):
    rng = Random(42851)
    st = Counter()
    cases = 0
    start = perf_counter()
    for t in range(4500 if full else 150):
        n = rng.randint(1,140)
        m = rng.randint(1,18)
        d = [rng.randrange(n+1) for _ in range(m)]
        k = sum(d)
        if not k:
            continue
        lows = [rng.randint(0,v) for v in d]
        highs = [rng.randint(v,n) for v in d]
        if t%4==0:
            lows = [max(0,v-rng.randrange(64)) for v in d]
            highs = d.copy()
            j = rng.randrange(m)
            highs[j] = min(n,d[j]+1)
        vals = tuple(tuple((q-d[i],i) for q in range(n)) for i in range(m))
        reader = _Ranks(m,n,ordered(vals),n*m*m,None,st)
        reader.prepare(range(m),n)
        x = max(row[q-1] for row,q in zip(vals,d) if q)
        got = _aligned_cut(reader,k,lows,highs,audit(d,n,x))
        assert got==tuple(d)
        cases += 1
    assert st["no_pivot"]>0
    print("nonuniform allowed windows",cases,"missing pivot rounds",st["no_pivot"],
          f"{perf_counter()-start:.3f} s",flush=True)


def random_test(full):
    count = 560 if full else 24
    rng = Random(199780)
    start = perf_counter()
    total = Counter()
    for t in range(count):
        m,n = rng.randint(1,36),rng.randint(1,90)
        A = rng.choices(range(-n,n),k=m)
        B = rng.choices(range(-n,n),k=n)
        C = sorted(rng.choices(range(n),k=m))
        P = rng.choices(range(1,m+1),k=m)
        key = lambda i,j:((abs(j-C[i])+B[j])*P[i]+A[i],i,-j)
        k = rng.choice([1,(m*n+1)//2,m*n,rng.randint(1,m*n)])
        ans = brute(m,n,key,k)
        x,d,_ = ans
        H = sum(min(v,n-v) for v in d)
        st = Counter()
        init = 0 if t%2 else None
        assert aligned_direct(m,n,k,key,stats=st,memo=t%3>0,compact=True,_initial=init)==ans
        assert st["last"]<=max(m+n,2*H,1)
        assert st["attempts"]==1+sum(st[a] for a in REASONS)
        assert st["probes"]<=m*n if t%3 else st["probes"]==st["requests"]
        v = _Tails(m,n,key,H,Counter(),{})
        assert _trial(v,k,linear=True,audit=audit(d,n,x))==ans[:2]
        table = tuple(tuple(sorted(key(i,j) for j in range(n))) for i in range(m))
        cb = ordered(table)
        st = Counter()
        assert aligned(m,n,k,cb,stats=st,diversity=t%5>0,_initial=init)==ans[:2]
        assert st["attempts"]==1+st["budget"]+sum(st[s] for s in REASONS)
        v = _Ranks(m,n,cb,profile(n,d),None,st)
        assert _trial(v,k,audit=audit(d,n,x))==ans[:2]
        total.update(st)
    if full:
        assert all(total[s] for s in REASONS)
    print("aligned random",count,"rejections",{a:total[a] for a in REASONS},
          f"{perf_counter()-start:.3f} s",flush=True)


def cost_guards():
    # Construct an implicit family with many distinct deep ranks.
    cases = 0
    for m,n in [(257,257),(720,509),(1024,1024)]:
        d = [n//4+1+(t*131)%(n//4) for t in range(m)]
        def cb(rows,qs,rev):
            return [((n-q if rev else q-1)-d[i],i) for i,q in zip(rows,qs,strict=True)]
        stats = Counter()
        goal = (-1,m-1),tuple(d)
        assert aligned(m,n,sum(d),cb,stats=stats)==goal
        print("outer price budget",m,n,"passes",stats["passes"],"rejected groups",stats["budget"],
              "common calls",stats["common_calls"],"general calls",stats["general"],flush=True)
        cases += stats["budget"]
    assert cases>0
    def forbidden(*args):
        raise AssertionError("unpriced call")
    try:
        _Ranks(2,3,forbidden,100,1,Counter()).query({0:1,1:1})
    except _TooExpensive:
        return
    raise AssertionError("missing price bound")


def invalid():
    bad = [(1,2,0),(0,1,1),(2,2,5),(1,1,True),(-1,1,1),(True,3,3)]
    count = 0
    for f in (aligned,aligned_direct):
        jobs = [lambda s=s:f(*s,min) for s in bad]
        jobs.extend([lambda:f(1,2,1,None),lambda:f(2,2,1,min,_initial=-1)])
        if f==aligned:
            jobs.extend([lambda:aligned(1,2,1,lambda *a:[]),
                         lambda:aligned(1,2,1,lambda *a:[1,2])])
        for job in jobs:
            try:
                job()
            except ValueError:
                count += 1
                continue
            raise AssertionError("invalid input accepted")
    print("invalid aligned inputs rejected",count,flush=True)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    full = "--full" in sys.argv
    invalid()
    arithmetic(full)
    cost_guards()
    arbitrary_windows(full)
    random_test(full)
    sweep(full)
    direct(full)
