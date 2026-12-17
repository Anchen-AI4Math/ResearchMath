# Reporting nonmonotone row quotas by the Strahler number

17 December 2026 · internal proof, priority unresolved

[Algorithm](frontier.py) · [Differential tests](check_frontier.py) ·
[Monotone subroutine](QUOTAS.md) · [Literature](ROUND5_PRIOR.md) ·
[Limits and examples](FRONTIER_LIMITS.md)

## Model and result

The input is a complete $m\times n$ matrix, accessible in constant time.
Break ties within a row by original column index. Write $x\prec_i y$
if column $x$ beats column $y$ on that strict order in row $i$.
For $i\le j$ and $x<y$ assume
$y\prec_i x\Rightarrow y\prec_j x$. Hence a win by the earlier
column in row $j$ persists in row $i$ as well. This is leftmost total
monotonicity. The promise holds on every ordered submatrix.

For each row return the best $q_i$ column IDs in any order, with
$0\le q_i\le n$. Put $Q=\sum_i q_i$. Discard zero requests, preserving
row order. Round each remaining $q_i$ up to a power of two $p_i$
without capping $p_i$ at $n$. The rounded mass $P=\sum_i p_i$ is at
most $2Q$. Define the **maximum Cartesian tree** of these rounded
requests recursively. Its root is the leftmost largest request, with
the earlier and later intervals forming the left and right subtrees.
Define its Strahler number $S$ by the following rule.

* The empty tree has order zero.
* For two different child orders take their maximum.
* For two equal child orders take that order plus one.

**Theorem.** If there is a positive request, deterministic time is
$O(m+nS+Q)$ and space is $O(m+n+Q)$ words. With no positive requests
one scan of the demands suffices. Equivalently the time bound for all
cases is $O(m+nL+Q)$ where $L$ is the actual number of layers below,
$L\le S$. We count comparisons and word-RAM operations, including bit
operations and array indexing, with words accommodating sizes, indices
and counts. This is an algorithm for arbitrary demands. Only bounded
$L$ or a sufficiently large output gives a linear guarantee here.

For explicit holes with $h_i$ forbidden positions in row $i$, clip a
request $k_i$ to the number of legal entries. Skip rows with zero
clipped demand. On the remaining rows set $q_i=k_i+h_i$, run the theorem
on the full background values, mark and filter exclusions, and retain
the best $k_i$ survivors by deterministic linear selection. The time
becomes $O(m+H+K+nL)$ where $H=\sum h_i$ and $K=\sum k_i$.
Here $L$ uses the **augmented** requests. A flat list of distinct holes
suffices. The original values at holes must remain queryable.

## 1. Schedule the rows without reading the matrix

A job is a subtree, equivalently a consecutive gap of unprocessed rows.
Initially there is one job on all active rows. In one layer execute all
current jobs, keeping new jobs for the next layer.

In a job follow the root-to-leaf path choosing the child of higher order,
preferring the right child on ties. Call this the main path. At each
node, also take every node in the other child subtree whose rounded
request equals that of the node. All rows taken in this way, including
the path, are **anchors**. With leftmost tie breaking the left subtree
is strictly smaller in value, so these extra equal nodes can only be on
a right chain when the path goes left. The untouched subtrees are the
next jobs. In particular the set of processed rows is ancestor-closed.

There are three useful scheduling facts.

1. **Two monotone calls per job.** As the path descends, the rounded
   requests do not increase. When going right, put the current row in
   a first group. These row indices increase. When going left, put the
   current row and its extra equal rows in a second group. In that
   group take the equal rows from right to left, then the current row.
   The next such group lies strictly to the left. In original row order
   the two groups therefore have nonincreasing and nondecreasing
   requests respectively. Assign a leaf to the first group.
2. **Strict progress.** An off-path child has strictly smaller order than
   its parent, even in a tie. The same holds for any subtree inside it
   relative to the parent. Thus $L\le S$. A tree of order $s$ contains
   at least $2^s-1$ nodes by induction. Also the root power of every new
   job is strictly smaller than that of the job spawning it, because
   equal off-path nodes were absorbed. Hence $L$ is at most the number
   of distinct powers present.
3. **Boundary supply.** Every immediate row just outside an unfinished
   subtree, if it exists, is a processed ancestor. The path or equal
   chain at which this subtree split off has strictly larger power,
   and the other ancestors are at least as large. Thus for a job of
   root power $p$ the two immediate boundary rows each have power at
   least $2p$ when present.

Construct the tree in one monotone-stack pass, popping strictly smaller
powers, and compute subtree orders and interval endpoints in reverse
parent-before-child order. Traversing the paths and equal chains assigns
each row once. A final scan of all original row IDs in order puts each
assigned row into its group. This costs $O(m)$, including zero rows,
with no scan of all rows at each layer.

## 2. Supply a job from its neighboring rows

An anchor at row $i$ will report its true first $\min(n,2p_i)$ columns,
including more than its final output when necessary. Suppose all earlier
layers have done this correctly. A job with maximum power $p$ needs at
most $t=2p$ entries per anchor before clipping. Obtain the first
$\min(n,2t)$ columns by value from each existing boundary's saved
answer. This is possible by fact 3. Denote the sets by $A$ on the left
(earlier row) and $B$ on the right (later row). For a missing boundary use
the empty set. If either set is the entire domain, give the job all
columns and charge that width to $2t$. Otherwise:

* Let $a$ be the $t$-th column of $A$ **by column number**, or $-1$
  if $A$ is absent. Let $b$ be the analogous column of $B$, or $n$ if
  absent. Column positions start at zero.
* Give the job all columns of $A\cup B$ and consider the open interval
  $a<c<b$ outside that union. A reversed or empty interval adds nothing.

To see sufficiency, if $c<a$ and $c\notin A$, the $t$ columns of $A$
strictly to the right of $a$ beat $c$ on the earlier boundary and hence
throughout the job. Symmetrically $c>b$ outside $B$ loses to the $t$
members of $B$ at or before $b$, upwards from the later boundary.
The pivots themselves are included in the union. This proves coverage
even when intervals overlap or reverse.

## 3. Only one job needs an interior column in a layer

Process jobs **in nonincreasing order of $t$**, using buckets for powers
of two. Boundary unions are always supplied, including columns previously
claimed by other jobs. Maintain one set of free column positions for
the whole layer, initially all $n$ columns.

For a job without a full boundary, mark its union. In its open interval
visit only free positions. Skip marked positions without removing them.
Give each unmarked visited column $c$ to this job and remove it from the
free set until the next layer.

**Proof of this deletion.** If another job lies earlier, the present
job has an earlier boundary. Its first $t$ members of $A$ by position
are to the left of $c$ and beat $c$ there. They continue to beat it in
every earlier job. If another job lies later, the $t$ members of $B$
after $b$ are to the right of $c$ and beat it throughout that later job.
Distinct jobs in a layer are separated by processed rows. Each job
still waiting has request bound at most $t$. Thus none of its requested
true answers needs $c$. The witnesses are in the original matrix and
need not themselves be sent to the other job.

This proof concerns **only this layer**. It does not justify deleting a
position forever, or removing a union member without a certificate.
[An explicit five-row counterexample](FRONTIER_LIMITS.md) shows why
processing small jobs first can fail.

Put memberships in lists indexed by original column. Scan positions in
increasing order, appending each ID to each recipient's column list.
The resulting submatrices preserve the original column order, including
the tie policy. Run [the monotone algorithm](QUOTAS.md) for each of
the two anchor groups, with the inflated requests. The true requested
prefixes are present, so selection on the restricted columns returns
exactly those prefixes. At the root the interval covers the whole domain.
This completes the induction over layers. Select the final $q_i$
columns from each saved answer.

## 4. Implementation and charging

**Successors without an inverse-Ackermann term.** Use blocks of
$b=\max(1,\lfloor\operatorname{bitlength}(n)/2\rfloor)$ consecutive
positions. A bit mask per block gives the first remaining position
at or after an offset. The lowest set bit can use a table on $2^b$
masks, built once in $O(n)$ time. When a block becomes empty, join it
with adjacent empty runs. Each block points directly to its run's
representative, which stores the last block of that run. Move members
of the smaller run when joining, so each moves at most
$\log_2\lceil n/b\rceil$ times. The total cost of these moves is
$O(\lceil n/b\rceil\log(2+n/b))=O(n)$ per layer. After checking the
current word, skip at most one empty run to reach a nonempty word or
the end. No successor is charged more than constant time. The Python
reference uses bit length on one mask and amortized list appends.
Arrays of linked member lists or geometrically grown arrays suffice in
the word-RAM bound.

**Widths.** Let $P_d$ sum the powers of all anchors first processed in
layer $d$. Each job root is one such anchor. The total size of all
boundary unions in this layer is at most $8P_d$ since each job uses at
most $4t=8p$ columns for its union. A free unmarked visit removes a
column. A marked visit is charged to this job's union. Thus the sum of
candidate widths is at most $n+8P_d$. Counting memberships, distributing
ordered columns, and the at most two calls per job cost $O(n+P_d)$.
Each call uses local consecutive column IDs and translates to original
IDs in constant time. Arrays of length $n$ are initialized once per
layer, never once per gap.

**Boundary access.** Keep separate copies or immutable views for each
side of a processed row. On one side, as long as a neighboring gap
persists, its successive intervals are nested and its power at least
halves. Once the adjacent row is processed this side cannot be needed
again. To select a shorter prefix by value, use deterministic linear
selection on the previously retained list, then replace that side's
list by the shorter one. If the old list is capped at $n$, then the
first request for that side has size at most $n$ and the subsequent
uncapped requests halve. Equivalently the total amount scanned over
all uses of both sides of row $i$ is at most $12p_i$. On each side the first
scan reads at most $2p_i$, and later scans read at most $2p_i,p_i,\ldots$
in order. The position cuts use linear selection as
well. Never rescan an original large prefix for every later layer.

Summing gives $O(m+nL+Q)$, since $\sum_d P_d=P\le2Q$. Only the current
layer's membership and successor arrays are needed at once. Boundary
lists, outputs and the schedule occupy $O(m+Q)$ words besides them.
[Tests](check_frontier.py) compare the inflated answers as well as
the final outputs to direct sorting.

## Interpretation

The method pays for the **structure** of the demand sequence. One
nonincreasing sequence is covered by the previous theorem. A
nondecreasing sequence can use that theorem after simultaneous reversal.
In general $L$ can grow and the repeated width cost of this method
is [genuine even for Monge matrices](FRONTIER_LIMITS.md).
[Chan's expected bound](ROUND4_PRIOR.md) and the prior envelope and
grouping bounds are still available. There is no resolution here of
the arbitrary-quota linear-time problem or claim of literature priority.
