# Next decision

1. Independently inspect the charge per diagonal edge, the tie handling
   in the prefix envelope and the arithmetic model for rational slopes.
   Reimplement one cross-check with an independent SMAWK implementation.
2. Check the full texts and forward citations in [LITERATURE](LITERATURE.md)
   for edit distance, deleted positions, punctured convex sequences, and
   fault-tolerant distance transforms. Stop pursuing the core theorem if
   an existing result gives the same guarantee under the same assumptions.
3. Seek deterministic $O(N+ab)$ for all aspect ratios. A possible route
   stores the envelope stack versions as nodes with predecessor parent and
   first-winning row as weight. A query asks for the deepest ancestor of
   its version whose weight is at most the row. Process rows in decreasing
   order, joining expired nodes to parents and tracking the shallowest
   representative. Check the cost of building the crossing thresholds and
   all versions before claiming an improvement. Binary search per crossing
   may still be too expensive when only one side has many edits.
4. For knapsack, measure edit counts of negated profit profiles at each
   divide-and-conquer merge. Record the sum of local bounds and compare
   against convex-piece counts and the vertical-error baseline. Do not
   infer a worst-case knapsack result from one favorable family.

Proceed with proof review before extensive optimization or Lean work. Keep
this as an algorithms candidate only if the comparison with the closest
published guarantees survives scrutiny.

## Updated priority after the second review

The [comparison](PRIORITY.md) supersedes the original search list in items
2–3. The persistent-stack construction occurs in prior work. Check the
remaining selection and bounded-incompatibility papers in full and seek
any previous localization by groups of distinct winners. Give priority to
an independent test of the degree-based window, including rows with no
allowed entries, ties, unequal degrees and cells outside the valid domain.
