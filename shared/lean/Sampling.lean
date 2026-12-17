import Init

/-! Two deterministic facts for a single row, using one-based original ranks. -/
namespace Sampling

def half (q : Nat) : Nat := (q + 1) / 2

/-- Each selected prefix has k distinct ranks bounded by its kth rank.
    Disjointness across the two prefixes forces one bound to reach q. -/
theorem threshold {q u v : Nat} (hq : 2 ≤ q) (a b : List Nat)
    (la : a.length = half q) (lb : b.length = half q)
    (da : a.Nodup) (db : b.Nodup)
    (apart : ∀ x ∈ a, ∀ y ∈ b, x ≠ y)
    (pa : ∀ x ∈ a, 1 ≤ x ∧ x ≤ u) (pb : ∀ y ∈ b, 1 ≤ y ∧ y ≤ v) :
    q ≤ max u v := by
  apply Nat.le_of_not_gt
  intro bad
  have distinct := List.nodup_append.mpr ⟨da, db, apart⟩
  have small : a ++ b ⊆ List.range' 1 (q - 1) := by
    intro x hx
    rw [List.mem_range'_1]
    rcases List.mem_append.mp hx with ha | hb
    · have := pa x ha
      omega
    · have := pb x hb
      omega
  have size := distinct.length_le_of_subset small
  rw [List.length_append, List.length_range', la, lb] at size
  unfold half at size
  omega

-- At q = 2 each singleton may select the same rank 1 if overlap is allowed.
theorem overlap : ∃ a b : List Nat,
    a.length = half 2 ∧ b.length = half 2 ∧ a.Nodup ∧ b.Nodup ∧
    ¬ (a ++ b).Nodup ∧ (∀ x ∈ a ++ b, 1 ≤ x ∧ x ≤ 1) ∧ max 1 1 < 2 := by
  exact ⟨[1], [1], by simp [half]⟩

/-- Integer estimates only. The sharper inequality is tight at q = 3. -/
theorem rounding {q : Nat} (hq : 2 ≤ q) :
    8 * (4 * half q + q - 1) ≤ 28 * q ∧
    3 * (4 * half q + q - 1) ≤ 10 * q := by
  unfold half
  omega

example : 3 * (4 * half 3 + 3 - 1) = 10 * 3 := by decide
example : ¬ 8 * (4 * half 1 + 1 - 1) ≤ 28 * 1 := by decide

#print axioms threshold
#print axioms overlap
#print axioms rounding
end Sampling
