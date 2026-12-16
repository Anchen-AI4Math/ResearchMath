# M0 负责人复核记录 · 2026-12-15

[回到研究看板](../RESEARCH_BOARD.md) · [首轮固定版本](https://github.com/Anchen-AI4Math/ResearchMath/blob/023879476aa6d0ed0268e2c5651fb37fd714a9e7/shared/studies.json)

> **12 月 16 日勘误**　下文是首轮历史记录。一般整数 Min-Plus 卷积已有确定性真次二次算法。撤回第 4 点提到的条件下界，仅保留参数归约。请以[第二轮评审](ROUND2.md)及其固定版本为准。

首轮建议给 C 一次完整的查重和证明复核，给 B 一次有明确停止条件的查重，给 F 一次机器费用验证。A、D、E 的原始性能假设暂缓。若 C 已被直接覆盖，优先检查非平衡参数界是否仍有空间。没有项目达到 L3。

## C · 先查最有机会写成论文的命题

[证明](<https://github.com/Anchen-AI4Math/ResearchMath/blob/652c138571becf15d68b577eef355087d3ea6932/projects/StructuredMinPlus/RESULTS.md>) · [文献](<https://github.com/Anchen-AI4Math/ResearchMath/blob/652c138571becf15d68b577eef355087d3ea6932/projects/StructuredMinPlus/LITERATURE.md>) · [合并反例](<https://github.com/Anchen-AI4Math/ResearchMath/blob/652c138571becf15d68b577eef355087d3ea6932/projects/StructuredMinPlus/COMPOSITION.md>) · [交叉检查](scripts/review_minplus.py)

令 N 为两输入长度之和。a、b 分别为保持原下标并允许实数补全时恢复凸性所需的最少修改数，K = a+b。主张是在单位代价精确算术模型下，对任意方向、任意幅度的异常，确定性时间 $O(N+K^2)$、空间 $O(N+ab)$。另一个纸面上界为 $O(N+ab\log(2+K))$。对多项式有界整数可用常数个足够宽的机器字直接比较有理数，无需反复累积插值误差。

首轮内部交叉审稿检查了四处可能破坏复杂度的细节。

1. 每个删去的三元组都被最优修复击中，且各三元组不相交。算法只找到三倍近似的标记集。
2. 对角线上跨越两个异常集合的相邻跳转可以按最后跳过的位置和下一个位置计费。方向确定后，同一对位置只对应一条边。两次搜索从共同的最优点向外，不会重复穿过同一条边。
3. 混合情形的代价矩阵在两轴同时反向后仍满足单交性质。必须按输出行顺序处理每一桶。各层区间宽度平方和为二次量。二分找交点的成本已计入。
4. 较快的非平衡方案先忽略洞，再仅修补被洞阻塞的行。域外值用够陡的凸外延处理。条件下界依赖一般 Min-Plus 卷积假设，不能表述为无条件最优。

独立脚本在原型和直接枚举之外实现了 SMAWK 复核混合项。第一次试验中，复核器用递归返回顺序分桶，破坏了行的单调顺序。原型与枚举一致。将复核器改为按行遍历后，固定种子 270121 的 2,848 组比较通过，涉及 31,064 个阻塞行，另有 680 组单向异常填充测试。用时 0.778 秒。该脚本有意直接扫描阻塞行，不能验证加速版本的运行时间。主原型另通过 14,400 对三值穷举、4,096 对掩码、500 对随机输入、3,279 组编辑数检查及 6 类错误补全拒绝测试。

**本轮新增限制。** 单个向下异常与绝对值核卷积即可产生线性多个必须修改的位置。构造可转为两组多选背包的容量表。这个结论排除了按每层自动保持稀疏异常的推导，同时保留了研究全树摊还界的可能。

**复核顺序。** 先逐条写出 Brand–Lassota 凸块数与凸秩、Bringmann–Cassis 纵向误差、Chan 行选择和 Monge 子矩阵查询可推出的最好界。再检查 2026 年相邻 Monge 违规、热带分解与近单调卷积预印本的全文。初筛含题名、摘要、部分原文和引用检索，覆盖有限。若已有同假设或更弱假设下的相同界，撤销主贡献候选。只有仍有差距时才投入独立原生实现与外部数学审稿。

## B · 将表示定理和算法收益分开

[证明](<https://github.com/Anchen-AI4Math/ResearchMath/blob/b3ad08cfea98025460df9f4389b4525325cee9cc/projects/AdaptiveSubsetSum/RESULTS.md>) · [压缩格式对照](<https://github.com/Anchen-AI4Math/ResearchMath/blob/b3ad08cfea98025460df9f4389b4525325cee9cc/projects/AdaptiveSubsetSum/LITERATURE.md>) · [复测](<https://github.com/Anchen-AI4Math/ResearchMath/blob/b3ad08cfea98025460df9f4389b4525325cee9cc/projects/AdaptiveSubsetSum/review.csv>)

设 K(S) 是精确覆盖 S 所需的最少任意区间或任意偏移 w 位掩码数。对每个前缀单独取最优。规范表示长度 H 满足 $K(S)\le H\le 3K(S)$，含移位、裁剪与合并的更新代价为 $O(K(S))$。区间两端加中部至多占三片。合并后每个保留片可向不同输入片收费。奇偶分流后，平移过的非相邻源片在目标字上不重叠。相同位置的事件先合并，再输出下一段。

该比较对象是表示长度。全扫描模型的阶数分离不能推广到允许跳过未变部分的算法。审稿时明确指定按位置归并，重跑了 83,160 个前缀和 24,570 个覆盖。两次计时五类输入均未赢过最快固定实现。标准 WAH 风格编码也能以常数倍覆盖长度存下这些集合。继续的唯一理由是非对齐在线更新的严格界仍有文献空白。若现有压缩位图技术直接给出该界，归档。

## F、E · 验证边界

* [FineGrainedLean](<https://github.com/Anchen-AI4Math/ResearchMath/blob/59278e3a8750dc105198f0debd1d28fb188cffe3/projects/FineGrainedLean/RESULTS.md>)。复核了 13 个定理的公理输出。CNF-SAT、双色正交向量、双色汉明近点之间的逻辑组合与给定费用的代数恒等式已在 Lean 检查。导入固定版本的 3SUM 机器定义后，双比特编码在第 9 步停机，第 8 步超时。尚需证明枚举、地址、调用与宽度，特别是指数多个显式行所需的地址位数。不要用任意指定的费用代替执行时间。
* [VerifiedBitDP](<https://github.com/Anchen-AI4Math/ResearchMath/blob/f8067777ad5e8cbece8f83a094c6096b10eeb998/projects/VerifiedBitDP/RESULTS.md>)。四个局部引理和 140,427 次差分调用通过。5 个错误注入均有反例。Myers 带状组合已有公开实现。只有能连接跨字不变量、动态带边界和完整标量递推时，才值得主张独立的验证贡献。

## D、A · 保留负结果

* [CompactLRAT](<https://github.com/Anchen-AI4Math/ResearchMath/blob/457df599d2bf4f4c07e49a8c9eb1cdf48f582d58/projects/CompactLRAT/RESULTS.md>)。固定正提示 RUP 顺序及峰值限制的删除批次最优性有纸面证明。复核了 600 种寿命组合，Lean Std 重放 18 份有效、拒绝 6 份损坏证书，并核对了各文件统计和散列。prime65537 的删除记录 2,362 → 2，峰值均为 6,220 个子句。裁剪加复查中位时间由 95.891 增至 178.172 毫秒，直接查原证仅 44.823 毫秒。不能据此宣称节省验证成本。公开 Book Ramsey v1 发布物未确认数据许可，未取用。单次批量删除的读取引理不覆盖 RAT 或整个变换器。
* [CertifiedClique](<https://github.com/Anchen-AI4Math/ResearchMath/blob/8737167be2279cb0d1459a76d1e9437fdf408dfb/projects/CertifiedClique/RESULTS.md>)。复核了 1,100 张小图和 4 个错误见证，并重放了 50 张基准图。30 张随机图的精确、包含索引耗时分别为无缓存的 1.029、1.995 倍，按配对比值取中位数。0.277% 的可节省工作量上限只针对本次固定搜索轨迹与完结节点上界。不同分支次序与更强上界需另行验证。

## 复现

从协调分支已提交的检出目录运行下列命令。需要 Git 对象库含有 [清单](studies.json) 中的六个版本。若缺少对象，可按清单中的每个完整提交值运行 `git fetch origin <commit>`。快照命令要求新目录，不切换分支，不创建合并提交。

```sh
python shared/scripts/snapshot.py artifacts/m0
cd artifacts/m0
python -B shared/scripts/review_minplus.py
python -B projects/StructuredMinPlus/check.py
python -B projects/StructuredMinPlus/composition.py
python -B projects/CertifiedClique/pilot.py
python -B projects/CertifiedClique/ceiling.py
python -B projects/AdaptiveSubsetSum/pilot.py
python -B projects/VerifiedBitDP/pilot.py
lean -j1 -DwarningAsError=true projects/VerifiedBitDP/Boundary.lean
```

其余命令见各项目的 PROGRESS.md。FineGrainedLean 读取公开固定模型，CompactLRAT 需先构建固定版本的检查器。快照中的 BOARD_REVISION 和 SHA256SUMS 标识具体内容。修改或提交研究工作应回到各自的工作树。

### 现有 Lean 根库

在 Windows x86-64、Python 3.14.7、Lean 4.36.0
(`611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`)、
Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`，
基础提交 `916c9042a63d5314bacc5c42ed8c170d3aef6669`
上运行 `python scripts/verify.py`，退出码 0。使用已有依赖与增量构建。
Lake 构建 12.37 秒，根审计 20.66 秒，独立重放 12.76 秒。
6 个脚本测试、证明用例、错误证书拒绝与索引同步通过。
根审计覆盖 99 个声明，导出重放 5,301 个声明无类型检查错误。
Nanoda 报告一处公理格式化错误 `Unable to print axioms`，退出码 0。
GitHub 的根库检查不含项目目录。上面的局部 Lean 引理另行编译和检查公理。
没有重建整个 Mathlib 源码，也没有调用 OpenMathOS 付费算力。
