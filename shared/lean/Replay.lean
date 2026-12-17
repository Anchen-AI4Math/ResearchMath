import Init

/-! Counts for one replay in the column reduction of QUOTAS.md.
    Buckets are zero based. A trace may stop with work still queued. -/
namespace Quota.Replay

abbrev Gaps := Nat → Nat

def space (g : Gaps) : Nat → Nat
  | 0 => 0
  | i+1 => space g i + g i

def write (g : Gaps) (i v : Nat) : Gaps :=
  fun j => if j = i then v else g j

-- The queue excludes fresh input. An event names its highest touched bucket.
-- Comparison choices are unrestricted. Each pop puts q i items at the front
-- after consuming one arrival and leaves q i free slots in its own bucket.
inductive Run (q : Nat → Nat) : Gaps → Nat → List Nat → Gaps → Nat → Prop where
  | stop {g w} : Run q g w [] g w
  | place {g : Gaps} {i w xs f u} (full : ∀ j < i, g j = 0) (room : 0 < g i)
      (tail : Run q (write g i (g i - 1)) w xs f u) :
      Run q g (w+1) (i :: xs) f u
  | waitOrDiscard {g : Gaps} {i w xs f u} (full : ∀ j < i, g j = 0) (top : g i = 0)
      (tail : Run q g w xs f u) : Run q g (w+1) (i :: xs) f u
  | pop {g : Gaps} {i w xs f u} (full : ∀ j < i, g j = 0) (top : g i = 0)
      (tail : Run q (write g i (q i)) (w + q i) xs f u) :
      Run q g (w+1) (i :: xs) f u

theorem space_write (g : Gaps) (i v n : Nat) :
    space (write g i v) n + (if i < n then g i else 0) =
    space g n + (if i < n then v else 0) := by
  induction n with
  | zero => simp [space]
  | succ n ih =>
    rw [space, space]
    by_cases h : i = n
    · subst i
      simp only [Nat.lt_irrefl, ↓reduceIte, Nat.lt_succ_self] at ih ⊢
      have eq : write g n v n = v := ite_eq_left rfl
      omega
    · have e : i < n+1 ↔ i < n := by omega
      have eq : write g i v n = g n := ite_eq_right (Ne.symm h)
      simp only [e]
      omega

theorem inside {g : Gaps} {i n w : Nat} (full : ∀ j < i, g j = 0)
    (fit : w+1 ≤ space g n) : i < n := by
  have empty : ∀ a ≤ i, space g a = 0 := by
    intro a
    induction a with
    | zero => intro; rfl
    | succ a ih =>
      intro h
      rw [space, ih (by omega), full a (by omega)]
  by_cases h : i < n
  · exact h
  · have := empty n (by omega)
    omega

-- For every finite prefix, all events stay inside the protected prefix
-- and free space minus queue length never decreases.
theorem protectedPrefix {q g f : Gaps} {w xs u n}
    (tr : Run q g w xs f u) (fit : w ≤ space g n) :
    (∀ j ∈ xs, j < n) ∧ u + space g n ≤ w + space f n := by
  induction tr with
  | stop => exact ⟨by simp, Nat.le_refl _⟩
  | @place g i w xs f u full room _ ih =>
    have hi := inside full fit
    have cost := space_write g i (g i - 1) n
    simp only [ite_eq_left hi] at cost
    obtain ⟨ok, slack⟩ := ih (by omega)
    exact ⟨by simpa using And.intro hi ok, by omega⟩
  | @waitOrDiscard g i w xs f u full _ _ ih =>
    have hi := inside full fit
    obtain ⟨ok, slack⟩ := ih (by omega)
    exact ⟨by simpa using And.intro hi ok, by omega⟩
  | @pop g i w xs f u full top _ ih =>
    have hi := inside full fit
    have cost := space_write g i (q i) n
    simp only [ite_eq_left hi] at cost
    obtain ⟨ok, slack⟩ := ih (by omega)
    exact ⟨by simpa using And.intro hi ok, by omega⟩

theorem replay {q g f : Gaps} {d xs u}
    (tr : Run q (write g d (q d)) (q d) xs f u) :
    (∀ j ∈ xs, j ≤ d) ∧ u ≤ space f (d+1) := by
  have fit : q d ≤ space (write g d (q d)) (d+1) := by
    rw [space, show write g d (q d) d = q d from ite_eq_left rfl]
    omega
  obtain ⟨ok, slack⟩ := protectedPrefix tr fit
  exact ⟨fun j hj => Nat.le_of_lt_succ (ok j hj), by omega⟩

-- Three new slots pay for three nested arrivals. The last of the two
-- initial arrivals can return to bucket 1 but cannot touch bucket 2.
example : ∃ f, Run (fun i => 3-i) (write (fun _ => 0) 1 2) 2 [0,0,0,0,1] f 0 := by
  refine ⟨_, .pop (by simp) rfl
    (.place (by simp) (by decide)
      (.place (by simp) (by decide)
        (.place (by simp) (by decide)
          (.place ?_ (by decide) .stop))))⟩
  intro j hj
  have : j = 0 := by omega
  subst j
  rfl

-- One initial slot and two external arrivals can reach bucket 1.
example : ∃ f, Run (fun _ => 1) (fun _ => 1) 2 [0,1] f 0 := by
  refine ⟨_, .place (by simp) (by decide) (.place ?_ (by decide) .stop)⟩
  intro j hj
  have : j = 0 := by omega
  subst j
  rfl

-- Rejection at the correct one-item replay budget.
example {f : Gaps} : ¬Run (fun _ => 1) (write (fun _ => 1) 0 1) 1 [0,1] f 0 := by
  intro tr
  have bad := (replay (g := fun _ => 1) (d := 0) tr).1 1 (by simp)
  omega

#print axioms space_write
#print axioms inside
#print axioms protectedPrefix
#print axioms replay

end Quota.Replay
