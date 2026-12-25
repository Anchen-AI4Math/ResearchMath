# Exact query costs for the matched pairs

This [two-page research note](paper/deterministic/exact.tex) studies the
publicly specified family of [Theorem 10](paper/deterministic/parity.tex)
in the [deterministic selection draft](paper/deterministic/README.md).
Compile the note on its own with Tectonic. It is separate from the paper.

For a group of length 2s − 1, the mean time to see s copies of one
symbol is 2s²/(s + 1) under uniform sampling without replacement from
a word of weight s or s − 1. With public wiring, the sum of these means
is the optimal worst-input expected number of probes for zero error.
The note also gives a common optimal strategy for every tail probability.
The bounded-error lower bound in the paper concerns a different guarantee.

Run `python -B -S check_exact.py` in this directory with assertions
enabled. The script uses the two matrix constructors and a separate
subset recurrence on cell values. It checks 28 families of 424 matrices
in total at 116 budgets, 11 abstract products at 71 budgets, and
250,952 individual words counting complements. Five malformed lengths
are rejected. The large examples use group lengths, without constructing
or enumerating the large matrices. On the 2048-square example the degree,
zero-error mean and deterministic worst depth are 295, 367 and 403.

## Local verification on 25 December 2026

The source baseline is `f1961373e54423f6ef058dde146f9ae69e83a677`.
The note and its script were added after this baseline. CPython 3.14.7
on Windows x64 took 1.144 s for the note in the project and 0.678 s
with the script added to a fresh extraction of the earlier supplement.
Tectonic 0.17.0+20260731 produced two pages. Times are observations.

The earlier full run of `python -B -S replay_deterministic.py --full --tables`
passed 14 drivers in 3674.685 s. Its 23 table rows were checked against
both layouts. A fresh quick replay passed all 14 drivers in 15.774 s.
The earlier run rejected 537,514 incorrect transfers with valid totals.
The project-wide `python -B -S audit_lean.py --nanoda` replay checked
314 theorem declarations in 17 files in 72.896 s with Lean 4.36.0,
commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`. The default kernel
accepted the exports. Nanoda reported no typechecking errors and an axiom
printing error on each module. Lean axiom reports were checked separately.
The smaller standalone supplement contains nine of these modules.

OpenAI Codex generated the arguments, implementation, checks and text.
The note has no Lean proof. The checks do not certify the manuscript,
the geometric realization, originality or publication eligibility.
Human verification and authorship are unresolved.
