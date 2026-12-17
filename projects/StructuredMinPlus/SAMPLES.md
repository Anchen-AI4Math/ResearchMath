# Row selection from two disjoint column samples

17 December 2026 · [Prior work](ROUND6_PRIOR.md) · [Prototype](samples.py) · [Tests](check_samples.py)

**Round 7 update.** [A new threshold reporter](GUARDS.md) gives the
stronger expected linear bound in the complete case. This note keeps
the independent derivation from published primitives for comparison.

**Status.** Paper proof for internal review. The reduction below needs
only row minima, batched threshold reporting and ordinary linear selection.
In particular it is independent of the proposed deterministic results in
[QUOTAS](QUOTAS.md) and [FRONTIER](FRONTIER.md). Priority remains unsettled.

## 1. Results

Row $i$ requests its first $q_i$ column IDs in arbitrary output order.
Order defined entries by $(A[i,j],j)$ using the **original** column ID.
Allow zero requests. Clip at the number of defined entries and let
$Q$ be the sum after clipping. Use unit-cost access by row and column.
Use the same randomized computation model as the cited reporting
theorems, with exact comparisons, linear selection, random array access
and uniform sampling. Truncate logarithmic factors below at one.

**Theorem.** For an $m\times n$ complete leftmost totally monotone
matrix, this problem admits Las Vegas expected time

$$
O(m+n+Q\log^* n).
$$

Alternatively the bound is $O(m+n\log^{(c)}n+Q)$ for any fixed
positive integer $c$, with $c$ iterated logarithms.
For complete or staircase Monge matrices in Chan's arithmetic model,
the expected time is

$$
O(m+n+Q).
$$

The first bound matches the target stated after [Chan, SODA 2021,
Theorem 5.2, p. 1477](https://par.nsf.gov/servlets/purl/10300143#page=13).
For positive quotas the $m$ term is absorbed by $Q$. The comparison is
to the printed $O((n+Q)\log^* n)$ upper bound, especially when $Q=o(n)$.
For example, at $m=s$, $q_i=s$, $n=s^3$ the new bound is linear in $n$.
That example also gives linear time under the **first** sampling bound
on p. 1476. Use [the oscillating family](ROUND7_PRIOR.md) to separate
all three displayed estimates. No lower bound on the older algorithm
or claim of priority is intended.

Here leftmost total monotonicity means that for rows $i<i'$ and columns
$j<j'$, if $j'$ strictly beats $j$ at $i$, it still does at $i'$.
Equivalently work with distinct keys after the tie break. Monge means
$A[i,j]+A[i',j']\le A[i,j']+A[i',j]$ whenever all four entries exist.
For a staircase take precisely the rising or falling shapes of
[Chan, pp. 1465–1466](https://par.nsf.gov/servlets/purl/10300143#page=1).
Row endpoints are supplied or obtainable in linear total time.
This statement excludes general partial matrices.

## 2. A reduction with separate charges for columns and output

Consider any family closed under restricting to ordered subsequences
of rows and columns. Start with complete matrices. Section 5 gives
the endpoint changes for staircases. Suppose the following exact
primitives are available on every such restriction of $u$ rows and
$v$ columns, for nondecreasing $f,g\ge1$.

* Find all row minima in expected $O(u+v f(v))$ time.
* Given one pivot per participating row, report every defined entry at
  or below its own row's pivot, **including equality**. For $L$ outputs
  the expected cost is $O(u+v f(v)+L g(v))$.

We prove the expected selection bound $O(m+n f(n)+Q g(n))$.
Use linear-time selection on a list of $z$ distinct keys to keep its
first $q\le z$ in arbitrary order. The pivot of such a retained prefix
is its largest key. This costs $O(z)$, including materialization.
See [Blum et al., 1973](https://doi.org/10.1016/S0022-0000(73)80033-9).

**Algorithm.** Remove empty requests once. At a node of width $v$,
solve all unit requests in a single row-minima call. For each other
row write $q$ for its current demand, $k=\lceil q/2\rceil$ and
$b=\lfloor v/4\rfloor$. If $k>b$, read this row directly and keep
its best $q$. Here $v<4k$.

For the remaining rows draw a uniform permutation of the $v$ columns.
Use its first and second blocks of $b$ columns as $S$ and $T$. Mark
both blocks and scan the parent in order to obtain ordered restrictions.
Only these two children are possible. All rows share the same samples.

1. Recurse on $S$ for every remaining row, requesting its $k$. In each
   row take the worst of those $k$ as its pivot. Make **one** batched
   report on the **parent** columns. Where at least $q$ entries return,
   keep the best $q$ and finish the row.
2. Let $F$ be the rows with fewer than $q$ entries. Discard their first
   reports. Recurse on $T$ for **only** $F$, requesting the same $k$.
   Again report on the full parent columns and keep the best $q$ in
   each such row.

Skip empty batches. Keep the original row order by stable filtering.
Generate fresh random choices inside each call. Child arrays hold
original IDs directly, so access never follows an ancestor chain.
Group unordered reports into row lists by direct addressing in linear
time. A row appears at most once in each batch.

**Correctness.** Induct on width. The two base rules are exact.
Use ranks starting at one in this node's full row. If the first pivot
has rank below $q$, all $k$ selected sample columns have ranks in
$[1,q-1]$. A second such failure would place $2k$ distinct columns in
$q-1$ positions, impossible since $2k\ge q$. Thus a successful report
always exists, and its own prefix contains the requested answer.
This argument holds for every disjoint draw. Randomness controls cost.

## 3. Two estimates at a fixed node

Condition on the input of this node before generating its random
permutation. Fix a row reaching the sampling step.

**Reports.** Let $Y_U$ be the rank in the parent of the $k$-th
column of $U$ in the row order, for $U=S,T$. Both marginals are
uniform $b$-subsets. Marks on ranks $1,\ldots,v$ leave $b+1$ gaps
of unmarked ranks, including the ends. Every weak composition of $v-b$
into these gaps corresponds to exactly one subset. By symmetry each
gap has mean $(v-b)/(b+1)$. Thus

$$
\mathbb E Y_U=k+k\frac{v-b}{b+1}=\frac{k(v+1)}{b+1}\le 4k .
$$

The row contributes $Y_S+\mathbf 1_{\{i\in F\}}Y_T\le Y_S+Y_T$
entries. In particular **there is no conditioning on failure in the
second mean**. The expected total for the row is at most $8k$.
This remains valid even when most rows retry together.

**Child demands.** Let $X$ count elements of $S$ in the first $q-1$
positions. A retry requires $X\ge k$. Linearity of expectation and
Markov's inequality give

$$
k\Pr(i\in F)\ \le\ \mathbb E X
 = (q-1)b/v\ \le\ (q-1)/4 .
$$

Consequently this row sends total expected demand at most

$$
k+k\Pr(i\in F)\le\lceil q/2\rceil+(q-1)/4\le 5q/6 .
$$

For even $q$ the middle expression is $(3q-1)/4$. For odd $q\ge3$
it is $(3q+1)/4$. This is why the unit case is handled separately.
The estimate only uses first moments. No independence between rows
or between $S$ and $T$ is required.

## 4. Sum over the recursion

At depth $d$, let $W_d$ be the sum of widths of nonempty instances and
$D_d$ the sum of their demands. There are at most two children of width
$b$ per node. Thus $W_d\le n/2^d$ on **every execution**. By the second
estimate and iterated expectation,
$\mathbb E D_d\le (5/6)^d Q$.
One may expose samples in depth order for this calculation. Membership
in $F$ is determined by the parent's true ranks and $S$, irrespective
of how the exact first child computes its answer. Equivalently, fix
both child inputs given the parent samples and use fresh randomness
below them. Width decreases strictly, so the recursion is finite.

Summed over the tree, widths cost at most $2n$, and the expected sum
of demands is at most $6Q$. Since $k\le 2q/3$ for $q\ge2$, the first
estimate bounds the expected total reported volume by $32Q$.
The same accounting covers all lists of pivots and all direct scans.
The positive row count at every node is at most the local demand.
Formation of child arrays, tests for failure and output extraction
cost $O(u+v+L+\sum q)$ per node with $L$ the local reported volume.
There are at most two reporting calls and one minima call per node.
Apply their guarantees conditional on the actual fixed input of each
call. Using $f(v)\le f(n)$ and $g(v)\le g(n)$ gives the stated
$O(m+n f(n)+Q g(n))$ expectation, including the initial pass.

The per-node width counts *arguments to calls*. Internal entry reads
by a reporting algorithm are charged via its own running time. There
is no claim that each column is probed only twice. The analysis gives
expected time, without a deterministic bound on the reported volume.

The reduction itself, excluding primitive workspaces, uses expected
$O(m+n+Q)$ words, since the sum of materialized lists has this bound.
Even without taking expectations their total length is $O(m+n+mn)$
by the width sum and at most $m$ rows per instance. For the published
black boxes we use only the bound by expected time on words accessed
in a unit-cost model.

## 5. Staircases and the external theorems

**Defined intervals.** For a staircase all restrictions still have the
same type. Prefix counts of sampled columns give the two new endpoints
of each row in constant time after a linear scan. Thus we know whether
each sample has $k$ defined entries before sending the row to a child.
If it does not, omit this child request and use the entire **defined**
parent row as a successful report. Read only that interval. This
includes a short second sample after a retry.

To analyze this rule, order the undefined positions after all defined
ones, with arbitrary distinct ranks there. For a row of defined length
$\ell\ge q$ the report size is exactly $\min(\ell,Y_U)$, even for
a short sample. Failure still requires $k$ sampled positions in the
first $q-1$. All estimates remain upper bounds, as omitting requests
can only decrease child demand. No oracle access to an undefined
position or numerical completion is needed. A compact representation
of row minima can be expanded in $O(u+v)$ time.

**Complete totally monotone case.** Use SMAWK for minima
([Aggarwal et al.](https://doi.org/10.1007/BF01840359)).
[Chan, Theorem 4.1, p. 1475](https://par.nsf.gov/servlets/purl/10300143#page=11)
gives $f=1$, $g(v)=\max(1,\log^* v)$ or, alternatively, truncated
$f(v)=\log^{(c)} v$, $g=1$ for each fixed $c$. The remarks specify
only within-row comparisons and comparisons to the threshold.
Use the strict key order and compare to the row pivot for the latter.
This simulates a single common threshold, since each row can be
relabeled by the rank difference from its pivot minus $(i+1)/(m+1)$
for zero-based row $i$. This makes the threshold zero and avoids ties
even between rows. No ranks are computed. Chan's original weak
implication on raw comparisons is covered by using $(A[i,j],-j)$
instead of leftmost tie breaking. For example, rows $(1,0),(0,0)$
satisfy the weak implication, but the leftmost winners move backwards.
The two tie conventions must be matched with their respective promises.

**Monge case.** Use [Chan, Theorem 3.1, p. 1472](https://par.nsf.gov/servlets/purl/10300143#page=8)
for staircase reporting and row minima, with $f=g=1$.
Complete Monge matrices are included. For complete matrices one can
also use Theorem 2.1 after the row translation because the translated
Monge matrix and its transpose are both totally monotone.
[Page 1466](https://par.nsf.gov/servlets/purl/10300143#page=2) explicitly
states the row-threshold reduction. Assume exact unit-cost arithmetic
as needed for these translations and the cited Monge reporting
algorithm. A row-comparison oracle alone is not assumed sufficient.

For precision, given a row pivot in original column $p_i$, compare
to zero on the following lexicographically ordered entries, with
zero-based row numbers.

$$
B[i,j]=\big(A[i,j]-A[i,p_i],\ j-p_i,\ -(i+1)\big).
$$

This includes the pivot and just the desired ties. Each perturbation
is a row term plus a column term, preserving every Monge inequality.
For minima alone use $(A[i,j],j,-(i+1))$. These constant-size tuples
implement symbolic positive infinitesimals by addition, subtraction
and comparison. For any finite input the order is also realizable by
sufficiently small positive real perturbations. Equal raw values need
no assumed minimum numerical separation.

## 6. Applications and boundary

* **Convolution witnesses.** For arbitrary $a$ of length $n$ and
  discrete convex $b$ of length $l$, the first $q_t$ distinct witnesses
  $i$ for $a_i+b_{t-i}$ on **every** output diagonal are available in
  expected $O(n+l+Q)$ time, even for oscillating quotas. Complete $b$
  beyond its endpoints with slopes $\pm D$, where
  $D=4\max(\|a\|_\infty,\|b\|_\infty)+1$. Invalid pairs then cost
  more than all valid ones. For $i<j$, $b_{t-i}-b_{t-j}$ is
  nondecreasing in $t$, giving the Monge inequality. Clip to the
  valid count $\min(n,l,t+1,n+l-1-t)$ for zero-based $t$. This
  removes the monotone-quota restriction of [the earlier application](QUOTAS.md)
  at the cost of randomization. It does not improve convolution with
  two edited operands.
* **Explicit exclusions.** With $h_i$ distinct banned defined positions
  per row, clip the legal demand $q_i$ first and request $q_i+h_i$
  ignoring bans. Delete banned columns and keep the first $q_i$ of the
  rest. A reusable column mark array suffices, clearing only touched
  positions. Replace $Q$ by $Q+\sum_i h_i$ in the bounds. In the Monge
  case the total expected cost remains linear in input plus output.
  Access to the underlying banned values is essential.

**Relation to earlier methods.** [Chan, §5.2, p. 1476](https://par.nsf.gov/servlets/purl/10300143#page=12)
already recurses on a half-sample and reports to sample thresholds.
The first approach there uses an additive per-row safety margin and
a high-probability argument. The printed theorem then uses geometric
divide and conquer. The change here is to budget a second **disjoint**
sample for just the insufficient rows. The two widths still contract,
and the retry can be charged using only an unconditional rank mean.
See [the search record](ROUND6_PRIOR.md) for the limits of the comparison.

**Implementation boundary.** With the new option `guarded=True`,
complete inputs use [the new reporter](threshold.py). The following
describes the older alternatives used by default for reproducibility.

[samples.py](samples.py) implements the
reduction and [checks](check_samples.py) its outputs. On complete
matrices it uses SMAWK for singletons. Its reference reporters either
scan a row or grow the threshold component containing the pivot, mask
that interval, and use [one exact outside minimum](MASKED.md) per row
in a batch. A qualifying outsider triggers a full scan of that row.
The latter backend costs linear time in batch dimensions plus output
when every qualifying set is contiguous, including the perfect-tree
test family on every ordered restriction. On unrestricted inputs
rescans can be expensive. Interval inputs use direct scans for both
primitives. Neither backend implements Chan's general reporting bounds.
[Measurements and exact commands](PROGRESS.md) separate the charges.
