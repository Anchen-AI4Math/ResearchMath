# AdaptiveSubsetSum · M0

Can an online exact subset-sum DP pay for its representation changes?

Use nonnegative integers, capacity T and the entire reachable set after each prefix. Compare sorted sparse values, packed words and maximal runs. Account for conversion, endpoint detection, new span and truncation. Derive a bound against a precise comparator. Expose the difference between word operations and language-level elapsed times.

## Decision test

Differentially check prefixes. Compare against the best fixed choice per instance and search for oscillation. Continue for a nontrivial guarantee that survives the full accounting and a comparison with output-sensitive work.

## Assignment

B · `m0/subset` · 3 h initial ceiling. Use a dedicated checkout.
Follow the [research protocol](../../RESEARCH_BOARD.md) and the [library board](../../research/BOARD.md).
Record the six research notes here. Keep raw traces outside Git.
