# C · StructuredMinPlus · M0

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
