# Row minima with a list of forbidden entries

17 December 2026 · internal mathematical draft · priority open

[Code](arbitrary.py) · [Tests](check_arbitrary.py) · [Comparison](ROUND3_PRIOR.md) · [Run log](PROGRESS.md)

## Theorem

Let $M$ be a complete $R\times u$ matrix over an ordered set, accessible
in constant time even at forbidden positions. Assume **leftmost total
monotonicity**. For $r<s$ and $p<q$,

$$
M(r,q)<M(r,p) \quad\Longrightarrow\quad M(s,q)<M(s,p).
$$

Equivalently, leftmost minimizing indices are nondecreasing in every
ordered submatrix. Compare entries in a row by value, then by original
column index. A list of $H$ distinct pairs forbids arbitrary positions.
Return the leftmost legal minimum column of each row, or an empty marker.

**Claim.** There is a deterministic algorithm taking $O(R+u+H)$ time.
With a stream of forbidden row lists in column order it needs $O(R+u)$
auxiliary words, including the output. Each list can have arbitrary
internal order and is read once. For a flat, unordered, read-only list
one can first bucket by column in $O(R+u+H)$ time and storage.

The model counts comparisons, entry queries and word operations on indices,
including array access. A table for integer bit length suffices for all
degree levels. No online query guarantee is claimed. Missing entries that
cannot be evaluated are outside the promise. In particular there is no
assumption that setting forbidden entries to infinity preserves monotonicity.

## A shared observation

Use [SMAWK](https://doi.org/10.1145/10515.10546) on the unmasked values of
any ordered row and column subsets. Call the distinct columns selected
by its answers the winners, in column order. For a row $r$ with winner $w$,
consider a winner $q<w$. It was selected in some earlier row, where it
strictly beat every column $p<q$. The displayed implication carries all
these strict wins to $r$. For $q>w$, a later row selected $q$ over every
column $p>q$, with ties allowed. The contrapositive carries these weak
wins back to $r$.

Consequently a legal winner on either side blocks every farther column
on that side from being the answer. This applies also to intervening
columns that never win. It uses no numerical differences. The winning
layer and its bitonic order are classical, see [Park, §3.1.1](https://hdl.handle.net/1721.1/27984).
We use two different ways of paying for search past a forbidden winner.

## Two rectangular subroutines

Consider a rectangle with $r$ rows, $w$ columns and $h$ forbidden pairs
internal to it. Its rows and columns need only be ordered subsets. Skip
empty sides. All answers found by any subroutine relax a common best
pair of value and original index per row.

### 1. Bounded row degree $d$

Run SMAWK. Remove the entire winning layer from the remaining columns.
For each row with a legal winner, relax that answer and retire the row.
For any other row, inspect the nearest legal member of the layer on each
side, if one exists, relax both candidates and retain the row for the
next pass. The observation proves that these candidates suffice for
the removed layer. A retired row has already compared the best available
answer in all remaining columns with its earlier candidates. Exhaustion
without a candidate gives the empty marker.

Every continuation spends a new forbidden pair of that row. Hence there
are at most $d+1$ passes, with at most $r+h$ row participations in all.
Obtain each layer and the rank of each winning column from the ordered
SMAWK answers in one pass. For each extracted column, read its own list
of exclusions once and append the column to the lists of currently
participating rows it forbids. A reusable rank array identifies those
rows. For the two searches, mark and unmark just the current row's
extracted exclusions. Each step past an illegal candidate visits a
distinct hole in that layer, apart from a possible second visit to the
center. Do not scan a row's entire original mask at every depth.

This gives $O(r+h+(d+1)w)$ time. It is the peeling stage of classical
selection with early retirement, without a selection data structure.

### 2. Bounded column degree $e$

Run SMAWK once. Sweep from left to right. At each winning column, add
all rows that selected it to a list of live rows. At **every** column,
compare its value in every live row for which it is legal. At a winning
column remove every live row in which that column is legal. At other
columns remove none. Repeat from right to left with an initially empty
list. For each column mark and clear its listed forbidden rows in a
reusable array.

Each row inspects its own winner and all columns on either side up to
the first legal winner or the boundary. The shared observation proves
correctness. Immediately after a winning column, every survivor must
forbid that column. Thus at most $e$ rows walk through any gap in one
direction, even if an individual row forbids almost all columns. Each
row joins once per sweep. The total is $O(r+h+(e+1)w)$ time.

## Combining the bounds

For now store all masks by column. Assign a row or column of degree $f$
to level $\ell(f)=\lfloor\log_2\max(1,f)\rfloor$. Write $A_i,B_j$ for
the corresponding row and column sets and $r_i,c_j$ for their sizes.
The levels are fixed before processing subrectangles.

* For each $i$ run the row procedure on
  $A_i\times\bigcup_{j\ge i}B_j$. The row degree is below $2^{i+1}$.
* For each $j$ run the column procedure on
  $\big(\bigcup_{i>j}A_i\big)\times B_j$. The column degree is below
  $2^{j+1}$.

These rectangles partition the cells. In particular the sum of their
internal hole counts is exactly $H$. The column costs sum to at most
a constant times

$$
\sum_i 2^i\sum_{j\ge i}c_j+\sum_j 2^j c_j
\ \le\ 3\sum_j 2^j c_j\ \le\ 3(u+H).
$$

The row costs outside the holes are bounded by
$\sum_i (1+i)r_i\le R+H$. To realize this construction, scan rows once
in order. Append a row of level $i$ to its own row task and all column
tasks below $i$. Scan columns once in order, appending a column of level
$j$ to its own column task and all row tasks up to $j$. Each append
creates an empty local mask for that column occurrence. On this same
column scan send each hole to the most recent mask of its unique task
using the two levels. In particular we never rescan a high-degree column's
entire list for each row level. Reuse the rank and mark arrays across
tasks, resetting only touched entries. The same sums pay for building
and storing the ordered lists. This proves linear time and space in
$R+u+H$.

### Working space for column streams

Let $D=R+u$. Greedily pack consecutive whole columns into batches of at
most $D$ holes each. Buffer the first column that would exceed this
budget to start the next batch. Each column contains at most $R$ holes.
Adjacent batches together contain more than $D$ holes. For $D>0$ the
number $b$ of nonempty batches satisfies $bD\le D+2H$. Compute
degrees anew within each batch and merge answers into the same $R$
slots. The overhead for revisiting rows is $O(bR)=O(D+H)$. Total storage
is $O(D)$, including the buffer. Zero dimensions are immediate.

## Alternative row procedure and independent checks

In the optional gap version, after removing a layer recurse only in the
open gaps between consecutive winners, including the two outer gaps.
Send a row to the gaps crossed before the stopping winner on each side.
It crosses a gap only after a forbidden winner. Each parent hole in an
extracted column therefore pays for at most two child row occurrences.
Children have disjoint columns, so that column never reappears. Total
row visits are at most $r+2h$. Every path consumes a new hole of each
continuing row at each step. The total column width at any depth is at
most $w$, and the depth is at most $d+1$. This proves the same bound.
The implementation uses an explicit stack and shared column intervals.

For $d\ge2$ take a $d^2$ by $d^2$ matrix $M(r,c)=c$ with a forbidden
upper-left $d$ by $d$ square. There are $H=d^2$ holes. The global row
procedure alone peels one column on every pass for the first $d$ passes.
The global column procedure alone keeps $d$ rows alive throughout the
long right gap. Either specific procedure alone performs $\Theta(d^3)$
column work or row visits there. The combined bound is $O(d^2)$.
The [test](check_arbitrary.py) also checks the charging inequalities
directly. Probe counts are finite regression data. The analysis establishes the bound.

## Consequences and limits

1. One may replace all listed values by arbitrary new values instead of
   deleting them. Relax each replacement on arrival and take the better
   of those candidates and the answer on unchanged entries. The same
   bounds hold. The oracle must still give the original values.
2. In the [edit convolution](PRODUCT.md) mixed term, $u$ shifts and $v$
   opposite holes give exactly $uv$ cells, generated in column order.
   The theorem yields the previous $O(N+ab)$ time and $O(N)$ space with
   a different search. The previous degree bound alone can already be
   obtained from [fixed-rank selection](ROUND3_PRIOR.md).
3. In the explicit unsorted column-list model the linear dependence on
   $H$ is needed in the worst case. For even $R$ let every column forbid
   the first $R/2$ rows, in arbitrary order. Changing any single list
   entry to the last row opens a formerly empty row. A deterministic
   algorithm must read all $Ru/2$ entries on this instance. The output
   itself costs $\Omega(R)$ and an arbitrary common row with no holes
   requires $\Omega(u)$ probes. This is an input-model observation,
   independent of the cost of representing masks implicitly.
4. The result does not report arbitrary per-row quotas, build an online
   data structure, or solve general partial matrix search. [Prior art and
   unresolved overlap](ROUND3_PRIOR.md) remain part of the decision.
