"""Integer witnesses for the rank and level-counting lower bounds.

Rows and columns in certificates are zero based. Strict Monge uses
A[i,j]+A[i+1,j+1] < A[i,j+1]+A[i+1,j]. A positive change on one
marked cell can raise it above all other marked cells. Each certificate
specifies an ordinary finite matrix. No floating-point geometry is used.
"""
from dataclasses import dataclass


def cube_root(n):
    """Integer floor, including the endpoints of dyadic intervals."""
    if n < 0:
        raise ValueError("negative cube")
    lo, hi = 0, 1
    while hi**3 <= n:
        lo, hi = hi, 2*hi
    while lo+1 < hi:
        mid = (lo+hi)//2
        if mid**3 <= n:
            lo = mid
        else:
            hi = mid
    return lo


def parameters(m,n,k,z):
    """Choose group count, x count and slope count in the large regime."""
    if not (1 <= k <= m*n and 0 < z <= m*min(k,m*n-k)):
        raise ValueError("normalize the budget first")
    g = (m*m*n+z-1)//z
    a = cube_root(m*m//(8*n*g))
    b = cube_root(n*n//(8*m*g))
    return g,a,b


def _blocks(g,a,b,n):
    """Move each incidence grid to a different tangent of a parabola."""
    step = 16*(a+1)*(b+1)
    pts, lines = [], []
    for j in range(g):
        c = j*step
        pts.extend((c+x, -c*c-2*c*x+y) for x in range(1,a+1)
                   for y in range(1,2*a*b+1))
        lines.extend((-2*c+s, c*c-c*s+t) for s in range(1,b+1)
                     for t in range(1,a*b+1))
    # Unused columns count only as high cells before reflection.
    top = max(y for _,y in pts)
    lines.extend((0,top+j+1) for j in range(n-len(lines)))
    return pts,lines


def split_rows(p,n,total,cap):
    """Find p counts in [0,cap] or [n-cap,n] with the desired sum."""
    if not (p>=0 and n>=1 and 0<=total<=p*n and 0<=cap<=n):
        raise ValueError("profile constraint")
    # With j high rows, the feasible interval starts at j*(n-cap)
    # and has length p*cap. Take the last start at most total.
    lo = n-cap
    j = min(p,total//lo) if lo else p
    more = total-j*lo
    if more>p*cap:
        raise ValueError("infeasible padding")
    result = []
    for i in range(p):
        add = min(cap,more)
        result.append((lo if i<j else 0)+add)
        more -= add
    assert not more
    return result


def _pad(pts,lines,pad,quota,cap):
    """Prescribe exactly quota below-threshold cells across pad new rows."""
    n = len(lines)
    if not 0 <= quota <= pad*n:
        raise ValueError("padding quota")
    # Double heights first. Far enough left, distinct integral lines
    # have different heights, with a free odd level in every gap.
    lines = [(2*s,2*t) for s,t in lines]
    pts = [(x,2*y) for x,y in pts]
    coord = -2*max(abs(t) for s,t in lines)-1
    for i,d in enumerate(split_rows(pad,n,quota,cap)):
        x = coord-i
        h = sorted(s*x+t for s,t in lines)
        assert len(set(h)) == n
        pts.append((x,h[d-1]+1 if d else h[0]-1))
        quota -= d
    assert quota == 0
    return pts,lines


def _strict(pts,lines):
    """Separate coincident coordinates and parallel slopes projectively.

    Apply (x,y) -> ((Lx+y)/(L+x), Ly/(L+x)), then clear denominators
    by rounding with an explicit margin. The change from integer weights
    to distinct keys adds a separable row-plus-column term.
    """
    assert len(set(pts)) == len(pts) and len(set(lines)) == len(lines)
    m,n = len(pts),len(lines)
    bound = max(abs(v) for p in pts+lines for v in p)
    L = 16*(bound+1)**2
    pts = sorted(pts)
    lines = sorted(lines,key=lambda p:L*p[0]-p[1],reverse=True)
    for (x,y),(u,v) in zip(pts,pts[1:]):
        assert (L*x+y)*(L+u) < (L*u+v)*(L+x)
    slope = [L*s-t for s,t in lines]
    assert all(a>b for a,b in zip(slope,slope[1:]))
    unit = m*n+1
    factor = 256*L**9
    for i,(x,y) in enumerate(pts):
        row = []
        hits = []
        for j,(s,t) in enumerate(lines):
            old = s*x+t-y
            value = factor*old//((L+x)*(L*L+L*s-t))
            if not old:
                hits.append((i,j))
            else:
                assert abs(value) > 4
            row.append(unit*value+i*n+j+1)
        yield tuple(row),tuple(hits)


@dataclass(frozen=True)
class Witness:
    matrix: tuple
    marks: tuple
    unit: int
    k: int
    hard_selected: int
    reflected: bool

    def moved(self,cell):
        if cell not in self.marks:
            raise ValueError("unmarked cell")
        i,j = cell
        row = self.matrix[i]
        change = row[:j]+(row[j]+self.unit,)+row[j+1:]
        return self.matrix[:i]+(change,)+self.matrix[i+1:]


def incidence_rows(m,n,k,g,a,b,*,reflect=None,cap=None):
    """Return a row iterator, hard count, and direction of reflection."""
    if (min(m,n,k,g,a,b)<1 or k>m*n or 2*g*a*a*b>m or g*a*b*b>n):
        raise ValueError("bad dimensions")
    if reflect is None:
        reflect = 2*k > m*n
    pts, lines = _blocks(g,a,b,n)
    # Each original line has exactly a incidences and sum_x(s*x+t-1)
    # strictly lower grid levels. Count the cells at or below zero.
    r = 2*g*a*a*b
    K = g*sum(2*a*b+1-s*x-t for s in range(1,b+1)
              for t in range(1,a*b+1) for x in range(1,a+1))
    if reflect:
        pts = [(x,-y) for x,y in pts]
        lines = [(-s,-t) for s,t in lines]
        K = r*n-K+g*a*a*b*b
    pts,lines = _pad(pts,lines,m-r,k-K,n if cap is None else cap)
    return _strict(pts,lines),K,reflect


def incidence(m,n,k,g,a,b,*,reflect=None,cap=None):
    """Build an instance. Small tests can choose grid sizes independently."""
    rows,K,reflect = incidence_rows(m,n,k,g,a,b,reflect=reflect,cap=cap)
    matrix,pairs = zip(*rows)
    marks = tuple(p for row in pairs for p in row)
    assert len(marks) == g*a*a*b*b
    return Witness(matrix,marks,m*n+1,k,K,reflect)


def hard_instance(m,n,k,z):
    """Instantiate the full asymptotic choice (potentially very large)."""
    z = min(z,m*min(k,m*n-k))
    if n*z<(4*(m+n))**3:
        raise ValueError("use the base construction in the small regime")
    g,a,b = parameters(m,n,k,z)
    return incidence(m,n,k,g,a,b,cap=z//(m*m))


def base(n,profile):
    """All row and column alternatives for one multiset of contributions.

    A view is (axis,index,offset), with the offset specified after clearing
    the denominators of the fixed distinct residues. Nonzero rows come first.
    """
    if not profile or not any(profile) or not all(0<=x<=n for x in profile):
        raise ValueError("empty or infeasible profile")
    m = len(profile)
    d = sorted(profile,reverse=True)
    special = sum(x>0 for x in d)-1
    D = m+2
    B = 10*n*D
    entries,changes = [],[]
    for i,q in enumerate(d):
        if i<special:
            step = 2*(B+m-i)
            intercept = -step//2
            changes.append(("row",i,1-intercept))
        elif i==special:
            step = D
            intercept = 0
            changes.append(("row",i,1))
        else:
            step = m+1-i
            intercept = B
            # Move exactly d[special] entries of this empty row just
            # below the first entry of the special row.
            changes.append(("row",i,-(d[special]-1)*D-1-B-step*d[special]))
        entries.append([intercept+step*(j+1-q) for j in range(n)])
    for j in range(n):
        vals = [row[j] for row in entries if row[j] <= 0]
        delta = 1-max(vals) if vals else -1-entries[special][j]
        changes.append(("col",j,delta))
    unit = 8*(m*n+1)
    matrix = tuple(tuple(unit*x+i*n+j+1 for j,x in enumerate(row))
                   for i,row in enumerate(entries))
    return matrix,[(s,i,unit*d) for s,i,d in changes]


def shift(matrix,change):
    axis,p,delta = change
    return tuple(tuple(x+delta if (i if axis=="row" else j)==p else x
                       for j,x in enumerate(row)) for i,row in enumerate(matrix))

def count_base(n,profile):
    """Baseline of the indicated multiset. Alternatives may leave its class.

    Each row can be moved to one extreme. At least n/2 - 1 different
    columns can transfer a selection to a different row. If necessary
    complement the first k positions by reversing columns and values.
    """
    m = len(profile)
    if (m<2 or n<1 or min(profile)<0 or max(profile)>n
            or not 0<sum(profile)<m*n):
        raise ValueError("nonconstant counts problem required")
    flip = 2*max(profile)<n
    d = [n-t if flip else t for t in profile]
    r = d.index(max(d))
    s = next(i for i in range(m) if i!=r and d[i]<n)
    d = [t for i,t in enumerate(d) if i not in (r,s)] + [d[s],d[r]]
    C = 16*(n+1)
    unit = 8*(m*n+1)
    rows = []
    for i,t in enumerate(d):
        if i==m-1:
            seq = [2*(j+1-t)-1 for j in range(n)]
        elif i==m-2:
            seq = [2*C*(j-t) for j in range(n)]
        else:
            seq = [(2*C+2*(m-i))*(j+1-t)-(C+m-i) for j in range(n)]
        rows.append(tuple(x*unit+i*n+j+1 for j,x in enumerate(seq)))
    columns = [("col",j,4*n*unit) for j in range(d[-1]) if j!=d[-2]]
    if flip:
        rows = [tuple(-x for x in reversed(row)) for row in rows]
        columns = [("col",n-1-j,-step) for _,j,step in columns]
        d = [n-t for t in d]
    extent = 1+2*max(abs(x) for row in rows for x in row)
    k = sum(d)
    row_changes = [("row",i,-extent if t<min(k,n) else extent) for i,t in enumerate(d)]
    return tuple(rows),row_changes+columns


def threshold_base(m,n):
    """Threshold zero. One row or one column changes the answer."""
    if min(m,n)<1:
        raise ValueError("positive dimensions")
    U = m*n+1
    step = 2*(m+1)*(n+1)
    rows = tuple(tuple((step*i+1+(m-i)*j)*U+i*n+j+1
                       for j in range(n)) for i in range(m))
    row_changes = [("row",i,-max(row)-1) for i,row in enumerate(rows)]
    col_changes = [("col",j,-x-1) for j,x in enumerate(rows[0])]
    return rows,row_changes+col_changes


def count_instance(m,n,k,z):
    """For the counts-only variant put the largest incidence at rank k+1.

    All other incidences in different rows can exchange their place with
    this one. Parameters and the direction of reflection still use k.
    """
    z = min(z,m*min(k,m*n-k))
    if n*z<(4*(m+n))**3:
        raise ValueError("use the base construction in the small regime")
    g,a,b = parameters(m,n,k,z)
    return incidence(m,n,k+1,g,a,b,reflect=2*k>m*n,cap=z//(m*m))
