# ResearchMath · 2027 feasibility studies

## 12 月 16 日第二轮评审

**集中审查 StructuredMinPlus，保留 FineGrainedLean 作验证方向。** AdaptiveSubsetSum 的论证可以从现有压缩位图技术直接推导，结束独立论文探索。其余三项暂缓。L2 只覆盖表中具体命题，尚无一项确认原创性。

[第二轮评审、压力用例与复现](shared/ROUND2.md) · [首轮记录](shared/REVIEW.md) · [六项目固定版本](shared/studies.json) · [Lean 库看板](research/BOARD.md)

**勘误**　一般整数 Min-Plus 卷积已有真次二次算法。撤回旧条件下界。另见[算术张量几何在普通卷积上的推论](https://github.com/Anchen-AI4Math/ResearchMath/blob/5a22deaa36a030d4398415763fad170f0572d8e0/projects/StructuredMinPlus/TENSOR.md)，该推论只限定模型中的线路成本。

| 方向 | 本轮证据 | 12 月 21 日前的取舍 |
| --- | --- | --- |
| C · StructuredMinPlus | L2 纸面证明。在原下标处分别修改最少 $a,b$ 个值可恢复凸性时，精确卷积的确定性时间为 $O(N+ab)$，空间为 $O(N)$。 | 主攻。优先查找已有的禁用位置行最小值算法，尤其是高度不平衡的情形。 |
| F · FineGrainedLean | L1 框架。Lean 核验 28 条指令的编码程序，输入已有 $L$ 对交错位时恰好执行 $19L+8$ 步。 | 保留。下一步检验同一费用组合定理能否覆盖两段真实程序，并处理维度信息。 |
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
| C | [StructuredMinPlus](projects/StructuredMinPlus/TASK.md) | `m0/minplus` | 4 h | [#11](https://github.com/Anchen-AI4Math/ResearchMath/pull/11) | [5a22dea](https://github.com/Anchen-AI4Math/ResearchMath/tree/5a22deaa36a030d4398415763fad170f0572d8e0/projects/StructuredMinPlus) |
| D | [CompactLRAT](projects/CompactLRAT/TASK.md) | `m0/lrat` | 3 h | [#10](https://github.com/Anchen-AI4Math/ResearchMath/pull/10) | [457df59](https://github.com/Anchen-AI4Math/ResearchMath/tree/457df599d2bf4f4c07e49a8c9eb1cdf48f582d58/projects/CompactLRAT) |
| E | [VerifiedBitDP](projects/VerifiedBitDP/TASK.md) | `m0/bitdp` | 2 h | [#14](https://github.com/Anchen-AI4Math/ResearchMath/pull/14) | [f806777](https://github.com/Anchen-AI4Math/ResearchMath/tree/f8067777ad5e8cbece8f83a094c6096b10eeb998/projects/VerifiedBitDP) |
| F | [FineGrainedLean](projects/FineGrainedLean/TASK.md) | `m0/fine` | 2 h | [#13](https://github.com/Anchen-AI4Math/ResearchMath/pull/13) | [614fa76](https://github.com/Anchen-AI4Math/ResearchMath/tree/614fa76b60b2f472204ad3fcc18ed3a975055c51/projects/FineGrainedLean) |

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
