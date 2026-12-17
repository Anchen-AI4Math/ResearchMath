"""Independent digest of the selected column indices of an integer matrix."""
from collections import Counter
from hashlib import sha256
import sys
from pathlib import Path
from time import perf_counter

src = Path(sys.argv[1]) if len(sys.argv) == 2 else (
    Path(__file__).resolve().parents[2] / "projects" / "StructuredMinPlus")
sys.path.insert(0, str(src.resolve()))
from frontier import frontier


def value(i, j):
    return (j-4*i-2)**2 + 41*((97*j*j+13*j+91) % 1103)


def digest(rows):
    h, count, ids, total = sha256(), 0, 0, 0
    for i, columns in enumerate(rows):
        h.update((",".join(map(str, sorted(columns)))+"\n").encode("ascii"))
        count += len(columns)
        ids += sum(columns)
        total += sum(value(i, j) for j in columns)
    return h.hexdigest(), count, ids, total


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    q = [1 << ((71*i*i+19*i+3) % 10) for i in range(1023)]
    st = Counter()
    t = perf_counter()
    got = digest(frontier(4096, value, q, stats=st))
    dt = perf_counter()-t
    t = perf_counter()
    expected = digest(sorted(range(4096), key=lambda j: (value(i, j), j))[:k]
                      for i, k in enumerate(q))
    assert got == expected
    print("SHA-256, count, IDs, values", got)
    print("layers", st["layers"], "frontier seconds", round(dt, 3),
          "sorting seconds", round(perf_counter()-t, 3))
