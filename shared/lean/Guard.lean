import Init

/-! Ordered sample minima and the two checks needed for an unsampled column. -/
namespace Guard

variable {m n : Nat} {rank : Fin m → Fin n → Nat}
  {sample : Fin n → Prop} {w : Fin m → Fin n} {x : Fin n} {b : Nat}

/-- Each row has distinct ranks after the prescribed tie break. -/
structure Table (rank : Fin m → Fin n → Nat) : Prop where
  strict : ∀ r c d, rank r c = rank r d → c = d
  tm : ∀ i j, i ≤ j → ∀ c d, c < d → rank i d < rank i c → rank j d < rank j c

structure Winners (rank : Fin m → Fin n → Nat) (sample : Fin n → Prop)
    (w : Fin m → Fin n) : Prop where
  member : ∀ r, sample (w r)
  best : ∀ r c, sample c → rank r (w r) ≤ rank r c

def Split (w : Fin m → Fin n) (x : Fin n) (b : Nat) : Prop :=
  b ≤ m ∧ ∀ r, w r < x ↔ r.val < b

/-- Empty sides introduce no comparison. -/
def Checks (rank : Fin m → Fin n → Nat) (w : Fin m → Fin n) (x : Fin n)
    (b : Nat) : Prop :=
  ∀ i, i.val + 1 = b ∨ i.val = b → rank i (w i) < rank i x

theorem monotone (a : Table rank) (s : Winners rank sample w) :
    ∀ i j, i ≤ j → w i ≤ w j := by
  intro i j ij
  by_cases h : w i ≤ w j
  · exact h
  have p := s.best i (w j) (s.member j)
  have e : rank i (w i) ≠ rank i (w j) := fun e => h (by rw [a.strict i _ _ e]; exact Fin.le_refl _)
  have q := a.tm i j ij (w j) (w i) (by omega) (by omega)
  have := s.best j (w i) (s.member i)
  omega

/-- The rows with smaller winning column form an initial segment. -/
theorem splitExists (a : Table rank) (s : Winners rank sample w) (x : Fin n) :
    ∃ b, Split w x b := by
  suffices aux : ∀ t : Nat, t ≤ m → ∃ b ≤ t, ∀ r : Fin m, r.val < t →
      (w r < x ↔ r.val < b) by
    obtain ⟨b, bm, good⟩ := aux m (Nat.le_refl m)
    exact ⟨b, bm, fun r => good r r.isLt⟩
  intro t
  induction t with
  | zero => exact fun _ => ⟨0, Nat.le_refl 0, fun r h => by omega⟩
  | succ t ih =>
    intro tm
    let i : Fin m := ⟨t, by omega⟩
    have iv : i.val = t := rfl
    by_cases ok : w i < x
    · refine ⟨t+1, Nat.le_refl _, ?_⟩
      intro r hr
      have := monotone a s r i (by omega)
      omega
    · obtain ⟨b, bt, good⟩ := ih (by omega)
      refine ⟨b, by omega, ?_⟩
      intro r hr
      by_cases ri : r = i
      · subst r
        omega
      · exact good r (by omega)

/-- On the left, a hit implies a hit at the last left winner. On the
    right, use the first right winner. The same guard beats x at r. -/
theorem cover (a : Table rank) (s : Winners rank sample w) (fresh : ¬ sample x)
    (cut : Split w x b) (tests : Checks rank w x b) (r : Fin m) (limit : Nat) :
    ∃ i : Fin m,
      ((r.val < b ∧ i.val + 1 = b) ∨ (b ≤ r.val ∧ i.val = b)) ∧
      rank r (w i) < rank r x ∧
      (rank r x ≤ limit → rank r (w i) ≤ limit) := by
  have bm := cut.1
  by_cases left : r.val < b
  · let i : Fin m := ⟨b-1, by omega⟩
    have last : i.val + 1 = b := by change b - 1 + 1 = b; omega
    have pos := (cut.2 i).mpr (by omega)
    have test := tests i (.inl last)
    have ne : rank r (w i) ≠ rank r x := fun e => (Fin.ne_of_lt pos) (a.strict r _ _ e)
    have no : ¬ rank r x < rank r (w i) := fun bad =>
      Nat.lt_asymm test (a.tm r i (by omega) (w i) x pos bad)
    exact ⟨i, .inl ⟨left, last⟩, by omega, by omega⟩
  · let i : Fin m := ⟨b, by omega⟩
    have first : i.val = b := rfl
    have ne : w i ≠ x := fun e => fresh (e ▸ s.member i)
    have h := cut.2 i
    have win := a.tm i r (by omega) x (w i) (by omega) (tests i (.inr first))
    exact ⟨i, .inr ⟨by omega, first⟩, win, by omega⟩

/-- The unsampled column fails to win anywhere exactly when all checks pass. -/
theorem checksIff (a : Table rank) (s : Winners rank sample w) (fresh : ¬ sample x)
    (cut : Split w x b) :
    Checks rank w x b ↔ ∀ r, rank r (w r) < rank r x := by
  constructor
  · intro tests r
    obtain ⟨i, _, win, _⟩ := cover a s fresh cut tests r 0
    exact Nat.lt_of_le_of_lt (s.best r (w i) (s.member i)) win
  · exact fun wins i _ => wins i

private def testWinner (r : Fin 2) : Fin 3 := if r = 0 then 0 else 2
private def testSample (c : Fin 3) : Prop := c = 0 ∨ c = 2

private def missRight (r : Fin 2) (c : Fin 3) : Nat :=
  if r = 0 then c.val else if c = 0 then 2 else c.val - 1

private def missLeft (r : Fin 2) (c : Fin 3) : Nat :=
  if r = 1 then 2 - c.val else if c = 2 then 2 else 1 - c.val

/-- Neither check alone is enough, even on two rows and three columns. -/
theorem needBoth :
    ¬ testSample 1 ∧ Split testWinner 1 1 ∧
    Table missRight ∧ Winners missRight testSample testWinner ∧
    missRight 0 (testWinner 0) < missRight 0 1 ∧
    missRight 1 1 < missRight 1 (testWinner 1) ∧
    Table missLeft ∧ Winners missLeft testSample testWinner ∧
    missLeft 0 1 < missLeft 0 (testWinner 0) ∧
    missLeft 1 (testWinner 1) < missLeft 1 1 := by
  unfold Split testSample
  refine ⟨?_, ?_, ⟨?_, ?_⟩, ⟨?_, ?_⟩, ?_, ?_, ⟨?_, ?_⟩, ⟨?_, ?_⟩, ?_, ?_⟩ <;> decide

#print axioms monotone
#print axioms splitExists
#print axioms cover
#print axioms checksIff
#print axioms needBoth
end Guard
