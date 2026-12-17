# Coordinate edits and masked row minima · priority review

**16 December 2026 · internal review, L2 for the scoped paper argument.**
Keep the coordinate-edit question. The strongest case for further work is a
uniform deterministic bound for both signs, together with its masked-matrix
lemma. The papers checked here supply several of the constituent algorithms.
A novelty determination requires a separate search and expert review.

Let $N$ be the sum of array lengths, $a,b$ the minimum numbers of changes
to make each array convex at the original integer indices, $K=a+b$. Let
$u,v$ be the sizes of the computed masks for one orientation, within a factor
of three of $a,b$ respectively. All comparisons count unit-cost index, exact
arithmetic and comparison operations. Some cited data structures require a
word RAM. For the [second-round algorithm](PRODUCT.md) we compare guaranteed running
times, independent of implementation timings.

## What the papers give

The locations below were checked in the indicated public full texts. For
conference articles page numbers are relative to the article. The preprints
are versioned. Their results are attributed to the authors.

| Closest source | Scope and guarantee | Consequence for this problem |
| --- | --- | --- |
| [Brand and Lassota, ISAAC 2023](https://doi.org/10.4230/LIPIcs.ISAAC.2023.16), Lemma 8, Remark 9, Definition 10, discussion after Remark 13, Definition 15, Theorem 20 | A convex operand allows linear time via SMAWK. Contiguous convex piece counts $s_A,s_B$ yield $O(n\min(s_A,s_B))$ for equal lengths $n$. A supplied convex rank decomposition of size $r$ gives $O(nr)$. | Isolating the edited indices gives $s_A\le 2a+1$ and similarly for $B$. This is competitive if one count is constant. Splitting at the edits and invoking this result directly can cost $O(N(1+\min(a,b)))$. |
| [Bringmann and Cassis, ESA 2023](https://doi.org/10.4230/LIPIcs.ESA.2023.24), Theorem 3 and Definition 5. [Vaughn, v1](https://arxiv.org/abs/2609.37449v1), Theorem 23, p. 30 | Integer profiles above convex minorants with maximum vertical gaps $\Delta_f,\Delta_g$. Time $\widetilde O(N(1+\Delta_f+\Delta_g))$, with the appropriate sparse convolution primitive. | Strong when values stay close to a convex minorant. Even one spike may require arbitrarily large vertical error. Conversely alternating zeros and ones have bounded error and linear edit count. |
| [Zhou, v2](https://arxiv.org/abs/2608.13310v2), Theorems 1.1, 1.3 and 1.4, Definitions 2.5 and 2.10 | Tropical decomposition width $w$. Time $O(n\max(w_A,w_B)^2)$ with the maximum supplied, or $O(n\exp(\min(w_A,w_B)(1+o(1))))$ without it. Every modular subpolynomial's convex gap is at most the width. | The modular condition gives a lower bound on the width for the family below, even with only upward edits. A small edit count need not give the width needed to match an additive quadratic term. |
| [Hajiaghayi, Mittal and Seddighin, v1](https://arxiv.org/abs/2610.10503v1), Theorems 1.1–1.3, PDF p. 4 | For entries in $[0,O(n)]$ and monotone subsequence counts $O(n^\alpha),O(n^\beta)$, expected soft-O exponents $(3+\alpha+\beta)/2$ or $5/3+2\alpha/3$. One finite side bounded by $M$ gives deterministic $\widetilde O(n(M+1))$. | A convex profile consists of at most two monotone pieces before the edits. The bounded-value assumption can fail after even a single edit. For constant value range on one entire operand the deterministic bound is already near-linear. |
| [Chen, v1](https://arxiv.org/abs/2611.34733v1), Theorem 3.4, Lemma 4.1, Corollary 4.2 and Toeplitz discussion, pp. 7–9 | A convex transition plus $r$ signed interval rectangles gives vector product time $O(n\log n+r\log^3 n)$. Each rectangle causes at most two negative adjacent mixed differences. | An edited kernel position affects a diagonal. In the natural Toeplitz lift the family below needs $\Omega(nK)$ rectangles. Applying this result only to the mixed term gives a different baseline with $O(uv)$ point corrections. |
| [Gawrychowski, Mozes and Weimann, v4](https://arxiv.org/abs/1307.2313v4), §5, Lemmas 6–8, pp. 13–14 | For fixed $0<\varepsilon<1$ a totally monotone $m\times n$ matrix with $m\le n$ admits $O(1)$ subcolumn maximum queries after $O(m n^\varepsilon)$ time and space. | This already suffices for the **time** cost of the mixed part of the $O(N+K^2)$ algorithm. It does not give the same global linear-space guarantee from a single invocation. |
| [Gawrychowski, Mozes and Weimann, v3](https://arxiv.org/abs/1502.07663v3), Lemma 1, Theorems 1 and 3, pp. 3–7 | Persistent prefix envelopes as weighted ancestor queries. For Monge matrices the subcolumn structure in Theorem 3 uses $O(m\log n)$ build time, linear space in $m$ and $O(\log\log(n+m))$ query time. | The persistent-stack idea suggested in the first round is prior art. Online query lower bounds for arbitrary submatrices do not apply directly to a known batch of single-column intervals. |

**A distinction that matters for publication.** Brand and Lassota §5, p. 14,
ask about excluding $O(n+k^2)$ for their two convexity measures. Here $k$
would have to be replaced by an edit count. For example $f_i=-|i-h|$ on
$0,\ldots,2h$ has at most two convex pieces and is the minimum of two affine
functions. Any two unchanged points strictly to the left of $h$ followed by
one unchanged point strictly to the right violate convexity. At least $h-1$
edits are necessary. Our bound leaves that open problem unresolved.

## Direct consequences of prior art for masked minima

Suppose a full $R\times u$ Monge matrix has a mask with $H$ forbidden cells
and at most $v$ in each column. Think of output rows against marked shifts.
Assume the mask is given as a list, with valid indices. Rowwise sorting by
stable integer buckets takes $O(R+u+H)$ time. This allows the admissible
columns to be described by at most $R+H$ intervals. For a convolution, two
moving pointers also intersect each row with its in-domain column interval.
The domain restriction need not be charged as individual holes. We have
$H\le uv$. For minima, negate and transpose to the maximum convention of
the cited structures, breaking ties by smaller original column indices.

1. In the convolution setting $u\le R$. Applying the rectangular Lemma 8
   above gives $O(R+H+uR^\varepsilon)$ for this step. At $\varepsilon=1/2$,
   $2u\sqrt R\le u^2+R$. Taking both orientations thus already gives
   $O(N+K^2)$ for the mixed terms. This observation uses a RAM data
   structure and supplies no all-clean-pair counting argument.
2. A closer offline competitor follows by combining published primitives.
   Use the prefix and suffix trees in Lemma 1 and Theorem 1 of the v3
   paper. Their total build time is
   $O(u\log(2+u)\log(2+R))$. Split each interval at the lowest dyadic
   ancestor of its endpoints into at most two queries, using a bit-length
   table or constant-time tree LCA. Each query asks for the deepest ancestor
   of a known version whose breakpoint label is at most its row number.
   Pool the trees and bucket all nodes and queries by their integer labels.
   Sweep from high labels to low. Before processing row $t$, link every
   node of label greater than $t$ to its parent if not already linked.
   The labels increase strictly down each path, so the top of the query
   node's component is the answer. The union forest is known before the
   sweep. Using the linear special-case union-find bound of
   [Gabow and Tarjan](https://doi.org/10.1145/800061.808753) on a RAM,
   the total time is $O(R+H+u\log(2+u)\log(2+R))$. This derivation is our
   combination of the two results. It covers the mixed terms within
   $O(N+ab)$ whenever $(a+b)\log^2(2+N)=O(N+ab)$.
3. [Chan, SODA 2021](https://doi.org/10.1137/1.9781611976465.88) reports
   the $k_i$ smallest entries of each row in a complete square totally
   monotone matrix in expected $O((n+\sum_i k_i)\log^* n)$ time. With
   finite convex padding as in [the skewed variant](RESULTS.md), set
   $k_i=\min(u,1+\text{number of forbidden cells in row }i)$ for each
   nonempty row. Here $R\ge u$ as in the convolution setting. Use dummy high-cost columns if needed, preserving Monge
   by repeating the last column with a sufficiently large offset. Scan
   reported columns by row with an array of forbidden marks, checking
   domain validity. This gives an expected near-linear competitor. The
   separate $O(n+K)$ result in the abstract selects the $K$ smallest
   entries **globally**, which can all lie in one row. It does not supply
   per-row quotas by itself.

### Where the degree-bounded refinement helps

For the uniform target $O(R+u+uv)$, the stubborn regime for the above
offline build is $u$ near $R$ up to polylogarithmic factors, with $v$ small.
In the convolution application each row also has at most $v$ holes since
different shifts give different partner indices. That extra condition matters.

The proposed localization passes the following proof check. Group the distinct
leftmost winners of the full matrix in increasing order, $v$ at a time.
Only rows whose original winner is forbidden require repair. At most $v^2$
such rows belong to a group. A complete neighboring group contains at
least one allowed column in the current row, since one of the at most $v$
forbidden columns is the current winner. For the previous group this
allowed column beat every smaller column strictly in an earlier row.
The Monge inequality preserves each strict comparison in the current row.
For the following group its weak comparisons against larger columns persist
backward. Hence a window covering the current and neighboring winners
retains even the leftmost admissible optimum. Extend to the array boundary
on a side lacking a full neighbor. Any column falls in only constantly many
windows, including the gaps between winners.

For $v\ge1$ and a group with $h>0$ active rows, use blocks of width at
most $w=\lceil h/v\rceil$. Then $w^2\le4h$ since $h\le v^2$. When $h<v$,
there is just one column per block and at most $h$ relevant holes. Otherwise
$wv\le2h$ bounds them. The rectangular Lemma 8 with $\varepsilon=1/2$
therefore takes $O(h)$ per block after transposition and negation. So does
the direct dyadic envelope scan. Keep active rows in their original order.
For window length $L$, the total is $O(h+Lh/w)=O(h+Lv)$, which sums to
$O(R+uv)$ since each row belongs to a single group and each column belongs
to constantly many windows. Process blocks sequentially, streaming only
the relevant holes for linear workspace. A mask supplied as an unsorted
list may require separate storage for ordering. Convolution can generate
the forbidden rows directly per column, skipping inactive rows with a
lookup table in $O(v)$ per column of a window. Use SMAWK alone for $v=0$.

If applying this argument to convolution, use steep finite padding
**before** selecting winners. If an output has no in-domain survivor,
ignore any out-of-domain optimum.

Thus a competitive contribution would be a degree-aware reduction to small
rectangles and the end-to-end edit theorem. One should credit existing
subcolumn and envelope machinery. The window bound does not imply linear
time in $R+u+H$ for arbitrary patterns with highly unequal degrees.

## One family separating several guarantees

Take a prime $p\ge5$, set $n=8p^2$, and use indices $0,\ldots,n$. Mark

$$
X=\{3,6,\ldots,3p\}\ \cup\ \{6p+jp:0\le j<p\}.
$$

For $c=1,2$ use the two operands
$A^{(c)}_i=ci^2+\mathbf{1}_{i\in X}(n^4+ci^3)$. The edits are upwards.

* The $2p$ disjoint triples centered at marks have strictly negative second
  difference. Thus $2p$ changes per array are necessary and sufficient.
  The same triples force at least $2p$ cuts. A convex component attaining
  unmarked values in two different unmarked runs would, by the chord bound,
  have value at most $cn^2$ at an intervening mark. Every component must
  dominate the input. Hence at least $2p+1$ components are needed.
  Conversely, one component per clean run and one per isolated mark
  suffice by extending the pieces with steep supporting tails.
  This uses ordinary convex functions on interval domains as in the
  geometric interpretation of Brand and Lassota, pp. 4 and 7–8. Arbitrary
  interior runs of infinity require care. The local second-difference
  test alone would admit $(0,\infty,\infty,0)$ without a convex epigraph.
* At a spike $i$, the minorant lies at most at the mean of the two
  neighbors. The vertical gap is at least $n^4-c$. An affine subtraction
  preserves second differences, and dividing by a common positive factor
  while retaining integral values allows a divisor of at most $2c$ by
  the second difference at index 1. The bounded-value shortcut cannot
  be recovered by this normalization.
* In the progression of indices divisible by 3, every internal point
  between 0 and $3(p+1)$ lies above the chord. The gap of that modular
  subpolynomial is at least $p+1$ in progression coordinates. Zhou's
  Theorem 1.1 gives tropical decomposition width at least $p+1$.
* The Toeplitz lift $M_{ij}=A^{(c)}_{j-i}$ has negative mixed differences
  on all inner squares with $j-i\in X$. Within indices $0,\ldots,n$
  there are $\sum_{s\in X}(n-s)\ge pn$ such squares. Assigning values
  to the undefined triangle cannot change them. By Chen's Lemma 4.1
  even a different Monge background needs at least $pn/2$ signed
  interval rectangles in this lift.
* A fixed small residue split also leaves many convex pieces. For each
  $1\le d\le p/3$, the second set of marks visits every residue modulo
  $d$ at least $\lfloor p/d\rfloor$ times by coprimality. The triples at
  step $d$ centered there are disjoint and violate convexity in that
  progression. Each residue therefore still needs $\Omega(p/d)$ pieces.

At $K=4p$ the edit bound is linear in $N$. The direct convex-piece and
geometric-rank guarantees grow as $\Theta(np)$ on this family. This
comparison concerns the parameters in those bounds. It cannot rule out a
specialized shortcut on these explicit inputs or establish a lower bound
on other algorithms.

## Audit trail and remaining uncertainty

On 16 December 2026 the search covered semantic queries for sparse
corruptions of convex sequences, incomplete Monge matrices, per-row
selection with forbidden entries and offline interval queries. Citation
searches were seeded by Brand–Lassota, Bringmann–Cassis, both GMW papers,
Chan's two SODA 2021 papers, Kravets–Park and Weiß et al.
The public full texts named in the table were searched and the indicated
sections inspected. No paper files are included here.

The Chan and Gabow–Tarjan bounds above were checked at abstract level.
The [author index](https://tmc.web.engr.illinois.edu/pub.html) lists the
SODA link for Chan. Full-text inspection remains a priority. Also check
[Kravets and Park](https://doi.org/10.1007/BF02090398) beyond its bibliographic
record and inspect [Weiß et al.](https://doi.org/10.1016/j.dam.2016.04.019)
beyond its abstract. The latter concerns assignment with bounded incompatible
indices, a closely related mask promise but a different optimization task.
The available search did not establish a published matching theorem. It
also cannot certify novelty. A direct earlier proof of the edit bound or
a prior localization theorem for these masks would change the recommendation.

[separation.py](separation.py) is a generated-input regression for the displayed
family. The [run record](PROGRESS.md) gives its checks and model.
