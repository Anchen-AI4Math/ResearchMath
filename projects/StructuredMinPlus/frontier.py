"""Output-sensitive reporting by Strahler number. See FRONTIER.md.

Internally rows are numbered after zero demands have been skipped.
Each submatrix uses column numbers in increasing original order.
"""
from collections import Counter
from quotas import _nth, _take, report


class _Live:
    """Delete-only successor. Empty word runs use direct representatives."""
    def __init__(self, n):
        self.n = n
        self.b = max(1, n.bit_length()//2)
        size = (n+self.b-1)//self.b
        self.bits = [(1 << min(self.b, n-i*self.b))-1 for i in range(size)]
        self.root = list(range(size))
        self.members = [[i] for i in range(size)]
        self.last = list(range(size))

    def _join(self, i, j):
        a, b = self.root[i], self.root[j]
        assert a != b
        if len(self.members[a]) < len(self.members[b]):
            a, b = b, a
        for k in self.members[b]:
            self.root[k] = a
        self.members[a].extend(self.members[b])
        self.members[b] = []
        self.last[a] = max(self.last[a], self.last[b])

    def delete(self, c):
        i, k = divmod(c, self.b)
        assert self.bits[i] & (1 << k)
        self.bits[i] ^= 1 << k
        if not self.bits[i]:
            if i and not self.bits[i-1]:
                self._join(i-1, i)
            if i+1 < len(self.bits) and not self.bits[i+1]:
                self._join(i, i+1)

    def first(self, c):
        if c >= self.n:
            return self.n
        i, k = divmod(c, self.b)
        word = self.bits[i] & (-1 << k)
        if not word:
            i += 1
            if i < len(self.bits) and not self.bits[i]:
                i = self.last[self.root[i]]+1
            if i == len(self.bits):
                return self.n
            word = self.bits[i]
        assert word
        return self.b*i + (word & -word).bit_length()-1


def _plan(p):
    """Leftmost-max Cartesian tree. Return layers of disjoint gap jobs."""
    m = len(p)
    left, right, path = [-1]*m, [-1]*m, []
    for i, x in enumerate(p):
        prev = -1
        while path and p[path[-1]] < x:
            prev = path.pop()
        left[i] = prev
        if path:
            right[path[-1]] = i
        path.append(i)
    root = path[0]
    # Missing children use the last (sentinel) element of order.
    order = [0]*(m+1)
    lo, hi = list(range(m)), list(range(m))
    walk = [root]
    for i in walk:
        walk.extend(c for c in (left[i], right[i]) if c != -1)
    for i in reversed(walk):
        a, b = left[i], right[i]
        if a != -1:
            lo[i] = lo[a]
        if b != -1:
            hi[i] = hi[b]
        order[i] = max(order[a], order[b])+int(order[a] == order[b])

    layers, todo = [], [root]
    owner = [None]*m
    while todo:
        layer, later = [], []
        for start in todo:
            low, high = [], []
            layer.append((start, lo[start]-1, hi[start]+1, low, high))
            i = start
            while i != -1:
                a, b = left[i], right[i]
                if order[a] > order[b]:
                    # Go left. Equal maxima in the right subtree form a
                    # single right chain. Their smaller offshoots are gaps.
                    owner[i] = high
                    while b != -1 and p[b] == p[i]:
                        owner[b] = high
                        if left[b] != -1:
                            later.append(left[b])
                        b = right[b]
                    if b != -1:
                        later.append(b)
                    i = a
                else:
                    # Go right. No equal maximum in the left subtree.
                    owner[i] = low
                    if a != -1:
                        later.append(a)
                    i = b
        layers.append(layer)
        todo = later
    # One stable pass orders rows inside every monotone call.
    for r, group in enumerate(owner):
        group.append(r)
    assert len(layers) <= order[root]
    return layers, order[root]


def _core(n, cost, q, st, inspect):
    p = [1 << (k-1).bit_length() for k in q]
    m = len(q)
    layers, order = _plan(p)
    st.update(strahler=order, layers=len(layers), input_width=n,
              anchor_mass=sum(p), active=m)
    out = [None]*m
    # Separate lists per boundary side. Neither side has to grow again.
    before, after = [None]*m, [None]*m
    mark = bytearray(n)
    key = lambda r, j: (cost(r, j), j)

    def boundary(pool, r, t):
        if r == -1 or r == m:
            return []
        assert pool[r] is not None and len(pool[r]) >= min(n, 2*t)
        st["prefix_cost"] += len(pool[r])
        pool[r] = _take(pool[r], min(n, 2*t), lambda c: key(r, c))
        return pool[r]

    for layer in layers:
        live = _Live(n)
        by_size = [[] for _ in range(n.bit_length()+1)]
        for job in layer:
            by_size[p[job[0]].bit_length()-1].append(job)
        # Counting sort all memberships for this layer at once.
        at = [[] for _ in range(n)]
        groups = []
        for block in reversed(by_size):
            for i, a, b, low, high in block:
                t = 2*p[i]
                assert (a == -1 or p[a] >= t) and (b == m or p[b] >= t)
                A = boundary(after, a, t)
                B = boundary(before, b, t)
                cols = []
                groups.append((cols, low, high))
                if len(A) == n or len(B) == n:
                    for c in range(n):
                        at[c].append(cols)
                    st["boundary"] += n
                    continue
                start = _nth(A, t-1)+1 if A else 0
                stop = _nth(B, t-1) if B else n
                for c in A+B:
                    if not mark[c]:
                        mark[c] = 1
                        at[c].append(cols)
                        st["boundary"] += 1
                c = live.first(start)
                while c < stop:
                    st["visited"] += 1
                    if not mark[c]:
                        at[c].append(cols)
                        live.delete(c)
                        st["awarded"] += 1
                    c = live.first(c+1)
                for c in A+B:
                    mark[c] = 0

        for c, recipients in enumerate(at):
            for cols in recipients:
                cols.append(c)
        for cols, low, high in groups:
            st["jobs"] += 1
            st["candidate_width"] += len(cols)
            for rr in (low, high):
                if not rr:
                    continue
                asks = [min(n, 2*p[r]) for r in rr]
                assert max(asks) <= len(cols)
                assert (all(x >= y for x, y in zip(asks, asks[1:])) or
                        all(x <= y for x, y in zip(asks, asks[1:])))
                found = report(len(cols), lambda r, c: cost(rr[r], cols[c]), asks)
                for r, ids in zip(rr, found):
                    chosen = [cols[j] for j in ids]
                    if inspect:
                        inspect(r, chosen, cols)
                    before[r] = after[r] = chosen
                    out[r] = _take(chosen, q[r], lambda c: key(r, c))
    return out


def frontier(n, cost, quotas, holes=(), stats=None, inspect=None):
    """Unordered best legal columns. inspect is optional and for tests only.

    Nonnegative integral quotas are clipped. holes is a flat iterable of
    distinct (row, column) pairs. Use a fresh Counter to collect work totals.
    """
    if type(n) is not int or n < 0:
        raise ValueError("width")
    if any(type(x) is not int or x < 0 for x in quotas):
        raise ValueError("quota")
    m = len(quotas)
    if stats is None:
        stats = Counter()
    deny, out = [[] for _ in quotas], [[] for _ in quotas]
    for r, c in holes:
        if type(r) is not int or type(c) is not int or not (0 <= r < m and 0 <= c < n):
            raise ValueError("hole")
        deny[r].append(c)
    active, q, mark = [], [], bytearray(n)
    for r, mask in enumerate(deny):
        for c in mask:
            if mark[c]:
                raise ValueError("duplicate")
            mark[c] = 1
        for c in mask:
            mark[c] = 0
        if quotas[r] and len(mask) < n:
            active.append(r)
            q.append(min(n, quotas[r]+len(mask)))
    if not q:
        return out
    hook = (lambda r, chosen, cols: inspect(active[r], chosen, cols)) if inspect else None
    results = _core(n, lambda i, c: cost(active[i], c), q, stats, hook)
    for r, group in zip(active, results):
        for c in deny[r]:
            mark[c] = 1
        legal = [c for c in group if not mark[c]]
        k = min(quotas[r], n-len(deny[r]))
        out[r] = _take(legal, k, lambda c: (cost(r, c), c))
        assert len(out[r]) == k
        for c in deny[r]:
            mark[c] = 0
    return out
