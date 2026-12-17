# Output-Sensitive Reporting and Selection in Totally Monotone Matrices

[Manuscript source](reporting.tex) · [Search record](../ROUND8_PRIOR.md) · [Measurements](../PROGRESS.md) · [Failure cases](../FAILED.md)

Internal research draft, 17 December 2026. No author list or venue has
been assigned. The working claim is in Theorem 1. The two corollaries
and the lower bound use the models specified in Sections 2 and 9.
Priority is unresolved. No external review or submission is implied.

## Read and reproduce

The source is standalone. Run `tectonic reporting.tex` in this directory
or run XeLaTeX twice with an output directory outside the tracked tree.
Tested with Tectonic 0.17.0+20260731. The nine-page PDF is a local build
product. LF-normalized SHA-256 of the source is
`57645349b69002b1d0c920a1b9fc39dedf2c46bf9ba56a6847f1c44cb41868c9`.

From `projects/StructuredMinPlus` with CPython 3.14.7, assertions enabled,
no third-party packages and the seeds embedded in each driver, run

~~~sh
python -B -S check_guards.py --full
python -B -S check_storage.py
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

The code uses zero-based IDs. The word bounds count live algorithmic
storage, including output. Python allocator behavior, counters and audit
callbacks are outside the RAM analysis. The guarantees assume fresh
uniform draws and the stated input promises. Pseudorandom tests have
finite support. The notes in [GUARDS.md](../GUARDS.md) predate the
storage limits. The manuscript supersedes their implementation details.
