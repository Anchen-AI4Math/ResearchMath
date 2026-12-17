# Reporting monotone row quotas in a totally monotone matrix

17 December 2026 · paper proof for internal review · priority open

[Algorithm](quotas.py) · [Test driver](check_quotas.py) · [Local Lean lemmas](QuotaCut.lean) · [Prior art](ROUND4_PRIOR.md) · [Witnesses](witnesses.py)

## Statement

In a complete $m\times n$ matrix order each row by the strict key
(value, original column number). Write $x\prec_i y$ for the better
column in row $i$. For $i\le j$ and $x<y$, assume

$$
y\prec_i x \quad\Longrightarrow\quad y\prec_j x .
$$

Thus an earlier column's win persists upwards by contraposition.
This is total monotonicity with leftmost ties. The oracle answers an
entry query in constant time. We count comparisons and word operations
including array indexing, using words large enough for all sizes and
indices. No arithmetic on values is needed.

**Theorem.** For $0\le q_i\le n$ let $Q=\sum_i q_i$. If the sequence
of positive requests in row order is nonincreasing or nondecreasing,
one can deterministically report the best $q_i$ columns of each row,
in arbitrary order, in $O(m+n+Q)$ time and words, including output.
In particular, equal requests $k$ take $O(n+mk)$ for $k\ge1$.
The theorem includes rectangular matrices and arbitrarily many ties.

Remove zero requests in one scan. For the increasing case reverse both
row order and column order, keeping the **original strict keys**. The
contrapositive gives the required implication in the new order. From now
on all column positions refer to the search order and
$q_1\ge\cdots\ge q_m\ge1$. Empty dimensions are immediate.
Call a column excluded at row $i$ if at least $q_i$ distinct columns
beat it in that row. Certificates may use any columns of this call's
input, even ones that later leave a working list.

## 1. Reduce the columns before taking a sample of rows

We retain at most $3Q$ columns containing every answer in $O(n+m)$
time. Skip this phase if $n\le3Q$. Use rows as levels of a stack.
At depth $d$ levels $1,\ldots,d$ are full. A full level $i$ has a
bucket $G_i$ of $2q_i$ columns, a fixed $q_i$-th key in this bucket at
row $i$, and a list $P_i$ with fewer than $q_i$ challengers. A level
above the stack may retain a partially filled bucket. Its challenger
list is empty. Every column in $G_i$ is excluded at all rows $r<i$.
Challengers do **not** have to satisfy this last condition.

Start with all buckets empty. Feed all columns from left to right.

1. If $d>0$ and the new column $c$ beats the threshold at $i=d$, append
   it to $P_i$. Until the list fills this finishes the operation. On
   reaching $q_i$ challengers, discard the worse half of $G_i$, keep the
   better half in its previous order and pop the level. Clear $P_i$ and
   reprocess its former members in arrival order before new input.
2. Otherwise, discard $c$ if $d=m$. If $d<m$, append it to $G_{d+1}$.
   Upon reaching size $2q_{d+1}$ push this level and calculate its
   threshold by deterministic linear selection. This case includes
   insertion into $G_1$ on an empty stack.

**Why the order is valid.** During a single feed at depth $d$, the input
need only be later than all stored columns through level $d$ and the
partial bucket $G_{d+1}$ if present. The call touches no higher bucket,
appends at most one column to $G_{d+1}$ and can finish above depth $d$
only by direct insertion. Prove these statements together by induction on
the entry depth. Direct insertion and a nonfull challenger list are
immediate. If level $d$ pops, its retained $q_d$ columns precede every
challenger. Levels below it have not changed since it was pushed.
Consequently the first challenger is later than the entire prefix through
level $d$. The same is true for each next challenger since only earlier
challengers could have entered that prefix. Before reprocessing challenger
$j\le q_d$, the bucket $G_d$ has size at most $q_d+j-1<2q_d$ by the
induction hypothesis. Thus each such call starts at depth at most $d-1$
and touches no bucket above $d$. In particular there is no comparison
with a potentially later column left in $G_{d+1}$. This proves the
induction. At the outermost level every fresh column is later than all
previous inputs. A last-in first-out work list, pushing a replay batch
in reverse order, implements these calls without machine recursion.

**Why deletions are safe.** In case 2 with $d>0$, the earlier best $q_d$
members of $G_d$ beat $c$ at row $d$. The column is excluded at $d$.
In any earlier row just **one** of these guards suffices. It beats $c$
there by upward persistence, and is itself excluded there by the bucket
invariant. Transitivity gives the full, possibly larger, earlier quota
of witnesses. This proves the invariant for insertion at $d+1$, or
justifies final deletion at $d=m$. In case 1 every challenger lies to
the right of every bucket member. Each beats the discarded half at $i$
and hence at every later row. The $q_i$ challengers cover every later
demand by nonincrease. The discarded columns were already excluded at
earlier rows. Retain all bucket and pending columns, using a mark array
and an ordered scan. There are at most $3Q$ such columns.

**Time.** Each replay of $q_i$ items permanently deletes $q_i$ distinct
input columns. Thus at most $2n$ feed operations occur, including nested
calls. Each new threshold calculation costs $O(q_i)$ and requires at
least $q_i$ insertions since the previous pop or initialization.
Compactions cost $O(q_i)$ per pop. This accounts for the stack in linear
time. Neither sorting nor a priority queue is used.

## 2. Sample block ends, then scan a shrinking prefix

Let $w\le3Q$ be the retained width. All further comparisons in this
call use these columns. Process the first four rows (or fewer) directly
by linear selection. Split the remaining rows into consecutive blocks
of four, handling any final incomplete block directly. Direct work
is at most seven full scans. For each full block starting at $s$, let
$t=q_s$ and ask its last row $j=s+3$ for the best $\min(w,2t)$
columns. Solve **all** these anchor requests together by one recursive
call. They are nonincreasing. Their sum $Q'$ satisfies

$$
Q'\le \sum_s 2q_s \le \tfrac12 Q,
$$

since the four immediately preceding rows each request at least $q_s$,
and the charged groups are disjoint. This pays even for a very large
first request. The recursion uses the original oracle and row and column
labels, with no nested indirections.

Traverse the full blocks in increasing order, keeping a singly linked
list of live columns, initially all $w$ columns in order. A removed
column is excluded in every subsequent block. Write $B$ for the answer
at this block's anchor row. If $B$ is all columns, scan it for the four
rows without deleting anything. Otherwise $|B|=2t$. Mark $B$ and take
$p$, its $t$-th member **by column position**, by linear selection.

* Every $c>p$ outside $B$ loses at the anchor to $t$ earlier columns in
  $B$. These wins persist upwards, thus exclude $c$ throughout this
  block.
* Every $c<p$ outside $B$ loses there to the $t$ columns of $B$ after
  $p$. They continue to beat $c$ below this block. Hence it can be
  deleted after being considered for the present block.

Scan the live list from its head up to but excluding $p$. Unlink every
unmarked position in that prefix and collect it in $E$. Select for the
four rows independently from $B\cup E$, then clear the marks. A previous
deletion can never remove a required answer. The supplied $B$ may
contain previously unlinked positions because the anchor request was
inflated. Using all of $B$ remains safe. Pivot positions need not be
monotone and no predecessor search is performed.

Each unmarked visit deletes one column forever in this call. Each
marked visit is charged to one element of this block's $B$. Building
the lists, selecting pivots, setting and clearing marks and selecting
the four answers together take $O(w+Q')$ plus the row count. Reuse one
global mark array with original labels, clearing only touched slots.
The [implementation](quotas.py) uses median of medians for selection.
The [Lean checks](QuotaCut.lean) cover the two directions of the cut,
propagation of a single guard's earlier exclusion and later witnesses.
They do not verify the stack, algorithm, cost or oracle construction.

## 3. Total cost and scope

At the top level pay $O(m+n+Q)$. At each subsequent level the input
width is at most three times the **previous** level's request sum.
Positive row counts are bounded by request sums, which halve. The
geometric series bounds total time and all allocated words by
$O(m+n+Q)$. The $Q$ output indices alone and finding a single minimum
in an arbitrary common row show why the two main terms are natural.
Sorted output would allow sorting a single arbitrary row.

[Chan, Theorem 5.2](ROUND4_PRIOR.md) applies to arbitrary requests in
expected $O((n+Q)\log^* n)$ time after removing empty rows. The equal
quota comparison must also include Kravets–Park's deterministic
$O(k(m+n))$ and the alternate expected bounds in Chan's remarks. Our
equal-quota improvement over that deterministic formula concerns wide
matrices with growing $k$. The present result neither resolves Chan's
question for all requests nor implies that no later work covers this
subclass. The proof does not use the old integer MinConv conjecture.

### Arbitrary requests and explicit exclusions

For active rows with $h_i$ forbidden entries and $k_i$ requested legal
entries clipped to what is available, use $q_i=k_i+h_i$. Inactive rows
need no request. Filter the reported sets and linearly select the best
$k_i$ survivors. This costs $O(m+n+H+K)$ when these augmented requests
are monotone, where $H=\sum h_i$ and $K=\sum k_i$. This is a sufficient
condition, not a characterization. For unrestricted masks with one
requested minimum the [previous algorithm](MASKED.md) remains linear.

More generally, after removing empty rows, define
$F=\sum_i\max_{j\ge i}q_j$ and $G=\sum_i\max_{j\le i}q_j$.
The two envelopes give monotone requests covering the desired ones.
Another option is to partition by the next power of two, capped at $n$,
preserving row order in each group. For $g$ nonempty groups their total
request is less than $2Q$ for $Q>0$. Choose the least expensive estimate
in linear time. The implemented bound is

$$
O\big(m+n+H+K+\min\{F,G,gn+Q\}\big).
$$

A constant number of supplied monotone subsequences works too, by
applying the theorem separately. A single increasing jump can break a
pop certificate in the unmodified forward stack. See [counterexample
and limits of grouping](FAILED.md). No general linear result follows.

### Application to convolution witnesses

Given an arbitrary nonempty array $a$ of length $n$ and a discrete convex
array $b$ of length $l$, report for each $t$ the best $k_t$ distinct
indices $i$ with $0\le t-i<l$, ordered for selection by
$(a_i+b_{t-i},i)$, with arbitrary output order. Clip each demand to
the number of legal indices. For monotone original demands the answer
takes deterministic $O(n+l+\sum_t k_t)$ time and space.

Indeed, extend $b$ linearly on the two sides with slopes $-D,D$, where
$D=4\max(\lVert a\rVert_\infty,\lVert b\rVert_\infty)+1$. This preserves
convexity. Every invalid pair costs more than every valid pair. For
$i<j$, the difference $b_{t-i}-b_{t-j}$ is nondecreasing in $t$ by
convexity, so the completed matrix has the required implication. Use
constant-time exact arithmetic on these extended values. The number of
valid indices is $\min(n,l,t+1,n+l-1-t)$. Its upper level sets are
intervals, and so are those of a monotone demand. Clipping intersects
the intervals. The result is unimodal, so two monotone runs suffice.
[The executable](witnesses.py) also works for arbitrary demands, paying
a width term per run. This application concerns witnesses with one
convex operand. It gives no improvement to the two-edited-input bound.
