"""Aggregate pilot.py output. Run with the path to the CSV or use results.csv."""
import csv
import statistics
import sys
from pathlib import Path

from pilot import FAMILIES, MODES

path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("results.csv")
with path.open(newline="", encoding="utf-8") as inp:
    rows = list(csv.DictReader(inp))
if [(r["family"], int(r["seed"])) for r in rows] != [(f, i) for f in FAMILIES for i in range(10)]:
    raise ValueError("missing or out-of-order observations")
counts = tuple(rows[0])[5:16]
print("family", *counts, *[f"{m}_ratio/wins" for m in MODES[1:]])
for family in (*FAMILIES, "er", "all"):
    group = [r for r in rows if r["family"].startswith(family) or family == "all"]
    values = [sum(int(r[k]) for r in group) for k in counts]
    for m in MODES[1:]:
        ratios = [float(r[m+"_us"]) / float(r["plain_us"]) for r in group]
        values.append(f"{statistics.median(ratios):.3f}/{sum(x < 1 for x in ratios)}")
    print(family, *values)
