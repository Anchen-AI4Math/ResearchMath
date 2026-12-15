# CompactLRAT · Related work and input provenance

Screened 2026-12-15 via semantic search, paper abstracts and primary implementation sources.
This is an initial overlap check. The search cannot establish priority or an absolute performance record.

* [Cruz-Filipe et al., Efficient Certified RAT Verification](https://doi.org/10.1007/978-3-319-63046-5_14) describe LRAT, including RAT and explicit propagation hints. Our restricted positive-hint path covers only RUP.
* [Pollitt, Fleury and Biere, SAT 2023](https://doi.org/10.4230/LIPIcs.SAT.2023.21) already compare native LRAT generation and LRAT-Trim. [LRAT-Trim](https://github.com/arminbiere/lrat-trim/tree/423194927df747528d5b7364806b5b77b2660c12) handles core extraction and trimming. We compare against its output and direct checking.
* [Fellner and Woltzenlogel Paleo, Greedy pebbling for proof space compression](https://doi.org/10.1007/s10009-017-0459-0) optimize orders via pebbling. Reordering a proof DAG for less space has prior art.
* [Lammich, IJCAR 2024](https://doi.org/10.1007/978-3-031-63498-7_26) gives an efficient verified checker down to LLVM. [Schreiber, SAT 2024](https://doi.org/10.4230/LIPIcs.SAT.2024.25) studies on-the-fly LRAT in a distributed setting. Any competitive claim should account for these alternatives.
* [Szeider, Streaming LRAT Certificates into Lean Theorems, July 2026 preprint](https://arxiv.org/abs/2607.00815) reports resumable Lean checking, chunk compaction and memory governed by live clauses. A generic streaming or chunk-compaction claim would overlap.
* Initial inspection covered [Mathlib FromLRAT](https://github.com/leanprover-community/mathlib4/blob/fc4f59e577feb1a4956671bc04ac18aaaf8cd842/Mathlib/Tactic/Sat/FromLRAT.lean) and [Lean Std LRAT](https://github.com/leanprover/lean4/tree/611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9/src/lean/Std/Tactic/BVDecide/LRAT). The prototype imports Std's checker and parser directly.

## Book Ramsey evidence

[Public reproduction notes](https://github.com/Anchen-AI4Math/book-ramsey/blob/main/publication/v1/reproducibility.md) and [release](https://github.com/Anchen-AI4Math/book-ramsey/releases/tag/v1-proof-data)
identify a 254,362,468-byte archive, SHA-256
`7f6294c9e2c3ef6b21c82b8e2aaac8c21569958962fb7ba6eb417e7abf957ca5`.
The notes report groups of 78, 4 and 6 LRAT refutations with 674,048, 301,418 and
898,146 additions respectively. These are published counts. No replay here.
The repository metadata returned no license and the release description gave
no separate data license. The archive was excluded pending evidence of terms
covering the proof data. Its license status remains unresolved.
