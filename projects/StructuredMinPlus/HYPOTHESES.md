# M0 hypotheses

The target is an exact convolution algorithm for sparse **point changes**
to two discrete convex profiles. Keep original abscissae. Write $N$ for
the sum of lengths, $a,b$ for the two minimum repair counts, $K=a+b$.
Input values can be negative and a single change can be arbitrarily large.

| Question | Test and current assessment |
|---|---|
| H1. Can the $O(NK)$ exception scan be avoided even with both signs and unknown masks? | [Claim 1](RESULTS.md) gives a candidate deterministic $O(N+K^2)$ proof and a skew-sensitive alternative. An exact prototype passes differential tests. |
| H2. Can the exponent of $K$ drop uniformly below two while retaining additive linear input time? | [Claim 2](RESULTS.md) supplies a conditional obstruction by padding general instances. |
| H3. Is the product $ab$ sufficient without logarithms across all aspect ratios? | Open here. The proof achieves it when $a,b$ are comparable, or with supplied downward masks of comparable size to optimal repairs. |
| H4. Do useful knapsack profiles have few point edits? | Unknown. Even a dense near-convex profile may require linearly many edits. |

Priority and usefulness are separate tests. The proposed gap is an additive
repair term including **upward** edits, with no supplied convex approximation.
Finding the same result in earlier work would close H1 as a paper direction.
The underlying matrix search, convex interpolation and greedy packing
techniques are standard.
