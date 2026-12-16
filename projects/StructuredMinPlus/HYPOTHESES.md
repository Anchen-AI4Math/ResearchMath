# M0 hypotheses

The target is an exact convolution algorithm for sparse **point changes**
to two discrete convex profiles. Keep original abscissae. Write $N$ for
the sum of lengths, $a,b$ for the two minimum repair counts, $K=a+b$.
Input values can be negative and a single change can be arbitrarily large.

| Question | Test and current assessment |
|---|---|
| H1. Can the $O(NK)$ exception scan be avoided even with both signs and unknown masks? | [Claim 1](RESULTS.md) gives a candidate deterministic $O(N+K^2)$ proof and a skew-sensitive alternative. An exact prototype passes differential tests. |
| H2. Can the exponent of $K$ drop uniformly below two while retaining additive linear input time? | [Claim 2](RESULTS.md) supplies a conditional obstruction by padding general instances. |
| H3. Is the product $ab$ sufficient without logarithms across all aspect ratios? | [The new proof](PRODUCT.md) gives $O(N+ab)$ time and linear space for all ratios. It also extends the conditional exponent barrier. Priority is open. |
| H4. Do useful knapsack profiles have few point edits? | Unknown in applications. [One merge](COMPOSITION.md) already defeats worst-case closure. |

Priority and usefulness are separate tests. The proposed gap is an additive
repair term including **upward** edits, with no supplied convex approximation.
Finding the same result in earlier work would close H1 as a paper direction.
The underlying matrix search, convex interpolation and greedy packing
techniques are standard.
