# ResearchMath · 2027 feasibility studies

## 12 月 17 日第九轮审稿与随机位分析

**主攻 C，维持内部 L2。** [16 页英文修订稿](https://github.com/Anchen-AI4Math/ResearchMath/blob/a227f078bf23465f3f3957b858e8e2237cdb7748/projects/StructuredMinPlus/paper/README.md)给出完整全单调矩阵的阈值报告和选择算法。阈值报告可以在所有递归层共用一个随机多项式，最坏只用对数个随机位。两个选择推论的随机位界为期望值。第八轮主稿已做内部模拟审稿，本轮附录仍须独立复核。查新尚未确认优先权。

[第九轮报告与复现](shared/ROUND9.md) · [事前计划](shared/ROUND9_PLAN.md) · [内部审稿](shared/REFEREE9.md) · [首次分支计数](shared/lean/FirstTurn.lean) · [第八轮](shared/ROUND8.md) · [轻列计数](shared/lean/INCIDENCE.md) · [第七轮](shared/ROUND7.md) · [两侧覆盖](shared/lean/GUARD.md) · [第六轮](shared/ROUND6.md) · [样本引理](shared/lean/SAMPLING.md) · [列分配引理](shared/lean/ALLOCATION.md) · [第五轮](shared/ROUND5.md) · [第四轮](shared/ROUND4.md) · [第三轮](shared/ROUND3.md) · [第二轮及勘误](shared/ROUND2.md) · [首轮](shared/REVIEW.md) · [六项目固定版本](shared/studies.json) · [Lean 库看板](research/BOARD.md)

保留[一般整数 MinConv 硬度勘误](https://github.com/Anchen-AI4Math/ResearchMath/blob/a227f078bf23465f3f3957b858e8e2237cdb7748/projects/StructuredMinPlus/LITERATURE.md)和[受限赋值编码](https://github.com/Anchen-AI4Math/ResearchMath/blob/a227f078bf23465f3f3957b858e8e2237cdb7748/projects/StructuredMinPlus/OFFSET.md)。本轮只推进矩阵算法及其局部验证。

| 方向 | 本轮证据 | 12 月 21 日前的取舍 |
| --- | --- | --- |
| C · StructuredMinPlus | L2 [论文稿](https://github.com/Anchen-AI4Math/ResearchMath/blob/a227f078bf23465f3f3957b858e8e2237cdb7748/projects/StructuredMinPlus/paper/reporting.tex)。完整全单调矩阵上的批量阈值报告、逐行选择和全局选择均为期望 $O(m+n+K)$，$K$ 是各自的输出量。全局选择另需跨行比较。 | 独立复核附录 A–E 的相关抽样计费。继续核查先前工作和确定性方法。 |
| F · FineGrainedLean | L1 框架。[双出口引理](https://github.com/Anchen-AI4Math/ResearchMath/blob/c4868b9258564bcd4d64c73d0e4206463ecbca02/projects/FineGrainedLean/Return.lean) 已核验。76 条指令程序的全对判定与精确费用为纸面结论。 | 保留。需要第二条独立归约检验可复用性，暂不大规模形式化。 |
| B · AdaptiveSubsetSum | L2 限定表示定理。标准字对齐游程、移位和流合并给出同阶更新界。五类试验均输给最佳固定实现。 | 归档本题。保留紧例、计数器反例和代码。 |
| E · VerifiedBitDP | L1 局部验证。四个 Lean 引理覆盖进位、注入和单元差分。 | 暂停速度方向。只在完整跨字、动态带验证仍有空白时重开。 |
| D · CompactLRAT | L1 实验目标未达。固定顺序下删除批次有最优性证明，两个较大样例的端到端耗时增加。 | 暂停独立后处理。等有可许可的输入和检查器内融合方案再测。 |
| A · CertifiedClique | L1 通用缓存。30 张随机图上免费索引至多免去 605 / 218,753 次着色顶点处理。假孪生图直接压缩更好。 | 停止通用方案。重启需要预处理后仍有大量重复工作的图族。 |

考试周只需审查第一行的核心论证和最接近的已有定理。12 月 21 日按实际证据筛选，不为凑满三个方向降低门槛。

## Assignments

Opened on 15 December for the 16 December kickoff. All six reviews target
`main` independently. This [coordination PR](https://github.com/Anchen-AI4Math/ResearchMath/pull/8)
owns the tasks and cross-checks. The study PRs own the six reports and experiments
in each folder. While the PRs are open, use the pinned tree links for results.
The last column is a fixed revision, even if a PR receives later edits.

| Study | Brief | Branch | Ceiling | Review | Evidence |
| --- | --- | --- | ---: | --- | --- |
| A | [CertifiedClique](projects/CertifiedClique/TASK.md) | `m0/clique` | 3 h | [#9](https://github.com/Anchen-AI4Math/ResearchMath/pull/9) | [8737167](https://github.com/Anchen-AI4Math/ResearchMath/tree/8737167be2279cb0d1459a76d1e9437fdf408dfb/projects/CertifiedClique) |
| B | [AdaptiveSubsetSum](projects/AdaptiveSubsetSum/TASK.md) | `m0/subset` | 3 h | [#12](https://github.com/Anchen-AI4Math/ResearchMath/pull/12) | [a8fb576](https://github.com/Anchen-AI4Math/ResearchMath/tree/a8fb5765ff39adaa5ad5470d8b7b4856c5d236ef/projects/AdaptiveSubsetSum) |
| C | [StructuredMinPlus](projects/StructuredMinPlus/TASK.md) | `m0/minplus` | 4 h | [#11](https://github.com/Anchen-AI4Math/ResearchMath/pull/11) | [a227f07](https://github.com/Anchen-AI4Math/ResearchMath/tree/a227f078bf23465f3f3957b858e8e2237cdb7748/projects/StructuredMinPlus) |
| D | [CompactLRAT](projects/CompactLRAT/TASK.md) | `m0/lrat` | 3 h | [#10](https://github.com/Anchen-AI4Math/ResearchMath/pull/10) | [457df59](https://github.com/Anchen-AI4Math/ResearchMath/tree/457df599d2bf4f4c07e49a8c9eb1cdf48f582d58/projects/CompactLRAT) |
| E | [VerifiedBitDP](projects/VerifiedBitDP/TASK.md) | `m0/bitdp` | 2 h | [#14](https://github.com/Anchen-AI4Math/ResearchMath/pull/14) | [f806777](https://github.com/Anchen-AI4Math/ResearchMath/tree/f8067777ad5e8cbece8f83a094c6096b10eeb998/projects/VerifiedBitDP) |
| F | [FineGrainedLean](projects/FineGrainedLean/TASK.md) | `m0/fine` | 2 h | [#13](https://github.com/Anchen-AI4Math/ResearchMath/pull/13) | [c4868b9](https://github.com/Anchen-AI4Math/ResearchMath/tree/c4868b9258564bcd4d64c73d0e4206463ecbca02/projects/FineGrainedLean) |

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
