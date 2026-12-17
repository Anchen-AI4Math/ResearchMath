# Round 9 · Independent simulated referee report

**Recommendation — minor revisions on correctness and exposition.** I found
no blocking error in Theorem 1 or either corollary. I reviewed only
§§1–9 and the bibliography of `projects/StructuredMinPlus/paper/reporting.tex`
at `a088be593e76d3fa35ce1f0d681e996eb8d7803d`
(blob `05a91048e7b7cac8eb5239f34e617f3a7e84b91e`).
This is an internal mathematical review. I did not inspect the companion
implementation or proof notes, verify external citations, establish priority,
or check any formalization.

## Findings and requested edits

- **Minor, §2, lines 136–139.** Corollary 2 lacks the domain of the request.
  State that integer $0\le k\le mn$ is supplied, or promise the first
  $\min(k,mn)$ cells for nonnegative integer $k$, matching §8. In §2 also
  specify that the input oracles are fixed before sampling and that selection
  with retries terminates almost surely.
- **Minor, §§6–8, lines 374, 453–461 and 496–503.** In §6 bound the sum
  of peel widths by $\sum_t t|U_t|$. SMAWK need not touch each position
  just once. In §7 charge each append to a shared report list once, including
  appends made in recursive reporting calls. A regrouping copy incurs time
  and temporary storage but no second charge to the cap. Check the budget
  before growing a list. Use a constant number of words for $64Q$, $16k$
  and doubled stage counters if a single word only accommodates $mn$.
- **Expository, §7, lines 442–449.** Keep the unconditional second-sample
  charge. For $v=7,q=2$ the samples are distinct singletons. Given a short
  first report the first rank is 1, so the second rank averages $9/2$,
  exceeding $4h=4$. Its unconditional mean is exactly 4. This example
  explains why conditioning could break a seemingly equivalent proof.

## Independent checks of the arguments

**§§3–4.** Two consecutive winning columns on the same side of a row's
winner are ordered by propagating the nearer column's win to the row.
A losing boundary test similarly propagates one fixed guard's dominance
across its entire side. Even if the active rows have gaps, retesting retired
rows cannot add a hit in any pending column. Scanning unordered lists in
full costs at most $2t$ entries per discarded column. Keeping only old
guard winners is sound because active rows only disappear.

**§§5–6.** I tried to invalidate the sampling argument by making the
witness depend on earlier filtering. Completing any sample with a surviving
light column nevertheless identifies that column as the unique light
minimum in its witness row. The enlarged sample and row recover the pair,
even with no sampled light columns. A row of positive degree $d$ can
witness only dyadic stages $t\le d+1$, of total weight at most $2d+1$.
Heavy columns contribute at most $2K_0$ more. Thus expected weighted
survivors cost at most $5K_0$ and prefilter widths at most $v+10K_0$.
A child can retain every hit even though its conditional mean hit count
is at most half the parent's. The worst-case space proof uses disjoint saved rows and
geometric widths, which also cover a chain retaining every row.

**§7.** Two short answers would place $2h$ distinct columns in $q-1$
positions. As an independent contraction check let $X$ count first-sample
columns among those positions. For $h\ge2$,
$$
 h\Pr(X\ge h)\le \frac{\mathbb E[X(X-1)]}{h-1}
 \le \frac{(q-1)(q-2)}{16(h-1)}.
$$
Adding $h$ gives at most $17q/24$ by parity. For $q=2$ the mean
demand is at most $5q/8$. Thus
$\mathbb E Z\le (16/3)(24/7)Q=128Q/7$ with the paper's rank charges. The simpler
$32Q$ bound suffices. A trial's work can correlate with its success.
Only the event of reaching it needs independence from its fresh coins.

**§§8–9.** Pruning retains the first $k$ global ranks. For each integer
$0\le j<M$, the exact tail $\Pr(L>j)$ equals
$\Pr(\operatorname{Bin}(n,j/M)<s)$, counting pivot copies. This agrees
with the continuous coupling. For the reporting lower bound, changing
an untested row's prefix or moving an untouched column to the front
may change $K$. Both are valid since the algorithm is never told $K$.
The finite family admits a common probability-one set of correct coins.

## Finite checks

On 17 December 2026 I used independent in-memory integer calculations.
For $4\le v\le15$ and $2\le q\le2\lfloor v/4\rfloor$, all 1,078,152
ordered disjoint sample pairs counted across quotas passed the two-short
exclusion, marginal rank identity, demand and report bounds. This took
about 0.1 s. For $1\le m\le12$, $1\le n\le20$, $1\le k\le mn$ and
$M>2k$, all 7,884 triples passed both tails, the mean and success bounds
by summing the binomial formula over denominator $M^n$ in about 4.5 s.
These checks address the reductions only. They cannot certify unbounded
instances or the implementation claims in §9.
