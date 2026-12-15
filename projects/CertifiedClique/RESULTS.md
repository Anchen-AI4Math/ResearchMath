# Evidence and decision · L1

**Pause general caching.** Results from [50 generated instances](results.csv). A node is a nonempty candidate mask at recursive entry, including the root. Each frequency counts nodes with at least one matching *completed* prior node on the plain trace. Equal and strict-superset opportunities may overlap. A useful bound fits the remaining slack on entry.

|Family|Calls|Equal|Strict superset|Useful equal / strict|Time exact / plain|Time inclusive / plain|Time quotient / plain|
|---|---:|---:|---:|---:|---:|---:|---:|
|ER .35|2976|0|25|0 / 0|1.023|1.769|0.986|
|ER .65|5885|16|136|16 / 25|1.046|2.295|1.029|
|ER .80|1750|26|105|19 / 7|1.017|1.995|0.970|
|Twins|645|408|275|406 / 4|0.797|1.023|0.405|
|Near|573|105|140|105 / 44|0.976|1.348|1.009|

## Why the pruning is sound

At a node with selected clique size d, all candidates P extend that clique. Greedy independent color classes bound each prefix by its last color. In reverse order, cliques containing the removed vertex are covered by the child on its remaining neighbors, and cliques omitting it stay in the prefix. A color cutoff discards only completions of total size at most the incumbent. On return with incumbent B this proves ω(P) ≤ B − d, including when another branch supplied B. This is generally a loose upper bound. Reusing it for Q ⊆ P follows from monotonicity. Induction in return order validates all reused bounds. The inclusive index stores each completed mask in the posting list for each member and checks the shortest list for a true superset after exact lookup. Its total postings are the sum of distinct stored mask sizes. Quotient keeps one vertex per identical open neighborhood. Such vertices are pairwise nonadjacent and interchangeable in every clique.

## A ceiling for this reuse policy

Fix deterministic DFS, color and branching order, and the same starting incumbent. Allow only entry cuts using a completed mask's return bound B − d, under equality or inclusion. In the uncached trace mark every entry where an eligible earlier return bound would cut. Charge the union of the marked subtrees, counting each node once with weight |P|.

**Claim.** The removed greedy color placements cannot exceed this charge. Each cached cut skips a subtree that could not improve the incumbent by soundness. Restoring it leaves all subsequent prefix choices and incumbent values unchanged. Thus retained nodes correspond to plain visits with identical entry and return incumbents. Every source bound also occurs earlier on the plain trace, so each actual cut is marked. Every skipped coloring lies in the union, and each uncut node places exactly |P| vertices. This proves the claim even for a free index. Counting all marks is optimistic since skipped descendants may have supplied later bounds.

[Replay](ceiling.py) gives 331 / 218,753 placements for exact and 605 / 218,753 (0.277%) for inclusive on ER, at most 8,394 / 14,068 for either on twins and 1,760 / 12,877 vs 2,282 / 12,877 on near. This is a work bound for fixed traces. It does not constrain elapsed time, stronger stored bounds, reordered searches or new graph families.
