"""Two disjoint samples reduce arbitrary row quotas to threshold reports.

Use guarded=True for the expected-linear complete TM reporter in GUARDS.md.
The two older reference backends remain available. See SAMPLES.md.
All returned column IDs are zero-based, in arbitrary order.
"""
from collections import Counter
from random import Random

from arbitrary import minima
from product_bound import _smawk
from quotas import _take
from threshold import ReportLimitExceeded, report as threshold_report


def _reports(jobs, width, key, certify, stats):
    """Each job contains (row, lo, hi, pivot) in local column numbers."""
    if not jobs:
        return []
    stats["batches"] += 1
    stats["report_width"] += width

    def scan(r, lo, hi, j):
        t = key(r, j)
        stats["scan_cells"] += hi-lo
        return [x for x in range(lo, hi) if key(r, x) <= t]

    if not certify:
        return [scan(*job) for job in jobs]

    # On a complete TM matrix, grow the contiguous component containing
    # the pivot. Find a minimum outside it via the earlier masked routine.
    masks = [[] for _ in range(width)]
    result = []
    for i, (r, lo, hi, j) in enumerate(jobs):
        assert lo == 0 and hi == width
        t = key(r, j)
        a, b = j, j+1
        while a and key(r, a-1) <= t:
            a -= 1
        while b < width and key(r, b) <= t:
            b += 1
        result.append(list(range(a, b)))
        for x in result[-1]:
            masks[x].append(i)
    outside = minima(len(jobs), width, lambda i, x: key(jobs[i][0], x),
                     masks.__getitem__)
    for i, x in enumerate(outside):
        r, lo, hi, j = jobs[i]
        if x is not None and key(r, x) <= key(r, j):
            stats["rescans"] += 1
            result[i] = scan(r, lo, hi, j)
    return result


def _split(n, rng):
    """Ordered disjoint uniform subsets of size floor(n/4)."""
    perm = list(range(n))
    rng.shuffle(perm)
    b = n//4
    labels = bytearray(n)
    for j in perm[:b]:
        labels[j] = 1
    for j in perm[b:2*b]:
        labels[j] = 2
    return tuple([j for j, z in enumerate(labels) if z == t] for t in (1, 2))


def select(n, cost, quotas, *, rng=None, stats=None, bounds=None, certify=True,
           guarded=False):
    """Unsorted best columns under (cost(i, j), j), clipping excess quotas.

    With bounds=None require a complete leftmost totally monotone matrix.
    Otherwise supply one valid half-open interval per row. Partial inputs use
    scans for minima and reports, so even irregular interval masks are safe.
    Use exact values. guarded=True selects the new reporter on complete
    inputs. Otherwise set certify=False for a plain threshold scan on full
    inputs. Guarded calls restart the whole selection on budget overflow.
    For counters pass a fresh Counter or dict. Python's seeded
    shuffle is for reproduction, the proof assumes fresh uniform draws.
    """
    if type(n) is not int or n < 0:
        raise ValueError("width")
    m = len(quotas)
    if guarded and bounds is not None:
        raise ValueError("guarded reporting needs a complete matrix")
    if bounds is not None and len(bounds) != m:
        raise ValueError("bounds")
    rng = Random() if rng is None else rng
    st = Counter()
    out = [[] for _ in quotas]
    root = []
    for r, q in enumerate(quotas):
        if type(q) is not int or q < 0:
            raise ValueError("quota")
        lo, hi = (0, n) if bounds is None else bounds[r]
        if type(lo) is not int or type(hi) is not int or not 0 <= lo <= hi <= n:
            raise ValueError("interval")
        if q and lo < hi:
            root.append((r, lo, hi, min(q, hi-lo)))

    def solve(cols, rows, depth):
        nonlocal remaining
        w = len(cols)
        st["nodes"] += 1
        st["width"] += w
        st["depth"] = max(st["depth"], depth)
        st["demand"] += sum(q for _, _, _, q in rows)
        answer = [None]*len(rows)

        def key(r, x):
            return cost(r, cols[x]), cols[x]

        singles, active = [], []
        for i, (r, lo, hi, q) in enumerate(rows):
            if q == 1 and bounds is None:
                singles.append(i)
            elif q == 1 or (q+1)//2 > w//4:
                st["direct_cells"] += hi-lo
                answer[i] = _take(list(range(lo, hi)), q, lambda x: key(r, x))
            else:
                active.append(i)
        if singles:
            wins = _smawk(len(singles), w, lambda j, x: key(rows[singles[j]][0], x))
            for i, x in zip(singles, wins):
                answer[i] = [x]
        if not active:
            return answer

        # Always use the original parent for each report, also on retry.
        for attempt, pos in enumerate(_split(w, rng)):
            if not active:
                break
            prefix = [0]*(w+1)
            for x in pos:
                prefix[x+1] = 1
            for x in range(w):
                prefix[x+1] += prefix[x]
            child, owner = [], []
            for i in active:
                r, lo, hi, q = rows[i]
                k = (q+1)//2
                if prefix[hi]-prefix[lo] < k:
                    # The entire defined row is the conceptual report.
                    st["short"] += 1
                    st["reported"] += hi-lo
                    answer[i] = _take(list(range(lo, hi)), q, lambda x: key(r, x))
                else:
                    owner.append(i)
                    child.append((r, prefix[lo], prefix[hi], k))
            if not child:
                break
            sub = solve([cols[x] for x in pos], child, depth+1)
            jobs = []
            for i, chosen in zip(owner, sub, strict=True):
                r, lo, hi, q = rows[i]
                assert len(chosen) == (q+1)//2
                pivot = max((pos[x] for x in chosen), key=lambda x: key(r, x))
                jobs.append((r, lo, hi, pivot))
            if guarded:
                caps = [key(r, pivot) for r, _, _, pivot in jobs]
                metrics = Counter()

                def entry(i, x):
                    return key(jobs[i][0], x)

                reports = threshold_report(len(jobs), w, entry,
                                           lambda i, x: entry(i, x) <= caps[i],
                                           rng=rng, stats=metrics, limit=remaining)
                remaining -= metrics["outputs"]
                st["batches"] += 1
                st["report_width"] += w
                st.update({"guard_"+k: v for k, v in metrics.items()})
            else:
                reports = _reports(jobs, w, key, certify and bounds is None, st)
            active = []
            for i, candidates in zip(owner, reports, strict=True):
                r, lo, hi, q = rows[i]
                st["reported"] += len(candidates)
                if len(candidates) < q:
                    assert not attempt, "overlapping or invalid sample answers"
                    st["retries"] += 1
                    active.append(i)
                else:
                    answer[i] = _take(candidates, q, lambda x: key(r, x))
        assert all(a is not None for a in answer)
        return answer

    if root:
        budget = 64*sum(q for _, _, _, q in root)
        while True:
            remaining = budget
            try:
                replies = solve(list(range(n)), root, 0)
                break
            except ReportLimitExceeded:
                if not guarded:
                    raise
                st["budget_restarts"] += 1
        for (r, _, _, q), selected in zip(root, replies, strict=True):
            assert len(selected) == q
            out[r] = selected
    if stats is not None:
        stats.update(st)
    return out


def witnesses(a, b, quotas, *, rng=None, stats=None, certify=True, guarded=False):
    """Unrestricted quotas for all convolution diagonals, b discrete convex."""
    if not a or not b or len(quotas) != len(a)+len(b)-1:
        raise ValueError("shape")
    if any(x+z < 2*y for x, y, z in zip(b, b[1:], b[2:])):
        raise ValueError("nonconvex")
    n, last = len(a), len(b)-1
    slope = 4*max(max(map(abs, a)), max(map(abs, b)))+1

    def cost(t, i):
        j = min(last, max(0, t-i))
        return a[i]+b[j]+slope*abs(t-i-j)

    if any(type(k) is not int or k < 0 for k in quotas):
        raise ValueError("quota")
    clipped = [min(q, n, last+1, t+1, n+last-t) for t, q in enumerate(quotas)]
    return select(n, cost, clipped, rng=rng, stats=stats, certify=certify,
                  guarded=guarded)
