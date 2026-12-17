import Init

/-! Integer core of the first-right-turn bound in Appendix D.
The input q is the ancestor's demand. No distributional assumptions. -/
namespace FirstTurn

def demand (q : Nat) : Nat → Nat
  | 0 => q
  | d+1 => (demand q d + 1) / 2

theorem lower (q d : Nat) (pos : 0 < q) :
    2^d * (demand q d - 1) < q := by
  induction d with
  | zero => simp [demand]; omega
  | succ d ih =>
    rw [Nat.pow_succ, Nat.mul_assoc, demand]
    have step : 2 * ((demand q d + 1) / 2 - 1) ≤ demand q d - 1 := by omega
    exact Nat.lt_of_le_of_lt (Nat.mul_le_mul_left _ step) ih

/-- One forced right edge and k free edges give at most 2^k paths.
For non-unit descendant demands their combined demand is below q. -/
theorem group (q k : Nat) (pos : 0 < q) (branch : 2 ≤ demand q (k+1)) :
    2^k * demand q (k+1) < q := by
  have h := lower q (k+1) pos
  rw [Nat.pow_succ, Nat.mul_assoc] at h
  have step : demand q (k+1) ≤ 2 * (demand q (k+1) - 1) := by omega
  exact Nat.lt_of_le_of_lt (Nat.mul_le_mul_left _ step) h

/-- At unit demand there is no further partition. Without this stopping
rule the analogous inequality fails even with one remaining free edge. -/
theorem unitCounterexample :
    demand 2 2 = 1 ∧ ¬ (2^1 * demand 2 2 < 2) := by decide

#print axioms lower
#print axioms group
#print axioms unitCounterexample

end FirstTurn
