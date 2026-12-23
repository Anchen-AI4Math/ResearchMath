import Init

/-!
Deterministic answer checking for complete matrices. Strict ranks model
comparisons. The trace records which cells were inspected, without ordering
them. The theorems do not extract a trace from a program.
-/
namespace AnswerCheck

abbrev Keys := Nat → Nat → Nat
abbrev Mark := Nat → Prop

def TM (v : Keys) : Prop :=
  ∀ i j a b, i ≤ j → a < b → v i b < v i a → v j b < v j a

def Strict (v : Keys) : Prop := ∀ i a b, v i a = v i b → a = b

def Wins (v : Keys) (g : Mark) (i b : Nat) : Prop :=
  g b ∧ ∀ x, g x → x ≠ b → v i b < v i x

variable {v : Keys} {g : Mark} {i r x b c : Nat}

/-- If a marked column lies to the left of the center it beats every
    column farther left, including unmarked columns. -/
theorem leftWing (tm : TM v) (side : b ≤ c) (far : x < b)
    (inside : g x) (mark : Wins v g i b) (center : Wins v g r c) :
    v r b < v r x := by
  rcases Nat.eq_or_lt_of_le side with eq | bc
  · subst b
    exact center.2 x inside (Nat.ne_of_lt far)
  have ir : i ≤ r := by
    apply Nat.le_of_not_gt
    intro h
    have loss := tm r i b c (by omega) bc (center.2 b mark.1 (Nat.ne_of_lt bc))
    exact Nat.lt_asymm loss (mark.2 c center.1 (Nat.ne_of_gt bc))
  exact tm i r x b ir far (mark.2 x inside (Nat.ne_of_lt far))

theorem rightWing (tm : TM v) (strict : Strict v) (side : c ≤ b) (far : b < x)
    (inside : g x) (mark : Wins v g i b) (center : Wins v g r c) :
    v r b < v r x := by
  rcases Nat.eq_or_lt_of_le side with eq | cb
  · subst b
    exact center.2 x inside (Nat.ne_of_gt far)
  have ri : r ≤ i := by
    apply Nat.le_of_not_gt
    intro h
    have loss := tm i r c b (by omega) cb (mark.2 c center.1 (Nat.ne_of_lt cb))
    exact Nat.lt_asymm loss (center.2 b mark.1 (Nat.ne_of_gt cb))
  have ne : v r b ≠ v r x := fun h => Nat.ne_of_lt far (strict r b x h)
  have no : ¬v r x < v r b := fun h =>
    Nat.lt_asymm (tm r i b x ri far h) (mark.2 x inside (Nat.ne_of_gt far))
  omega

/-- A dominance witness certifies both a missed predicate and a bound
    on the cheapest omitted key. -/
def Covers {α : Type} (key : α → Nat) (good dom seen : α → Prop) : Prop :=
  (∀ x, seen x → dom x) ∧
  ∀ x, dom x → seen x ∨ (¬good x ∧ ∃ y, seen y ∧ ¬good y ∧ key y ≤ key x)

/-- Inside is the portion charged to this sweep. It may be only the
    winner columns. A missed center also covers a retired row. -/
theorem sweep (tm : TM v) (strict : Strict v) (center : Wins v g r c)
    (good part seen : Mark)
    (pref : ∀ a y, v r a ≤ v r y → good y → good a)
    (sub : ∀ a, part a → g a) (valid : ∀ a, seen a → part a)
    (stops : ∀ a, part a → ¬seen a →
      ∃ j y, seen y ∧ ¬good y ∧ Wins v g j y ∧ ((a < y ∧ y ≤ c) ∨ (c ≤ y ∧ y < a))) :
    Covers (v r) good part seen := by
  refine ⟨valid, ?_⟩
  intro a da
  by_cases h : seen a
  · exact Or.inl h
  obtain ⟨j, y, sy, ny, wy, side⟩ := stops a da h
  have lt : v r y < v r a := by
    rcases side with hh | hh
    · exact leftWing tm hh.2 hh.1 (sub a da) wy center
    · exact rightWing tm strict hh.1 hh.2 (sub a da) wy center
  have le := Nat.le_of_lt lt
  exact Or.inr ⟨fun yes => ny (pref y a le yes), y, sy, ny, le⟩

variable {α : Type} {key : α → Nat} {good dom seen : α → Prop}

theorem combine {β : Type} (d s : β → α → Prop)
    (pieces : ∀ z, Covers key good (d z) (s z))
    (allD : ∀ a, dom a ↔ ∃ z, d z a)
    (allS : ∀ a, seen a ↔ ∃ z, s z a) :
    Covers key good dom seen := by
  constructor
  · intro a sa
    obtain ⟨z, h⟩ := (allS a).mp sa
    exact (allD a).mpr ⟨z, (pieces z).1 a h⟩
  intro a da
  obtain ⟨z, h⟩ := (allD a).mp da
  rcases (pieces z).2 a h with ss | ⟨ng, y, sy, ny, le⟩
  · exact Or.inl ((allS a).mpr ⟨z, ss⟩)
  · exact Or.inr ⟨ng, y, (allS y).mpr ⟨z, sy⟩, ny, le⟩

theorem detected (cv : Covers key good dom seen) (a : α) :
    (seen a ∧ good a) ↔ (dom a ∧ good a) := by
  constructor
  · intro h
    exact ⟨cv.1 a h.1, h.2⟩
  · intro h
    exact ⟨(cv.2 a h.1).resolve_right (fun z => z.1 h.2), h.2⟩

theorem leastMiss (cv : Covers key good dom seen) (a : α) :
    (∀ x, seen x → ¬good x → key a < key x) ↔
      (∀ x, dom x → ¬good x → key a < key x) := by
  constructor
  · intro h x dx nx
    rcases cv.2 x dx with sx | ⟨_, y, sy, ny, le⟩
    · exact h x sx nx
    · exact Nat.lt_of_lt_of_le (h y sy ny) le
  · exact fun h x sx => h x (cv.1 x sx)

theorem membership {items found : List α} (noDup : items.Nodup)
    (sub : items ⊆ found) (size : found.length ≤ items.length) :
    ∀ x, x ∈ found → x ∈ items := by
  intro x xf
  apply Classical.byContradiction
  intro hx
  have nd : (x :: items).Nodup := List.nodup_cons.mpr ⟨hx, noDup⟩
  have le := nd.length_le_of_subset (l₂ := found) (by
    intro y hy
    rcases List.mem_cons.mp hy with eq | old
    · exact eq.symm ▸ xf
    · exact sub old)
  simp only [List.length_cons] at le
  omega

/-- After the syntactic stream checks, a length comparison suffices.
    The executable strengthens this to a comparison in every column. -/
theorem accepts_iff (cv : Covers key good dom seen) (items found : List α)
    (unique : found.Nodup) (trace : ∀ a, a ∈ found ↔ seen a ∧ good a) :
    (items.Nodup ∧ (∀ a, a ∈ items → dom a ∧ good a) ∧ found.length ≤ items.length) ↔
    (items.Nodup ∧ ∀ a, a ∈ items ↔ dom a ∧ good a) := by
  have spec (a : α) := (trace a).trans (detected cv a)
  constructor
  · rintro ⟨nd, valid, size⟩
    have sub : items ⊆ found := fun {a} ha => (spec a).mpr (valid a ha)
    exact ⟨nd, fun a => ⟨valid a, fun h => membership nd sub size a ((spec a).mpr h)⟩⟩
  · rintro ⟨nd, correct⟩
    exact ⟨nd, fun a => (correct a).mp, unique.length_le_of_subset
      (fun {a} ha => (correct a).mpr ((spec a).mp ha))⟩

theorem globalCut (cv : Covers key good dom seen) (items : List α)
    (exactRows : ∀ a, a ∈ items ↔ dom a ∧ good a) :
    (∀ a, a ∈ items → ∀ x, seen x → ¬good x → key a < key x) ↔
    (∀ a, a ∈ items → ∀ x, dom x → x ∉ items → key a < key x) := by
  constructor
  · intro h a ha x dx nx
    exact (leastMiss cv a).mp (h a ha) x dx (fun gx => nx ((exactRows x).mpr ⟨dx, gx⟩))
  · intro h a ha x sx nx
    exact h a ha x (cv.1 x sx) (fun hx => nx ((exactRows x).mp hx).2)

theorem firstCharge {t a : Nat} (still : t ≤ a) (light : a ≤ t) : t = a := by omega

theorem remains {t a : Nat} (heavy : ¬a ≤ t) : t+1 ≤ a := by omega

#print axioms leftWing
#print axioms rightWing
#print axioms sweep
#print axioms combine
#print axioms detected
#print axioms leastMiss
#print axioms membership
#print axioms accepts_iff
#print axioms globalCut
#print axioms firstCharge
#print axioms remains
end AnswerCheck
