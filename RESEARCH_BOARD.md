# ResearchMath · 2027 feasibility studies

## 12 月 17 日第三轮评审

**主攻 C，保留 F。** 已有的固定秩选择算法足以推出原先的有界度数引理。现在最值得查新的是仅按禁用位置总数收费的矩阵搜索算法。L2 只覆盖具体命题，未确认原创性，本轮没有 L3。

[第三轮报告与复现](shared/ROUND3.md) · [事前计划](shared/ROUND3_PLAN.md) · [第二轮及勘误](shared/ROUND2.md) · [首轮](shared/REVIEW.md) · [六项目固定版本](shared/studies.json) · [Lean 库看板](research/BOARD.md)

保留[整数 MinConv 下界的撤回记录](https://github.com/Anchen-AI4Math/ResearchMath/blob/09ab25b38b4db5d7d49fe83354256b5bbc5d97e7/projects/StructuredMinPlus/LITERATURE.md)。[算术张量支线](https://github.com/Anchen-AI4Math/ResearchMath/blob/09ab25b38b4db5d7d49fe83354256b5bbc5d97e7/projects/StructuredMinPlus/VALUATION.md) 得到一个精确素数赋值编码的充要条件，不能推广为一般 RAM 下界。

| 方向 | 本轮证据 | 12 月 21 日前的取舍 |
| --- | --- | --- |
| C · StructuredMinPlus | L2 [纸面证明](https://github.com/Anchen-AI4Math/ResearchMath/blob/09ab25b38b4db5d7d49fe83354256b5bbc5d97e7/projects/StructuredMinPlus/MASKED.md)。完整、可查询、按最左极小值全单调的矩阵，在任意 $H$ 个显式禁位下可用确定性 $O(R+u+H)$ 时间求每行最左可用极小值。按列输入时额外空间为 $O(R+u)$。 | 优先排查任意禁位与可变配额问题的重叠。原卷积界仍是 $O(N+ab)$。 |
| F · FineGrainedLean | L1 框架。[Lean 核验](https://github.com/Anchen-AI4Math/ResearchMath/blob/25d78473ee0720ee42886eac2aa3b5764963575d/projects/FineGrainedLean/RESULTS.md) 两段程序连接后检查指定一对向量，精确费用 $19nd+9d+27$ 步。 | 检验带返回的调用约定和第二条实际归约。尚未核验全对搜索。 |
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
| C | [StructuredMinPlus](projects/StructuredMinPlus/TASK.md) | `m0/minplus` | 4 h | [#11](https://github.com/Anchen-AI4Math/ResearchMath/pull/11) | [09ab25b](https://github.com/Anchen-AI4Math/ResearchMath/tree/09ab25b38b4db5d7d49fe83354256b5bbc5d97e7/projects/StructuredMinPlus) |
| D | [CompactLRAT](projects/CompactLRAT/TASK.md) | `m0/lrat` | 3 h | [#10](https://github.com/Anchen-AI4Math/ResearchMath/pull/10) | [457df59](https://github.com/Anchen-AI4Math/ResearchMath/tree/457df599d2bf4f4c07e49a8c9eb1cdf48f582d58/projects/CompactLRAT) |
| E | [VerifiedBitDP](projects/VerifiedBitDP/TASK.md) | `m0/bitdp` | 2 h | [#14](https://github.com/Anchen-AI4Math/ResearchMath/pull/14) | [f806777](https://github.com/Anchen-AI4Math/ResearchMath/tree/f8067777ad5e8cbece8f83a094c6096b10eeb998/projects/VerifiedBitDP) |
| F | [FineGrainedLean](projects/FineGrainedLean/TASK.md) | `m0/fine` | 2 h | [#13](https://github.com/Anchen-AI4Math/ResearchMath/pull/13) | [25d7847](https://github.com/Anchen-AI4Math/ResearchMath/tree/25d78473ee0720ee42886eac2aa3b5764963575d/projects/FineGrainedLean) |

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
