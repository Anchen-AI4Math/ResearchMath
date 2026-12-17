# 第三轮评审 · 2026 年 12 月 17 日

[事前计划](ROUND3_PLAN.md) · [研究看板](../RESEARCH_BOARD.md) · [六个固定版本](https://github.com/Anchen-AI4Math/ResearchMath/blob/52535e14c4e75270db99ba8477dfff2d2147822f/shared/studies.json) · [第二轮及勘误](ROUND2.md)

**继续 C 的查新和反例搜索，保留 F 的程序组合验证。** 本轮最有价值的变化是把一个按最大度数计费的问题改成按实际禁位总数计费。旧的局部结论已有直接推导。新结论有纸面证明和可复现实验，原创性待查。B 保持归档，A、D、E 暂停。没有 L3。

## C · 任意禁位下的行最小值

[证明](https://github.com/Anchen-AI4Math/ResearchMath/blob/09ab25b38b4db5d7d49fe83354256b5bbc5d97e7/projects/StructuredMinPlus/MASKED.md) · [对照文献](https://github.com/Anchen-AI4Math/ResearchMath/blob/09ab25b38b4db5d7d49fe83354256b5bbc5d97e7/projects/StructuredMinPlus/ROUND3_PRIOR.md) · [实现](https://github.com/Anchen-AI4Math/ResearchMath/blob/09ab25b38b4db5d7d49fe83354256b5bbc5d97e7/projects/StructuredMinPlus/arbitrary.py) · [数据](https://github.com/Anchen-AI4Math/ResearchMath/blob/09ab25b38b4db5d7d49fe83354256b5bbc5d97e7/projects/StructuredMinPlus/PROGRESS.md)

给一个完整的 $R$ 行 $u$ 列矩阵，任意有序子矩阵的最左行最小值列号都随行号不减。包括禁位在内，每个原始值都能常数时间查询。另给 $H$ 个互异的禁用位置。对每行输出最左的合法最小值列，整行禁用就报告空。

- **L2 纸面结论**　确定性 $O(R+u+H)$ 时间。逐列提供禁位行号时，按列分批可用 $O(R+u)$ 额外字。只读乱序清单先分桶可能需要 $O(R+u+H)$ 空间。原始值不可见的部分矩阵不在假设内。
- **为什么要同时看两种度数**　若每行都是递增的列号，边长 $d^2$ 的方阵只禁止左上角 $d$ 阶方块，则只按行逐层剥离或只按列双向扫描均可花费 $\Theta(d^3)$。本方法在这个例子上只需 $O(d^2)$。
- **费用如何相加**　按行、列禁位数的二进制数量级分组。行级别不高于列级别时，反复提取所有当前最佳列并让已有合法最佳列的行退出。其余区域从最佳列左右扫，每经过一列被选中的最佳列，继续走的行必然都在该列禁位表中。分配禁位时每个禁位只送到一个子任务。列级别为 $j$ 时，相关各层的列开销之和受 $1+2+\cdots+2^j$ 控制，可由本列本身和禁位数支付。
- **对原问题的影响**　允许指定位置改成新值时，单独比较新值就够了。用于[凸编辑卷积](https://github.com/Anchen-AI4Math/ResearchMath/blob/09ab25b38b4db5d7d49fe83354256b5bbc5d97e7/projects/StructuredMinPlus/PRODUCT.md) 的混合项时，$u$ 个偏移和 $v$ 个对侧禁位生成 $uv$ 个矩阵禁位。端到端上界仍为 $O(N+ab)$，其中 $a,b$ 是两个序列在原下标上恢复凸性所需的最少修改数。未改进一般卷积或背包的复杂度。

### 对创新性的反方意见

[Kravets–Park](https://link.springer.com/article/10.1007/BF02090398) 的固定秩选择配合分块，已能推出旧混合项的有界度数搜索界。已核对 [Park 学位论文 §3.1.1](https://hdl.handle.net/1721.1/27984)。不能把旧引理单列为论文贡献。对 [Chan 的第一篇](https://doi.org/10.1137/1.9781611976465.88) 和[第二篇](https://doi.org/10.1137/1.9781611976465.89) 只获得摘要或部分摘要与书目信息，Gabow–Tarjan 的全文也未核对。已检索工作尚不能排除中间引理给出相同算法。

**下一次筛选**　先逐条比对可变配额选择和离线区间查询的预处理、空间与随机性。如果能直接推出任意禁位的同阶结论，停止把它作为独立贡献。若仍有差距，再研究能否对第 $k_i$ 个可用元素给出输出敏感的界。当前证明只找一个。

### 算术张量几何支线

[前轮张量模型](https://github.com/Anchen-AI4Math/ResearchMath/blob/09ab25b38b4db5d7d49fe83354256b5bbc5d97e7/projects/StructuredMinPlus/TENSOR.md) · [本轮分类和反例](https://github.com/Anchen-AI4Math/ResearchMath/blob/09ab25b38b4db5d7d49fe83354256b5bbc5d97e7/projects/StructuredMinPlus/VALUATION.md) · [有限检查](https://github.com/Anchen-AI4Math/ResearchMath/blob/09ab25b38b4db5d7d49fe83354256b5bbc5d97e7/projects/StructuredMinPlus/check_valuation.py)

令 $r$ 表示同一输出的最大配对数。输入各坐标独立取 $0$ 到 $M$ 的整数，$M\ge1$。每个坐标单独编码成一个整数，经固定的整数双线性形式后，直接用素数 $p$ 的赋值读出答案。禁止额外通道、偏移和截断。这样的方案存在当且仅当 $p>r$。每个成本 $t$ 的编码都被迫有赋值 $t$，显式存储最高成本的编码至少需 $\Omega(M\log p)$ 位。

证明先用四个输入的混合差分隔离匹配边，再利用模 $p$ 部分和碰撞排除 $r\ge p$。反向直接取 $p^t$。已得到的线路不等式也能从支撑集直接证明。现阶段把它留作受限编码的障碍，未证明算术张量几何不可替代，亦未得出一般 RAM 时间下界。保持[一般整数 MinConv 硬度勘误](https://github.com/Anchen-AI4Math/ResearchMath/blob/09ab25b38b4db5d7d49fe83354256b5bbc5d97e7/projects/StructuredMinPlus/LITERATURE.md)。

## F · 已连接的两段机器程序

[精确契约](https://github.com/Anchen-AI4Math/ResearchMath/blob/25d78473ee0720ee42886eac2aa3b5764963575d/projects/FineGrainedLean/RESULTS.md) · [Lean 证明](https://github.com/Anchen-AI4Math/ResearchMath/blob/25d78473ee0720ee42886eac2aa3b5764963575d/projects/FineGrainedLean/Link.lean) · [失败输入](https://github.com/Anchen-AI4Math/ResearchMath/blob/25d78473ee0720ee42886eac2aa3b5764963575d/projects/FineGrainedLean/FAILED.md) · [版本与审计](https://github.com/Anchen-AI4Math/ResearchMath/blob/25d78473ee0720ee42886eac2aa3b5764963575d/projects/FineGrainedLean/PROGRESS.md)

在固定 3SUM 机器语义下，28 条编码指令接 28 条消费指令。红蓝各有 $n$ 个 $d$ 位向量，入口已有交错位表、长度 $nd$、负哨兵、维度和一对有效行号。连接后保留编码表，输出所选两行编码三元组的汉明距离 $d+2\langle x_i,y_j\rangle$ 并判定正交。费用为 $19nd+8+14+9d+5=19nd+9d+27$，含零维情况。所有更小预算均超时。

程序未验证行号、维度或位表来源。头部构造、选对、全对搜索和从求解器返回均未计入。错误维度和零哨兵的例子说明了入口条件的重要性。六个导入模块共审计 797 个声明，含连接模块 244 个。本地项目有 67 个命名定理和 20 个例子。框架仍为 L1，下一次要求在第二个实际归约中复用同一调用和费用规则。

## 验证记录

| 核查 | 范围与结果 |
| --- | --- |
| 矩阵穷举与朴素对照 | 两个实现均通过 106,432 个小矩阵与掩码组合、750 个随机例及 6 个坏输入拒绝测试。另测 14,400 对三值卷积输入。 |
| 独立构造 | 1,800 个矩阵中有 1,545 个不满足 Monge 差分不等式。另对 2,848 个混合项实例和 8 个失衡族交叉检查，失衡族的 3,586 个标记对全部挡住原最优列。 |
| OpenMathOS 复现 | 单工作进程，Python 3.12.14 用时 17.018 秒。本地 Python 3.14.7 用时 46.771 秒。八个种子合计 14,400 个矩阵、15,406,567 个格、4,873,033 个禁位。逐种子计数及五个源码文件的 SHA-256 全部一致。 |
| 赋值编码 | 109,072 组受限中间输出编码中 64 组有效。另测 337,302 组单位列表、30,051 个输出及 7 个边界例。 |
| 根库 | 基础提交 `916c9042a63d5314bacc5c42ed8c170d3aef6669`，Lean 4.36.0，Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`。单线程增量构建 13.66 秒，99 个声明审计 24.62 秒，重放 5,301 个声明 14.54 秒。6 个脚本测试、错误证书拒绝、索引同步通过。退出码 0，无类型检查错误。Nanoda 有一处 `Unable to print axioms` 格式化诊断。 |

制定计划后获得平台资源授权，使用一次私有任务执行自有脚本并汇总合成数据。核验以原始计数为准。跨机器重跑相同代码检查可复现性，不用于推断硬件性能或证明定理。根库 CI 与各研究项目的手工重放相互独立。

## 复现命令

从协调分支已提交的检出运行，需本地 Git 对象库包含清单中的提交，输出目录须为新目录。最后一行可追加固定的公开 3SUM 检出路径以离线重放，本轮采用此方式。无参数时脚本按固定版本下载并校验。根库另在基础提交执行 `python -B scripts/verify.py`。

```sh
python -B shared/scripts/snapshot.py artifacts/M0-20261217
cd artifacts/M0-20261217
python -B shared/scripts/review_minplus.py
python -B projects/StructuredMinPlus/check_arbitrary.py
python -B -S projects/StructuredMinPlus/stress_tm.py
python -B -S projects/StructuredMinPlus/batch_tm.py
python -B projects/StructuredMinPlus/check_valuation.py
python -B projects/FineGrainedLean/replay.py
```
