# Prior work for deterministic selection in totally monotone matrices

Review snapshot, 24 December 2026 UTC. This is an internal reading
record prepared by OpenAI Codex. Full-text checks, bibliographic
checks and proposed results are distinguished below. This record
does not establish priority. No outside reviewer was involved.

## Claims to compare

The convention here is that a win by a later column persists down
the rows. In papers using the opposite convention, reverse the column
indices before comparing statements. A value, the identity of a
column, a count, a list of all selected positions and verification
of a proposal are different tasks. In particular one cannot infer
a total time bound from a count of comparisons alone.

| Source inspected | Prior result or ingredient | Question about this draft |
| --- | --- | --- |
| [Mansour, Park, Schieber and Sen, earlier version](https://www.osti.gov/servlets/purl/5241353), SAND-91-2039C, §6, pp. 13–14, Theorem 3, and [1993 journal metadata and abstract](https://doi.org/10.1142/S0218195993000087) | Approximate row medians were known. The early version compares ranks in the two halves of the columns, finds a transition between rows and calls matrix search in submatrices. Section 4 also treats exact selection. | Lemma 2 uses incident inversions between endpoint orders to retain at most 36 row intervals with a column on each. A witness can survive departures from its class. Test the reuse in the shrinking classes and the reduction to exact ranks. Do not claim the concept of approximate medians. |
| [Alon and Azar](https://www.cs.tau.ac.il/~azar/mon.pdf), §2, Theorem 2.1 | A sparse comparison graph supports multiple selections. The theorem is stated in comparisons. | The draft must pay for constructing and updating every data structure, for finding the pivot, and for grouping and enumerating the requests. |
| [Agarwal and Sen](https://www.cse.iitd.ac.in/~ssen/journals/selmono.pdf), J. Algorithms 20, 1996, §2, Theorems 2.5 and 2.6 on p. 590, [DOI](https://doi.org/10.1006/jagm.1996.0028) | A decomposition into implicitly stored nondecreasing lists already gives deterministic global and prescribed row selection. | The proposed change concerns worst-case cost, using partial order in each window, and adaptivity. The task of selecting unrelated ranks in different rows is old. |
| [Chan, SODA 2021](https://doi.org/10.1137/1.9781611976465.89), [public full text](https://par.nsf.gov/servlets/purl/10300146), §2 including Lemma 2.1, Corollary 2.1 and the derandomization discussion | Extreme-key structures, a smaller-part split and groups with a common history are prior ingredients. The randomized incremental procedure for few rows is identified as a difficulty. | Does ordering classes of equal weight by their most recent difference avoid the incremental random order? Does selection take only logarithmically many additional thresholds per rank, even with a reference that has left its class? |
| Chan, Theorems 3.1, 3.3, 3.4 and 3.5 | In expectation and up to polylogarithms the nonlinear terms are (mnK)^(1/3) and (m²n³q)^(1/5) in the respective cases. | The new exponents for arbitrary or shared ranks are the same. Theorems 1 and 2 propose deterministic worst-case and adaptive total times. Theorem 3 uses both ends and a depth profile of the unknown final counts. No uniform speedup in measured time follows. |
| Chan, Lemma 3.2, PDF p. 10, printed p. 1492 | For n pseudolines the number of vertices on levels q−s through q+s is O(n q^(1/3) s^(2/3)) for 1 ≤ s ≤ q. | The draft applies this external bound to a completed simple wiring diagram with s = 4b when q > 8b. At small q the elementary charge suffices. Algorithms never need the diagram. Neither the ordinary arbitrary-rank bound nor the general profile bound uses this level theorem. |
| [Kaplan, Kozma, Zamir and Zwick](https://doi.org/10.4230/OASIcs.SOSA.2019.5), §4.4, Theorem 11, p. 5:15 | Row-sorted input with direct access to ranked positions, k ≥ 2m. Growing blocks, guessing, checking a boundary and an output-dependent sum of logarithms. | Here the raw rows need not be sorted. Access to a row rank is a subproblem. The two endpoint counts and dyadically aligned requests have to control their joint cost even in unsuccessful trials. |
| Chan, §4 and Theorem 4.1 | A reduction from incidences gives a matrix access lower bound for ranking and selection, for K at most mn divided by a constant. | Theorems 4, 8 and 9 track fixed ranks, depth ceilings and strict integer Monge slack. Theorem 10 changes positions by swaps of existing keys, with the entire sorted list disclosed. A proof that only perturbs the maximum selected value cannot prove that one-bit statement. |

In the cube root term K is respectively the sum of counts, the sum of ranks, or
the global rank. The common-rank fifth root uses q, not the sum.
The [companion article](https://doi.org/10.1137/1.9781611976465.88)
on partial matrices is a separate paper. It is not the source of
the numbered Chan results here.

## Scope of use

* The level bound is used in precisely Chan's stated form. The
  [Dey](https://doi.org/10.1007/PL00009354) and
  [Tamaki and Tokuyama](https://doi.org/10.1007/s00453-002-0999-9)
  journal titles, authors, pages and years were checked against
  bibliographic records. In particular the author is Hisao Tamaki.
  Full proofs in those two original articles were not audited.
* For balanced trees the [conference article](https://doi.org/10.1145/2935764.2935768)
  and the public [expanded text](https://arxiv.org/abs/1602.02120)
  have different titles. Lemma 1 on p. 7 of the expanded text treats
  AVL join. The logarithmic method for insertions is classical
  [Bentley and Saxe](https://doi.org/10.1016/0196-6774(80)90015-2).
  We use positive and negative blocks and charge all their queries.
* The [public project draft](https://github.com/Anchen-AI4Math/ResearchMath/blob/a227f078bf23465f3f3957b858e8e2237cdb7748/projects/StructuredMinPlus/paper/reporting.tex)
  of 17 December 2026, revision a227f07, also concerns selection.
  It reports qualifying positions, including the first k positions
  in the global problem, using sampled reporting. Space and output
  requirements differ. Disclose the draft, code and license to an
  editor and compare the full texts before considering submission.
* The Natural Earth input is a separate public-domain sample. See
  [BAND_DATA.md](BAND_DATA.md). This document links to papers for
  reading. No source PDFs are part of the software or paper archive.

## Search limits and follow-up

Searches covered totally monotone matrix selection, monotone array
ranking and medians, pseudoline levels, adaptive query order,
kinetic order maintenance, Monge submatrix queries, sorted lists,
and variants of geometric range searching. Methods included
Undermind, author bibliographies, OpenAlex, Crossref, publisher
records, the NSF public archive and OSTI. Duplicates by version and
similarly named monotone-array problems require manual checking.

The Undermind citing-paper search for Chan's .89 article returned
six records. The corresponding OpenAlex snapshot included those
six topics and two additional thesis records. Indexed topics were
partial matrix minima, dynamic monotone programs, semialgebraic
range problems, dynamic geometric connectivity, geometric graph
diameter and planar diameter via pseudoline envelopes. Other
nearby results screened include [Wang's partition tree](https://arxiv.org/abs/2507.01775)
and [Zheng and Prigan](https://arxiv.org/abs/2611.05019).
These checks include title and abstract screening. A citing record
is not evidence of a matching algorithm. Coverage of theses, recent
proceedings, online drafts and non-English work is incomplete.

The search did not identify a previously stated match to the exact combination
of time, access model, memory and error guarantees in the table.
Check the individual ideas independently too. A new combination is
not by itself evidence of a sufficient contribution. A specialist
should check the dynamic selection step, the deterministic use of
the multiple-level estimate, the promise class in each lower bound
and any unpublished improvements before making a priority claim.

## Source fingerprints

The SHA-256 digests identify the consulted copies, which may change
at the original hosts. They are not certificates of the claims.

| Source | SHA-256 |
| --- | --- |
| Chan .89, NSF | 834dcfaa01bd3f9a5246d997c2b0693d024ef72caebf51270de4cf368251e57d |
| Mansour et al., OSTI | 3d895347398ff9296961cdb43c547c0d850208964c39200f38406621689fbee5 |
| Agarwal and Sen, author copy | 51458569656d0cebad39d22c498dce702e312a7360c6ac1a26e9e041de3f8697 |
| Alon and Azar, author copy | 4ebdaea08f2f9a4d76bf841addd6a2ab8914619641ced3dd4aa1233ef55094c6 |
| Kaplan et al., Dagstuhl | d5f33208aba1a02c23db8c0aeec28fe85230ac4f01810b6bb890dca01502d47e |
| Blelloch et al., preprint | b5f83ffaa60adb1812812ba6f59735f81d22e324d75377d35df2ef51568d3e82 |
