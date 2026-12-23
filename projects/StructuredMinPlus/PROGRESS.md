# C · StructuredMinPlus · M0

**23–24 December 2026, local journal study.** [New draft](paper/journal/README.md)
· [evidence and timings](ROUND10.md) · [literature](ROUND10_PRIOR.md)
· [review map](REVIEW10.md). The public Round 9 head is unchanged.
Worst-case linear workspace and logarithmic bits for all three interfaces
are now proposed, including two interval-column extensions. For complete
matrices a deterministic one-pass checker needs only the proposed
row-ordered answer and the input. All 17 offline drivers passed on a
clean archive extraction. Seven standalone Lean files cover 83 theorems
with explicit assumptions, short of an end-to-end
proof. No publication, peer review or external priority check is implied.

**2026-12-15, DRAFT.** Recommend a short independent proof and priority
review. The [two paper arguments](RESULTS.md) are candidates for L2 on
mathematical merit, with L1 experimental support. No originality certification.
The original target and its decision tests are in [HYPOTHESES](HYPOTHESES.md).

* Base commit 916c9042a63d5314bacc5c42ed8c170d3aef6669, branch m0/minplus.
  Pinned Lean v4.36.0 and Mathlib fc4f59e577feb1a4956671bc04ac18aaaf8cd842.
  Searched Mathlib for min-plus, Monge arrays, convex convolution and
  SMAWK. Analysis.Convex.Function provides ordinary convex functions.
  No directly reusable algorithm located. No Lean changes.
* Python 3.14.7, Windows, standard library, exact integers and rational
  interpolation. All test data are generated locally. From repository root
  run `python -B projects/StructuredMinPlus/check.py`.
  One local run exited 0 in 8.195 s of in-script wall time.
  `python scripts/check.py` also exited 0. No speedup benchmark.
* The tests compare repair cost against exhaustive deletion for all 3,279
  nonempty ternary arrays up to length 7. They compare every output against
  direct convolution on 14,400 ordered pairs through length 4, all 4,096
  pairs of masks over two specified six-point quadratic profiles, and
  500 random pairs seeded with 20261215 in both inferred and explicit
  modes. The two explicit suites total 40,462 alternating jumps.
  Random lengths are 1 through 64 with perturbations up to $10^{50}$.
  The clean scan also asserts the $2uv$ charge bound per case.
* SHA256 of committed LF blobs for convolution.py and check.py, respectively,
  are d46735198e9de31692abe28c275d62190e1bae1a36b9bf6a8e589dcd77ba3278
  and 81b2864b860acfa1390ed721933396963bc7b22f0b9e744d90066185b168ec42.
  The explicit API takes exact finite samples and integer indices. Six
  negative cases reject wrong length, non-convexity, unmarked changes,
  duplicate indices, ordering errors and out-of-range indices. The default
  path infers its own mask.
* The accelerated variant for unequal parameters and the downward shortcut
  are paper arguments only. A trusted baseline for value correctness
  does not establish a timing improvement. See [failures](FAILED.md)
  and [next tasks](NEXT.md).

## Composition review

The [non-closure proof](COMPOSITION.md) shows that one downward edit can
generate a linear edit count after a multiple-choice knapsack merge.
The coordinator ran `python -B composition.py` in this directory on the same
Windows and Python setup. All 32 generated profiles and 528 disjoint witness
triples passed in 0.479 s, exit 0. This is an obstruction to a local invariant.
The complexity of an entire merge tree remains open.

## Priority review · 2026-12-16

Reviewed the candidate at 652c138571becf15d68b577eef355087d3ea6932 on
m0/minplus. The [comparison table and separating inputs](PRIORITY.md)
isolate the contribution still at issue. Existing rectangular subcolumn
queries suffice for the old mixed-term time bound. The full edit theorem
and the proposed grouping for very unequal mask sizes require separate
arguments. The search remains incomplete, with no L3 determination.

On Windows x64, Python 3.14.7, run
`python -B projects/StructuredMinPlus/separation.py` from the repository root.
Exit 0 in 0.213 s of internal elapsed time. The checks covered 20 integer
profiles, 1,258 residue classes over all tested small step sizes, and direct
quadratic verification of three complete convolutions. The finite checks
are regressions for the paper argument. No Lean changes or external
inputs were needed for the tests.

## Product bound · 2026-12-16

[PRODUCT.md](PRODUCT.md) now supplies an all-ratios argument and an exponent
transfer. Two independent internal reads covered window edges, reverse
tie order and block accounting. A further pass checked the implementation
and both signs in the reduction. External review and priority are pending.

From projects/StructuredMinPlus on Windows x64 with CPython 3.14.7, each
command below exited 0. Times are local internal seconds, with no speed
comparison. Inputs are generated. The new suite uses seed 20261216.

| Command | Seconds | Coverage |
| --- | ---: | --- |
| `python -B check_product.py` | 13.709 | 12,288 matrix/mask cases for three 3 by 4 matrices, 30 boundary and targeted cases, 800 random Monge cases, 6 invalid masks rejected. 14,400 ternary sequence pairs, 4,096 mask pairs and 400 random pairs versus direct minimization. 666 signed padding calls reconstructed 210 convolutions. |
| `python -B separation.py` | 0.526 | 20 profiles, 1,258 residue classes and 3 full convolutions compared with both implementations and a quadratic reference. |
| `python -B check.py` | 3.173 | Original repair, jump, completion rejection and convolution suite. |
| `python -B composition.py` | 0.267 | 32 profiles and 528 witness triples. |

The first command also tests six matrices with 2,051 to 66,371 rows.
Every row's original winner is blocked. At degree 31 the 66,371 by 2,141
case used 1,132,281 entry lookups. In all six cases the maximum number
of passes over any column's mask was four and the tie-broken result
matched a closed-form neighbor. The signed padding tests use $7h$ slots
per side and every block size from 1 through $h$ for $1\le h\le14$.
The exponent argument is mathematical. Timings and test counts do not
prove the bound. The repository source policy check also passed.

## General baseline and tensor check · 2026-12-16

Correction to dcedac7. The earlier MinConv conjecture is refuted in
the relevant model. [LITERATURE.md](LITERATURE.md) gives the reduction.
The paper upper bound and its implementation are unchanged.

Read OpenAI's public ATG source at d8a83e95f2784780115951f4e26343f0de305676
and Theorem 1.1 in the 11 December PDF. [TENSOR.md](TENSOR.md) gives
a restricted consequence with a proof using equal histograms. On the
same Windows and Python setup `python -B check_tensor.py` exited 0 in
0.154 s. It checked 71,203 pairs across 25 squared-norm examples,
6,537 irregular-support pairs, 1,320 entries of projected integer lifts
and 49,824 carry-free outputs. No external proof was recompiled.

On the same setup `python -B check_transfer.py` exited 0 in 0.795 s.
For 14,400 exhaustive ternary pairs and 250 random pairs (seed 20261216)
it evaluated the distance products naively and compared every blocked
answer with direct convolution. This tests indices, finite padding and
recombination. It does not implement or verify the cited fast product.

## 17 December · arbitrary masks and prime valuations

Base 5a22deaa36a030d4398415763fad170f0572d8e0. [Literature review](ROUND3_PRIOR.md)
in fc1c131. No Lean library changes. Commands below run in this folder.
All Python tests use assertions and generated inputs only. Windows x64,
CPython 3.14.7, internal wall times, exit 0.

| Command | Seconds | Evidence |
| --- | ---: | --- |
| `python -B check_arbitrary.py` | 22.731 | Both variants against direct search on 106,432 TM matrix/mask pairs (all ternary 2 by 3 and binary 3 by 3 TM inputs), 750 random cases, six malformed inputs rejected, boundary and skew families. Also 14,400 ternary convolution pairs via the default variant. |
| `python -B -S stress_tm.py` | 3.817 | Independent generator, seed 270317. 1,800 cases, 1,280,392 cells and 412,967 holes. 1,545 cases violate Monge differences and 1,587 contain ties. Inversion inclusion checked row by row. |
| `python -B check_valuation.py` | 0.464 | 109,072 restricted middle-output codes tested, 64 valid. 337,302 lists of units, 30,051 ordinary outputs and seven edge cases. Tests cover finite instances only. |
| `python -B -S batch_tm.py` | 46.771 | Exact reproduction of all eight remote batches on a second interpreter. |

The blocked-square run at d = 128 used 221,914 oracle calls for the
default method with 16,384 rows, 16,384 columns and 16,384 holes.
The alternate row routine handled 1,100 nested exclusions with an explicit
stack. Tests bound column work, row participations, mask scans and batch
counts. No wall-time speedup is inferred.

### Remote replication

One private OpenMathOS VM task, one worker, ran
`python3 -B -S batch_tm.py` with CPython 3.12.14 in 17.018 s.
No third-party packages. A model launched the command and aggregated
the counters. Verification used the machine-readable output directly.
Every per-seed count and all five LF-normalized source SHA-256 values
matched the local replay. The command emits its hashes and counts as JSON.

| Seed | Tests | Cells | Holes | Non-Monge | Ties |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 171216 | 1800 | 1866751 | 590793 | 1737 | 1735 |
| 171217 | 1800 | 1980149 | 646023 | 1754 | 1744 |
| 171218 | 1800 | 1972420 | 629666 | 1742 | 1728 |
| 171219 | 1800 | 1924082 | 603981 | 1734 | 1743 |
| 171220 | 1800 | 1934857 | 639478 | 1733 | 1733 |
| 171221 | 1800 | 1953082 | 606884 | 1725 | 1747 |
| 171222 | 1800 | 1898568 | 578032 | 1734 | 1736 |
| 171223 | 1800 | 1876658 | 578176 | 1733 | 1733 |
| Total | 14400 | 15406567 | 4873033 | 13892 | 13899 |

These are correctness tests against direct search. They exercise the
same code on two machines. They do not constitute an independent proof,
a claim of literature priority or a comparison of hardware performance.

## Fourth review · 2026-12-17

Started from 09ab25b, with plan b2dad77 on the coordinator branch.
Checked the library board, all seven open study and coordinator drafts,
and Mathlib fc4f59e5. [Full-text update](ROUND4_PRIOR.md). Independent
review raised the dormant-bucket issue. The [paper proof](QUOTAS.md)
now uses induction on entry depth, and one live list for each recursive
call. The test code checks ordering and accounting at runtime.
Use CPython with assertions on. All new inputs are synthetic.

| Command from this folder | Seconds | Observations |
| --- | ---: | --- |
| `python -B -S check_quotas.py` | 4.148 | 44,991 exhaustive cases from strict 2 by 4 and 3 by 3 orders with arbitrary quotas and binary 2 by 3 matrices with every exclusion mask and quota. 960 additional generated inputs, boundary shapes, wrong-direction regression and 6 rejections. |
| `python -B -S witnesses.py` | 3.842 | 17,280 small and 500 generated convolutions versus direct sorting. Rejected a nonconvex kernel. |
| `python -B -S check_offset.py` | 0.935 | Offset 1, cap 2, standard costs 0 or 1. Accepted 0 of 4,096 coefficient arrays modulo 8 and 72 of 531,441 modulo 27. Also 16 cases at the lower cap boundary. |
| `lean -j1 -DwarningAsError=true QuotaCut.lean` | 3.872 | Four named theorems, each reporting no axiom dependencies. Lean 4.36.0 (611c117b) with Init alone. First attempts relied on unimported order names and incorrect named arguments. Explicit natural-number lemmas resolved both. |
| `python -B -S batch_quotas.py` | 28.081 local, 8.491 remote | Eight seeds 271218 through 271225. Each ran 1,500 comparisons against sorting. |

Windows CPython 3.14.7 locally. One private OpenMathOS worker used
CPython 3.12.14. The per-seed dictionaries and the three LF-normalized
source hashes matched exactly. The program outputs both as JSON.
12,000 matrices had 19,578,215 cells, 616,197 exclusions and 11,745
inputs with ties. Counters recorded 498,056 pops, 691,811 column replays
and 995,981 permanent stack deletions. The runs include arbitrary quotas
using the public fallback and nonincreasing requests using the core.
Two machines executing the same files verify reproducibility. Timings
are not a speed comparison. No Lean proof of the algorithm is claimed.

## Fifth review · 2026-12-17

Plan 581cc0a. Study start 547fd06, then [prior audit](ROUND5_PRIOR.md)
at 3fe20a6. Checked the library board, open PRs and Mathlib fc4f59e5.
No changes to Lean imports or the library root in this study. The
coordinator adds a separate local certificate about replay confinement.

All runs below use Windows CPython 3.14.7 locally, assertions enabled.
Use the project directory. Only synthetic matrices are needed.

| Command | Seconds | Result |
| --- | ---: | --- |
| `python -B -S check_frontier.py` | 6.435 | 58,596 successor queries, 29,523 schedules, 41,216 exhaustive cases, 640 random cases, four rising and falling families, four degenerate dimensions, six invalid inputs rejected. |
| `python -B -S batch_frontier.py` | 24.379 | 8,000 cases over seeds 172010 through 172017, 14,891,091 cells and 391,419 exclusions. 7,912 cases used more than one layer. |

Tests compare each inflated anchor set and every final answer against
direct sorting. In the batch, 82,453 jobs used 2,284,530 candidate
column memberships, including 785,146 exclusive assignments. The batch
script reports counts by seed and hashes five LF-normalized source
files. The full batch was repeated after the accounting correction in
[the failure log](FAILED.md), with identical counters. No speed claim.

The coordinator's `shared/scripts/review_frontier.py` compares an exact
formula against independent algorithm counters for five sizes, including
the [tight family](FRONTIER_LIMITS.md), and tests a counterexample to
processing gaps in row order. Its `shared/scripts/row_digest.py`
checks one additional synthetic integer matrix against sorting. These
commands are available in the combined snapshot. The 8,000 cases above
are local tests only.

## Sixth review · 2026-12-17

Plan b569dc4 on the coordination branch. Study start 6844bad,
[priority search](ROUND6_PRIOR.md) at 593dbd6. Reviewed the full
argument against Chan's §§2–5. Theorem 5.2 is a comparison, **not**
a dependency of [the reduction](SAMPLES.md). No additional input
files or downloaded code. All data below are synthetic. Local Windows
CPython 3.14.7, assertions enabled, project directory.

* `python -B -S check_samples.py` took 6.280 s. For 26 pairs of width
  and demand it enumerated all 277,352 ordered disjoint sample pairs,
  checking coverage on each, and the exact mean, retry inequality,
  backup bound and contraction by integer arithmetic on each group.
  Exhausted 104 binary leftmost-TM matrices of shape 2 by 4 and all
  36 pairs of requests in 0 through 5 on each (3,744 cases).
* The same run compared both threshold backends to stable direct
  sorting on 800 complete inputs with ties, 926,570 cells, including
  400 non-Monge inputs. There were 1,839 first-batch misses and
  11,606 full rescans in the masked backend. An additional 800
  prefix/suffix interval tests trapped any undefined read and exercised
  8,642 short samples. Checked 400 convex convolutions at every diagonal,
  a forced retry, empty dimensions and ten invalid inputs. The final run also tested
a plain counter dictionary and rejected overriding the convolution
domain through a keyword argument.
* `python -B -S bench_samples.py` uses an independent closed-form
  answer for each row of the [perfect-tree test](FRONTIER_LIMITS.md)
  and the sparse family in [the literature check](ROUND6_PRIOR.md).
  The latter uses equally spaced integer centers and absolute distance.
  Every reported threshold set on either family is contiguous in the
  ordered restriction. No full rescan occurred.

### Counting width separately from reads

Old is [frontier.py](frontier.py). New is [samples.py](samples.py)
with the masked reference reporter. Assigned counts only the old
exclusive column allocations. Width sums the sizes of all new recursive
instances including the root. Reads count **all** calls to the input
cost oracle including repeated accesses, base cases and extraction.
New columns are means for seeds 6170 through 6175. Times in seconds
exclude checking the answers. These metrics measure different things.

| Family | m | n | Q | Assigned | Old reads | Width | Reported | Retries | New reads | Old s | New s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Tree | 31 | 1,408 | 80 | 4,126 | 21,506 | 2,394.5 | 238.2 | 5.8 | 42,487.3 | .018 | .025 |
| Tree | 127 | 7,680 | 448 | 30,078 | 164,386 | 13,483.5 | 1,457.5 | 22.8 | 282,898.0 | .118 | .146 |
| Tree | 511 | 38,912 | 2,304 | 190,974 | 1,084,362 | 72,095.8 | 7,935.3 | 97.2 | 1,731,429.0 | .756 | .890 |
| Tree | 1,023 | 86,016 | 5,120 | 464,894 | 2,664,434 | 161,632.3 | 17,952.0 | 188.3 | 3,971,483.0 | 1.700 | 1.897 |
| Sparse | 12 | 1,728 | 144 | 1,728 | 27,440 | 2,618.0 | 656.7 | 6.3 | 25,009.0 | .014 | .017 |
| Sparse | 24 | 13,824 | 576 | 13,824 | 150,464 | 20,143.7 | 2,482.2 | 12.3 | 182,518.8 | .068 | .101 |
| Sparse | 36 | 46,656 | 1,296 | 46,656 | 548,160 | 63,527.0 | 5,676.0 | 13.5 | 526,215.5 | .274 | .308 |

The width bound survives the old hard family. At all four tree sizes
the prototype made **more** entry queries. No wall-time win was seen on
either family. This does not benchmark Chan's reporting algorithm.
The joint snapshot adds `shared/scripts/sample_digest.py` with an
independent sorting oracle on a shift-perturbed quadratic family.
Two local Lean checks in the coordination branch cover rank arithmetic
and the previous deterministic allocation rule. No Lean proof of the
sampling distribution, expectation or program is claimed.

## Seventh review · 2026-12-17

Plan 4e93719 on the coordination branch. Study start 58bed6a,
[prior review](ROUND7_PRIOR.md) b053bba. Python 3.14.7 on Windows
x64 with the standard library. Use this directory and leave assertions
enabled. All matrices are synthetic. Results below are local runs.
The coordinator separately checks a boundary lemma in Lean.

| Command | Seconds | Scope |
| --- | ---: | --- |
| `python -B -S check_guards.py --full` | 165.480 | All 151 strict TM row-order pairs and 578 triples on four columns, all prefix lengths and both levels of half-sample choices. Respectively 45,300 and 867,000 paths with the real SMAWK. |
| `python -B -S global_selection.py` | 4.270 | 4,200 comparisons against full sorting, including repeated values, both tie conventions, zero and excess requests. Rejected a negative size. |
| `python -B -S check_samples.py` | 8.019 | Earlier two-sample regression, including 277,352 ordered pairs and ten invalid inputs. |

The first command also compares **each** filter with a reconstruction
from all light sample columns. It checks the guard list, rows surviving
the peels, actual accepted hits and two width inequalities. On 30 more
matrices, enumerating 5,253 first draws checks the light-survivor mean
by integer cross multiplication. The root sets alone determine this
event. The test uses fixed choices deeper in the recursion. The 600
random matrices (400 violating Monge) were checked in both orientations,
including selection, with 523,260 hits in the instrumented reports.
Another 200 convolution cases used the guarded backend. Empty dimensions
and four invalid uses were tested.

An independent reviewer replaced the external SMAWK in memory with
direct row minima and tested the reported invariants, including all
6,912 paths on strict 3 by 3 orders and all 867,000 paths on 3 by 4.
This is a separate review observation. The checked-in exhaustive script
uses the actual implementation. For a quick replay omit `--full`,
which skips only the 3 by 4 loop.

### Arbitrary row selection with the same value oracle

Run `python -B -S bench_guards.py`. Counts include all oracle calls,
including repeated probes, tie handling, sample thresholds and extraction.
Time excludes answer checks. The deterministic frontier used one run.
Each randomized entry is the mean of three runs, seeds 6170–6172 for
trees and sparse tests, 617–619 for scattered. The reporter consumes
randomness, so the two randomized methods need not make identical
later draws. Tests use the same matrices and output requests.
The sparse and tree answers come from the distance formula. Scattered
answers come from direct stable sorting.

| Family | Rows | Width | Q | Frontier reads | Masked reads | Guarded reads | Seconds, frontier / masked / guarded |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Tree | 127 | 7,680 | 448 | 164,386 | 273,027.3 | 411,217.0 | .1965 / .2415 / .3209 |
| Tree | 1,023 | 86,016 | 5,120 | 2,664,434 | 3,982,644.0 | 5,806,255.0 | 3.3057 / 3.7845 / 4.8680 |
| Sparse | 24 | 13,824 | 576 | 150,464 | 177,154.7 | 404,087.7 | .1724 / .1988 / .3445 |
| Sparse | 36 | 46,656 | 1,296 | 548,160 | 514,256.0 | 1,172,418.0 | .6071 / .5591 / .9487 |
| Scattered | 255 | 2,048 | 5,626 | 261,372 | 838,455.0 | 311,332.3 | .2939 / .5918 / .3654 |
| Scattered | 1,023 | 8,192 | 23,593 | 1,282,711 | 11,769,939.3 | 1,493,991.0 | 1.4366 / 7.1812 / 1.5017 |

On the larger scattered instance the old reference backend rescanned
11,037,653.3 cells on average. The guarded reporter eliminated this
fallback. Frontier still made fewer calls. On the other two families
the guards cost more than either earlier method. No general wall-time
speedup follows. The coordinator's `shared/scripts/threshold_digest.py`
also checks seven deliberately bad draws and one independent numerical
benchmark for threshold reporting alone.

## 17 December 2026 · round eight

[Internal manuscript](paper/README.md) · [Duality and priority review](ROUND8_PRIOR.md)

A fresh internal reader saw the algorithm before the count. For each
fixed eligible row, order all light columns first in key order. The first
sample position bounds all the light survivors witnessed in that row.
The gap calculation independently reproduces the insertion bound.
Both proofs appear in Section 5. A separate reader identified oversized
intermediate reports. Sections 6–8, the iterative reporter and capped
selectors address this. See [the counterexamples](FAILED.md).
The explicit-output lower bound of Section 9 assumes that $K$ is unknown.
The resulting reporting time is tight in this oracle model. Priority open.

CPython 3.14.7 on Windows, single process, assertions on. Commands are
in [the reproduction guide](paper/README.md). Local observations in seconds
include driver work and omit interpreter startup.

| Driver | Observation | Seconds |
| --- | --- | ---: |
| check_guards.py --full | 151 and 578 TM order tables, all prefix lengths and sample paths (45,300 and 867,000). Both root weight bounds checked in addition to light counts. Further 5,253 draws on 30 inputs, 600 random matrices including 400 non-Monge, both tie conventions, 200 witness instances and four invalid cases. | 119.040 |
| check_storage.py | 30 report caps, invalid limits, empty and restored rows, four forced sizes for both selection schemes | 2.095 |
| global_selection.py | 4,200 requests against direct sorting | 4.082 |
| check_samples.py | Includes 277,352 ordered sample pairs | 6.700 |

Forced runs use identical increasing rows, quotas 2 and global $k=N$.
The first uncapped lengths are computed from the construction. The
budget and restart count are per algorithm. Peaks are local Python
tracemalloc bytes including returned objects. They do not measure RSS.

| $N$ | Row length / budget / restarts | Global length / budget / restarts | Peak bytes, row / global |
| ---: | ---: | ---: | ---: |
| 64 | 3,136 / 8,192 / 0 | 4,096 / 1,024 / 1 | 239,354 / 88,225 |
| 128 | 12,416 / 16,384 / 0 | 16,384 / 2,048 / 1 | 461,171 / 169,480 |
| 256 | 49,408 / 32,768 / 1 | 65,536 / 4,096 / 1 | 1,225,627 / 309,961 |
| 512 | 197,120 / 65,536 / 1 | 262,144 / 8,192 / 1 | 2,170,771 / 444,467 |

The probe counts from bench_guards.py matched round seven. On the
largest scattered input ($m=1023$, $n=8192$, $Q=23593$), frontier,
mask and guards gave 1,282,711, 11,769,939.3 and 1,493,991.0 calls,
taking 0.9985, 5.4101 and 1.1704 seconds respectively. No speed
claim over frontier. No hybrid was used.

## 17 December 2026 · ninth review

[Manuscript and commands](paper/README.md) · [Source checks](ROUND9_PRIOR.md)

The internal reader of the frozen round-eight text found no blocker.
The revision specifies valid requests, fixed oracles, almost sure
termination, constant-word counters and exactly which writes are
charged. The example with seven columns records a failed conditional
estimate. The new appendices are a separate development.

The [new implementations](short_seed.py) share the reporting loop
with the original. The loop restores rows and columns by merging and
can now handle equal-width children or an empty sample. The selectors
use exact uniform field coefficients. Only the single reporter uses
the bounded-density reduction modulo the prime.

Windows, CPython 3.14.7, assertions enabled, local driver seconds.

| Check | Result | Seconds |
| --- | --- | ---: |
| check_short_seed.py | All 22,032 tiny report combinations and 16,906 quota configurations, plus 240 random reports, 240 quota vectors and 720 global requests | 5.570 |
| check_guards.py --full | 912,300 uniform paths, 5,253 further draws, 600 matrices, 200 witnesses, four invalid cases | 143.741 |
| check_storage.py | All limits, failed attempts and row restorations passed | 1.816 |
| global_selection.py | 4,200 comparisons with direct selection | 3.857 |
| check_samples.py | Includes 277,352 ordered sample pairs | 6.150 |

The short-seed checks use all coefficient tuples over fields of size
3 for reporting and 5 and 7 for quota partitions. The latter use a
fixed stress schedule for reports, so they check correctness only.
All four-column projections of the cubic family over size 5 were
bijective. For n=521 a fixed-size report consumed 40 bits. Forcing
two rejected global pivots gave one short, one overflow and one
success in three trials using 490 requested bits, including rejected
coefficient words. Among random reports there were 34 equal-width
and 25 empty child calls. Random quota runs had 139 second-sample
row requests. Appendix F's checks covered 619 admissible order pairs
and rejected 50 incompatible masks on two rows and four columns.

For parity sampling, the minimum total peel widths over all eight
choices at widths 32, 64, 128, 256, 512, 1024 and 2048 were
14, 36, 139, 518, 2030, 8170 and 32656. Root-only lower bounds are
4, 12, 40, 144, 544, 2112 and 8320. These are counts of work in
the specified algorithm. No general deterministic lower bound follows.
