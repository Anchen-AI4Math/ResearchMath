# Deterministic prescribed ranks from two discrete sweeps

Research notes of 2026-12-24. Proposed proofs for scrutiny. Generated
by Codex, with no priority or human-authorship claim. All ranks are
one-based in these notes. A later column that wins (has a smaller
key) keeps winning at all later rows. Comparison access only. A
group of requested rows in order and any fixed subset of columns
in original order still have this property. Write soft O to allow
polylogarithms in the input dimensions.

## A short list of queries on many columns

Claim. Any p thresholds or prescribed rank queries on t columns in
nondecreasing order of their row indices take soft O(t+p^2) time.
The rows can be supplied one at a time, with repetitions and with
adaptive queries. The underlying matrix and the set of indices in
which a row can occur are fixed. The algorithm may inspect keys in
a future row.

Call a column a hit at a threshold if its key is at most that
threshold. Partition columns by the entire word of earlier hits.
Maintain one ordered sequence of nonempty classes for each word
weight, the number of ones. The words need never be stored.

**Key order lemma.** Within a weight, different words put their
classes in increasing key order at every current and future row.
The word having 1 at the last difference goes first. Indeed let x be
in this class and y in the other one. There is a previous comparison
where y hit but x did not, by equality of weights. Since y then beat
x but now lost, y is the earlier column. The win by x persists.
The reasoning also works with multiple thresholds in the same row.
Opposite comparisons must occur at distinct rows.

Hence in each ordered sequence a threshold cuts a prefix of classes
and at most one class internally. Find it by subtree sizes and
extreme keys. For new weight w concatenate the hit prefix from w-1
with the missed suffix from w. This is the correct order by the new
last bit, so no merge is required. A balanced joinable tree supports
the cut and join and stores class sizes summed over each subtree.
After j thresholds there are at most j+1 sequences.

An unordered class maintains minimum and maximum key at any row
using a sparse binary tree by original column number. At each
internal branch the minimum of the right half beats that of the
left half on a suffix of rows. The same is true for the relation
"the maximum of the right half is smaller". Both predicates are
monotone by the matrix condition. Binary search for each switch
using the child trees. A query follows one path and an insertion
or deletion rebuilds one path in polylogarithmic time. Split an
internally cut class by taking one minimum hit and one maximum miss
at a time while both exist. At most twice the smaller side is
removed. Return the removed members of the larger part to the old
tree and put the smaller part in a new tree. The total number of
moves is O(t log(2t)) since a charged member enters a part at most
half its old size. These envelope and split ingredients are variants
of Chan (SODA 2021, Lemma 2.1 and Corollary 2.1).

## A pivot using comparisons only

A snapshot of s columns supports a central key for any row after
soft O(s) work. For small s just sort on demand. Otherwise, on a
row interval sort the columns at both endpoints. Compute the
number of incident inversions per column between those endpoint
orders by two prefix-sum sweeps (or merge sort). Each pair changes
at most once. Thus at every intermediate row a column's position
differs from its left position by at most its incident count.
If some column starting in the central third has count at most s/12,
use it throughout this interval. Otherwise Omega(s^2) pairs invert.
For a fixed start the feasible witnesses can only disappear.
Find the largest good endpoint by binary search and repeat right
after it. Each failed one-step extension has more than s^2/72
inversions, and the sets of inversions for distinct failed
extensions are disjoint. There are at most 36 successful intervals.
Only a constant number of starts and witnesses are needed.
The arrays used in constructing them take O(s) temporary words.
A singleton row always succeeds.

Keep a snapshot until at least one eighth of its members have
left the class. Rebuilding can be charged to departures. A new
class is built on its smaller side. A snapshot key that has left
the class may still be used as a threshold since it is a column
of the original query. For large snapshots at least one eighth
of the present class is on each weak side of the chosen key. Use
exact medians on small current classes.

For selection in a row, keep the interval of uneliminated keys.
It consists of whole classes. In each weight its intersection is
a consecutive range found using the two endpoint tests. In that
range take the class containing the middle position, and use its
central key. At least 1/16 of the range is on each weak side of
this estimate (include all preceding or following classes). A
weighted median of these estimates with the range sizes as weights
puts at least 1/32 of all remaining keys on either weak side.
Make a threshold query on this pivot in the same row, retaining
the split. It is a real key in the full query. Return it on equality
of ranks. Otherwise discard the low side through the pivot, or
keep the low side through the pivot, according to the rank.
The latter removes at least N/32-1 keys for N remaining. Finish
directly at N <= 64. Only O(log(2t)) threshold operations are needed
per selection. The current interval is local to that selection.

## A constant number of buckets at one band

For p rows seeking one rank each in [1,h] among n columns use a
parameter 1 <= b <= h. Divide the sorted positions into bands
of b consecutive ranks starting at rank one, shortening only the
last if necessary. Process each requested band **separately**.
Retain the query rows in original order. A band covers [a+1,d]
where a is a multiple of b and d=min(a+b,n).

For this band group positions into at most five nonempty buckets.
Use the band itself and its two immediate neighboring bands when
present. Call these three (or fewer) the window. Combine all
positions farther to the left into one bucket and all farther to
the right into one bucket. Only the extreme buckets can have
size different from b. Sort at the first row and put each column
in the bucket for its rank. Maintain the invariant that each
bucket lies entirely below every bucket at distance two or more
to its right. Thus every column outside the window on the left
lies strictly below the requested key. It beats every key from
the central bucket onward, so its rank is at most a. On the
right its rank is at least d+1 by the symmetric argument.

Use the same min/max envelopes to check all bucket pairs at
distance at least two. Their number is constant. Check at the
next requested row, without processing the intervening rows.
While a violation exists take a violating pair of **maximum
bucket distance**, i < j. Write x = max bucket i and z = min
bucket j, so x > z. Let M be an intervening bucket of size b.

1. If max M > z, exchange max M with z.
2. If x > min M in the updated configuration, exchange x with min M.

Each exchange preserves bucket sizes. Test all pairs again.

## Charging repairs to a narrow interval in the true order

Let L and R be the numbers of positions outside the window on
the left and right. For true position r, use
g(r) = clamp(r, L-b, n-R+b+1). At most 5b+1 steps of this
function have nonzero slope. For each column multiply g(r) by
its current bucket number and sum. Take the difference between
the maximum possible sum for the bucket sizes and this sum as
potential. The maximum depends only on the sizes. It is attained
by true order, by exchanging inverted assignments. The potential
is nonnegative and initially zero.

At a repair all buckets before i lie below z, and all after j
lie above x, by maximum distance. Consequently the rank of x
is at least L (it is a maximum) and the rank of z at most
n-R+1 (it is a minimum). Every exchange of a larger earlier key
with a smaller later one drops potential by at least their
difference in g. We claim the total drop is at least b.
If any original member of M lies below the lower clamp, the
second exchange occurs with a key at or below the clamp, and x
has g at least L. If any lies above the upper clamp, use the
first exchange with z. Otherwise let u and v be the least and
greatest original positions in M. The first exchange pays at
least max(0,v-g(rank z)). The updated minimum can only decrease,
so the second pays at least max(0,g(rank x)-u). Their sum is at
least v-u+1 >= b since g(rank x)>g(rank z). The strict inequality
follows from rank x > rank z and their two one-sided bounds.
This also handles b=1. In particular the repair loop terminates.

For analysis expand the successive sorted row orders into one
common sequence of adjacent swaps, interpolating by insertion
sort and skipping none of the rows queried by any band. Every
pair swaps at most once and a later column always moves up in
a swap. Use the same sequence even when a particular band skips
rows. A swap at positions r,r+1 changes the potential for fixed
buckets by at most four and has zero effect when g is flat.
The active ranges of the clamps over all requested bands cover
each position at most a constant number of times and are contained
in positions at most h+O(b).

There are at most nt swaps at positions r <= t. Charge the
column moving down. After its j-th such swap at least j larger
column indices permanently precede it. Immediately after that
swap there are only r preceding positions, so j <= r <= t.
This yields O(nh/b) repairs over all bands without sampling.

## Sending queries to the short solver

Cut each band's history into epochs of at most b **exchanges**.
Epoch boundaries can occur inside the repair loop. Assign a query
only after all its repairs have completed. The set C for an epoch
includes the columns of its initial window and both participants
in every exchange of this epoch. Hence |C| <= 5b. Columns outside
C remain in their respective exterior buckets. Their contribution
below every requested key is constant, the size of the left bucket
less the number of columns of C starting in it. Deduct this number
from every requested rank. Compute it from the initial window and
the first exchange involving each new participant. Sorting C by
original column number gives a totally monotone subproblem.

Split each epoch further into chunks of at most floor(sqrt(b))
queries. Solve on C using the short algorithm in soft O(b) per
chunk. This yields soft O(n+nh/b+p sqrt(b)) in total, including
sorting and building trees anew for each of at most ceil(h/b)
bands. Use b near (nh/p)^(2/3), clipped to [1,h]. If b=h due
to clipping, p sqrt(h) <= n. If b=1 due to clipping, nh <= p.
This gives soft O(n+p+(p^2 n h)^(1/3)).

Group arbitrary positions by dyadic scale h to obtain deterministic
soft O(n+p+(pnQ)^(1/3)) for Q the sum of positions. At every scale
the cap is less than twice each position, clipping at n.

## Just one common rank k

Use a single band containing k with b <= k. Only swaps at
positions k+O(b) or k-O(b) are charged. For b a small constant
fraction of k the total number of such swaps is O(n k^(1/3)
b^(2/3)) by the classical multiple-level bound for pseudolines
(Dey, Tamaki and Tokuyama, as in Chan's Lemma 3.2).
The swap sequence is a subword of a simple wiring diagram. Start
with the identity order of column numbers, reach the first
permutation by swapping the necessary increasing pairs, follow
the row transitions and finish at reverse order. Each pair crosses
exactly once. The crossings at adjacent positions correspond to
the indicated levels up to an offset of one. For b comparable
with k the elementary shallow bound O(nk) already suffices.

Thus the cost is soft O(n+p+n(k/b)^(1/3)+p sqrt(b)). Use b
near (n k^(1/3)/p)^(6/5) clipped to [1,k]. The bound is
deterministic soft O(n+p+(p^2 n^3 k)^(1/5)).

Store only nonempty weights. A subset is a compressed binary trie,
with just one branching node per merge of two nonempty sets. Live
classes are disjoint. Each snapshot uses a constant number of
positions after construction. The online solver uses O(t) working
words and the full algorithm uses O(n+p), processing bands and
epochs sequentially. The global complete algorithm uses O(n+m).

These two constructions replace both expected oracles used in the
adaptive selection manuscript, including on padded matrices. Check
the precise references, constants and claims in the final manuscript
before dissemination.
