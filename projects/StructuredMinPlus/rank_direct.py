"""Deterministic selection directly from an unsorted totally monotone matrix.

This is the explicit-tail variant of the reduction. All keys are globally
distinct and totally ordered. No geometry or batched rank oracle is needed.
The separate geometric time bound in the paper uses a published algorithm.
"""
from collections import Counter


def _minima(rows, columns, key, high):
    """SMAWK on ordered rows and columns. For maxima reverse both orders."""
    if not rows or not columns:
        raise ValueError("empty SMAWK call")
    result = {}

    def beats(i, a, b):
        return key(i,b)<key(i,a) if high else key(i,a)<key(i,b)

    # Reduce, recurse on alternate rows, then fill intervening minima
    # between the known neighbors. Keep the recursion stack explicit.
    frames = []
    r = rows
    cols = columns[::-1] if high else columns
    while r:
        keep = []
        for j in cols:
            while keep and beats(r[len(keep)-1],j,keep[-1]):
                keep.pop()
            if len(keep)<len(r):
                keep.append(j)
        frames.append((r,keep))
        r,cols = r[1::2],keep
    while frames:
        r,keep = frames.pop()
        a = 0
        for t in range(0,len(r),2):
            if t+1 == len(r):
                b = len(keep)-1
            else:
                nxt = result[r[t+1]]
                b = a
                while keep[b] != nxt:
                    b += 1
            i = r[t]
            candidate = keep[a]
            for j in range(a+1,b+1):
                if beats(i,keep[j],candidate):
                    candidate = keep[j]
            result[i] = candidate
            a = b
    return result


def _tails(rows,n,h,key,high,st):
    """First h keys per row, using minima on a binary partition of columns.

    Each record is (value,column,left,right). Only the sibling of the child
    inheriting a minimum needs to be searched after a split. Sibling lists
    are collected in the original row order and their column sets are
    disjoint at a fixed level.
    """
    assert 1<=h<=n and rows
    winners = _minima(rows,range(n),key,high)
    answer = {i:[(key(i,winners[i]),winners[i],0,n)] for i in rows}
    for level in range((n-1).bit_length() if h>1 else 0):
        jobs = {}
        work = {i:[] for i in rows}
        for i in rows:
            for v,j,a,b in answer[i]:
                if a+1==b:
                    work[i].append((v,j,a,b))
                    continue
                cut = (a+b)//2
                if j<cut:
                    own,other = (a,cut),(cut,b)
                else:
                    own,other = (cut,b),(a,cut)
                work[i].append((v,j,*own))
                jobs.setdefault(other,[]).append(i)
        assert sum(b-a for a,b in jobs)<=n
        assert sum(map(len,jobs.values()))<=h*len(rows)
        for (a,b),ids in jobs.items():
            assert all(i<j for i,j in zip(ids,ids[1:]))
            ids_to_cols = _minima(ids,range(a,b),key,high)
            st["nodes"] += 1
            for i in ids:
                j = ids_to_cols[i]
                work[i].append((key(i,j),j,a,b))
        for i in rows:
            work[i].sort(key=lambda x:x[0],reverse=high)
            del work[i][h:]
        answer = work
        if not jobs:
            break
    assert all(len(v)==h for v in answer.values())
    return {i:[(v,j) for v,j,a,b in arr] for i,arr in answer.items()}


def _expose(rows,n,h,key,st):
    """Return ordered keys with their original column numbers at both ends."""
    if not rows:
        return {}
    if 2*h>=n or 8*h>=n or len(rows)<=2:
        # Scanning is cheap when the row is short relative to h, or
        # when there are only constantly many rows.
        out = {}
        for i in rows:
            st["full_rows"] += 1
            seq = sorted(((key(i,j),j) for j in range(n)),key=lambda p:p[0])
            out[i] = seq if 2*h>=n else seq[:h]+seq[-h:]
        return out
    low = _tails(rows,n,h,key,False,st)
    high = _tails(rows,n,h,key,True,st)
    return {i:low[i]+high[i][::-1] for i in rows}


def _cut(m,n,k,tails,side):
    """One sort gives both virtual selections including all earlier rows.

    Side 0 is live or fully known. A negative sign denotes a lower
    completion. All other gaps are filled at their upper endpoint.
    """
    combined = []
    for i in range(m):
        data = tails[i]
        gap = n-len(data)
        left = len(data)//2-1
        for t,(x,_) in enumerate(data):
            a = gap if t==left else 0
            b = gap if t==left+1 else 0
            combined.append((x,i,1+(a if side[i]<=0 else b),
                              1+(b if side[i]>=0 else a)))
    combined.sort(key=lambda q:q[0])
    p = q = 0
    counts = [0]*m
    for x,i,a,b in combined:
        if p<k:
            counts[i] += a
            p += a
            if p>=k:
                lo = x
        if q<k:
            q += b
            if q>=k:
                hi = x
        if p>=k and q>=k:
            break
    assert not hi<lo
    return lo,hi,p,q,counts,len(combined)


def _attempt(m,n,k,key,U,st,first,audit):
    rows = list(range(m))
    side = [0]*m
    tails = {}
    h = 1
    while True:
        st["scales"] += 1
        if h==1:
            tails.update(first)
        else:
            assert len(rows)<=3*(U//(h//2))+1
            assert len(rows)*h <= 6*U+h
            tails.update(_expose(rows,n,h,key,st))
        lo,hi,inclusive,upper,counts,size = _cut(m,n,k,tails,side)
        st["peak_records"] = max(st["peak_records"],size)
        st["total_records"] += size
        solved = (not lo<hi and inclusive==upper==k)
        if not rows or 2*h>=n or solved:
            assert not lo<hi
            if solved and rows and 2*h<n:
                st["early"] += 1
            if inclusive!=k:
                st["ties"] += 1
                return None
            for i,f in enumerate(side):
                if f:
                    s = len(tails[i])//2
                    if ((f<0 and not lo<tails[i][s-1][0]) or
                            (f>0 and lo<tails[i][s][0])):
                        st["boundary"] += 1
                        return None
            return lo,tuple(counts),tails
        budget = U//h
        a = {i:tails[i][h-1][0] for i in rows}
        b = {i:tails[i][h][0] for i in rows}
        low = {i for i in rows if not lo<a[i]}
        high = {i for i in rows if not b[i]<hi}
        low.update(sorted((i for i in rows if lo<a[i]),key=a.__getitem__)[:budget])
        high.update(sorted((i for i in rows if b[i]<hi),key=b.__getitem__,reverse=True)[:budget])
        # The endpoint tests alone certify these rows, even if there are
        # fewer than 'budget' extra rows on either side.
        low = {i for i in low if not hi<a[i]}
        high = {i for i in high if lo<b[i]}
        if audit is not None:
            audit(U,h,rows,a,b,lo,hi,low,high,budget)
        if len(low & high)>3*budget+1:
            st["cap"] += 1
            return None
        if len(low | high)<len(rows):
            st["contradiction"] += 1
            return None
        for i in rows:
            if i not in low:
                side[i] = -1
            elif i not in high:
                side[i] = 1
        rows = [i for i in rows if not side[i]]
        h *= 2


def _payload(n,counts,tails):
    """Shorter side of each row. Include the selected side on an equal split."""
    out = []
    for i,q in enumerate(counts):
        a = tails[i]
        take = a[:q] if 2*q<=n else a[len(a)-(n-q):]
        assert len(take)==min(q,n-q)
        out.append(tuple(sorted(j for _,j in take)))
    return tuple(out)


def direct(m,n,k,key,*,compact=False,memo=True,stats=None,_initial=None,_audit=None):
    """Return (kth value, inclusive row counts) using only entry accesses.

    With compact=True return a third tuple of lists of column IDs, encoding
    selected entries if 2*d<=n and unselected entries otherwise. Each list
    is returned as a sorted tuple. All indices are zero based, k is one based.
    With memo=True cache every physical entry at most once across attempts.
    Set memo=False to use less workspace. The underscores denote test hooks.
    """
    if (any(type(q) is not int or q<1 for q in (m,n,k)) or k>m*n or not callable(key)
            or (_initial is not None and (type(_initial) is not int or _initial<0))):
        raise ValueError("dimensions, key, rank or budget")
    st = Counter()
    cache = {}
    def read(i,j):
        st["requests"] += 1
        index = i*n+j
        if memo and index in cache:
            return cache[index]
        st["probes"] += 1
        value = key(i,j)
        if memo:
            cache[index] = value
        return value
    first = _expose(list(range(m)),n,1,read,st)
    U = m+n if _initial is None else _initial
    while True:
        st["attempts"] += 1
        st["last"] = U
        ans = _attempt(m,n,k,read,U,st,first,_audit)
        if ans is not None:
            break
        assert U<m*n
        U = max(1,2*U)
    x,counts,tails = ans
    if stats is not None:
        stats.update(st)
    return (x,counts,_payload(n,counts,tails)) if compact else (x,counts)
