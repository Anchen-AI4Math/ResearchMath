# Prior work and sources · 2026-12-15

Screened titles, abstracts and metadata by semantic searches for split-and-list, Hamming closest pair, parameterized reductions, verified RAM algorithms and mechanized reductions. Read the pinned machine definitions directly. This initial screen leaves full-text comparison open.

* [Williams, A new algorithm for optimal 2-constraint satisfaction and its implications](https://doi.org/10.1007/978-3-540-27836-8_101) is the split-and-list reference. [Alman and Williams, FOCS 2015](https://doi.org/10.1109/FOCS.2015.18) study Hamming nearest neighbors and dimension-sensitive algorithms. [Chen and Williams](https://arxiv.org/abs/1811.12017) relate low-dimensional OV to inner product and other problems. We use an elementary three-bit encoding, with no claim that its exact bit order appears in those papers.
* [Anastasiadi et al.](https://arxiv.org/abs/1902.05529) already study parameterized fine-grained reductions. The relevant benchmark is preservation of quantitative improvements, including dimension restrictions.
* [Gäher and Kunze](https://doi.org/10.4230/LIPIcs.ITP.2021.20) formalize polynomial reductions in Coq. [Kreuzer and Nipkow](https://arxiv.org/abs/2306.08375) verify lattice reductions in Isabelle. [Senellart and Gnatenko](https://arxiv.org/abs/2609.18261) report 73 Lean completeness results via first-order reductions. [Firsov](https://arxiv.org/abs/2610.38616) already reports verified instruction counts, word sizes and a proof-preserving translation to RAM. The last two are 2026 preprints. Neither composition alone nor counting instructions establishes novelty.
* [Mathlib Reduce](https://github.com/leanprover-community/mathlib4/blob/fc4f59e577feb1a4956671bc04ac18aaaf8cd842/Mathlib/Computability/Reduce.lean) uses computable maps. The required time and address constraints need extra structure.
* [3SUM EndStatement](https://github.com/Anchen-AI4Math/3sum/blob/0c6cfff904fce422ccef62617faff4a468673589/results/2026-10-15_1p960614/proof-source/Submission/EndStatement.lean) and [Steps](https://github.com/Anchen-AI4Math/3sum/blob/0c6cfff904fce422ccef62617faff4a468673589/results/2026-10-15_1p960614/proof-source/Submission/ThreeSumApsp/Machine/Steps.lean), © 2026 Anthropic, PBC, Apache-2.0, [provenance](https://github.com/Anchen-AI4Math/3sum/blob/0c6cfff904fce422ccef62617faff4a468673589/results/2026-10-15_1p960614/proof-source/NOTICE). We import the first file unchanged during replay. The second has exact step composition and framing, useful once its larger dependency closure is ported.

## What motivates the test case · 2026-12-16

OpenAI's [family 378](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/lean/docs/378.md#L7-L11)
and [Lean proof source](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/lean/OAI/Algorithms/SubexponentialSAT/SqrtLogSpace/Final.lean#L74-L138)
give, for each fixed clause width $w\ge2$, one deterministic multitape
machine for exact counting and decision on canonically encoded CNFs.
With $v$ variables and $B$ input bits, the formalized time bound is
$(B+1)^{O_w(1)}2^{O_w(v(\log\log v)^2/\sqrt{\log v})}$, with polynomial
visited space. The manuscript reports a sharper bound. We inspected
the external sources without rerunning their Lean build.

For fixed width, sorting and deduplicating clauses leaves polynomially
many distinct clauses in $v$ and takes polynomial input time. The
canonical encoding then has polynomial length in $v$. The exponent is
$o(v)$ for every fixed width. This rules out conventional ETH at width
three and SETH across fixed widths. It gives no uniform guarantee for
width growing with $v$.

Our [split CNF → OV → bichromatic Hamming chain](RESULTS.md) transfers
a target algorithm back to the source, subject to the stated resource
promises. A faster CNF solver alone gives no OV algorithm in this
direction. The example tests composition independently of hardness.

[Arithmetic tensor geometry](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L76-L98)
bounds weighted wire length for tensor approximations with two errors.
It gives no direct OV running time. The [family 382 Comparator scope](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/lean/docs/382.md#L24)
explicitly excludes the general tensor bounds.

We reuse the [3SUM machine semantics and time specification](https://github.com/Anchen-AI4Math/3sum/blob/0c6cfff904fce422ccef62617faff4a468673589/results/2026-10-15_1p960614/proof-source/Submission/EndStatement.lean#L45-L70).
The encoder uses the number of bit pairs as its size parameter. Its
proof depends on neither a 3SUM solver nor a 3SUM hardness hypothesis.
An independent simulation would be needed to import a tape-machine
time bound into this RAM model.

## Fourth review · machine model

Rechecked the pinned [instruction and execution definitions](https://github.com/Anchen-AI4Math/3sum/blob/0c6cfff904fce422ccef62617faff4a468673589/results/2026-10-15_1p960614/proof-source/Submission/EndStatement.lean#L12-L58).
In particular, a fetch after the end costs one rejecting step and
branch targets are absolute natural numbers. The [two-exit rule](RESULTS.md)
is a direct simulation in this semantics. We make no priority claim for
relocation, continuation passing, or the elementary all-pairs algorithm.
