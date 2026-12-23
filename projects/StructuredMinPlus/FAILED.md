# Failed simplifications and counterexamples

## Journal study · 23–24 December 2026

* **Three-wise independence alone pays for the layers.** No. An affine
  binary split leaves a long pending prefix in each light block while
  a common heavy block wins the first layers. On $M=2^h$, $m=M-1$,
  $n=M^2$, $K=mM$, these prefixes alone cost $Kh/8$ on average.
  [Exact enumeration](check_moments.py) includes all 2,720 masks for
  $h=2,3,4,5$. On 16 columns the centered fourth moment of the sample
  count is 256 while the four-wise bound would be 200.
* **Use only cell endpoints to build conflicts.** The [seven-column
  example](check_vertical.py) has an old boundary disappearing at the
  next level. Columns 2 and 4 lie strictly inside the new cell and win
  in row 5. Both are absent at its endpoints.
* **A blank can be skipped even for a blank pivot.** Internal rankings
  include artificial entries. Dropping them changes the size and
  possibly the success of a rank bracket. The supplied oracle may be
  accessed only at defined positions.
* **Use a batch of size proportional to the full hierarchy cost.**
  Materializing such a batch would allow superlinear space. Closing a
  quota batch at $n$ while charging only its mixed-domain columns avoids
  this issue. Each column is mixed in at most two batches.
* **Stop at any miss in the checker.** The group in the middle row
  of the example in Section 8 has keys 2, 4, 3 and accepts keys below 4.
  The middle column is unmarked. Stopping at 4 loses the hit with key 3.
  The nearest marked winner already visited from that direction is
  what bounds the work of looking past this miss.
* **Every block gives the correct prefix, so the global answer is
  correct.** A stream can contain the first key in a later block while
  omitting a smaller key elsewhere. The [checker tests](check_verifier.py)
  include a 482-block input passing the per-row checks. Compare the
  greatest proposed key and the least missed key across all blocks.

## Earlier work

* **Downward formula used for upward edits.** Take both arrays $(0,1,0)$,
  both completions zero and the middle position marked. At output 1 the
  exact minimum is 1. Replacing either input by its completion yields 0.
  Minimizing these answers with the marked-marked contribution cannot fix it.
* **Discard an obstructed pivot.** Let the completions be $(0,1,4)$ on
  both sides and raise $A_1$ to 100. On output 2 the unique completed
  minimizer uses $(1,1)$. The true optimum 4 uses $(0,2)$ or $(2,0)$.
  Skipping this diagonal's clean contribution loses the answer.
* **Assume ordinary row minima stay monotone through holes.** Use sparse
  columns $x=0,1$ with costs 0 and 1, and a length-three zero profile
  with position 1 excluded. At $t=1$ only column 1 remains. At $t=2$
  only column 0 remains. Direct SMAWK on the masked matrix is unjustified.
* **Remove just the middle of each violating triple.** In an otherwise
  zero sequence ending in $-1$, appending the last point can cause the
  deletion of every interior zero. One edit suffices. Removing disjoint
  triples avoids this loss.
* **Use unit-spaced slopes after deleting points.** Samples at indices
  $(0,1,3)$ with values $(0,2,5)$ have increasing raw differences 2, 3
  yet decreasing slopes 2, 1.5. They have no convex completion.
* **Equate vertical error with edit count.** Alternating zeros and ones
  have vertical error at most 1 over the flat profile. Disjoint $(0,1,0)$
  triples force linearly many edits. Conversely a single isolated spike
  of height $H$ among zeros requires vertical error at least $H$ above
  any convex lower bound, by the neighboring zeros.

These examples rule out shortcuts. They do not refute the original
research question. No running-time advantage in wall-clock units has
been measured against an optimized library.

* **Small edit counts persist through a merge.** A single dent against
  an absolute-value kernel defeats this inference. See the
  [proof and capacity example](COMPOSITION.md).

* **Look only a bounded physical distance from a forbidden winner.** Take
  identical rows $(0,8,9,5,1)$, mask the first column of one row and leave
  all other cells legal. Degree one already sends that row's optimum to
  the last column. Insert arbitrarily many large interior entries to
  defeat any fixed radius. The [window proof](PRODUCT.md) counts distinct
  full winners and extends to the boundary when necessary.
* **Count the persistent prefix stack as an independent contribution.**
  The [prior-art audit](PRIORITY.md) traces this machinery to existing
  Monge query structures. Applying their build bound globally can still
  leave a polylogarithmic overhead on highly unequal edit counts.

## Correction · MinConv hypothesis withdrawn

We initially checked specialized near-convex algorithms without rechecking
the general hardness premise against recent distance products. That premise
fails even for deterministic algorithms on polynomially bounded integers.
See [the primary results and reduction](LITERATURE.md). The padding and
its tests remain useful as a parameter transfer only. No optimality or
conditional hardness result is claimed. Arithmetic tensor geometry cannot
replace that premise by changing the cost model. See [TENSOR.md](TENSOR.md).

## 17 December

* Monotonicity only of the full row winners is insufficient. The rows
  $(0,0,0),(1,0,0),(1,1,0)$ have leftmost winners 0, 1, 2. Forbidding
  the last entry in row 2 makes the true winner 0. The first two columns
  violate total monotonicity. A winner-based stop at 1 would be wrong.
* Neither [one-sided traversal](MASKED.md) alone guarantees the
  total-hole bound. A blocked $d$ by $d$ corner with identical
  increasing rows of length $d^2$ makes both uniform strategies do
  cubic work in $d$. The mask itself has $d^2$ pairs.
* [Earlier work](ROUND3_PRIOR.md) already implies our bounded-degree
  search guarantee. Replacing the local search implementation by another
  derivation of this guarantee alone is insufficient.
* [Valuation counterexamples](VALUATION.md) include failure at $p=2$
  with a two-way collision, and failure of saturated unit rigidity when
  the maximum cost is only 1. The ATG wire inequality has a direct
  support proof, so the earlier argument cannot establish that arithmetic
  tensor geometry was necessary.

## Round 4 · two distinct ways to overstate selection

1. **Rising demand breaks the forward stack.** Take two copies of the row
   $(2,1,0,3,4,\dots,12)$, zero-based columns and requests $(1,3)$.
   The first two columns fill the first bucket. Column 2 triggers a pop,
   eliminating column 0 permanently. It is the third-best in the second
   row. [The regression](check_quotas.py) deliberately runs the internal
   routine outside its contract to expose the lost column, then checks
   the direction-aware public algorithm. Reversing one axis alone would
   generally destroy the promise. When reversing both, preserve original
   tie priorities.
2. **Uniform padding with a new sweep for each group has limits.** Let
   $n=2^L$, and for $i=0,\dots,\lfloor L-\log_2 L\rfloor$ take
   $\lfloor n/(L2^i)\rfloor$ rows requesting $2^i$. Their total request
   is $\Theta(n)$. In a model charging $n+$ (padded output count) for
   each full-width uniform call, one can assume consecutive groups of
   levels. Assign each row to the cheapest adequate open capacity and
   discard unused capacities. A group of $b$ levels costs at least
   $n\max(1,2^b/(4L))$ just from its smallest level and one scan.
   This is $\Omega(nb/\log L)$, by splitting at $b=2\log_2 L$.
   Summing gives $\Omega(nL/\log L)$. Groups of about $\log_2 L$
   levels give the matching upper bound by summing the geometric counts.
   This limits only the stated padding strategy. Even this family can be
   solved in linear time by [the new method](QUOTAS.md) if the levels
   occur in monotone order.

The [saturated readout](OFFSET.md) also rules out applying the uncapped
exact code valuation conclusion at cost $M$ without checking the cap.

## Fifth review · column allocation

* Processing the gaps in row order can lose an answer. In the
  [five-row example](FRONTIER_LIMITS.md) the omitted candidate is
  column 32, the fifth-best in row 2. Allocate unmarked columns by
  nonincreasing demand, with independent copies of each boundary union.
* The [perfect-tree example](FRONTIER_LIMITS.md) rules out erasing
  the $S$ factor in the present explicit reconstruction by merely
  changing the choice of a main child in a tie. The counts persist on
  a Monge matrix. This gives no lower bound for the problem itself.
* The initial accounting check used $8P$ as a putative cap on boundary
  prefix scans. It did not distinguish the first scan from the next scan
  on a list that can still have the original length. The proved cap used
  now is $12P$. The $8P$ bound on the **sum of boundary union sizes**
  is separate and unchanged. No failure of the old numerical check
  occurred in the experiments.
* A rightward challenge forest need not have bounded outdegree. Fill
  successive two-column buckets of quota 1 in strictly increasing value
  order with identical rows. One final column smaller than all predecessors
  triggers a pop at every level. Among columns strictly to the right,
  only that final column can certify a win over each popped loser.
  Charging all their recovery to one direct witness can have linear fanout.

## Two-sample reduction · 17 December

* **Retry with replacement.** Take a width-four row of ranks 1 through
  4 and request two. If both singletons hit rank 1, neither report is
  sufficient. Independence of the two draws cannot certify completion
  in two tries. Use disjoint samples.
* **Conditioning on a miss.** On the same row, with disjoint samples,
  a miss forces the first pivot to have rank 1. The conditional mean
  rank of the second pivot is then 3, above the unconditional 5/2.
  Charge the second report even on outcomes where it is skipped.
* **Outgoing demand at one.** With a single requested item its
  recursive half is still one. A geometric contraction proof fails
  on a collection of such rows. Batch the unit rows separately.
* **Stop at the first gap.** A single row of values $(0,2,1,3)$ is
  Monge. For a threshold pivot in column 2 the qualifying columns
  are 0 and 2. The pivot component misses column 0. This is why the
  [executable](samples.py) checks the outside minimum. On scattered
  inputs it can pay for repeated whole-row scans. Even on the tree
  family the operation counts [do not establish a speedup](PROGRESS.md).
* **Overstating the literature gap.** If $Q$ is comparable to or
  exceeds $n$, the leading expected TM bound already follows from
  Chan's Theorem 5.2. The column improvement needs sparse output to
  separate those displayed bounds. Deterministic linear time on the
  unrestricted problem remains open in this study.

## Seventh review · pitfalls in threshold reporting

* **Using the wrong tie rule.** In the two rows $(1,0),(0,0)$ the
  raw weak right-win implication holds. Leftmost minima move from
  column 1 to 0. Use the rightmost rule for that promise. For the
  strict right-win premise the leftmost rule works.
* **A conditional backup bound.** Take a width-seven row of distinct
  ranks, request two and sample two disjoint singletons. A miss selects
  rank 1 first. The next mean rank becomes $4.5$, exceeding $4k=4$.
  The unconditional charge in [SAMPLES](SAMPLES.md) survives this test.
* **Freezing the active set after the draw.** The selected rows depend
  on which winners were peeled. Use the deterministic superset of
  rows with at least $\max(1,t-1)$ hits before sampling. Bounding just
  the expected number of survivors also misses the work on deleted
  columns. The filter-input charge in [Section 5](GUARDS.md) is essential.
* **Fixed half-samples.** A single row of increasing values, first half
  qualifying, second half sampled, yields a triangular sum of peel widths.
  A deterministic fixed sample may be forced into that case. See
  [the construction](GUARDS.md). The theorem is an expectation.
* **Insufficient comparison.** $m=q_i=s,\ n=s^3$ already costs only
  linear time under Chan's first approach on p. 1476. It separates
  the printed Theorem 5.2 expression alone. A [different family](ROUND7_PRIOR.md)
  addresses several full-width charges. The balanced linear-output
  regime suffices to compare the seventh-round displayed bounds.

## Round eight · time in expectation does not bound peak storage

* Repeatedly sampling one shared hitting column can retain $m$ row IDs
  at every depth, even for $K=m$. The iterative [reporter](threshold.py)
  stores disjoint lists of dropped rows and restores them in row order.
* With $m=n=N$ divisible by four and identical increasing rows, asking
  for two items per row can produce $N(3N/4+1)$ intermediate hits
  when the first sample is the last quarter. A global request for $N$
  can yield $N^2$ hits when the maximum cell is drawn every time.
  Both events have positive probability. The uncapped expectation
  argument is intact. The implementation now restarts **before**
  exceeding the limits in [Sections 7–8](paper/reporting.tex). See
  [forced draws](check_storage.py). Truncating the lists in encounter
  order would be unsound because report order need not follow key order.
* A direct transpose comparison can require a linear search in the
  [restricted zero-preprocessing setting](ROUND8_PRIOR.md). This leaves
  batched comparisons after preprocessing open.

## Round nine · correlated samples

* At width seven with quota two, a short first singleton has rank one.
  The conditional mean rank of the second singleton is 4.5, exceeding
  the unconditional bound of four. Charge both samples marginally.
* A constant cubic can keep every column through every level. Storing
  a copy of each parent can require $n\log n$ column IDs. Instead save
  only disjoint sibling differences and reconstruct on return.
* Alternating ranks in a reference row fails even if the row and
  parity are chosen adaptively. [Appendix F](paper/reporting.tex) and
  [the test](check_short_seed.py) exhibit four rows with quadratic work.
* A cap on emitted pairs alone does not bound work before the first
  write. We use a fourth-moment estimate for the uncapped global pivot
  rank. Pairwise Chebyshev alone gives a nonsummable reciprocal tail.
  No impossibility claim for pairwise sampling follows.
* If a left or right endpoint retreats, some fully defined rectangles
  may satisfy the partial promise while no completion ranks blanks
  last. This rules out that universal padding method only.
