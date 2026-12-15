"""Finite integer min-plus convolution with arbitrary point outliers.

Unit-cost operation count in RESULTS.md. Fraction is used for exact arithmetic,
not for speed. No network, external data, or third-party dependencies.
"""

from fractions import Fraction


def repair(v):
    """Return an exact convex completion and a sorted list of exceptions."""
    if not v:
        raise ValueError("nonempty sequences required")
    stack = []
    for k in range(len(v)):
        stack.append(k)
        if len(stack) >= 3:
            i, j, k = stack[-3:]
            if (v[j] - v[i]) * (k - j) > (v[k] - v[j]) * (j - i):
                del stack[-3:]  # the rest is a prefix of a valid stack
    keep = [False] * len(v)
    for i in stack:
        keep[i] = True
    holes = [i for i in range(len(v)) if not keep[i]]
    if len(stack) < 2:
        return [v[stack[0]] if stack else 0] * len(v), holes
    c = []
    p = 0
    for i in range(len(v)):
        if p + 2 < len(stack) and i >= stack[p + 1]:
            p += 1
        l, r = stack[p:p + 2]
        c.append(v[l] + Fraction((v[r] - v[l]) * (i - l), r - l))
    return c, holes


def jumps(n, holes):
    """Maps an invalid index to just outside its maximal invalid run."""
    back, ahead = list(range(n)), list(range(n))
    for i in holes:
        back[i] = back[i - 1] if i else -1
    for i in reversed(holes):
        ahead[i] = ahead[i + 1] if i + 1 < n else n
    return back, ahead


def clean(a, b, ca, cb, x, y, out):
    prev_a, next_a = jumps(len(a), x)
    prev_b, next_b = jumps(len(b), y)
    pivot = 0
    alternations = 0
    for t in range(len(out)):
        lo, hi = max(0, t + 1 - len(b)), min(t, len(a) - 1)
        if t and (t - pivot == len(b) or
                  (pivot + 1 < len(a) and
                   ca[pivot + 1] - ca[pivot] < cb[t - pivot] - cb[t - pivot - 1])):
            pivot += 1
        for ja, jb in ((prev_a, next_b), (next_a, prev_b)):
            i = pivot
            moved = False
            while lo <= i <= hi:
                j = t - i
                if ja[i] != i:
                    i = ja[i]
                elif jb[j] != j:
                    i = t - jb[j]
                else:
                    out[t] = min(out[t], a[i] + b[j])
                    break
                alternations += int(moved)
                moved = True
    assert alternations <= 2 * len(x) * len(y)
    return alternations


def prefixes(x, a, c, queries, out, flip):
    """Answer dyadic-half prefix queries by sweeping their envelope versions.

    Reversing columns and output rows together handles suffixes. Queries
    (half start, inclusive end, t) use transformed columns and original t.
    """
    last = len(out) - 1
    if flip:
        x = x[::-1]
        queries.reverse()

    def value(row, col):
        i = x[col]
        j = (last - row if flip else row) - i
        if 0 <= j < len(c):
            return a[i] + c[j]
        if len(c) == 1:
            return a[i] + c[0]
        if j < 0:
            return a[i] + c[0] + j * (c[1] - c[0])
        return a[i] + c[-1] + (j - len(c) + 1) * (c[-1] - c[-2])

    groups = [[] for _ in x]
    for l, r, t in queries:
        groups[l].append((r, t))
    for l, group in enumerate(groups):
        if not group:
            continue
        by_end = [[] for _ in range(max(r for r, _ in group) - l + 1)]
        for r, t in group:
            by_end[r - l].append(t)
        env = []
        for r in range(l, l + len(by_end)):
            # For increasing rows, the new column beats the old one on a tail.
            while env and value(env[-1][0], r) <= value(*env[-1]):
                env.pop()
            if not env:
                env.append((0, r))
            elif value(last, r) <= value(last, env[-1][1]):
                lo, hi = env[-1][0], last
                while hi - lo > 1:
                    mid = (lo + hi) // 2
                    if value(mid, r) <= value(mid, env[-1][1]):
                        hi = mid
                    else:
                        lo = mid
                env.append((hi, r))
            p = 0
            for t in by_end[r - l]:
                row = last - t if flip else t
                while p + 1 < len(env) and env[p + 1][0] <= row:
                    p += 1
                out[t] = min(out[t], value(row, env[p][1]))


def mixed(a, b, x, y, cb, out):
    if not x:
        return
    blocked = [[] for _ in out]
    for k, i in enumerate(x):
        for j in y:
            blocked[i + j].append(k)
    right, left = [], []

    def query(l, r, t):
        if l > r:
            return
        if l == r:
            out[t] = min(out[t], a[x[l]] + b[t - x[l]])
            return
        shift = (l ^ r).bit_length() - 1
        mid = (r >> shift) << shift
        right.append((mid, r, t))
        left.append((len(x) - mid, len(x) - 1 - l, t))

    lo, end = 0, 0
    for t, excluded in enumerate(blocked):
        while end < len(x) and x[end] <= t:
            end += 1
        while lo < end and x[lo] <= t - len(b):
            lo += 1
        start = lo
        for k in excluded:
            query(start, k - 1, t)
            start = k + 1
        query(start, end - 1, t)
    prefixes(x, a, cb, right, out, False)
    prefixes(x, a, cb, left, out, True)


def validated(v, witness):
    if witness is None:
        return repair(v)
    c, bad = witness
    if not v or len(c) != len(v):
        raise ValueError("wrong completion length")
    if any(2 * c[i] > c[i - 1] + c[i + 1] for i in range(1, len(v) - 1)):
        raise ValueError("non-convex completion")
    p = 0
    for i in range(len(v)):
        if p < len(bad) and bad[p] == i:
            p += 1
        elif v[i] != c[i]:
            raise ValueError("unmarked discrepancy")
    if p != len(bad):
        raise ValueError("expected unique, increasing, in-range indices")
    return c, bad


def solve(a, b, ra=None, rb=None):
    """Check optional (completion, sorted exceptions) for finite exact inputs."""
    ca, x = validated(a, ra)
    cb, y = validated(b, rb)
    out = [float("inf")] * (len(a) + len(b) - 1)
    turns = clean(a, b, ca, cb, x, y, out)
    mixed(a, b, x, y, cb, out)
    mixed(b, a, y, x, ca, out)
    for i in x:
        for j in y:
            out[i + j] = min(out[i + j], a[i] + b[j])
    return out, turns
