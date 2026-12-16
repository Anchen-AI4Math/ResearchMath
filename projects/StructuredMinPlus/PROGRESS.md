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
