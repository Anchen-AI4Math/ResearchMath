# Investment recommendation · 2026-12-16

**Archive B as an independent paper candidate.** The specified stop test
was met. The [source review and derivation](REVIEW.md) recover the complete
per-prefix bound from existing compressed bitmap techniques. A speed claim
also lacks support. Retain the proofs and negative measurements as a
comparison for future work.

Reopen only for a materially stronger question. Two possibilities remain
untested. One is an update-sensitive bound that can skip untouched parts
of the stream. The other permits a new common divisor of the support at
each prefix. A divisor decrease by a factor q dilates old positions by q.
For q = 2 the two copies can fill an interval even if the intermediate
alternating bitmap would be long. Any claim must charge GCD maintenance,
the dilation, and all additional word primitives. No further implementation
or timing runs are scheduled for the present hypothesis.
