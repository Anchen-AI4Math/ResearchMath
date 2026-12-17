# 第八轮 · 论文级内部审查

2026 年 12 月 17 日　[事前计划](ROUND8_PLAN.md) · [看板](../RESEARCH_BOARD.md) · [六个固定版本](https://github.com/Anchen-AI4Math/ResearchMath/blob/ba9e15463750114d4a284ab3c34f4dadadd695bf/shared/studies.json) · [第七轮](ROUND7.md)

**决定继续 C，评级保持内部 L2。** [九页英文初稿及复现说明](https://github.com/Anchen-AI4Math/ResearchMath/blob/a088be593e76d3fa35ce1f0d681e996eb8d7803d/projects/StructuredMinPlus/paper/README.md)和 [TeX 源码](https://github.com/Anchen-AI4Math/ResearchMath/blob/a088be593e76d3fa35ce1f0d681e996eb8d7803d/projects/StructuredMinPlus/paper/reporting.tex)已固定。内部独立推导支持主要计数论证，选择算法的最坏存储问题已修复。仍须确认优先权并接受外部审查。未署名、未选定会场、未投稿。其余五个项目不改版本或评级。

## 核心贡献应当怎样答辩

- **问题**　完整的 $m$ 行 $n$ 列矩阵只保证一个方向的全单调性。每行可以比较两列，可以询问一项是否落在该行按键排序的未知前缀内。要求无序列出全部 $K$ 个命中。行号与列号的顺序给定，访问和字操作按单位计费。
- **上界**　[算法](https://github.com/Anchen-AI4Math/ResearchMath/blob/a088be593e76d3fa35ce1f0d681e996eb8d7803d/projects/StructuredMinPlus/threshold.py)只递归处理一次均匀半样本。每当长度上限翻倍，选出命中数不超过上限的样本列作为参照。两次边界比较要么给出覆盖候选位置的短列表，要么保证待测列插入后在某行取胜。随后逐层移走当前行最小值所在的列。总时间期望为 $O(m+n+K)$，任意一次运行的存储为 $O(m+n+K)$ 个字。坏样本仍可导致平方时间。
- **下界**　事先不知道 $K$ 且需逐项返回时，每行至少要查一次命中谓词。若 $K<n$，令每行的顺序相同，只有首行前 $K$ 项命中。把一个未触及的后部列在所有行调至最前，并把它加入首行命中集，全部已查询答案不变。故至少需要 $(n-K)/2$ 次访问。再计入输出得到 $\Omega(m+n+K)$。该结论限于第 2 节模型和报告任务。
- **两个推论**　逐行取配额 $q_r$，总量 $Q$，期望 $O(m+n+Q)$。全局取前 $k$ 个需要跨行比较，期望 $O(m+n+k)$。两者均无序返回，不涵盖不可访问的矩阵缺口，也不推出一般 Min-Plus 卷积的新上界。

## 内部审查结果

| 审查 | 结论和适用范围 |
| --- | --- |
| 不看原计数证明重建 | 内部审查者先读第七轮算法与实现说明。固定原节点中至少有 $\max(1,t-1)$ 个命中的行集 $H_t$。把原节点命中数不超过 $t$ 的列按行键排在前面，其余列放到最后。任何在该行获胜的轻列都处于首个样本之前。均匀抽取 $b=\lfloor v/2\rfloor$ 列时，该间隙的期望是 $(v-b)/(b+1)$。逐行求和得到原来的插入计数界，无需对自适应行集作条件化。两种证明均写入第 5 节。 |
| 空间反例 | 旧实现若逐层保存所有活跃行，即使命中数等于行数，也可能保留 $m\log n$ 个行号。新版只保存下降时删去的行，回升时有序归并。同一行至多存在于一层删除记录。 |
| 选择算法 | [逐行](https://github.com/Anchen-AI4Math/ResearchMath/blob/a088be593e76d3fa35ce1f0d681e996eb8d7803d/projects/StructuredMinPlus/samples.py)和[全局](https://github.com/Anchen-AI4Math/ResearchMath/blob/a088be593e76d3fa35ce1f0d681e996eb8d7803d/projects/StructuredMinPlus/global_selection.py)的旧时间分析仍成立，但中间报告可能达到平方规模。逐行选择整棵树共用 $64Q$ 次写入上限，全局每次尝试最多 $16k$ 次。超额前整次作废，重新独立抽样。由未设限的期望报告量和 Markov 不等式得到成功概率分别至少为 $1/2$ 和 $1/4$。 |
| 有限形式化 | [Lean 说明](lean/INCIDENCE.md)和[源码](lean/Incidence.lean)只证明固定轻列、固定见证行集、行内严格名次下的插入映射、基数上界和半样本归一化。并列或随样本改变轻列的反例也通过。尚未连接到整个算法、抽样分布或期望递推。 |

## 查新与取舍

[原始来源与版本摘要](https://github.com/Anchen-AI4Math/ResearchMath/blob/a088be593e76d3fa35ce1f0d681e996eb8d7803d/projects/StructuredMinPlus/ROUND8_PRIOR.md) · [前一轮比较](https://github.com/Anchen-AI4Math/ResearchMath/blob/a088be593e76d3fa35ce1f0d681e996eb8d7803d/projects/StructuredMinPlus/ROUND7_PRIOR.md)

[Chan，SODA 2021 定理 4.1](https://par.nsf.gov/servlets/purl/10300143#page=11)列出 $O(m+n+K\log^* n)$ 以及固定次数迭代对数的另一上界。其线性情形还要求转置全单调。Agarwal–Sharir 的对偶保持上下关系，但获取对偶顺序仍需费用。Alon–Azar 已允许指定多个名次，所列比较次数和计算模型与本稿不同。单个转置比较在零预处理时的反例不能排除批量摊还。查新覆盖范围见检索记录，未确认首创。

下一轮优先追查 Chan 第 1472 页的离散包络文献和批量对偶比较，按相同输入权限计算列出整个前缀的费用。若已有等价定理则收窄主张。性能混合方案暂缓。更大规模的 Lean 工作排在纸面复核之后。

## 实验与复现

[精确测试记录](https://github.com/Anchen-AI4Math/ResearchMath/blob/a088be593e76d3fa35ce1f0d681e996eb8d7803d/projects/StructuredMinPlus/PROGRESS.md) · [反例](https://github.com/Anchen-AI4Math/ResearchMath/blob/a088be593e76d3fa35ce1f0d681e996eb8d7803d/projects/StructuredMinPlus/FAILED.md) · [强制样本测试](https://github.com/Anchen-AI4Math/ResearchMath/blob/a088be593e76d3fa35ce1f0d681e996eb8d7803d/projects/StructuredMinPlus/check_storage.py)

- 两行四列和三行四列共穷举 912,300 条路径，额外 5,253 次首层抽样，逐项核对直接扫描、各阶段插入条件、轻列计数和两条加权不等式。完整测试 119.040 秒。另测 4,200 个全局选择请求，4.082 秒。
- 在 256 阶相同递增行上强制首轮坏样本。逐行每行选两项，首份完整报告按构造有 49,408 项，预算 32,768。全局选 256 项，完整报告会有 65,536 项，预算 4,096。两者均重启一次并得到正确结果。四种规模及边界测试 2.095 秒。
- 最大分散例中确定性 frontier 平均访问 1,282,711 次，新实现 1,493,991 次。新实现减少了相对旧 mask 方法的访问，未显示普遍加速。本轮复现实验使用本地合成输入。

C 版本 `a088be593e76d3fa35ce1f0d681e996eb8d7803d`。计划 `fa5e255`，局部 Lean 核验 `0e09e2e`。Windows、CPython 3.14.7、Lean 4.36.0、Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`。在具备六个固定提交和 Lake 依赖的协调分支根目录运行，目标目录应为新目录。快速复现可去掉 `--full` 跳过三行穷举。

~~~powershell
python -B shared/scripts/snapshot.py artifacts/M0-20261217-r8
$Snapshot = (Resolve-Path artifacts/M0-20261217-r8).Path
lake env lean -j1 -DwarningAsError=true "$Snapshot/shared/lean/Incidence.lean"
Set-Location $Snapshot
lean -j1 -DwarningAsError=true shared/lean/Guard.lean
lean -j1 -DwarningAsError=true shared/lean/Sampling.lean
python -B -S shared/scripts/threshold_digest.py
python -B -S shared/scripts/sample_digest.py
Set-Location projects/StructuredMinPlus
python -B -S check_guards.py --full
python -B -S check_storage.py
python -B -S global_selection.py
python -B -S check_samples.py
python -B -S bench_guards.py
Set-Location paper
tectonic reporting.tex
~~~

本地用 Tectonic 0.17.0+20260731 编译，逐页检查九页输出。Fontconfig 报默认配置缺失，最终 PDF 字体均已嵌入，未发现缺字或未解析引用。PDF 为本地生成物，快照只收录指定 TeX 源文件。

根库在 `916c9042a63d5314bacc5c42ed8c170d3aef6669` 另跑 `python -B scripts/verify.py`，退出码 0。六项测试、拒绝错误证书、索引同步通过。增量构建 19.66 秒，99 个声明审计 30.48 秒，独立内核重放 5,301 个声明 20.51 秒，无类型错误。Nanoda 仍有一条 `Unable to print axioms` 显示诊断。以上与独立 Lean 文件和研究程序的运行分开。
