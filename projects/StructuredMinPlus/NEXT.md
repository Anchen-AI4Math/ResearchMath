# Decision after round six · 17 December

Prioritize [two disjoint samples](SAMPLES.md) as a short, self-contained
paper argument using published reporting theorems. Keep it at L2.
The deterministic results are separate. The next review should try to
invalidate the result or narrow the claimed contribution.

1. Have a reader reconstruct both bounds from the published primitive
   interfaces. Test the tie convention, fresh randomness conditional
   on the retry set, ordered projection, staircase short samples and
   the arithmetic model. Charge costs per call and per entry separately.
2. Check for prior reductions from batched range reporting to selection
   using two disjoint samples or adaptive retries. Search the follow-up
   literature on offline halfplane queries, variable nearest neighbors,
   Monge selection and randomized selection. Check the current version
   of Chan's paper. If an earlier result covers a claim, credit it and
   re-evaluate the remaining theorem separately.
3. The unrestricted linear TM target would follow from a linear
   threshold reporter. Try to remove the rescan on dispersed components
   or prove a limitation of the proposed replacement. Report total
   oracle probes on the existing sparse and perfect-tree fixtures. A
   width-only counter does not establish a speedup.
4. Limit formalization to one next lemma if useful, such as the uniform
   gap mean or an exchangeability argument. The current Lean files
   cover only deterministic deductions. No full formalization yet.

Keep the deterministic [bounded-order theorem](FRONTIER.md), earlier
[monotone theorem](QUOTAS.md) and [valuation experiment](OFFSET.md)
as independent tracks. The new proof needs none of them.
