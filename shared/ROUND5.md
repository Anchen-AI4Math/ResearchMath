# 第五轮评审 · 2026 年 12 月 17 日

[事前计划](ROUND5_PLAN.md) · [研究看板](../RESEARCH_BOARD.md) · [六个固定版本](https://github.com/Anchen-AI4Math/ResearchMath/blob/b1e20eb119036d61c10bc92ba64a55bad760978e/shared/studies.json) · [第四轮](ROUND4.md)

**决策**　继续研究 C 的矩阵选择问题，主张保持 L2。新算法允许每行需要的答案数任意变化。已经证明当前策略有时会反复读到同一批列。下一步的核心是怎样避免重做这些工作。F 保持原提交，B 归档，A、D、E 暂停。

## 一条可检验的算法结论

[完整纸面证明](https://github.com/Anchen-AI4Math/ResearchMath/blob/6844badc960a8132c62eed50e0a2e1de5d03bec1/projects/StructuredMinPlus/FRONTIER.md) · [实现](https://github.com/Anchen-AI4Math/ResearchMath/blob/6844badc960a8132c62eed50e0a2e1de5d03bec1/projects/StructuredMinPlus/frontier.py) · [正例与反例](https://github.com/Anchen-AI4Math/ResearchMath/blob/6844badc960a8132c62eed50e0a2e1de5d03bec1/projects/StructuredMinPlus/FRONTIER_LIMITS.md) · [查新](https://github.com/Anchen-AI4Math/ResearchMath/blob/6844badc960a8132c62eed50e0a2e1de5d03bec1/projects/StructuredMinPlus/ROUND5_PRIOR.md)

对一个完整的 $m$ 行 $n$ 列矩阵，每次查询一个元素花常数时间。同值时原列号小的优先。任意两列中，若右列在某行更好，它在后续各行仍更好。要求按行报告前 $q_i$ 个列号，输出内部不排序。令 $Q=\sum_i q_i$。

略去零配额，将其余配额分别向上取整到二次幂。用每段最左侧的最大值作根，在其左右递归构造最大笛卡尔树。空树编号为 0，两个孩子编号不等时取较大者，相等时加 1。根的编号是 Strahler 数 $S$。全零情况只需扫一遍配额，其余情况有

$$
T=O(m+nS+Q),\qquad \text{空间}=O(m+n+Q).
$$

- **分层。** 每段沿编号较大的孩子走，并吸收侧枝里与父节点配额取整后相等的行。把选中的行拆成两组，各用上轮的单调算法多取一些答案。留下的子段编号下降，最大配额至少减半。
- **分配列。** 两侧边界行已知的答案可以限制下一层每段要找的列。在同一层按需求从大到小处理。一列被某段独占前，分别用左、右边界给出证据，保证其他较小需求的行段都不再需要它。每段自己的边界答案仍保留。
- **计费。** 每层最多独占 $n$ 列。边界两侧分别保留可缩短的答案表。每层合计复制的边界列数按当层选中行的配额支付，跨层总数为 $O(Q)$。显式禁位可以先把禁位数加入各行有效配额，再过滤。此时树参数也以增补后的配额为准。

## 两个有区分度的例子

| 配额或输入 | 结果 | 解释 |
| --- | --- | --- |
| 递减阶梯后插入高峰，多次重复 | $S=2$，即使不同规模和上升次数都无界也只需两层 | 上轮实现的三个费用估计在该族的最小值为 $\Theta(n\log n)$，新策略为 $O(n)$。这是算法分析的比较。 |
| 完美二叉树的中序配额，矩阵为到各行中心的距离 | $S=h$，$n=\Theta(Q)$，当前策略有 $\Omega(nh)$ 次单独列分配 | 即使在 Monge 矩阵上，也不能直接删去 $S$。只限制当前显式分配算法。 |

[独立检查](scripts/review_frontier.py) 在树高 2、4、6、8、10 上核对闭式计数。高度 10 时有 1,023 行、86,016 列、5,120 个输出，累计独占列 464,894 次。另一个五行反例取配额 $(1,16,8,16,1)$，按行号先处理小请求会漏掉列号 32（从 0 开始编号），它是中间行第五好的答案。

## 证据和限制

- [前人结果](https://www.osti.gov/servlets/purl/5241353) 也可定位每行前 $k$ 个元素。该报告第 9 页与第 15 页已经直接核对。Kravets–Park 期刊正文仍待核查。针对性回引检索不足以确认原创性。[Chan 定理 5.2](https://par.nsf.gov/servlets/purl/10300143#page=13) 仍为任意配额的重要随机对照。$S$ 大时，新确定性界可能更高。一般配额的线性算法和 Chan 所提的改进期望界都还没有得到。
- [局部 Lean 证明](lean/REPLAY.md) 用空位数与回放队列长度验证上轮批量栈不会跨入更高层。四条定理和三个实例通过。没有核验整段 Python、此次树算法或时间复杂度。
- [本地脚本记录](https://github.com/Anchen-AI4Math/ResearchMath/blob/6844badc960a8132c62eed50e0a2e1de5d03bec1/projects/StructuredMinPlus/PROGRESS.md) 包括 41,216 组穷举、640 组随机输入、29,523 种分层、58,596 个后继查询和六个错误输入拒绝。另有八个种子的 8,000 组本地测试，覆盖 14,891,091 个单元格、391,419 个禁位。边界读量常数调整后逐种子计数全部一致。
- [独立排序对照](scripts/row_digest.py) 采用 1,023 行、4,096 列的合成整数矩阵。本地算法与直接排序耗时分别为 1.983 秒、1.830 秒。远端模型仅收到数学题面，在私有 OpenMathOS 上独立用 Python 3.12.14 直接排序，报告 0.852 秒。三方均选出 120,816 个列号，列号和 247,068,172，取值和 4,927,555,098，逐行结果的 SHA-256 为 `1e3eb16ae23137934b1c7fcfaf4a96143c1fe2bf09a63e5e89b33733e77f5af9`。远端没有运行本轮研究代码。未观察到本地相对排序的速度优势。
- 根库提交 `916c9042a63d5314bacc5c42ed8c170d3aef6669`。Python 3.14.7、Lean 4.36.0、Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`。单线程增量构建 16.00 秒，99 个声明审计 25.56 秒，独立重放 5,301 个声明 16.86 秒。脚本测试六项、错误证书拒绝及索引同步通过。无类型错误，Nanoda 有一处 `Unable to print axioms` 显示诊断。根库 CI 单独运行。

## 复现

在协调分支执行。仓库须已有固定清单中的提交对象，目标目录须为新目录。根库在上述基础提交另跑 `python -B scripts/verify.py`。

```sh
python -B shared/scripts/snapshot.py artifacts/M0-20261217-r5
cd artifacts/M0-20261217-r5
python -B -S projects/StructuredMinPlus/check_frontier.py
python -B -S projects/StructuredMinPlus/batch_frontier.py
python -B -S shared/scripts/review_frontier.py
python -B -S shared/scripts/row_digest.py
lean -j1 -DwarningAsError=true shared/lean/Replay.lean
lean -j1 -DwarningAsError=true projects/StructuredMinPlus/QuotaCut.lean
```
