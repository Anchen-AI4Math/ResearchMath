"""Check the exact-cost addendum, independent of the main article's decision-tree solver.

Run with python -B -S check_exact.py in a clean extraction of Deterministic-reproduction.zip.
The only imports from the supplement are its two matrix constructors.
"""
from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import product, combinations
from math import comb, prod
from time import perf_counter
from profile_parity import family, hard_family

def stop_counts(s):
    """Number of valid strings with a given first certificate time."""
    if type(s) is not int or s<=0:
        raise ValueError("positive integer threshold required")
    return {t:2*comb(t-1,s-1) for t in range(s,2*s)}

def law(lengths):
    counts = {0:1}
    mean = F(0)
    for d in lengths:
        if type(d) is not int or d<0 or (d and d%2==0):
            raise ValueError("each length must be zero or positive odd")
        if d==0:
            continue
        s = (d+1)//2
        nxt = Counter()
        for u,v in counts.items():
            for t,w in stop_counts(s).items():
                nxt[u+t] += v*w
        counts = nxt
        mean += F(2*s*s,s+1)
    assert max(counts)==sum(lengths)
    assert F(sum(k*v for k,v in counts.items()),sum(counts.values()))==mean
    return counts,mean

def partitions(rows):
    """All informative binary queries, extracted from the raw coordinates."""
    assert rows and len({len(x) for x in rows})==1
    cuts=set()
    for col in zip(*rows,strict=True):
        assert len(set(col))<=2
        mask=sum((v!=col[0])<<i for i,v in enumerate(col))
        if mask:
            cuts.add(mask)
    return cuts

def check_tree(rows,labels,ds):
    """Independent subset DP. Minimize total external path length and
    worst depth separately. For each budget maximize the number resolved.
    No block structure is supplied to these three recurrences.
    """
    N=len(rows)
    assert N==len(labels) and len(set(rows))==N
    pos=sum(v<<i for i,v in enumerate(labels))
    cuts=partitions(rows)
    L=len(cuts)
    counts,expected=law(ds)
    assert N==sum(counts.values()) and L==sum(ds)
    @cache
    def solve(mask):
        size=mask.bit_count()
        if not (mask&pos and mask&~pos):
            return 0,0,(size,)*(L+1)
        depth=L+1
        ext=N*(L+1)
        solved=[0]*(L+1)
        for test in cuts:
            a=mask&test
            b=mask^a
            if a and b:
                dl,el,cl=solve(a)
                dr,er,cr=solve(b)
                depth=min(depth,1+max(dl,dr))
                ext=min(ext,size+el+er)
                for t in range(1,L+1):
                    solved[t]=max(solved[t],cl[t-1]+cr[t-1])
        return depth,ext,tuple(solved)
    depth,ext,resolved=solve((1<<N)-1)
    assert depth==L and F(ext,N)==expected
    assert all(resolved[t]==sum(n for u,n in counts.items() if u<=t) for t in range(L+1))
    solve.cache_clear()
    return L+1

def on_matrices():
    total=members=budgets=0
    for g,a,b in [(4,1,1),(2,1,2),(2,2,1),(2,1,3),(4,1,2),(6,1,1),(8,1,1)]:
        r,c=2*g*a*a*b,g*a*b*b
        for reflect,odd in product((False,True),(0,1)):
            m,n=2*r+odd,2*c+5
            k=(m*n+(1 if reflect else -2))//2
            f=family(m,n,k,g,a,b,reflect=reflect)
            # Enumerate words from the promise, with neither graph edges nor labels.
            opts=[[w for w in range(1<<d) if abs(2*w.bit_count()-d)<=1] for d in f.lengths]
            rows=[]
            labels=[]
            for w in product(*opts):
                A=f.matrix(w)
                row=tuple(x for line in A for x in line)
                order=tuple(sorted(row))
                assert len(set(row))==m*n and all(A[i][j]+A[i+1][j+1]<A[i+1][j]+A[i][j+1]
                         for i in range(m-1) for j in range(n-1))
                cut=order[k-1]
                cs=tuple(sum(x<=cut for x in line) for line in A)
                public=(order,row.index(cut),sorted(cs))
                if rows:
                    assert public==prior
                else:
                    prior=public
                labels.append(sum(cs[:m//2])%2)
                rows.append(row)
            budgets+=check_tree(rows,labels,f.lengths)
            members+=len(rows)
            total+=1
    assert (total,members)==(28,424)
    print("Real matrices: families",total,"members",members,"budget checks",budgets)

def symbolic():
    total=0
    for s in range(1,11):
        freq=Counter()
        for ones in combinations(range(2*s-1),s):
            freq[max(ones)+1]+=2  # complement
        assert freq==stop_counts(s)
        assert sum(freq.values())==comb(2*s,s)
        total+=sum(freq.values())
    print("Individual strings counted, including complements:",total)
    trials=[(1,),(3,),(5,),(7,),(9,),(1,3),(1,5),(3,3),(1,3,3),(3,5),(1,1,1,1)]
    ntests=0
    for ds in trials:
        groups=[[w for w in product((0,1),repeat=d) if abs(2*sum(w)-d)==1] for d in ds]
        rows=[sum(v,()) for v in product(*groups)]
        ntests+=check_tree(rows,[sum(r)%2 for r in rows],ds)
    print("Abstract products:",len(trials),"budget checks",ntests)
    bad=0
    for v in ((-1,),(2,),(4,3),(True,),(1.0,)):
        try:
            law(v)
        except ValueError:
            bad+=1
    assert bad==5 and law((0,0))==({0:1},0)
    print("Invalid lengths rejected:",bad)
    for m,n,k,v in ((1024,1024,524288,512),(1536,2048,2100000,615),(2048,2048,2800000,512)):
        f=hard_family(m,n,k,m*m*v)
        c,e=law(f.lengths)
        h=Counter(f.lengths)
        assert set(h)=={0,1,3}
        assert sum(c.values())==prod(comb(d+1,(d+1)//2) for d in f.lengths)
        assert min(c)==f.degree and max(c)==f.dimension
        assert all(F(c[f.degree+j],sum(c.values())) ==
                   F(comb(h[3],j)*2**j,3**h[3]) for j in range(h[3]+1))
        print("Parameters only",m,n,k,"singles",h[1],"triples",h[3],
              "min",min(c),"exact mean",e,"max",max(c))

if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    start=perf_counter()
    on_matrices()
    symbolic()
    print("PASS %.3f s"%(perf_counter()-start))
