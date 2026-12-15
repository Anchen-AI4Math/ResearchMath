# CompactLRAT · Fixed-order scheduling

## Proposition and proof

Assume a valid explicit positive-hint RUP sequence of n additions with
fresh contiguous IDs, ending in the empty clause. Start with m original
clauses. Count a clause as live from insertion until deletion, including
the empty clause at insertion. A deletion record may remove any number
of expired clauses. No final cleanup is required.

Give every original clause birth 0 and every other clause birth equal
to its addition index. The expiry of a clause is the larger of its birth
and its last use as a hint (0 if unused). Let E(t) count all expiries up
through t. Deletions at boundary t occur **after** addition t and before
addition t+1. A deletion at t cannot touch any future hint. Keeping extra
expired clauses cannot change a RUP step that reads only its specified
hints. Indeed, by induction the new and old databases agree on those IDs
at every addition, so propagation from the negated target makes the same
assignments in order and reaches the same conflict. Fresh IDs preserve the
invariant. This argument excludes RAT, which may inspect unlisted clauses.

The minimum peak is

```text
P = max({m} ∪ {m + t + 1 − E(t) | 0 ≤ t < n}).
```

Every valid schedule must retain at least that many clauses at the indicated
insertion because only E(t) could have been removed. Eager deletion attains
all lower bounds at once.

Fix any capacity C ≥ P. Before each addition, flush all expired retained
clauses in one batch exactly if the next insertion would overflow C. The
flush frees enough by the peak formula. This greedy schedule minimizes
the **number of deletion records**. To prove it, induct on greedy flushes.
After greedy flush j at boundary t, the cumulative removed count is E(t).
Every feasible competitor must have issued at least j flushes by t.
For j = 1 the impending overflow forces one. For j > 1, at least j−1
flushes had already occurred by the previous greedy boundary u. If no
additional flush occurred after u, the competitor could have removed at
most E(u), the same cumulative count as greedy just before t. This would
overflow. If it had already issued j flushes, the claim holds directly.
This proves the lower bound and greedy attains it. The implementation takes
C = P and uses linear time in the number of clauses plus hints and literals,
assuming constant-time ID operations and excluding text conversion. Memory
includes the proof and the expiry lists, so the peak formula measures only
the abstract replay database.

[Replay.lean](Replay.lean) proves equality of the ordered hint lookups for
one abstract flush given correct last uses. Integration with the full checker,
the expiry computation, the Python transformation and the optimality proof
remain unformalized. A separate exhaustive test on 600 abstract lifetime
patterns (m = 2, n = 4) compared the pair (peak, batches) lexicographically
to all 16 masks per pattern. Removing every eligible clause at each chosen
boundary dominates partial batches in this model.

## Measurements

Arrows compare LRAT-Trim output with the batched transformation. The number
of additions, ordered hints and peak counts remained identical across each
pair. Times are wall milliseconds from [five observations](pilot.json) per
mode after one warmup, rotating order. Each run includes subprocess overhead.
Raw time checks the original directly. Pipeline time includes LRAT-Trim
checking and writing its output, optional Python batching, then the same
forward LRAT-Trim check. Solving, Lean cross-checking and setup are excluded.

| CNF | Adds | Hints | Peak | Deletion records | LF bytes | Raw ms | Pipeline ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| php5 | 138 | 1860 | 88 | 88 → 20 | 9621 → 8918 | 23.971 | 43.619 → 41.249 |
| php6 | 1015 | 15721 | 162 | 553 → 71 | 88315 → 83752 | 27.361 | 55.429 → 57.201 |
| php7 | 6852 | 114163 | 387 | 3600 → 85 | 752645 → 721188 | 31.215 | 70.091 → 137.845 |
| r33 | 24 | 116 | 41 | 24 → 5 | 987 → 740 | 24.105 | 53.568 → 51.768 |
| add16 | 296 | 3546 | 895 | 265 → 2 | 27472 → 21627 | 25.977 | 54.449 → 60.25 |
| prime65537 | 2759 | 272309 | 6220 | 2362 → 2 | 1449392 → 1398849 | 44.823 | 95.891 → 178.172 |

The two largest proofs by trimmed bytes got smaller but cost substantially
more to prepare and check. The two smallest apparent pipeline wins are too
noisy to infer a speedup. Direct checking was cheaper than either pipeline
on all six cases. No RSS or binary-format benefit is established.
