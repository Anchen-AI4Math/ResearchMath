"""Regression and proof-invariant checks. Python 3.11+, no dependencies."""
from collections import Counter
from itertools import product
from random import Random
from sys import argv
from time import perf_counter

from short_seed import _labels, _prime
from streaming import stream_report
from threshold import report, ReportLimitExceeded


class Words:
    def __init__(self, p, coeff):
        self.width = (p-1).bit_length()
        self.coeff = coeff
        self.reads = 0

    def getrandbits(self, w):
        assert w == self.width and self.reads < 4
        self.reads += 1
        return self.coeff[self.reads-1]


def check(counts, n, key, coeff, verbose=False):
    """Construct exact prefixes, then match the lazy stream to a full scan."""
    m, p = len(counts), _prime(n)
    cuts = [None if not q else key(i, sorted(range(n), key=lambda j: key(i, j))[q-1])
            for i, q in enumerate(counts)]
    hit = lambda i, j: cuts[i] is not None and key(i, j) <= cuts[i]
    coin = Words(p, coeff)
    labels = _labels(p, n, tuple(x % p for x in coeff))
    st, extra = Counter(), Counter()
    seen = bytearray(m*n)
    positives = [i for i, q in enumerate(counts) if q]
    true = [counts[i] for i in positives]
    prefix = [0]
    for x in true:
        prefix.append(prefix[-1]+x)
    bins = {}

    def audit(rows, a, b, depth, hist, children):
        assert rows == positives and a < b
        block = a//n
        assert (b-1)//n == block
        H = prefix[b]-prefix[a]
        q = 32*n
        # Only large groups are needed here.
        if H >= q:
            while 2*q <= H:
                q *= 2
            group = block, q, 8*(prefix[a]-prefix[block*n])//q
            if group in bins:
                u, v = bins[group]
                assert u <= a < b <= v and (b-a-1).bit_length() < (v-u-1).bit_length()
                extra["nested"] += 1
            bins[group] = a, b
        if not children:
            assert hist == true[a:b] and H <= 32*n
            return
        assert H > 32*n and sum(hist) == 32*n
        assert all(0 <= x <= y for x, y in zip(hist, true[a:b], strict=True))
        assert children[0][0] == a and children[-1][1] == b
        assert len(children) in (16, 17)
        assert all(x[1] == y[0] for x, y in zip(children, children[1:]))
        rich = 0
        for lo, hi in children:
            assert 0 < hi-lo <= (b-a+1)//2
            writes = sum(hist[lo-a:hi-a])
            assert writes <= 3*n
            rich += writes >= n
        assert rich >= 15
        # For every complete nested sample, ALL of its hits precede
        # overflow. It suffices to check the first one fitting the cap.
        cutoff = p
        while cutoff:
            cutoff //= 2
            cols = [j for j, x in enumerate(labels) if x < cutoff]
            actual = [sum(hit(r, j) for j in cols) for r in rows[a:b]]
            if sum(actual) <= 32*n:
                assert all(x >= y for x, y in zip(hist, actual, strict=True))
                extra["witness"] += 1
                break
    t = perf_counter()
    for i, j in stream_report(m, n, key, hit, rng=coin, stats=st, _audit=audit):
        k = i*n+j
        assert 0 <= i < m and 0 <= j < n and not seen[k] and hit(i, j)
        seen[k] = 1
    assert sum(seen) == sum(counts) == st["outputs"]
    assert coin.reads == (4 if m and n else 0)
    assert st["bits"] == coin.reads*coin.width
    if not st["constant_scan"] and m and n:
        assert st["blocks"] == (len(positives)+n-1)//n
        assert st["nodes"] == st["splits"]+st["leaves"]
        assert st["depth"] <= (n-1).bit_length()
        assert st["splits"]*7*n <= sum(counts)
        assert st["splits"] == extra["witness"]
    if verbose:
        print("matrix", m, n, dict(st), dict(extra), f"{perf_counter()-t:.3f}s")
    return st, extra


def more():
    n = 127
    key = lambda i, j: j
    for bound in (32*n-1, 32*n, 32*n+1):
        q, r = divmod(bound, n)
        st, _ = check([n]*q+[r]+[0]*180, n, key, (0, 1, 0, 0), True)
        assert st["splits"] == int(bound > 32*n)
    # Many active blocks separated by gaps, and a full final partial block.
    st, _ = check([0, 1, 126, 127, 126, 0, 124, 0]*159, n, key, (1, 6, 4, 3), True)
    assert st["blocks"] > 1 and st["splits"] > 1
    # Full second layer of overflows with the 32n production cap.
    n = 577
    st, _ = check([n]*n, n, key, (0, 1, 0, 0), True)
    assert st["depth"] >= 2 and st["splits"] >= 16
    # Exercise the exceptional branch of the proof. A half sample sees
    # only the first 65 rows. The lower half carries almost all the mass.
    # The root and one child occupy the SAME mass and start bin.
    if "--full" in argv:
        n = 2080
        width = _prime(n)//2
        q = [width]*65+[1]*(n//2-65)+[n-width]*(n//2)
        key = lambda i, j: j if i < 65 else -j
        st, extra = check(q, n, key, (0, 1, 0, 0), True)
        assert extra["nested"] > 0 and st["depth"] >= 2
    # Distinct formal polynomials can agree on every small-field value.
    key = lambda i, j: j
    for n, a in [(73, (0, 0, 0, 0)), (3, (0, 2, 0, 1)), (2, (0, 1, 1, 0))]:
        st, _ = check([n]*220, n, key, a, True)
        assert st["constant_scan"] == int(n == 73)
    rng = Random(20261223)
    trials = 0
    for n in (1, 5, 17, 37, 61, 111, 149):
        w = (_prime(n)-1).bit_length()
        for t in range(18):
            m = rng.randrange(1, 3*n+1)
            xp = sorted(rng.choices(range(n+1), k=m))
            ys = sorted(rng.choices(range(n), k=n))
            add = [rng.randrange(-2*n, 2*n+1) for _ in ys]
            turn = 1 if t % 2 else -1
            key = lambda i, j: (abs(xp[i]-ys[j])+add[j], turn*j)
            q = [rng.choice((rng.randrange(n+1), n, 1, 0, n-1)) for _ in xp]
            check(q, n, key, tuple(rng.getrandbits(w) for _ in range(4)))
            trials += 1
    print("random matrices", trials)


def small():
    # Exhaust every field tape, every allowable write cap, and all
    # nonempty levels of a nested sample. Per-row lower counts at every
    # completed sublevel are necessary even after an exception.
    tests = 0
    for n in (2, 3, 5):
        p = _prime(n)
        m = n+2
        key = lambda i, j: ((2*j-i)**2, j)
        hit = lambda i, j: (2*j-i)**2 <= (1+3*i)
        want = [sum(hit(i, j) for j in range(n)) for i in range(m)]
        for a in product(range(p), repeat=4):
            labels = _labels(p, n, a)
            levels = []
            h = p
            while h:
                levels.append([sum(hit(i, j) and labels[j] < h for j in range(n))
                               for i in range(m)])
                h //= 2
            for limit in range(sum(want)+1):
                counts = [0]*m
                try:
                    report(m, n, key, hit, _schedule=(p, labels), _counts=counts,
                           limit=limit)
                except ReportLimitExceeded as err:
                    assert limit < sum(want) and err.args == (limit,)
                else:
                    assert counts == want
                assert sum(counts) == limit
                # Formal constants fall back to a scan in streaming.py.
                for lo in levels:
                    if sum(lo) <= limit:
                        assert all(y <= x for x, y in zip(counts, lo, strict=True))
                tests += 1
    print("all tapes x all caps", tests)

    # Empty and malformed requests.
    for m, n in [(0, 0), (1, 0), (0, 5)]:
        assert list(stream_report(m, n, None, None)) == []
    bad = [lambda: list(stream_report(-2, 1, None, None)),
           lambda: list(stream_report(True, 1, None, None)),
           lambda: list(stream_report(1, 1, None, None, coefficients=(0,))),
           lambda: list(stream_report(1, 1, None, None, coefficients=(2, 0, 0, 0))),
           lambda: report(2, 2, None, None, _counts=[0])]
    for fn in bad:
        try:
            fn()
        except ValueError:
            continue
        raise AssertionError("invalid request")
    print("rejected requests", len(bad))


if __name__ == "__main__":
    start = perf_counter()
    small()
    more()
    print("OK", round(perf_counter()-start, 3), "s")
