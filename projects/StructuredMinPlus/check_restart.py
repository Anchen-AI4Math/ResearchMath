"""Exact walk counts, timeout accounting and end-to-end probe adapter."""
from collections import Counter
from itertools import product
from random import Random
from sys import argv

from column_intervals import ColumnIntervals
from restart import _neighbor, _Replay, _walk, probe_report, restart
from short_seed import _prime
from stream_select import stream_global, stream_quotas
from vertical import VerticalSearch


def walks(big):
    # Count paths by integer DP. Every edge, including a loop or parallel
    # edge, has its own random word. Odd-length tapes have two lifts.
    sets = paths = 0
    for bits in range(1, 11 if big else 8):
        d = (bits+1)//2
        m = 1 << d
        vertices = [(x, y) for y in range(m) for x in range(m)]
        moves = []
        for i, (x, y) in enumerate(vertices):
            adj = []
            for edge in range(8):
                a, b = _neighbor(x, y, d, edge)
                assert _neighbor(a, b, d, edge ^ 1) == (x, y)
                adj.append(a+b*m)
            moves.append(adj)
        proj = lambda i: i % (1 << bits)
        assert set(Counter(map(proj, range(m*m))).values()) == {2**(bits%2)}
        assert set(Counter(j for adj in moves for j in adj).values()) == {8}
        # The walk bound used in the paper assumes bad density <= 1/64.
        if bits < 6:
            continue
        rng = Random(1837+bits)
        for t in range(10):
            q = 1 << (bits-6)
            bad = (set(range(q)) if not t else set(rng.sample(range(1 << bits), q)))
            values = {i: 1 for i in range(m*m) if proj(i) in bad}
            assert len(values)*64 == m*m
            for k in range(1, 43):
                values = {i: sum(values.get(j, 0) for j in moves[i]) for i in values}
                if k % 7 == 0:
                    assert sum(values.values()) * 2**(k//7) <= m*m * 8**k
                    paths += 1
            sets += 1
    assert 2*521**7 < 576**7
    print("walk sets, exact probability checks", sets, paths)


class _Words:
    def __init__(self, words):
        self.data = iter(words)
        self.bits = 0

    def getrandbits(self, k):
        self.bits += k
        return next(self.data)


def costs(big):
    total = 0
    for costs in product((0, 1, 3, 13, 140) if big else (1, 13), repeat=4):
        for seed in range(16):
            x, y = divmod(seed % 4, 2)
            labels = [(seed//4 + i*2) % 8 for i in range(7)]
            words = [x, y]+labels
            tapes = list(_walk(2, 1, _Words(words)))
            base = 3
            st = Counter()

            def search(rng, tick):
                ix = rng.getrandbits(2)
                yield 11
                for _ in range(costs[ix]):
                    tick()
                yield 23

            source = _Words(words)
            assert list(restart(search, base, 2, 1, rng=source, stats=st)) == [11, 23]
            assert st["bits"] == source.bits == 23
            times = [base+2+costs[ix] for ix in tapes]
            assert st["last_budget"] < 2*min(times[0], 7*min(times[1:]))
            assert st["charged"] <= 5*st["last_budget"]
            assert st["outputs"] == 2
            total += 1
    print("exact schedules checked", total)


def matrix(big):
    n = 4093 if big else 257
    # The constant zero seed takes a full scan and emits a pair before
    # timing out. Edge 6 increments y, making the next quadratic nonconstant.
    source = _Words([0, 0, 6]+[0]*6)
    st = Counter()
    got = list(probe_report(n, n, lambda i, j: j, lambda i, j: i == j == 0,
                            1, rng=source, stats=st))
    assert got == [(0, 0)] and st["outputs"] == 1 and st["winner"] == 1
    assert st["discarded"] and st["bits"] == source.bits == (69 if big else 57)
    if big:
        assert st["charged"] < n*n+2*n+1
    print("protected primary, successful second tape", dict(st))
    rng = Random(382402)
    for i in range(120 if big else 20):
        m, n = rng.randint(1, 65), rng.randint(1, 81)
        centers = sorted(rng.choices(range(n), k=m))
        weights = [rng.randint(0, 2*n) for _ in range(n)]
        levels = [rng.randint(-n, 3*n) for _ in range(m)]
        key = lambda i, j: (abs(centers[i]-j)+weights[j], j)
        hit = lambda i, j: key(i, j)[0] <= levels[i]
        truth = [(i, j) for i in range(m) for j in range(n) if hit(i, j)]
        assert sorted(probe_report(m, n, key, hit, 2, rng=rng)) == truth
    bad = [lambda: list(_walk(3, 1, _Words([4]))),
           lambda: list(_walk(3, 1, _Words([0, 0, 8]))),
           lambda: _Replay(0, 2).getrandbits(3),
           lambda: list(restart(None, 4, 8, 1)),
           lambda: list(restart(lambda t, s: (), 4, 8, 0)),
           lambda: list(probe_report(0, 1, key, hit, 1))]
    for attempt in bad:
        try:
            attempt()
        except ValueError:
            continue
        raise AssertionError("bad restart input")
    print("bad seeds and calls rejected", len(bad))


def interfaces():
    """Check exact delivery with the selectors and both interval algorithms."""
    m, n = 11, 17
    w = (_prime(n)-1).bit_length()
    rng = Random(51823)
    count = 0
    for version in (None, ColumnIntervals, VerticalSearch):
        dom = [(0, m)]*n if version is None else [(j%4, m-j%5) for j in range(n)]

        def key(i, j):
            assert dom[j][0] <= i < dom[j][1]
            return abs(i-j), i, j

        rows = [sorted([j for j, (a, b) in enumerate(dom) if a <= i < b],
                       key=lambda j: key(i, j)) for i in range(m)]
        cells = sorted([(i, j) for i in range(m) for j in rows[i]], key=lambda x: key(*x))
        q = [min(i, len(row)) for i, row in enumerate(rows)]
        for job in ("quota", "rank"):
            bits = 24*(w+5) if job == "quota" else 54*(w+6)
            if version is VerticalSearch:
                bits += 96*(w+7)

            def search(tape, tick):
                def read(i, j):
                    tick()
                    return key(i, j)
                if version is None:
                    if job == "quota":
                        return stream_quotas(n, read, q, rng=tape)
                    return stream_global(m, n, read, 19, rng=tape)
                instance = version(m, dom, read)
                if job == "quota":
                    return instance.quotas(q, rng=tape)
                return instance.global_best(19, rng=tape)

            wanted = ([(i, j) for i in range(m) for j in rows[i][:q[i]]]
                      if job == "quota" else cells[:19])
            st = Counter()
            got = list(restart(search, m+n, bits, 2, rng=rng, stats=st))
            assert sorted(got) == sorted(wanted)
            assert st["bits"] == bits+bits%2+42
            count += 1
    print("replayed quota and global interfaces", count)


if __name__ == "__main__":
    full = "--full" in argv
    walks(full)
    costs(full)
    matrix(full)
    interfaces()
