# Stress tests for the journal arguments

This is a reconstruction by the same research process. It is a map for an independent reviewer, with explicit ways a proposed simplification could fail. It does not document peer review. The authoritative mathematical arguments are in [the manuscript](paper/journal/search.tex). Use [the supplement](REPRODUCE.md) for finite examples.

## Exact output on every tape

1. **Direction.** A later winner persists downwards. An earlier winner persists upwards. If the model promises only weak persistence, tie priorities must favor the later column. The row permutation of surviving columns can still be arbitrary. The two rows $(0,8,2)$ and $(1,7,3)$ defeat a transpose argument.
2. **Winner lists.** Consecutive winners compare in the required direction at their own winning rows and hence up to the current row. This is sufficient to scan to the first miss on each side. A retired row has no hit in any remaining column. Sample lists may include it, but no subsequent filter can emit another hit in that row. The two list portions use disjoint row ranges. Testing both sides is needed even if a side has a single row.
3. **Empty and repeated samples.** A formally constant cubic is handled by direct enumeration in the streaming procedure. Otherwise there are at most three preimages of a field element. Sample widths need not shrink strictly. The cutoff does shrink strictly, and the final three columns fit the buffer on any initial block. The stored version uses disjoint row and column differences on its stack.
4. **Quota recovery.** Two disjoint child sets cannot both place the first $\lceil h/2\rceil$ keys inside the first $h-1$ parent keys. If either child lacks capacity the computation already switched to a scan. An artificial pivot may be blank. Removing its artificial hits would change both the candidate rank and the retry event.
5. **Rank recovery.** Every refinement counts keys below the new interval against the same original candidate predicate. Subtract from $k$ even if the lower endpoint is inherited. The exact tests reject an empty or wide interval and require the target to remain inside. After two accepted contractions at most $36L_0/n\le36(u+n)$ cells remain. The fallback discards a prefix of a strict global order only after finding its exact last element.
6. **Arbitrary intervals.** A shared domain is needed for a two-column comparison. Reporters never call the provided key on a blank. The two endpoint types both matter. In the worked example the winners of the old runs cease to win on the same transition, and a competing column lies strictly inside the resulting new cell. The endpoint sweep must use the coalesced cell.

## Independent deterministic verification

1. In the three-row example the row order is a chain of inversion sets.
   At stage 2 the winners in the pending group are 2, 2 and 4. A miss
   in column 3 cannot justify stopping the middle row. On the other
   hand a marked miss to the right has a winning row further down
   and wins against every more distant column also in this row.
   The left direction uses the opposite order of rows.
2. When a column becomes light at stage $t$, its proposed count is
   exactly $t$. In a scan from the left, consider the last marked
   column before an unmarked inspection. It supplied a hit that
   passed the count check. Charge at most $t$ such inspections for
   this particular unmarked column from this direction, even in a
   rejected stream. No marked winner need be paid for by an untrusted
   estimate of the true cost of completing the run.
3. A row leaving after the layer step has an inspected miss better
   than all remaining keys in that row. Thus taking the least of
   inspected misses is sufficient for the global cut, including rows
   with zero proposed pairs. In the long-range example the key is
   $(j,i)$, the list proposes column 0 in every row except 0 and
   every resulting row prefix is exact. Only the global cut fails.
4. The independent program checks the proposed stream, using random
   access to the read-only matrix. No test establishes the input
   promises. The permutation lower bound uses duplicate detection.
   It does not apply to a promised set of distinct coordinates or to
   a stream grouped by row. The optional hybrid and the partial-input
   algorithms do not promise this output order.

## Expectations and conditioning

| Cost or event | Safe object to fix | Point requiring care |
|---|---|---|
| Gap for a light column | The column list light in an enclosing row interval and the row order | A list chosen from the sampled rows need not have the required distribution. The light list in the superset is a subset of the eligible columns at a visited node. |
| Product of gap and activity | A fixed list and the unconditional event of a large parent count | Integrating the minimum of the event probability and the inverse-square tail gives the $6/5$ norm with exponent $1/3$. Independence of the event is unnecessary. |
| Large overflowing call | Its deterministic group and row-length refinement | Its union has at most $2L$ rows. The intersection must be shared across all refinements. A different intersection for each length would invalidate the earlier-versus-last test. |
| Reused reporter for quota pivots | All partition coordinates of one entire trial | Complete requested prefixes determine lists and pivot ranks irrespective of traversal order. The cumulative write cap is an event on those coordinates. A time cap would lose this property. |
| Reused reporter for global selection | Pivot and both sets of affine parameters | A failed pass can be dominated by a complete pass on the original candidate set. The number of sampled keys and the order statistics of the sample are independent of reporting order. |
| Reached retry with index $t$ | Current attempt coordinates and the independent reporting seed | The earlier indicators are still four-wise independent. Conditioning on the failure history instead can severely distort the current price. At least five-wise independence of the attempt vectors is used by this proof. |
| Conflict moments | Endpoints, winner and immediate outside winners | An occurrence is exactly inclusion of at most three winners and avoidance of forbidden columns. Even four marked promotions leave at least sixteen independent coordinates for the absence estimate. For a fixed row the independent comparison sample has exactly one covering specification. |
| Backward row assignment | The cell of a fixed row at a fixed probability | The selected cell can be biased. A next-level hit is a necessary event. The fixed-row moment and Hölder's inequality give $O(d_r^{3/4}z^{1/10})$ at this level. |
| Visiting a bisected column block | The two attempts in its fixed immediate parent | Parent overflow is determined by labels alone when the cap charges all witness records, including duplicate endpoint types. Pairwise independence across depths suffices. The child may remain dependent on earlier ancestors. |
| Width of partial calls | Membership in any potential interval at depth $i$ | A uniform label lies in the union with probability at most $2^{-i}$. Each column is partial in at most two batches of positive rows. The number of batches can grow with output even with only two endpoints per column. |
| Restart schedule | The slow set of complete fair-bit tapes on this input | A start vertex is uniform. Use the expander-walk bound only for staying in the entire slow set. Neither independence of adjacent tapes nor independence after a timeout is available. |

## Arithmetic checks for a reader

- At a quota node, if $x\ge64h\ge128$, losing a child in the full test prefix takes a deviation of at least $x/14-1-h/2>x/18$. The combined coefficient is $13+2\cdot18^4(3/64+1/1024)=10059.53125$. It is below $128^2$.
- At the global pivot use $B=\lceil u/b\rceil$. The bound $u\le bB<2u$ is essential when $u\gg n$. The weight in one column after dividing by $B$ lies in $[0,1]$ even if all the chosen offsets agree.
- A field reduction is charged on the full tape once. A local rectangle may additionally reduce one uniform reporting cubic to a smaller prime. The factor $16$ applies per expected rectangle cost, and is not multiplied along the hierarchy. This separation also matters under retries.
- For $N=\min(m,n)$ the hierarchy rate is capped above by a monotone function of $N$. The distinction between $m$, a block width and $N$ is needed to justify the deterministic space cap on both tall and wide inputs.
- With $h=7r$ charge $g$ to the initial tape and at most $h\lfloor g/h\rfloor$ to the others. The sum through the first successful phase plus replay is at most $5g_*$. Relative to the initial tape this costs at most a factor of ten, and relative to another tape at most $10h$. The input and coins must be replayable. A time limit on a partially committed output stream would give duplicate answers.

## What the evidence cannot answer

The code relies on the input promise and on a word-cost arithmetic model for the asymptotic claims. Its timing is Python timing. The finite tests do not bound the tail on growing instances. The Lean files verify selected implications under their displayed assumptions. The entropy bound cannot rule out adaptive or deterministic linear reporting by a different algorithm. The affine example concerns one distribution and the charges of this procedure. An independent mathematical audit and [literature follow-up](ROUND10_PRIOR.md) remain necessary.
