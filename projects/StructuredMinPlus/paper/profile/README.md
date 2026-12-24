# Adaptive selection in totally monotone matrices

Research manuscript for independent review, with authorship pending.
OpenAI Codex generated the research reasoning, code, experimental
analysis and writing. See the disclosure in scope.tex. No human author
has independently established these claims. The files record work in
progress. They provide no evidence of acceptance, priority or personal
authorship.

## Reading and building

The entry point is rank.tex. It imports all text, references and four
TikZ drawings locally. No executable code or bibliography processor is
required during typesetting. Unpack into a fresh directory. For the
single-column article, use a TeX environment without fcs.cls and run

~~~sh
tectonic rank.tex
~~~

Alternatively run xelatex twice, repeating until the references settle.
A first run can require installation of standard TeX packages. The PDF
file name is rank.pdf in either format. Do not mix auxiliary files from
the two builds.

To reproduce the two-column layout obtain the 2026 Research Article
LaTeX package from the
[FCS publisher](https://journal.hep.com.cn/fcs/EN/download_templates).
Use a second copy of this source directory. Add the publisher's fcs.cls
and figures/logo.pdf in their original relative locations, then run the
same command. The source chooses the class if it is present anywhere
on the TeX search path. The publisher's files are excluded from the
source archive. A later template may require changes. The layout and
logo do not indicate journal approval.

The title block identifies a research draft. Do not add names, dates,
funding, biographical details or claims of approval without verifying
them. The optional researchers.example shows the local syntax for
researchers.tex. Keep any identifying file private. Check the
[author instructions](https://journal.hep.com.cn/fcs/EN/guidelines)
and applicable research integrity rules before any editorial use.

## Review map

| Files | Question |
| --- | --- |
| intro.tex | Which cost is for a class of inputs and which depends on one input? |
| sweep.tex, batches.tex | Can a wrong guess pass with an incorrect prefix? How deep can one round go? |
| chains.tex | Do the aligned requests inherit the order and variation of the unknown counts? What is the precise dummy model? |
| variants.tex | How do threshold counting and checking differ from search? |
| tails.tex, direct.tex | Why do two completed orders suffice and what is the cost of materializing both tails? |
| index.tex | How many blocks are split when many adjacent pairs expire at once? |
| partial.tex | Why does a short list need protection from a long gap elsewhere? |
| lower.tex, counts.tex | Which alternatives keep the promise? Does the value, the count vector or just a threshold count change? |
| checks.tex | What was enumerated, and what is being measured in each table? |
| scope.tex, references.tex | What remains conjectural or unverified? Which published algorithms are inputs? |

The separate computational supplement includes the test drivers and
the public-domain latitude sample. Its README is PROFILE_REPLAY.md in
the source tree. The commands below run in that supplement.

~~~sh
python -B -S replay_profile.py
python -B -S replay_profile.py --full --tables
~~~

The sorting adapter checks the reductions. It does not implement
Chan's geometric prescribed-rank algorithms. The slower direct methods
are executable with individual entry access. The auxiliary Lean results
cover selected steps, leaving the full algorithms and time analyses for
mathematical review. An earlier public manuscript on reporting, cited in
the paper, is separate. Neither the source archive nor the license is
an instruction to publish this draft.
