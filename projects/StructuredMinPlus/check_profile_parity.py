"""Independent finite checks for the fixed-cut one-bit lower bound."""
from functools import cache
from itertools import product
from math import prod
from random import Random
from time import perf_counter
import sys

from check_profile_lower import probe
from profile_parity import even_sizes, family, hard_family
from rank_bands import deterministic, verify
from rank_profile import profile


def count_uncertainty(f):
    # Enumeration is done only for tiny instances.
    return [tuple(x for x in range(1<<d) if abs(2*x.bit_count()-d)<=1)
            for d in f.lengths]


def tree(labels):
    """Exact minimax depth by subset dynamic programming for small families.

    Every varying cell has a binary alphabet. Duplicate and complemented
    columns induce the same bipartition. Constant columns ask nothing.
    """
    labels = list(labels)
    N = len(labels)
    full = (1<<N)-1
    yes = sum(y<<i for i,(y,B) in enumerate(labels))
    partitions = set()
    for col in zip(*(B for y,B in labels)):
        assert len(set(col))<=2
        bits = sum((v!=col[0])<<i for i,v in enumerate(col))
        if bits:
            partitions.add(bits)

    @cache
    def depth(P):
        if not P&yes or not P&~yes:
            return 0
        return 1+min(max(depth(P&s),depth(P&~s))
                     for s in partitions if P&s and P&~s)
    return len(partitions),depth(full)


def exact(full):
    t = perf_counter()
    visited = edges = rejected = trees = graph = 0
    triples = [(4,1,1),(2,1,2)]
    if full:
        triples += [(2,2,1),(2,1,3),(4,1,2),(6,1,1),(8,1,1)]
    for g,a,b in triples:
        r,c = 2*g*a*a*b,g*a*b*b
        for flip in (False,True):
            for odd in (0,1):
                m,n = 2*r+odd,2*c+5
                k = (m*n+(1 if flip else -2))//2
                f = family(m,n,k,g,a,b,reflect=flip)
                opts = count_uncertainty(f)
                assert prod(map(len,opts))<=512
                items = {}
                sig = None
                for w in product(*opts):
                    A = f.matrix(w)
                    x,d,S = probe(A,k)
                    i,j = next((i,j) for i,j in S if A[i][j]==x)
                    assert f.unit<x<2*f.unit and x-f.unit==i*n+1
                    bit = sum(d[:m//2])%2
                    key = (x,i,j,tuple(sorted(d)),profile(n,d),tuple(sorted(v for row in A for v in row)))
                    if sig is None:
                        sig = key
                    assert key==sig
                    items[w] = (bit,A,d,S)
                    if visited<20 or w==f.canonical:
                        entry = lambda i,j:A[i][j]
                        assert deterministic(m,n,k,entry)==(x,d)
                        alt = f.matrix(next(f.neighbors(w))[1])
                        assert not verify(m,n,k,lambda i,j:alt[i][j],x,d)
                        assert verify(m,n,k,entry,x,d)
                        rejected += 1
                    visited += 1
                for w,(bit,A,d,S) in items.items():
                    # Determine every neighbor from its two changed entries,
                    # independently of the majority-bit generator.
                    listed = {z for idx,z in f.neighbors(w)}
                    seen = set()
                    for z,(bit2,B,e,T) in items.items():
                        if len(S^T)!=2:
                            continue
                        dif = {(i,j) for i in range(m) for j in range(n)
                               if A[i][j]!=B[i][j]}
                        assert dif==S^T and not seen.intersection(dif)
                        assert z in listed and bit!=bit2
                        assert sum(i<m//2 for i,j in dif)==1
                        assert sorted(d)==sorted(e) and sum(abs(u-v) for u,v in zip(d,e))==2
                        (a1,b1),(a2,b2) = sorted(dif)
                        assert A[a1][b1]==B[a2][b2] and B[a1][b1]==A[a2][b2]
                        assert w in {v for _,v in f.neighbors(z)}
                        seen.update(dif)
                        listed.remove(z)
                        edges += 1
                    assert not listed and len(seen)==2*f.degree
                if len(items)<=128:
                    cols,value = tree((v,tuple(x for r in B for x in r))
                                      for v,B,d,S in items.values())
                    assert cols==value==f.dimension
                    trees += 1
                graph += 1
    print("parity families",graph,"vertices",visited,"directed edges",edges,
          "old proposals rejected",rejected,"exact decision trees",trees,
          f"{perf_counter()-t:.3f} s",flush=True)


def arithmetic(full):
    t = perf_counter()
    rng = Random(24122026)
    tested = total = 0
    for _ in range(100000 if full else 1200):
        m = rng.randint(2,10**rng.randint(2,14))
        n = rng.randint(2,10**rng.randint(2,14))
        k = rng.randint(1,m*n-1)
        z = rng.randint(1,m*min(k,m*n-k))
        total += 1
        if n*z<(4*(m+n))**3:
            continue
        g,a,b = even_sizes(m,n,k,z)
        I = g*a*a*b*b
        r,v = 2*g*a*a*b,z//(m*m)
        assert g%2==0 and (g-2)*z<m*m*n<=g*z<=2*m*m*n
        assert 8*n*g*a**3<=m*m<8*n*g*(a+1)**3
        assert 8*m*g*b**3<=n*n<8*m*g*(b+1)**3
        assert 4*r<=m and 8*g*a*b*b<=n
        assert 4*b<=I and 2*(256*I)**3>=n*z
        assert (m-r+1)*v>=n and a*b*b<=v
        assert (m//2-r//2)+(m-m//2-r//2)==m-r
        assert r*a*b*b<=min(k,m*n-k)
        tested += 1
    assert tested
    print("parity sizes",tested,"eligible of",total,f"{perf_counter()-t:.3f} s",flush=True)


def sample(f,word,again):
    """Stream a baseline. The slack check covers *all* incidence choices."""
    U = f.unit
    n = f.n
    prev = None
    counts = []
    bound = known = degree = bits = 0
    target = None
    public = []
    roles = {}
    for i,(row,cols) in enumerate(f.rows(word)):
        assert len(set(cols))==len(cols)
        assert all(v%U==i*n+j+1 for j,v in enumerate(row) if not 0<v<3*U)
        if prev:
            # This much slack suffices even after arbitrary two-cell changes.
            assert all(prev[j]+row[j+1]+8*U<prev[j+1]+row[j] for j in range(n-1))
        prev = row
        bits = max(bits,max(abs(v).bit_length() for v in row))
        for j,v in enumerate(row):
            if 0<v<3*U:
                public.append(v)
            if U<v<2*U:
                assert target is None and j not in cols
                target = (i,j,v)
            elif 0<v<3*U:
                assert v<U or v>2*U
        d = sum(v<2*U for v in row)
        counts.append(d)
        bound = max(bound,min(d,n-d))
        if not cols:
            continue
        assert len(cols)%2==1
        assert all(0<row[j]<3*U for j in cols)
        on = tuple(int(row[j]<U) for j in cols)
        p = sum(on)
        assert abs(2*p-len(cols))==1
        known += len(on)
        if i<f.m//2:
            roles[i] = (d,on,tuple(row[j] for j in cols))
            degree += max(p,len(cols)-p)
        else:
            left,other,values = roles.pop(i-len(f.hits))
            assert all(u+v==1 for u,v in zip(on,other,strict=True))
            assert d-left==2*p-len(cols)
            highrow = i
            lowrow = i-len(f.hits)
            for t,(u,j) in enumerate(zip(values,cols,strict=True)):
                assert sorted((u,row[j]))==[lowrow*n+t+1,2*U+highrow*n+t+1]
    assert target is not None and not roles
    assert sum(counts)==f.k and bound<=f.cap
    assert len(counts)==f.m and degree==f.degree and known==2*f.dimension
    if again:
        for (s,j),q in f.neighbors(word):
            a = f.offset+s
            b = a+len(f.hits)
            assert a<f.m//2<=b and abs(counts[a]-counts[b])==1
            assert (q[s]^word[s])==1<<j and q[s].bit_count()==f.lengths[s]-word[s].bit_count()
            f.validate(q)
    assert len(set(public))==len(public)==2*sum(f.hits)
    return target,tuple(sorted(counts)),sum(counts[:f.m//2]),bits,sorted(public)


def larger(full):
    t = perf_counter()
    rng = Random(17382027)
    cases = edges = 0
    for g,a,b in product([2,4,6] if full else [2,4],
                         range(1,6 if full else 3),range(1,6 if full else 3)):
        if g*a*a*b*b<4*b:
            continue
        m = 4*g*a*a*b+3
        n = 2*g*a*b*b+7
        for flip in (False,True):
            k = (m*n+(1 if flip else -1))//2
            f = family(m,n,k,g,a,b,reflect=flip)
            word = tuple(rng.choice(opts) for opts in count_uncertainty(f))
            x,d,p,bits,M = sample(f,word,True)
            _,w = rng.choice(list(f.neighbors(word)))
            y,e,q,_,N = sample(f,w,False)
            assert (x,d,M)==(y,e,N) and abs(p-q)==1 and 8*f.degree>=g*a*a*b*b
            cases += 1
            edges += f.degree
    print("parity sampled grids",cases,"neighbor checks",edges,
          f"{perf_counter()-t:.3f} s",flush=True)
    if full:
        for m,n,k,v in ((1024,1024,524288,512),(1536,2048,2100000,615),
                        (2048,2048,2800000,512)):
            t = perf_counter()
            f = hard_family(m,n,k,m*m*v)
            word = f.canonical
            x,d,p,bits,M = sample(f,word,True)
            _,w = next(f.neighbors(word))
            y,e,q,_,N = sample(f,w,False)
            assert (x,d,M)==(y,e,N) and abs(p-q)==1 and profile(n,d)<=m*m*v
            print("parity stream m n k v g a b I variables degree first cut parity other parity bits",
                  m,n,k,v,f.g,f.a,f.b,2*sum(f.hits),f.dimension,f.degree,p,x,p%2,q%2,bits,
                  f"{perf_counter()-t:.3f} s",flush=True)


def invalid():
    f = family(19,17,161,2,1,2)
    g = f.canonical
    bad = [lambda:even_sizes(8,8,32,256),lambda:even_sizes(1,1,0,0),
           lambda:family(19,17,161,3,1,2),lambda:family(19,17,161,2,1,2,cap=0),
           lambda:family(19,17,161,2,1,2,cap=9),lambda:family(19,17,161,2,1,3),
           lambda:family(19,17,161,2,1,1),lambda:f.validate(g[:-1]),
           lambda:f.validate(g+g),lambda:f.validate((-1,)+g[1:]),
           lambda:f.validate((True,)+g[1:]),lambda:f.validate(g[:-1]+(2,)),
           lambda:family(50,23,510,2,1,3).validate((0,)*6)]
    for fun in bad:
        try:
            fun()
        except ValueError:
            continue
        raise AssertionError("invalid parameter or word accepted")
    print("parity invalid",len(bad),flush=True)


if __name__=="__main__":
    full = "--full" in sys.argv
    exact(full)
    arithmetic(full)
    invalid()
    larger(full)
