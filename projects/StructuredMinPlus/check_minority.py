"""Check signed row representations and global ranks without trusting the producer."""
from collections import Counter
from itertools import combinations, permutations, product
from random import Random
import sys

from check_verifier import SinglePass, enumerate_orders
from minority import _plan, compact_global, compact_quotas, compact_report, expand, minority_rank
from short_seed import _prime
from stream_select import stream_global, stream_quotas
from verify_answers import check_compact


def reference(m, n, cells):
    cells = set(cells)
    ans = []
    for i in range(m):
        good = [j for j in range(n) if (i,j) in cells]
        cols = good if 2*len(good) <= n else [j for j in range(n) if (i,j) not in cells]
        ans.append((i, len(good), tuple(cols)))
    return ans


def check(m, n, key, seq, expected, **kw):
    s = Counter()
    actual = check_compact(m, n, key, SinglePass(seq), stats=s, **kw)
    assert actual == expected, (seq, kw, s)
    assert s["height"] <= n and s["blocks"] <= 2*((m+n-1)//n)
    assert s["width"] <= n*s["blocks"]+s["read"]
    assert s["row_visits"] <= m+s["read"]
    assert s["unmarked_miss"] <= 2*s["read"]
    assert s["yes"] <= s["read"]+1
    return s


def exhaustive(full):
    totals = Counter()
    for m, n in [(2,3), (2,4), (3,3)]:
        coords = list(product(range(m), range(n)))
        for tab in enumerate_orders(m, n):
            key = lambda i,j: (tab[i][j], -i, j)
            order = sorted(coords, key=lambda z: key(*z))
            for mask in range(1 << (m*n)):
                if not full and mask % 23:
                    continue
                chosen = {z for a,z in enumerate(coords) if mask >> a & 1}
                seq = reference(m, n, chosen)
                q = [d for i, d, c in seq]
                good = all(tab[i][j] < q[i] for i, j in chosen)
                best = chosen == set(order[:len(chosen)])
                cases = product(range(n+1), repeat=m) if full and (m,n)==(2,3) else [q]
                for limits in cases:
                    ok = good and list(limits) == q
                    check(m,n,key,seq,ok,hit=lambda i,j: tab[i][j] < limits[i])
                    totals["report_tests"] += 1
                    totals["report_ok"] += ok
                check(m,n,key,seq,good,quotas=q)
                check(m,n,key,seq,best,rank=len(chosen))
                totals["sets"] += 1
                totals["quota_ok"] += good
                totals["global_ok"] += best
    print("compact exhaustive", dict(totals), flush=True)
    if full:
        assert totals["report_tests"] == 74496 and totals["sets"] == 58176


def validate_plan(m, n, key, k, pilot, order, stats, start=None):
    def oracle(height, width, entry, request):
        return sorted(entry(i,j) for i,j in product(range(height),range(width)))[request-1]
    q = Counter()
    low, high, a, b, length, requested = _plan(m, n, key, k, pilot, oracle, q, _start=start)
    target = key(*order[k-1])
    selected = set(order[:k])
    t = sum((i,j) not in selected for i in high for j in range(n))
    active = [key(i,j) for i,j in order if
              (key(i,j) <= a if i in low else key(i,j) >= b)]
    assert len(active) == length and active[requested-1] == target
    mismatch = sum(((i,j) in selected) != ((i,pilot) in selected) for i,j in order)
    assert t <= mismatch
    assert q["union"] <= n+4*t+2*(start or m+n)
    if start is None:
        assert q["scale_volume"] <= 12*(m+n+t)
    stats.update(q)
    return t, mismatch


def all_ranks(full):
    """Vary every cross-row order, including every feasible mixed majority."""
    totals = Counter()
    for m,n in ([(2,2), (2,3), (3,2)] if full else [(2,2)]):
        coords = list(product(range(m), range(n)))
        for perm in permutations(range(m*n)):
            key = lambda i,j: perm[i*n+j]
            if any(key(i,b) < key(i,a) and key(i+1,a) < key(i+1,b)
                   for a,b in combinations(range(n),2) for i in range(m-1)):
                continue
            totals["orders"] += 1
            order = sorted(coords, key=lambda z: key(*z))
            for k in range(1, m*n+1):
                seq = reference(m,n,order[:k])
                h = sum(len(part) for i,d,part in seq)
                costs = [validate_plan(m,n,key,k,c,order,totals,1) for c in range(n)]
                totals["pilots"] += n
                assert sum(z for _,z in costs) == sum(2*d*(n-d) for i,d,part in seq)
                space = 1 << (_prime(n)-1).bit_length()
                assert sum(costs[x%n][0] for x in range(space)) <= 4*h*space
                for c in range(n):
                    coin = Words(n,c,[0]*54)
                    assert minority_rank(m,n,key,k,rng=coin) == k-1
                    assert coin.used == 55
    print("all ranks", dict(totals), flush=True)
    assert totals["crossed"] and totals["full_tail"]
    if full:
        assert totals["full_head"] and totals["doubled"]


class Words:
    def __init__(self,n,pilot,values):
        self.values = [pilot]+values
        self.w = (_prime(n)-1).bit_length()
        self.used = 0

    def getrandbits(self,w):
        assert w == self.w+(6 if self.used and len(self.values) == 55 else 0)
        self.used += 1
        return self.values[self.used-1]


def seeded(full):
    rng = Random(76082)
    s = Counter()
    for run in range(300 if full else 25):
        m,n = rng.choice([(1,1), (1,67), (65,1), (23,18), (110,15), (50,50), (9,73), (7,2)])
        loc = sorted(rng.choices(range(2*n), k=m))
        shift = rng.choices(range(-n, n), k=m)
        offset = rng.choices(range(-n,n), k=n)
        sign = (-1)**run
        key = lambda i,j: (shift[i]+offset[j]+abs(2*j-loc[i]),sign*j,-i)
        order = sorted(product(range(m),range(n)),key=lambda z:key(*z))
        h = [rng.choice([0,1,n//2,n-1,n,rng.randrange(n+1)]) for _ in range(m)]
        want = set()
        for i in range(m):
            want.update((i,j) for j in sorted(range(n),key=lambda j:key(i,j))[:h[i]])
        hit = lambda i,j: (i,j) in want
        expected = reference(m,n,want)
        w = (_prime(n)-1).bit_length()
        for gen, args, bits, opts in [(compact_report, (m,n,key,hit),5*w, {"hit":hit}),
                                       (compact_quotas,(n,key,h),24*(w+5), {"quotas":h})]:
            st = Counter()
            seq = list(gen(*args,rng=rng,stats=st))
            assert seq == expected and st["bits"] == bits
            assert list(expand(n,seq)) == sorted(want)
            assert st["exceptions"] == sum(min(d,n-d) for d in h)
            if gen == compact_quotas:
                assert st["exceptions"] == st["enumerated"]
            assert st["selected"] == len(want)
            check(m,n,key,seq,True,**opts)
        # Input iterator with zero stretches, no length or indexing.
        assert list(stream_quotas(n,key,iter(h),rng=rng)) == sorted(want)
        for k in sorted(set([0, 1, m*n//2, m*n-1, m*n, rng.randint(0,m*n)])):
            target = order[:k]
            st = Counter()
            records = list(compact_global(m,n,key,k,rng=rng,stats=st))
            assert records == reference(m,n,target)
            assert st["bits"] == (w+54*(w+6) if k else 0)
            check(m,n,key,records,True,rank=k)
            if k:
                assert minority_rank(m,n,key,k,rng=rng) == key(*target[-1])
                validate_plan(m,n,key,k,rng.randrange(n),order,s)
            s["global"] += 1
            s["records"] += len(records)
    print("seeded matrices", run+1, "queries and plan counts", dict(s),flush=True)


def hostile(full):
    n = 64 if full else 16
    # A single column predicts every row incorrectly. All other pilots predict
    # every row correctly. The true shorter side always has length one.
    key = lambda i,j: (j-n+1 if i < n//2 else n-2-j, i, j)
    k = n*n//2
    target = sorted(product(range(n),repeat=2),key=lambda z:key(*z))[:k]
    seq = reference(n,n,target)
    assert all(len(c)==1 for i,d,c in seq)
    totals = Counter()
    for c in range(n):
        st = Counter()
        coin = Words(n,c,[0]*54)
        out = list(compact_global(n,n,key,k,rng=coin,stats=st))
        assert coin.used == 55 and seq == out and st["selected"] == k
        assert st["enumerated"] == (n*(n-1) if c == n-1 else n)
        if c == n-1:
            assert st["inversions"] == n and st["doubled"]
        totals.update(st)
    assert totals["enumerated"] == 2*n*(n-1)
    print("one hostile pilot", n, "columns, enumerated pairs, mean", totals["enumerated"],
          totals["enumerated"]/n)
    if full:
        n = 280
        k = n*n//2
        key = lambda i,j: j*n+i
        for abc in [(29,79,4),(0,0,0)]:
            coords = (0,)*4+abc+(0,)*3
            random = Words(n, 0, [x for v in coords for x in (v,0,0,0,0)]+[0]*4)
            st = Counter()
            assert minority_rank(n,n,key,k,rng=random,stats=st) == k-1
            assert random.used == 55 and st["doubled"] == 6 and st["union"] == 71680
            assert bool(st["union_fallback"]) == (abc == (0,0,0))
            print("forced union", abc, dict(st),flush=True)


def negative():
    key = lambda i,j: (j,i)
    truth = [(0,4,()), (1,3,(3,)), (2,2,(0,1)), (3,0,())]
    q = [4,3,2,0]
    hit = lambda r,j: j < q[r]
    check(4,4,key,truth,True,quotas=q)
    check(4,4,key,truth,True,hit=hit)
    assert check(4,4,key,truth,False,rank=sum(q))["reject_exchange"]
    bad = [truth[:-1], truth+[truth[-1]], [truth[1],truth[0],*truth[2:]],
           [(0,4,(0,)),*truth[1:]]]
    bad += [[*truth[:2],v,truth[-1]] for v in [
        None,(2,2),(True,2,(0,1)),(2,True,(0,)),(2,5,()),(2,-1,()),
        (2,2,(0,0)),(2,2,(1,0)),(2,2,(-1,1)),(2,2,(0,4)),(2,2,(0,True)),
        (2,2,'01'),(2,2,(2,3)),(2,2,(0,2))]]
    bad.append([truth[0],(1,3,(1,)),*truth[2:]])
    for seq in bad:
        check(4,4,key,seq,False,quotas=q)
        check(4,4,key,seq,False,hit=hit)
    # No exceptional IDs. Every listed row is locally valid. One unselected
    # early row and the last selected row force the cross-block comparison.
    m, n = 4099, 5
    seq = ((r,n if r else 0,()) for r in range(m))
    st = check(m,n,lambda i,j:(i,j),seq,False,rank=(m-1)*n)
    assert st["reject_exchange"] == 1 and st["read"] == 0
    badargs = [lambda: check_compact(1,1,key,[]),
               lambda: check_compact(1,1,key,[],rank=1,hit=hit),
               lambda: check_compact(1,1,key,[],rank=True),
               lambda: check_compact(1,1,key,[],quotas=[2]),
               lambda: list(compact_report(1,1,key,None)),
               lambda: list(compact_quotas(2,key,[True])),
               lambda: list(compact_global(2,0,key,0)),
               lambda: list(compact_global(1,1,key,2)),
               lambda: minority_rank(2,2,key,0),
               lambda: minority_rank(1,3,key,1,rng=Words(3,4,[0]*54))]
    for call in badargs:
        try:
            call()
        except ValueError:
            continue
        raise AssertionError("invalid")
    print("wrong records",2*len(bad)+2,"rejected inputs",len(badargs))


if __name__ == "__main__":
    full = "--full" in sys.argv
    negative()
    all_ranks(full)
    seeded(full)
    hostile(full)
    exhaustive(full)
