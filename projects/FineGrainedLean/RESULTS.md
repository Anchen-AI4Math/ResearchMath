# Checked relations and resource limits

## Lean results

[Reduction.lean](Reduction.lean) proves the following for arbitrary side types X and Y. Finiteness and enumeration enter the later operation count.

1. Split a CNF on variables X ⊕ Y. Enumerate assignments on each side conceptually. Each clause contributes one bit per assignment, set if that side misses the clause. A pair has dot product zero exactly when its joint assignment satisfies every clause, including the edge cases of an empty formula or an empty clause. See `miss`, `split`.
2. Encode a red bit x as (x,x,0) and a blue bit y as (1−y,0,y). For equal input length d, Hamming distance is d + 2 dot(x,y), and both output lengths are 3d. Thus a bichromatic pair at distance at most d decides OV. See `shape`, `distance`, `ov_iff`, `chain`.
3. A batch maps an input to a list of queries. Its acceptance predicate is OR, its local charge an arbitrary natural number. `Batch.valid` proves correctness under flattening and `Batch.account` proves exact composition of local charges plus the sum of query charges. `cap` bounds that sum by list length times a uniform cap. `composed` and `charges` instantiate the interface on the two reductions above with one call per stage. The resulting charge is C(f) + D(first(f)) + T(second(first(f))). No running time is inferred for arbitrary C or D.

[Machine.lean](Machine.lean) uses the original 3SUM `EndStatement.exec`. Given two bit words at 0 and 1, eight writes followed by accept emit both triples at 4–9 and preserve all cells outside 2–9. `pair_run` proves the nine-step postcondition. `timeout` proves eight steps insufficient. Bit-pattern equality holds even at degenerate widths. Interpreting signed outputs as 0 and 1 needs at least two bits.

## Second review · 16 December 2026

The [encoder](Encoder.lean) is a **single 28-instruction program** in
[EndStatement](LITERATURE.md). It processes a list of L ordered bit pairs.
The problem is a transduction, so its yes predicate is true. The output
predicate requires all 6L signed integers to equal the interleaved triples.
For pair (x,y) the six cells contain (x,x,0,1−y,0,y).

| Cells (inclusive) | Meaning |
| --- | --- |
| −8 through −1 | Scratch and cursor registers, arbitrary on entry |
| 0 | Number L of pairs |
| 1 through 2L | Interleaved input bits, one bit per word |
| 2L+1 through 8L | Output in six-word blocks |

* `encode` gives the execution and preservation theorem for arbitrary
  initial memory with this input, positive W and $8L < 2^{W-1}$. Every cell
  outside the scratch and output regions is unchanged in the final memory.
  Zero pairs are permitted. The last cursor increment can wrap when its
  value is no longer used for a store. Every dereferenced pointer is in range.
* `at_cost` and `insufficient` give the exact cost on standard input.
  The machine initializes in six steps. A taken loop guard and the body
  cost 19 steps per pair. A final failed guard and accept take two steps.
  It halts at $19L+8$ and times out at every shorter budget.
* `width` derives the address and bit conditions at every
  $W \ge 5(\lfloor\log_2 L\rfloor+1)$, taking Nat.log2 0 = 0.
  `linear` proves `problem.SolvedInTime 1` directly with the public
  model's quantifiers, the fixed code and this width multiplier. The
  linear majorant uses $19L+8\le 23L$ for $L\ge2$.

[Table.lean](Table.lean) bridges the execution to the mathematical reduction.
For n rows per color of dimension d, zip the two rows of index i by coordinate
and concatenate in Fin n order. This has L = nd pairs. In the final memory
r, interpret the two triples of coordinate j in row i starting at
$2nd+1+6di+6j$ and $2nd+4+6di+6j$, respectively. The theorem `table`
proves both decoded families equal the families in `second` and that their
bichromatic Hamming threshold-d query holds iff the original OV instance is
positive. The quantifiers range independently over the two colors. Pairing
rows for storage does not restrict comparisons to equal row indices.

**Scope.** The exact machine cost covers a complete pass over an already
interleaved table with L in the header. The dimensions n and d and threshold
d are parameters of the interpretation. No materialized dimension headers,
repacking from a different input format, initial CNF assignment enumeration,
machine decoder or solver call are charged or implemented here. The machine
accepts on completing the encoding even for a negative OV instance. The
program does not decide OV. The bound uses the product nd as the input size,
which can be exponential in the variable count of an earlier reduction.
The abstract charge identity in Reduction.lean still needs a linking theorem.

## Paper accounting, conditional

Take k variables on each side, d clauses and L literal occurrences. N = 2^k rows per color. A direct algorithm enumerates both tables, scans the clauses once per assignment, then expands matched row indices in parallel by coordinate. Encoding each occurrence as side, index and polarity, each clause with a length and each output bit in its own word uses O(L+d+k+N(d+1)) cells. Budget O(N(k+d+L+1)) word operations for enumeration, scanning and expansion. The target receives one query with N rows of each color, dimension 3d and threshold d. Overlaying rows by index for encoding is harmless since each triple depends on its own side only.

Use nonnegative addresses, and choose W with 2^(W−1) larger than all addresses, offsets and counters, including 6Nd and header space. A sufficiently large constant times log₂(2+N(k+d+L+1)) suffices for this construction. An oracle also needs its own width and workspace promise. For a bound O(N^(2−ε)) uniform on the resulting dimensions and compatible implementation, k+d+L polynomial in k, and 0 < ε < 1, the total abstract cost is O(2^((1−ε/2)·2k)). This is a conditional transfer. The source input parameter 2k and the output table size N have different logarithms. The paper accounting permits words of order k. It gives no `SolvedInTime` result for an O(log k)-bit source RAM.

Generally, at most O(n^s) calls with a uniform cost O(n^(q·t)) and overhead O(n^r) give O(n^max(r,s+q·t)). For a target exponent t = b−ε and source benchmark a, the saving requires both r < a and s+q·t < a. All constants and auxiliary parameter promises must hold uniformly. No unconditional lower bound or new algorithm follows.

## Third review · 17 December 2026

[Link.lean](Link.lean) proves a machine-level continuation rule and applies
it to a single selected red–blue pair.

* `transfer` replaces every accept in a prefix P by a branch on a negative
  register at −9 to the entry of its appended consumer. Suppose P accepts
  at exactly t steps and the exit value at −9 is negative. For every extra
  budget s, running the joined program for t+s steps has the same outcome
  as entering its consumer with that memory and s steps. Branch targets
  are absolute. The consumer must already use the correct labels. The
  theorem covers successful producer runs only.
* `linked` takes two families with n rows of d bits and any independent
  valid indices i,j. Cell 0 holds L = nd, cells 1 through 2L hold the paired
  bits as before. The caller supplies a negative sentinel at −9, d at −10,
  i at −11 and j at −12. This is an entry-memory contract. The caller
  chooses n and certifies the shape, indices and header. The machine has
  no row-count register or input validation.
* The consumer recomputes both addresses from L, d, i, j. It reads the
  first red and last blue bit in each six-word block of the selected rows,
  starting at 2L+1+6di and 2L+6+6dj with stride six. On these encoded
  triples the distance is d plus twice the dot product. The loop keeps
  minus the partial dot product at −5. It writes the exact signed Hamming
  distance to −7 and accepts iff the selected pair is orthogonal. It relies
  on the encoding invariant and does not compute distance on arbitrary
  triples.

| Stage | Instruction addresses | Exact executed steps |
| --- | --- | ---: |
| Encoder, including its replacement branch | 0–27 | 19L+8 |
| Consumer setup | 28–41 | 14 |
| d successful guards and bodies | 42, 47–54 | 9d |
| Final guard, arithmetic, sign test and halt | 42–46 or 42–45 then 55 | 5 |

The theorem gives timeout at every smaller budget and the correct result
at $19nd+9d+27$ steps, including d = 0. The earlier width
$W \ge 5(\lfloor\log_2(nd)\rfloor+1)$ suffices with log₂ 0 taken as 0.
For d = 0, unused index words may wrap. No data are read and the output
is zero. For positive d both indices fit, all accesses stay in range and
the signed distance is at most 3d. The consumer preserves every cell
outside −8 through −1, including the complete encoder output.

This cost excludes header construction, packing, input checks and the
choice of the pair. No all-pairs search, caller returning from a solver,
or end-to-end CNF complexity transfer has been established.
