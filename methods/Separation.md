# 精确分离与有限模式

对有限个非严格线性约束 Ax ≤ b，先尝试非负行组合。系数可取整数或有理数，变量无符号限制。不可行若只源自整性，例如 2x=1，此种证书可能不存在。等式先拆成两个方向，方向变换须同步改变右端。

## 证明路线

1. 固定行列顺序和原始 A、b。让外部 LP 求解器给出候选 y。将精确分数向量交给 `python scripts/weights.py` 的标准输入，例如 `[1,"1/2"]`。输出是 Fin 2 上的有理数 Certificate 表达式。禁止把求解器的舍入容差当成等式。
2. `ResearchMath.Separation.check` 检查每项非负、每列 `coefficient` 恰为零、加权右端严格小于零。错误方向、漏列或零间隙都可能使证明失败。
3. 假设有解，逐行乘以非负权再相加。`combine` 交换求和次序，左端化为零，得到 0 ≤ yᵀb < 0。`check_sound` 封装矛盾。下例是两个相冲突的库存界。

```lean
module
import ResearchMath.Computational.LinearProgramming.Separation
import Mathlib.Algebra.Order.Ring.Int
import Mathlib.Data.Fintype.Sets
open ResearchMath.Separation

-- x ≤ 0 and -x ≤ -1.
example : ¬ ∃ x, feasible (fun (i : Bool) (_ : Unit) => if i then (1 : ℤ) else -1)
    (fun i : Bool => if i then 0 else -1) x :=
  check_sound (c := ⟨fun _ => 1⟩) (by decide)
```

## 有限模式

原研究的标记列允许不同下界。用 `checkPatterns` 逐列检查菜单中每个模式的代价下界，并验证预算小于下界和。`patterns_sound` 对任何逐列选择求和得到矛盾。调用者仍须证明原问题的每个可行列都在菜单内，且预算确实成立。遗漏一个模式会改变问题；空菜单会使选择本身不可能。见[二元列实例](../Examples/Separation.lean)。

稠密检查约需行数乘列数次环运算，菜单检查随总模式数增长。有理数归约还受位长影响，可清正分母后在整数域验证相应整数命题。直接归约遇到透明度限制时可用 `decide +kernel`。

来源为 [Dual.exclude、Dual.refined 及许可](../research/EXTRACTION.md)。一般线性分离使用 Farkas 引理的充分方向，原二次模式化简须单独证明。
