# Round 3 · row selection and forbidden entries

17 December 2026 · review of commit 5a22deaa36a030d4398415763fad170f0572d8e0.
[Dossier from round 2](PRIORITY.md) · [edit theorem](PRODUCT.md).

**Decision.** Do not make a standalone priority claim for the bounded-degree
masked search bound. A direct use of classical selection suffices, including
linear workspace by batching. The [arbitrary-mask theorem](MASKED.md) has a stronger
target. The search below did not establish a previous deterministic
$O(R+u+H)$ solution. This is an incomplete priority check, with no L3 claim.

## The closest prior result

* [Kravets and Park, 1991](https://link.springer.com/article/10.1007/BF02090398),
  *Selection and sorting in totally monotone arrays*, Mathematical Systems
  Theory 24, 201–220. **Publisher abstract, item 1**, checked directly.
  Reports all $k$ smallest entries per row of an $m\times n$ totally
  monotone array in $O(k(m+n))$. Item 2 instead selects globally. The
  subscription article body was unavailable.
* [J. K. Park, MIT PhD thesis, June 1991](https://hdl.handle.net/1721.1/27984),
  *The Monge Array: An Abstraction and Its Applications*. **Author's full
  text**, checked in the MIT repository transcription, §3.1.1, pp. 54–56.
  Theorem 3.2 computes the $k$th smallest per row in $O(k(m+n))$ on
  Monge arrays. The final observation extending across pp. 55–56 explicitly
  gives the first through $k$th without requiring sorted output. The proof
  uses up to $k$ deterministic SMAWK calls. Peel all distinct winner columns
  each time. The rows on each extracted set of columns are bitonic
  (Property 1.10). Each row then has at most $2k$ sorted lists, with
  Frederickson–Johnson selection as in Theorem 3.1. This directly anticipates
  the use of winner columns and their order in our project.

## Independent reduction of the earlier bound

Inputs are a full finite $R\times u$ Monge oracle and $H$ distinct forbidden
cells, with both degrees at most $d$. Use leftmost tie breaking, equivalently
a symbolic column potential. Nothing is overwritten in the oracle.
For $d=0$ run SMAWK. Otherwise restrict $d$ to at most $D=R+u$ and split
columns into consecutive tiles of width at most $\lfloor D/d\rfloor$.
There are $O(1+ud/D)$ tiles. One tile of width $w$ contains $H_t\le wd\le D$
holes. Enumerate them by column and bucket by row, in $O(D)$ time including
the iterator overhead from the original degree promise.

In each row with $f$ forbidden tile entries request
$k=\min(w,2^{\lceil\log_2(f+1)\rceil})$ smallest columns. Group equal
requests, preserving row order. On the $m_k$ rows of one group the
classical selection algorithm costs $O(k(m_k+w))$. Scan its output
in arbitrary order with row marks to keep the least legal pair of value
and original column. An all-forbidden row contributes nothing. Otherwise
there is a legal candidate since $k>f$. Clear only marks that were set.
Across all groups in one tile,

$$
\sum_k k m_k\le 2(R+H_t),\qquad
\sum_{k:m_k>0} k=O(d+1),\qquad
\sum_{k:m_k>0} k(m_k+w)=O(D).
$$

The capped final group contributes at most one extra term. A tile costs
linear space even if the implementation retains every entry it reports,
since its entire time is $O(D)$. Reuse this space and minimize across
tiles. This proves $O(R+u+ud)$ time and $O(R+u)$ workspace. It substitutes
for the masked subroutine of the edit algorithm in both orientations.
The published selection theorem alone does not account for finding the
repairs or bounding the two-clean-indices scan.

## What remains after this comparison

Two elementary variants explain where total mask size enters. These are
our deductions from the cited result and its proof. Use row-minimum total
monotonicity with leftmost ties. A later column that strictly beats an
earlier one continues to do so in every later row. In reverse row order
an earlier column's weak win persists by contraposition.

1. A row degree bound $d_r$ alone gives $O(R+H+u(1+d_r))$ by the
   same equal-request buckets without tiles, using explicit lists.
   Alternatively use Park's first stage only. Peel the current winners.
   Finish a row if its winner is legal. Otherwise inspect the first legal
   winner in both directions among the peeled columns, retain the better
   candidate and pass this row to the next stage. Bitonicity justifies
   both searches. Each forbidden winner inspected can be charged at most
   twice in its own stage, and each continuation spends one distinct hole.
   Hence total row participation is $O(R+H)$ and there are at most $1+d_r$
   stages. Process a column's exclusions only when it is peeled, bucketing
   them by participating row.
2. With only a column degree bound $d_c$, the coordinator's two sweeps
   take $O(R+u+ud_c)$. After SMAWK, launch each row at its winner and
   walk left and right through every physical column to the first legal
   **winner column** on that side. The single-crossing inequalities above
   exclude everything farther out. In a gap between winners, all rows
   still walking from one side must forbid the winner bordering that side.
   At most $d_c$ survive. At winner columns the work additionally includes
   newly launched rows, totaling $O(R)$. Mark exclusions by column.

Partition both sides by dyadic degree, assigning degree $e$ to level
$\lfloor\log_2\max(1,e)\rfloor$. For rows at level $i$ and columns at level
$j\ge i$, process each row level once with the union of those columns,
using variant 1. For $i>j$, process each column level once with the union
of those rows, using variant 2. With level populations $r_i,c_j$ the
column charges are bounded by

$$
\sum_i 2^i\sum_{j\ge i}c_j + \sum_j 2^j c_j
=O\left(\sum_j2^jc_j\right)=O(u+H).
$$

The repetitions of rows against strictly lower column levels cost at most
$\sum_i i r_i=O(R+H)$. Every forbidden cell goes to just one rectangle.
Create ordered lists by scanning the original indices in order and appending
to all required levels. The same accounting pays for replication. With
explicit exclusions this yields $O(R+u+H)$ time and space. To bound
workspace by $D$ on column lists, greedily pack adjacent columns until
adding one more would exceed $D$ holes. Consecutive tiles together have
more than $D$ holes. There are $O(1+H/D)$ tiles, and merging answers costs
$O(R)$ per tile. A single column has at most $R$ holes and fits.

The improvement over a direct fixed-rank call matters. In a square array,
one fully forbidden row and one fully forbidden column give $H=2u-1$
and both maximum degrees $u$, making the earlier degree guarantee quadratic.
Even skipping full rows and columns leaves the same separation if half of
each is forbidden. This separates bounds, without proving a time lower bound.
A full queryable background is essential to the argument. Arbitrary missing
cells with only the defined rectangles tested need not admit such a background.
For example, the rows $(1,0,*)$, $(*,1,0)$, $(0,*,1)$ have no complete
two-by-two rectangle. A completion would force strictly decreasing entries
in the last row, contradicting the two given values.

## Other checks and limits

* [Chan, SODA 2021, pp. 1465–1482](https://doi.org/10.1137/1.9781611976465.88),
  abstract items 1, 2 and 4. Expected linear time for a Monge staircase,
  expected $O(n+K)$ for the global $K$ smallest Monge entries, and
  expected $O((n+\sum_i k_i)\log^*n)$ for arbitrary per-row quotas on a
  complete totally monotone square. The middle guarantee cannot be used
  as a quota oracle by taking $K=\sum_i k_i$. For example in $M_{ij}=ni+j$
  the smallest $n$ entries all lie in the first row. The variable quota
  problem can ask for more than one surviving minimum per row. Our
  argument makes no claim to solve it. The [companion paper](https://doi.org/10.1137/1.9781611976465.89)
  was verified only at bibliographic and partial abstract level. Neither
  full text was obtained from the [author index](https://tmc.web.engr.illinois.edu/pub.html)
  or SIAM. The [Mansour et al. follow-up](https://doi.org/10.1142/S0218195993000087)
  targets the $k$th statistic, especially large ranks. Checked its abstract
  and Park §3.1.2, not its journal proof.
* [Weiß et al., 2016](https://eprints.whiterose.ac.uk/id/eprint/98702/15/1-s2.0-S0166218X16301780-main.pdf),
  full open manuscript. Theorem 2, p. 193 and §6, pp. 196–198, concern
  global assignment with incompatible partners. For two dimensions
  the corridor extends $2\lambda$ diagonals either side and the state
  bound (31) is $\binom{4\lambda}{2\lambda}$. Independent row minima may
  all lie in the same column, as for the preceding example.
* [Gabow–Tarjan, STOC 1983](https://doi.org/10.1145/800061.808753),
  abstract, and [journal version](https://doi.org/10.1016/0022-0000(85)90014-5),
  metadata. The known-union-tree RAM bound removes union-find overhead
  after constructing a forest. The [Gawrychowski–Mozes–Weimann full text](https://arxiv.org/abs/1502.07663v3)
  Lemma 1 and Theorem 1 still spend $O(u\log(2+u)\log(2+R))$
  building the interval structures in the [earlier comparison](PRIORITY.md).
  Their partial matrices require row and column contiguity, p. 2.
  Lemma 5 on completion and Lemma 6 on staircase decomposition concern
  that setting. Neither assumption holds for arbitrary scattered holes.

Semantic and forward-citation searches covered the two Chan papers,
Kravets–Park, Mansour et al., Weiß et al., the two GMW preprints and their
journal version, and Kaplan et al. Queries targeted arbitrary exclusions,
fixed and variable quotas, and offline subrow or subcolumn minima. This
was a targeted review. In particular, a closed full text may contain a
closer intermediate lemma than its abstract advertises. No paper or
external data is included. This record is a paper argument, with no
timing, Lean or implementation claim.
