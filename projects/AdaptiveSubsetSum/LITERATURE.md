# Prior art and limits of the search

Targeted title and abstract review on 2026-12-15. Preprint bounds below are
the authors' statements. Coverage and priority remain open.

- [Wang, Wang and Wu, 2010](https://www.semanticscholar.org/paper/f9b86019c4b9e279cac9e3a79b10e2e1288c91de)
  cover subset sum using bitsets (bibliographic lead only).
- [Lemire, Kaser and Aouiche](https://doi.org/10.1016/j.datak.2009.08.006)
  discuss word-aligned hybrid compression and Boolean operations.
  [Lemire, Ssi-Yan-Kai and Kaser](https://doi.org/10.1002/spe.2402)
  combine arrays, bitmaps and run containers. See the [CRoaring implementation](https://github.com/RoaringBitmap/CRoaring).
  Both sharply limit the novelty of a bitmap-plus-runs design. Check unaligned
  shift, range clipping and approximation against arbitrary covers in full text.
- [Saleh and Seddighin](https://arxiv.org/abs/2209.04936) study insertions and
  membership queries. That interface permits avoiding materialized scans.
- [Bringmann, Fischer and Nakos](https://arxiv.org/abs/2410.21942) give a
  soft-O(s√n) output-sensitive result for s final sums.
  [Vaughn](https://arxiv.org/abs/2609.37449) reports expected soft-O(n+s√n)
  in fixed dimension. Our sum of prefix cover sizes can be Θ(ns), so there
  is no uniform improvement on those static bounds.
- [Jin and Mao](https://arxiv.org/abs/2610.20742) report deterministic
  O(n+Δ^(1+o(1))) time to find a subset for a target, with Δ the largest
  item. Exposing all prefix sets is a different output requirement.

The precise question left for priority review is whether compressed shift-OR
has already been analyzed against an independent optimal mixed cover per
prefix. No absence claim follows from these searches.

## Review risk · aligned compression

Consider an idealized WAH-style encoding with w−1 payload bits per literal,
a fill tag, the repeated bit and w−2 count bits per fill. For w ≥ 4 and
T < 2^w, each run length fits O(1) fill records. A mask occupying at most
w consecutive bits touches at most three payload words. A single interval
needs at most two boundary literals and one full run. The same disjoint
charging proof as in RESULTS bounds the nonzero pieces by 3K. Even inserting
one zero fill in each gap costs O(K+1). Thus an asymptotic **size** guarantee
alone is already immediate for this familiar representation. Priority review
should test the end-to-end unaligned update statement, including the case
where machine width differs from payload width. This observation is about
the encoding, with no assertion about a specific implementation's runtime.

## Source-level follow-up · 2026-12-16

See the [primary-source comparison](REVIEW.md) for pinned FastBit,
JavaEWAH and CRoaring links, format limits and the separate derivation of
the update bound. The shift loop is already present in JavaEWAH.
