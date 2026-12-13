# 覆盖搜索证书

当所有可能解可以逐步分解到易排除的子问题时，选择 `ResearchMath.Search`。证书是一棵有限二叉树。见证类型 X 和状态 S 无须枚举，叶证据 L 也可由问题自行选择。

## 证明路线

1. 定义 `Rules.valid s x`，证明原问题有解会在根产生一个有效见证。切勿把目标矛盾藏在状态定义中。
2. 提供可计算的 `branch` 和 `reject`。证明 `covers` 将任一有效见证保留在至少一个子状态，`excludes` 排除叶状态的所有见证。分支可重叠。
3. 外部程序给出子状态和叶证据。`check` 验证局部条件和左右子树。`check_sound` 对树归纳，叶用排除性，内节点由覆盖性选取发生矛盾的子树。

```lean
module
import ResearchMath.Computational.FiniteSearch.Cover
open ResearchMath.Search
example : ¬ ∃ x, (lists (fun n : Nat => decide (n*n = 7))).valid [1,2,3] x :=
  check_sound (t := .split [1,2] [2,3] (.leaf ()) (.leaf ())) (by decide)
```

原应用对边存在与否分支并用加权容量剪枝。[示例](../Examples/Cover.lean)演示两种边状态及整数平方根。列表适配器核对双向包含，额外子元素、漏解、非法叶分别见[拒绝测试](../Tests/Cover.lean)。抽象接口只要求覆盖，若有额外语法限制须编码在 branch 中。无穷树或仅凭启发式放弃的分支不适用。

一次接受检查访问整棵树，栈深随树高增长。列表并集核对在同量级父子列表上最坏为二次比较，大规模搜索宜提供带证明的位集适配器。来源见 [WeightedEdgeCover.checkCert_sound 与许可](../research/EXTRACTION.md)。
