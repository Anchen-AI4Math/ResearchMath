# M0 hypotheses

The target is an exact convolution algorithm for sparse **point changes**
to two discrete convex profiles. Keep original abscissae. Write $N$ for
the sum of lengths, $a,b$ for the two minimum repair counts, $K=a+b$.
Input values can be negative and a single change can be arbitrarily large.

| Question | Test and current assessment |
|---|---|
| H1. Can the $O(NK)$ exception scan be avoided even with both signs and unknown masks? | [Claim 1](RESULTS.md) gives a candidate deterministic $O(N+K^2)$ proof and a skew-sensitive alternative. An exact prototype passes differential tests. |
| H2. Can the exponent of $K$ drop uniformly below two while retaining additive linear input time? | Open here. [Claim 2](RESULTS.md) only transfers exponents. The original assumption fails for polynomially bounded integers. |
| H3. Is the product $ab$ sufficient without logarithms across all aspect ratios? | [The new proof](PRODUCT.md) gives $O(N+ab)$ time and linear space for all ratios. Compare also to [general integer algorithms](LITERATURE.md). Priority is open. |
| H4. Do useful knapsack profiles have few point edits? | Unknown in applications. [One merge](COMPOSITION.md) already defeats worst-case closure. |
| H5. Can the cost for arbitrary listed masks depend on the actual $H$? | [Two-sided degree grouping](MASKED.md) gives a deterministic linear bound. Search for prior coverage of this precise task. |
| H6. Can arbitrary scalar integer encoders bypass the bit cost of prime valuation? | [No in this model](VALUATION.md). Multiple channels, nonlocal encodings and other decoders remain outside the claim. |
| H7. Can each row request a separate number of legal minima in total linear time? | [Yes if augmented demands are monotone](QUOTAS.md). See H11 for expected bounds. A rising step can break a forward pop. |
| H8. Does a per-output offset or saturation destroy the prime obstruction? | [No for cap at least M](OFFSET.md). The exact valuation at maximum cost can fail at cap M. |
| H9. Are many changes in demand alone an obstacle to linear reporting? | [No](FRONTIER.md). Bounded Strahler number suffices after rounding, even for unboundedly many scales and rises. |
| H10. Can the current explicit layer reconstruction always charge the total width just once? | [No](FRONTIER_LIMITS.md). The perfect-tree Monge family forces repeated assignment. |
| H11. Can we meet the expected bound asked after Chan Theorem 5.2 for arbitrary requests? | [The two-sample argument](SAMPLES.md) gives $O(m+n+Q\log^* n)$ on complete TM and linear expected time on Monge, using Chan's reporting algorithms. Priority remains open. |
| H12. Can complete TM threshold reporting drop the iterated logarithm without transposition? | [The guard proof](GUARDS.md) gives Las Vegas expected $O(m+n+K)$. This implies linear expected arbitrary row selection via H11's reduction. The bound fails in the worst case for a fixed draw. Priority open. |
| H13. Does input-plus-output space hold on every selection path? | Uncapped intermediate lists can be quadratic. [Sections 6–8](paper/reporting.tex) restore rows and cap reports with fresh restarts for worst-case linear space and linear expected time. [Forced draws](check_storage.py) exercise both failures. |
| H14. Can one seed control the whole reporting chain? | [Appendices A–B](paper/reporting.tex) use a cubic and fourth moments. The worst-case random-bit bound is logarithmic. A restricted matching lower bound applies to explicit peeling with an order-independent first sample and a constant probability of shrinkage. |
| H15. Can all selection levels share seeds? | [Appendices C–E](paper/reporting.tex) give logarithmic expected bits. Row selection uses a partition hash independent of its shared reporting hash. |
| H16. Can inaccessible row intervals always be filled with losing keys? | [Appendix F](paper/reporting.tex) gives the criterion for nonempty intervals. Both endpoint sequences must be nondecreasing for the rule to work on all admissible inputs of that shape. |

Priority and usefulness are separate tests. The proposed gap is an additive
repair term including **upward** edits, with no supplied convex approximation.
Finding the same result in earlier work would close H1 as a paper direction.
The underlying matrix search, convex interpolation and greedy packing
techniques are standard.
