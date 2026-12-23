"""Audit sampled v-matrix envelopes, conflict witnesses and final deliveries."""
from collections import Counter
from itertools import permutations, product
from random import Random
from sys import argv

from short_seed import _prime
from vertical import (VerticalSearch, _FastLayout, _Tape, _alpha, _build, _deliver, _events,
                      _one_status, _project, _schedule)


def _audit(rows, n, counts):
    """Compute each true winner and every conflict directly from the order."""
    def check(bound, labels, runs):
        mask = [v < bound for v in labels]
        assert len(mask) == n
        truth = [next((j for j in row if mask[j]), None) for row in rows]
        ends = [0]+[i for i in range(1, len(rows)) if truth[i] != truth[i-1]]+[len(rows)]
        assert len(runs) == len(ends)-1
        for cell, a, b in zip(runs, ends[:-1], ends[1:], strict=True):
            assert (cell.lo, cell.hi, cell.win) == (a, b, truth[a])
            candidates = set()
            for row in rows[a:b]:
                for j in row:
                    if j == truth[a]:
                        break
                    candidates.add(j)
            assert sorted(candidates) == cell.candidates
            counts["cells"] += 1
            counts["memberships"] += len(candidates)
        counts["levels"] += 1
    return check


def _lookup(rows, j):
    valid = [i for i, row in enumerate(rows) if j in row]
    return (min(valid), max(valid)+1) if valid else (0, 0)


def _enumerate(big):
    opts = [row for q in range(4) for row in permutations(range(3), q)]
    st, counts = Counter(), Counter()
    seen = decisions = 0
    rng = Random(36098)
    for rows in product(opts, repeat=3):
        if any(j not in rows[1] for j in set(rows[0]) & set(rows[2])):
            continue
        # Independently check all ordered column pairs seen at least twice.
        if any([row.index(a) > row.index(b) for row in rows if a in row and b in row] !=
               sorted(row.index(a) > row.index(b) for row in rows if a in row and b in row)
               for a in range(3) for b in range(a+1, 3)):
            continue
        seen += 1
        bounds = [_lookup(rows, j) for j in range(3)]
        ev = _events(3, bounds)
        audit = _audit(rows, 3, counts)

        def key(i, j):
            return rows[i].index(j), i, j

        inst = VerticalSearch(3, bounds, key)
        assert inst.minima(rng=rng) == [row[0] if row else None for row in rows]
        all_cells = [(i, j) for i, row in enumerate(rows) for j in row]
        order = sorted(all_cells, key=lambda a: key(*a))
        # The 3-column schedule has an intermediate cut at 2. Include
        # both the empty and full intermediate samples.
        masks = range(8) if big else [rng.randrange(8)]
        for code in masks:
            labels = [0 if code >> j & 1 else 2 for j in range(3)]
            guard = (0, 1, 0, 0) if code % 2 else (1, 0, 0, 0)
            levels = _build(3, bounds, key, ev, 3, labels, guard, 1000, st, audit)
            quotas = (product(*(range(len(row)+1) for row in rows)) if big
                      else [tuple(rng.randint(0, len(row)) for row in rows)])
            for q in quotas:
                def hit(i, j):
                    return rows[i].index(j) < q[i]
                truth = sorted((i, j) for i, row in enumerate(rows) for j in row[:q[i]])
                got = sorted(_deliver(3, 3, key, hit, levels, ev, guard, st))
                assert got == truth
                decisions += 1
                if code == 0:
                    assert sorted(inst.quotas(q, rng=rng)) == truth
                    counts["quota"] += 1
        for k in (range(len(order)+1) if big else [rng.randint(0, len(order))]):
            assert sorted(inst.global_best(k, rng=rng)) == sorted(order[:k])
            counts["rank"] += 1
    assert seen == 1643
    if big:
        assert decisions == 8*37403 and counts["rank"] == 10719 and counts["quota"] == 37403
    print("3x3 systems, reports", seen, decisions, dict(counts))


def _random(big):
    rng = Random(812328)
    counts = Counter()
    rounds = 100 if big else 15
    for i in range(rounds):
        m = rng.choice([2, 7, 19, 85, 141, 211, 337])
        n = rng.choice([2, 8, 17, 49, 128, 181, 257])
        signed = -1 if i % 2 else 1
        bounds = [tuple(sorted(rng.choices(range(m+1), k=2))) if rng.randrange(7)
                  else (0, m) for j in range(n)]
        loc = sorted(rng.choices(range(2*n+1), k=m))
        bias = [rng.randint(-n, n) for j in range(n)]

        def key(i, j):
            a, b = bounds[j]
            assert a <= i < b
            return abs(loc[i]-2*j)+bias[j], i, signed*j

        rows = [sorted((j for j, (a, b) in enumerate(bounds) if a <= r < b),
                       key=lambda j: key(r, j)) for r in range(m)]
        ev = _events(m, bounds)
        sub = [r for r in range(m) if rng.randrange(2)]
        ends = _project(n, ev, sub)
        for j in range(n):
            assert sub[ends[2*j]:ends[2*j+1]] == [r for r in sub if j in rows[r]]
        p = _prime(n)
        st = Counter()
        guard = tuple(rng.randrange(p) for z in range(4))
        labels = [rng.randrange(p) for j in range(n)]
        levels = _build(m, bounds, key, ev, p, labels, guard, 100*n*m,
                        st, _audit(rows, n, counts))
        q = [rng.choice([0, len(r), rng.randrange(len(r)+1)]) for r in rows]

        def hit(i, j):
            return rows[i].index(j) < q[i]

        want = sorted((i, j) for i, row in enumerate(rows) for j in row[:q[i]])
        assert sorted(_deliver(m, n, key, hit, levels, ev, guard, st)) == want
        inst = VerticalSearch(m, bounds, key)
        w = (p-1).bit_length()
        st = Counter()
        assert sorted(inst.report(hit, rng=rng, stats=st)) == want
        assert st["bits"] == (100*(w+7) if inst.total else 0)
        assert st["stored_bound"] <= 64*m
        assert inst.minima(rng=rng) == [row[0] if row else None for row in rows]
        st = Counter()
        assert sorted(inst.quotas(q, rng=rng, stats=st)) == want
        assert st["bits"] == (96*(w+7)+24*(w+5) if want else 0)
        assert st["batches"] <= 1+sum(q)//n
        assert st["max_demand"] < 2*n
        assert st["batch_partial"] <= 2*sum(0 < b-a < m for a, b in bounds)
        truth = sorted(((i, j) for i, row in enumerate(rows) for j in row),
                       key=lambda a: key(*a))
        for k in {0, min(1, len(truth)), len(truth)//4, len(truth)}:
            st = Counter()
            assert sorted(inst.global_best(k, rng=rng, stats=st)) == sorted(truth[:k])
            assert st["bits"] == (96*(w+7)+54*(w+6) if k else 0)
    print("larger seeded schedules, four interfaces", rounds, dict(counts))


class _Words:
    def __init__(self, values):
        self.it = iter(values)

    def getrandbits(self, w):
        return next(self.it)


def _adverse():
    assert [_alpha(v) for v in [1, 8, 9, 2048, 2049, 2**64]] == [1, 1, 2, 2, 3, 3]
    for n in range(1, 513):
        p = _prime(n)
        cuts = list(_schedule(n, p))
        assert cuts[-1] == p and all(x < y for x, y in zip(cuts, cuts[1:]))
        assert p <= n*cuts[0] <= 3*p
        assert all(y**5 <= 4**5*x**4*p for x, y in zip(cuts, cuts[1:]))
    # The first attempt puts every column in the last sample only.
    # The second puts every column in all samples. Force both outcomes.
    m, n = 30, 31
    bounds = [(0, m)]*n
    words = [n-1]+[0]*95
    key = lambda i, j: (j, i)
    hit = lambda i, j: j < 2
    ans = sorted((i, j) for i in range(m) for j in range(2))
    tape = _Tape(n, _Words(words), Counter())
    for cap in (0, n+10):
        st = Counter()
        got = sorted(_one_status(m, bounds, key, hit, tape, (0, 1, 0, 0),
                                 st, _cap=cap, _group=n))
        assert got == ans and st["overflow"]
        if not cap:
            assert st["singleton"] == n and st["splits"] == n-1
        else:
            assert st["trials"] == 2 and st["accepted"] == 1
        print("forced hierarchy budget", cap, dict(st))
    # A run crossing multiple previous cells must be merged before
    # comparing endpoints. Column 2 lies strictly inside that run.
    windows = [(0, 3), (3, 9), (2, 6), (0, 9), (5, 7), (0, 9), (0, 0)]
    values = [8, 7, 1, 4, 2, 3, 9]
    rows = [sorted([j for j, (a, b) in enumerate(windows) if a <= i < b],
                   key=values.__getitem__) for i in range(9)]
    st = Counter()
    lev = _build(9, windows, lambda i, j: values[j], _events(9, windows), 7,
                 [0, 0, 6, 2, 6, 6, 6], (0, 1, 0, 0), 10000, st, _audit(rows, 7, Counter()))
    assert len(lev[1]) == 2 and len(lev[2]) == 1
    assert lev[2][0].candidates == [2, 4, 5]
    assert st["cell_events"] and st["column_events"]
    example = list(_deliver(9, 7, lambda i, j: values[j],
                            lambda i, j: i == 5 and values[j] <= 2, lev,
                            _events(9, windows), (0, 1, 0, 0), st))
    assert sorted(example) == [(5, 2), (5, 4)]
    # First choice is blank, and the global pivot produces too many cells.
    n = 149
    inst = VerticalSearch(10, [(1, 10)]*n, lambda i, j: (i, j))
    st = Counter()
    assert sorted(inst.global_best(10, rng=_Words([0]*150), stats=st)) == [
        (1, j) for j in range(10)]
    assert st["oversize"] == st["fallback"] == 1
    inst = VerticalSearch(4, [(0, 0)]*3+[(1, 4)]*5+[(0, 2)]*4, lambda i, j: (j, i))
    assert sorted(inst.quotas([2]*4, rng=_Words([0]*96+[0, 0, 0, 0, 0, 1]+[0]*18))) == [
        (0, 8), (0, 9), (1, 3), (1, 4), (2, 3), (2, 4), (3, 3), (3, 4)]
    bad = [lambda: VerticalSearch(2, [(1, 3)], None),
           lambda: list(inst.quotas([1])),
           lambda: list(inst.quotas([-1]*4)),
           lambda: list(inst.global_best(inst.total+1)),
           lambda: list(inst.report(None)),
           lambda: list(inst.report(hit, rng=_Words([-1]*96))),
           lambda: list(inst.report(hit, rng=_Words([0]*96+[-1]*4)))]
    for f in bad:
        try:
            f()
        except ValueError:
            continue
        raise AssertionError("bad input")
    for m, spans in [(0, []), (0, [(0, 0)]), (3, []), (5, [(4, 4)]*2)]:
        inst = VerticalSearch(m, spans, None)
        assert not any(a is not None for a in inst.minima())
        assert not list(inst.report(None))
        assert not list(inst.quotas([0]*m))
        assert not list(inst.global_best(0))
    print("endpoint witnesses, merge, blank pivots, schedule, fallback, invalid", len(bad))


def _boundaries(big):
    checked = sharp = single = 0
    for m in range(1, 9 if big else 5):
        bounds = [(a, b) for a in range(m+1) for b in range(a, m+1)]
        layout = _FastLayout(m, bounds, None, None, Counter())
        # Each positive row either extends a batch or starts a new one.
        # Omit the redundant marking at the first positive row.
        for mask in product(range(3), repeat=m):
            rows = [i for i, v in enumerate(mask) if v]
            if not rows or mask[rows[0]] != 2:
                continue
            cuts = [i for i, x in enumerate(rows) if mask[x] == 2]+[len(rows)]
            view = layout.restrict(rows)
            counts = [0]*len(bounds)
            for lo, hi in zip(cuts, cuts[1:]):
                part = view.block(lo, hi)
                for j, ((a, b), (u, v)) in enumerate(zip(bounds, part.bounds, strict=True)):
                    status = [a <= i < b for i in rows[lo:hi]]
                    mixed = any(status) and not all(status)
                    assert mixed == (0 < v-u < hi-lo)
                    counts[j] += mixed
            for (a, b), count in zip(bounds, counts, strict=True):
                assert count <= 2
                if a == 0 or b == m:
                    assert count <= 1
                    single += count == 1
                if a == b or b-a == m:
                    assert not count
                checked += 1
                sharp += count == 2
    assert sharp > 0 and single > 0

    # All six proper nonempty columns are partial in two distinct
    # batches. Replacing all proper domains by interior empty intervals
    # must remove every hierarchy call, even in padded requests.
    for empty in (False, True):
        m, n = 14, 12
        bounds = [(7, 7) if empty else (1+j%3, 13) for j in range(6)]+[(0, m)]*6
        def key(i, j):
            assert bounds[j][0] <= i < bounds[j][1]
            return abs(2*i-j), j
        st = Counter()
        inst = VerticalSearch(m, bounds, key)
        answers = sorted(inst.quotas([3]*m, rng=Random(1349), stats=st))
        expected = [(i, j) for i in range(m) for j in
                    sorted((j for j, (a, b) in enumerate(bounds) if a <= i < b),
                           key=lambda j: key(i, j))[:3]]
        assert answers == sorted(expected) and st["batches"] == 4
        assert st["batch_partial"] == (0 if empty else 12)
        if empty:
            assert not st["partial_width"] and not st["trials"]
    print("partition-column cases, sharp general, sharp one-sided", checked, sharp, single)


def _production():
    """Use unmodified caps. Both hierarchies inflate before any output."""
    n = 257
    def key(i, j):
        return int(j < n//2), abs(i-j), i, j
    # Add one empty row so the public method uses the partial search.
    bounds = [(0, n)]*n
    inst = VerticalSearch(n+1, bounds, key)
    # The degree-one coefficient in each schedule gives label j.
    ids = [0]*48
    ids[2] = 1
    st = Counter()
    tape = _Words(2*ids+[0, 1, 0, 0])
    ans = sorted(inst.report(lambda i, j: key(i, j)[0] == 0, rng=tape, stats=st))
    assert ans == [(i, j) for i in range(n) for j in range(n//2, n)]
    assert st["overflow"] >= 2 and st["splits"] and st["stored_bound"] <= 64*n
    print("production record cap", {k: st[k] for k in (
        "overflow", "splits", "accepted", "stored_bound", "outputs")})
    n = 44000
    inst = VerticalSearch(1, [(0, 1)]*(n-1)+[(1, 1)], lambda i, j: -j)
    st = Counter()
    tape = _Words([0]*96+[0, 0, 0, 0, 0, 1]+[0]*18)
    assert sorted(inst.quotas([2], rng=tape, stats=st)) == [(0, n-3), (0, n-2)]
    assert st["fallback"] == st["rejected"] == 1
    print("production quota cap", st["rejected"], st["fallback"])
    n, m = 73, 127
    for prefix in (False, True):
        bounds = [(0, 5+j) if prefix else (j, m) for j in range(n)]
        inst = VerticalSearch(m, bounds, lambda i, j: (abs(i-j), i, j))
        st = Counter()
        answers = sorted(inst.quotas(inst.capacity, rng=Random(345923), stats=st))
        assert answers == [(i, j) for i in range(m) for j, (a, b) in enumerate(bounds)
                           if a <= i < b]
        assert 1 < st["batches"] <= 1+len(answers)//n
        assert st["max_demand"] < 2*n and st["batch_partial"] <= n
        print("prefix" if prefix else "suffix", "batches, partial, peak, outputs",
              st["batches"], st["batch_partial"], st["max_demand"], len(answers))


if __name__ == "__main__":
    big = "--full" in argv
    _adverse()
    _boundaries(big)
    if big:
        _production()
    _enumerate(big)
    _random(big)
