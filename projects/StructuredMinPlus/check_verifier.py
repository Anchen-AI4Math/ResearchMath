"""Deterministic one-pass verification. All negative controls are deliberate."""
from collections import Counter
from itertools import combinations, permutations, product
from random import Random
from sys import argv

from stream_select import stream_global, stream_quotas
from streaming import stream_report
from verify_answers import check_global, check_quotas, check_report, _block, _minima


def costs(st, m, n):
    """Cost invariants also for a stream rejected during enumeration."""
    size = st["read"]
    assert st["yes"] <= size+1
    assert st["width"] <= n*st["blocks"]+size
    assert st["row_visits"] <= m+size
    assert st["height"] <= max(1, n)
    # At most two missed marked stops on each side of a pair of sweeps.
    assert st["unmarked_miss"] <= 2*size
    assert st["no"] <= 4*st["row_visits"]+2*size
    assert st["comparisons"] <= 18*(st["width"]+2*st["row_visits"])


def enumerate_orders(m, n):
    perms = list(permutations(range(n)))
    inv = {p: {(a,b) for a in range(n) for b in range(a+1, n)
               if p[b] < p[a]} for p in perms}
    for rows in product(perms, repeat=m):
        if all(inv[x] <= inv[y] for x, y in zip(rows, rows[1:])):
            yield rows


def exhaustive(m, n, cross, full):
    totals, options = Counter(), Counter()
    positions = [(i,j) for i in range(m) for j in reversed(range(n))]
    for rows in enumerate_orders(m, n):
        totals["orders"] += 1

        # Global order interleaves rows and reverses their ties.
        def key(i, j):
            return rows[i][j], -i, j

        order = sorted(positions, key=lambda x: key(*x))
        idx = {x:k for k, x in enumerate(order)}
        for mask in range(1 << len(positions)):
            if not full and mask % 13:
                continue
            pairs = [x for k, x in enumerate(positions) if mask >> k & 1]
            degree = [sum(y == j for x, y in pairs) for j in range(n)]
            q = tuple(sum(x == i for x, y in pairs) for i in range(m))
            prefix = all(rows[i][j] < q[i] for i, j in pairs)
            global_ok = all(idx[x] < len(pairs) for x in pairs)
            totals["streams"] += 1
            for name, want, validator, args in [
                ("quota", prefix, check_quotas, (n, key, q)),
                ("global", global_ok, check_global, (m, n, key, len(pairs)))
            ]:
                st = Counter()
                got = validator(*args, iter(pairs), stats=st)
                assert got == want, (name, rows, pairs, st)
                costs(st, m, n)
                totals[name+"_ok"] += got
                options.update(st)
            # Every true threshold vector against every proposed subset
            # for the smallest exhaustive grid. Also check all non-prefix
            # streams against a prefix of the same row cardinalities.
            cases = product(range(n+1), repeat=m) if cross else [q]
            for cutoff in cases:
                def hit(i, j):
                    return rows[i][j] < cutoff[i]
                st = Counter()
                actual = check_report(m, n, key, hit, iter(pairs), stats=st)
                want = prefix and q == cutoff
                assert actual == want, (rows, pairs, cutoff, st)
                costs(st, m, n)
                totals["reports"] += 1
                totals["report_ok"] += actual
                options.update(st)
            if prefix:
                # Check the exact least excluded key, including an empty complement.
                omitted = set(positions)-set(pairs)
                truth = min((key(*x) for x in omitted), default=None)
                assert _block(0, m, key, lambda i,j: rows[i][j] < q[i], degree, True,
                              Counter()) == truth
    print("orders", m, n, dict(totals), "unmarked misses", options["unmarked_miss"])
    if full:
        assert totals["streams"] == totals["orders"] * (1 << (m*n))
        assert totals["quota_ok"] == totals["report_ok"] == totals["orders"]*(n+1)**m
        assert totals["global_ok"] == totals["orders"]*(m*n+1)
        assert totals["reports"] == totals["streams"]*((n+1)**m if cross else 1)
    return totals


class SinglePass:
    """A repeated read or random indexing would fail."""
    def __init__(self, items):
        self.source = iter(items)

    def __iter__(self):
        source = self.source
        del self.source
        return source


def negative():
    key = lambda i, j: (j, i)
    all_hits = lambda i, j: True
    truth = list(product(range(3), range(2)))
    cases = [("duplicate", truth+[(2, 0)]), ("order", [truth[0], truth[2], truth[1], *truth[3:]]),
             ("miss", [(0, 1)]), ("surplus", truth[:-1]), ("bounds", [(0, -1)]),
             ("bounds", [(3, 0)]), ("bounds", [(False, 1)]), ("format", [(0, 1, 2)]),
             ("format", [None]), ("bounds", [(0, 2)])]
    for why, pairs in cases:
        st = Counter()
        assert not check_report(3, 2, key, all_hits if why != "miss" else
                                lambda i, j: j == 0, SinglePass(pairs), stats=st)
        assert st["reject_"+why] == 1, (why, st)
        costs(st, 3, 2)
    assert not check_quotas(2, key, [1, 0, 1], [(0, 0)])
    assert not check_global(3, 2, key, 2, [(0, 0)])
    st = Counter()
    assert not check_global(8, 2, key, 2, [(0, 0), (7, 0)], stats=st)
    assert st["blocks"] == 4 and st["reject_exchange"]
    # At stage 2 the middle row hits 2 and 4 but misses 3. Both 2
    # and 4 are winners. Ending the sweep at the miss of 3 loses 4.
    v = [(0, 1, 2, 3, 4), (0, 1, 2, 4, 3), (0, 1, 4, 3, 2)]
    ans = [(i, j) for i in range(3) for j in range(5) if v[i][j] < 4]
    st = Counter()
    assert check_quotas(5, lambda i,j: v[i][j], [4]*3, SinglePass(ans), stats=st)
    assert st["unmarked_miss"] == 1 and st["yes"] == 12 and st["stages"] == 3
    print("required non-winner miss", dict(st))
    assert all(all(not (x[b] < x[a]) or y[b] < y[a] for a, b in combinations(range(5), 2))
               for x, y in zip(v, v[1:]))
    for i in range(3):
        for cnt in range(6):
            q = [cnt if a == i else 0 for a in range(3)]
            assert check_quotas(5, lambda r, j: v[r][j], q,
                                [(i, j) for j in range(5) if v[i][j] < cnt])
    for m, n in [(0, 0), (0, 4), (5, 0)]:
        assert check_global(m, n, key, 0, [])
        assert check_report(m, n, key, all_hits, [])
        assert check_quotas(n, key, [0]*m, [])
        assert not check_global(m, n, key, 0, [(0, 0)])
    bad = [lambda: check_report(1, 2, key, None, []),
           lambda: check_global(1, 1, key, 2, []),
           lambda: check_global(0, 1, key, None, []),
           lambda: check_quotas(1, key, [-1], []),
           lambda: check_report(1, -1, key, all_hits, [])]
    for f in bad:
        try:
            f()
        except ValueError:
            continue
        raise AssertionError("invalid arguments")
    print("malformed or wrong streams", len(cases)+3, "invalid inputs", len(bad))


def random_trials(full):
    rng = Random(190238)
    trials = 250 if full else 25
    stats = Counter()
    for _ in range(trials):
        m, n = rng.choice([2, 5, 16, 33, 137, 271]), rng.choice([1, 5, 19, 73, 131])
        targets = sorted(rng.choices(range(2*n), k=m))
        offsets = rng.choices(range(-n, n), k=n)
        direction = rng.choice([-1, 1])

        def key(i, j):
            return abs(targets[i]-2*j)+offsets[j], i, direction*j

        q = [rng.randint(0,n) for i in range(m)]
        cut = [sorted(key(i, j) for j in range(n))[s-1] if s else None
               for i, s in enumerate(q)]

        def hit(i, j):
            return cut[i] is not None and key(i, j) <= cut[i]

        # Directly connect the three production emitters to the independent checker.
        k = rng.randint(0, m*n)
        for fun, args, source in [
            (check_report, (m, n, key, hit), stream_report(m, n, key, hit, rng=rng)),
            (check_quotas, (n, key, q), stream_quotas(n, key, q, rng=rng)),
            (check_global, (m, n, key, k), stream_global(m, n, key, k, rng=rng))
        ]:
            st = Counter()
            assert fun(*args, SinglePass(source), stats=st)
            costs(st, m, n)
            stats.update(st)
        # Independent minima check also covers nonconsecutive restrictions.
        rows = sorted(rng.sample(range(m), rng.randint(1, m)))
        cols = sorted(rng.sample(range(n), rng.randint(1, n)))
        assert _minima(rows, cols, key, Counter()) == [
            min(cols, key=lambda j: key(i,j)) for i in rows]
    assert stats["unmarked_miss"] and stats["accepted"] == 3*trials
    print("production streams", stats["accepted"], "pairs", stats["read"],
          "unmarked misses", stats["unmarked_miss"])


def adversarial(full):
    m, n = (8193, 17) if full else (99, 7)
    key = lambda i, j: (j, i)
    st = Counter()
    assert not check_global(m, n, key, m-1, ((i, 0) for i in range(1, m)), stats=st)
    assert st["reject_exchange"] and st["height"] == n
    costs(st, m, n)
    print("long-range exchange rejected", st["blocks"], "blocks")
    m = n = 1024 if full else 64
    # Dense and sparse inputs have the same dimensions. The checker
    # never retains the candidate stream or any column hit list.
    for q in [0, 1, n]:
        ans = ((i, j) for i in range(m) for j in range(q))
        st = Counter()
        assert check_report(m, n, key, lambda i, j: j < q, ans, stats=st)
        costs(st, m, n)
        print("stream size, width, row visits, comparisons", st["read"],
              st["width"], st["row_visits"], st["comparisons"])


if __name__ == "__main__":
    full = "--full" in argv
    negative()
    for m, n in [(2, 3), (2, 4), (3, 3)]:
        exhaustive(m, n, full and (m,n) == (2,3), full)
    random_trials(full)
    adversarial(full)
