module
import ResearchMath.Computational.LinearProgramming.Separation
import Mathlib.Algebra.Order.Ring.Int
import Mathlib.Algebra.Order.Ring.Rat
import Mathlib.Data.Fintype.Sets
open ResearchMath.Separation

private def A (i : Bool) (_ : Unit) : ℤ := if i then 1 else -1
private def b (i : Bool) : ℤ := if i then 0 else -1

example : check A b ⟨fun _ => 1⟩ = true := by decide
-- Nonzero column, zero gap and wrong sign are separate failures.
example : check A b ⟨fun i => if i then 0 else 1⟩ = false := by decide
example : check A (fun _ => 0) ⟨fun _ => 1⟩ = false := by decide
example : check A (fun _ => 1) ⟨fun _ => -1⟩ = false := by decide
example : check (K := ℚ) (fun (i : Bool) (_ : Unit) => if i then (1 : ℚ) else -1)
    (fun i => if i then (0 : ℚ) else -1/2) ⟨fun _ => 1⟩ = true := by decide +kernel
example : checkPatterns (fun _ : Unit => ({true,false} : Finset Bool))
    (fun _ p => if p then (1 : ℤ) else 0) (fun _ => 1) 0 = false := by decide
