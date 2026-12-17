# Lean experiments

Keep shared proofs under the existing ResearchMath root once reviewed. Start local
experiments under projects/<name>/, record imports and build commands and test
failure cases. A stand-alone file is outside scripts/Audit.lean. Report its own
axioms explicitly. Before promoting a module add a root import, tests and index
entries, then run the [verification protocol](../../docs/VERIFICATION.md).

The pinned Mathlib tree includes SimpleGraph.Clique, Combinatorics.Additive.SubsetSum,
Data.BitVec, Tactic.Sat.FromLRAT and Computability.TuringMachine modules. Check
definitions before adopting them. A finite set of items, for example, loses
multiplicity unless indexed by occurrence.
