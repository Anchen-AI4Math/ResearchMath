# An adaptive reduction for one global order statistic

**Historical derivation.** This note develops the two-completion
method. See [the manuscript](paper/profile/README.md) for the
alternative endpoint sweep, proof for unequal lengths, integer
lower bounds, index, experiments and explicit limitations.

Local research note. The algorithm in this file uses a published
**row rank** oracle. Its proofs and tests are independent of the
threshold-listing manuscript, its samplers and its checker. No claim
of external review or priority. The external input is Theorem 3.3 on p. 1492 of
[Chan, SODA 2021](https://doi.org/10.1137/1.9781611976465.89).

## The parameter

For an $m\times n$ matrix with distinct keys let $x$ be the global key
of rank $k$, $d_i$ the number of keys at most $x$ in row $i$, and
$e_i=\min(d_i,n-d_i)$. Put $p_t=\#\{i:e_i\ge t\}$ and
$Z=\max_{t\ge1}t p_t^2$, zero when every $e_i$ vanishes. These
parameters are unknown to the algorithm. The target expected time is
$\widetilde O(m+n+(nZ)^{1/3})$. The dependence on the profile can be
strictly smaller than $(mn\min(k,mn-k))^{1/3}$. In fact
$Z\le(\sum_i\sqrt{e_i})^2\le m\sum_i e_i$.

Only comparisons are used by the reduction, with batched calls
asking for one order statistic per specified row. In a totally
monotone matrix use Chan's Theorem 3.3 with a fixed row subset in
the given order and all columns. For accesses near the upper end
reverse both column order and comparison direction. An arbitrary
row permutation is never needed. The data structure for a virtual
row is only a map of positions to original row ranks.

## Sandwiched order statistics

Start with $U=\lfloor(m+n)^3/n\rfloor$ and double after a rejection.
Each run starts fresh. At scale $h=1,2,4,\ldots$, every active row has two accessible
tails of length $h$. If $2h\ge n$ all of it is accessible. An inactive
row keeps its last scale, its two tails and the previously assigned
side of its middle. In a row with a gap, call the keys at ranks $h$
and $n-h+1$ respectively $a_i,b_i$. Fill the middle of length
$w=n-2h$ with copies of either $a_i$ or $b_i$. The result is a sorted
virtual row, with ties. No original row is sorted explicitly.

The induction invariant when $U\ge Z$ is that every row frozen at
$a_i$ has $x<a_i$ and every row frozen at $b_i$ has $b_i\le x$.
Its count through $x$ is therefore exact. At scale $h$ fill all active
middles first with lower endpoints, then with upper endpoints. In each
case find the virtual key of rank $k$, respectively $l,u$. The true
key lies in $[l,u]$. Indeed the first fill has at least $k$ keys at
most $x$, and the second has at most $k-1$ keys strictly below $x$.
A frozen row contributes its exact count through $x$ and cannot
increase its strict count below $x$.

Only the $p\le p_h$ active rows with $a_i\le x<b_i$ can have
incorrect counts through $x$. For the lower fill the count at $x$
is at most $k+pw$. At $l$ it is at least $k$. Thus at most $p$
lower endpoints lie in $(l,x]$ since each accounts for a jump of
at least $w$. For the upper fill the count at $x$ is at least
$k-pw$, and the strict count below $u$ is less than $k$. Thus
at most $p$ upper endpoints lie in $(x,u)$. If $u=x$ this interval
is empty. The asymmetry at the boundary is intentional.

Set $b=\lfloor\sqrt{U/h}\rfloor$. Let $L$ contain the rows with
$a_i\le l$ and the next $b$ rows by increasing $a_i$. Let $R$
contain the rows with $b_i\ge u$ and the next $b$ by decreasing
$b_i$. A row outside $L$ freezes at $a_i$. A row outside $R$
freezes at $b_i$. Reject the guess if both tests apply. When
$U\ge Z$, the two tests are sound. Keep $L\cap R$ active. This set
has size at most $3b+1$. Indeed at most $p$ truly straddle, at most
$b$ are extra on the left and at most $b+1$ are extra on the right,
including a possible equality $b_i=u=x$. Reject if the cap is
exceeded. Double $h$.

When there are no active gaps, take the virtual key $y$ of rank $k$.
Require its inclusive count to be exactly $k$. Also check every frozen
inequality at $y$. The count is then exact on the input, and $y$ is
a real key. This certifies every successful run, even with too small
a guess. When the guess suffices all these checks pass, since $x$
is still represented and its inclusive count equals $k$. A row
frozen to an upper endpoint equal to $y$ explains why a virtual kth
key alone would not certify the answer.

## Cost of the simulation

Break equal virtual keys stably by row and virtual position. Maintain
an interval per row, with $N$ remaining positions, local rank $s$.
For an interval of length $t>0$ partition it into consecutive blocks
of size $\lceil t/8\rceil$, with possibly a shorter last block.
Read the maxima in at most eight parallel rounds. Sort these by
their stable keys and give each its block size as weight. Let
$E=\sum_{t>0}(\lceil t/8\rceil-1)\le N/8$ and $W$ be the largest
weight. For any cut the cumulative representative weight is below
the true prefix size by at most $E$, since each row contributes at
most the interior of one block to the error. Also $W-1\le N/8$.

Let $P$ be the first representative at cumulative weight $\ge s$.
In every interval remove the first representative strictly after
$P$ and everything later. Keep at most $s+W-1+E$ items before the
low-end removal. Remove on the low side all whole blocks through
the last representative of cumulative weight $<s-E$ (possibly none).
This removes at least $s-E-W$ items, all strictly before the target.
Adjust the local rank. The new size is at most $2E+2W-1\le N/2+1$.
If $E=0$ all positions were read, so just return the exact answer.
Otherwise $N\ge9$ and at most three quarters remain. On the final
fill the resulting row prefixes have total length $k$. Check the
first position after each non-full prefix against the selected value
to rule out an incomplete equality block. The successful run thus
also gives the true inclusive row counts.

In each parallel round group by direction and by dyadic distance
from the nearer end. At distance one the time is near linear. At
distance $h<d\le2h$ all $r$ rows survived scale $h$. Hence
$r\le3\lfloor\sqrt{U/h}\rfloor+1$ even on a failed guess. The sum
$Q$ of requested ranks satisfies $r Q\le2hr^2\le32U+2h$.
Apply Chan's row selection bound separately to each group.
All repetitions, levels, block rounds and groups contribute only
polylogarithmic factors, and the last guess is at most
$\max(\lfloor(m+n)^3/n\rfloor,2Z)$. The bound inherits Chan's
model and expectation. No new random-bit bound is claimed.

For thresholds given separately in advance, test depths $1,2,4,\ldots$
(capped at $n$) at both ends in all still undetermined rows. Binary
search inside the first tail guaranteed to cover the shorter count
or its complement. At scale $2h$ at most $p_h$ rows remain, so the
same time bound holds. To check a proposed $(x,d)$, verify the sum
and range, test ranks $d_i,d_i+1$ when present, and require equality
to $x$ for some last chosen key. The check costs the profile bound
of the proposal. These tests and the search assume a correct row
oracle. The reference adapter sorts rows and is only for testing.

## Lower bound at every rank

Fix $k$ and a nonempty class $Z\le z$. Normalize
$z\gets\min(z,m\min(k,mn-k))$. Even with this promise, strict Monge
matrices with distinct polynomial-size integers require
$\Omega(m+n+(nz)^{1/3})$ probes in the worst case. The output is
the **value**. A common baseline and one alternative per disjoint
row (or column, or cell) force a zero-error algorithm to read each
set. With per-input error at most $\delta<1/2$, couple random tapes.
The probability of a read on the baseline is at least $1-2\delta$
for each set. This lower bound also applies to verifying a proposal
by supplying the correct baseline answer in every case.

### Base term

Sort any feasible counts $d_i$ in decreasing order. Put $D=m+2$,
$B=10nD$, and call the last positive row special. Make all rows
increasing arithmetic progressions with strictly decreasing integer
steps. Rows above the special row have even steps strictly above
$2B$, of order $B$, with their last selected entry at minus half
their step. The special row has step $D$ and last selected entry 0.
The remaining rows have distinct decreasing steps between 2 and
$D-1$ and start above $B$. Add fixed distinct separable residues
$(in+j+1)/(8(mn+1))$ with zero-based indices, clearing denominators
at the end. Offsets below refer to integer parts.

Raise any positive row so its last selected entry reaches 1.
Alternatively, shift any empty row so its $d_s$-th key is one below
the first special key, where $d_s$ is the special count. This
transfers $d_s$ selected entries to the previously empty row.
For a column with some selected entry, raise its maximum selected
entry to 1 by a column shift. In an entirely unselected column,
lower the special cell to $-1$ by a column shift. All other cells
in that column stay high. This replaces the last special cell by
another one in the same row. All alternatives change the value
without changing the multiset of counts or strict Monge inequalities.

### Superlinear term

It suffices to treat $(nz)^{1/3}\ge4(m+n)$. Use
$g=\lceil m^2n/z\rceil$ groups, and integers
$a=\lfloor(m^2/(8ng))^{1/3}\rfloor$,
$b=\lfloor(n^2/(8mg))^{1/3}\rfloor$. Both are positive and at
least half the corresponding real roots. Each group uses points
$(x,y)$ in $[a]\times[2ab]$ and lines $y=sx+t$ with
$(s,t)\in[b]\times[ab]$, one-based intervals. Each line has $a$
incidences. In group $j=0,\ldots,g-1$, put $c=16j(a+1)(b+1)$
and replace points by $(c+x,-c^2-2cx+y)$ and lines by slope
$-2c+s$, intercept $c^2-cs+t$. The residual at a point of a group
separated from the line group by $d$ is
$d^2+2dx+ds+sx+t-y$, positive if $d\ne0$. Append high horizontal
lines to reach $n$ columns.

There are $r=2ga^2 b\le m/4$ hard rows and $gab^2\le n/8$ grid
columns. At most $rab^2\le z/(32m)$ hard cells have nonpositive
residual. For $2k>mn$, reflect all lines and points vertically
before padding. Then at most $z/(32m)$ hard cells are positive.
Either way one can put exactly $k$ nonpositive cells in the whole
matrix. Add $m-r$ points with enough full and empty rows and at
most one partial row. Double all heights first. At sufficiently
negative distinct integer abscissae all line heights are distinct
even integers. Choose an odd ordinate for each prescribed rank.
The shorter counts sum to at most $z/(32m)+n/2\le z/m$.

For a coordinate bound $B$ use $L=16(B+1)^2$ and map each point to
$((Lx+y)/(L+x),Ly/(L+x))$. The new slope and intercept are
$L(Ls-t)/(L^2+Ls-t)$ and $L^2t/(L^2+Ls-t)$. Point abscissae
are now distinct and slopes are distinct even for originally
parallel lines. The new residual equals
$L^3(sx+t-y)/((L+x)(L^2+Ls-t))$, so signs and incidences are
preserved. Sort points by increasing new abscissa and lines by
decreasing new slope. Rational separation gives a mixed difference
with strict Monge slack at least $1/(16L^6)$. Multiply by $256L^6$
and round down, leaving slack at least 14 and nonzero integer
parts of magnitude greater than 4. Add fixed distinct separable
fractions $(in+j+1)/(mn+1)$ and clear denominators. All coordinates,
scales and final integers are polynomially bounded.

The last selected entry lies among the $I=ga^2 b^2$ incidences.
Raising any one incidence by one unit before denominator clearing
changes the selected value and preserves the whole set of selected
positions, all row counts, distinctness and strict Monge slack.
The floor bounds give $I\ge(nz)^{1/3}/(256\sqrt[3]{2})$.
This adapts the incidence principle of Chan's Section 4 to the
profile promise, with explicit rank placement and integer margins.
That particular construction gives no information about locating the
selected set alone. See paper/profile/counts.tex for a different family
reserving one incidence at rank k+1. It forces even the count vector
to change on many single-cell alternatives.

## Uniform promise classes

The same minimax bound holds for any symmetric statistic $F$ of the
shorter depths between $Z$ and $m^2\max_i e_i$. For the nonempty class
$F\le z_0$, use $z=\min(z_0,m\min(k,mn-k))$ in the time bound.
The base examples preserve the entire multiset. For the superlinear
examples modify only the padding. Put $t=\lfloor z/m^2\rfloor$ and
$p=m-r$. Every hard row has shorter side at most $ab^2\le z/(8m^2)$.
Among $p$ new rows with $j$ counts in $[n-t,n]$ and the rest in $[0,t]$,
the possible sums form the integer interval
$[j(n-t), j(n-t)+pt]$. These cover $[0,pn]$ since $(p+1)t\ge n$
by the large-regime hypothesis. Thus every row can have shorter
depth at most $t$, while the global rank is prescribed exactly.
This works for $Z$, $(\sum_i\sqrt{e_i})^2$, $m\sum_i e_i$, and
$m^2\max_i e_i$, among others. It is a worst-case result for a sublevel
class. It does not imply hardness for each single histogram, and in
particular does not contradict faster algorithms for common row ranks.

## Unequal widths and partial matrices

A list may now have its own length, and a physical row may be the
disjoint union of at most $\rho$ lists. We use one list per row of
each complete totally monotone rectangle of a disjoint partition of
the defined cells. Rectangles have total height $R$ and total width
$C$. Order the subrows of each rectangle by original row index.
For every row take its two-sided depth relative to its *defined*
length. Define $Z'$ by the same rule on all lists. One has
$Z'\le4\rho Z$, since the depths of the pieces sum to at most the
physical row's depth. Thus the list count at depth $h$ is at most
$\sum_{j=1}^{\rho}p_{jh}\le2\sqrt{\rho Z/h}$. A sharper bound
per layer is possible, but this suffices for a logarithmic split.

The endpoint argument needs a change when the gaps have unequal
widths. Partition live lists by current depth $h=2^t$ and width
bin $W=2^s\le w_i<2W$ with $w_i=n_i-2h>0$. Give a group priority
$2s-t$. At a step use both completions of **all** live lists and
compute their global rank bounds. Prune only the groups of largest
priority. Every survivor doubles its own depth, so its priority
strictly decreases or it no longer has a gap. The number of steps
is logarithmic in the longest list.

For budget $U$ on $Z'$ set
$E=\sum_G(2W_G-1)\min(|G|,\lfloor\sqrt{U/h_G}\rfloor)$ over all
current live groups. For a sufficient guess both count errors are at
most $E$. In a maximal group of width bin $W$ use
$c=\lfloor E/W\rfloor$ extra endpoints on each side, with the same
freeze tests and cap $3c+1$. Each endpoint in a charged interval
accounts for at least $W$, and the group has at most $c$ true
straddlers. For *any* guess $c\le2A\sqrt{U/h}$ for at most
$A=O(\log^2(2C))$ groups, since every group's $W_G/\sqrt{h_G}$
is at most the maximal group's ratio. For a given $h$ each width
bin at that depth is processed at most once. Summing the caps
bounds all requests in $(h,2h]$ by $\widetilde O(1+\sqrt{U/h})$
even on a rejected attempt. Apply the row algorithm rectangle by
rectangle, and use
$\sum_j n_j^{1/3}r_j^{2/3}\le C^{1/3}(\sum_j r_j)^{2/3}$.
This gives $\widetilde O(R+C+(C Z')^{1/3})$ expected time.
Sum inclusive contributions by physical row at the end.

For column domains supplied as a total of $s$ disjoint runs,
assign each run to its canonical nodes in a binary tree on the rows.
At every node collect the assigned columns in increasing order.
There are no repeated columns in one node, $R=O(m\log(2m))$,
$C=O(s\log(2m))$ and $\rho=O(\log(2m))$. Count the input column
headers as well. This yields $\widetilde O(m+n+s+(sZ)^{1/3})$
expected time. One run per column recovers the complete-case bound,
and the complete-case lower bound still applies to that family
when the target rank and ceiling are feasible on complete inputs.
Do not fill holes with large keys or assume monotone starts or ends.

The same scheduling argument with priority $s-t$ and the bound
$U/h$ in place of $\sqrt{U/h}$ supports explicit deterministic
tails. Since the sum of the list depths is at most $H$, the total
time is $\widetilde O(m+n+s+H)$ for this variant, with a separate
reassembly step if actual column IDs are wanted.
