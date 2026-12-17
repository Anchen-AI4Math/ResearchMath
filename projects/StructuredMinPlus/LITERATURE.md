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
  historical min-plus convolution hypothesis and equivalences. See the
  correction below before using any hardness argument.

## Second-round audit, 2026-12-16

See [the priority review](PRIORITY.md) for versioned statements, theorem
numbers, an offline subcolumn-query reduction and a joint separation family.
The Gawrychowski–Mozes–Weimann papers and the Zhou, Hajiaghayi et al.
and Chen preprints above have now been checked in full text at the cited
locations. Chan remains an abstract-level comparison. The earlier survey
above records the scope of the first pass.

## Correction · general integer convolution is truly subquadratic

The old MinConv hypothesis is no longer tenable in our word model.
[Alman and Vassilevska Williams, v1, p. 10](https://arxiv.org/pdf/2610.06783v1#page=10)
discuss the MinConv class explicitly. See also [Zhou, v1, Remark B.1,
pp. 64–65](https://arxiv.org/pdf/2611.15792v1#page=64) for the direct
distance-product route, giving exponent 1.99975 with the deterministic
2.9995 product bound. [Saha and Ye, v1, Theorem 1.3,
p. 3](https://arxiv.org/pdf/2610.20297v1#page=3) state deterministic
$\widetilde O(s^{2.9963432})$ for $s$ by $s$ min-plus products with
polynomially bounded integer entries. These are external results.
We checked the statements and the following implication.

For equal input length $h$, take $s=\lceil\sqrt h\rceil$ and use
$L_{p,r}=A_{ps+r}$ for $0\le p,r<s$ and $R_{r,j}=B_{j-r}$ for
$0\le j\le h+s-2$. Out-of-range entries are set to $4U+1$ when
the actual inputs lie in $[-U,U]$, $U\ge1$. In the product, send
entry $(p,j)$ to output $ps+j$ if in range, minimizing there.
A valid pair $(ps+r,b)$ occurs at $j=b+r$. Pairs using any sentinel
lose to all valid ones. Split $R$ by columns into $O(s)$ square
products with padding. Apart from products this costs $O(h^{3/2})$.
Thus product exponent $\gamma$ gives convolution exponent
$(1+\gamma)/2$, or 1.9981716 for the Saha–Ye bound up to log factors.
For unequal lengths pad the shorter input with sentinels and truncate
outputs. This exhibits a sufficient competitor without asserting the
current best exponent.

Zhou's Lemma 3.6 and Appendix B also report 1.9601397040925 for
witnessed convolution under Definition 3.4, including bit complexity
and an error parameter. That route uses additional 3SUM results. It
is unnecessary for rejecting the older premise. We have not audited
the full dependency chain.

The two-error result in [OpenAI's arithmetic tensor geometry](TENSOR.md)
has a separate implication for ordinary convolution. It supplies no
word-RAM hardness premise for these distance products.

## Round 3 · 2026-12-17

[Fixed-rank selection and arbitrary exclusions](ROUND3_PRIOR.md)
updates the earlier audit. The Kravets–Park publisher abstract and
Park's MIT dissertation §3.1.1 confirm that all first k entries per
row are available. Equal-request buckets and column batching therefore
recover the earlier bounded-degree mixed-term bound, including workspace.
Judge the new total-hole argument separately. Full-text checks now include
Weiß et al. The two Chan papers and the Gabow–Tarjan proofs remain open
for direct inspection.

## Round 4 · 2026-12-17

[Quotas with explicit exclusions](ROUND4_PRIOR.md) checks both SODA 2021
accepted manuscripts directly in NSF PAR. Chan's Theorem 5.2 reports
arbitrary positive row quotas in rectangular totally monotone matrices.
The immediate masked version requests each row's quota plus its number
of holes, filters, and selects. Compare against both expected bounds,
including the alternative with an additive output term. The other
paper's Theorem 3.3 selects one rank per row. The distinction matters
for output-sensitive comparisons. Priority is open.

### Monotone-demand follow-up, 17 December

[Our restricted theorem](QUOTAS.md) addresses equal requests and,
more generally, monotone requests in rectangular matrices.
[The fourth comparison](ROUND4_PRIOR.md) gives direct Chan citations.
Two additional 32-result semantic searches used equal-quota batch
reduction and presorted pseudoline reporting terminology. An Undermind
full-text query on [Mansour, Park, Schieber and Sen](https://doi.org/10.1142/S0218195993000087)
pointed to a 20-page report version, Theorem 2 and §7. The latter
apparently notes that the algorithm can also locate earlier ranks.
This is a secondary lead from an automated reader with imperfect OCR.
Recheck the journal text and rectangular parameter conventions before
drawing any conclusion about the intermediate lemmas. No absence of
prior work follows from the search.

## Round 5 · 2026-12-17

[Rectangular comparison](ROUND5_PRIOR.md) directly checks the public
Mansour–Park–Schieber–Sen report, including the final observation that
earlier ranks are located too. It compares specific bounds on the family
of s rows, s² columns and s requests per row, and records a follow-up
citation search for Chan and Kravets–Park. The Kravets–Park journal
proof and possible later overlap remain open for independent review.

## Round 6 · 2026-12-17

[Targeted follow-up](ROUND6_PRIOR.md) rechecks Chan's question after
Theorem 5.2 and distinguishes the sparse-output regime from the balanced
test. It checks geometric reporting costs and gives explicit examples
for the cost of finding an isolated crossing and storing all low levels.
Priority for the rectangular and arbitrary-quota bounds remains open.

## Round 7 · 2026-12-17

[Version, citations and a sparse test](ROUND7_PRIOR.md) documents
earlier retry and selection methods, notably Chan's three geometric
structures. It also separates the displayed two-sample bound from
the costs of padding and grouping across full-width calls. No
claim of originality follows from this comparison.

### Threshold reporting addendum · 17 December

Rechecked the [NSF paper](https://par.nsf.gov/servlets/purl/10300143).
See [the proof comparison](GUARDS.md) for credit to §§2, 4 and 5.
Theorem 4.1 and its remarks on printed p. 1475 ask about reducing
the iterated logarithm further. This differs from the specific target
on p. 1477. The [round seven survey](ROUND7_PRIOR.md) focuses on the
selection reduction. A second search looked specifically for linear
threshold reporting in the evaluation-only, preordered model.

OpenAlex searches from 2021 onward returned counts 1 for “offline
halfplane range reporting”, 0 for “pseudo-halfplane range reporting”,
0 for “totally monotone” plus “threshold reporting”, 11 for “totally
monotone matrices” plus “reporting” and 5 for “totally monotone” plus
“pseudolines”. These are overlapping index counts. The reviewer also
screened three sets of 30 nearby Undermind results at metadata level.
For example [Chan and Zheng](https://doi.org/10.1145/3591357)
remove a logarithmic factor for point-line incidence problems, and
[Agarwal, Ezra and Sharir](https://doi.org/10.1007/s00454-025-00792-9)
consider offline range searching with semialgebraic sets. Their
abstracts do not supply the required bound here for an arbitrary
totally monotone oracle. The review identified no matching theorem. Coverage remains incomplete.

## Round 8 · 2026-12-17

[Threshold reporting and duality](ROUND8_PRIOR.md) checks the
Agarwal–Sharir construction and a local obstacle to supplying the
transpose comparisons of Chan's Theorem 2.1. It also checks multiple
ranks in Alon–Azar and interval threshold queries in Zheng–Prigan.
The search found no stronger general oracle bound than Theorem 4.1
in the examined passages. Batched reductions and priority remain open.

## Round 9 · 2026-12-17

[Discrete envelopes and batched dual comparisons](ROUND9_PRIOR.md)
traces Chan's reference [32] through public metadata and checks the
dual sweep in Agarwal, Ezra and Sharir, SoCG 2024, §2.2. A suffix-array
construction answers a prescribed batch in linear total time given the
hit lists. Obtaining those lists remains the task. The ISVD paper's
full text and priority remain open.

### Random-bit accounting

[Thorup, pp. 2 and 6](https://arxiv.org/pdf/1509.04549v3#page=2)
gives polynomial hashing and a [fourth-moment estimate](https://arxiv.org/pdf/1509.04549v3#page=6).
The proof in the manuscript applies them to fixed lists, avoiding
conditioning on a specified key. [Gries and Misra](https://doi.org/10.1145/359657.359660)
give the linear sieve with unit-cost multiplication.
[Knudsen and Thorup, SODA 2018](https://doi.org/10.1137/1.9781611975031.56)
require a distribution supporting universal cost functions in their
entropy lower bounds. [Sections 1.4–1.5](https://arxiv.org/pdf/1704.04509v1#page=6)
contrast problem-specific low-randomness analyses. Our nested sets are
not fixed-size batches. The polynomial construction and moment inequality
are standard. The application to the reporting chain and the first-turn
quota charge need separate priority checks. Limited metadata screening
for related bounds does not establish originality.
