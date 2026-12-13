# 同时重标号两个子集

当两行必须共用一个置换时，先检查全集大小、两个边际数与交集数。只分别匹配行和，可能把重合位置移开。例如两行各有一个 1，重合和错开不能互相置换。

## 证明路线

1. 用 `ResearchMath.Joint.label` 将两次成员测试合成 Bool × Bool。给出 A、B 都包含在 U 中的证明。布尔谓词用 `U.filter` 先截到研究范围。
2. `partition` 给每个元素唯一标签，`disjoint` 证明异标签不交。四个集合是交集、两侧差集和并集的补集。
3. 用 `bounds` 得 c ≤ a、c ≤ b、a+b ≤ m+c。`card_cell` 依次给出 c、a−c、b−c、m+c−(a+b)。自然数中先算 m−a−b 会丢信息，例如 m=5、a=b=c=4 时正确答案是 1。
4. 在两个有限类型上同样计算四个数。由 Fintype.equivOfCardEq 在每个纤维建立等价，再用 Equiv.ofFiberEquiv 拼接。`relabel` 返回同时保留两个标签的等价。

```lean
import ResearchMath.Combinatorics.Counting.Joint
open ResearchMath.Joint
example : ∃ e : Fin 4 ≃ Fin 4, ∀ x,
    label {1,2} {2,3} (e x) = label {0,1} {1,2} x :=
  relabel rfl (by decide) (by decide) (by decide)
```

原应用在每个商块内对齐两条邻接行，要固定支点还需单点标签。此定理不保持任意第三条关系。另一应用是按两个调查问题的答案重排样本，见 [实例](../Examples/Joint.lean)。按标签扫描只需线性次成员查询，具体 Finset 查询可能线性。存在性证明不执行排列枚举，也不输出可计算置换。

来源为 [Duo.transport 与许可证说明](../research/EXTRACTION.md)，使用 Mathlib 的等价和基数接口重新证明。
