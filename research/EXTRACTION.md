# Extraction study

Reproduce with `python scripts/extraction.py PATH_TO_PUBLIC_CHECKOUT` at
[16ef84d](https://github.com/Anchen-AI4Math/book-ramsey/tree/16ef84dd95b4cbc7cc7a1843e0a4fbdca74ca4f3).
[Machine inventory](imports.json) gives each exact source header, line link
(including the surrounding section parameters), direct imports, inclusive local
closure, LF bytes, hashes and external import boundary. This is a file DAG
for the snapshot's single-module import lines, not proof-term reachability.
Mathlib internals stop at the package boundary. Yuxuan Xu / Anchen0823,
original project Apache-2.0. Weighted platform material credits Daniel Munro,
Leaps in Bounds MIT. NativeTrust files credit the native-trust authors,
Apache-2.0, upstream 903d989f4b1057ab97c7ed5b7cd7bd78e4c3bc28.
See upstream README, LeapsInBounds/LICENSE and Vendor/NativeTrust/NOTICE.md.
No proof bodies or certificates vendored. All interfaces below are proposals.

|Source and mathematical content|Keep / generalize|Mathlib or Std building blocks|API, use and cost|
|---|---|---|---|
|BookRamseyWeighted.global_deficit_sum sums row deficits to the degree polynomial sum|Symmetric integer matrix suffices for this equality. Drop graph order and avoidance.|Finset.sum_comm, Finset.sum_mul|Symmetric row budget for designs, medium|
|BookRamseyCover.upperBound_of_cover excludes every graph under red/blue strict common-page caps via a covering family of impossible cases|Preserve exhaustive witnesses, allow overlapping cases, drop Fin n.|SimpleGraph.commonNeighbors_eq, Exists.elim|Cover elimination for graph colorings, low|
|BookRamseyDefectQuotient.exists_realizedQuot partitions the avoiding 25-vertex graph with degrees 8/9 and 110/111 edges into realized low/high data|Retain realization, disjoint partition and aggregate compatibility. Reprove numerical bounds separately.|Fintype.equivFinOfCardEq, Finset.card_sdiff_of_subset|Partition transport for association schemes, high|
|Duo.transport matches both target masks simultaneously on every cell|Equal sizes, both margins and intersection per cell. Drop 20 and bit masks. Fixing pivots still needs singleton labels or anchored transport.|Equiv.ofFiberEquiv_map, Fintype.equivOfCardEq|Joint relabeling for contingency tables, medium|
|WeightedEdgeCover.checkCert_sound contradicts a realized valid state with all degrees ≤ dMax|Keep branch coverage and leaf validity. Remove degree masks and four buckets from core.|List.all_eq_true, Finset.sum_le_sum|Search tree for finite CSP, medium|
|IncidenceCuts.propagate derives ¬Fits r a b from Known cuts and successful check|Keep Boolean split and subset entailment. Separate mask implementation. This handles signed incidence facts, not arbitrary integer inequalities.|Nat.testBit_and, Bool.casesOn|Learned clauses for incidence problems, medium|
|PathLPCut Dual.exclude under Reduced excludes legal bounds below 7·lo on unmarked columns|Keep exhaustive patterns, valid aggregation and strict gap. Off-diagonal signs matter, diagonal uses binary squares. Remove seven.|Finset.sum_comm, mul_le_mul_of_nonneg_left|Dual lower sums for packing, high|
|PathLPMarked Dual.refined under Reduced excludes bound below Σ(lo+extra·mark) with a checked bit on marked columns|Preserve marked and unmarked coverage including rejected patterns. Drop fixed mark encoding.|Finset.sum_le_sum, Finset.sum_add_distrib|Heterogeneous column budgets for schedules, high|
|RupCheck / RupSteps absent by these names at the public pin. Public analogue LratBitsSound.rupOk_sound preserves satisfaction under RUP hints.|Keep model invariant and checked hints. Decouple trie layout.|Std.Sat.CNF, List.foldl|SAT propagation reuse, high|
|LratAdapter.unsat_of_checkBits transfers checked actions to CNF unsatisfiability|Keep literal polarity, clause evaluation bridge and empty-clause check. Drop graph translation.|Std.Sat.CNF.Clause.literals|Replay adapter for finite designs, medium|

No private-only signatures are reproduced. General linear cancellation is a
separate sufficient certificate. It does not automatically justify the source's
quadratic binary-pattern bounds.
Weighted deficit method credit follows the source attribution to tre1d.
