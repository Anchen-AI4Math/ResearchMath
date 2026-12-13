# Validation record · 13 December 2026

Windows x86_64 at [4d6075a](https://github.com/Anchen-AI4Math/ResearchMath/commit/4d6075a765f4c8a2e08dd776c74c3354e690d9e4).
Lean 4.36.0, Mathlib fc4f59e577feb1a4956671bc04ac18aaaf8cd842.
Two Lean threads. Existing matching dependency caches were used.
Peak RAM was not measured. [Cold replay log](evidence/windows-cold.log)
and [Linux CI](https://github.com/Anchen-AI4Math/ResearchMath/actions/runs/49077622238).

|Command or stage|Exit|Observed result|
|---|---|---|
|python scripts/verify.py --cold --pack|0|137.51 s including tests and checks|
|lake build after removing the project build directory|0|25.24 s|
|lake env lean -DwarningAsError=true on Tests and Examples|0 each|Four API/test files and three applications|
|lake env lean scripts/Audit.lean|0|99 declarations, only the three permitted standard axioms or subsets|
|lake env python scripts/independent.py|0|Default kernel replay plus Nanoda, 5,301 exported declarations. One printer diagnostic about axioms, zero type errors|
|python scripts/index.py --sync check|0|Nine curated theorem entries matched exactly|
|python scripts/pack_windows.py|0|Archive members compared byte for byte|
|lake env python scripts/demo_solver.py|0|[HiGHS candidate and Lean replay](evidence/solver.log)|

The optional SciPy demo uses x ≤ 0 and −2x ≤ −1. Weights (2, 1)
produce 0 ≤ −1. The solver proposes weights, the converter serializes
fractions and Lean checks them against independently written constraints.
Run after lake build with SciPy available. Neither SciPy nor an LP library
is required to build ResearchMath.

The public archive and a second Git checkout both yielded the same
research/imports.json (SHA256 f621e34f41d2e539ff8bf4a23037ff2b14a95adcc9530e4ea347e5957f3a776d).
1,134 Lean files, 10,455,131 LF-normalized bytes. The ten candidate entries
are file-level analyses. The two legacy RUP filenames are absent at this pin.

## Reproduction caveats

Earlier Linux attempts failed at shallow local Git resolution and direct
module replay (exit 139). Current CI imports a published head SHA and
replays proof closures from Lean export. The local Lean4Lean binary reported
an incompatible olean header, so the independent checker is Nanoda. Windows
Lake pack failed decoding verbose tar output. Quiet packaging and a full
file comparison passed on a fresh project run. The SHA in the log identifies
that local artifact only. No release, scheduled upgrade, full dependency
rebuild, private research data migration or external certification is claimed.
