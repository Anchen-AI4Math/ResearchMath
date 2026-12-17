# Decision after round five · 17 December

Keep the [monotone proof](QUOTAS.md) and [layered extension](FRONTIER.md)
together at internal L2. Neither priority nor a general linear algorithm
has been established. The current family has an explicit bottleneck.

1. Try to bypass the per-layer width on [the perfect-tree family](FRONTIER_LIMITS.md).
   A new idea must avoid expanding broad intervals repeatedly. A symbolic
   interval alone still leaves the full-width cost of the monotone calls.
   Measure actual column accesses as well as the number of assigned IDs.
2. Try an independent route to the expected bound from the question after
   Chan's Theorem 5.2. Compare both dependence on width and output, even
   for rectangular inputs where the output is much smaller than the width.
3. Audit prior work on order-sensitive reporting and pseudoline queries.
   Look for a licensed full version of Kravets–Park and check the batch
   elimination itself. Record exactly which prior results would subsume
   each theorem. See [the latest review](ROUND5_PRIOR.md).
4. Defer full formalization. A useful next small target is an ordered
   interval lemma for two separated jobs with unequal thresholds.
   Keep input shape, tie priority and missing endpoints explicit.

The scalar valuation work and the independent certification projects
remain separate. No general MinConv lower bound or speedup is inferred.
