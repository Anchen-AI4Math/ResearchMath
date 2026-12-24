# Finding cuts by the number of full rows

**Historical derivation.** The current account is in
[the manuscript](paper/profile/README.md). Section 4 refines the
every-33rd-term argument below by partitioning positions by their
largest power-of-two divisor and the residue of the quotient modulo
64. It also adds optimal two-sided low/high padding and a separate
bound in terms of the total variation of the unknown counts. This
earlier argument remains useful for the subsequence bound alone.

This private note develops a second reduction for complete matrices.
It also adapts to repetition among the unknown counts. For unequal
lengths use the separate completion argument of RANK_PROFILE.md.
No third-party rank algorithm is implemented by a sorting adapter.

## A displacement inequality

For a cut through k cells with row counts d and width n, define

$$
 T_h=\#\{d_i\ge h\},\qquad S_h=\#\{d_i>n-h\},\qquad 2h\le n.
$$

The number of crossings is $T_h-S_h=p_h$. Write $e_i=\min(d_i,n-d_i)$,
$Z=\max_{j\ge1}j p_j^2$, $H=\sum e_i$. Viewed as a number of full rows,
$k/n$ is close to **both** $T_h$ and $S_h$:

$$
\max(|nT_h-k|, |nS_h-k|)
\le (n-2h)p_h+\sum_{j=1}^h p_j
\le n\sqrt{Z/h}.
$$

Indeed a noncrossing row incurs error $e_i$ and a crossing row at most
$n-h$. For the last inequality, sum $p_j\le\sqrt{Z/j}$ and telescope
$j^{-1/2}\le 2(\sqrt j-\sqrt{j-1})$. Alternatively the first bound is
at most $(n-h)H/h$: the charge of a crossing is at most $(n-h)e_i/h$
and a noncrossing charge at most $e_i$.

## Two sweeps and one selection

Start at $h=1$, all rows live. While $2h<n$ and a live row remains,
request ranks $h$ and $n-h+1$ in every live row. Let $F$ count the
earlier rows certified on the high side ($d_i>n-h_i$ when settled at
$h_i$), and let $r$ be the current number of live rows. For an integer
guess $U$ on $Z$ use $B=\lfloor n\sqrt{U/h}\rfloor$. For a guess on
$H$ use $B=\lfloor(n-h)U/h\rfloor$ instead. Put

$$
 l=\max(0,\lceil(k-B)/n\rceil-F),\qquad
 u=\min(r,\lfloor(k+B)/n\rfloor-F).
$$

Reject if $l>u$. Among live rows, keep the $u$ smallest low endpoints
in $P$ and the $l$ smallest high endpoints in $Q$. Reject unless
$Q\subseteq P$. For a sufficient guess, exactly $T_h-F$ low endpoints
and $S_h-F$ high endpoints are at most $x$. Both counts lie in $[l,u]$.
Thus $P$ contains every live row with $d_i\ge h$, and $Q$ contains only
rows with $d_i>n-h$. Assign the permanent interval $[0,h-1]$ to rows
outside $P$ and $[n-h+1,n]$ to those in $Q$. The rest continue at
depth $2h$. There are $u-l\le2B/n$ survivors on **every** continuing
attempt. No virtual pivots are needed. At the end assign the remaining
rows $[0,n]$. These are intervals for prefix lengths, not keys.

Write $[a_i,b_i]$ for each final interval. Reject if the sums fail to
bracket $k$. All prefixes through $a_i$ can be set aside. From the
remaining lists at positions $a_i+1,\ldots,b_i$ select the first
$k-\sum a_i$ keys and add their row counts to $a$. If this many is
zero, just use $a$. Check the largest last included key against the
smallest first excluded one, using original row ranks and treating an
empty outside as infinity. Strict inequality proves that every chosen
prefix is correct and its maximum is the answer. This check works
for any guess. All checked ranks have distance at most the exposure
depth of their row. For a sufficient guess the true prefix lengths lie
in the intervals, so the reduced selection and final check must pass.

Any batch at distance $h<d\le 2h$ has size $r\le2\sqrt{U/h}$ by the
preceding survivor bound. Thus $r\sum d\le 8U$. For the explicit variant,
$r\le2U/h$. This analysis includes bad guesses.

## Sharing repeated ranks

Let $D$ be the number of distinct true contributions including zero or
$n$ when present. To select in the remaining lists, keep intervals
$[a,b]$ of possible prefix lengths. When the current length $t=b-a$
is positive choose $g$ the largest power of two at most $t/8$, or 1 if
$t<8$. Request exactly the **original positions divisible by $g$**
in $(a,b]$. A representative's weight is the difference from the
previous representative or from $a$ for the first one. No query is made
for a short unrepresented suffix. At most 16 positions are queried per
row. At any key, the weight through that key undercounts the true rank
by at most $E=\sum(g_i-1)$ over nonempty intervals, since a row can
lose only a block interior or its final suffix. $E\le N/8$, where $N$
is the total remaining length.

Let $s$ be the residual rank. When $E=0$ select directly. Otherwise
discard whole blocks with cumulative weight strictly less than $s-E$.
Take $P$ as the first representative reaching $s$ or infinity if missing.
Discard positions starting at the first representative strictly larger
than $P$ in each row. The number of surviving positions is at most
$2E+2\max g-1$ as for the earlier block reduction. If $P$ is missing,
the total weight is less than $s$ and $N<s+E$, so the same bound holds.
Repeat. For a sufficient guess, all updated intervals contain $d_i$.
Thus a position at step $g$ is a multiple of $g$ within $16g$ of
$d_i$, giving at most $O(D\log(2n))$ distinct positions in a round.
The endpoint sweeps themselves use a common rank. A final verification
uses at most $2D$ positions.

For a round, direction and dyadic distance class let $r_j$ be its
frequency of requests at each distinct depth. In addition to the usual
Chan Theorem 3.3 cost one can instead pay, by Chan Theorem 3.5,

$$
 \widetilde O\left(nD+\sum r_j+
   n^{3/5}h^{1/5}\sum r_j^{2/5}\right)
 \subseteq\widetilde O\left(m+nD+(n^3 D^3 U)^{1/5}\right).
$$

The first class can always use the general bound near linearly.
Choose the cheaper cost formula *before executing* each group. To
avoid assuming that bad guesses have low diversity, use an outer
cost budget $T=m+n,2(m+n),\ldots$. For each $T$, try powers of two
from 1 through the first at least $m^2 n$, abandoning an attempt if the
cheaper unsubscripted cost for a single group exceeds $T$. The test uses
the actual request multiplicities. There are only polylogarithmically
many groups even when the guess is wrong. With $U$ within factor two of
$\max(1,Z)$, a sufficient budget up to logarithms is

$$
 m+\min\{n+(nZ)^{1/3}, nD+(n^3 D^3 Z)^{1/5}\}.
$$

There is no cost test on a random running time. Equivalently one may
dovetail the trials with independent randomness. The aggregate bound
covers all rejected attempts. This includes a near-$n^{6/5}$ upper
bound on square matrices with constantly many distinct counts without
knowing what those counts are. This does not contradict the worst-case
lower bound by ceilings on $Z$.

## Order, beyond the number of distinct ranks

For a vector in the original row order, define $L$ as the smaller of
the lengths of a longest strictly increasing and a longest strictly
decreasing subsequence. This is the fewest weakly monotone subsequences
of a **single common orientation** that partition the indices. To see
this, group entries by longest strict decreasing subsequence ending
there. An earlier larger entry at the same group would give a longer
decreasing subsequence. So groups are nondecreasing. The lower bound
follows because such a group meets any strictly decreasing subsequence
at most once. Reverse signs for the other orientation. The ending
lengths can be maintained in $O(r\log(2r))$ time by binary search.

For monotone prescribed ranks $q_i$ in a subset of rows, let $q=\max q_i$
and add $q-\min q_i$ dummy columns. A dummy prefix of length $q-q_i$ is
below all real entries of row $i$ and the other dummies are above them.
Keep the dummy block increasing within a row. For nondecreasing requests
put the block on the left, and for nonincreasing ones on the right.
In either case a win by the later column persists down the rows. Order
dummy keys by band, column and row to preserve global distinctness.
The common rank $q$ in this augmented matrix returns the original
$q_i$th key. Ranks from the high end first reverse both column order
and comparison. This reduces any monotone requested band to a single
common-rank call with at most twice the original width.

At a sufficient guess, for each grid step $g$ a requested position
$j_i$ is within $16g$ of $d_i$. On a strict increasing subsequence
of the positions at this step, taking every 33rd term yields a strict
increasing subsequence of the true counts, since $j_i$ is a multiple
of $g$. The same holds with comparisons reversed. Splitting a strict
subsequence among the $O(\log n)$ possible steps bounds its size by
$O(\log(2n))$ times the corresponding length for the true counts.
Reversal at the high end interchanges the two lengths. Endpoints and
final checks have the same property. Thus replace $D$ by $L$ in the
aligned runtime. The algorithm partitions **observed** requests,
requiring no prior covering. Cost caps cover wrong guesses as well.
One can still use the smaller grouping by identical ranks when that
is cheaper numerically.

For square arrays with counts $d_i=i$ in one-based indexing,
$Z=\Theta(n^3)$ yet $L=1$. For the same counts permuted into
$\sqrt n$ increasing blocks with decreasing value ranges ($n$ a
square), both strict lengths equal $\sqrt n$. Both arrays can use
strictly increasing real rows. This refinement is an upper bound.
The minimax lower bound for caps on $Z$ does not impose a cap on $L$.
