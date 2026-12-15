# ResearchMath · 2027 feasibility studies

Work opened 2026-12-15 for the 16 December kickoff. [Existing library board](research/BOARD.md).
The studies have independent draft branches from 916c904. Read each task before
working and check open PRs. Protect main and other research checkouts.

| Study | Task | Branch | Budget ceiling |
| --- | --- | --- | ---: |
| A | [CertifiedClique](projects/CertifiedClique/TASK.md) | `m0/clique` | 3 h |
| B | [AdaptiveSubsetSum](projects/AdaptiveSubsetSum/TASK.md) | `m0/subset` | 3 h |
| C | [StructuredMinPlus](projects/StructuredMinPlus/TASK.md) | `m0/minplus` | 4 h |
| D | [CompactLRAT](projects/CompactLRAT/TASK.md) | `m0/lrat` | 3 h |
| E | [VerifiedBitDP](projects/VerifiedBitDP/TASK.md) | `m0/bitdp` | 2 h |
| F | [FineGrainedLean](projects/FineGrainedLean/TASK.md) | `m0/fine` | 2 h |

## Research protocol

Work toward a possible 2027 submission. First falsify the idea or isolate a new
question. Read current papers and public implementations, link primary sources
and compare their hypotheses, costs and guarantees. Record what a reader could
already derive from prior work. Prefer a small reproducible example, a proof and
an attempted counterexample over scaling up. Label conjectures, conditional
results, experiments and checked proofs separately. No presumption of novelty.

Use one branch and worktree per worker. Stay in the assigned project. Follow
[resource policy](research/RESOURCE_POLICY.md), [measurement](shared/benchmarks/README.md)
and [Lean guidance](shared/lean/README.md). Use public licensed material only.
Submit reviewable commits through draft PRs. No forced pushes or merges.

Each project keeps LITERATURE.md for competing results and sources, HYPOTHESES.md
for the precise open question and potential contribution, PROGRESS.md for runs and
state, RESULTS.md for statements, evidence and scope, FAILED.md for discarded
approaches and counterexamples, and NEXT.md for the next decisive test and
investment recommendation. Cite the exact evidence when changing a level.

| Level | Evidence needed for the specific claim |
| --- | --- |
| L0 | A question with a falsifiable test |
| L1 | Preliminary reasoning or reproducible pilot |
| L2 | Rigorous proof with explicit assumptions or sufficient controlled experiments |
| L3 | Confirmed originality and a defensible paper contribution |
| L4 | Independent reproduction, complete verification and submission package |

Levels are independent of kernel and PR status. Discontinue or redirect on prior
coverage, a false premise, a gain only over a weak baseline, an unbounded search
without a methodological contribution or a claim we cannot explain and defend.

## Review calendar

| Target | Decision |
| --- | --- |
| 2026-12-16 | Launch six studies. Treat hours as ceilings. Keep human review short. |
| 2026-12-21 | Aim for two L2 claims. Select at most three projects by evidence and novelty. |
| 2026-12-28 | Retain at most two. Require a second test or independent proof check. |
| 2027-01-11 | Begin concentrated research. |
| 2027-01-25 | Select one paper if warranted. Write down the strongest competing theorem. |
| 2027-02-14 | Internal draft, proofs, limitations and reproducibility package. |
| 2027-02 to 07 | Check venue scope, deadlines and disclosure requirements before submission. |

No deadline overrides the evidence standard.
