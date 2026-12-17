import Init

/-! Allocation of unmarked columns within a single layer. -/
namespace Allocation
variable {n : Nat} {rank : Nat → Fin n → Nat}

def TM (rank : Nat → Fin n → Nat) : Prop :=
  ∀ i j, i ≤ j → ∀ x y, x < y → rank i y < rank i x → rank j y < rank j x

def Strict (rank : Nat → Fin n → Nat) : Prop :=
  ∀ i x y, rank i x = rank i y → x = y

def Outside (rank : Nat → Fin n → Nat) (r k : Nat) (c : Fin n) : Prop :=
  ∃ ws : List (Fin n), ws.Nodup ∧ k ≤ ws.length ∧ ∀ x ∈ ws, rank r x < rank r c

/-- The boundary's best 2t entries split at their t-th column position. -/
structure Cut (rank : Nat → Fin n → Nat) (t : Nat) where
  row : Nat
  pivot : Fin n
  low : List (Fin n)
  high : List (Fin n)
  dl : low.Nodup
  dh : high.Nodup
  sl : low.length = t
  sh : high.length = t
  lowPos : ∀ x ∈ low, x ≤ pivot
  highPos : ∀ x ∈ high, pivot < x
  best : ∀ c, c ∉ low → c ∉ high → ∀ x ∈ low ++ high, rank row x < rank row c

structure Job (rank : Nat → Fin n → Nat) where
  t : Nat
  left : Option (Cut rank t)
  right : Option (Cut rank t)

def Job.lo (g : Job rank) : Nat := g.left.elim 0 (fun w => w.row + 1)
def Job.stop (g : Job rank) (m : Nat) : Nat := g.right.elim m (fun w => w.row)

def Job.interior (g : Job rank) (c : Fin n) : Prop :=
  (∀ w, g.left = some w → w.pivot < c ∧ c ∉ w.low ∧ c ∉ w.high) ∧
  (∀ w, g.right = some w → c < w.pivot ∧ c ∉ w.low ∧ c ∉ w.high)

/-- A prior job's unmarked interior is safe to skip for a waiting row. -/
theorem skip (tm : TM rank) (strict : Strict rank) (g : Job rank)
    {m r k : Nat} {c : Fin n} (rm : r < m) (small : k ≤ g.t)
    (other : r < g.lo ∨ g.stop m ≤ r) (free : g.interior c) : Outside rank r k c := by
  rcases other with early | late
  · unfold Job.lo at early
    cases h : g.left with
    | none => simp [h] at early
    | some w =>
      simp [h] at early
      obtain ⟨pc, nl, nh⟩ := free.1 w h
      refine ⟨w.low, w.dl, w.sl.symm ▸ small, ?_⟩
      intro x hx
      have xc : x < c := Nat.lt_of_le_of_lt (n := x.val) (m := w.pivot.val) (w.lowPos x hx) pc
      have win := w.best c nl nh x (List.mem_append_left _ hx)
      apply Nat.lt_of_le_of_ne
      · exact Nat.le_of_not_gt (fun bad => Nat.lt_asymm win
          (tm r w.row (by omega) x c xc bad))
      · intro eq
        exact (Nat.ne_of_lt xc) (congrArg Fin.val (strict r x c eq))
  · unfold Job.stop at late
    cases h : g.right with
    | none => simp [h] at late; omega
    | some w =>
      simp [h] at late
      obtain ⟨cp, nl, nh⟩ := free.2 w h
      refine ⟨w.high, w.dh, w.sh.symm ▸ small, ?_⟩
      intro x hx
      exact tm w.row r late c x (Nat.lt_trans (n := c.val) (m := w.pivot.val) cp (w.highPos x hx))
        (w.best c nl nh x (List.mem_append_right _ hx))

/-- Every top-k column stays free until its job in a descending, disjoint schedule. -/
theorem remains (tm : TM rank) (strict : Strict rank) (prior rest : List (Job rank))
    (waiting : Job rank) {m r k : Nat} {c : Fin n}
    (rm : r < m) (member : waiting.lo ≤ r ∧ r < waiting.stop m)
    (quota : k ≤ waiting.t) (needed : ¬ Outside rank r k c)
    (order : (prior ++ waiting :: rest).Pairwise (fun a b => b.t ≤ a.t))
    (disjoint : (prior ++ waiting :: rest).Pairwise
      (fun a b => a.stop m ≤ b.lo ∨ b.stop m ≤ a.lo)) :
    ∀ g ∈ prior, ¬ g.interior c := by
  intro g hg award
  have smaller : waiting.t ≤ g.t :=
    (List.pairwise_append.mp order).2.2 g hg waiting (by simp)
  have apart : g.stop m ≤ waiting.lo ∨ waiting.stop m ≤ g.lo :=
    (List.pairwise_append.mp disjoint).2.2 g hg waiting (by simp)
  exact needed (skip tm strict g rm (Nat.le_trans quota smaller) (by omega) award)

-- Regressions. A missing wall excludes precisely that direction.
example (t r m : Nat) (rm : r < m) :
    ¬ (r < (Job.mk (rank := rank) t none none).lo ∨
      (Job.mk (rank := rank) t none none).stop m ≤ r) := by
  simp [Job.lo, Job.stop, rm]

example {t : Nat} (w : Cut rank t) (m r : Nat) :
    (Job.mk t none (some w)).stop m ≤ r ↔ w.row ≤ r := Iff.rfl

example {t : Nat} (w : Cut rank t) (r : Nat) :
    r < (Job.mk t (some w) none).lo ↔ r ≤ w.row := Nat.lt_succ_iff

-- Three columns suffice to disprove the local certificate when k > t.
private def testRank (i : Nat) (x : Fin 3) : Nat :=
  if i = 0 then x.val else if x.val = 0 then 0 else 3 - x.val

private def wall : Cut testRank 1 where
  row := 1
  pivot := 0
  low := [0]
  high := [2]
  dl := by decide
  dh := by decide
  sl := rfl
  sh := rfl
  lowPos := by simp
  highPos := by simp
  best := by
    intro c l h x hx
    simp at l h hx
    simp [testRank]
    split <;> omega

private def edge : Job testRank := ⟨1, some wall, none⟩

theorem tooLarge : TM testRank ∧ Strict testRank ∧ 0 < edge.lo ∧
    edge.interior 1 ∧ Outside testRank 0 1 1 ∧ ¬ Outside testRank 0 2 1 := by
  have tm : TM testRank := by
    intro i j ij x y xy win
    by_cases z : i = 0
    · simp [testRank, z] at win
      omega
    · have h : j ≠ 0 := by omega
      simpa [testRank, h, z] using win
  have strict : Strict testRank := by
    intro i x y
    by_cases z : i = 0
    · simp [testRank, z, Fin.ext_iff]
    · simp [testRank, z]
      split <;> split <;> omega
  have early : 0 < edge.lo := by decide
  have free : edge.interior 1 := by simp [Job.interior, edge, wall]
  refine ⟨tm, strict, early, free, skip tm strict edge (m := 3) (by decide)
    (by decide) (.inl early) free, ?_⟩
  rintro ⟨_ | ⟨a, _ | ⟨b, xs⟩⟩, nd, size, wins⟩
  · simp at size
  · simp at size
  · have wa := wins a (by simp)
    have wb := wins b (by simp)
    have ab : a ≠ b := (List.nodup_cons.mp nd).1 ∘
      (fun e => List.mem_cons.mpr (.inl e))
    simp [testRank] at wa wb
    omega

#print axioms tooLarge
#print axioms skip
#print axioms remains
end Allocation
