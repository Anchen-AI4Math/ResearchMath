# When can one job take a column away from another?

17 December 2026 · [Local Lean check](Allocation.lean) ·
[Proof under review, §§2–3](https://github.com/Anchen-AI4Math/ResearchMath/blob/6844badc960a8132c62eed50e0a2e1de5d03bec1/projects/StructuredMinPlus/FRONTIER.md)

## A certificate for the waiting rows

Number active rows from 0 to $m-1$. Fix a layer. A job $G$ with request
bound $t$ occupies a gap $[l,h)$ of rows. Its processed boundaries are
$l-1$ if $l>0$ and $h$ if $h<m$. Every job receives the union of its own
boundary prefixes unconditionally. If any prefix is the whole domain,
the job needs no free columns. Otherwise each present prefix has size
$2t$. Split it by column position into its lower and upper halves of
size $t$. The pivot is the last column of the lower half.

Suppose $G$ takes an unmarked free column $c$. It lies outside both
prefixes and strictly between their pivots, with a missing pivot imposing
no constraint. Let $r$ be a row of any waiting job, and let $k$ be the
number of entries that row must save, **including the inflation**. The
following proof needs just $k\le t$ for this row.

* If $r<l$, then $l>0$. All $t$ lower-half columns of the left prefix
  precede $c$ and beat it at $l-1$. If $c$ beat any of them at $r$,
  total monotonicity would preserve that win at $l-1$. Strict tie-broken
  ranks therefore put all $t$ before $c$ in row $r$.
* If $h\le r<m$, then $h<m$. All $t$ upper-half columns of the right
  prefix follow $c$ and beat it at $h$. Total monotonicity carries
  these wins to $r$.

In either case there are at least $k$ distinct better columns **in the
original row**, so none of the top $k$ could have been taken this way.
The witnesses themselves may already be absent from the restricted
matrix. This also covers a single boundary, as the missing side has
no waiting rows. With both missing, there is no other job. Coincident
or reversed pivots give no open interior.

For a waiting job of bound $u$, descending priority gives $u\le t$ for
every earlier job. Its anchors save $k=\min(n,2p_i)\le u$. This proves
the condition even with unequal powers or clipping. Equal priorities
can be ordered arbitrarily. Applying the certificate to each previous
job preserves every needed column in the free set until its own job.
Together with the separate coverage argument in §2 this proves local
allocation safety. There is no permission to delete across layers.

## Failure beyond the bound

Consider three columns. Row 0 orders them $0,1,2$ from best to worst.
Rows 1 and 2 order them $0,2,1$. Only the later column 2 gains a win,
so total monotonicity holds. Give the final gap $[2,3)$ bound $t=1$.
Its left boundary chooses $\{0,2\}$, with pivot 0. Column 1 is eligible
for removal and is dispensable for the first answer of row 0. It is
exactly the **second** answer of that row. This refutes the stronger
local lemma for $k=t+1$. The example uses an abstract bound of one.
The [five-row counterexample](https://github.com/Anchen-AI4Math/ResearchMath/blob/6844badc960a8132c62eed50e0a2e1de5d03bec1/projects/StructuredMinPlus/FRONTIER_LIMITS.md)
separately tests the actual power schedule and boundary resupply.

## Verification scope

`skip` constructs the witness list from rank comparisons and the
boundary split. `remains` derives row separation and the quota inequality
from a pairwise disjoint schedule in descending order and membership of
the waiting row. Jobs with a full boundary may be dropped from this
schedule because they remove nothing and need no free entries.
`tooLarge` checks both outcomes
for the three-column instance, including strictness and total
monotonicity. The scheduler, boundary construction, coverage of the
current job, implementation and time bound remain paper arguments.

At coordination plan `b569dc4`, Windows x64, Lean 4.36.0
(`611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`), run
`lean -j1 -DwarningAsError=true shared/lean/Allocation.lean`.
The final check exited 0 in 1.401 s. All three printed dependencies are
limited to propext, Classical.choice and Quot.sound. Initial failures
in the test fixture needed explicit condition splits and removal of
tactics after closed goals. The final run includes the pairwise
schedule. Mathlib `fc4f59e5` was checked for existing Monge machinery.
Only Init is imported. This standalone file is outside the root audit.
