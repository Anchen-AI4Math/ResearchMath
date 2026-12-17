# Round 7 · prior algorithms and a sparse, oscillating test

17 December 2026 · [Two samples](SAMPLES.md) · [Previous search](ROUND6_PRIOR.md)

**Assessment.** Sampling, retrying failed queries, obtaining candidates
by reporting and applying linear selection all have precedents.
The narrower point to check is a batched reduction with no geometric
index, guaranteed coverage by two disjoint samples, and simultaneous
contraction of column width and expected total requests. The sources
below do not establish priority. Retain L2.

## Version and citation check

[Chan's publication list](https://tmc.web.engr.illinois.edu/pub.html)
links both items only to SODA 2021, [row minima](https://doi.org/10.1137/1.9781611976465.88)
and [selection](https://doi.org/10.1137/1.9781611976465.89). A Crossref
title and author query for the former returned these first and second
with no separate revision among the first ten results. Rechecked the
two NSF manuscript hashes against [round four](ROUND4_PRIOR.md).
The [first approach on p. 1476](https://par.nsf.gov/servlets/purl/10300143#page=12)
already reduces to reporting from recursively computed thresholds.
Include its $m\log n\log^* n+n+Q\log^* n$ estimate in comparisons.
The [next page](https://par.nsf.gov/servlets/purl/10300143#page=13)
gives Theorem 5.2, the question and the alternative estimate.

Queried Semantic Scholar by DOI for citations of
[.88](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1137/1.9781611976465.88?fields=title,citationCount,citations.title,citations.year,citations.externalIds)
and [.89](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1137/1.9781611976465.89?fields=title,citationCount,citations.title,citations.year,citations.externalIds).
It returned 10 and 6 entries including cross-citations and version
duplicates. OpenCitations returned [4](https://api.opencitations.net/index/v2/citations/doi:10.1137/1.9781611976465.88)
and [0](https://api.opencitations.net/index/v2/citations/doi:10.1137/1.9781611976465.89).
These are index counts, with no presumption of complete coverage.
Selected citing passages checked in public manuscripts are summarized by PDF page.

| Source | What the passage uses |
| --- | --- |
| [Maximum overlap, 3](https://arxiv.org/pdf/2504.18352#page=3) and [geometric incidences, 9](https://arxiv.org/pdf/2112.14829#page=9) | Analogies to recurrences for threshold reporting |
| [Touring regions, 9](https://arxiv.org/pdf/2303.06759#page=9) and [empty rectangles, 1](https://arxiv.org/pdf/2103.08043#page=1) | Row minima on partial matrices |
| [Diameter landscape, 28](https://arxiv.org/pdf/2603.21790#page=28) | Abstract pseudolines and access costs |
| [Range stabbing, 7](https://arxiv.org/pdf/2403.12303#page=7) and [geometric connectivity, 8](https://arxiv.org/pdf/2402.05357#page=8) | Equivalence classes and class splitting |

These particular passages do not give the arbitrary-prefix bound.
The DBLP author XML endpoint returned a challenge page. No exhaustive
citation or unpublished-work search is claimed.

## Neighbor queries and retries

An Undermind forward search seeded by the two Chan papers, Agarwal–Sen
1994, Kravets–Park and Mansour et al. returned 32 records. Separate
semantic searches for nearest-neighbor queries via halfspace reporting
and for disjoint samples in offline selection each examined the first
30 titles. The following comparisons use the linked sources directly.

* [Chan, SICOMP 2000](https://doi.org/10.1137/S0097539798349188),
  [author PDF, p. 6](https://tmc.web.engr.illinois.edu/lev3d.pdf#page=6),
  visually checked. Theorem 2.2 allows failure with probability
  $O(\delta)$ for a fixed vertical line and $k$ lowest planes.
  Corollary 2.3 uses **three independent structures**. Corollary 2.4
  retries at $\delta_i=2^{-i}$, charging each new cost against the
  preceding failure indicator. It obtains expected $O(\log n+k)$
  after expected $O(n\log n)$ preprocessing. Corollary 2.5 obtains
  halfspace reporting by guessing $k$. This is an important earlier
  use of retry accounting. None of these steps requires every second
  query to succeed.
* [Iacono, Nekrich and Seybold, ICALP 2026](https://doi.org/10.4230/LIPIcs.ICALP.2026.113),
  [§3, p. 113:5](https://drops.dagstuhl.de/storage/00lipics/lipics-vol374-icalp2026/LIPIcs.ICALP.2026.113/LIPIcs.ICALP.2026.113.pdf#page=5).
  Their static baseline reconstructs conflict lists by halfspace
  reporting, then performs linear selection. They explicitly credit
  the reconstruction idea to Afshani. The hierarchy of shallow
  cuttings takes $O(n\log n)$ construction time. Their deduplication
  lemma on p. 113:11 obtains disjoint **candidate sets** for heap
  selection. This needs an explicit geometric representation.
* [Agarwal and Sen, journal abstract](https://doi.org/10.1006/jagm.1996.0028)
  permits a different rank per point in the nearest-neighbor problem.
  Its requested output is one neighbor per point. Reporting every
  preceding neighbor would need an additional argument.

## A test against combinations of earlier bounds

Here is a paper calculation about **charges**, independent of lower
bounds for any implementation. Logarithms have base two. Let $h=2^a$
grow, $t=2^h$, $m=2^t$, $n=mh^2$. Use one-based row indices and let
$q_i$ be the largest power of two dividing $i$, capped at $t$.
Then $Q=m(h/2+1)$, since each of the $h$ uncapped levels contributes
$m/2$ and the capped level contributes $m$. Thus
$m+n+Q\log^* n=\Theta(n)$, using $\log^* n=O(1+\log^* h)$.

Partition rows into arbitrarily many groups in their original order.
Pad each quota to a power of two $p_i\ge q_i$. In group $g$ charge
$nS_g+\sum_{i\in g}p_i$ from [the layered bound](FRONTIER.md), where
$S_g$ is the Strahler number of its leftmost-maximum Cartesian tree.
A monotone group has $S_g=1$. The minimum total charge is
$\Theta(nh/\log h)$.

**Upper estimate.** Group exponents in bands of $\log h$ consecutive
integers and pad each band to its largest quota. This costs
$O(nh/\log h+hQ)$, as claimed.

**Lower estimate.** Put $P=\sum_i p_i$ and suppose $P<nh/\log h$.
For an interval $I$ of original rows let $R(I)$ sum the group orders
on the restrictions to $I$, with empty order zero. Restricting a
Cartesian tree to a contiguous sublist cannot increase its order.
Indeed if the root is absent the sublist is on one side, and otherwise
use induction on the two children and monotonicity of the order rule.

At level $0\le j<h$ use the $m/2^{j+1}$ disjoint open intervals
$(x-2^j,x+2^j)$ of integers, centered at odd multiples $x$ of $2^j$.
Let $R_j$ be the mean of $R(I)$ over these intervals. Set $L=4\log h$.
For $j\ge L$ each parent interval contains $2^L$ level-$(j-L)$
intervals, half on each side of its center, exhausting that level
across parents. Pair the two halves bijectively.

Call a child bad if its padded mass is at least $2^j$. The fraction
bad among all children is bounded by
$$
\frac{P/2^j}{m/2^{j-L+1}}=\frac{2P}{m2^L}<\frac{2}{h\log h}.
$$
In a pair of good children, consider the group containing $x$. If
either restriction is empty its order drops from the parent by at
least one. Otherwise all entries in both restrictions have priority
less than $p_x\ge 2^j$. The leftmost maximum in the span of these restrictions
is between them, so they lie on opposite sides of its Cartesian root.
They cannot both have the parent group's full order, since two such
children would raise it by one. All other group orders are nonincreasing.
Thus each good pair contributes at least one unit of drop, and each
bad child spoils at most one pair. Averaging gives
$R_j-R_{j-L}\ge 1/2-2/(h\log h)$. Summing from $h-1$ downward in steps
of $L$ proves $\sum_g S_g\ge R_{h-1}=\Omega(h/\log h)$.

Even allowing a different displayed §5.2 charge for each whole-width
group leaves a gap. The first approach's $m_g\log n$ term alone pays
for padding every request in that group to $t$ since $\log n\ge t$.
Its width term pays for one monotone call. Theorem 5.2 costs at least
$n\log^* n$ in the displayed expression, and the alternative for any
fixed $c$ charges $n\log^{(c)} n$, eventually at least as large.
Hence the best of these mixed estimates is $\Theta(n\log^* n)$,
attained by applying Theorem 5.2 once. This comparison allows only
full-width calls with the specified accounting. It places no restriction
on faster subroutines, column pruning, or reuse across groups.
