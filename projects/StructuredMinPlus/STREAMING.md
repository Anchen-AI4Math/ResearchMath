# A write-only output stream with four random words

The procedure in [streaming.py](streaming.py) uses the same fixed-input
and oracle conventions as [FIXED_TAPE.md](FIXED_TAPE.md). In particular,
the qualifying cells of a row form an unknown prefix of its order.
For $m,n\ge1$, reporting all $K$ hits takes $O(m+n+K)$ expected time,
$O(m+n)$ words on **every** input tape and at most $4w$ independent fair
bits, $w=\lceil\log_2 p\rceil$, $p$ the first prime at least $\max(2,n)$.
The answer is written to a stream that is never read. The statement is
about total work and peak workspace. There is no per-answer delay bound.

## Algorithm

Use the cubic and nested column sets $C_i$ of the paper. In the ideal
analysis its four coefficients are independent uniform field elements.
If the polynomial is formally constant, scan every cell once. This has
probability $p^{-3}$ and expected contribution $O(m)$. Otherwise
$|C_i|\le3\ell_i$, where $\ell_i=\lfloor p/2^i\rfloor$, by the root
bound applied to each possible residue. Thus $\sum_i|C_i|=O(n)$
deterministically, and at $\ell_i=1$ at most three columns are left.
This is also valid in characteristics two and three.

Use SMAWK to discard rows with no hits. Cut the remaining rows, in order,
into blocks of at most $n$ consecutive rows, filling each except possibly
the last. The same cubic is reused everywhere. Starting at each whole
block, process a row interval $J$ as follows.

* Run the materializing reporter on all columns, counting writes per row.
  Allow at most $32n$ distinct hits. On completion, send them to the
  output stream and release the report.
* If another write is needed, send **nothing**. In row order cut just
  after the first row at which the cumulative histogram reaches each
  of $2n,4n,\ldots,30n$. Also cut at the row midpoint, ignoring
  duplicate boundaries. Keep the endpoints, release the report and
  process all nonempty pieces.

Each increment is at most $n$. Before the midpoint cut the 16 pieces
each contain between $n$ and $3n$ observed hits. The extra cut leaves
at most 17 children, each with at most $3n$ observed hits and at most
half as many rows, rounded up. After the cut at least 15 pieces still have
at least $n$ true hits. The row recursion terminates. The leaves form a
partition, so correctness follows from exact reporting. The stack needs
$O(\log(2n))$ endpoints and only one report is live. Its linear arrays,
partition frames and bounded lists occupy $O(n)$ words. The initial
filtering and the positive-row index need $O(m+n)$.

Write $H(J)$ for the true number of hits and $H$ for the block total.
In a tree of internal (overflowing) intervals, every internal node with
zero or one internal child has at least $14n$ hits in its immediate leaf
children. These charges are disjoint. The number of nodes with two or
more internal children is smaller than the number with zero if the
tree is nonempty. Bounded branching gives $O(1+H/n)$ calls per block.
We may charge $O(n)$ per actual call for initialization, column arrays,
splitting, output and the final narrow scan. This costs $O(n+H)$.

## A charge valid for adaptive intervals

For a deterministic row interval $R$ in the block write $h=|R|$,
$D_{ir}$ for the number of row $r$ hits in $C_i$, and
$X_i(R)=\sum_{r\in R}D_{ir}$. For a dyadic $t\ge1$ order the columns
having at most $t$ hits in $R$ by row $r$'s key. Let $G_{irt}(R)$ count
the $C_i$ entries of this **fixed list** before the first $C_{i+1}$
entry, or all $C_i$ entries if there is none. Define
$$
 W_i(R)=X_i(R)+\sum_{r\in R}\sum_{t=1,2,4,\ldots}
 t G_{irt}(R)\,\mathbf1_{\{D_{ir}\ge t/2\}} .
$$
Only define gaps at levels with $\ell_i\ge2$. At the last level use
$W_i=X_i$. In charging $J\subseteq R$, keep the gap lists for $R$.

After the per-call base charge, the descent (including restoring arrays)
costs at most a constant times $\sum_i\min(|J|,X_i(R))$ since only
positive rows are passed to the next depth. For an ascent at $i$, the
non-base work is at most a constant times $W_i(R)$. In fact the sample
must already have completed, so
$$
 X_{i+1}(J)\le32n .
$$
Every active row has at least $\max(1,t-1)$ hits in $C_i$ at stage $t$.
Charge columns with more than $t$ hits in $R$ by the geometric sum of
$t$ below their degrees. Every other surviving column beats the sampled
minimum of the light columns for some active row. All sampled columns
light in $R$ are also light in $J$, since the latter is a subset.
It follows that the surviving column is counted by the indicated gap.
This gives the same weighted-width bound as in the manuscript, including
all filter and peel scans. Truncation can only shorten the corresponding
full computation. The heavy charge is $O(X_i(R))$ for a single call.
It need not be additive across disjoint calls inside one $R$.

## Two moment bounds

All events below are considered under the original ideal field law,
without conditioning on nonconstancy or on which nodes were reached.
Let $z_i=\ell_i/p$, $\mu=z_i H(R)$ and $s=6/5$. Then
$$
 \|W_i(R)\|_s=O(\mu+h^{2/3}\mu^{1/3}),\qquad
 \mathbb E (X_i(R)-\mu)^4\le h^3\mu+3h^2\mu^2 .
$$
For the second inequality divide the column weights by $h$ and expand
the centered fourth moment for four-wise independent $[0,1]$ variables.
Empty intervals are trivial. For the first, the fixed-list argument of the
paper gives $\Pr(G\ge v)=O(v^{-2})$. Integrating
$\min(\Pr(A),O(v^{-2}))$ against $s v^{s-1}\,dv$ yields
$\|G\mathbf1_A\|_s=O(\Pr(A)^{1/3})$, with no independence requirement.
For $\lambda=z_i H(\{r\})$, the raw fourth moment of $D_{ir}$ is
$O(\lambda+\lambda^4)$. Write $a=\lambda+\lambda^4$. The row's norm is at most
$$
 O\left(\min\{a^{1/4},a^{1/s}\}
   +\sum_{t\ {\rm dyadic}}t\min\{1,(a/t^4)^{1/3}\}\right)
 =O(\lambda+\lambda^{1/3}).
$$
The split is at $(\lambda+\lambda^4)^{1/4}$. If this is below one,
use $\|D_{ir}\|_s\le(\mathbb E D_{ir}^4)^{1/s}$ for the integer count
instead of its fourth norm. Minkowski and concavity give the claim.
Consequently for $Y(R)=\sum_i W_i(R)$,
$\|Y(R)\|_s=O(H(R))$ because $z_i\le2^{-i}$ and all rows are positive.
For any event $A$, Hölder gives
$\mathbb E[W_i(R)\mathbf1_A]\le\|W_i(R)\|_s\,\Pr(A)^{1/6}$.

## A deterministic cover of possible intervals

For scales $q=32n\,2^j$ for integer $j$ with $1/2<q\le H$, group
**all possible** nonempty row
intervals with $q\le H(J)<2q$ by $\lfloor8P(J)/q\rfloor$, where
$P(J)$ is the number of hits preceding the interval in the block.
There are $O(H/q)$ nonempty groups. In any one group the common
intersection $I$ has mass at least $7q/8$ and the union $R$ has mass
at most $17q/8$. Indeed the start prefix sums differ by less than
$q/8$ and each end prefix is its start plus a mass in $[q,2q)$.
The positive row counts turn these prefix comparisons into actual
intervals. The cover is for analysis only. Actual calls in one group
are nested, since they intersect.

**Small groups, $q<32n$.** Since $2q\le32n$, each actual node here
is a leaf. At most one such leaf occurs in each group.
Its non-base cost is $O(Y(R))$ including descent. Pay an additional
$O(n)$ per **actual** call. The remaining expectation per **possible**
group is bounded, up to a constant, by
$$
 \mathbb E (Y(R)-n)_+\le n^{1-s}\mathbb E Y(R)^s
       =O(q(q/n)^{1/5}).
$$
Summing over groups and scales costs $O(H)$.

**Large groups, $q\ge32n$.** Refine a group by dyadic row length $L$,
where $L$ is the smallest power of two at least $|J|$. There is at most
one actual node per refined group because child lengths halve, rounded
up. Its deterministic union $R_L$ contains at most $2L$ rows by common
intersection. All such $L$ are at most $2n$. The expected descent cost
per refinement is at most
$$
 O\Big(\sum_i \min(2L,H(R_L)z_i)\Big)=O(\sqrt{Lq}) .
$$
This uses $\min(a,b)\le\sqrt{ab}$.

For levels with $v=qz_i>256n$, ascent forces $X_{i+1}(I)\le32n$.
The mean is at least $7v/24$ and the column weights are at most $2L$.
The centered fourth moment makes the probability $O((L/v)^2)$.
Since $\|W_i(R_L)\|_s=O(v)$, the expected ascent contribution is
$O(v^{2/3}L^{1/3})$. Sum these geometric bounds over depths.

At levels with $v\le256n$ use the sum $Z(R)$ of their charges.
The moment bound gives $\|Z(R)\|_s=O(n)$, also for $R_L$.
The **last actual interval** of the unrefined group can be charged
once to $Z(R)$, even though its identity is unknown. For every
nonlast interval consider the fixed level $j$ maximal with $qz_j\ge4n$.
It exists, $qz_j<12n$ and $\ell_j\ge1$, because $q\le n^2$ and
$q/p\le n$. Hence
$$
 \mathbb E X_j(I)\ge 7n/2,\qquad \mathbb E X_j(R_L)\le 51n/2.
$$
Unless $X_j(I)\le3n$ or $X_j(R_L)>32n$, a run on $J$ writes all
$C_j$ hits of $I$ among its first $32n$ records. Indeed a nested sample
is completed before processing its complement. An earlier direct
singleton or narrow scan cannot overflow. Each child contains at
most $3n$ of these recorded hits, so no descendant could contain $I$.
This contradicts a later node in the same group. Either exceptional
event has probability $O((L/n)^2)$ by the fourth-moment bound.
Thus a nonlast interval costs $O(n(L/n)^{1/3})$ in expectation for
these levels, including the event of being nonlast.

Summing over $L$ costs
$O(n+\sqrt{nq}+n^{1/3}q^{2/3})$ per large group. Multiplication by
$O(H/q)$ and summation over the geometric scales cost $O(H)$.
The block costs $O(n+H)$, and the full expected time is $O(m+n+K)$.
Finally reduce four uniform $w$-bit words modulo $p$. The density ratio
for the whole tape is at most 16. This transfers the expectation once,
without transferring any conditional law.
