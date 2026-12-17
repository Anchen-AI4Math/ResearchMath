import Mathlib.Data.Finset.Powerset
import Mathlib.Data.Finset.Prod

/-! Counting light candidates over all samples at one fixed stage. -/
namespace Incidence

variable {C R : Type*} [DecidableEq C]
  {cols : Finset C} {rows : Finset R} {rank : R → C → Nat}
  {light : C → Prop} {b : Nat} {pairs : Finset (Finset C × C)}

/-- The row domain, lightness and ranks are shared by all samples. -/
structure Candidate (cols : Finset C) (rows : Finset R) (rank : R → C → Nat)
    (light : C → Prop) (b : Nat) (p : Finset C × C) : Prop where
  sample : p.1 ⊆ cols
  size : p.1.card = b
  available : p.2 ∈ cols
  fresh : p.2 ∉ p.1
  eligible : light p.2
  win : ∃ r ∈ rows, ∀ y ∈ p.1, light y → rank r p.2 ≤ rank r y

/-- The winning row and the augmented sample determine the removed column
    and hence also determine the original sample. -/
theorem recover {p q : Finset C × C} {r : R}
    (strict : ∀ x ∈ cols, ∀ y ∈ cols, rank r x = rank r y → x = y)
    (hp : Candidate cols rows rank light b p) (hq : Candidate cols rows rank light b q)
    (wp : ∀ y ∈ p.1, light y → rank r p.2 ≤ rank r y)
    (wq : ∀ y ∈ q.1, light y → rank r q.2 ≤ rank r y)
    (same : insert p.2 p.1 = insert q.2 q.1) : p = q := by
  have eq : p.2 = q.2 := by
    by_contra ne
    have pq : p.2 ∈ q.1 := by
      have h : p.2 ∈ insert q.2 q.1 := same ▸ Finset.mem_insert_self _ _
      exact (Finset.mem_insert.mp h).resolve_left ne
    have qp : q.2 ∈ p.1 := by
      have h : q.2 ∈ insert p.2 p.1 := same.symm ▸ Finset.mem_insert_self _ _
      exact (Finset.mem_insert.mp h).resolve_left (Ne.symm ne)
    exact ne (strict _ hp.available _ hq.available
      (Nat.le_antisymm (wp _ qp hq.eligible) (wq _ pq hp.eligible)))
  apply Prod.ext _ eq
  have e := congrArg (fun z : Finset C => z.erase p.2) same
  change (insert p.2 p.1).erase p.2 = (insert q.2 q.1).erase p.2 at e
  rwa [Finset.erase_insert hp.fresh, eq, Finset.erase_insert hq.fresh] at e

/-- Each distinct candidate pair is charged once, even if several rows witness it. -/
theorem count
    (strict : ∀ r ∈ rows, ∀ x ∈ cols, ∀ y ∈ cols, rank r x = rank r y → x = y)
    (valid : ∀ p ∈ pairs, Candidate cols rows rank light b p) :
    pairs.card ≤ cols.card.choose (b + 1) * rows.card := by
  let row (p : ↥pairs) := (valid p.val p.property).win.choose
  have wins (p : ↥pairs) : row p ∈ rows ∧
      ∀ y ∈ p.val.1, light y → rank (row p) p.val.2 ≤ rank (row p) y :=
    (valid p.val p.property).win.choose_spec
  have aug (p : ↥pairs) : insert p.val.2 p.val.1 ∈ cols.powersetCard (b + 1) := by
    have h := valid p.val p.property
    exact Finset.mem_powersetCard.mpr ⟨Finset.insert_subset h.available h.sample,
      by rw [Finset.card_insert_of_notMem h.fresh, h.size]⟩
  let tag : ↥pairs → ↥(cols.powersetCard (b + 1) ×ˢ rows) := fun p =>
    ⟨(insert p.val.2 p.val.1, row p), Finset.mk_mem_product (aug p) (wins p).1⟩
  rw [← Finset.card_powersetCard, ← Finset.card_product]
  apply Finset.card_le_card_of_injective (f := tag)
  intro p q heq
  have same : insert p.val.2 p.val.1 = insert q.val.2 q.val.1 :=
    congrArg (fun t => t.val.1) heq
  have er : row p = row q := congrArg (fun t => t.val.2) heq
  have wq := (wins q).2
  rw [← er] at wq
  exact Subtype.ext (recover (strict _ (wins p).1) (valid _ p.property) (valid _ q.property)
    (wins p).2 wq same)

/-- With a half sample, at most one pair per sample per row on average. -/
theorem halfSample
    (strict : ∀ r ∈ rows, ∀ x ∈ cols, ∀ y ∈ cols, rank r x = rank r y → x = y)
    (valid : ∀ p ∈ pairs, Candidate cols rows rank light (cols.card / 2) p) :
    pairs.card ≤ cols.card.choose (cols.card / 2) * rows.card :=
  (count strict valid).trans (Nat.mul_le_mul_right _ (Nat.choose_le_middle _ _))

/-- Both choices of omitted column qualify if ranks tie, or if only
    the omitted column is declared light separately for each draw. -/
theorem collision :
    let P : Finset (Finset Nat × Nat) := {({0}, 1), ({1}, 0)}
    (∀ p ∈ P, Candidate {0, 1} {()} (fun _ _ => 0) (fun _ => True) 1 p) ∧
    (∀ p ∈ P, Candidate {0, 1} {()} (fun _ c => c) (fun y => y = p.2) 1 p) ∧
    P.card > Nat.choose 2 (1 + 1) * 1 := by
  dsimp only
  refine ⟨?_, ?_, ?_⟩
  · intro p hp
    rcases Finset.mem_insert.mp hp with rfl | h
    · constructor <;> simp
    · obtain rfl := Finset.mem_singleton.mp h
      constructor <;> simp
  · intro p hp
    rcases Finset.mem_insert.mp hp with rfl | h
    · constructor <;> simp
    · obtain rfl := Finset.mem_singleton.mp h
      constructor <;> simp
  · decide

#print axioms recover
#print axioms count
#print axioms halfSample
#print axioms collision
end Incidence
