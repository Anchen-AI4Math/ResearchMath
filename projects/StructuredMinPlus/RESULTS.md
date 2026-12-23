# Exact min-plus convolution with point edits

**Journal study, 23–24 December 2026.** [Manuscript](paper/journal/README.md)
· [Evidence](ROUND10.md) · [Scope of verification](REPRODUCE.md).
For the complete one-direction matrix model, the proposed procedures for
unknown row prefixes, arbitrary row quotas and the global first entries
take expected $O(m+n+D)$ time, worst-case $O(m+n)$ working words and
worst-case $O(\log(2n))$ random bits. Here $D$ counts output pairs.
The [separate checker](verify_answers.py) for complete inputs reads
a proposed row-ordered stream of $D'$ pairs once. Its deterministic
worst-case bounds are $O(m+n+D')$ time and $O(n)$ words, including on
false claims. The restriction is on the order of the proposed pairs.
It still assumes random access to a matrix satisfying the promises.
For arbitrary interval columns the proposed bounds are
$O_\epsilon(n+m^{1+\epsilon}+D)$ or
$O(m+n\alpha(N)\log\log(4N)+D)$ for $N=\min(m,n)$, also in linear
workspace. The latter charges the additional factor only to nonempty
proper domains. The lower bounds on sampling concern a specified
procedure. Draft mathematical arguments with partial Lean checks.
No independent certification, external submission or priority claim.

**Ninth review, 17 December.** [Revised manuscript](paper/README.md)
and [new algorithms](short_seed.py). In the word model of Appendix A
the same expected time and worst-case space bounds hold using
$O(\log(2n))$ worst-case random bits for reporting, $O(\log(2n))$
expected bits for row quotas and $O(\log(2mn))$ expected bits for
global selection. Appendix F characterizes a class of interval masks
and rules out two restricted sampling shortcuts. L2, priority open.
The new appendices require independent end-to-end review.

**Eighth review, 17 December.** [Nine-page internal manuscript](paper/README.md).
Theorem 1 reports all $K$ hits in a complete totally monotone matrix in
expected $O(m+n+K)$ time with $O(m+n+K)$ worst-case words. Section 9
gives the matching oracle lower bound when the hit count is unknown.
Sections 7–8 cap the intermediate lists, giving the same worst-case
space guarantee in dimensions plus the requested output for both
selection problems. See [the failure cases](FAILED.md) and [prior
work](ROUND8_PRIOR.md). Internal L2. External review and priority open.

**Seventh review, 17 December.** [Threshold reporting and selection](GUARDS.md)
on a **complete** totally monotone matrix take Las Vegas expected time
$O(m+n+K)$ for $K$ reported cells. This includes independent row
thresholds, arbitrary row quotas and global selection with a global
comparison oracle. The main new argument uses a single recursively
solved half sample and degree-bounded guards. [Source](threshold.py)
and [differential checks](check_guards.py) implement the full reporting
method. [Global selection](global_selection.py) and the guarded option
of [row selection](samples.py) are executable. Keep this at L2 pending
[priority review](LITERATURE.md). The new proof concerns complete
matrices. The earlier staircase Monge extension still uses Chan's
result. No unrestricted min-plus speedup follows.

**Sixth review, 17 December.** [Two disjoint samples](SAMPLES.md)
reduce arbitrary row selection to row minima and threshold reporting.
With Chan's external theorems this yields Las Vegas expected
$O(m+n+Q\log^* n)$ time for complete leftmost totally monotone matrices
and $O(m+n+Q)$ for complete and staircase Monge matrices. Here $Q$ is
the sum of clipped requests. The first bound matches the question
after Chan's Theorem 5.2. The second gives output-linear expected time
plus input size for **arbitrary witness counts** in convolution with
one convex operand. [Priority is unconfirmed](ROUND6_PRIOR.md).
The [prototype](samples.py) uses simpler reporters and does not
realize the general time bound. [Measured limitations](PROGRESS.md).
These are paper conclusions at L2.

**Fifth review, 17 December.** [Nonmonotone requests](FRONTIER.md)
can be handled in deterministic $O(m+nS+Q)$ time with $O(m+n+Q)$
words. Here $S$ is the Strahler number of a maximum Cartesian tree of
the positive requests rounded up to powers of two. Ties use the leftmost
maximum. [Two layers suffice for some oscillating demands, while a
Monge example forces many repeated scans](FRONTIER_LIMITS.md).
The latter is a limitation of the algorithm. Arbitrary linear reporting,
priority and the broader generalization to both edited operands remain
open. [Updated literature](ROUND5_PRIOR.md).

**Fourth review, 17 December.** [Monotone quotas](QUOTAS.md) on a
complete $m\times n$ leftmost totally monotone matrix take deterministic
$O(m+n+\sum_i q_i)$ time and space. This includes equal requests and
yields output-sensitive [convolution witnesses](witnesses.py) for one
convex input. It does not settle the general variable-quota problem.
[Chan's two manuscripts](ROUND4_PRIOR.md) are now available for
comparison. [Offset and saturation](OFFSET.md) extend the scalar model.
The four [Lean lemmas](QuotaCut.lean) verify local deletion implications
only. Priority is open for all paper claims.

**Third review, 17 December.** [Arbitrary forbidden entries](MASKED.md) can be
handled in deterministic $O(R+u+H)$ time, with linear workspace in the
dimensions for column streams. This was the third-round lead. The
[priority check](ROUND3_PRIOR.md) rules out using the previous
bounded-degree guarantee alone as a contribution. The
[prime-valuation note](VALUATION.md) studies a separate restricted model.
Both are paper arguments, with no originality or Lean certification.

**16 December update.** [The product bound](PRODUCT.md) improves the two
first-round upper bounds to deterministic $O(N+ab)$ time and $O(N)$ space
and extends the padding reduction to unequal edit counts. **Correction.**
The [integer MinConv hardness premise has been refuted](LITERATURE.md).
We withdraw Claim 2 as a lower bound.
See the [comparison with previous work](PRIORITY.md) and [replay](PROGRESS.md).
Originality remains open. No Lean or publication claim.

The original 15 December analysis below records the earlier bounds and
gives the full clean-pair argument used by the new algorithm.

## Statement

For finite nonempty sequences $A,B$ of lengths $n,m$, set $N=n+m$.
Let $a,b$ be their respective minimum numbers of coordinate changes to
finite convex sequences over the reals. Rational completions suffice for
integer inputs. A sequence is convex if its first differences are
nondecreasing. Changes may have either sign, and indices retain their original
coordinates. Put $K=a+b$.

**Claim 1.** All $N-1$ values $C_t=\min_{i+j=t}(A_i+B_j)$ can be computed
deterministically in $O(N+K^2)$ time and $O(N+ab)$ space, without supplied edit
sets. A second algorithm gives $O(N+ab\log(2+K))$ time. Choose the faster
bound using the computed mask sizes $u,v$ below. They approximate $a,b$
within a factor of three, so either expression changes by at most a constant
factor. This procedure does not recover an optimal edit set. The first algorithm is implemented here.

Time counts unit-cost arithmetic, comparisons and word indexing. For polynomially
bounded integer inputs, each rational used for a slope or completion is computed
directly from two original samples and their indices. All intermediate
numerators and denominators in the procedures are polynomially bounded, using
a constant number of word operations with sufficiently large words.
Arbitrary real inputs require an exact arithmetic model. Python timings do
not realize a unit-cost RAM.

## Finding the exceptions

Scan each array with a stack of retained indices. After appending $r$, if
the last three indices $p<q<r$ have

$$
(A_q-A_p)(r-q) > (A_r-A_q)(q-p),
$$

mark all three and pop them. The remaining stack is a prefix of the previously
valid stack. Otherwise the only new adjacent slope comparison holds. Hence
the retained slopes are nondecreasing. Every convex repair must touch every
marked triple, since consecutive secant slopes on ordered, disjoint intervals
in a convex function cannot decrease. The triples are disjoint. Thus the
marked set $X$ has size $u\le 3a$. Interpolate between retained points,
extend on both ends with the corresponding extreme slopes, and use a
constant for zero or one retained point. This constructs a convex $F$
equal to $A$ off $X$. Consequently $a\le u$. Likewise construct $G,Y$
with $b\le v=|Y|\le3b$. These operations take linear time. Supplied valid
completions and masks can instead be used directly with $u,v$ their sizes.

Take the pointwise minimum of the following four **disjoint** classes of
pairs. The empty minimum is infinity. Every value recorded comes from the
original arrays, including at marked positions.

## Neither index marked

On diagonal $t$, $F_i+G_{t-i}$ is convex on the interval
$[\max(0,t-m+1),\min(n-1,t)]$. A minimizing pivot for each diagonal is
obtained by merging the two sorted first-difference lists. The first $t$
merged entries minimize the sum of any $t$ increments drawn from the two
lists and form two prefixes. The length of the first prefix is the pivot.
This costs $O(N)$ altogether.

From the pivot search for the nearest feasible pair in each direction
(including the pivot). Convexity makes the better of these two sufficient.
Precompute, for each index and direction, the first unmarked position at or
beyond it, or the boundary sentinel. If $i$ is marked, jump over its maximal
marked run in the search direction. Otherwise if $j=t-i$ is marked, jump
over its marked run in the opposite coordinate direction. Every skipped
pair is forbidden. Stop at a feasible pair or the boundary.

After the first jump, consecutive jumps alternate arrays. Charge each change
to the last index skipped by the earlier jump and the first index skipped
by the later one. They give a pair $(x,y)\in X\times Y$ and the two adjacent
positions on a diagonal with $t=x+y+1$ or $t=x+y-1$. For fixed $(x,y)$
and sign the intervening edge is unique. The two searches on that diagonal
move monotonically away from their common pivot, so at most one crosses
that edge. Total changes are at most $2uv$, for $O(N+uv)$ time.

## Both marked

Enumerate $X\times Y$ and relax $C_{i+j}$ with $A_i+B_j$. This costs
$O(uv)$.

## One marked, one unmarked

Consider $i\in X,j\notin Y$. Exchange arrays for the other class. Skip an
empty $X$. Write its sorted indices as $x_0<\dots<x_{u-1}$. Extend $G$
linearly beyond its endpoints using the extreme slopes (constant for length
one). The full matrix

$$
M(t,p)=A_{x_p}+G(t-x_p)
$$

has the single-crossing property. For $p<q$ the difference
$M(t,q)-M(t,p)$ is nonincreasing in $t$, since the length
$x_q-x_p$ sliding sum of first differences of $G$ is nondecreasing.
The same holds on reversing both axes. The extension is only used to
construct envelopes. Queries are restricted to valid columns.

For each row the in-domain columns form an interval, found in $O(N+u)$
total by sweeping two pointers. Bucket each forbidden pair $(p,j)$ with
$j\in Y$ into row $x_p+j$, visiting $p$ in order. Reading the buckets
now yields at most $N-1+uv$ valid column intervals in row order in
$O(N+uv)$ time and space. Answer a singleton directly. Split any other
interval at the midpoint of the smallest dyadic column block containing
both endpoints. This gives a suffix of its left child and a prefix of
its right child. Pad the tree to a power of two, never querying a padded
column. The highest differing bit gives this midpoint in constant time
(using a linear lookup table for bit lengths if necessary).

For a right child, group queries by inclusive end column, preserving row
order by stable direct bucketing. Construct the lower envelope for each
successive prefix by appending one column. Keep a stack of winning columns
and their first winning rows, breaking ties toward later columns. If the
new column wins at the start of the last segment it wins to its end by
single crossing, so pop and repeat. A popped segment cannot return even
if the new column crosses an earlier segment. If the stack empties, start
at row zero. Otherwise, if the new column wins at the last row, binary
search for its first win over the surviving last column, starting at that
segment's first row. There can be no earlier win since the new column
loses there and thus loses to that same column on every earlier row.
If it loses at the last row, it never wins. Each column is pushed and
popped at most once per node.

Immediately answer the current prefix's queries with one forward scan
of this envelope and the sorted rows. Restart the cursor for each prefix,
keeping only the current envelope. Reverse both axes to handle suffixes.
A child of width $w$ costs $O(w\log N+w^2+Q)$ including its $Q$ queries,
since at most $w$ winners are examined for each of at most $w$ versions.
Across all children widths sum to $O(u\log(2+u))$ and squared widths sum
to $O(u^2)$ by a geometric series. Queries have only two pieces each.
Temporary storage is reused. This gives

$$
O(N+uv+u^2+u\log(2+u)\log N)=O(N+uv+u^2),
$$

using $\log^2(2N)=O(\sqrt N)$ and $2u\sqrt N\le N+u^2$. The transpose
adds the analogous cost with $v$ in place of $u$. This proves the first
bound. The space bound includes the two sets of query buckets and the
output. In particular no full $N$ by $u$ matrix is built.

### Alternative for skewed edit counts

In the mixed class, first find each full row minimum by SMAWK. Use a
convex extension with outward slopes of magnitude $8H+1$ where $H$ bounds
all absolute array and completion values. Out-of-domain columns then lose
to any in-domain column. Ignore rows with empty domain. Rows whose chosen
minimum is valid are finished. Every other nonempty row contains a
forbidden pair, so there are at most $uv$ such rows and at most $2uv$
valid intervals to reconsider. If $v=0$ this already finishes the class.

Decompose each residual interval into $O(\log(2+u))$ canonical tree nodes
and bucket rows in increasing order per node. For each node run SMAWK on
its listed rows and columns. This is a submatrix of a Monge matrix and
every entry queried there is valid. Total widths are $O(u\log(2+u))$
and total row occurrences $O(uv\log(2+u))$. With $v\ge1$ this gives the
second time bound after exchanging sides. Processing one tree depth at a
time keeps space $O(N+uv)$, since the maximal canonical nodes at any
depth for one interval are at most the two boundary children whose
parents are not wholly contained. Compute them by rounding each endpoint
to aligned full blocks of that depth in constant time. This argument uses
the classical linear-time SMAWK theorem. This alternative is paper only.

## Signs and a padding reduction

If all changes from supplied $F,G$ are downward, the answer is the minimum
of $A\star G$, $F\star B$ and the marked-marked enumeration, where $\star$
denotes min-plus convolution. Each term bounds the answer from above and
at least one attains it. The first two costs are linear by SMAWK, giving
$O(N+uv)$ directly. Upward edits invalidate this shortcut.

**Claim 2 (corrected to a transfer).** For fixed rational $1<d<2$
and $0<\epsilon<1$, an $O(N+K^{2-\epsilon})$ algorithm on the following
instances with $N=\Theta(K^d)$ gives a general integer MinConv algorithm
running in $O(h^d+h^{2-\epsilon})$. The masks are supplied, of size
$\Theta(K)$ with changes of just one sign.

Indeed, start with two length-$h$ sequences in $[-U,U]$, $U\ge1$. Pad
both to length $L=\lceil h^d\rceil+6h$. For downward edits use the constant
baseline $4U+1$, replacing each first $h$ coordinates by the corresponding
input. For upward edits use a zero baseline through index $h-1$, then
slope $4U+3$, and replace each first $h$ coordinates by the input plus
$U+1$. In either construction the first $2h-1$ outputs only need the
prefix pairs. Any pair with an outside index costs strictly more than the
maximum possible prefix sum. Undo the known shift in the upward case.

To force the minimum repair count to be large, place $h$ disjoint triples
starting at index $2h$ in each array. Relative to the affine baseline on
each triple, add $(0,1,0)$ for upward edits or $(-1,0,-1)$ for downward
edits. These coordinates cannot affect the requested outputs. Each triple
forces an edit, and at most $3h$ edits per array suffice. Thus $K=\Theta(h)$.
The proposed time including padding would be truly subquadratic in $h$,
consistent with [the known algorithms](LITERATURE.md).

## Scope

The bound improves on scanning every marked position against the entire
opposite array for balanced $1\ll K\ll N$. It also beats the contiguous
convex-block bound on separated spikes, as detailed in [literature](LITERATURE.md).
No general knapsack improvement follows without an edit bound on the
actual DP profiles. [Tests](PROGRESS.md) exercise the implementation of
the first algorithm. They cannot certify literature priority.

## Repeated merging

[One edit can lead to a linear number of necessary output edits](COMPOSITION.md),
even for two multiple-choice profit profiles. This limits the single-step result.
