# Output-Sensitive Reporting and Selection in Totally Monotone Matrices

**Current local study.** See the [journal manuscript and build instructions](journal/README.md),
[supplement](../REPRODUCE.md), [technical review](../REVIEW10.md) and
[contribution record](../ROUND10_PRIOR.md). The public draft below
records the earlier results and remains available at its original version.
The current version includes linear workspace, fixed budgets of random
bits for both selections, deterministic verification of a proposed
row-ordered stream on complete matrices, and two bounds for arbitrary
interval columns.

[Manuscript source](reporting.tex) · [Search record](../ROUND9_PRIOR.md) · [Measurements](../PROGRESS.md) · [Failure cases](../FAILED.md)

Internal research draft, 17 December 2026. No author list or venue has
been assigned. The reporting result is Theorem 1.
Theorem 2 gives random-bit bounds under the arithmetic assumptions of Appendix A. The two corollaries
and the lower bound use the models specified in Sections 2 and 9.
Priority is unresolved. No external review or submission is implied.

## Read and reproduce

The source is standalone. Run `tectonic reporting.tex` in this directory
or run XeLaTeX twice with an output directory outside the tracked tree.
Tested with Tectonic 0.17.0+20260731. The sixteen-page PDF is a local build
product. LF-normalized SHA-256 of the source is
`39f4a64c4affb77a1eca3a9f457abbbb02ec8e96da3e04a6050e15d442e5bee6`.

From `projects/StructuredMinPlus` with CPython 3.14.7, assertions enabled,
no third-party packages and the seeds embedded in each driver, run

~~~sh
python -B -S check_guards.py --full
python -B -S check_storage.py
python -B -S check_short_seed.py
python -B -S check_samples.py
python -B -S global_selection.py
python -B -S bench_guards.py
~~~

| Sections | What to check |
| --- | --- |
| 3–4 | [threshold.py](../threshold.py) uses ordered winner runs, drops columns only after the two available boundary tests and restores the incoming rows on ascent. An empty side requires no test. |
| 5–6 | [check_guards.py](../check_guards.py) recomputes winners using **all** eligible sample columns. It checks the light count and both weighted inequalities over first draws in exact integers. A skipped stage contributes zero. |
| 7 | [samples.py](../samples.py) requires `guarded=True` and complete rows for the manuscript bound. Older backends serve as controls. Reports draw from the same remaining allowance at all depths. |
| 8 | [global_selection.py](../global_selection.py) uses draw indices for multiplicity but lists each cell once. `_take` preserves the original order of retained rows. |
| 7–9 | [check_storage.py](../check_storage.py) forces an oversized attempt before ordinary seeded samples. It tests limits, invalid bounds, zero-hit children and row restoration. Its two uncapped lengths are exact formulas for the forced first reports. |

## Short-seed variants

[Implementation](../short_seed.py) · [Independent cases](../check_short_seed.py)

Use strict keys. For example, in the strict right-win convention, use
a function `key(i,j)` returning `(A[i][j], i, j)`. In the weak right-win
convention negate the final column index. Distinct global keys are
needed only for global selection.

~~~python
from random import Random
from short_seed import short_report, short_quotas, short_global

key = lambda i, j: (abs(i-j), i, j)
hits = short_report(3, 11, key, lambda i, j: abs(i-j) <= 1, rng=Random(19))
assert hits == [[0, 1], [0, 1, 2], [1, 2, 3]]
rows = short_quotas(11, key, [1, 3, 2], rng=Random(20))
best = short_global(3, 11, key, 3, rng=Random(21))
assert sorted(best) == [(0, 0), (1, 1), (2, 2)]
~~~

Reporting reads four fixed-length random words. The selectors use
rejection sampling for exact field coefficients and retry failed
attempts. `stats` can be a Counter. Its bits entry counts requested
random bits, excluding PRNG internals. Supplying four explicit field
coefficients fixes the reporting schedule and removes its time guarantee.
The original uniform half reporter remains the default in threshold.py.
For windows, `window_key` takes nonempty half-open intervals, validates
both endpoint sequences and never calls the value oracle on a blank.
Clip quotas and the global request to legal counts before selection.

The code uses zero-based IDs. The word bounds count live algorithmic
storage, including output. Python allocator behavior, counters and audit
callbacks are outside the RAM analysis. The guarantees assume fresh
uniform draws and the stated input promises. Pseudorandom tests have
finite support. The notes in [GUARDS.md](../GUARDS.md) predate the
storage limits. The manuscript supersedes their implementation details.
