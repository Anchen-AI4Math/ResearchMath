# A fixed random tape for three matrix searches

The [implementation](bounded.py) extends [the single-attempt code](short_seed.py).
The [tests](check_bounded.py) include repeated rejections, exhaustion
of a nonconstant schedule and a scan with the production quota budget.
The proofs below are mathematical arguments. No independence assumption
is made about pseudorandom test streams.

## Statement

Take a fixed complete $m$ by $n$ matrix with strict total row orders.
A later column beating an earlier one continues to do so below.
A threshold test describes an unknown initial segment of each row.
Global selection additionally needs a strict order of cells extending
each row. Each oracle operation costs one. Use a word RAM with array
indices, counts, and products and remainders on a constant number of
words at unit cost, as in the manuscript.

For $m,n\ge1$ let $p$ be the first prime at least $\max(n,2)$ and
$w=\lceil\log_2 p\rceil$. There are zero-error algorithms to list all
$K$ hits, the first $q_i$ entries of each row with $Q=\sum_i q_i$,
or the first $k$ cells globally. Output order is arbitrary. Write $D$
for $K,Q,k$ respectively. Each takes expected $O(m+n+D)$ time and
worst-case $O(m+n+D)$ words. **Every tape terminates**. The reporting
algorithm reads at most $4w$ independent fair bits. Either selector
reads at most $24(w+5)$ independent fair bits, even for $m\gg n$.
The bounds include failed attempts. They do not imply linear worst-case
time, nor a lower bound on coins for arbitrary algorithms.

## The single-attempt interface

First analyze ideal field elements. Four independent uniform residues
give a cubic with four-wise independent values at distinct arguments.
A selection attempt uses a parameter $a\in\mathbb F_p^4$. It can also
use an auxiliary independent parameter $h\in\mathbb F_p^4$ for **all**
reports. The following properties suffice.

1. For each fixed $a$, success depends only on $a$, with probability at
   least one half over uniform $a$. Success returns the exact answer.
2. Let $W(a,h)$ be the cost if that attempt is run in isolation.
   It is nonnegative and has mean $O(m+n+D)$ for independent uniform
   $a,h$. This bound includes unsuccessful runs. Every run fits
   $O(m+n+D)$ words.

An early termination on reaching an output or width budget has that
property because it is the **length** of the exact output that matters.
Changing the order of writes cannot change whether the budget is exceeded.
A time limit on one report would need a different proof.

### Row quotas

Use the quota tree and the proof in the manuscript. The selector cubic
splits columns at every level. For fixed $a$ the exact recursive outputs
fix the requests, direct scans and both reports at every reached node in
the uncapped execution. They are independent of $h$. The expected
aggregate output is at most $3968Q$ in the uncapped execution. Reaching
more than $2^{14}Q$ writes costs probability at most $3968/2^{14}<1/4$.

There is also a deterministic width bound. A nonconstant cubic has at
most three preimages of any field element, even when the field has
fewer than four elements. At positive depth $i$ there are at most $2^i$
node intervals of length at most $p/4^i$. The sum of all visited widths
is at most $n+3p\sum_{i\ge1}2^{-i}=n+3p<7n$ for $n\ge2$.
For a constant polynomial one root child is empty, so every request
is answered at the root. The same holds at $n=1$. The older $8n$
guard in the implementation is redundant on these inputs.
The moment argument and first-right-turn count in the manuscript give
the required unconditional work estimate. The reporting cubic is
independent of the entire tree. Retaining one draw of it across attempts
will be justified below.

### Global selection with arbitrarily many rows

Keep the $u=\min(m,k)$ rows with the best row minima, preserving row
order, and let $M=un$. Zero needs no work beyond validation. For
$M\le128k$ select directly. Otherwise set
$b=\min(u,n)$ and $B=\lceil u/b\rceil$, so $u\le bB<2u$.
Partition the retained rows into consecutive blocks of height $b$,
except possibly for a shorter last block. For each zero-based column $j$
compute $f_a(j)\bmod b$ and sample the row at this offset **in every
block where it exists**. There are between $n$ and $nB\le n+u$
distinct sampled cells. Use the sampled key of rank
$s=\lceil8k/b\rceil$. For $u\le n$, $8k/b<n/16$ and the first block suffices.
For $u>n$, $s$ can exceed $n$. In that case $B\ge2$, and the $B-1$ full blocks
supply $(B-1)n\ge Bn/2$ draws whereas $8k/b < Bn/16$.

Let $L$ be the full rank of this pivot among retained cells. The
report up to the pivot is inclusive. Abort on the $(128k+1)$-st write
or if the completed report is short. A successful trial selects the
best $k$ within it.

For $j$ initial cells in global order let $X$ count sampled cells there.
Each offset has probability in $[1/(2b),2/b]$, so
$j/(2b)\le \mathbb E X\le 2j/b$.
At $j=k-1$, Markov gives $\Pr(L<k)\le1/4$.
For $128k\le j<M$ use $Y=X/B$ and $\mu=\mathbb E Y$.
The summands indexed by **columns**, each divided by $B$, lie in
$[0,1]$ and are four-wise independent. Draws within a column may be
perfectly correlated. The centered fourth moment is at most
$\mu+3\mu^2$ by expanding and using boundedness. Moreover
$\mu\ge j/(2bB)>j/(4u)\ge32$ and
$s/B\le 9k/(bB)\le\mu/2$. Hence

$$
 \Pr(L>j)=\Pr(X<s)
 \le 16(\mu+3\mu^2)/\mu^4
 \le 64/\mu^2\le1024u^2/j^2 .
$$

At $128k$ this is at most $1/16$. Summing the tail gives
$\mathbb E L=O(k)$, including the case of a partially filled block.
Given $a$, reporting costs expected $O(u+n+L)$ over $h$, even
counting the work done before an overflow is detected. The cap gives
the required storage bound.

## Correlated retries

Choose four independent polynomials of degree at most four with
uniform coefficients in $\mathbb F_p$, and an independent reporting
cubic $h$. At $t=0,\ldots,n-1$ the four evaluations at $t$ form the
selector parameter $a_t$. All trial coordinates are distinct as field
arguments. Any five or fewer $a_t$ are independent by interpolation.
The entire schedule uses $4\cdot5+4=24$ field elements.

Let $S_j$ indicate success of trial $j$, considered even if never run.
Fix $a_t$ and $h$. Earlier $S_j$ remain four-wise independent with
common mean at least $1/2$. Indeed each is a deterministic function of
$a_j$ alone. If $t\ge1$, for $Z=\sum_{j<t} S_j$ and
$\nu=\mathbb E[Z\mid a_t,h]\ge t/2$,

$$
 \Pr(Z=0\mid a_t,h)\le(\nu+3\nu^2)/\nu^4=O(t^{-2}).
$$

Crucially, this holds **after** fixing what determines the entire
cost of the next attempt. Thus
$\mathbb E[W(a_t,h){\bf1}_{Z=0}]\le O(t^{-2})\mathbb E W(a_t,h)$.
The first attempt and the convergent sum of the rest cost expected
$O(m+n+D)$. This argument does not claim that surviving seeds are fresh.

The same fourth-moment bound without conditioning gives probability
$O(n^{-2})$ of no success. Fall back to scanning all rows independently
for row quotas. For global selection stream retained cells into a
buffer and retain its first $k$ whenever it reaches $2k$, by deterministic
linear selection. Discarded entries already have at least $k$ better
entries. Both fallbacks take $O(mn)$ time and $O(m+n+D)$ space.
Their expected cost is $O(m/n)$. If all four quartics are constant,
every trial is identical and after one failure the implementation
can go straight to this same fallback.

## Fixed-length unbiased input bits

Generate each of the 24 residues with $w+5$ fair bits and reduce
modulo $p$. Each atom has probability at most
$1/p+2^{-w-5}\le(1+1/32)/p$. The density ratio for the **entire**
tape is at most $(33/32)^{24}\le\exp(3/4)<3$. Therefore every
nonnegative cost and every failure probability is bounded by three
times its ideal bound. No individual conditional-independence statement
is transferred to the biased distribution. This transfer is applied
only once. Reporting alone uses the four-word bound in the manuscript.

## Limits and related work

The polynomial construction, bounded-independence moments, geometric
charging and a deterministic fallback are standard tools. The issue
here is composing them with adaptive reporting, with a common reporter
and a column-only field size. No general-purpose randomness theorem is
claimed. Exact numbers of bits refer to fair bits requested by these
algorithms. Python's seeded generator is used only for reproducible tests.
