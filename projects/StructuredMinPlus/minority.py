"""Exact search with an output-sensitive bound for the smaller side of each row.

One record per row is (row index, number selected, tuple of column indices).
The tuple is increasing. It lists the selected columns on ties or when fewer
than half are selected, and the excluded columns otherwise. Access to fixed
oracles and the total-monotonicity and strict-order promises are required.
"""
from collections import Counter
from heapq import merge
from random import Random

from bounded import _distinct_budget, _tape, _trials
from count_search import counted_report
from quotas import _take
from short_seed import _prime
from stream_select import _exact_rank, _fallback_rank, _reduce_candidates, stream_quotas


class _Reverse:
    """View a strict comparison order backwards. Numeric negation is unnecessary."""
    __slots__ = ("value",)

    def __init__(self, value):
        self.value = value

    def __lt__(self, other):
        return other.value < self.value

    def __le__(self, other):
        return not self.value < other.value


def _setup(m, n, key, rng):
    if (type(m) is not int or m < 0 or type(n) is not int or n < 1 or
            not callable(key)):
        raise ValueError("dimensions or key")
    return _prime(n), Random() if rng is None else rng


def _pilot(n, p, rng, st):
    w = (p-1).bit_length()
    x = rng.getrandbits(w)
    if type(x) is not int or not 0 <= x < 1 << w:
        raise ValueError("random word")
    st["bits"] += w
    return x % n


def _other(cols, n):
    mask = bytearray(n)
    for j in cols:
        mask[j] = 1
    return tuple(j for j, x in enumerate(mask) if not x)


def _pack(rows, n, reverse, pairs, st):
    """Merge one row at a time, with at most n temporary entries."""
    it = iter(pairs)
    next_pair = next(it, None)
    for i, row in enumerate(rows):
        part = []
        while next_pair is not None and next_pair[0] == i:
            part.append(next_pair[1])
            next_pair = next(it, None)
        count = n-len(part) if reverse else len(part)
        st["enumerated"] += len(part)
        if reverse:
            part = [n-1-j for j in reversed(part)]
        if (2*count > n) != reverse:
            # The enumerated side already paid for at least half the row.
            part = _other(part, n)
            st["inversions"] += 1
        assert len(part) == min(count, n-count)
        st["exceptions"] += len(part)
        st["selected"] += count
        yield row, count, tuple(part)
    assert next_pair is None


def _part(rows, n, reverse, key, st, *, report=None, quotas=None):
    def cost(i, j):
        if reverse:
            return _Reverse(key(rows[i], n-1-j))
        return key(rows[i], j)
    if report is not None:
        hit, coeff = report

        def good(i, j):
            return not hit(rows[i], n-1-j) if reverse else hit(rows[i], j)
        pairs = counted_report(len(rows), n, cost, good, coefficients=coeff)
    else:
        requests, fixed = quotas
        pairs = stream_quotas(n, cost, requests, _fixed=fixed)
    return _pack(rows, n, reverse, pairs, st)


def _report(m, n, key, hit, pilot, coeff, st):
    for lo in range(0, m, n):
        groups = ([], [])
        for i in range(lo, min(m, lo+n)):
            groups[bool(hit(i, pilot))].append(i)
        yield from merge(*(_part(group, n, bool(direction), key, st, report=(hit, coeff))
                           for direction, group in enumerate(groups) if group))


def compact_report(m, n, key, hit, *, rng=None, stats=None):
    """Encode all prefixes using at most 5w bits and O(n) working words."""
    p, rng = _setup(m, n, key, rng)
    if not callable(hit):
        raise ValueError("predicate")
    st = Counter()
    pilot = _pilot(n, p, rng, st)
    coeff = tuple(_pilot(p, p, rng, st) for _ in range(4))
    yield from _report(m, n, key, hit, pilot, coeff, st)
    if stats is not None:
        stats.update(st)


def compact_quotas(n, key, quotas, *, rng=None, stats=None):
    """Encode the requested prefixes, reading the quota sequence by index."""
    m = len(quotas)
    p, rng = _setup(m, n, key, rng)
    st = Counter()
    fixed = _tape(p, rng, st)
    for lo in range(0, m, n):
        groups, requests = ([], []), ([], [])
        for i in range(lo, min(m, lo+n)):
            q = quotas[i]
            if type(q) is not int or not 0 <= q <= n:
                raise ValueError("quota")
            rev = 2*q > n
            groups[rev].append(i)
            requests[rev].append(n-q if rev else q)
        yield from merge(*(_part(group, n, bool(d), key, st, quotas=(requests[d], fixed))
                           for d, group in enumerate(groups) if group))
    if stats is not None:
        stats.update(st)


def _plan(m, n, key, k, pilot, rank, st, *, _start=None):
    """Identify a small union containing the kth key and its exact local rank.

    rank(height, width, keys, request) returns a key, not its coordinate.
    Its result is independent of the random tape, even after a fallback.
    """
    full, rem = divmod(k, n)
    high = _take(list(range(m)), full, lambda i: key(i, pilot))
    mask = bytearray(m)
    for i in high:
        mask[i] = 1
    low = [i for i in range(m) if not mask[i]]
    # high consists of rows predicted completely selected. Its high tail
    # supplies the possible deletions. low supplies possible insertions.
    na, nb = len(low)*n, len(high)*n
    size = m+n if _start is None else _start  # smaller test scale only
    assert size >= 1
    t = min(size, nb)
    while True:
        a = min(na, rem+t)
        va = rank(len(low), n, lambda i,j: key(low[i], j), a) if a else None
        vb = (rank(len(high), n,
                   lambda i,j: _Reverse(key(high[i], n-1-j)), t).value if t else None)
        st["scales"] += 1
        st["scale_volume"] += a+t
        if t == nb:
            st["full_tail"] += 1
        elif a < rem+t:
            st["full_head"] += 1
        elif vb < va:
            st["crossed"] += 1
        else:
            st["doubled"] += 1
            t = min(nb, 2*t)
            continue
        st["union"] = a+t
        return low, high, va, vb, a+t, rem+t


def _rank(m, n, key, k, p, pilot, tape, guard, st):
    def rank(height, width, keys, request):
        return _exact_rank(height, width, keys, request, p, tape, guard, st)

    low, high, left, right, length, target = _plan(m, n, key, k, pilot, rank, st)
    if not high:
        return left

    def cells():
        if low:
            def cost(i, j):
                return key(low[i], j)
            for i, j in counted_report(len(low), n, cost, lambda i,j: cost(i,j) <= left,
                                       ordered=False, coefficients=guard):
                yield low[i], j

        def reverse(i, j):
            return _Reverse(key(high[i], n-1-j))

        def good(i, j):
            return not key(high[i], n-1-j) < right
        for i, j in counted_report(len(high), n, reverse, good, ordered=False,
                                   coefficients=guard):
            yield high[i], n-1-j

    # All rankings and the stopping scale are fixed conditional on the pilot.
    for params in _trials(p, _distinct_budget(n, tape), tape):
        st["union_trials"] += 1
        answer = _reduce_candidates(cells, m, n, key, target, m+n, length, p, params, st)
        if answer is not None:
            return answer
    # The requested original rank is also available by a deterministic scan.
    st["union_fallback"] += 1
    return _fallback_rank(m, n, key, k, m+n)


def minority_rank(m, n, key, k, *, rng=None, stats=None):
    """Return the exact global key of rank k (one-based)."""
    p, rng = _setup(m, n, key, rng)
    if type(k) is not int or not 1 <= k <= m*n:
        raise ValueError("rank")
    st = Counter()
    pilot = _pilot(n, p, rng, st)
    tape, guard = _tape(p, rng, st, params=10)
    answer = _rank(m, n, key, k, p, pilot, tape, guard, st)
    if stats is not None:
        stats.update(st)
    return answer


def compact_global(m, n, key, k, *, rng=None, stats=None):
    """Encode the global first k positions under a strict total order."""
    p, rng = _setup(m, n, key, rng)
    if type(k) is not int or not 0 <= k <= m*n:
        raise ValueError("rank")
    st = Counter()
    if k == 0:
        for i in range(m):
            yield i, 0, ()
    else:
        pilot = _pilot(n, p, rng, st)
        tape, guard = _tape(p, rng, st, params=10)
        answer = _rank(m, n, key, k, p, pilot, tape, guard, st)
        yield from _report(m, n, key, lambda i,j: key(i,j) <= answer, pilot, guard, st)
        assert st["selected"] == k
    if stats is not None:
        stats.update(st)


def expand(n, records):
    """Decode trusted records in O(1) time per row and listed pair, amortized."""
    for i, d, cols in records:
        for j in (_other(cols,n) if 2*d > n else cols):
            yield i, j
