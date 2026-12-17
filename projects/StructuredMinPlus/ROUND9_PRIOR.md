# Round 9 · Discrete envelopes and batched dual comparisons

17 December 2026 · [Round 8](ROUND8_PRIOR.md) · [Manuscript](paper/reporting.tex)

**Finding.** The closest same-model reporting bound I verified remains
[Chan, SODA 2021, Theorem 4.1](https://par.nsf.gov/servlets/purl/10300143#page=11).
The target is expected $O(m+n+K)$ total work for all hits in a complete
one-way totally monotone matrix. The row orders are accessible by comparison.
A test reveals whether one entry belongs to its row's unknown initial segment.
Neither geometric crossings nor dual order queries are given. The checks
below leave priority open.

## Which envelope result does Chan credit?

[Page 1472](https://par.nsf.gov/servlets/purl/10300143#page=8) credits
reference [32] for the randomized divide and conquer for **minima**. Chan
quotes expected $O(n(1+\log\lceil m/n\rceil))$ for a discrete lower envelope
of pseudolines. This is a bound for the envelope representation. Expanding
one winner per row can add $O(m)$. Chan explicitly distinguishes the easier
conflict lists there from his use of threshold reporting to build conflict
lists for Monge staircases. Theorem 3.1 on this page uses translations
and transposition. [Page 1482](https://par.nsf.gov/servlets/purl/10300143#page=18)
also describes [32] as sampling columns and using binary searches.

* D. L. Millman, S. Love, T. M. Chan and J. Snoeyink,
  [Computing the Nearest Neighbor Transform Exactly with Only Double Precision](https://doi.org/10.1109/ISVD.2012.13),
  ISVD 2012, 66–74. The [indexed abstract](https://openalex.org/W2055701045)
  describes one nearest black pixel per pixel in linear image size.
  [Millman's bibliography](https://millman.us/docs/millman.bib) also lists
  Chan, Millman and Snoeyink's earlier FWCG 2009 note on discrete Voronoi
  diagrams and post office queries, pp. 33–34. The ISVD full text and the
  workshop note remain unchecked. The envelope attribution above rests
  on Chan's own description.
* [Millman's 2012 UNC dissertation](https://doi.org/10.17615/2w96-2x05)
  gives expected $O(U^2)$ for a $U\times U$ grid and expected
  $O(n\log(Un))$ construction for $O(\log n)$ post office queries,
  according to the [deposited abstract](https://api.datacite.org/dois/10.17615/2w96-2x05).
  The repository PDF failed to load. These bounds concern nearest sites.
* [Shen, arXiv 2612.12944v1, p. 1](https://arxiv.org/pdf/2612.12944v1#page=1)
  also uses the term discrete lower envelope. Its stated $O(n)$ setup and
  $O(\log(2n))$ full queries concern the rightmost minimizer of $Y_i-sx_i$
  on an integer grid and its winning slope interval. Asking $m$ such queries
  gives $O(n+m\log(2n))$ and still only one winner per query.

A simple extension illustrates the gap. Split the columns into halves and
send each row with a qualifying minimum to both children. Run a fresh linear
matrix search scanning each child's columns. For $m=n=2^d$, entries
$|i-j|$ and threshold zero, every node has a hit, so these scans cost
$\Theta(n\log n)$ for $K=n$. This example concerns that extension only.
It does not lower-bound algorithms that reuse conflict lists.

## Does the duality literature already pay for the batch?

Agarwal, Ezra and Sharir,
[Semi-Algebraic Off-Line Range Searching and Biclique Partitions in the Plane](https://doi.org/10.4230/LIPIcs.SoCG.2024.4),
SoCG 2024. See [§2.2, pp. 4:6–7](https://drops.dagstuhl.de/storage/00lipics/lipics-vol293-socg2024/LIPIcs.SoCG.2024.4/LIPIcs.SoCG.2024.4.pdf#page=6).
For $m$ points and $n$ constant-complexity semi-algebraic arcs crossing a
slab, each pair meeting at most once, they explicitly describe constant-time
dual order and intersection queries **after** an $O^*(m^2+n)$ arrangement
sweep. Their $O^*$ hides subpolynomial factors. The sweep supplies the
representation used for conflict-list updates.

[Lemma 4, p. 4:8](https://drops.dagstuhl.de/storage/00lipics/lipics-vol293-socg2024/LIPIcs.SoCG.2024.4/LIPIcs.SoCG.2024.4.pdf#page=8)
states expected $O(m^2+n\log m)$ time for a biclique partition of above-arc
pairs. Expanding the disjoint products adds $O(K)$ work. Even ignoring
geometric access, this displayed bound exceeds linear for $m=n=K$.
The more general Theorem 1 includes an $m^{2/3}n^{2/3}$ term. These
statements use the conference version. I did not verify changes in the
[journal version](https://doi.org/10.1007/s00454-025-00792-9).

## A conditional batch construction

The following deduction sharpens [the local obstruction](ROUND8_PRIOR.md).
Suppose the $K$ distinct hits are already listed. For any **offline** list
of $q$ comparisons of original rows at prescribed columns, a compatible
transpose order can be evaluated deterministically in $O(m+n+K+q)$ time
and words on a RAM with word-sized array indices and counting sort.

Write $h_i(c)$ for a hit bit. At column $c$ order rows by decreasing
lexicographic order of $(h_i(c),h_i(c-1),\ldots,h_i(1))$, breaking ties by
smaller row ID. Hits precede misses. For $i<j$, a column $x$ hitting only
$j$ among the pair cannot precede a column $y$ hitting only $i$. Otherwise
$y$ beats $x$ in row $i$ and loses in row $j$, contradicting total
monotonicity. Hence $j$ beats $i$ at $c$ exactly when some $x\le c$ hits
$j$ alone. Its wins form a suffix, as required.

For each row list its hit positions $x$ in decreasing order as symbols
$m+x$, followed by the unique terminal $m+1-i$. Concatenate the lists.
At $c$ start the suffix of row $i$ at its largest hit position at most
$c$, or its terminal. Larger suffix rank wins. The largest differing hit
determines the first mismatch. The terminals rank below all hit symbols
and break ties before any following row can matter.

Bucket hits by column. Compress occupied column IDs in increasing order
before encoding, giving an alphabet of size at most $m+K$. Build the lists
with a descending sweep. Construct and invert the suffix array in linear
time by [Kärkkäinen, Sanders and Burkhardt, Theorem 1, author PDF p. 7](https://www.cs.helsinki.fi/u/tpkarkka/publications/jacm05-revised.pdf#page=7)
([journal record](https://doi.org/10.1145/1217856.1217858)). Bucket queries
by column. Sweep upwards starting with pointers at the terminals, moving
each hit row's pointer back one symbol before answering that column's
queries. Every hit moves one pointer once.

This construction takes the sought output as input. It supplies neither
a way to discover the hits nor the same bound for arbitrary online
queries. Whether a reporter can obtain just the dual comparisons it needs
from the original oracles at this total cost remains open here.

**Finite check.** Enumerate all binary masks, rejecting a later-row-only
hit followed by an earlier-row-only hit for any row pair. For every
remaining mask and column, compare direct suffix sorting against stable
sorting of the previous order with hits first, starting in row ID order.
Check each pair against the existential test above. Python 3.14.7 took
2.096 s in memory. The valid counts for $3\times4$, $3\times5$, $4\times4$
were 1,888, 10,304 and 16,927. All 583,464 comparisons agreed. This checks
the encoding and sweep. The time bound relies on the cited suffix algorithm.

## Search limits and pins

OpenAlex returned three [citations of Millman et al.](https://api.openalex.org/works?filter=cites:W2055701045&per_page=30)
including both Chan papers ([second bibliography, item 37](https://par.nsf.gov/servlets/purl/10300146#page=13))
and the dissertation. I screened 46 [Agarwal–Sharir citing titles](https://api.openalex.org/works?filter=cites:W1966069213&per_page=100).
Additional exact phrase conjunctions returned 17 records for “dual pseudolines”
and “ordering”, three for “conflict list” and “totally monotone”, and seven
for “pseudolines” and “range reporting” from 2021 onward. Coverage overlaps
and full-text indexing is incomplete. Undermind returned no results due
to its free quota. No paid search ran.

Base a088be5. The two NSF copies match the round-four sources. SHA-256
for the versions consulted in memory follows.

~~~text
NSF 10300143  0cb176ceb570c11ad06d4ee9352883ff9088b40f6d96f20be6562b78c230c33e
NSF 10300146  834dcfaa01bd3f9a5246d997c2b0693d024ef72caebf51270de4cf368251e57d
SoCG 2024.4   e1f674523caf99cefa4c73c2d9b9994eeb5630a52348844a478171759753a2e3
2612.12944v1  f3745cea9a2f1989264f5b325824841d33141492a745c074f015fdf9e90cdf10
DC3 author    1eeb1c8767769c73b5d1776e54a0257bacfd7ab657f3f68743a987239aa0e882
~~~
