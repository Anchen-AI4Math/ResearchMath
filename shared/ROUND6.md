# 第六轮评审 · 2026 年 12 月 17 日

[事前计划](ROUND6_PLAN.md) · [研究看板](../RESEARCH_BOARD.md) · [六个固定版本](https://github.com/Anchen-AI4Math/ResearchMath/blob/1904a486e85440e209423ff8c2adf8827993c96c/shared/studies.json) · [第五轮](ROUND5.md)

**决策**　主攻 C，保留为 L2 论文候选。最值得复核的结论是，利用两份不相交的列样本，可以把每行选出指定数量的元素归约为按行阈值报告，且列数一项不再乘 $\log^* n$。这达到了 [Chan 2021 定理 5.2 后提出的目标](https://par.nsf.gov/servlets/purl/10300143#page=13)。[定向检索](https://github.com/Anchen-AI4Math/ResearchMath/blob/58bed6a811fbde0619b3fbc9fb297520b66aeab6/projects/StructuredMinPlus/ROUND6_PRIOR.md)尚未确认优先权。F 保留，B 归档，A、D、E 暂停。

## 结论及适用范围

[完整纸面证明](https://github.com/Anchen-AI4Math/ResearchMath/blob/58bed6a811fbde0619b3fbc9fb297520b66aeab6/projects/StructuredMinPlus/SAMPLES.md) · [原型](https://github.com/Anchen-AI4Math/ResearchMath/blob/58bed6a811fbde0619b3fbc9fb297520b66aeab6/projects/StructuredMinPlus/samples.py) · [测试及时间](https://github.com/Anchen-AI4Math/ResearchMath/blob/58bed6a811fbde0619b3fbc9fb297520b66aeab6/projects/StructuredMinPlus/PROGRESS.md) · [不成立的简化](https://github.com/Anchen-AI4Math/ResearchMath/blob/58bed6a811fbde0619b3fbc9fb297520b66aeab6/projects/StructuredMinPlus/FAILED.md) · [下一轮](https://github.com/Anchen-AI4Math/ResearchMath/blob/58bed6a811fbde0619b3fbc9fb297520b66aeab6/projects/StructuredMinPlus/NEXT.md)

在 $m$ 行 $n$ 列矩阵中，第 $i$ 行要求取出前 $q_i$ 个下标，按数值、原始列号依次比较，输出不要求排序。$Q$ 是按合法长度截断后的总输出量。每个元素可在常数时间内访问。以下为 Las Vegas 算法的期望时间，输出始终正确。

| 输入及前提 | 本轮推导 | 使用的已发表结果 |
| --- | --- | --- |
| 完整全单调矩阵，按最左优先比较 | $O(m+n+Q\log^* n)$ | SMAWK 与 [Chan 定理 4.1](https://par.nsf.gov/servlets/purl/10300143#page=11) |
| 同上，任意固定正整数 $c$ | $O(m+n\log^{(c)} n+Q)$ | 定理 4.1 的另一种上界 |
| 完整或阶梯 Monge 矩阵，可精确做阈值平移，已知合法区间 | $O(m+n+Q)$ | [Chan 定理 3.1](https://par.nsf.gov/servlets/purl/10300143#page=8) |
| 一侧离散凸的卷积，长度 $n,l$，每条对角线要求任意多个见证 | $O(n+l+Q)$ | 通过凸延拓得到完整 Monge 矩阵 |

对正配额，原定理 5.2 给出 $O((n+Q)\log^*n)$。当 $Q$ 与 $n$ 同阶或更大时，两者同阶。取 $m=s,\ n=s^3,\ q_i=s$，则 $Q=s^2$，可区分两个上界。这里没有给旧算法证明下界，也未获得一般全单调矩阵的确定性线性算法。最初两侧都有异常的卷积问题没有因此改进。

## 核心推导

按行给一个元素作为阈值，报告该行所有不大于它的元素。Chan 已用抽样和阈值报告做选择。本轮改变的是报告不足后的处理。

1. 在宽度 $v$ 的子问题中，需求为一的行先批量求最小值。其余各行令 $k=\lceil q/2\rceil$。若 $k>\lfloor v/4\rfloor$，整行直接选择即可。
2. 对余下的行共享一次均匀随机排列，取前两个长度均为 $\lfloor v/4\rfloor$ 的块，恢复各自的列顺序。先递归在第一块取每行前 $k$ 个，以其中最差者为阈值，在父矩阵按行报告。
3. 只有报告不足 $q$ 的行才在第二块递归，再回父矩阵报告。若两次都不足，原行前 $q-1$ 个位置必须容纳 $2k$ 个不同下标，矛盾。阶梯行若样本中合法列不足 $k$，直接取父行全部合法项作为报告。
4. 每个样本的第 $k$ 名在父行的期望秩至多为 $4k$。对第二份样本，连未用到它的情形也计费，避免误用条件期望。第一次失败需要样本在前 $q-1$ 个位置命中至少 $k$ 次。命中数的期望至多为 $(q-1)/4$，故两个子问题接收的配额期望之和至多为 $k+(q-1)/4\le5q/6$。
5. 两个子问题宽度之和至多 $v/2$。整棵递归树累计宽度至多 $2n$，累计需求期望至多 $6Q$，累计报告量期望至多 $32Q$。代入已发表的报告算法即得表中界限。

[Lean 的两个样本引理](lean/SAMPLING.md)核验了不交前缀的秩覆盖、重叠反例和取整常数，耗时 0.850 秒。另补了[第五轮同层分配证明](lean/ALLOCATION.md)，耗时 1.401 秒。两个独立文件共六条定理，均仅用标准公理。事前计划只安排一个局部任务，发现新的双样本论证后增补了第二个。概率、递归期望、外部算法和整段程序仍由纸面推导及测试支持。

## 实验和反证

- [精确样本枚举](https://github.com/Anchen-AI4Math/ResearchMath/blob/58bed6a811fbde0619b3fbc9fb297520b66aeab6/projects/StructuredMinPlus/check_samples.py)检查 26 组参数共 277,352 对有序不交样本。另有 3,744 组小矩阵与配额、800 组完整矩阵、800 组区间输入、400 组卷积及 10 个错误输入。完整矩阵中 400 组不满足 Monge，800 组都有并列。测试共 6.280 秒。
- [列宽和取值次数](https://github.com/Anchen-AI4Math/ResearchMath/blob/58bed6a811fbde0619b3fbc9fb297520b66aeab6/projects/StructuredMinPlus/bench_samples.py)分别计数。第五轮树形反例在 1,023 行、86,016 列时，旧算法分配列 464,894 次。新原型六个种子的递归宽度均值 161,632.3。两者的实际取值次数依次为 2,664,434 和平均 3,971,483。四种树形和三种稀疏输出规模均未观察到耗时优势。
- 原型用阈值周围的连续区间、被排除区间之外的一次最小值检查与必要的重扫实现报告。它没有实现 Chan 的通用快速报告器。[独立排序核对](scripts/sample_digest.py)在 1,023 行、8,192 列上触发了 3,367 次重扫，原型 3.351 秒，本地直接排序 2.719 秒。这个计时在接口收紧前取得，最终快照重跑时按输出和计数比对。
- 只将自足整数题面发给私有、关闭训练的 OpenMathOS 项目，DeepSeek V4.1 Flash 独立写直接排序程序，报告 Python 3.12.14 用时 1.677 秒。没有上传研究程序或数据。两次模型调用、一次远端执行，平台返回输入 44,899、输出 1,304 tokens。团队两个重叠额度窗口均从 0.010382898 变为 0.0145509 美元，不相加，也不视作精确账单。
- 三方选出的 23,593 个列号之和为 96,639,468，取值之和为 187,583,860，逐行摘要均为 `99ac8b75f457ecf1c1eb01f92632fa9a177438f7ff40aec8ec19491791a6ae4f`。算术复算仅支持输出正确性。

## 复现

协调分支计划 `b569dc4`，局部核验 `98a4c2d`、`ee639c2`，C 证据 `58bed6a811fbde0619b3fbc9fb297520b66aeab6`。在有清单所列 Git 对象的协调分支执行，输出目录须是新目录。Python 3.14.7、Lean 4.36.0、Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`。

```sh
python -B shared/scripts/snapshot.py artifacts/M0-20261217-r6
cd artifacts/M0-20261217-r6
python -B -S projects/StructuredMinPlus/check_samples.py
python -B -S projects/StructuredMinPlus/bench_samples.py
python -B -S shared/scripts/sample_digest.py
lean -j1 -DwarningAsError=true shared/lean/Sampling.lean
lean -j1 -DwarningAsError=true shared/lean/Allocation.lean
```

在根库 `916c9042a63d5314bacc5c42ed8c170d3aef6669` 另跑 `python -B scripts/verify.py`，单线程增量构建 13.92 秒。脚本测试六项、错误证书拒绝与索引同步通过。审计 99 个声明用时 27.05 秒，独立重放 5,301 个声明用时 12.36 秒，无类型错误。Nanoda 仍有一条 `Unable to print axioms` 显示诊断。根库验证不覆盖本轮独立研究文件。
