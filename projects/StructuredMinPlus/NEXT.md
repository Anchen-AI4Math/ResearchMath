# Decision after the third round · 17 December

Prioritize [explicit exclusions](MASKED.md) and keep edit convolution as
an application. The mathematical evidence is internal L2. Do not elevate
to L3 without closing the priority gaps in [the review](ROUND3_PRIOR.md).

1. Search beyond the row-selection vocabulary. Try sparse overrides of
   implicit totally monotone matrices, forbidden pairs in geometric data
   structures and every intermediate result in both SODA 2021 papers by
   Chan. Compare determinism, the presence of a complete oracle, whether
   masks arrive by column, and space. Archive the standalone theorem if
   it follows directly from previous work.
2. Have a reviewer reconstruct the degree partition and sweep without
   seeing the code. Test sparse overrides and a second application where
   the sum of exclusions is small and both maximum degrees are large.
   For the existing convolution problem the Cartesian mask already has
   regular degrees. Do not use it as evidence of an additional speedup.
3. Look for a second result on a meaningful generalization, such as
   per-row lists of a few permitted minima. The present proof finds one
   surviving minimum per row. It does not resolve selection for arbitrary
   quotas.
4. Keep [valuation encodings](VALUATION.md) as a side note. Search for
   earlier local-coding necessity results and broader output models before
   spending more time on formalization. Stop if all applications require
   exponentially long encodings in the original entry bit size.

Retain the integer MinConv correction and the failure of closure under
repeated merges. Neither is a source of hardness.
