"""Ragged lists, defined-cell masks, adaptive bounds and invalid proposals."""
from collections import Counter
from itertools import combinations,product
from math import factorial,prod
from random import Random
import sys
from time import perf_counter

from rank_intervals import (Layout, _Ragged, _GuessFailed, interval_select,
                            reference_oracle, verify_interval_counts)


def summary(lengths,counts):
    e = sorted((min(c,n-c) for n,c in zip(lengths,counts,strict=True)),reverse=True)
    return (max((d*i*i for i,d in enumerate(e,1)),default=0),
            max((d*i for i,d in enumerate(e,1)),default=0),sum(e))


def witness(x,d):
    def audit(stage,view,*data):
        if stage=="bounds":
            groups,E,lo,hi=data
            assert lo<=x<=hi
            gap = 0
            for (h,W),ids in groups.items():
                for i in ids:
                    n = view.lengths[i]
                    assert W<=n-2*h<2*W
                    if h<=min(d[i],n-d[i]):
                        gap += n-2*h
            assert gap<=E
            for j,(s,y) in enumerate(zip(view.side,view.limit)):
                if s<0:
                    assert x<y and d[j]<view.h[j]
                if s>0:
                    assert y<=x and d[j]>view.lengths[j]-view.h[j]
        else:
            ids,h,W,c,a,b,lo,hi,L,R = data
            crossing = {i for i in ids if a[i]<=x<b[i]}
            assert crossing=={i for i in ids if h<=d[i]<=view.lengths[i]-h}
            assert len(crossing)<=c and crossing<=L & R
            assert sum(lo<a[i]<=x for i in ids)<=c
            assert sum(x<b[i]<hi for i in ids)<=c
            assert len(L & R)<=3*c+1
            assert all(i in L or x<a[i] for i in ids)
            assert all(i in R or b[i]<=x for i in ids)
    return audit


def naive_counterexample():
    table = [(1,2,3),(4,5,6),(0,*range(7,15))]
    k = 7
    x = sorted(v for row in table for v in row)[k-1]
    d = tuple(sum(v<=x for v in row) for row in table)
    assert x==6 and d==(3,3,1) and summary((3,3,9),d)==(1,1,1)
    lo = sorted(v for row in table for v in [row[0]]*(len(row)-1)+[row[-1]])[k-1]
    hi = sorted(v for row in table for v in [row[0]]+[row[-1]]*(len(row)-1))[k-1]
    assert (lo,hi)==(0,6)
    assert sum(lo<row[0]<=x for row in table)==2>1
    # Taking just one extra would freeze the second list at its low end.
    layout = Layout(3,[[(i,i+1)] for i,row in enumerate(table) for _ in row])
    key = lambda i,j:table[i][j-3*i]
    for options in (dict(key=key),dict(batch=reference_oracle(key))):
        st = Counter()
        assert interval_select(layout,k,**options,_initial=1,stats=st,
                               _audit=witness(x,d))==(x,d)
        assert st["attempts"]==1
    print("unequal width witness",k,x,d,lo,hi)


def orders(lens,labels):
    if len(lens)==1:
        yield (labels,)
        return
    for choice in combinations(labels,lens[0]):
        for rest in orders(lens[1:],tuple(i for i in labels if i not in choice)):
            yield (choice,)+rest


def exhaustive(full):
    total = Counter()
    start = perf_counter()
    for m,maxlen,bound in ((2,6,12),(3,5,9)):
        if not full:
            maxlen,bound = 4,6
        for lens in product(range(1,maxlen+1),repeat=m):
            n = sum(lens)
            if n>bound or min(lens)==max(lens):
                continue
            layout = Layout(m,[[(i,i+1)] for i,width in enumerate(lens) for _ in range(width)])
            assert tuple(layout.lengths)==lens
            offsets = [sum(lens[:i]) for i in range(m)]
            total["shapes"] += 1
            number = 0
            for table in orders(lens,tuple(range(n))):
                number += 1
                owner = [None]*n
                for i,row in enumerate(table):
                    for v in row:
                        owner[v] = i
                d = [0]*m
                key = lambda i,j:table[i][j-offsets[i]]
                batch = lambda r,rows,qs,rev:[table[i][-q if rev else q-1]
                                              for i,q in zip(rows,qs,strict=True)]
                for x,i in enumerate(owner):
                    d[i] += 1
                    z,b,_ = summary(lens,d)
                    total["ranks"] += 1
                    for U,cb in ((z,batch),(b,None)):
                        st = Counter()
                        v = _Ragged(layout,x+1,cb,key,U,st,witness(x,d))
                        assert v.run()==(x,tuple(d))
                        if U>0:
                            s = Counter()
                            try:
                                ans = _Ragged(layout,x+1,cb,key,0,s,None).run()
                            except _GuessFailed:
                                why, = [j for j in ("boundary","cap","ties","contradiction") if s[j]]
                                total[why] += 1
                            else:
                                assert ans==(x,tuple(d))
                                total["correct_early"] += 1
                        else:
                            total["zero"] += 1
            assert number==factorial(n)//prod(factorial(t) for t in lens)
            total["orders"] += number
    assert sum(total[j] for j in ("correct_early","zero","cap","ties","boundary","contradiction"))==2*total["ranks"]
    print("unequal lengths",dict(total),f"{perf_counter()-start:.3f} s",flush=True)


def domains(m,n,defined):
    for j in range(n):
        runs = []
        a = None
        for i in range(m+1):
            if i<m and (i,j) in defined:
                if a is None:
                    a = i
            elif a is not None:
                runs.append((a,i))
                a = None
        yield runs


def piece_check(m,n,table,ranks,total,*,retry=False):
    runs = tuple(domains(m,n,table))
    layout = Layout(m,runs)
    positions = [(i,j) for rect in layout.rects
                 for i in range(rect.lo,rect.hi) for j in rect.columns]
    assert len(positions)==len(table)==layout.size and set(positions)==table.keys()
    total["masks"] += 1
    if max(map(len,runs))<=1:
        total["intervals"] += 1
    def key(i,j):
        assert (i,j) in table
        return table[i,j]
    oracle = reference_oracle(key)
    ordered = sorted(table.values())
    for k in ranks:
        x = ordered[k-1]
        d = tuple(sum(v<=x for (r,j),v in table.items() if r==i) for i in range(m))
        parts = tuple(sum(table[i,j]<=x for j in rect.columns)
                      for rect in layout.rects for i in range(rect.lo,rect.hi))
        assert layout.aggregate(parts)==d
        z,b,H = summary(layout.totals,d)
        zz,bb,HH = summary(layout.lengths,parts)
        assert zz<=4*layout.rho*z and HH<=H and bb<=HH
        for U,options in [(zz,dict(batch=oracle)),(bb,dict(key=key))]:
            st = Counter()
            sol = interval_select(layout,k,**options,_initial=U,
                                  _audit=witness(x,parts),stats=st)
            assert st["attempts"]==1 and sol==(x,d)
            total["steps"] += st["steps"]
            total["nodes"] += st["nodes"]
            if retry:
                st = Counter()
                assert interval_select(layout,k,**options,_initial=0,stats=st)==sol
                total["retries"] += st["attempts"]-1
        total["ranks"] += 1
        assert verify_interval_counts(layout,k,x,d,oracle)
        # A nonkey cut with the exact same counts, on numeric instances.
        if type(x) is int:
            assert not verify_interval_counts(layout,k,x+.25,d,oracle)
            total["nonkeys"] += 1
        if k<len(table):
            assert not verify_interval_counts(layout,k,ordered[k],d,oracle)
            total["bad_keys"] += 1
        if k>=2:
            assert not verify_interval_counts(layout,k,ordered[k-2],d,oracle)
            total["bad_keys"] += 1
        for i,t in enumerate(d):
            for j,v in enumerate(d):
                if i!=j and t>0 and v<layout.totals[j]:
                    f = list(d)
                    f[i] -= 1
                    f[j] += 1
                    assert not verify_interval_counts(layout,k,x,f,oracle)
                    total["bad_counts"] += 1
                    break
            else:
                continue
            break


def masks(full):
    # At the last row any completion must have c2<c1<c0, yet c0<c2.
    impossible = {(0,0):2,(0,1):1,(1,1):4,(1,2):3,(2,0):5,(2,2):6}
    tot = Counter()
    piece_check(3,3,impossible,range(1,7),tot)
    print("noncompletable example",dict(tot))
    start = perf_counter()
    for m,n in ([(3,3),(4,3),(3,4)] if full else [(3,3)]):
        tot = Counter()
        for mask in range(1,1<<(m*n)):
            defined = {(i,j):(m*n)*((i-j)**2+3*((i+1)%3)-((j+2)%3))+i*n+j
                       for i in range(m) for j in range(n) if (mask>>(i*n+j))&1}
            piece_check(m,n,defined,range(1,len(defined)+1),tot)
        assert tot["masks"]==(1<<(m*n))-1 and tot["ranks"]==m*n*(1<<(m*n-1))
        assert tot["intervals"]==(1+m*(m+1)//2)**n-1
        print("masks",m,n,dict(tot),f"{perf_counter()-start:.3f} s elapsed",flush=True)


def larger(full):
    rng = Random(112376)
    tot = Counter()
    for t in range(320 if full else 16):
        m,n = rng.randint(3,28),rng.randint(9,68)
        a,b = [rng.randrange(-n,n) for i in range(m)],[rng.randrange(-n,n) for j in range(n)]
        costs = [((i-j)**2+a[i]+b[j],i,-j) for i in range(m) for j in range(n)]
        if t%3==0:
            shape = {(i,j) for i in range(m) for j in range(n) if rng.random()<.67}
        else:
            shape = set()
            for j in range(n):
                l,u = sorted(rng.sample(range(m+1),2)) if t%3==1 else (0,m)
                if t%3==2 and j%4==0:
                    l,u = sorted(rng.sample(range(m+1),2))
                shape.update((i,j) for i in range(l,u))
        table = {(i,j):costs[i*n+j] for i,j in shape}
        k = rng.randint(1,len(table))
        piece_check(m,n,table,[k],tot,retry=True)
        if t%16==0:
            layout = Layout(m,domains(m,n,table))
            key = lambda i,j:table[i,j]
            assert interval_select(layout,k,key=key)==interval_select(layout,k,batch=reference_oracle(key))
    if full:
        assert tot["nodes"]>0 and tot["retries"]>0
    print("large partial matrices",dict(tot),flush=True)


def invalid():
    d = Layout(3,[[(0,2)],[],[(1,3)]])
    st = Layout(1,[[]])
    bad = [lambda t=t:Layout(3,[t]) for t in
           [[(-1,2)],[(0,4)],[(1,1)],[(2,0)],[(0,2),(1,2)],[(2,3),(0,1)],[(0,True)]]]
    bad.extend([lambda:Layout(0,[]),lambda:interval_select(st,1,key=min),
                lambda:interval_select(d,0,key=min),lambda:interval_select(d,5,key=min),
                lambda:interval_select(d,1),lambda:interval_select(d,1,key=min,batch=min),
                lambda:interval_select(d,1,batch=lambda *a:[]),
                lambda:interval_select(d,1,batch=lambda *a:[1]*5),
                lambda:interval_select(d,1,key=min,_initial=-1)])
    for op in bad:
        try:
            op()
        except ValueError:
            continue
        raise AssertionError("malformed entry")
    mistakes = [(),(1,1),(1,True,0),(-1,2,1),(2,0,0),(1,1,1)]
    for v in mistakes:
        assert not verify_interval_counts(d,2,0,v,None)
    print("malformed inputs rejected",len(bad)+len(mistakes),flush=True)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    start = perf_counter()
    full = "--full" in sys.argv
    invalid()
    naive_counterexample()
    masks(full)
    larger(full)
    exhaustive(full)
    print("interval checks passed",f"{perf_counter()-start:.3f} s")
