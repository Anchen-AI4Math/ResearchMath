"""Adversarial checks independent of the frontier scheduling code."""
from collections import Counter
from pathlib import Path
import sys
from time import perf_counter

src = Path(sys.argv[1]) if len(sys.argv) == 2 else (
    Path(__file__).resolve().parents[2] / "projects" / "StructuredMinPlus")
sys.path.insert(0, str(src.resolve()))
from frontier import frontier


def rising():
    # Later columns move ahead and no earlier inversion is lost.
    tail = list(range(37, 65))
    four = list(range(33, 37))
    early = four + list(range(28)) + [32] + list(range(28, 32)) + tail
    middle = four + [32] + list(range(32)) + tail
    late = four + tail + [32] + list(range(32))
    ranks = [[order.index(j) for j in range(65)]
             for order in [early, early, middle, late, late]]
    for a, b in zip(ranks, ranks[1:]):
        assert all(a[i] < a[j] or b[i] > b[j] for j in range(65) for i in range(j))
    q = [1, 16, 8, 16, 1]
    assert 32 < sorted(early[:4])[1] and 32 not in early[:4]
    assert sorted(early[:32])[15] < 32 < sorted(late[:32])[15]
    assert 32 not in early[:32] + late[:32] and middle.index(32) == 4
    st = Counter()
    out = frontier(65, lambda r, c: ranks[r][c], q, stats=st)
    assert st["layers"] == 2 and st["jobs"] == 3
    assert all(sorted(rep) == sorted(sorted(range(65), key=row.__getitem__)[:k])
               for k, row, rep in zip(q, ranks, out))
    assert 32 in out[2]
    print("priority counterexample, rank", 1+ranks[2][32])


def tight(h):
    # Perfect binary tree in inorder. Centers are one-based in row number.
    m, D, E = (1 << h)-1, 8*h, 2 << h
    n = 2*E+(m+1)*D
    q = [r & -r for r in range(1, m+1)]
    a = [E+r*D for r in range(1, m+1)]
    st = Counter()
    got = frontier(n, lambda r, c: abs(c-a[r]), q, stats=st)
    assert sum(q) == h*(1 << (h-1))
    assert st["strahler"] == st["layers"] == h
    for r, k in enumerate(q):
        left = a[r]-k//2
        assert sorted(got[r]) == list(range(left, left+k))

    # Independent count for rightward continuation on equal subtree orders.
    frontier_intervals = [(0, m)]
    assigned = 0
    while frontier_intervals:
        later = []
        for lo, hi in frontier_intervals:
            t = 2*q[(lo+hi)//2]
            left = a[lo-1]+t if lo else 0
            right = a[hi]-t if hi < m else n
            assigned += max(0, right-left)
            while lo < hi:
                mid = (lo+hi)//2
                if mid > lo:
                    later.append((lo, mid))
                lo = mid+1
        frontier_intervals = later
    assert st["awarded"] == assigned
    print(h, m, n, sum(q), assigned, round(assigned/(n*h), 5))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    start = perf_counter()
    rising()
    print("h m n demand assigned ratio")
    for h in (2, 4, 6, 8, 10):
        tight(h)
    print("seconds", round(perf_counter()-start, 3))
