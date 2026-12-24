# Deterministic selection in totally monotone matrices

Research manuscript for independent review, with authorship pending.
OpenAI Codex generated the research reasoning, code, experimental
analysis and writing. See the disclosure in scope.tex. No human author
has independently established these claims. The files record work in
progress. They provide no evidence of acceptance, priority or personal
authorship.

## Reading and building

The entry point is select.tex. It imports all text, references and five
TikZ drawings locally. No executable code or bibliography processor is
required during typesetting. Unpack into a fresh directory. For the
single-column article, use a TeX environment without fcs.cls and run

~~~sh
tectonic select.tex
~~~

Alternatively run xelatex twice, repeating until the references settle.
A first run can require installation of standard TeX packages. The PDF
file name is select.pdf in either format. Do not mix auxiliary files from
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
| intro.tex | Which bounds depend on the input, and which are for a class? |
| histories.tex, centers.tex | Which comparisons persist? Can a reference outlive its membership? |
| partition.tex, cost.tex | Why can two exchanges restore progress, and why are the same crossings counted only a constant number of times? |
| online.tex | Which information must be known ahead of time? How are expired pairs charged? |
| adaptive.tex, sweep.tex, batches.tex | Can a wrong guess pass with an incorrect prefix? How deep can a round go? |
| early.tex | What ensures every hidden entry is counted correctly? |
| chains.tex, variants.tex | How do ordering constraints survive intermediate requests? What is assumed of the dummy columns? |
| lower.tex, rowlower.tex | Which changes keep the rank and depth ceiling, and which change the answer? |
| parity.tex | Can two inputs agree on every supplied datum and still require opposite answers? |
| checks.tex | Which operations were implemented and what does each table measure? |
| scope.tex, references.tex | Which dependencies and results need independent review? |

In the source tree, sweep.tex and lower.tex are shared with the
profile manuscript. The source archive includes both locally. The
separate computational supplement reproduces the experiments.

~~~sh
python -B -S replay_deterministic.py
python -B -S replay_deterministic.py --full --tables
~~~

No pseudoline construction or geometric selection oracle is needed
for execution. The level bound is an external theorem used by the
analysis. The Lean files cover selected statements. The earlier
public manuscript cited in the paper studies reporting, a different
output. The license is not an instruction to post or submit this
draft.
