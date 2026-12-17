# 第二轮评审 · 2026 年 12 月 16 日

[研究看板](../RESEARCH_BOARD.md) · [本轮固定版本](https://github.com/Anchen-AI4Math/ResearchMath/blob/616d128a33f160181fe7409cebc7a19a1bc35989/shared/studies.json) · [首轮记录与勘误](REVIEW.md)

**决策**　继续 C 的理论审稿，保留 F 做可复用的验证案例，B 归档。A、D、E 没有新的重启依据。本轮没有 L3。下次筛选首先回答一个问题，已发表的矩阵搜索工具能否直接给出 C 的整个时间界和线性空间界。

## 一处影响结论的更正

我漏查了已有的确定性真次二次 Min-Plus 卷积算法。**撤回首轮及本轮早期草稿中的条件下界。** [Saha–Ye 定理 1.3](https://arxiv.org/pdf/2610.20297v1#page=3) 给出多项式有界整数上的确定性距离乘积算法。按平方根分块，卷积指数可以取 1.9981716，忽略对数因子。[Zhou 备注 B.1](https://arxiv.org/pdf/2611.15792v1#page=64) 也直接解释了这条路线。这个指数足以否定旧前提，未用它指代最佳纪录。

原来的双符号补齐构造保留为指数传递归约。[更正及分块推导](https://github.com/Anchen-AI4Math/ResearchMath/blob/5a22deaa36a030d4398415763fad170f0572d8e0/projects/StructuredMinPlus/LITERATURE.md) 和 [14,650 次交叉检查](https://github.com/Anchen-AI4Math/ResearchMath/blob/5a22deaa36a030d4398415763fad170f0572d8e0/projects/StructuredMinPlus/check_transfer.py) 说明原因。检查使用朴素距离乘积，只验证分块还原。外部快速算法的正确性取自所引文献。

## C · StructuredMinPlus

[乘积界证明](https://github.com/Anchen-AI4Math/ResearchMath/blob/5a22deaa36a030d4398415763fad170f0572d8e0/projects/StructuredMinPlus/PRODUCT.md) · [算法](https://github.com/Anchen-AI4Math/ResearchMath/blob/5a22deaa36a030d4398415763fad170f0572d8e0/projects/StructuredMinPlus/product_bound.py) · [文献逐项比较](https://github.com/Anchen-AI4Math/ResearchMath/blob/5a22deaa36a030d4398415763fad170f0572d8e0/projects/StructuredMinPlus/PRIORITY.md) · [运行记录](https://github.com/Anchen-AI4Math/ResearchMath/blob/5a22deaa36a030d4398415763fad170f0572d8e0/projects/StructuredMinPlus/PROGRESS.md) · [合并反例](https://github.com/Anchen-AI4Math/ResearchMath/blob/5a22deaa36a030d4398415763fad170f0572d8e0/projects/StructuredMinPlus/COMPOSITION.md)

$N$ 为总长度。保留下标，允许用有限实数替换任意坐标，$a,b$ 为两个输入分别变为凸序列的最小修改数。单位成本精确算术模型下，纸面结论为确定性 $O(N+ab)$ 时间，$O(N)$ 空间。无需预知位置，正负异常可混合。直接处理外供冗余掩码时费时按实际掩码大小计。整数位宽与索引假设见正文。

1. 以互不相交的违例三元组取得三倍以内的修复集合。双侧无标记时从凸卷积最小点双向跳过禁段，交替跳转按相邻边计费。双侧有标记时直接枚举。
2. 余下两类对应可访问完整值的 Monge 矩阵。先求无遮挡的最左最优列，只修补该列被禁用的行。行列最多各有 $d$ 个禁用项时，每 $d$ 个不同最优列一组，每组最多 $d^2$ 行要修补。相邻整组内必有合法列，由 Monge 不等式排除更远的列。
3. 含 $h$ 个待修补行的窗口按 $\lceil h/d\rceil$ 列分块。局部区间查询只花 $O(h)$，另计掩码读取成本。所有窗口的总宽至多是矩阵宽度的三倍。复核覆盖并列、短尾、域外延拓、完全禁用行和空间回收。

若 $a=\Theta(N/\log N)$、$b=\Theta(\log N)$，本界为线性。旧的非平衡保证代入得到 $O(N\log N)$。这比较的是保证。对大编辑数还要比较一般整数卷积算法。已有 Gawrychowski–Mozes–Weimann 子列查询足以给出旧界中混合项的时间保证。窗口方法及整套参数界仍需查重，尤其是 Chan 的逐行选择、离线查询和有禁位的矩阵搜索。Brand–Lassota 的凸分块与凸秩是不同参数，他们的开放问题仍在。

### 独立检查 · 让全部异常对都触发修补

令 $d\ge1$、$k=2^d$、两序列各长 $n=4dk$。从全零开始，第一侧在 $x_i=1+4di$ 放入 $-1-i$，其中 $0\le i<k$。第二侧在 $y_j=1+4j$ 放入 $k+1$，其中 $0\le j<d$。每个凹点及其右侧两个点、每个凸峰及其左右邻居都给出各自序列中互不相交的违例，归零足以修复。故 $a=k,b=d$，且 $ab=N/8$。

用上述精确掩码时，第一侧带标记、第二侧补全为零的行最优位置是能使用的最大 $x_i$。每个 $x_i+y_j$ 都小于 $n$，彼此不同，恰好禁用对应的最优列。若 $i>0$，前一凹点可以配合法位置，真值为 $-i$。若 $i=0$，可取第一侧下标 $x_0+y_j$ 与第二侧 0，真值为 0。其余行有合法凹点时取最深凹点，否则在首尾取到 0。由此可逐项检查答案。

[独立脚本](scripts/review_minplus.py) 对 $d=1,\ldots,8$ 的 28,680 个输出比较闭式、自动修复及显式掩码，小样本还做二次枚举。显式模式命中 3,586 个被禁最优位置，即所有异常对。另有 2,848 组混合项与独立 SMAWK、首版算法及直接枚举一致，涉及 31,064 个被禁行，680 例旧补齐测试通过。Windows x64、CPython 3.14.7，种子 270121，脚本内部用时 4.268 秒。没有用计时推断渐近改进。

## 算术张量几何适用在哪里

[OpenAI 12 月 11 日版定理 1.1](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L234-L286) · [形式化范围](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/lean/docs/382.md#L24) · [本轮推论及证明](https://github.com/Anchen-AI4Math/ResearchMath/blob/5a22deaa36a030d4398415763fad170f0572d8e0/projects/StructuredMinPlus/TENSOR.md)

取两个任意有限非空整数下标集，较小者大小为 $n$。普通卷积的关联张量记录 $a+b=c$。把三个端点放在单位正三角形上。若一个整数张量逐项模 2 等于该关联张量，且它是若干个经局部复线性映射的线路乘积之和，令各项加权线路长度为 $W_i$，则引用原文定理可得

$$
\sum_i 2^{2W_i/3}\ge n.
$$

证明对张量幂取相同下标频数的层，用重排不等式提取对角张量，再应用模 2 的估计。其意义在于即使各项复线性映射无法逐项模 2 化，仍能限制整体表示。推论经过内部复核，尚未查清优先权。一般张量定理不在 OpenAI 第 382 组所列 Comparator 声明内，本项目未重建外部证明。

普通卷积的系数、子集和的可达性和 Min-Plus 的最小代价是三种不同的输出。两个重量均为 1 的物品在和 1 处有两种见证，模 2 后变成零。大底数编码能读出最小代价，却可能让单个编码占用与代价值同阶甚至更多的比特。除非给出保留字宽和时间的模拟，线路长度不能作为 RAM 时间下界。先将这个结果留作探索笔记。

## F · 保留机器费用证明

[结果](https://github.com/Anchen-AI4Math/ResearchMath/blob/614fa76b60b2f472204ad3fcc18ed3a975055c51/projects/FineGrainedLean/RESULTS.md) · [重放记录](https://github.com/Anchen-AI4Math/ResearchMath/blob/614fa76b60b2f472204ad3fcc18ed3a975055c51/projects/FineGrainedLean/PROGRESS.md) · [外部结果边界](https://github.com/Anchen-AI4Math/ResearchMath/blob/614fa76b60b2f472204ad3fcc18ed3a975055c51/projects/FineGrainedLean/LITERATURE.md)

一个固定的 28 条指令程序处理 $L=nd$ 对已经交错的位。输入头为 $L$，每个位占一字。Lean 证明包括停止在内的精确步数 $19L+8$、每个较小预算超时、访存和保留区域。读出表后，两个颜色可独立选择行，Hamming 阈值问题与 OV 等价。离线审计覆盖 553 个声明，其中包括生成的辅助定义，项目有 48 个显式命名定理和 13 个例子。

交错布局的构造、维度头、CNF 枚举与调用目标求解器仍未计费。[OpenAI 第 378 组](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/lean/docs/378.md#L7-L11) 的固定宽度 SAT 结果也使常规 ETH、SETH 失去依据。SAT 到 OV 的单向归约不会由此自动给出更快的 OV 算法。下一步用相同的费用定理连接两段实际机器程序，检查维度和字宽的承诺。框架继续按 L1 跟踪。

## B · 归档当前方向

[来源和推导](https://github.com/Anchen-AI4Math/ResearchMath/blob/a8fb5765ff39adaa5ad5470d8b7b4856c5d236ef/projects/AdaptiveSubsetSum/REVIEW.md) · [实验](https://github.com/Anchen-AI4Math/ResearchMath/blob/a8fb5765ff39adaa5ad5470d8b7b4856c5d236ef/projects/AdaptiveSubsetSum/PROGRESS.md)

字对齐游程编码配合移位、截断、合并和按输出增长的存储即可推得同阶更新界。需要常数字长的计数器，已有库的预分配策略也不能照搬。新回归覆盖 12,276 个大小实例、135,156 次更新和 854 个边界实例。限定表示模型的三倍覆盖保证仍有价值，独立论文动机已较弱。

## 复现

在协调分支的已提交检出中运行。Git 对象库需包含清单所列版本，目标目录必须未创建。末行可追加公开 3SUM 检出的路径进行离线重放，这是本轮实测的模式。无参数时按脚本下载并验哈希。

```sh
python -B shared/scripts/snapshot.py artifacts/M0-20261216
cd artifacts/M0-20261216
python -B shared/scripts/review_minplus.py
python -B projects/StructuredMinPlus/check_product.py
python -B projects/StructuredMinPlus/check_tensor.py
python -B projects/StructuredMinPlus/check_transfer.py
python -B projects/StructuredMinPlus/separation.py
python -B projects/AdaptiveSubsetSum/stream_check.py
python -B projects/FineGrainedLean/replay.py
```

在基础提交 `916c9042a63d5314bacc5c42ed8c170d3aef6669` 上用一个 Lean 线程执行 `python scripts/verify.py`，退出码 0。Lean 4.36.0 (`611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`)，Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`，Python 3.14.7。Lake 增量构建 17.34 秒，根审计 99 个声明用时 23.06 秒，独立重放 5,301 个声明用时 14.96 秒，无类型检查错误。6 个脚本测试、错误证书拒绝和索引同步通过。Nanoda 仍有一处 `Unable to print axioms` 格式化诊断。根库 CI 不覆盖上述项目脚本和独立 Lean 文件。本轮没有使用付费云端计算。
