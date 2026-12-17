"""Independent digest of the selected column indices of an integer matrix."""
from collections import Counter
from hashlib import sha256
import sys
from pathlib import Path
from time import perf_counter

src = Path(sys.argv[1]) if len(sys.argv) == 2 else (
    Path(__file__).resolve().parents[2] / "projects" / "StructuredMinPlus")
sys.path.insert(0, str(src.resolve()))
from threshold import at_most
from random import Random


def value(i, j):
    return (abs(j-5*i)+(101*j*j+19*j+5) % 241)**2


def digest(rows):
    h, count, ids, total = sha256(), 0, 0, 0
    for i, columns in enumerate(rows):
        h.update((",".join(map(str, sorted(columns)))+"\n").encode("ascii"))
        count += len(columns)
        ids += sum(columns)
        total += sum(value(i, j) for j in columns)
    return h.hexdigest(), count, ids, total


def worst_case():
    # Force exactly the least useful sample, without affecting the input.
    class Last:
        @staticmethod
        def shuffle(a):
            a.reverse()

    widths = []
    for b in (1, 2, 3, 8, 31, 128, 256):
        st = Counter()
        ans = at_most(2*b, lambda r, c: c, [b-1], rng=Last(), stats=st)
        assert ans == [list(range(b))]
        assert st["peel_width"] == b*(b+1)//2
        widths.append(st["peel_width"])
    print("bad draws", widths)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    worst_case()
    q = [(20+(17*i+13) % 121)**2 for i in range(769)]
    st = Counter()
    t = perf_counter()
    got = digest(at_most(4096, value, q, stats=st, rng=Random(717)))
    dt = perf_counter()-t
    t = perf_counter()
    expected = digest([j for j in range(4096) if value(i, j) <= limit]
                      for i, limit in enumerate(q))
    assert got == expected == (
        "1c4e905df918ab7a3e84b04f3c7bad78e87b4b40edab1e3b05f736a9e56a62ec",
        26124, 50565221, 155109072)
    print("SHA-256, count, IDs, values", got)
    print(st, "reporter seconds", round(dt, 3),
          "scan seconds", round(perf_counter()-t, 3))
