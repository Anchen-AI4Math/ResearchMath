# Decision after round four · 17 December

Lead with the [monotone quota theorem](QUOTAS.md). Keep the status L2
for the paper argument only. Retain the one-minimum algorithm for
unrestricted masks and the convex-edit result as separate statements.

1. Seek a direct reduction to earlier equal-rank and rectangular matrix
   search. Reconstruct the comparison in [the fourth audit](ROUND4_PRIOR.md)
   from full versions and subsequent work. Include all intermediate
   column elimination lemmas, linear selection and tie handling. A known
   deterministic rectangular bound on monotone quotas would stop the
   standalone priority claim.
2. Attack nonmonotone quotas. First test a long alternation of increases
   and decreases with large prefix and suffix envelopes and many scales.
   Track separately what protects a discarded column at a later jump and
   what pays for revisiting a still-live prefix. Do not reorder the rows
   by demand. The literal rising-quota pop already fails.
3. Reconstruct the replay induction independently with nested pops and
   partially filled higher buckets. If formalization becomes useful,
   prioritize this single invariant over a complete complexity framework.
4. Check when sparse forbidden entries preserve a small monotone
   envelope after inflation. The convolution application only requires
   one convex kernel. Do not assume repeated merges preserve convexity.

Keep scalar valuation as a side note. A new research investment needs
a larger model or an application. Keep the general MinConv correction.
