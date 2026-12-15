# ResearchMath · 2027 feasibility studies

## 12 月 15 日首轮评审

**优先复核 StructuredMinPlus。** 六项已有可复现实验或局部证明。两个限定命题达到内部 L2 门槛。所有成果都是草稿，均未确认原创性。下列级别只覆盖写明的命题。完整验证、独立外审和论文贡献仍待判断。

| 排序 | 证据等级与范围 | 本轮结论 | 12 月 21 日前的决定性检查 |
| --- | --- | --- | --- |
| 1 · C | L2，纸面算法界 | 未知异常位置也能在 $O(N+K^2)$ 时间内求精确卷积。一次合并后，异常数可能从 1 增至线性。 | 优先核查最接近的文献，以及双侧异常和非平衡情形的复杂度。 |
| 2 · B | L2，限定表示模型 | 混合表示长度最多为最优覆盖的 3 倍。两轮计时五类均输给最佳固定实现。 | 仅保留理论查重。若标准压缩位图可直接推出完整更新界，停止。 |
| 3 · F | L1，归约支撑 | Lean 组合了两条归约的正确性和抽象费用，复用了 3SUM 的机器语义。 | 给出一次完整批量编码的内存与费用证明，优先检查字宽条件。 |
| 4 · E | L1，局部验证 | 四个 Lean 引理覆盖进位、注入和单元差分。带状位并行已有强基线。 | 暂停速度方向。只在完整跨字、动态带验证仍有空白时重开。 |
| 5 · D | L1，实验目标未达 | 固定顺序下删除批次有最优性证明，两个较大样例的端到端耗时增加。 | 暂停独立后处理方案。只有在数据许可明确且可融合进检查器时重测。 |
| 6 · A | L1，停止通用缓存 | 30 张随机图上免费索引至多免去 605 / 218,753 次着色顶点处理。假孪生图直接压缩更好。 | 等待预处理后仍有足够重复工作的图族。 |

[评审依据与复现入口](shared/REVIEW.md) · [六个分支的固定版本](shared/studies.json) · [原有 Lean 库看板](research/BOARD.md)

这些是提前启动后的建议。12 月 21 日再按证据筛选，保留少于三个方向也可以。人力优先留给考试，不需要每天跑全套测试。

## Assignments

Opened on 15 December for the 16 December kickoff. All six reviews target
`main` independently. This [coordination PR](https://github.com/Anchen-AI4Math/ResearchMath/pull/8)
owns the tasks and cross-checks. The study PRs own the six reports and experiments
in each folder. While the PRs are open, use the pinned tree links for results.
The last column is a fixed revision, even if a PR receives later edits.

| Study | Brief | Branch | Ceiling | Review | Evidence |
| --- | --- | --- | ---: | --- | --- |
| A | [CertifiedClique](projects/CertifiedClique/TASK.md) | `m0/clique` | 3 h | [#9](https://github.com/Anchen-AI4Math/ResearchMath/pull/9) | [8737167](https://github.com/Anchen-AI4Math/ResearchMath/tree/8737167be2279cb0d1459a76d1e9437fdf408dfb/projects/CertifiedClique) |
| B | [AdaptiveSubsetSum](projects/AdaptiveSubsetSum/TASK.md) | `m0/subset` | 3 h | [#12](https://github.com/Anchen-AI4Math/ResearchMath/pull/12) | [b3ad08c](https://github.com/Anchen-AI4Math/ResearchMath/tree/b3ad08cfea98025460df9f4389b4525325cee9cc/projects/AdaptiveSubsetSum) |
| C | [StructuredMinPlus](projects/StructuredMinPlus/TASK.md) | `m0/minplus` | 4 h | [#11](https://github.com/Anchen-AI4Math/ResearchMath/pull/11) | [652c138](https://github.com/Anchen-AI4Math/ResearchMath/tree/652c138571becf15d68b577eef355087d3ea6932/projects/StructuredMinPlus) |
| D | [CompactLRAT](projects/CompactLRAT/TASK.md) | `m0/lrat` | 3 h | [#10](https://github.com/Anchen-AI4Math/ResearchMath/pull/10) | [457df59](https://github.com/Anchen-AI4Math/ResearchMath/tree/457df599d2bf4f4c07e49a8c9eb1cdf48f582d58/projects/CompactLRAT) |
| E | [VerifiedBitDP](projects/VerifiedBitDP/TASK.md) | `m0/bitdp` | 2 h | [#14](https://github.com/Anchen-AI4Math/ResearchMath/pull/14) | [f806777](https://github.com/Anchen-AI4Math/ResearchMath/tree/f8067777ad5e8cbece8f83a094c6096b10eeb998/projects/VerifiedBitDP) |
| F | [FineGrainedLean](projects/FineGrainedLean/TASK.md) | `m0/fine` | 2 h | [#13](https://github.com/Anchen-AI4Math/ResearchMath/pull/13) | [59278e3](https://github.com/Anchen-AI4Math/ResearchMath/tree/59278e3a8750dc105198f0debd1d28fb188cffe3/projects/FineGrainedLean) |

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
