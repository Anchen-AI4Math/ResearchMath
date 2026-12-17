# Fourth review · keep as infrastructure, L1

1. Pick a different reduction with variable-size calls and both outcomes.
   Compare the direct accounting to the [two-exit rule](RESULTS.md).
   A promising test is exact triangle via min-plus product under a
   suitable threshold promise. First check that minimum aggregation
   really decides the predicate. In general a negative and a zero path
   can coexist, so checking only the minimum for equality would fail.
2. Charge table layout, caller scratch, initialization and return routing.
   A single pair of static continuations is only one call site. Require
   a reusable loop or a costed dispatcher and prove width compatibility
   in the original source size parameter.
3. Compare those obligations to existing verified RAM compilation and
   reduction frameworks before expanding the Lean code. Keep the
   fourth-round all-pairs result on paper unless it unblocks reuse.
   No claimed subquadratic saving follows from the current scanner.
