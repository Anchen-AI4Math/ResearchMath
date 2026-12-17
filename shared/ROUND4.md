# 第四轮评审 · 2026 年 12 月 17 日

[事前计划](ROUND4_PLAN.md) · [研究看板](../RESEARCH_BOARD.md) · [本轮六项目固定版本](https://github.com/Anchen-AI4Math/ResearchMath/blob/82fb081fee332cc1f90d6faba20f5fc457d81911/shared/studies.json) · [上一轮](ROUND3.md)

**继续 C 的矩阵选择方向，F 作为辅助案例。** 最值得审查的是一个确定性的矩形矩阵算法。纸面推导覆盖等额和单调配额，保留任意配额的缺口。没有认定论文创新。B 继续归档，A、D、E 继续暂停。

## C · 每行报告前若干列

[完整证明](https://github.com/Anchen-AI4Math/ResearchMath/blob/547fd064d29867c4a23e11007a1f5a517b3552f4/projects/StructuredMinPlus/QUOTAS.md) · [核心实现](https://github.com/Anchen-AI4Math/ResearchMath/blob/547fd064d29867c4a23e11007a1f5a517b3552f4/projects/StructuredMinPlus/quotas.py) · [查新](https://github.com/Anchen-AI4Math/ResearchMath/blob/547fd064d29867c4a23e11007a1f5a517b3552f4/projects/StructuredMinPlus/ROUND4_PRIOR.md) · [反例](https://github.com/Anchen-AI4Math/ResearchMath/blob/547fd064d29867c4a23e11007a1f5a517b3552f4/projects/StructuredMinPlus/FAILED.md) · [实验记录](https://github.com/Anchen-AI4Math/ResearchMath/blob/547fd064d29867c4a23e11007a1f5a517b3552f4/projects/StructuredMinPlus/PROGRESS.md)

输入是完整可常数时间查询的 $m$ 行 $n$ 列矩阵。在每行按值排序，相同值按原列号决定先后。若右列在某行更优，那么它在下方各行仍更优。每行要求输出前 $q_i$ 个列号，输出内部不要求有序。

**L2 纸面结论**　若去掉零配额后的序列单调，则确定性时间和空间均为 $O(m+n+Q)$，其中 $Q=\sum_i q_i$。所有行同取 $k\ge1$ 个时为 $O(n+mk)$。若另有显式禁位，每行需把禁位数加入实际配额，增补后的配额单调时保留线性界。上轮[每行只求一个合法最小值](https://github.com/Anchen-AI4Math/ResearchMath/blob/547fd064d29867c4a23e11007a1f5a517b3552f4/projects/StructuredMinPlus/MASKED.md) 的定理仍适用于任意禁位分布。

### 两步证明

1. **缩减列数。** 按配额非增方向扫描。每层保留两倍配额的列，有足够多更靠右的新列胜过阈值时，删除旧列的劣半部分并重新处理新列。永久删除的列能支付重新处理费用。已经在更早行出局的列只要胜过来列，就足以令来列在那一行出局，即使那一行的配额更大。最终至多保留 $3Q$ 列。
2. **分组恢复。** 先直接处理前四行。对后续每四行的最后一行，递归请求本组首行配额的两倍，至多取全部列。前一组的四个配额为这次请求支付费用，所以递归请求总量至多减至一半。按照锚点答案的列号切分，再从链表头扫描。越过切点的未选列在本组不可能入选，切点之前的未选列只需参与本组，此后永久删除。

若配额非减，同时反转两个坐标轴并保留原始破同分规则。只把配额从 1 改到 3 就可能使原方向的删除失效。两行同为 $(2,1,0,3,4,\dots,12)$ 时，前向栈会删掉第二行仍需要的第 0 列。对任意配额，程序比较两个单调上包络和按数量级分组的费用。尚未得到总线性保证。

### 该与谁比较

| 结果 | 范围 | 时间 |
| --- | --- | --- |
| [Kravets–Park](https://link.springer.com/article/10.1007/BF02090398) | 每行同取 $k$ 个 | 确定性 $O(k(m+n))$ |
| [Chan 2021 定理 5.2](https://par.nsf.gov/servlets/purl/10300143#page=13) | 各行任意正配额，无序列举 | 期望 $O((n+Q)\log^* n)$ |
| 本轮 | 正配额单调，无序列举 | 确定性 $O(m+n+Q)$ |

已核对 Chan 的定理及备注，另一个期望界是 $O((m+n)\log^{(c)} n+Q)$，其中 $c$ 是任意固定正整数。[伴随论文定理 3.3](https://par.nsf.gov/servlets/purl/10300146#page=10) 讨论每行第 $k_i$ 小。两篇接受稿补齐了前次查新的缺口。若每行同取 $k$，相对首行所列确定性公式，优势体现在宽矩阵且 $k$ 增长时。对方阵两者已经同阶。Chan 关于任意配额的公开问题仍未解决。后续论文和更早文献的中间引理仍需独立比对。

### 回到卷积与算术张量

- [卷积见证](https://github.com/Anchen-AI4Math/ResearchMath/blob/547fd064d29867c4a23e11007a1f5a517b3552f4/projects/StructuredMinPlus/witnesses.py)　一个输入任意，另一个凸。对每个输出取指定数量的最优拆分下标。原始需求单调时，两端有效配对数的限制使截断后的需求至多先增后减。拆成两段，总时间为两个输入长度与实际输出总数之和的线性量级。两个输入均带编辑的 $O(N+ab)$ 界未改变。
- [赋值编码](https://github.com/Anchen-AI4Math/ResearchMath/blob/547fd064d29867c4a23e11007a1f5a517b3552f4/projects/StructuredMinPlus/OFFSET.md)　标量整数双线性模型允许每个输出自带固定非负偏移，读取上限 $T\ge M$，其中 $M$ 是最大输入成本。素数仍须严格大于最大配对数。在边界 $T=M$ 时，可以把成本 $M$ 编成零，故旧的最高成本精确赋值断言需要修改。证明使用差分与归一化，未得到一般 RAM 下界。

## F · 从指定一对到全对枚举

[双出口规则与程序](https://github.com/Anchen-AI4Math/ResearchMath/blob/c4868b9258564bcd4d64c73d0e4206463ecbca02/projects/FineGrainedLean/Return.lean) · [精确公式与证明](https://github.com/Anchen-AI4Math/ResearchMath/blob/c4868b9258564bcd4d64c73d0e4206463ecbca02/projects/FineGrainedLean/RESULTS.md) · [独立重放](https://github.com/Anchen-AI4Math/ResearchMath/blob/c4868b9258564bcd4d64c73d0e4206463ecbca02/projects/FineGrainedLean/PROGRESS.md)

Lean 核验了含程序计数器重定位、两种返回值和哨兵条件的通用调用规则。76 条指令程序用一次编码结果遍历所有红蓝向量对。假定 $n,d\ge1$，已有合法交错位和尾部维度，$L=nd$。没有正交对时的精确步数为 $19L+19+n^2(9d+22)+4n$。首次成功时的步数另见证明。一般规模结论是纸面论证。有限例覆盖了循环重入时 150 步超时、151 步接受、错误维度和隐式拒绝。无速度提升、完整输入验证或第二条独立归约。框架仍为 L1。

## 验证与复现

| 核验 | 本轮结果 |
| --- | --- |
| 矩阵选择 | 44,991 组小例穷举，960 组随机输入，6 个错误输入拒绝测试，另有边界与反例。 |
| [独立回退测试](scripts/review_quotas.py) | 8 个强制连续回退构造，深至 2,049 层。缩减阶段共 6,430 次弹出、45,192 次列重处理，余留未满高层的情况也通过。首轮 1.669 秒。 |
| 远端任务 | 单工作进程，八个种子合计 12,000 个矩阵、19,578,215 个格、616,197 个禁位。Python 3.12.14 运行 8.491 秒，本地 3.14.7 运行 28.081 秒。三个源码哈希和逐种子计数一致，仅作复现。 |
| 卷积与编码 | 17,280 组小型卷积、500 组随机卷积对照直接排序，赋值模型枚举 535,537 组系数，另查 16 个截断边界。 |
| [局部 Lean 核验](https://github.com/Anchen-AI4Math/ResearchMath/blob/547fd064d29867c4a23e11007a1f5a517b3552f4/projects/StructuredMinPlus/QuotaCut.lean) | 四条引理的公理依赖均为空。覆盖支配关系传递和切点两侧的排除证书，未覆盖回退、递归或复杂度。F 的离线重放审计 814 个声明。 |
| 根库 | 提交 `916c9042a63d5314bacc5c42ed8c170d3aef6669`，Lean 4.36.0，Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`。单线程增量构建 18.01 秒，99 个声明审计 26.88 秒，重放 5,301 个声明 17.25 秒。脚本 6 项、错误证书拒绝和索引同步通过。无类型错误，有一处 Nanoda 的 `Unable to print axioms` 显示诊断。 |

在协调分支检出执行，Git 对象库需包含清单中的提交，目标目录须为新目录。最后一行可追加本地公开 3SUM 检出路径以离线重放，本轮采用此方式。根库另在基础提交执行 `python -B scripts/verify.py`。根库 CI 不包含独立研究脚本。

```sh
python -B shared/scripts/snapshot.py artifacts/M0-20261217-r4
cd artifacts/M0-20261217-r4
python -B -S shared/scripts/review_quotas.py
python -B -S projects/StructuredMinPlus/check_quotas.py
python -B -S projects/StructuredMinPlus/witnesses.py
python -B -S projects/StructuredMinPlus/check_offset.py
python -B -S projects/StructuredMinPlus/batch_quotas.py
lean -j1 -DwarningAsError=true projects/StructuredMinPlus/QuotaCut.lean
python -B projects/FineGrainedLean/replay.py
```

## 下次决策

先复核批量回退与已有等配额算法的关系，再攻配额反复升降的实例。若发现同阶前人定理，停止把该特例作为独立论文核心。只在纸面结论经得住审查后考虑扩展形式化。
