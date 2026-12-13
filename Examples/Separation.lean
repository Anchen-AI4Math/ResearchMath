module
import ResearchMath.Computational.LinearProgramming.Separation
import Mathlib.Algebra.Order.Ring.Int
import Mathlib.Data.Fintype.Sets
open ResearchMath.Separation

-- x ≤ 0 and -x ≤ -1.
example : ¬ ∃ x, feasible (fun (i : Bool) (_ : Unit) => if i then (1 : ℤ) else -1)
    (fun i : Bool => if i then 0 else -1) x :=
  check_sound (c := ⟨fun _ => 1⟩) (by decide)

-- A marked binary column must contribute 1. Total budget is zero.
example : ¬ ∃ x : Bool → Bool, (∀ j, x j ∈
    (if j then ({true} : Finset Bool) else {true,false})) ∧
    (∑ j, if x j then (1 : ℤ) else 0) ≤ 0 :=
  patterns_sound (menu := fun j : Bool => if j then {true} else {true,false})
    (cost := fun _ p => if p then (1 : ℤ) else 0)
    (floor := fun j => if j then 1 else 0) (cap := 0) (by decide)
