"""Construct long cascades in the column stack and verify all required survivors."""
from collections import Counter
from pathlib import Path
from time import perf_counter
import sys

src = Path(sys.argv[1]) if len(sys.argv) == 2 else (
    Path(__file__).resolve().parents[2] / "projects" / "StructuredMinPlus")
sys.path.insert(0, str(src.resolve()))
from quotas import _shrink, report


def cascade(q, dormant):
    # All rows are identical. Increasing positives fill a bucket. Negative
    # arrivals precharge the pending list without popping that bucket.
    m = len(q)
    assert m and all(a >= b > 0 for a, b in zip(q, q[1:]))
    keys, best = [], []
    for i, k in enumerate(q):
        keys.extend(range(1+len(keys), 1+len(keys)+2*k))
        delta = k-q[i+1] if i+1 < m else 0
        for _ in range(delta):
            best.append(len(keys))
            keys.append(-len(keys)-1)
    shape = list(q)
    if dormant:
        # Leave a later column in a partial bucket past the active stack.
        shape.append(q[-1])
        keys.append(len(keys)+1)
    for _ in range(q[-1]):
        best.append(len(keys))
        keys.append(-len(keys)-1)
    assert len(best) == q[0]
    n = 4*sum(shape)+1
    keys.extend(range(1+len(keys), n+1))
    stats = Counter()
    keep = _shrink(list(range(len(shape))), list(range(n)), shape,
                   lambda r, c: (keys[c], c), stats)
    assert stats["pops"] == m and stats["replayed"] == sum(q)
    assert set(best) <= set(keep)
    got = report(n, lambda r, c: keys[c], shape)
    # Negative arrivals occur in strictly improving order.
    assert all(sorted(g) == best[-k:] for k, g in zip(shape, got))
    return stats


def main():
    if not __debug__:
        raise SystemExit("Assertions required")
    start, counts = perf_counter(), Counter()
    for q in [[1]*2049, [4]*1025, list(range(128, 0, -1)),
              [1 << i for i in range(12, -1, -1)]]:
        for dormant in (False, True):
            counts.update(cascade(q, dormant))
    print("cascades=8 max_depth=2049", dict(counts))
    print("seconds", round(perf_counter()-start, 3))


if __name__ == "__main__":
    main()
