# 第九轮 · 审稿与随机位分析

2026 年 12 月 17 日　[事前计划](ROUND9_PLAN.md) · [内部模拟审稿](REFEREE9.md) · [看板](../RESEARCH_BOARD.md) · [固定版本](studies.json) · [第八轮](ROUND8.md)

**决定继续 C，保留 L2。** [16 页英文修订稿与复现指南](https://github.com/Anchen-AI4Math/ResearchMath/blob/a227f078bf23465f3f3957b858e8e2237cdb7748/projects/StructuredMinPlus/paper/README.md) · [稿源](https://github.com/Anchen-AI4Math/ResearchMath/blob/a227f078bf23465f3f3957b858e8e2237cdb7748/projects/StructuredMinPlus/paper/reporting.tex) · [新实现](https://github.com/Anchen-AI4Math/ResearchMath/blob/a227f078bf23465f3f3957b858e8e2237cdb7748/projects/StructuredMinPlus/short_seed.py) · [测试](https://github.com/Anchen-AI4Math/ResearchMath/blob/a227f078bf23465f3f3957b858e8e2237cdb7748/projects/StructuredMinPlus/check_short_seed.py) · [文献核对](https://github.com/Anchen-AI4Math/ResearchMath/blob/a227f078bf23465f3f3957b858e8e2237cdb7748/projects/StructuredMinPlus/ROUND9_PRIOR.md)。正文回应了对旧稿的审查，附录给出新的纸面证明。未完成外部审查或原创性认证。其他五个研究项目维持上轮版本。

## 论文候选的变化

在完整全单调矩阵上，行内次序固定，任意行的命中构成其键序的未知前缀。算法以常数时间询问行内比较和命中谓词。短种子方案还假定常数字长的乘积和求余为单位费用。全局选择需跨行比较。均按任意顺序显式输出，使用输入维数加输出量的最坏线性空间。

| 任务 | 期望时间 | 随机位 | 方法 |
| --- | --- | --- | --- |
| 报告 $K$ 个命中 | $O(m+n+K)$ | 最坏 $O(\log(2n))$ | 只生成四个定长系数，所有递归层共享一个三次多项式 |
| 逐行合计选 $Q$ 项 | $O(m+n+Q)$ | 期望 $O(\log(2n))$ | 每次尝试用两个独立多项式，分别控制配额树和所有报告 |
| 全局选 $k$ 项 | $O(m+n+k)$ | 期望 $O(\log(2mn))$ | 两个多项式生成坐标，一个负责报告 |

**报告证明最容易错在哪里。** 同一个哈希决定每一层的父集和子集，不能再假设给定父集后子集仍是均匀半样本。固定一行及原矩阵中的轻列列表，令 $G$ 为首个子列前的父列数。四阶矩给出 $\Pr(G\ge s)=O(s^{-2})$。对任意事件 $A$，逐项取尾界与 $\Pr(A)$ 的较小者，得到 $\mathbb E[G\mathbf 1_A]=O(\sqrt{\Pr(A)})$。一行原有 $d$ 个命中，某层密度为 $z$ 时，对全部倍增阶段的期望收费为 $O(\sqrt{dz}+dz)$。跨层求和得到 $O(d)$。固定长度系数取模可能略有偏差，附录 B 对整个运行的期望只转移一次，倍率至多 16。

**选择证明另计。** 配额树按第一次走向第二份样本的深度分组。附录 D 给出整棵树的期望报告数上界 $3968Q$，写入上限 $2^{14}Q$，访问宽度上限 $8n$。给定配额哈希，未设限的报告任务由精确结果决定，故可共用另一个独立哈希。全局选择直接扫描至多 $256k$ 个保留项，否则取第 $\lceil16k/u\rceil$ 个样本为枢轴，其中 $u=\min(m,k)$。完整候选长度的尾界保证了首次写入之前的期望工作也受控。超额时整次重启。这些常数用于证明存在性，尚无实用加速结论。

**适用边界。** 对每行非空的连续窗口，左右端点都不减当且仅当该形状上任意满足局部条件的输入都能把空位排在有效项之后并保持全单调。此结论针对统一补全能力。四行反例排除了任取一行按奇偶名次抽一半的策略。显式逐层剥离且第一份样本分布不依赖键序、以常数概率明显缩小时，需要对数个随机位。两条限制均无法排除一般的确定性线性算法。

## 审稿、查新和证据等级

- [审稿人](REFEREE9.md)只读冻结的第八轮英文稿。内部建议为小修。已补上输入固定时点、请求范围、几乎必然终止、写入预算和条件化失败的具体例子。新增附录虽经分步核对，还没有获得相同层级的独立通读。
- [查新记录](https://github.com/Anchen-AI4Math/ResearchMath/blob/a227f078bf23465f3f3957b858e8e2237cdb7748/projects/StructuredMinPlus/ROUND9_PRIOR.md)追至 Chan 第 1472 页的文献 [32]。Millman 等人的 ISVD 2012 论文只核到摘要和后续引用，尚未取得全文。已知命中列表时，后缀数组能帮助批量对偶比较，无法直接用于找出这些列表。Knudsen–Thorup 的通用逆向分析熵下界与此处的特定间隙分布条件不同。Undermind 免费检索额度用完后，改查公开原文和书目，未付费追加检索。
- 下一轮优先让新读者只看附录 A–E，重建首次分支计数、复用种子的条件和两套尾界。另查可合法取得的 ISVD 全文。看实际推导和证据决定是否值得升级。

## 核验和复现

固定 C 为 `a227f078bf23465f3f3957b858e8e2237cdb7748`。协调分支计划 `597332c`，审稿记录 `d24a053`。本轮使用本地合成输入。Windows、CPython 3.14.7、Lean 4.36.0、Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`。

- [实验日志](https://github.com/Anchen-AI4Math/ResearchMath/blob/a227f078bf23465f3f3957b858e8e2237cdb7748/projects/StructuredMinPlus/PROGRESS.md)中，22,032 组小矩阵和系数、16,906 组配额分区、619 组可补全的行序及 50 个不兼容掩码通过。新驱动 5.570 秒。原均匀采样完整测试含 912,300 条路径，143.741 秒。
- [独立整数计算](scripts/selection_digest.py)重放旧稿第 7–8 节的两个推论。1,078,152 组有序样本与配额组合耗时 0.289 秒，7,884 组全局参数耗时 3.012 秒。只验证对应有限范围。
- [Lean](lean/FirstTurn.lean)只导入 Init。证明需求每次向上取半，隔 $k+1$ 层仍至少为 2 时，$2^k$ 个后代需求之和小于祖先需求。另有单位需求反例。独立运行 5.125 秒，两个主引理只依赖 propext 与 Quot.sound，反例无公理。未形式化概率、程序或整篇定理。
- 根库在 `916c9042a63d5314bacc5c42ed8c170d3aef6669` 运行 `python -B scripts/verify.py` 退出 0。六项测试、错误证书拒绝与索引同步通过。增量构建 21.06 秒，99 个声明审计 28.22 秒，独立内核重放 5,301 个声明 16.14 秒，无类型错误。Nanoda 有一条 `Unable to print axioms` 显示诊断。研究脚本和独立引理不计入根库 CI。
- Tectonic 0.17.0+20260731 编译。16 页 PDF 已逐页检查，Fontconfig 仍有默认配置提示，字体均已嵌入，未发现缺字或未解析引用。快照含稿源，PDF 留在本地。

在已取得固定提交和 Lake 依赖的协调分支根目录使用新目录运行。快速模式可省略 `--full`。

~~~powershell
python -B shared/scripts/snapshot.py artifacts/M0-20261217-r9
$Snapshot = (Resolve-Path artifacts/M0-20261217-r9).Path
lake env lean -j1 -DwarningAsError=true "$Snapshot/shared/lean/Incidence.lean"
Set-Location $Snapshot
lean -j1 -DwarningAsError=true shared/lean/FirstTurn.lean
lean -j1 -DwarningAsError=true shared/lean/Guard.lean
lean -j1 -DwarningAsError=true shared/lean/Sampling.lean
python -B -S shared/scripts/selection_digest.py
python -B -S shared/scripts/threshold_digest.py
python -B -S shared/scripts/sample_digest.py
Set-Location projects/StructuredMinPlus
python -B -S check_short_seed.py
python -B -S check_guards.py --full
python -B -S check_storage.py
python -B -S global_selection.py
python -B -S check_samples.py
Set-Location paper
tectonic reporting.tex
~~~
