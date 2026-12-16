# 2026-12-15 · M0 pilot

Local CPython 3.14.7, Windows x64, Intel i7-13650HX. Standard library only.
Base 916c9042a63d5314bacc5c42ed8c170d3aef6669. All inputs generated in
[pilot.py](pilot.py). Python's RNG seeds are 47 for tests and 71 for benchmarks.
Run from this directory. The original [bench.csv](bench.csv) and timings below
use [b1078c7](https://github.com/Anchen-AI4Math/ResearchMath/commit/b1078c7cb5c99136b528f8ffca5bcabf939e22f2).
During review we made the merge key explicitly the event position. Equal-position
masks need not arrive in numeric order. The sweep groups all ties before
emitting a word. [Review rerun](review.csv) records the revised implementation
with the same inputs, timing protocol and full prefix checks.

```sh
python pilot.py
python pilot.py --bench
```

Both commands exited 0. Elapsed wall times were 7.11 s and 18.32 s on a busy
host. The first checked 83,160 prefix transitions against an independent set DP
across four implementations. This includes all length-four lists on 0 through 5,
three caps, five widths, and 300 random lists including widths 63, 64 and 65.
All 4,095 nonempty subsets of 12 points at six widths passed the exact greedy
cover comparison, with equality H = 3K in 40 of 24,570 checks.

The second command verifies all benchmark prefixes before timing. It rotates
method order, using one warm-up and nine timed runs per fixed input. Median,
minimum and maximum are microseconds for all updates, excluding the common
initialization and oracle. The packed method uses native Python big integers.
The other three are Python loops. Input units sum pre-update state sizes
in nominal 64-bit words, points, runs or mixed tokens. They are neither byte
counts nor measured machine instructions.

| Family | Best fixed median (µs) | Mixed median (µs) | Best fixed units | Mixed units |
| --- | ---: | ---: | ---: | ---: |
| Sparse | 2137.7 (points) | 20993.0 | 4656 | 4365 |
| Dense | 142.2 (packed) | 5391.8 | 1193 | 307 |
| Even | 197.9 (packed) | 122690.5 | 7099 | 7099 |
| Switch | 21.1 (packed) | 580.2 | 548 | 72 |
| Mixed | 28.5 (packed) | 1404.3 | 423 | 89 |

The minimum units and minimum time columns optimize independently. Timings were
noisy, particularly on the sparse instance. No comparison to a native compressed
bitmap implementation or a large held-out sample has been performed.

Inspected Mathlib fc4f59e577feb1a4956671bc04ac18aaaf8cd842,
[Finset.subsetSum](https://github.com/leanprover-community/mathlib4/blob/fc4f59e577feb1a4956671bc04ac18aaaf8cd842/Mathlib/Combinatorics/Additive/SubsetSum.lean).
For repeated items a formalization would need indexed occurrences. No Lean changes.

## 2026-12-16 · second review

[Decision and derivation](REVIEW.md) at base b3ad08cfea98025460df9f4389b4525325cee9cc.
Reviewed the current board and open PRs and rechecked Mathlib at the same pin.
From projects/AdaptiveSubsetSum on Windows x86-64 with CPython 3.14.7
run `python -B stream_check.py` and `python -B pilot.py`. Both exited 0.
The new check took 0.439 s internally. The existing 83,160 prefix checks
and 24,570 cover checks still passed. No external code or inputs were run.

The new script uses (length, payload) records. It tests both payload widths
for w = 4, 5, 8 on all subsets of each domain of 1 through 10 bits, including
the empty set. The 12,276 size cases and 135,156 updates compare with the
greedy cover oracle and a direct integer shift, OR and mask. It also checks
854 boundary cases including long fills, shifts across the last word and
logical domains up to 2^64 bits without materializing them, three reachable
near-tight examples, and rejection of a negative weight. Counter splitting
is checked arithmetically, with no binary serialization or library timings.
All test generation is deterministic.
