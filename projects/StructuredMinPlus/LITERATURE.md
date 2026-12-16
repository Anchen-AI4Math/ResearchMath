# Prior work and comparison, 2026-12-15

The search covered near-convex, convex rank and deletion-distance
convolution, sparse exceptions in Monge matrices, row selection and
papers citing Brand and Lassota. This is a first pass. No priority or
current-record claim follows from an unsuccessful search.

## Closest direct baselines

* [Brand and Lassota, ISAAC 2023](https://doi.org/10.4230/LIPIcs.ISAAC.2023.16),
  *Fast Convolutions for Near-Convex Sequences*. Checked the open CC BY 4.0
  proceedings paper, especially Lemmas 4 and 8, Remark 9, Definitions 10
  and 15 and the text after Remark 13. Their $s$ counts contiguous convex
  pieces. For equal lengths $n$ they give an $O(n\min(s_A,s_B))$ algorithm
  by convolving one array with each convex piece of the other. A pointwise
  minimum of supplied convex functions also gives a rank-dependent algorithm.
  These are stronger baselines than scanning isolated edits on some inputs.
* [Bringmann and Cassis, ESA 2023](https://doi.org/10.4230/LIPIcs.ESA.2023.24),
  *Faster 0-1-Knapsack via Near-Convex Min-Plus-Convolution*. Checked the
  CC BY 4.0 statement. Their integer profiles lie vertically within
  $\Delta\ge1$ above convex minorants and the time is
  $\widetilde O(n\Delta)$. Neither vertical error nor edit count controls
  the other independently of input length and magnitude. See [examples](FAILED.md).
* [Aggarwal et al., SoCG 1986](https://doi.org/10.1145/10515.10546)
  give SMAWK for totally monotone matrices. An arbitrary sequence convolved
  with a convex sequence already takes linear time. [Axiotis and Tzamos](https://doi.org/10.48550/arXiv.1802.06440)
  use concavity for capacitated DP and knapsack. A public
  [Library Checker task](https://judge.yosupo.jp/problem/min_plus_convolution_convex_arbitrary)
  is a target for a later implementation comparison. No external source
  code or benchmark data were imported.

For a concrete separation, take $k$ isolated positive spikes of height
$n^2$ among zeros on each side, separated by at least two zeros and with
zero endpoints. The $k$ disjoint zero-spike-zero triples force $k$ edits
and at least $k$ cuts. A convex component in a pointwise-min representation
cannot attain zero in two different zero runs. Its chord would force it
below an intervening spike. This uses convex components with interval
domains, as in the geometric interpretation of Definition 15.
Both the piece count and this rank are $\Omega(k)$. Our draft bound is
$O(n+k^2)$ instead of the $O(nk)$ piece algorithm for $1\ll k\ll n$.
This compares guarantees. A special-purpose algorithm could exploit the
two distinct values in this example. In the opposite direction, two long
affine blocks with a slope drop can have two pieces and linear edit cost,
so neither parameter dominates.

## Adjacent results screened through abstracts

* [Gawrychowski, Mozes and Weimann](https://doi.org/10.48550/arXiv.1307.2313)
  give Monge submatrix queries. [Chan, SODA 2021](https://doi.org/10.1137/1.9781611976465.88)
  reports the first $k_i$ entries by value in each row of a complete
  totally monotone square matrix in expected $O((n+\sum k_i)\log^* n)$.
  With one extra candidate per forbidden entry this is a natural
  near-linear baseline for the mixed subproblem after finite convex padding.
  Neither result alone analyzes the two-sided clean pairs with holes.
* [Zhou, 2026 preprint](https://arxiv.org/abs/2608.13310) parameterizes
  tropical polynomial factorization width. [Hajiaghayi, Mittal and
  Seddighin, 2026 preprint](https://doi.org/10.48550/arXiv.2610.10503)
  study bounded inputs decomposed into monotone subsequences.
  [Chen, 2026 preprint](https://arxiv.org/abs/2611.34733) addresses
  adjacent Monge violations and sparse signed rectangle corrections.
  A point edit in a shifted matrix can affect an entire diagonal.
  Check these full texts and follow-on citations before assessing novelty.
* [Cygan et al.](https://doi.org/10.1145/3293465) discuss the general
  min-plus convolution hypothesis and equivalences. The conditional
  padding argument here is separate from their equivalences.

## Second-round audit, 2026-12-16

See [the priority review](PRIORITY.md) for versioned statements, theorem
numbers, an offline subcolumn-query reduction and a joint separation family.
The Gawrychowski–Mozes–Weimann papers and the Zhou, Hajiaghayi et al.
and Chen preprints above have now been checked in full text at the cited
locations. Chan remains an abstract-level comparison. The earlier survey
above records the scope of the first pass.
