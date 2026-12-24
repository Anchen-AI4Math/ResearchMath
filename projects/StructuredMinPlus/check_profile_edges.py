"""Tests for two-sided threshold counting and validation of prefix sizes."""
from collections import Counter
from itertools import product
from random import Random
import sys
from time import perf_counter

from rank_profile import threshold_counts, verify_prefixes, profile, reference_batch


def ranks(tab):
    def lookup(rows,positions,rev):
        assert rows and all(a<b for a,b in zip(rows,rows[1:]))
        assert all(1<=p<=len(tab[i]) for i,p in zip(rows,positions,strict=True))
        return [tab[i][-p if rev else p-1] for i,p in zip(rows,positions,strict=True)]
    return lookup


def counting(full):
    a = perf_counter()
    checked = 0
    for n in range(1,14 if full else 7):
        for m in range(1,5 if full else 4):
            tab = [[(j,i) for j in range(n)] for i in range(m)]
            read = ranks(tab)
            for d in product(range(n+1),repeat=m):
                bounds = [(t-1,i) for i,t in enumerate(d)]
                st = Counter()
                assert threshold_counts(n,bounds,read,stats=st) == d
                assert st["max_mass"]<=max(m*m,2*profile(n,d))
                checked += 1
    print(f"threshold combinations {checked} {perf_counter()-a:.3f} s",flush=True)


def certificates(full):
    a = perf_counter()
    n_ok = n_bad = 0
    for m,n in ([(1,4),(2,4),(3,4),(4,4)] if full else [(1,4),(2,4),(3,2)]):
        high = [[2*(j*m+i) for j in range(n)] for i in range(m)]
        sep = [[2*(n*(m-1-i)+j) for j in range(n)] for i in range(m)]
        for tab in [high,sep]:
            rd = ranks(tab)
            for d in product(range(n+1),repeat=m):
                k = sum(d)
                if not k:
                    continue
                x = 2*(k-1)
                dd = tuple(sum(v<=x for v in row) for row in tab)
                for y in [x-2,x-1,x,x+1,x+2]:
                    st = Counter()
                    ok = verify_prefixes(n,k,y,d,rd,stats=st)
                    assert ok == (x==y and d==dd)
                    if ok:
                        assert st["max_mass"]<=max(m*m,2*profile(n,d))
                        assert st["requests"]<=2*m
                        n_ok += 1
                    else:
                        n_bad += 1
    print(f"prefix proofs accepted {n_ok} rejected {n_bad} {perf_counter()-a:.3f} s",flush=True)


def random_data(full):
    rng = Random(250992)
    for t in range(800 if full else 35):
        n,m = rng.randint(1,100),rng.randint(1,40)
        tab = [rng.sample(range(-7*n,7*n),n) for i in range(m)]
        key = lambda i,j:(tab[i][j],i,j)
        bounds = [key(i,rng.randrange(n)) if i%3==0 else
                  (rng.randint(-8*n,8*n),i,n) for i in range(m)]
        read = reference_batch(n,key)
        st = Counter()
        d = threshold_counts(n,bounds,read,stats=st)
        assert d == tuple(sum(key(i,j)<=bounds[i] for j in range(n)) for i in range(m))
        assert st["max_mass"]<=max(m*m,2*profile(n,d))
        k = rng.randint(1,m*n)
        x = sorted(key(i,j) for i in range(m) for j in range(n))[k-1]
        d = threshold_counts(n,[x]*m,read)
        assert verify_prefixes(n,k,x,d,read)
        assert not verify_prefixes(n,k,(x[0],x[1],x[2]+1),d,read)
    print("unsorted cases including numeric ties",t+1,flush=True)


def malformed():
    def no_reads(*args):
        raise AssertionError("invalid input reached the oracle")
    bad = [([],1),([0],0),([1],2),([1.0],1),([True],1),([4,-1],3),([5],5),
           ([1],True),([2],-1)]
    for d,k in bad:
        assert not verify_prefixes(4,k,4,d,no_reads)
    for n,t in ((0,[1]),(1,[]),(True,[1])):
        try:
            threshold_counts(n,t,no_reads)
        except ValueError:
            continue
        raise AssertionError("malformed count query")
    print("malformed queries or certificates rejected",len(bad)+3)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    full = "--full" in sys.argv
    malformed()
    counting(full)
    certificates(full)
    random_data(full)
