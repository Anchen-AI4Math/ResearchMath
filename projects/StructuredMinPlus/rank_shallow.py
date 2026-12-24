"""An optional cheap first attempt for global selection.

Solve by one explicit pair of tails when possible. Otherwise discard
those records and use the deterministic band algorithm. No cache is
retained between the two procedures.
"""
from collections import Counter
from rank_direct import _expose
from rank_bands import deterministic


def _try(m,n,k,key,st,h):
    # Explicitly ordered tails, with each interior assigned to the
    # first position of the high tail. Do not accept a split block.
    tails = _expose(list(range(m)),n,h,key,st)
    gap = max(0,n-2*h)
    reps = [(v,i,1+(gap if a==h else 0))
            for i,row in tails.items() for a,(v,j) in enumerate(row)]
    reps.sort(key=lambda t:t[0])
    rest = k
    taken = [0]*m
    for x,i,weight in reps:
        taken[i] += weight
        rest -= weight
        if rest<=0:
            break
    if rest:
        st["split_block"] += 1
        return None
    if gap:
        for row in tails.values():
            if not x < row[h-1][0] and x < row[h][0]:
                st["inside_gap"] += 1
                return None
    st["solved"] += 1
    return x,tuple(taken)


def shallow(m,n,k,key,*,stats=None,st=None,outer=None):
    """Early certified cut followed by full deterministic fallback."""
    if (any(type(v) is not int or v<=0 for v in (m,n,k)) or k>m*n or not callable(key)):
        raise ValueError("invalid dimensions, accessor or rank")
    s = Counter() if stats is None else stats
    h = min(n,max(2,(n+m-1)//m))
    s["h"] = h
    ans = _try(m,n,k,key,s,h)
    if ans is not None:
        return ans
    s["fallback"] += 1
    return deterministic(m,n,k,key,st=st,outer=outer)
