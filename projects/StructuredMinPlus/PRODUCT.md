# Min-plus convolution in linear time plus the product of the edit counts

**17 December.** The bound in §1 also follows from [classical
selection with batching](ROUND3_PRIOR.md). A [stronger theorem](MASKED.md)
uses the actual number of forbidden cells, with no degree promise.
The convolution bound below remains valid.

Second-round mathematical draft · 16 December 2026 · L2 for the paper argument.
[Implementation](product_bound.py) · [Tests](check_product.py) · [Prior art](PRIORITY.md)

**Theorem.** Let $A,B$ be two nonempty finite sequences of lengths $n,m$.
Write $N=n+m$ and let $a,b$ be the least numbers of coordinates that must
be changed to make $A,B$ respectively convex. Indices retain their original
spacing. A convex sequence has nondecreasing first differences. Replacement
values can be arbitrary finite reals. There is a deterministic algorithm
computing all $N-1$ values

$$
C_t = \min_{i+j=t} (A_i+B_j)
$$

in $O(N+ab)$ time and $O(N)$ working space. No masks or completions are
required. The signs and magnitudes of changes are unrestricted.

We count exact arithmetic operations, comparisons and word indexing.
The construction also works on polynomially bounded integer inputs using
a constant number of sufficiently wide words per value, with exact
arithmetic and index operations including integer division. Interpolation
uses two original samples at a time. Store fractions directly and compare
by cross multiplication. None of the formulas needs an accumulated common
denominator. The Python implementation uses arbitrary precision arithmetic.

For example, if $a=\Theta(N/\log N)$ and $b=\Theta(\log N)$ the time
is linear. The earlier skewed upper bound evaluates to $O(N\log N)$
there. If either input is convex, the time is also linear.
In terms of independent parameters the result removes the logarithm
from the earlier [skewed bound](RESULTS.md) and avoids storing all $ab$ pairs.

## 1. A masked Monge search lemma

Consider an $R\times u$ **complete** finite Monge matrix $M$ with constant-time
entry access. For $r<s$ and $p<q$,

$$
M(r,p)+M(s,q) \le M(r,q)+M(s,p).
$$

A separate mask forbids at most $d$ entries in each row and each column.
The underlying value of a forbidden entry remains queryable. Given a
column, its forbidden rows can be enumerated repeatedly in $O(1+d)$ time,
using constant auxiliary storage for an iterator. Explicit column lists
are allowed as read-only input.

**Lemma.** All leftmost unmasked row minima, including the indication that
a row is entirely masked, can be found in $O(R+u+ud)$ time and $O(R+u)$
additional space. Positive dimensions are understood. Empty dimensions
need only the trivial output.

### Restrict the rows that need work

Break ties by original column number, also when scanning columns backwards.
Run [SMAWK](https://doi.org/10.1145/10515.10546) on the complete matrix in
$O(R+u)$ time to get each row's leftmost winner. They form a nondecreasing
sequence. Enumerate the masks once, marking rows whose winner is forbidden
as *active*. The other rows are finished. This pass can also reject bad
indices, duplicates and either degree violation with two arrays of length
$R$. If $d=0$ the answer is complete.

Group the **distinct** winning column indices, in increasing order, in
batches of $d$. Only the last batch may be short. Include winners of
inactive rows when defining batches. Assign each active row to the batch
of its own winner. Each nonempty batch of active rows has size

$$
1\le h\le d^2,
$$

because each of its at most $d$ winners is forbidden in at most $d$ rows.
Build the lists in row order in one scan.

### Restrict the columns that need work

For the rows assigned to a batch, take the interval from the first winner
of the preceding batch through the last winner of the following batch.
If a neighboring batch on either side is absent or short, extend the interval
to the corresponding matrix edge.

Fix an active row $r$ and a complete preceding batch. At least one of its
$d$ distinct winners $q$ is legal in $r$ because the current winner already
uses one forbidden position. Column $q$ was leftmost optimal in an earlier
row $s$. For every $p<q$, we have

$$
M(r,q)-M(r,p)\le M(s,q)-M(s,p)<0.
$$

Thus nothing left of the interval can be a legal winner. Symmetrically a
legal winner in the following full batch is at least as good in row $r$ as
every column farther right. A tie favors the legal winner nearer the left.
This proves the restriction even when minima are repeated. The argument
works with distinct winners regardless of distances between column indices.

If interval lengths are $W_g$, then $\sum_g W_g\le 3u$. Intervals for
batches three apart are disjoint, including the final edge extension.
Choosing a fixed number of *physical* neighbors instead would fail. If
all rows are $(0,8,9,5,1)$ and entry zero is masked in just one row, the
legal answer there is the last column even for $d=1$.

### Budget the blocks by active row count

Ignore batches without active rows. For a batch of $h$ active rows use
blocks of width at most $w=\lceil h/d\rceil$ inside its interval of length $W$.
In particular $w^2\le4h$. In a reusable direct-address array of length $R$,
write the compressed ranks of the active rows. Clear only those $h$
entries after the batch. This avoids a new all-row scan per block.

For one block, replay its column masks **in column order** and retain only
entries in the batch. At most $w\min(h,d)\le2h$ entries survive. Bucket them
by compressed row rank. Each row now gives a sorted list of exclusions, hence
at most one more allowed interval than exclusions. There are $O(h)$ allowed
intervals in row order over the entire block.

The local search below answers them in $O(h)$ work and space. Relax the
best legal column in each active row, preserving original tie order. Charge
mask iteration separately at $O(W(1+d))$ across the interval. The total
per batch is

$$
O\big(h\lceil W/w\rceil+W(1+d)\big)=O(h+Wd).
$$

Since $\sum h\le R$ and $\sum W\le3u$, the lemma follows. Active rows
are stored once. The block scratch space is reused. Each column mask is
read at most four times including validation.

### Local search in a block

Only the $h$ ordered active rows are used, with their original indices for
value lookups. For block width $s\le w$, let $Q=O(h)$ be the number of
nonempty allowed intervals. We need one minimum per interval. A singleton
is immediate. Split each longer interval at the midpoint of the smallest
dyadic column interval containing it. Each query becomes a suffix of a
left child and a prefix of a right child. For zero-based endpoints $l<r$,
the highest differing bit gives that midpoint in constant time with a
bit-length table of size $O(s)$ if needed. Padded columns are never queried.

Handle prefixes first. Each midpoint identifies its child uniquely.
Bucket the requests by midpoint and then by right endpoint, keeping the
rows sorted. Incrementally insert columns of the child in order. Maintain
the envelope as a stack of pairs (first winning row, column). The difference
between a new and an older column is nonincreasing with row. Pop a last
segment if the new column wins at its first row. If the stack empties,
start at row zero. Otherwise the new column loses at the start of the
surviving segment and cannot win earlier. If it wins at the final row,
binary search within the surviving tail for its first win and push it.
Otherwise it never wins. Each insertion and removal preserves the envelope
by the same single-crossing inequality. For each endpoint, answer its
requests by one forward scan of that version and its sorted rows. Discard
the version. For suffixes reverse both axes and the request order, retaining
the tie preference for smaller original columns.

Over all children, their widths sum to $O(s\log(2+s))$ and their squared
widths sum to $O(s^2)$ by a geometric series. A child of width $z$ needs
at most $z$ scans of length at most $z$, plus linear work in its requests
and $O(z\log(2+h))$ construction time. In total this costs

$$
O\big(Q+s^2+s\log(2+s)\log(2+h)\big)=O(h).
$$

Indeed $s=O(\sqrt h)$ and $\log^2(2+h)=O(\sqrt h)$. Storage is $O(h)$
since only one child's envelope is needed and requests are bucketed once.
The reduction to small submatrices matters more here than the choice of
range-minimum data structure. See [comparison with known searches](PRIORITY.md).

## 2. Applying the lemma

Use the [first-round stack repair and clean-pair argument](RESULTS.md).
For completeness, when the last three retained points have decreasing
secant slopes, delete all three. The remaining stack was already convex.
Every convex completion must touch each such disjoint triple. Interpolate
between survivors and extend the outer slopes, or use a constant if fewer
than two remain. This takes linear time. The resulting masks $X,Y$ and
completions $F,G$ satisfy $u=|X|\le3a$ and $v=|Y|\le3b$.

* For two unmarked coordinates, merge the sorted slope lists to get a
  minimizing pivot per diagonal on $F,G$. Search outwards on both sides,
  jumping whole marked runs. Convexity makes the nearest legal positions
  sufficient. After the first jump in a direction, each switch charges a
  pair of holes on adjacent diagonal positions with $t=x+y\pm1$. For
  each sign that pair determines the intervening edge, crossed at most
  once. The $2uv$ charge is a count, without a table of pairs.
* For two marked coordinates enumerate $X\times Y$, relaxing one output
  at a time. This takes $O(uv)$ time and no pair storage.
* For $i=x_p\in X$ and $j\notin Y$, take $R=N-1$ and use
  $M(t,p)=A_{x_p}+G(t-x_p)$ on sorted $X$. For $p<q$ the difference of
  column $q$ minus column $p$ is nonincreasing because the length
  $x_q-x_p$ sliding sum of slopes of $G$ is nondecreasing. Extend $G$
  linearly with slopes $-(8H+1)$ and $8H+1$ on the left and right, where
  $H$ bounds all absolute input and completion values. This preserves
  convexity and makes any out-of-domain cost larger than every in-domain
  cost. Mask only rows $x_p+j$ for $j\in Y$ in column $p$. Each row and
  column loses at most $v$ entries. Apply the lemma with $d=v$. Discard a
  missing or out-of-domain result, which means that no legal in-domain
  pair exists. Otherwise the value equals an actual input sum. Empty $X$
  contributes nothing.
* Exchange the arrays for the last class.

Taking the minimum across the four classes proves the theorem. The masks
of the mixed matrices are generated by iterating over the opposite set
of marked coordinates. The space bound includes the output and all input
validation for supplied finite exact completions. No explicit matrix is built.
When processing supplied masks of sizes $u,v$ directly, the cost is
$O(N+uv)$. Redundant masks can be arbitrarily larger than the minimum.
To retain the stated edit guarantee, infer masks from the arrays.

## 3. Unequal-parameter transfer only

**Correction, 16 December.** We withdraw the lower-bound interpretation
in the earlier draft. We missed deterministic truly subquadratic integer
MinConv algorithms. The upper bound in Sections 1–2 is unaffected.
See [the general competitor](LITERATURE.md) and [audit](FAILED.md).

**Reduction.** Fix rational exponents $0<\theta\le1$ and
$1\le\delta<1+\theta$. Suppose an algorithm runs in
$O(N+(ab)^{1-\epsilon})$, $0<\epsilon<1$, on instances with
$a=\Theta(h)$, $b=\Theta(h^\theta)$ and $N=\Theta(h^\delta)$, even
when restricted to either sign below and supplied the exhibited masks.
It would compute general length-$h$ polynomially bounded integer
min-plus convolution within the following time bound, including
construction. This implication also applies if it needs no masks.

Let the source inputs have length $h$ and values in $[-U,U]$, $U\ge1$.
Cover the second input by length-$q=\lceil h^\theta\rceil$ blocks,
advancing by $q$ except that the last block ends exactly at the end of
the input. Overlap does no harm. There are $O(h^{1-\theta})$ calls.
For each call use the whole first input and one block of the second.
For a prefix of length $s\in\{h,q\}$ pad the corresponding array to length
$\lceil h^\delta\rceil+6h$ as follows.

* Downward construction. Use baseline $4U+1$ and replace the first $s$
  values by that input prefix.
* Upward construction. Use the zero baseline up to index $s-1$, followed
  by slope $4U+3$. Set the first $s$ values to the input plus $U+1$.

In either case add $s$ disjoint triples starting at index $2h$, with
increments $(-1,0,-1)$ for downward or $(0,1,0)$ for upward. The baseline
is affine there, so each triple forces one change. At most $3s$ changes
suffice by reverting to the baseline. The minimum edit count is therefore
$\Theta(s)$ irrespective of the source data.

Only the first $h+q-1$ output positions are needed. The triples cannot
affect them. Every pair using the ordinary padding costs more than the
largest possible prefix-pair sum. In the upward case undo the common
$2(U+1)$ shift. Translate the answers by the block offset and take their
pointwise minimum. This recovers exactly the general convolution. Bit
lengths grow by at most $O(\log h)$, and padding and reading outputs are
included in

$$
O\big(h^{1-\theta+\delta}+h^{2-\epsilon(1+\theta)}\big).
$$

Both exponents are below two. This conclusion is already known to be
possible, so the construction supplies no lower bound. Any proposed
parameter improvement should be compared quantitatively against existing
general algorithms. The [failure of closure under repeated merges](COMPOSITION.md)
is independent of that comparison.

## 4. Use the smaller applicable bound

For polynomially bounded integer inputs one may choose between the
algorithm above and the [general distance-product reduction](LITERATURE.md)
after inferring the two masks. As one conservative example this gives
$\widetilde O(\min\{N+ab,N^{1.9981716}\})$ using Saha–Ye. Choosing the
general algorithm need not preserve our linear workspace guarantee.
The structured result is especially relevant when $ab=O(N)$.
For a different cost model, see [the tensor example](TENSOR.md).
