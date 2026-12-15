# Decision question

Can the full online reachable set adapt to clusters, long intervals and
irregular bits within one update? A single whole-set threshold may pay to
convert regions that were already well represented.

Use local tokens with a comparator that can reselect overlapping, unaligned
masks and intervals for free after each item. The [proof](RESULTS.md) gives
a constant-factor representation bound and a separation from fixed scans.
These facts do not imply a time win over an optimized library or a novel theorem.
The potential contribution would need to survive direct comparison with
word-aligned compressed bitmaps and known dynamic subset sum algorithms.
