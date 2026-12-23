import Init

/-!
Deterministic accounting for the dry-run schedule, plus rational
arithmetic after an expander hitting estimate. The graph estimate
and the time model are external hypotheses. The symbol h counts
the secondary tapes, and g is the budget of the primary tape.
-/
namespace Restart

def cost : Nat → Nat → Nat
  | s, 0 => s
  | s, j+1 => 2 * cost s j

def past : Nat → Nat → Nat
  | _, 0 => 0
  | s, j+1 => past s j + 2 * cost s j

theorem phaseBound (g h : Nat) : g + h * (g / h) ≤ 2 * g := by
  have h₁ := Nat.mul_div_le g h
  omega

theorem geometric (s j : Nat) : past s j + 2 * s = 2 * cost s j := by
  induction j with
  | zero => simp [cost, past]
  | succ j ih =>
    simp only [cost, past]
    omega

theorem charged (s j x : Nat) (limited : x ≤ past s j + 2 * cost s j + cost s j) :
    x ≤ 5 * cost s j := by
  have e := geometric s j
  omega

/-- If a phase after the first is reached, its predecessor did not
    have enough time for the primary tape. -/
theorem primary (s j time : Nat) (base : s ≤ time)
    (fail : ∀ i, i < j → cost s i < time) : cost s j ≤ 2 * time := by
  cases j with
  | zero =>
    simp only [cost]
    omega
  | succ i =>
    have h := fail i (Nat.lt_succ_self i)
    simp only [cost]
    omega

/-- Each secondary tape is run to completion if its integer budget
    covers its complete cost, which includes initialization. -/
theorem secondary (s j h time : Nat) (hs : 0 < h) (base : s ≤ time)
    (fail : ∀ i, i < j → cost s i / h < time) :
    cost s j ≤ 2 * (h * time) := by
  apply primary
  · exact Nat.le_trans base (by simpa using Nat.mul_le_mul_right time hs)
  intro i hi
  have b := (Nat.div_lt_iff_lt_mul hs).mp (fail i hi)
  rw [Nat.mul_comm]
  exact b

theorem sevenSteps (r : Nat) : 2^r * 521^(7*r) ≤ 576^(7*r) := by
  rw [Nat.pow_mul, Nat.pow_mul, ← Nat.mul_pow]
  exact Nat.pow_le_pow_left (by decide) r

/-- Given the standard walk bound on a set of density at most 1/64
    and normalized eigenvalue at most 8/9, clear denominators. -/
theorem tail (r bad total : Nat)
    (walk : bad * 576^(7*r) ≤ total * 521^(7*r)) :
    2^r * bad ≤ total := by
  apply Nat.le_of_mul_le_mul_right _ (show 0 < 576^(7*r) from Nat.pow_pos (by decide))
  calc
    (2^r * bad) * 576^(7*r) = 2^r * (bad * 576^(7*r)) := Nat.mul_assoc ..
    _ ≤ 2^r * (total * 521^(7*r)) := Nat.mul_le_mul_left _ walk
    _ = total * (2^r * 521^(7*r)) := Nat.mul_left_comm ..
    _ ≤ total * 576^(7*r) := Nat.mul_le_mul_left _ (sevenSteps r)

#print axioms phaseBound
#print axioms geometric
#print axioms charged
#print axioms primary
#print axioms secondary
#print axioms sevenSteps
#print axioms tail
end Restart
