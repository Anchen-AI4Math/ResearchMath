# Journal study · 23–24 December 2026

The [journal source](paper/journal/README.md) replaces the older draft
for review. The analysis and tests are ready for independent examination.
Keep the result at internal draft level. See [replay](REPRODUCE.md),
[prior work](ROUND10_PRIOR.md) and [points to reconstruct](REVIEW10.md).

1. Reconstruct the proof of the adaptive row cover from first principles.
   In particular check the common intersection, both fourth-moment tails,
   truncation using a completed nested sample, and all small scales.
2. Check the fixed-row conflict argument, preimages at depth, the cap on
   duplicate witnesses and independence under the single-parent event.
   In both selectors track the exact events that trigger a retry.
3. In the deterministic verification argument, check the nearest marked
   neighbor charge up to the first excess, including the case of one
   surviving marked column. Check that a missed winner really accounts
   for the minimum excluded key after each row retirement. The optional
   deterministic start may violate the prescribed stream order.
4. Verify the distinction between the public 17 December draft and the
   later manuscript. Follow up on the unresolved primary sources and
   independent comparison with discrete-envelope, verification and
   staircase work.
5. Deterministic linear reporting, worst-case output delay and the linear
   column term with only polylogarithmic row overhead remain open here.

## Historical decision after round nine · 17 December

Retain [the candidate manuscript](paper/README.md) at L2. The earlier
nine-page version received an internal manuscript-only review. The
new random-bit argument needs its own full independent review.

1. Start with [Appendices A–E](paper/reporting.tex) alone. Reconstruct
   the gap bound for nested samples and the quota-tree first-turn sum.
   Check the use of original column IDs, costs at absent levels, all
   caps and the difference between worst-case and expected bits. If a
   step fails, isolate the failing extension from the uniform-sample result.
2. For priority, obtain a lawful full copy of Millman et al. (ISVD 2012)
   if available. Compare discrete envelopes and randomness-efficient
   geometric algorithms at the level of the actual allowed operations.
   Keep the [source audit](ROUND9_PRIOR.md) current.
3. A sharper deterministic question is whether the first partition
   can use information across several rows. Appendix F eliminates
   every-other-rank sampling from any single reference row. It leaves
   arbitrary deterministic algorithms open.
4. If useful, formalize a finite fourth-moment or density lemma after
   the proof review. Avoid a library-wide probabilistic development.

No broader speed claim, public submission or venue decision follows
from this internal milestone.
