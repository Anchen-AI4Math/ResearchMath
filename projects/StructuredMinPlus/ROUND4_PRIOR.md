# Round 4 · reporting a separate quota in each row

17 December 2026 · [Earlier audit](ROUND3_PRIOR.md) · [One legal minimum](MASKED.md)

**Decision.** Chan already reports arbitrary quotas in rectangular totally
monotone matrices in nearly linear expected time. Explicit exclusions add
only their count to the requested output size in this comparison. A new
claim needs to specify the improvement, in particular whether it removes
randomness or an iterated logarithm. No priority certification here.

## Direct check of the two SODA 2021 manuscripts

The NSF Public Access Repository has both accepted manuscripts. The page
numbers below are printed numbers. The earlier abstract-only comparison
is superseded for these statements.

* [Chan, pp. 1465–1482](https://doi.org/10.1137/1.9781611976465.88),
  [NSF 10300143, §5.2](https://par.nsf.gov/servlets/purl/10300143#page=12),
  especially **Theorem 5.2 and the remarks on p. 1477**. For an $m\times n$
  complete totally monotone matrix, $k_i\ge1$ and $K=\sum_i k_i$, the
  **first** $k_i$ entries in every row are reported in arbitrary order
  in $O((n+K)\log^* n)$ expected time. The remarks explicitly ask for
  $O(n+K\log^* n)$, and also give $O((m+n)\log^{(c)} n+K)$ expected
  time for any fixed positive integer $c$. Here $\log^{(c)}$ means $c$
  logarithms, with small arguments bounded away from zero. These are
  distinct bounds. See also the overview on p. 1467. Section 5.2 first samples half the columns to estimate
  cutoffs, then uses sample envelopes and conflict lists to improve the
  row term. We found no deterministic linear bound there.
* In the same paper, Theorem 4.1, p. 1475, gives $O(m+n+K\log^*n)$
  expected time for **given thresholds**. The last remark about comparison
  primitives allows using the threshold of the current row in place of a
  common one, as in §5.2. The quotas alone do not provide those values.
  Theorem 5.1, p. 1476, gives that same bound for a **global** first $K$
  and improves it to $O(m+n+K)$ for Monge matrices. Even on a complete
  Monge matrix with $M_{ij}=ni+j$ and $m=n$, the global first $n$ can
  all be in one row. Theorem 3.1, p. 1472, concerns Monge staircases.
  Theorem 5.3, p. 1478, concerns minima on v-matrices, where each
  column has a contiguous run of defined entries. Explicit holes can
  break that contiguity. These theorems give no immediate deterministic
  guarantee for [our problem](MASKED.md). Appendix B, p. 1481,
  gives a randomized alternative for unmasked row minima.
* [Chan, pp. 1483–1495](https://doi.org/10.1137/1.9781611976465.89),
  [NSF 10300146, §3.4](https://par.nsf.gov/servlets/purl/10300146#page=10),
  **Theorem 3.3 on p. 1492**. The **single** $k_i$-th smallest element
  in each row takes $\widetilde O((mnK)^{1/3}+m+n)$ expected time.
  Theorem 3.5 on p. 1493 treats a common rank. Theorem 4.1 on p. 1494
  lower-bounds accesses for global counting and global selection.
  The discussion just before it mentions related row problems. Even
  a lower bound of order $(mnK)^{1/3}+m+n$ for row selection would
  allow linear reporting since $3(mnK)^{1/3}\le m+n+K$.

## What the first theorem already gives with arbitrary exclusions

Let $R,u$ be the original dimensions, $h_i$ the number of forbidden
columns in row $i$, $H=\sum_i h_i$, and $k_i$ its requested number of
legal columns. Clip $k_i$ to $[0,u-h_i]$ and let $K$ sum the clipped
quotas. Discard zero-quota rows after recording their empty answers.
On the $m$ remaining rows, set

$$
q_i=k_i+h_i,\qquad Q=\sum_{i:k_i>0}q_i\le K+H.
$$

Use the full background oracle even on excluded cells. Break ties
lexicographically by value, column and finally row. For two columns
$p<q$, the key of $q$ wins exactly when its value is strictly smaller.
This gives the concave total monotonicity convention on p. 1465 under
our [leftmost hypothesis](MASKED.md). Restricting to active rows
preserves the hypothesis. Request the $q_i$ smallest keys of each row
using Theorem 5.2. At least $k_i$ of them survive, and no omitted key
can outrank any survivor. Bucket reports and exclusions by row. Mark
and clear each row's exclusions in a reusable column array, filter,
then select and partition in deterministic linear time per list by
median of medians. This adds $O(R+u+H+K)$ work in all. Empty instances
need no oracle calls.

Thus the two directly available **expected** time bounds are

$$
O(R+H+(u+Q)\log^*u),\qquad
O(R+H+(m+u)\log^{(c)}u+Q).
$$

When $Q$ absorbs $(m+u)\log^{(c)}u$, the second already gives expected
linear time. For determinism, grouping positive $q_i$ by their next
power of two, capped at $u$, and using [Kravets–Park](ROUND3_PRIOR.md)
gives $O(R+H+Q+u\max_i q_i)$ time. Indeed each rounded row demand is
at most twice its original value, and the sum of distinct rounded
demands is $O(\max_i q_i)$. The output here is unordered. Sorted
reporting would include comparison sorting an arbitrary single row.

This reduction preserves linear time if an unmasked linear algorithm
is found. Conversely the masked problem contains $H=0$, so arbitrary
exclusions alone cannot distinguish two linear-time quota theorems.
The reduction uses $O(R+u+H+K)$ additional words besides the underlying
routine. Theorem 5.2 states a time bound. We have not inferred a
worst-case workspace or streaming guarantee for it.

## Coverage limits

Undermind searches for row quotas and citations of both papers included
[Papadopoulos](https://arxiv.org/abs/2610.03277), whose abstract uses
Monge double staircases in lot sizing, and
[Zheng and Prigan](https://arxiv.org/abs/2611.05019), whose abstract
studies farthest-vertex queries. These applications do not establish
the absence of a later improvement. The comparison above checks the
specified sections and statements of the NSF manuscripts, without a
line-by-line proof audit. Some pages lack extractable text. No external
article is redistributed.

SHA-256 of the two PDF responses, in the order above

~~~text
0cb176ceb570c11ad06d4ee9352883ff9088b40f6d96f20be6562b78c230c33e
834dcfaa01bd3f9a5246d997c2b0693d024ef72caebf51270de4cf368251e57d
~~~
