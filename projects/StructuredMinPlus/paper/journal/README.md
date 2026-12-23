# Output-sensitive search in totally monotone matrices with linear workspace and logarithmic randomness

Research Article working draft. The author list, affiliations, funding, competing interests and contribution statements have not been determined. The disclosure in scope.tex records material assistance with algorithms and proofs. No claim of independent peer review, formal certification of the main bounds or priority is intended.

The [earlier public working draft](https://github.com/Anchen-AI4Math/ResearchMath/blob/a227f078bf23465f3f3957b858e8e2237cdb7748/projects/StructuredMinPlus/paper/reporting.tex) and accompanying code are available at a fixed revision of the Apache-2.0 ResearchMath repository. The expected-time bounds for complete matrices and the short reporting seed already appear there. See Sections 1, 2 and 4 for the overlap. Retain that disclosure and check editorial rules on public working versions.

## Build the manuscript

The complete source consists of search.tex and its twelve included files. Compile from their directory. No external figure files or BibTeX pass are needed for the standalone version. With Tectonic and the standard bundle available, use

~~~sh
tectonic search.tex
~~~

The default format without the publisher's class is the standard article class. For the Frontiers of Computer Science layout, obtain the [official 2026 LaTeX template](https://journal.hep.com.cn/fcs/EN/download_templates). Place fcs.cls next to search.tex and its logo at figures/logo.pdf, using the original names. Compile in a private staging directory. These publisher assets are omitted from this distribution. Figures in the manuscript use editable TikZ code. Consult the current [author instructions](https://journal.hep.com.cn/fcs/EN/guidelines) for final figure formats and front matter.

The file researchers.example documents the author hooks. Copy it to researchers.tex in a private staging directory only when genuine contributor information is available. The driver loads that file if present. Verify all declarations and replace the in-progress sentence in the AI disclosure only after actual review. Do not invent editorial dates, article numbers, funding or author approval.

## Review map

| Source | Content to check |
|---|---|
| intro.tex | Strict comparison conventions, primitive costs, output and bit model |
| report.tex | Two boundary rows, removal of all winning columns, fixed-list gaps and the uniform envelope |
| space.tex | Shared polynomial, the 32n cap, deterministic groups of possible intervals, two kinds of exception and optional deterministic start |
| selection.tex | Five-wise independent trial coordinates, the first turn to a second child and capped quota batches |
| global.tex | Tall matrices, block sampling, inclusive rank intervals and the deterministic fallback |
| limits.tex | Indistinguishability, the restrictions of the random-bit lower bound and the affine counterexample for three-wise independence |
| verifier.tex | Deterministic one-pass verification, marked stops, early rejection and the minimum excluded key |
| intervals.tex | Partial inputs, rectangular partition, the expected number of quota visits and the row exponent |
| hierarchy.tex | A second interval bound, discrete runs, conflict moments, backward queries, pairwise independent depth seeds and the partial-width charge |
| restart.tex | Walk amplification, protected first tape, geometric budgets and one final replay |
| scope.tex | Inherited orders for blanks, strong orderings, min-plus witnesses, checks and limitations |
| references.tex | Bibliography in citation order |

The companion software package contains its own README with replay commands, generator contracts and the exact scope of the optional Lean checks. The title and abstract give the proposed bounds. Experimental numbers describe the tested code and inputs only.
