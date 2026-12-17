# Round 5 · checking rectangular row reporting

17 December 2026 · [Previous comparison](ROUND4_PRIOR.md) · [Monotone quotas](QUOTAS.md)

**Decision.** Keep the deterministic rectangular claim under review.
For the older selection method discussed below, credit the authors with
identifying all first $k$ entries. The important comparison is the work
charged for finding them. We have no basis for certifying priority,
including for any intermediate column reduction.

## A direct check of the earlier pruning method

[Mansour, Park, Schieber and Sen, public report, OSTI 5241353](https://www.osti.gov/servlets/purl/5241353)
is available independently of the [journal record](https://doi.org/10.1142/S0218195993000087).
The report bears the identifier SAND91-2039C. The PDF hash is
~~~text
3d895347398ff9296961cdb43c547c0d850208964c39200f38406621689fbee5
~~~
The following statements refer to the report version. Inspected the
extracted text of the algorithm and visually checked the scans of PDF
pages 9 and 15 to resolve OCR ambiguities.

* Sections 4–5, pp. 7–12. For $x$ blocks of rows, compute left and
  right ranks at boundary rows. For block $t$ the two crossed sums of
  these ranks give bounds $\alpha(t,j),\beta(t,j)$ on the rank of
  column $j$. Keep only $\alpha(t,j)\le k\le\beta(t,j)$ and subtract the
  number of columns with $\beta(t,j)<k$ from the target of this block.
  This latter deletion actually identifies items below the target. Their
  recurrence on p. 12 charges $O(xn\log n)$ at the split. Theorem 2 on
  [p. 9](https://www.osti.gov/servlets/purl/5241353#page=9)
  states $O((\sqrt m\lg m)(n\lg n)+m\lg n)$ time on $m$ rows and $n$
  columns. The square root covers $m$ alone.
* [Closing remarks, p. 15](https://www.osti.gov/servlets/purl/5241353#page=15)
  explicitly say the method locates earlier ranks as well. They suggest
  computing ranks with Kravets–Park row sorting, giving
  $O((\sqrt m\lg m)n(1+\lg(n/\sqrt m)))$ for $n/\lg n\ge\sqrt m$.
  The same page credits Kravets–Park with $O(k(m+n))$ **row** selection
  and separately discusses a **global** array-selection bound. Taking the
  global rank to be $mk$ cannot force $k$ winners per row. See the
  counterexample in the [fourth audit](ROUND4_PRIOR.md).
* Both proofs exploit directional persistence of comparisons. The
  distinction is concrete. The report bounds ranks of every column
  separately per block. The [candidate stack](QUOTAS.md) stores
  simultaneous witnesses for a deletion, pays for replay by that deletion,
  and retains one ordered list of at most $3Q$ columns before recursion.
  The cited report analysis does not give the latter reduction.

The [Kravets–Park journal paper](https://doi.org/10.1007/BF02090398)
was still unavailable in full. Retain [Park's dissertation comparison](ROUND3_PRIOR.md)
for the layer method. The new source above corroborates bounds and
distinguishes the sorting, global selection and row selection problems.
We have not audited every intermediate result of the journal versions.

## A test regime for claims of improvement

Take $m=k=s$, $n=s^2$ and let $s$ grow. Here $Q=s^2$ and even just
writing the output takes $\Omega(s^2)$ words of work. The following are
substitutions into upper bounds, not lower bounds on competitors.

| Method | Bound at these parameters |
| --- | --- |
| Kravets–Park row reporting | $O(s^3)$ |
| Mansour et al., Theorem 2 or the p. 15 variant | $O(s^{5/2}\log^2 s)$ |
| [Chan §5.2, Theorem 5.2](https://par.nsf.gov/servlets/purl/10300143#page=13) | expected $O(s^2\log^* s)$ |
| Chan §5.2 alternate bound, fixed positive $c$ | expected $O(s^2\log^{(c)}(s^2))$ |
| Monotone-quota argument | deterministic $O(s^2)$ |

The [single-rank result, Chan Theorem 3.3](https://par.nsf.gov/servlets/purl/10300146#page=10)
has a tilde hiding logarithms. Finding only a rank also leaves reporting
work to explain. For square equal-quota instances Kravets–Park already
matches the output size. For arbitrary demands, the explicit question on
p. 1477 asks for $O(n+Q\log^* n)$ even in expectation. A claim that
resolves this must handle every order of the requests, including a
large later request after a previous deletion.

## Scope of the forward search

Queried OpenAlex on 17 December for works citing the two Chan records
[W3114000715](https://openalex.org/W3114000715) and
[W3116960575](https://openalex.org/W3116960575), and the Kravets–Park
[conference](https://openalex.org/W1998220576) and
[journal](https://openalex.org/W3138958529) records. Screened titles
and checked selected abstracts. Examples that could be mistaken for
extensions of row reporting include

* [Linear-time discovery-matrix rows for every fixed product order](https://doi.org/10.5281/zenodo.24727668).
  The indexed abstract concerns e-values and a fixed product order.
  Its total monotonicity proof enables SMAWK in that application.
* [Dynamic Maintenance of Monotone Dynamic Programs and Applications](https://doi.org/10.4230/LIPIcs.STACS.2023.36).
  The abstract exploits monotonicity **within** rows for approximate
  dynamic programs.
* [Faster Planar Diameter using Pseudoline Envelopes](https://arxiv.org/abs/2611.05019).
  The farthest-vertex structure in Theorem 2 and §5.5 is for planar
  distances. Its output specification is different from row quotas.

None of those stated results supplies the needed reduction. A forward
index can miss preprints, duplicates and independent work under other
names. This was a targeted follow-up, not an exhaustive search or a
verification of who was first. No external paper or solver output is
included.
