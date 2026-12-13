module
public import Mathlib.Data.Fintype.EquivFin
public import Mathlib.Logic.Equiv.Basic

@[expose] public section

/-! Simultaneous transport, motivated by Book Ramsey Duo.transport (see research/EXTRACTION.md). -/
namespace ResearchMath.Joint
open Finset
variable {α β : Type*} [DecidableEq α] [DecidableEq β]

/-- Two membership tests as a single label. -/
def label (A B : Finset α) (x : α) : Bool × Bool :=
  (decide (x ∈ A), decide (x ∈ B))

def cell (U A B : Finset α) (k : Bool × Bool) : Finset α :=
  U.filter fun x => label A B x = k

theorem partition (U A B : Finset α) (x : α) (hx : x ∈ U) :
    ∃! k, x ∈ cell U A B k :=
  ⟨label A B x, mem_filter.mpr ⟨hx, rfl⟩, fun _ h => (mem_filter.mp h).2.symm⟩

theorem disjoint (U A B : Finset α) {i j : Bool × Bool} (h : i ≠ j) :
    Disjoint (cell U A B i) (cell U A B j) :=
  disjoint_left.mpr fun _ hi hj => h ((mem_filter.mp hi).2.symm.trans (mem_filter.mp hj).2)

/-- Put the intersection back before subtracting either margin. -/
def expected (m a b c : ℕ) : Bool × Bool → ℕ
  | (true, true) => c
  | (true, false) => a - c
  | (false, true) => b - c
  | (false, false) => m + c - (a + b)

variable {U A B : Finset α}

theorem bounds (ha : A ⊆ U) (hb : B ⊆ U) :
    (A ∩ B).card ≤ A.card ∧ (A ∩ B).card ≤ B.card ∧
    A.card + B.card ≤ U.card + (A ∩ B).card := by
  refine ⟨card_le_card inter_subset_left, card_le_card inter_subset_right, ?_⟩
  rw [← card_union_add_card_inter]
  exact Nat.add_le_add_right (card_le_card (union_subset ha hb)) _

theorem card_cell (ha : A ⊆ U) (hb : B ⊆ U) (k : Bool × Bool) :
    (cell U A B k).card = expected U.card A.card B.card (A ∩ B).card k := by
  have aux (x : α) (h : x ∈ A ∨ x ∈ B) : x ∈ U := h.elim (@ha x) (@hb x)
  have eq : cell U A B k = match k with
    | (true, true) => A ∩ B
    | (true, false) => A \ (A ∩ B)
    | (false, true) => B \ (A ∩ B)
    | (false, false) => U \ (A ∪ B) := by
    ext x
    have hx := aux x
    rcases k with ⟨i,j⟩
    cases i <;> cases j <;> simp [cell, label] <;> tauto
  rw [eq]
  rcases k with ⟨i,j⟩
  cases i <;> cases j
  · rw [card_sdiff_of_subset (union_subset ha hb)]
    simp only [expected]
    have := card_union_add_card_inter A B
    omega
  · exact card_sdiff_of_subset inter_subset_right
  · exact card_sdiff_of_subset inter_subset_left
  · rfl

/-- Both rows are transported by the very same equivalence. -/
theorem relabel [Fintype α] [Fintype β] {C D : Finset β}
    (hm : Fintype.card α = Fintype.card β)
    (ha : A.card = C.card) (hb : B.card = D.card) (hc : (A ∩ B).card = (C ∩ D).card) :
    ∃ e : α ≃ β, ∀ x, label C D (e x) = label A B x := by
  let f (k : Bool × Bool) : {x // label A B x = k} ≃ {y // label C D y = k} :=
    Fintype.equivOfCardEq (by
      rw [Fintype.card_subtype, Fintype.card_subtype]
      change (cell univ A B k).card = (cell univ C D k).card
      rw [card_cell (subset_univ A) (subset_univ B), card_cell (subset_univ C) (subset_univ D),
        card_univ, card_univ, hm, ha, hb, hc])
  exact ⟨Equiv.ofFiberEquiv f, Equiv.ofFiberEquiv_map f⟩

end ResearchMath.Joint
