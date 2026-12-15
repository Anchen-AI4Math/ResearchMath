# M0 log · 2026-12-15

Branch m0/bitdp from 916c9042a63d5314bacc5c42ed8c170d3aef6669.
Mathlib fc4f59e577feb1a4956671bc04ac18aaaf8cd842 was inspected first.
Its Data.BitVec delegates the relevant facts to core. This experiment
uses only Init.Data.BitVec.Bitblast. All test strings are generated
with standard-library Python, seed 20261215. No external datasets.

Run from projects/VerifiedBitDP at this PR revision on Windows x86-64.

```sh
python -B pilot.py
lean -DwarningAsError=true Boundary.lean
```

CPython 3.14.7 reported 1.391 seconds inside tests. Lean 4.36.0
(611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9) took 1.451 seconds with
LEAN_NUM_THREADS=1. Both exited 0. Local #print axioms reported propext
for cell, propext and Quot.sound for xh_bit, and those plus Classical.choice
for carry_eq_mh and inject_xh. The file is outside the library root. Earlier
elaboration failures concerned Bool.atLeastTwo qualification and decidable
equality simplification. Both were fixed before recording the successful run.
[Results](RESULTS.md) distinguish tests and local proofs.
