# Linear expected time for threshold reporting in totally monotone matrices

Research draft · 17 December 2026 · [Implementation](threshold.py) · [Tests](check_guards.py) · [Earlier selection reduction](SAMPLES.md)

**Status.** A paper argument with two internal checks. Literature priority
and external review remain open. All results below concern complete
matrices. The reporting algorithm uses ordinary SMAWK as its only
nontrivial search primitive.

## 1. Problem and claims

An $m\times n$ matrix has an ordered set of rows and an ordered set of
columns. Each row $r$ has a strict total order $\prec_r$ on the columns.
Assume **total monotonicity** in the following orientation.

$$
r<s,\quad a<b,\quad b\prec_r a \quad\Longrightarrow\quad b\prec_s a.
$$

A predicate marks a prefix of each row in its **key order**, of unknown
length, possibly empty. A marked entry is called a hit. A row threshold
$A[r,c]\le t_r$ is the main example. Each within-row comparison and
each predicate query takes constant time. Count word operations on
indices, output writes and uniform random choices of a word-sized index
in the usual randomized RAM model. IDs refer to the original input.
Only their order matters. Row and column subsequences preserve the promise.

For raw values satisfying the strict right-win implication use
$(A[r,c],c)$. For the weak implication with $\ge$ in
[Chan, p. 1465](https://par.nsf.gov/servlets/purl/10300143#page=1)
use $(A[r,c],-c)$. Both are strict orders satisfying the display.
When ties occur these two input conventions need not agree.

**Theorem 1.** All $K$ hits can be reported in Las Vegas expected time
$O(m+n+K)$. The implementation uses expected $O(m+n+K)$ words.
It suffices to compare entries in one row and test hits. There is no
assumption on column comparisons or on the transpose.

**Corollary 2.** For arbitrary row requests $q_r$, the first $q_r$
columns of each row can be listed in arbitrary order in Las Vegas
expected time $O(m+n+Q)$ where $Q=\sum_r q_r$ after clipping.

**Corollary 3.** Given also constant-time comparisons between rows
under a strict global order extending every row order, the first $k$ entries
of the whole matrix can be listed in arbitrary order in Las Vegas
expected time $O(m+n+k)$.

The improvement over the displayed upper bounds in [Chan, SODA 2021,
§§4–5](https://doi.org/10.1137/1.9781611976465.88) concerns complete
totally monotone matrices. Chan already gives linear expected time for
threshold reporting with additional symmetry, including Monge matrices.
His Theorem 4.1 asks in the following remarks whether one can further
reduce the iterated logarithm. Section 8 gives the comparisons.

## 2. Two deterministic observations

Run [SMAWK](https://doi.org/10.1007/BF01840359) on any nonempty
ordered rectangle in time linear in its dimensions. The winner of a
row means its best column in this rectangle. Winners are nondecreasing
in column position as the row index increases. Indeed a later column
beating an earlier one cannot lose to it in a later row.

**Reporting a winning layer.** Let $W$ be the distinct winners in
column order. In row $r$ the keys along $W$ strictly decrease up to its
winner and strictly increase thereafter. For adjacent winners $a<b$ on
or to the left of the minimum, $b$ wins in some row no later than $r$,
so it beats $a$ at $r$. On or to the right, $a$ wins in some row no
earlier than $r$, and its win over $b$ persists upwards by contraposition.
Thus in each row we can list the hits on $W$ by starting at its winner
and walking in both directions to the first miss. If its winner misses,
the row has no hits in the rectangle. This is the classical winning
layer observation, also used in [the earlier masking argument](MASKED.md).

**Testing insertion into a sample.** Let $G$ be any nonempty guard
set of columns, $R$ an ordered set of active rows, and $x$ a column
outside $G$. Write $w(r)$ for the winner on $G$. Partition $R$ into the
prefix with $w(r)<x$ and the suffix with $w(r)>x$. In the prefix take
its last row $i$, in the suffix its first row $j$, omitting any empty side.

* If $w(i)\prec_i x$, then $w(i)$ beats $x$ throughout the prefix.
  Every prefix hit of $x$ is a hit of this **one** guard $w(i)$.
* If $w(j)\prec_j x$, then $w(j)$ beats $x$ throughout the suffix.
  Every suffix hit of $x$ is a hit of $w(j)$.

These implications use upward persistence of the earlier column and
downward persistence of the later one, respectively. When both
available checks pass, enumerating the two guard hit lists on their
respective sides suffices to report all hits of $x$. Otherwise $x$
itself would win in a tested row on insertion into $G$. This is an
equivalence. When $G$ is empty and $R$ nonempty, every inserted column
wins. All cuts for a sorted list of outside columns can be found by
one simultaneous scan of that list and the winners. No intersections
of continuous curves are required.

## 3. Algorithm

At a node let $u,v$ denote its input sizes. Skip empty inputs. For
$v=1$ test the column directly. Otherwise run SMAWK once and drop
every row whose winner misses. These rows have no output in the node.
If none remain, return. Write $P$ for the remaining rows and $C$ for
the $v$ columns.

Draw a uniform subset $B$ of $b=\lfloor v/2\rfloor$ columns. Recursively
report on **all** of $P\times B$, using fresh random choices. This is
the only recursive call. For every sample column $c$ we now have the
complete list $L_c$ of its hit rows and exact degree $e_c=|L_c|$.

Start with active rows $R=P$ and pending columns $D=C\setminus B$.
While both are nonempty use stages $t=1,2,4,\ldots$.

1. **Form guards.** Take $G_t=\{c\in B:e_c\le t\}$, including zero
   degree columns. Compute its winners on $R$. Section 4 explains
   how to avoid a full sample scan at every stage.
2. **Filter.** For each pending column $x$ run the insertion test
   of Section 2. If $x$ cannot win, use the two guard lists to emit
   its hits and remove $x$ from $D$. Test the predicate on candidate
   rows, using the appropriate side of the cut in each list. The two
   sides are disjoint. If $G_t$ is empty retain all pending columns.
3. **Peel.** Perform up to $t$ winning-layer steps on $R\times D$,
   stopping when either set is empty. Each step reports all hits of
   the current winning columns, removes these columns from $D$ and
   drops every row whose winner missed.

Each step uses the current ordered subsets. The filter tests against
$G_t$ alone, so results for distinct pending columns do not interfere.

**Correctness invariant.** All columns removed so far have been
reported exactly, and every retired row has no hits among the pending
columns. Recursion establishes the invariant for the sample by induction
on width. The insertion test proves it for filtering. A retired row
between the two cut rows needs no test. In fact, implementations can
test retired rows on either outer side harmlessly, since they cannot
hit the pending column. The winning-layer observation proves the
invariant for peeling. Every nonempty peeling step removes at least
one column. This also gives termination and correctness for every
possible sequence of draws.

## 4. Implementing the stages

Store lists by original column, appending each output pair once.
A recursive child writes the lists of its own columns directly, without
copying output back up the chain. Bucket the sample columns by the
least stage $t$ with $e_c\le t$, in a single pass in column order.
Bucket index $\operatorname{bitlength}(\max(1,e_c)-1)$ corresponds to
stage two to that power, with bit length zero for zero. A lookup table
through $|P|$ suffices. The last possible nonempty bucket corresponds
to stage $2^{\lceil\log_2 |P|\rceil}$, which may exceed $|P|$.

At stage one compute winners on the first bucket. At every later stage
merge the **previous distinct winners** with the next bucket in column
order. This gives exactly the same winners as using all of $G_t$.
For any currently active row, its best previous guard was a previous
winner and is still available. The active rows only shrink, the eligible
sample grows, and sample degrees are never recomputed on a smaller set.
Thus the total width processed for guards is at most $b$ plus the sum
of the stage row counts. A two-pointer merge suffices even if empty
buckets occur.

For peeling, SMAWK supplies the row minima in order. Compress equal
consecutive winners into runs, store the run index for each active row,
and delete the distinct winning columns by a linear merge. At a layer
of width $w$ on $r$ active rows reporting $z$ hits, the work is
$O(w+r+z)$. This includes unsuccessful predicate tests at the ends of
the walks. Use arrays of original IDs throughout. An input cell access
does not traverse a stack of index maps.

## 5. Analysis without conditioning on the active rows

Fix the input of one node **before** drawing its sample. In the whole
node let $d_r$ and $e_x$ be the row and column hit counts and $K_0$
their common sum. Only sample column counts need to be known to the
algorithm. For each dyadic $t$ define the deterministic set

$$
H_t=\{r\in P:d_r\ge\max(1,t-1)\}.
$$

Let $V_t$ count pending columns just before filtering and $U_t$ just
after filtering, before peeling. Use zero counts for stages never
reached. Every row active at stage $t$ belongs to $H_t$. Indeed, to
reach this stage it survived $1+2+\cdots+t/2=t-1$ previous peeling
steps, each contributing a hit in a different column. It also passed
the initial minima test. In particular

$$
\sum_t t|H_t|
\le\sum_{r\in P}(2d_r+1)\le3K_0,
$$

since the powers of two up through $d_r+1$ sum to at most $2d_r+1$.

**Counting lemma.** The expected number of columns counted by $U_t$
with $e_x\le t$ is at most $|H_t|$.

*Proof.* Count pairs $(B,x)$ with $|B|=b$, $x\notin B$ and $x$ such
a survivor. Then $x$ is a winner in at least one row of $H_t$ among
the degree-at-most-$t$ columns of $B\cup\{x\}$. This follows from
the failed domination test on some active row. It also holds when
there were no eligible sampled guards. Fix an augmented set $Z$ of
size $b+1$. The light columns in $Z$ and the rows in $H_t$ are fixed
independently of which $x$ was removed to form $B$. At most $|H_t|$
distinct choices of $x$ can win, and each determines $B$ uniquely.
Dividing by the number of equally likely samples gives

$$
\frac{\binom{v}{b+1}}{\binom{v}{b}}|H_t|
= \frac{v-b}{b+1}|H_t|\le |H_t| .
$$

This counts all draws at once. Applying the same argument conditional
on the actual active rows would require a justification we do not use.
Random choices made to solve the sample recursively cannot affect its
exact hit sets. The counting event can always be enlarged to the
winner event on the fixed row superset. $\square$

For the remaining survivors, any one column $x$ is heavy only at
$t<e_x$, whose sum is less than $2e_x$ when $e_x>0$. Hence

$$
\mathbb E\sum_t tU_t\le 3K_0+2K_0=5K_0 .
$$

**Paying for the input to the filter.** The cost of reading guard lists
is incurred for columns removed by the filter, as well as for its setup.
Use $V_1\le v$ and $V_{2t}\le U_t$ to get the pointwise bound

$$
\sum_t tV_t\le v+2\sum_t tU_t.
$$

Each pending column needs at most two lists of size at most $t$.
The cuts, comparisons, list reads and remaining-column scans thus
cost expected $O(v+K_0)$, plus the guards and row scans paid for in
Section 4 and by the sum over $H_t$. The total of all peel widths
is at most $\sum_t tU_t$. Each row visit in a peel either outputs at
least one new hit or retires the row. Summed over all layers, these
visits are at most $K_0+|P|$. Including the first SMAWK and subset
formation, all work at this node outside its child costs expected
$O(u+v+K_0)$.

## 6. Summing the single chain

The widths sum to at most $2n$ deterministically. Conditional on a
node's fixed input, the expected child output is $bK_0/v\le K_0/2$,
since dropping rows removed no hits. Missing nodes have zero cost.
Thus the expected sum of output counts over all nodes is at most $2K$.
The child gets at most $K_0$ rows, so the expected sum of input row
counts is at most $m+2K$. Iterated expectation now proves Theorem 1.
The initial row filter matters even when every predicate is false.

The implementation uses no more words than its total work. Saving
an explicit row list at every depth can use $m\log n$ words on an
unlucky path, even when a single shared column gives all $m$ hits.
For a worst-case $O(m+n+K)$ space variant, store the row order once
as a doubly linked list. Before descending, log the IDs and current
neighbors of just the rows deleted by the initial filter. Restore them
in reverse on returning from **this** node, after finishing its stages.
Early returns must likewise undo local deletions, or avoid committing
them. Each row has at most one live deletion record. Free the temporary
row arrays before descent, rematerialize rows by traversal on ascent
and allocate the stage arrays only after the child has finished.
Stage retirements use temporary arrays, leaving the shared list
intact. Total saved column widths are at most $2n$. The current [Python version](threshold.py)
saves discarded row IDs in order and merges on return, with the same
worst-case space. See [the manuscript](paper/README.md) for this
variant and the bounded selection algorithms superseding the uncapped
reductions in Section 7.

**A bad draw.** Let $m=1$, $n=2b$, with increasing keys and exactly
the first $b$ hits. If the sample consists of the last $b$ columns,
all pending columns beat the guards at every stage. Each peel extracts
just one winner, for a sum of widths $b(b+1)/2$. This event has
probability $1/\binom{2b}{b}$. A fixed half of the columns can be
made equally bad by assigning that half the worst keys. This rules
out a deterministic worst-case interpretation of the proof.

## 7. Selection consequences

**Row requests.** Apply [the two-sample reduction, §§2–4](SAMPLES.md)
with $f=g=1$. For clarity, remove zero requests and use SMAWK for
ones. Set $k_r=\lceil q_r/2\rceil$ for the rest, reading a row directly
if $k_r>\lfloor v/4\rfloor$. Recurse on one uniform quarter of the
columns for $k_r$, then use Theorem 1 on the **parent** with the sample
prefix maximum as pivot. Only rows with a report shorter than $q_r$
need another recursive query on a disjoint second quarter and another
parent report. Both prefixes cannot fit among the first $q_r-1$ ranks.

The total child width is at most $v/2$. A retry requires at least $k_r$
first-sample columns among $q_r-1$ ranks. The expected child demand
is therefore at most $k_r+(q_r-1)/4\le5q_r/6$. Each of the two
sample pivots has unconditional expected rank at most $4k_r$.
Charge both, even on outcomes where the second is unused. The two
geometric sums give Corollary 2. Use fresh internal draws for each
threshold report. This composition has no dependency on a geometric
range-searching theorem. In [samples.py](samples.py) choose
`guarded=True` for complete matrices.

**Global selection.** Use the general sampling approach of
[Chan, §5.1](https://par.nsf.gov/servlets/purl/10300143#page=12).
Here is a version with replacement and no timeout. For scalar inputs,
break ties globally by row ID and the chosen oriented column ID. Clip $k$ and handle zero
directly. Retain the $u=\min(m,k)$ rows with best row minima, using
SMAWK and linear selection. Every omitted row is excluded by $k$ better
entries. Keep the retained rows in original order. If $M=un\le2k$,
read the retained matrix and select the best $k$ in linear time.
Otherwise draw $n$ independent
uniform cells with replacement, and let the pivot be the
$s=\lceil2k/u\rceil$-th sampled key, $s\le n$. Find it by linear selection counting
multiplicity. Report through this pivot by Theorem 1, counting each
cell once. If fewer than $k$ items are returned, try again
with fresh randomness. Otherwise select the best $k$ from the report.

With one-based ranks the failure probability is at most
$n(k-1)/(Ms)<1/2$ by Markov's inequality. The expected report length
is at most $Ms/(n+1)+1\le3k+1$. Indeed a uniform rank has the law
of $\lceil M X\rceil$ for $X$ uniform on $(0,1)$. Sorting commutes with
this monotone map. The $n+1$ spacings of the sorted independent uniforms
have equal means by symmetry of their constant density on the simplex.
No reals are sampled by the implementation. Thus each trial costs
expected $O(n+k)$, and the probability of reaching trial $j$ is at most
$2^{1-j}$ independently of its fresh draws. This proves Corollary 3.
See [global_selection.py](global_selection.py).

**Exclusions.** If a complete oracle can also evaluate $H$ explicitly
forbidden cells, increase each clipped legal row demand by its number
of exclusions. Select that prefix, remove exclusions and select once
more within the remaining candidates. This costs expected
$O(m+n+H+Q)$ including the mark lists. With only one legal minimum
per row the earlier [deterministic result](MASKED.md) already suffices.
No claim about inaccessible holes follows.

## 8. What needs external review

* [Chan, §2, pp. 1469–1470](https://par.nsf.gov/servlets/purl/10300143#page=5)
  already uses sampled lower envelopes, conflict lists, sweeps and
  two-sided expansion. The linear theorem there assumes that both
  the matrix and its transpose are totally monotone. His §3 covers
  staircase Monge matrices. Our guard proof uses neither transposition
  nor Monge differences.
* [Sections 4.1–4.2](https://par.nsf.gov/servlets/purl/10300143#page=9)
  use multiscale random samples, lifting to lower envelopes, slope
  intervals, and expansion along chains. The displayed general bound
  in [Theorem 4.1](https://par.nsf.gov/servlets/purl/10300143#page=11)
  is expected $O(m+n+K\log^*n)$, or $O(m+n\log^{(c)}n+K)$ for any
  fixed positive integer $c$. Theorem 5.1 transfers the first bound
  to global selection. Theorem 5.2 gives $O((n+Q)\log^*n)$ on positive
  row requests. For $m=s$, $n=K=Q=s^2$ and $q_r=s$, these general estimates
  exceed linear by a diverging factor. This compares formulas only.
* The candidate contribution to check is one recursively solved half
  sample, an increasing sequence of degree-bounded guard sets from
  its exact outputs, and charging survivors by insertion into a
  fixed row superset after peeling. The use of SMAWK, winning layers,
  random sampling, backwards analysis, threshold pivots and retrying
  are all established ideas. See [the search log](ROUND7_PRIOR.md).
  An independent priority check is still needed.

[Tests](check_guards.py) instrument the insertion equivalence and
stage estimates. The [benchmarks](bench_guards.py) count oracle reads.
The implementation simulates uniform draws with seeded Python shuffles.
The theorem uses ideal uniform choices. Neither a finite test nor
the local Lean check of the two comparisons proves the expected bound.
