# Round 6 · offline reporting and geometric alternatives

17 December 2026 · [Target model](QUOTAS.md) · [Earlier comparisons](ROUND5_PRIOR.md)

**Decision.** The sources checked here do not directly supply either a
deterministic $O(n+mk)$ guarantee for rectangular equal requests or the
$O(n+Q\log^* n)$ expected guarantee for arbitrary positive requests.
Priority remains open. Here $m$ counts rows, $n$ columns and $Q=\sum_i q_i$.
Outputs are column IDs in arbitrary order with ties broken by original ID.

## The precise question and follow-up search

Rechecked [Chan, SODA 2021, §5.2, printed p. 1477](https://par.nsf.gov/servlets/purl/10300143#page=13).
Theorem 5.2 gives expected $O((n+Q)\log^* n)$ for the first $q_i\ge1$
entries of each row. The next paragraph explicitly asks about
$O(n+Q\log^* n)$. Its alternative bound contains $(m+n)\log^{(c)}n$
for fixed $c$. The improvement in the question matters for $Q=o(n)$.
For $Q=\Omega(n)$ the theorem already gives the target. A useful test
for the open question is $m=k=s$, $n=s^3$ and $Q=s^2$. The target is
linear in $n$ while the theorem's displayed bound contains $n\log^*n$.
The balanced test in [round 5](ROUND5_PRIOR.md) distinguishes deterministic
linear time from the published bound but cannot distinguish the two
expected bounds.

Searched OpenAlex works dated 2021 onward on 17 December using the
following queries, with counts returned by the index.

| Query | Hits |
| --- | ---: |
| "totally monotone matrices" "row selection" | 0 |
| "totally monotone" "smallest entries" "Chan" | 1 |
| "totally monotone matrices" "reporting" Chan | 8 |
| "totally monotone" "row minima" "randomized" Chan | 3 |
| "monge partial matrices" "Chan" row | 8 |
| "totally monotone" "row-wise" "selection" | 0 |

Also screened [Chan's publication page](https://tmc.web.engr.illinois.edu/pub.html)
and the seven titles returned by an [arXiv metadata query](https://export.arxiv.org/api/query?search_query=all:%22totally%20monotone%22&sortBy=submittedDate&sortOrder=descending&max_results=30).
Checked selected passages of three recent hits. [Range LIS, Lemma 2.4](https://arxiv.org/pdf/2611.40031#page=3)
finds column maxima and maximizing indices. [Lot sizing, p. 15](https://arxiv.org/pdf/2610.03277#page=15)
uses Chan for staircase Monge search. [Knapsack, p. 4](https://arxiv.org/pdf/2612.12790#page=4)
lists SMAWK among its tools. These passages give no extension to
arbitrary row quotas. Search indexes can miss work under other names.
DBLP returned no usable JSON. No comprehensive full-text review or
independent priority certification has taken place.

## What the geometric results buy

* [Agarwal and Sen, SWAT 1994](https://link.springer.com/chapter/10.1007/3-540-58218-5_2),
  publisher abstract. The vector of neighbor requests gives one
  $q_i$-th neighbor per point. [Kravets and Park](https://link.springer.com/article/10.1007/BF02090398),
  publisher abstract, item 1, do report all $k$ neighbors per convex
  polygon vertex, via their $O(k(m+n))$ matrix algorithm. A polygon
  with $n$ vertices supplies $n$ queries.
* [Chan and Tsakalidis, SoCG 2015, §1.4, item 1](https://doi.org/10.4230/LIPIcs.SOCG.2015.719)
  give deterministic planar Euclidean nearest-neighbor reporting with
  $O(n\log n)$ preprocessing and $O(\log n+q_i)$ per query. This handles
  even arbitrary quotas for affine columns $a_jx+b_j$ at tie-free queries
  with exact square roots. Take sites $(-a_j/2,\sqrt{C+b_j-a_j^2/4})$
  with $C$ large enough and queries $(x,0)$. Squared distances differ
  from column values by $x^2+C$. The total bound still includes
  $(m+n)\log n$, and the oracle gives no affine parameters. Their
  [2D shallow cutting recurrence, p. 726](https://drops.dagstuhl.de/storage/00lipics/lipics-vol034-socg2015/LIPIcs.SOCG.2015.719/LIPIcs.SOCG.2015.719.pdf#page=8)
  also charges $O(n)$ at each geometric scale down to depth $k$.
* [Agarwal, Cohen, Halperin and Mulzer, §§2.1–2.2, Lemma 2.2](https://arxiv.org/pdf/1903.10943v2#page=5)
  assume constant-time pseudo-line intersection. Their below-point query
  can be adapted to quotas by stopping after $q_i$ successive minimum
  deletions, then reinserting. The stated costs give
  $O(\log n+q_i\log^2 n)$ per positive request after setup.
  Even locating one discrete crossing can be costly in isolation.
  For two columns with entries $0$ and $+1$ through row $t$, then
  $0$ and $-1$ thereafter, all $m+1$ thresholds $0\le t\le m$
  are totally monotone possibilities. A probe has at most two answers,
  so finding $t$ needs $\lceil\log_2(m+1)\rceil$ probes in the worst
  case deterministically. This argument allows amortization across rows.

## A limitation of explicitly constructing all low levels

[Everett, Robert and van Kreveld](https://doi.org/10.1142/S0218195996000186)
give $O(n\log n+nk)$ for constructing levels 1 through $k$ of lines
(Crossref publisher abstract). Even presorted slopes cannot remove the
output cost of this intermediate construction. Set $f_j(x)=j^2-2jx$
for $1\le j\le n$. Later columns win to the right of a crossing, as
required. At the intersection of $i<j$, $x=(i+j)/2$ and
$f_r(x)-f_i(x)=(r-i)(r-j)$. Exactly $j-i-1$ lines lie strictly below
and no third line ties. Thus $nk-k(k+1)/2$ distinct vertices have
fewer than $k$ lines below. For $m=k=s$ and $n=s^2$ these take
$\Theta(s^3)$ records while $n+Q=2s^2$. The count concerns the union
of the first $k$ levels. It gives no lower bound for a single level,
implicit representations or answering only the requested rows.
