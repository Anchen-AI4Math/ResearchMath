# 第七轮评审 · 2026 年 12 月 17 日

[事前计划](ROUND7_PLAN.md) · [研究看板](../RESEARCH_BOARD.md) · [六个固定版本](https://github.com/Anchen-AI4Math/ResearchMath/blob/e7b8f9dee14e0a40d4ad732afc9b1e59cef26550/shared/studies.json) · [第六轮](ROUND6.md)

**结论**　C 保持内部 L2，建议以完整全单调矩阵的阈值报告为首篇论文候选。我们写出了去掉 $\log^* n$ 因子的纸面证明，并实现了对应算法。内部复核尚未发现实质缺口。优先权、外部审稿和完整形式化均未完成。F 保留，B 归档，A、D、E 暂停。

## 论文候选

[完整纸面证明](https://github.com/Anchen-AI4Math/ResearchMath/blob/35c9a2f23c92d54c8a44c4b4c6d3e49e222aa9f5/projects/StructuredMinPlus/GUARDS.md) · [阈值报告实现](https://github.com/Anchen-AI4Math/ResearchMath/blob/35c9a2f23c92d54c8a44c4b4c6d3e49e222aa9f5/projects/StructuredMinPlus/threshold.py) · [选择归约](https://github.com/Anchen-AI4Math/ResearchMath/blob/35c9a2f23c92d54c8a44c4b4c6d3e49e222aa9f5/projects/StructuredMinPlus/SAMPLES.md) · [全矩阵选择](https://github.com/Anchen-AI4Math/ResearchMath/blob/35c9a2f23c92d54c8a44c4b4c6d3e49e222aa9f5/projects/StructuredMinPlus/global_selection.py) · [查新](https://github.com/Anchen-AI4Math/ResearchMath/blob/35c9a2f23c92d54c8a44c4b4c6d3e49e222aa9f5/projects/StructuredMinPlus/LITERATURE.md) · [分离族](https://github.com/Anchen-AI4Math/ResearchMath/blob/35c9a2f23c92d54c8a44c4b4c6d3e49e222aa9f5/projects/StructuredMinPlus/ROUND7_PRIOR.md)

给定 $m$ 行 $n$ 列的完整矩阵。若某一行右边的列优于左边的列，此后每行右列都优于左列。先按输入的全单调约定处理并列。每次取值、比较或检查阈值的费用为常数。下表为 Las Vegas 算法的期望时间，返回的集合始终正确，内部顺序不限。

| 任务 | 本轮推导 | 所需操作 |
| --- | --- | --- |
| 每行有自己的阈值，共 $K$ 个命中位置 | $O(m+n+K)$ | 行内比较与命中测试 |
| 任意逐行配额，总数 $Q$ | $O(m+n+Q)$ | 行内比较及上轮双样本归约 |
| 整张矩阵最小的 $k$ 项 | $O(m+n+k)$ | 另需与各行顺序相容的全局比较 |

[Chan 定理 4.1 和其后讨论](https://par.nsf.gov/servlets/purl/10300143#page=11)给出第一项的 $O(m+n+K\log^*n)$ 期望界，询问能否进一步缩小迭代对数。定理 5.2 后的问题是另一项较弱的逐行选择目标。上轮用已发表的阈值报告器达到了后者。此次完整矩阵证明只依赖经典 SMAWK 和线性选择。阶梯 Monge 仍沿用原结论。没有由此得到两侧同时带异常的卷积提速。

## 为什么不会反复付出整列扫描的费用

1. 先用行最小值删除没有命中的行。均匀抽一半列，只递归一次。样本中每列的命中行表及长度都已精确得到。
2. 依次取 $t=1,2,4,\ldots$，让命中数至多为 $t$ 的样本列担任守卫。每行最好的守卫随行号单调向右。对样本外的列，只检查守卫位置从它左侧换到右侧的两行。如果它两次都输，只需检查两个守卫的命中行表。旧守卫只需留下曾在活跃行中取到最小值的列。
3. 对剩余列最多剥离 $t$ 层。每次批量找出至少在一行获胜的列，沿其行内的单峰顺序报告全部命中并移除整层。当前最小值不合格的行就此退出。
4. 抽样结果会影响留下哪些行。为避免条件偏差，在抽样前定义 $H_t$，它包含原始命中数至少为 $\max(1,t-1)$ 的行。活到本阶段的每一行都在其中。若一列本身命中不超过 $t$ 次，却未被守卫覆盖，把它加入样本后，它必在 $H_t$ 中某行成为最好的轻列。对每份扩大的样本，这样的列至多 $|H_t|$ 个。
5. 令 $U_t$ 为过滤后的列数，$V_t$ 为过滤前的列数。对该节点输出数 $K_0$，按轻列和重列分开求和，得到 $\mathbb E\sum_t tU_t\le5K_0$。用 $V_{2t}\le U_t$ 支付读取守卫命中表的费用。唯一子问题的列宽和期望输出数各至多为父问题一半，累加得到线性期望界。

**限制**　单行递增、前半命中，若恰好抽到后半，剥离列宽之和可达 $b(b+1)/2$，其中 $n=2b$。七个强制坏样本均复现三角数。因此没有确定性最坏线性保证。Python 保存递归行表，空间按期望计。纸面给出了可逆删除的最坏线性空间变体，尚未实现。

## 复核和实验

- [穷举程序](https://github.com/Anchen-AI4Math/ResearchMath/blob/35c9a2f23c92d54c8a44c4b4c6d3e49e222aa9f5/projects/StructuredMinPlus/check_guards.py)遍历全部严格全单调行序、阈值前缀及半样本选择。两行四列共 45,300 条路径，三行四列共 867,000 条。另有 30 个矩阵、5,253 个首层样本逐项检查期望界，600 个矩阵按两种并列约定测试，其中 400 个不满足 Monge，另测 200 个卷积及 4 个非法输入。完整运行 165.480 秒。旧版双样本回归 8.019 秒，全矩阵前 $k$ 项 4,200 例 4.270 秒。
- [实际成本](https://github.com/Anchen-AI4Math/ResearchMath/blob/35c9a2f23c92d54c8a44c4b4c6d3e49e222aa9f5/projects/StructuredMinPlus/PROGRESS.md)分别记录查询次数、重扫和时间。1,023 行、8,192 列的分散输入上，新版逐行选择平均 1,493,991 次取值，旧版双样本加区间重扫平均 11,769,939 次，第五轮确定性算法 1,282,711 次。两个树形与两个稀疏输入上新版也没有胜过确定性算法。算法贡献首先是期望上界。
- [边界引理](lean/GUARD.md)用 Lean 4.36.0 验证了五条定理，包括两侧覆盖和漏查任一侧的反例。只用标准公理，耗时 5.423 秒。未形式化抽样、期望及全程序。
- [修订记录](https://github.com/Anchen-AI4Math/ResearchMath/blob/35c9a2f23c92d54c8a44c4b4c6d3e49e222aa9f5/projects/StructuredMinPlus/FAILED.md)明确了弱不等式应按右端优先打破并列，强不等式按左端优先。上轮 $m=q_i=s,n=s^3$ 的例子无法区别 Chan 第 1476 页第一种抽样方法。新文献笔记给出了区分多个已写上界的振荡族，结论仅涉及所列计费方式。
- [独立整数核验](scripts/threshold_digest.py)用 769 行、4,096 列的合成矩阵。阈值报告和直接扫描分别耗时 0.213、1.028 秒。私有、关闭训练的 OpenMathOS 项目收到自足题面，独立用 Python 3.12.14 枚举，报告 0.497 秒。题面明确指定行号 0 到 768，末句误留旧行数 1,023。按明确范围计算的全部四项摘要一致。共 26,124 个命中，列号和 50,565,221，数值和 155,109,072，SHA-256 为 `1c4e905df918ab7a3e84b04f3c7bad78e87b4b40edab1e3b05f736a9e56a62ec`。两次模型调用、一次远端执行，平台记录输入 44,620、输出 778 tokens。团队两个重叠用量窗口均从 0.021874812 变为 0.029034612 美元，不相加。未传研究文件，核对摘要不验证理论。

## 复现

计划 `4e93719`，局部核验 `a2b2486`，C 版本 `35c9a2f23c92d54c8a44c4b4c6d3e49e222aa9f5`。在已取得全部固定提交的协调分支运行，使用新目录。快速检查可省略 `--full`，只略去三行四列穷举。

```sh
python -B shared/scripts/snapshot.py artifacts/M0-20261217-r7
cd artifacts/M0-20261217-r7
python -B -S projects/StructuredMinPlus/check_guards.py --full
python -B -S projects/StructuredMinPlus/global_selection.py
python -B -S projects/StructuredMinPlus/check_samples.py
python -B -S projects/StructuredMinPlus/bench_guards.py
python -B -S shared/scripts/threshold_digest.py
lean -j1 -DwarningAsError=true shared/lean/Guard.lean
```

根库另在 `916c9042a63d5314bacc5c42ed8c170d3aef6669` 单线程运行 `python -B scripts/verify.py`。Python 3.14.7、Lean 4.36.0、Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`。六项测试、错误证书拒绝、索引同步均通过。增量构建 23.39 秒，审计 99 个声明 35.60 秒，独立重放 5,301 个声明 25.88 秒，无类型错误。Nanoda 仍有一条 `Unable to print axioms` 显示诊断。根库 CI 与研究脚本分开。
