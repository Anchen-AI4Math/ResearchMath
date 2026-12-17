"""Independent checks for the StructuredMinPlus arguments. Python 3.11+."""

from itertools import accumulate, product
from math import inf, isqrt
from pathlib import Path
from random import Random
import sys
from time import perf_counter

# Run on the assembled portfolio or pass the directory of the checked revision.
src = Path(sys.argv[1]) if len(sys.argv) == 2 else (
    Path(__file__).resolve().parents[2] / "projects" / "StructuredMinPlus")
sys.path.insert(0, str(src.resolve()))
from convolution import mixed, solve
import arbitrary
import product_bound


def smawk(rows, cols, cost):
    """Leftmost minimum per row for a full Monge matrix on ordered subsets."""
    if not rows:
        return {}
    reduced = []
    for c in cols:
        while reduced:
            r = rows[len(reduced) - 1]
            if cost(r, reduced[-1]) <= cost(r, c):
                break
            reduced.pop()
        if len(reduced) < len(rows):
            reduced.append(c)
    best = smawk(rows[1::2], reduced, cost)
    start = 0
    for k in range(0, len(rows), 2):
        row = rows[k]
        end = start
        if k + 1 == len(rows):
            end = len(reduced) - 1
        else:
            while reduced[end] != best[rows[k+1]]:
                end += 1
        best[row] = min(reduced[start:end+1], key=lambda j: cost(row, j))
        start = end
    return best


def alternate(values, kernel, x, y):
    """Test the row repair lemma with a separate implementation.

    Explicitly enumerate intervals on obstructed rows for transparency.
    This test does not implement the efficient interval enumeration in the proof.
    """
    height = max(map(abs, values + kernel))
    slope = 8 * height + 1
    n = len(values) + len(kernel) - 1
    def entry(t, p):
        j = t - x[p]
        z = min(max(j, 0), len(kernel) - 1)
        return values[x[p]] + kernel[z] + slope * abs(j - z)

    result = [inf] * n
    if not x:
        return result, 0
    opt = smawk(range(n), range(len(x)), entry)
    buckets = {}
    obstructed = 0
    for t in range(n):  # preserve row order within every dyadic bucket
        p = opt[t]
        j = t - x[p]
        if not 0 <= j < len(kernel):
            continue
        if j not in y:
            result[t] = entry(t, p)
            continue
        obstructed += 1
        # Partition each row into maximal allowed intervals, then dyadic blocks.
        lo = None
        for q in range(len(x) + 1):
            if q < len(x) and 0 <= t - x[q] < len(kernel) and t - x[q] not in y:
                if lo is None:
                    lo = q
            elif lo is not None:
                while lo < q:
                    width = 1
                    while lo % (2*width) == 0 and lo + 2*width <= q:
                        width *= 2
                    buckets.setdefault((lo, width), []).append(t)
                    lo += width
                lo = None
    for (lo, width), rows in buckets.items():
        for t, p in smawk(rows, range(lo, lo + width), entry).items():
            result[t] = min(result[t], entry(t, p))
    if obstructed > len(x) * len(y):
        raise AssertionError("too many obstructed rows")
    return result, obstructed


def check_mixed(a, g, x, y):
    want = [inf] * (len(a) + len(g) - 1)
    for i in x:
        for j, v in enumerate(g):
            if j not in y:
                want[i+j] = min(want[i+j], a[i] + v)
    actual = [inf] * len(want)
    b = [v if j not in y else -(10**18) for j, v in enumerate(g)]
    mixed(a, b, x, sorted(y), g, actual)
    alt, count = alternate(a, g, x, y)
    local = product_bound.mixed(a, g, x, sorted(y))
    masked = arbitrary.mixed(a, g, x, sorted(y))
    if not want == actual == alt == local == masked:
        raise AssertionError((a, g, x, y, want, actual, alt, local, masked))
    return count


def encode(a, bound, upward):
    h = len(a)
    length = isqrt(h**3 - 1) + 1 + 6*h
    base = ([max(0, i-h+1)*(4*bound+3) for i in range(length)]
            if upward else [4*bound+1] * length)
    out = base.copy()
    out[:h] = [v + (bound+1 if upward else 0) for v in a]
    for i in range(2*h, 5*h, 3):
        for j, delta in enumerate((0, 1, 0) if upward else (-1, 0, -1)):
            out[i+j] += delta
        if out[i] + out[i+2] >= 2*out[i+1]:
            raise AssertionError("lost witness triple")
    return out, (base, [i for i in range(length) if out[i] != base[i]])


def skew_family():
    """Opposite signs. Every one of the K*d distinct sums blocks its winner.

    See shared/ROUND2.md. Check the full output by a closed formula and
    the smaller instances independently by quadratic enumeration.
    """
    total, active = 0, 0
    for d in range(1, 9):
        k = 2**d
        step = 4*d
        n = k*step
        x = [1+i*step for i in range(k)]
        y = [1+4*j for j in range(d)]
        f = [0]*n
        a, b = f.copy(), f.copy()
        for i, p in enumerate(x):
            a[p] = -1-i
            if not a[p]+a[p+2] < 2*a[p+1]:
                raise AssertionError("missing dent witness")
        for p in y:
            b[p] = k+1
            if not b[p-1]+b[p+1] < 2*b[p]:
                raise AssertionError("missing spike witness")
        full = product_bound.solve(a, b)
        if full != arbitrary.solve(a, b):
            raise AssertionError(("masked convolution", d))
        tagged = product_bound.solve(a, b, (f, x), (f, y))
        partial = product_bound.mixed(a, f, x, y)
        opt = smawk(range(2*n-1), range(k),
                    lambda t, i: a[x[i]]+(8*(k+1)+1)*max(0, x[i]-t, t-x[i]-n+1))
        masked = set(y)
        count = 0
        for t in range(2*n-1):
            i = min(k-1, (t-1)//step)
            if i < 0 or t-x[i] >= n:
                i = -1
            elif t-x[i] in masked:
                if opt[t] != i:
                    raise AssertionError("wrong complete winner")
                count += 1
                i -= 1
            want = -i-1
            if n <= 256:
                exact = min(a[z]+b[t-z] for z in range(max(0, t-n+1), min(t+1, n)))
                if exact != want:
                    raise AssertionError("closed form")
            if full[t] != want or tagged[t] != want or partial[t] != (want if i >= 0 else inf):
                raise AssertionError((d, t, want, full[t], tagged[t], partial[t]))
        if count != k*d:
            raise AssertionError("missing blocked winners")
        active += count
        total += 2*n-1
    print(f"skew_families=8 max_length={n} outputs={total} blocked={active}")


def main():
    start = perf_counter()
    rng = Random(270121)
    obstructed = 0
    cases = 0
    for u, v in product(range(32), repeat=2):
        x = [i for i in range(5) if u >> i & 1]
        y = {j for j in range(5) if v >> j & 1}
        for a, g in [([0]*5, [0]*5), ([3, 1, -4, 1, 0], [4, 1, 0, 1, 4])]:
            obstructed += check_mixed(a, g, x, y)
            cases += 1
    for _ in range(800):
        n, m = rng.randint(1, 65), rng.randint(1, 65)
        a = rng.choices(range(-80, 81), k=n)
        g = list(accumulate(sorted(rng.choices(range(-8, 9), k=m-1)), initial=0))
        x = sorted(rng.sample(range(n), rng.randint(0, n)))
        y = set(rng.sample(range(m), rng.randint(0, m)))
        obstructed += check_mixed(a, g, x, y)
        cases += 1
    padded = 0
    for h in range(1, 5):
        for a, b in product(product((-1, 1), repeat=h), repeat=2):
            expected = [min(a[i]+b[t-i] for i in range(h) if 0 <= t-i < h)
                        for t in range(2*h-1)]
            for up in [True, False]:
                va, wa = encode(a, 1, up)
                vb, wb = encode(b, 1, up)
                out, _ = solve(va, vb, wa, wb)
                if [v - (4 if up else 0) for v in out[:2*h-1]] != expected:
                    raise AssertionError("padding failed")
                padded += 1
    print(f"mixed={cases} obstructed_rows={obstructed} padding={padded}")
    skew_family()
    print(f"elapsed={perf_counter()-start:.3f}s")


if __name__ == "__main__":
    main()
