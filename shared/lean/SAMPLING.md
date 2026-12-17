# Two disjoint prefixes in one row

17 December 2026 · [Standalone Lean proof](Sampling.lean)

## The larger threshold covers the requested rank

Fix a row and assign **one-based ranks in the original row**, ordering
columns by (value, original column ID). Thus even equal values have
distinct ranks. For $q\ge 2$ let $k=\lceil q/2\rceil$. Take disjoint
samples with at least $k$ columns each. Let $a,b$ be the ranks of their
first $k$ selected columns, with respective largest ranks $u,v$.

If $\max(u,v)<q$, all ranks in the concatenation belong to
$\{1,\ldots,q-1\}$. They are distinct within each prefix and across
the two prefixes. The concatenation has $2k\ge q$ entries and the
allowed interval contains just $q-1$, a contradiction. Hence every
one of the first $q$ original ranks lies at or below $\max(u,v)$.
The argument also works with upper bounds on the prefix maxima.

For $q=2$, taking $a=b=[1]$ keeps both prefixes individually distinct
while $\max(u,v)=1$. Thus disjointness of the two selected prefixes
matters. Overlap outside the prefixes has no role in the proof.

## Rounding the coefficient

Write $D=4k+q-1$. For even $q$, $D=3q-1$. For odd $q\ge 3$,
$D=3q+1$. Hence $3D\le 10q$, with equality at $q=3$. The proposed
$8D\le 28q$ follows as well. With denominator $4q$ these are the
coefficients $5/6$ and $7/8$ respectively. At $q=1$, $D=4$ and both
bounds fail. The base case needs separate treatment.

## Check and scope

`threshold` uses `List.nodup_append` and `List.Nodup.length_le_of_subset`
on the one-based interval. `overlap` checks the repeated singleton.
`rounding` checks both integer inequalities, with examples for equality
and the excluded base case. These statements assume the stated prefix
lengths and rank properties. Sample generation, short samples, expected
ranks, probability estimates and the full algorithm remain outside this
check.

Mathlib `fc4f59e5` was inspected for list cardinality lemmas. Init
suffices. From coordination commit `98a4c2d`, Windows x64, Lean 4.36.0
(`611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`), run
`lean -j1 -DwarningAsError=true shared/lean/Sampling.lean`.
Exit 0 in 0.850 s. The three axiom reports contain only propext,
Quot.sound and Classical.choice. The standalone file is outside the
library root audit.
