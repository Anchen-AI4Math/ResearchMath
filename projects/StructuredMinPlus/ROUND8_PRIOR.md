# Round 8 · can duality or earlier searching algorithms give linear reporting?

17 December 2026 · [Candidate theorem](GUARDS.md) · [Prior search](ROUND7_PRIOR.md)

**Finding.** I found no stronger same-model threshold bound than
[Chan, SODA 2021, Theorem 4.1](https://par.nsf.gov/servlets/purl/10300143#page=11)
among the statements checked. Priority remains open. The test here is
expected $O(m+n+K)$ **total** time to list all $K$ hits, given ordered
indices, constant-time within-row comparisons and a test for membership
in an unknown prefix of each row's key order. The input is complete and
totally monotone (TM) in one direction. Neither crossings nor comparisons
between rows are supplied. Chan explicitly limits the primitives after
Theorem 4.1. His p. 1466 also equates row thresholds with a common
threshold. Encoding a marked prefix by comparing to a row cutoff does
not itself distinguish the draft.

## The most dangerous shortcut · dualize and use Theorem 2.1

[Chan, p. 1468, footnote 3](https://par.nsf.gov/servlets/purl/10300143#page=4)
already points to a duality transformation and warns of its cost.
[Page 1470](https://par.nsf.gov/servlets/purl/10300143#page=6)
uses transposition to shrink both dimensions. Presorted straight lines
are expressly covered. The reduction would work for a more general
hit mask if one could supply compatible comparisons in both directions
at the required cost.

P. K. Agarwal and M. Sharir, *Pseudoline Arrangements: Duality, Algorithms,
and Applications*, [author version dated 27 April 2001, PDF p. 5](https://users.cs.duke.edu/~pankaj/publications/papers/pseudo-line.pdf#page=5),
Theorem 2.3, preserves incidences and above/below relations. Immediately
afterwards §3 flags the difficulty of ordering two dual pseudolines on
a vertical line. Its sweep discovers order progressively in bundles.
[PDF pp. 6–7](https://users.cs.duke.edu/~pankaj/publications/papers/pseudo-line.pdf#page=6),
Theorem 3.2, charge $O((m^2+n)f(m)\log m)$ to construct the arrangement
given amortized $O(f(m))$ emptiness, insertion, deletion and split.
Corollary 3.3 specializes to circular or bounded-degree polynomial arcs.
With $m=n$ and $K=O(n)$ the displayed construction does not give linear
work. The [journal record](https://doi.org/10.1137/S0097539703433900)
is SICOMP 34(3), 526–552 (2005). The theorem numbers above refer to the
shorter author version.

### A local obstruction in the oracle model

The following is a deduction for this review. Preserve both index
orders and the hit mask. Ask for the winner between the two original
rows at **one prescribed column** in any transpose-TM ordering with
hits ahead of misses. Without preprocessing, even a Las Vegas procedure
can require $\Omega(n)$ expected probes on some input. It can know both
row minima and both hit counts in advance.

Use $n=2h+2$ columns in order $w,L,c,R$, with $|L|=|R|=h\ge2$.
Hide $a<b$ together in either $L$ or $R$. Both rows put $w$ first.
Row one continues with $a,b$, row two with $b,a$, then both use
all remaining columns in index order. Mark the first two in each.
These are TM since the only changed comparison favors the later
column in the later row. Concrete keys are $-4$ at $w$, then $-1,1$
in the specified order, and $10+2j$ at each remaining index $j$.
Take threshold zero.

At $a$ the first row must win, at $b$ the second must win. In the
transpose the second row's wins must be a suffix. Thus at $c$ it wins
exactly when the hidden pair is in $L$. Both cases admit a consistent
transpose ordering, e.g. switch to row two at $b$. One may even realize
this with common numeric keys by a perturbation of magnitude below
$1/4$ on tied columns.

Choose the side fairly and a uniform distinct pair on that side. Fix
the coins and follow answers assuming all non-$w$ columns are ordinary.
The first $t=\lfloor h/8\rfloor$ probes touch at most $2t$ indices.
Unseen pairs on either side still allow opposite answers, so a correct
procedure cannot stop there. By a union bound the probability of
touching a hidden index in that prefix is at most $4t/h\le1/2$.
Averaging over coins and inputs proves the claim. This rules out a
constant-probe local simulation. It leaves linear preprocessing, shared
work over queries, and alternative orderings open. It gives no
superlinear lower bound on reporting.

An in-memory Python check took 0.193 s for all 2,660 pairs on the two
sides for $2\le h\le20$. It checked the TM implication on every column
pair, row counts and minima, and the forced answer for each feasible
switch $a<s\le b$ to row two. The counting argument is separate.

## Other apparent matches

* N. Alon and Y. Azar, *Comparison-Sorting and Selecting in Totally
  Monotone Matrices*, [SODA 1992, 403–408](https://www.cs.tau.ac.il/~azar/),
  [author PDF, pp. 2–3, Theorem 2.1](https://www.cs.tau.ac.il/~azar/mon.pdf#page=3).
  Multiple arbitrary ranks in each row are already allowed. The proof
  binary-searches comparison switches on edges of a sparse graph.
  It charges $O(n\sqrt{s}\log n\sqrt{\log m})$ comparisons for $s$
  row-rank pairs, other computation free. Asking for every rank through
  each known quota gives $s=Q$. Even with $m=n=Q$ this formula exceeds
  linear, and the threshold problem does not supply those ranks.
* D. W. Zheng and D. Prigan, *Faster Planar Diameter using Pseudoline
  Envelopes*, [v1, 3 November 2026, §5.4, pp. 16–17](https://arxiv.org/pdf/2611.05019v1#page=16).
  Problems 1–3 are a closer comparison than the diameter theorem.
  Problem 2 returns one qualifying index in a specified interval.
  Recursing on the two intervals left after each success would use
  at most $m+2K$ queries, a useful reduction. Lemma 15 hides polylogarithms
  and [Theorem 8 and Lemma 9, p. 11](https://arxiv.org/pdf/2611.05019v1#page=11)
  distinguish point comparisons from locating crossings. Neither a
  constant-time interval oracle nor linear generic setup follows.
* C.-H. Liu, *Optimal Planar k Nearest Neighbors Queries for Additively
  Weighted Euclidean Distances and Convex Metrics*,
  [v1, 12 October 2026, §1.2, p. 6](https://arxiv.org/pdf/2610.17430v1#page=6).
  The summary of Theorem 8.5 gives expected $O(n\log n)$ construction
  and $O(\log n+k)$ per query. Its shallow ranges use planar sites
  and metric geometry. Even for known quotas the direct total includes
  $(m+n)\log n$.

## Scope and remaining checks

On 17 December, OpenAlex returned 6 and 7 citing records for
[.88](https://openalex.org/W3114000715) and
[.89](https://openalex.org/W3116960575) respectively. These sets overlap
earlier searches. Additional all-year searches returned the following
counts after retrying the halfplane query.

| Search expression | Records |
| --- | ---: |
| "totally monotone" AND ("pseudolines" OR "pseudo-lines") | 7 |
| "totally monotone" AND ("selection" OR "reporting") AND "Chan" | 22 |
| "totally monotone arrays" AND "selection" | 9 |
| "halfplane range reporting" AND ("presorted" OR "sorted" OR "offline") | 8 |

Undermind basic searches screened 35 titles each for pre-2021 levels
and envelopes, pre-2021 monotone matrix selection, 2021 onward batched
halfplane reporting, and 2021 onward TM matrix searching. The last two
sorted the bounded candidate pool by recency. A fifth screen took 35
citations of Agarwal–Sharir under duality and sidedness terms. No
exhaustiveness follows from these overlapping lists. Some OpenAlex
requests returned HTTP 429. A retry recovered the
[MFCS 2026 bottleneck-path paper, PDF pp. 5–7](https://drops.dagstuhl.de/storage/00lipics/lipics-vol386-mfcs2026/LIPIcs.MFCS.2026.31/LIPIcs.MFCS.2026.31.pdf#page=5).
It uses a dynamic planar halfplane structure, with logarithmic query
costs and amortized squared-logarithmic deletion costs. The discrete-envelope conflict lists cited on
[Chan p. 1472](https://par.nsf.gov/servlets/purl/10300143#page=8) and
faster batched dual comparisons deserve further scrutiny. No independent
audit of the complete candidate proof or formal verification here.

Checked the fixed round-seven inputs on the worktree based at 35c9a2f. Chan's NSF PDF
matched the [round-four hash](ROUND4_PRIOR.md). Other inspected versions
are pinned below by SHA-256. No paper files are included.

~~~text
Agarwal–Sharir  6d7c8037e3fe4ae490c8afdfd9c3cb13f5558043b36b4ce6b53ac55eab6e9d25
Alon–Azar       4ebdaea08f2f9a4d76bf841addd6a2ab8914619641ced3dd4aa1233ef55094c6
Zheng–Prigan    e059f9d9a29aa905a8b2841ffe266b927a92252c2204e8ec3f3f6c3fcdcf3d8f
MFCS 2026.31    b43f72b7d986a2a1ac8ec02c270a55f99a737d2437a96eec9b7ca16a590c994b
Liu             529b7c4352f74583492c0b5b881b5c0c241f6dd68c68249589f4e7eb13437640
~~~
