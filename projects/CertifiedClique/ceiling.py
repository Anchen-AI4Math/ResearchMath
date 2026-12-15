"""Upper envelope of work removable by completion-bound cache cuts on a fixed DFS."""

import csv
import hashlib
import sys
from pathlib import Path

from pilot import FAMILIES, generate, offline, solve


def envelope(trace):
    done = {}
    total = 0
    covered = [0, 0]
    stack = []
    for enter, mask, slack in trace:
        if not enter:
            if stack.pop()[0] != mask:
                raise ValueError("broken traversal")
            done[mask] = min(slack, done.get(mask, sys.maxsize))
            continue
        size = mask.bit_count()
        total += size
        parent_exact, parent_any = stack[-1][1:] if stack else (False, False)
        exact = parent_exact or done.get(mask, sys.maxsize) <= slack
        either = parent_any or exact or any(old & mask == mask and b <= slack
                                           for old, b in done.items())
        stack.append((mask, exact, either))
        covered[0] += size * exact
        covered[1] += size * either
    if stack:
        raise ValueError("incomplete traversal")
    return total, *covered


def main(path):
    with path.open(newline="", encoding="utf-8") as inp:
        rows = list(csv.DictReader(inp))
    if [(r["family"], int(r["seed"])) for r in rows] != [(f, i) for f in FAMILIES for i in range(10)]:
        raise ValueError("expected 50 fixed rows")
    grouped = []
    for row in rows:
        family, seed = row["family"], int(row["seed"])
        adj = generate(family, seed)
        trace = []
        result = solve(adj, "plain", trace)
        fields = ["n", "omega", "nodes", "equal", "proper", "usable_equal", "usable_proper",
                  "exact_nodes", "exact_cuts", "superset_nodes", "superset_exact_cuts",
                  "superset_strict_cuts", "quotient_nodes"]
        counts = [len(adj), result[0], result[2], *offline(trace), *solve(adj, "exact")[2:4],
                  *solve(adj, "superset")[2:], solve(adj, "quotient")[2]]
        if (hashlib.sha256(str(adj).encode("ascii")).hexdigest() != row["sha256"]
                or counts != [int(row[k]) for k in fields]):
            raise ValueError(f"replay mismatch in {family} {seed}")
        total, exact, superset = envelope(trace)
        for mode, ceiling in [("exact", exact), ("superset", superset)]:
            events = []
            solve(adj, mode, events)
            # In a cached run, exit events count exactly the nodes colored.
            actual = total - sum(mask.bit_count() for enter, mask, _ in events if not enter)
            if not 0 <= actual <= ceiling:
                raise ValueError("cache saving outside envelope")
        grouped.append((family, total, exact, superset))

    print("family placements exact_ceiling superset_ceiling")
    for family in (*FAMILIES, "er", "all"):
        sums = [sum(r[i] for r in grouped if r[0].startswith(family) or family == "all")
                for i in range(1, 4)]
        print(family, *sums)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("results.csv"))
