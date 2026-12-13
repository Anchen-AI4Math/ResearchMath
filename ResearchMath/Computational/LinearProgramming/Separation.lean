module
public import Mathlib.Algebra.BigOperators.Ring.Finset
public import Mathlib.Algebra.Order.BigOperators.Group.Finset
public import Mathlib.Algebra.Order.Ring.Defs
public import Mathlib.Data.Fintype.Basic

@[expose] public section

/-! Exact dual infeasibility. The proposer has no proof obligations or authority. -/
namespace ResearchMath.Separation

variable {I J K : Type*} [Fintype I] [Fintype J]
  [CommRing K] [LinearOrder K] [IsStrictOrderedRing K]

structure Certificate (I K : Type*) where
  weight : I → K

def feasible (A : I → J → K) (b : I → K) (x : J → K) : Prop :=
  ∀ i, (∑ j, A i j * x j) ≤ b i

def coefficient (A : I → J → K) (c : Certificate I K) (j : J) : K :=
  ∑ i, c.weight i * A i j

def check (A : I → J → K) (b : I → K) (c : Certificate I K) : Bool :=
  decide ((∀ i, 0 ≤ c.weight i) ∧ (∀ j, coefficient A c j = 0) ∧
    (∑ i, c.weight i * b i) < 0)

omit [LinearOrder K] [IsStrictOrderedRing K] in
theorem combine (A : I → J → K) (c : Certificate I K) (x : J → K) :
    (∑ i, c.weight i * ∑ j, A i j * x j) = ∑ j, coefficient A c j * x j := by
  simp only [Finset.mul_sum, coefficient, Finset.sum_mul, mul_assoc]
  exact Finset.sum_comm

theorem check_sound {A : I → J → K} {b : I → K} {c : Certificate I K}
    (ok : check A b c = true) : ¬ ∃ x, feasible A b x := by
  unfold check at ok
  obtain ⟨hw,hz,hneg⟩ := of_decide_eq_true ok
  rintro ⟨x,hx⟩
  have h : (∑ i, c.weight i * ∑ j, A i j * x j) ≤ ∑ i, c.weight i * b i :=
    Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (hx i) (hw i)
  rw [combine] at h
  simp only [hz, zero_mul, Finset.sum_const_zero] at h
  exact (not_lt_of_ge h) hneg

/-- A finite menu per column. Different menus and floors allow marked columns. -/
def checkPatterns {P : Type*} (menu : J → Finset P) (cost : J → P → K)
    (floor : J → K) (cap : K) : Bool :=
  decide ((∀ j, ∀ p ∈ menu j, floor j ≤ cost j p) ∧ cap < ∑ j, floor j)

theorem patterns_sound {P : Type*} {menu : J → Finset P} {cost : J → P → K}
    {floor : J → K} {cap : K} (ok : checkPatterns menu cost floor cap = true) :
    ¬ ∃ x : J → P, (∀ j, x j ∈ menu j) ∧ (∑ j, cost j (x j)) ≤ cap := by
  unfold checkPatterns at ok
  obtain ⟨h,gap⟩ := of_decide_eq_true ok
  rintro ⟨x,hx,hcap⟩
  exact (not_lt_of_ge ((Finset.sum_le_sum fun j _ => h j _ (hx j)).trans hcap)) gap

end ResearchMath.Separation
