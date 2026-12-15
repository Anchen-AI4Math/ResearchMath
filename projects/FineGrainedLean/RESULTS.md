# Checked relations and resource limits

## Lean results

[Reduction.lean](Reduction.lean) proves the following for arbitrary side types X and Y. Finiteness and enumeration enter the later operation count.

1. Split a CNF on variables X ⊕ Y. Enumerate assignments on each side conceptually. Each clause contributes one bit per assignment, set if that side misses the clause. A pair has dot product zero exactly when its joint assignment satisfies every clause, including the edge cases of an empty formula or an empty clause. See `miss`, `split`.
2. Encode a red bit x as (x,x,0) and a blue bit y as (1−y,0,y). For equal input length d, Hamming distance is d + 2 dot(x,y), and both output lengths are 3d. Thus a bichromatic pair at distance at most d decides OV. See `shape`, `distance`, `ov_iff`, `chain`.
3. A batch maps an input to a list of queries. Its acceptance predicate is OR, its local charge an arbitrary natural number. `Batch.valid` proves correctness under flattening and `Batch.account` proves exact composition of local charges plus the sum of query charges. `cap` bounds that sum by list length times a uniform cap. `composed` and `charges` instantiate the interface on the two reductions above with one call per stage. The resulting charge is C(f) + D(first(f)) + T(second(first(f))). No running time is inferred for arbitrary C or D.

[Machine.lean](Machine.lean) uses the original 3SUM `EndStatement.exec`. Given two bit words at 0 and 1, eight writes followed by accept emit both triples at 4–9 and preserve all cells outside 2–9. `pair_run` proves the nine-step postcondition. `timeout` proves eight steps insufficient. Bit-pattern equality holds even at degenerate widths. Interpreting signed outputs as 0 and 1 needs at least two bits.

## Paper accounting, conditional

Take k variables on each side, d clauses and L literal occurrences. N = 2^k rows per color. A direct algorithm enumerates both tables, scans the clauses once per assignment, then expands matched row indices in parallel by coordinate. Encoding each occurrence as side, index and polarity, each clause with a length and each output bit in its own word uses O(L+d+k+N(d+1)) cells. Budget O(N(k+d+L+1)) word operations for enumeration, scanning and expansion. The target receives one query with N rows of each color, dimension 3d and threshold d. Overlaying rows by index for encoding is harmless since each triple depends on its own side only.

Use nonnegative addresses, and choose W with 2^(W−1) larger than all addresses, offsets and counters, including 6Nd and header space. A sufficiently large constant times log₂(2+N(k+d+L+1)) suffices for this construction. An oracle also needs its own width and workspace promise. For a bound O(N^(2−ε)) uniform on the resulting dimensions and compatible implementation, k+d+L polynomial in k, and 0 < ε < 1, the total abstract cost is O(2^((1−ε/2)·2k)). This is a conditional transfer. The source input parameter 2k and the output table size N have different logarithms. The paper accounting permits words of order k. It gives no `SolvedInTime` result for an O(log k)-bit source RAM.

Generally, at most O(n^s) calls with a uniform cost O(n^(q·t)) and overhead O(n^r) give O(n^max(r,s+q·t)). For a target exponent t = b−ε and source benchmark a, the saving requires both r < a and s+q·t < a. All constants and auxiliary parameter promises must hold uniformly. No unconditional lower bound or new algorithm follows.
