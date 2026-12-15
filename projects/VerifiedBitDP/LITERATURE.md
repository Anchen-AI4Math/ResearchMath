# VerifiedBitDP · Prior art

Screened on 2026-12-15 using semantic and citation searches on Myers, exact
banded alignment, verified edit distance and bit-vector proofs. The scope
below reflects abstracts and the identified Edlib source. No priority claim.

* [Myers, JACM](https://doi.org/10.1145/316542.316550) packs differential
  DP states, using O(n ceil(m/w)) work for the main scan. Approximate
  substring matching and global distance require different top boundaries.
* [Edlib](https://doi.org/10.1093/bioinformatics/btw753) already combines
  banding with bit vectors. Its [MIT implementation](https://github.com/Martinsos/edlib/blob/0ddc23ea06abd95ab6227442acb4c27bd7607b68/edlib/src/edlib.cpp#L400-L447)
  uses a ternary incoming horizontal difference. It constructs Xv with
  the original match bits, then injects a negative difference into the low
  match bit for Xh. Its [global mode](https://github.com/Martinsos/edlib/blob/0ddc23ea06abd95ab6227442acb4c27bd7607b68/edlib/src/edlib.cpp#L708-L809)
  tracks blocks in an Ukkonen band. Source inspected, no code imported.
* [A*PA2, WABI 2024](https://doi.org/10.4230/LIPIcs.WABI.2024.17) combines
  band doubling, Myers packing, SIMD, large blocks and pruning. Edlib alone
  would be an insufficient comparator for a general speed claim.
* [Kong, Webb and Hagiwara, 2018](https://doi.org/10.23919/ISITA.2018.8664354)
  formalized insertion/deletion coding concepts and a Levenshtein metric
  in Lean. [You et al., 2025](https://doi.org/10.1051/wujns/2025306576)
  report imperative edit-distance DP verification in Isabelle/HOL.
  [Filtr, 2026](https://doi.org/10.1145/3839504) separates recurrence,
  scheduling and pruning in a compiler. Check full artifacts for overlap
  before proposing a general interface. These results rule out framing a
  basic DP proof or generic hybrid as the contribution.

The exact scope of prior verification of packed multiword implementations
remains unresolved. No empirical comparison with a current native aligner
or state-of-the-art speed record is claimed.
