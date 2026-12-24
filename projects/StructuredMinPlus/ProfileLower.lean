import Init

/-!
Finite certificates for the probe lower bound. The algebra uses scaled
integer coordinates. Rounding, ordering, and list constraints are explicit.
The last statement uses finite equally likely tapes.
-/
namespace ProfileLower

/-- Clear both denominators of the transformed point-line residual.
    The term L*s-t also distinguishes parallel lines. -/
theorem projective (L x y s t : Int) :
    L*(L*s-t)*(L*x+y) + L*L*t*(L+x) - L*y*(L*L+L*s-t) =
    L*L*L*(s*x+t-y) := by
  grind

theorem displacement (L x y : Int) :
    (L*x+y)-x*(L+x) = y-x*x := by grind

theorem slopeSeparation (L u v : Int) :
    L*u*(L*L+v) - L*v*(L*L+u) = L*L*L*(u-v) := by grind

theorem abscissaSeparation (L x y u v : Int) :
    (L*u+v)*(L+x) - (L*x+y)*(L+u) =
      (u-x)*(L+x)*(L+u) + (v-u*u)*(L+x) - (y-x*x)*(L+u) := by grind

theorem translate (c d x y s t : Int) :
    (-2*c+s)*(c+d+x)+(c*c-c*s+t)-(-(c+d)*(c+d)-2*(c+d)*x+y) =
      d*d+2*d*x+d*s+s*x+t-y := by grind

theorem mixed (x y u v a b c d : Int) :
    (c*x+d-y)+(a*u+b-v)-((a*x+b-y)+(c*u+d-v)) = (u-x)*(a-c) := by grind

theorem strictMixed {x y u v a b c d : Int} (coord : x < u) (slope : c < a) :
    (a*x+b-y)+(c*u+d-v) < (c*x+d-y)+(a*u+b-v) := by
  have pos : 0 < (u-x)*(a-c) := Int.mul_pos (by omega) (by omega)
  have e := mixed x y u v a b c d
  omega

/-- Denominator D clears already scaled residuals in one rectangle.
    Each floor approximation loses strictly less than D. -/
theorem margin {a b c d A B C E D : Int}
    (pos : 0 < D) (slack : a+d+16*D ≤ b+c)
    (aa : D*A ≤ a) (dd : D*E ≤ d)
    (bb : b < D*B+D) (cc : c < D*C+D) :
    A+E+14 ≤ B+C := by
  apply Int.le_of_mul_le_mul_left _ pos
  simp only [Int.mul_add, Int.mul_comm D 14]
  omega

theorem integrality {x den L : Int} (l : 0 < L) (d : 0 < den)
    (small : den ≤ 4*L) (h : 0 < x) :
    4*den < 256*L*x := by
  have q := Int.mul_le_mul_of_nonneg_left (show 1 ≤ x by omega)
    (show 0 ≤ 256*L by omega)
  simp only [Int.mul_one] at q
  omega

theorem perturb {a b c d A B C E D : Int}
    (pos : 0 < D) (slack : a+d+14 ≤ b+c)
    (aa : A ≤ D*a+2*D) (dd : E ≤ D*d+2*D) (bb : D*b ≤ B) (cc : D*c ≤ C) :
    A+E < B+C := by
  have m := Int.mul_le_mul_of_nonneg_left slack (Int.le_of_lt pos)
  simp only [Int.mul_add, Int.mul_comm D 14] at m
  omega

theorem mongeTM {a b c d : Int} (strict : a+d < b+c) (won : b < a) : d < c := by
  omega

theorem offsets {a b c d : Int} (row col row' col' : Int) (strict : a+d < b+c) :
    (a+row+col)+(d+row'+col') < (b+row+col')+(c+row'+col) := by omega

variable {α β : Type}

/-- A fixed first part with a known maximum and all other keys above it. -/
def Cut (A : α → Int) (s t : List α) (x : Int) :=
  (∃ i ∈ s, A i = x) ∧ (∀ i ∈ s, A i ≤ x) ∧ (∀ i ∈ t, x < A i)

theorem atRank {A : α → Int} {s t : List α} {x : Int} (cut : Cut A s t x) :
    (s ++ t).countP (fun i => decide (A i < x)) < s.length ∧
    (s ++ t).countP (fun i => decide (A i ≤ x)) = s.length := by
  obtain ⟨⟨i,hi,eq⟩,a,b⟩ := cut
  have eqs : s.countP (fun j => decide (A j ≤ x)) = s.length :=
    List.countP_eq_length.mpr (fun j hj => decide_eq_true (a j hj))
  have eqt : t.countP (fun j => decide (A j ≤ x)) = 0 := by
    apply List.countP_eq_zero.mpr
    intro j hj
    simp [Int.not_le.mpr (b j hj)]
  have nt : t.countP (fun j => decide (A j < x)) = 0 := by
    apply List.countP_eq_zero.mpr
    intro j hj
    simp [Int.not_lt.mpr (Int.le_of_lt (b j hj))]
  have lt : s.countP (fun j => decide (A j < x)) < s.length := by
    have h := List.countP_le_length (l := s) (p := fun j => decide (A j < x))
    apply Nat.lt_of_le_of_ne h
    intro all
    have a := List.countP_eq_length.mp all i hi
    simp [eq] at a
  simp [List.countP_append, eqs, eqt, nt, lt]

/-- Raising any single marked integer by D keeps the selected set and
    makes that cell the new maximum, even if it was the old maximum. -/
theorem raiseCell [DecidableEq α] {A : α → Int} {s t : List α} {i : α}
    {x D : Int} (cut : Cut A s t x) (mark : i ∈ s)
    (gt : x < A i+D) (gap : ∀ j ∈ t, A i+D < A j) :
    Cut (fun j => if j=i then A j+D else A j) s t (A i+D) ∧ x ≠ A i+D := by
  refine ⟨⟨⟨i,mark,by simp⟩,?_,?_⟩,Int.ne_of_lt gt⟩
  · intro j hj
    by_cases eq : j = i
    · simp [eq]
    · simpa [eq] using Int.le_trans (cut.2.1 j hj) (Int.le_of_lt gt)
  · intro j hj
    have h := gap j hj
    have n := cut.2.2 j hj
    have u := cut.2.1 i mark
    have ne : j ≠ i := by
      intro e
      rw [e] at n
      omega
    simpa [ne] using h

def total (s : List α) (f : α → Nat) := (s.map f).sum

theorem mono {s : List α} {f g : α → Nat} (le : ∀ i ∈ s, f i ≤ g i) :
    total s f ≤ total s g := by
  induction s with
  | nil => exact Nat.le_refl _
  | cons i s ih =>
    simp only [total,List.map_cons,List.sum_cons]
    exact Nat.add_le_add (le i (by simp)) (ih (fun j hj => le j (by simp [hj])))

theorem add (s : List α) (f g : α → Nat) :
    total s (fun i => f i + g i) = total s f + total s g := by
  induction s with
  | nil => rfl
  | cons i s ih =>
    simp only [total, List.map_cons, List.sum_cons] at ih ⊢
    omega

theorem constant (s : List α) (q : Nat) :
    total s (fun _ => q) = s.length*q := by
  induction s with
  | nil => simp [total]
  | cons i s ih =>
    simp only [total,List.map_cons,List.sum_cons,List.length_cons,Nat.succ_mul] at ih ⊢
    omega

theorem swap (s : List α) (t : List β) (f : α → β → Nat) :
    total s (fun i => total t (f i)) = total t (fun j => total s (fun i => f i j)) := by
  induction s with
  | nil =>
    have h := constant t 0
    simpa [total] using h.symm
  | cons i s ih =>
    change total t (f i) + total s (fun u => total t (f u)) =
      total t (fun j => f i j + total s (fun u => f u j))
    rw [ih,add]

/-- For a fixed tape, if two correct answers must differ, either the
    run touches the changed set or at least one answer is wrong. -/
theorem coupled {γ : Type} [DecidableEq γ] (x y base alt : γ)
    (diff : x ≠ y) (probe : Bool) (same : probe = false → base = alt) :
    1 ≤ probe.toNat + (if base = x then 0 else 1) + (if alt = y then 0 else 1) := by
  cases probe with
  | true =>
    simp only [Bool.toNat_true]
    omega
  | false =>
    have e := same rfl
    subst alt
    simp only [Bool.toNat_false]
    split <;> split <;> first | omega | grind

/-- Finite randomized probe bound. For each alternative i the indicator
    hit i w records whether the baseline run on tape w touches its changed
    set. The charge hypothesis follows from disjointness of those sets. -/
theorem access {γ : Type} [DecidableEq γ] (s : List α) (t : List β)
    (x : γ) (y : α → γ) (base : β → γ) (alt : α → β → γ)
    (hit : α → β → Bool) (cost : β → Nat) (errors : Nat)
    (diff : ∀ i ∈ s, x ≠ y i)
    (same : ∀ i ∈ s, ∀ w ∈ t, hit i w = false → base w = alt i w)
    (err : total t (fun w => if base w = x then 0 else 1) ≤ errors)
    (errs : ∀ i ∈ s, total t (fun w => if alt i w = y i then 0 else 1) ≤ errors)
    (charge : ∀ w ∈ t, total s (fun i => (hit i w).toNat) ≤ cost w) :
    s.length*(t.length - 2*errors) ≤ total t cost := by
  have le (i : α) (hi : i ∈ s) :
      t.length - 2*errors ≤ total t (fun w => (hit i w).toNat) := by
    have a := mono (s := t) (fun w hw =>
      coupled x (y i) (base w) (alt i w) (diff i hi) (hit i w) (same i hi w hw))
    rw [constant, Nat.mul_one,add,add] at a
    have b := errs i hi
    omega
  have h := mono le
  rw [constant, swap s t (fun i w => (hit i w).toNat)] at h
  exact Nat.le_trans h (mono charge)

/-- One reserved incidence v. The baseline prefix is i :: rest and
    the remaining positions are v :: tail. After the change their
    roles are exchanged while the lengths of the two lists stay fixed. -/
theorem exchange [DecidableEq α] {A : α → Int} {i v : α}
    {rest tail : List α} {x D : Int}
    (cut : Cut A (i :: rest) (v :: tail) x)
    (once : i ∉ rest) (first : ∀ j ∈ tail, A v < A j)
    (cross : A v < A i + D) :
    Cut (fun j => if j=i then A j+D else A j) (v :: rest) (i :: tail) (A v) ∧
      x ≠ A v := by
  have a := cut.2.1 i (by simp)
  have b := cut.2.2 v (by simp)
  have ne : v ≠ i := by
    intro eq
    rw [eq] at b
    omega
  refine ⟨⟨⟨v, by simp, by simp [ne]⟩,?_,?_⟩,Int.ne_of_lt b⟩
  · intro j hj
    rcases List.mem_cons.mp hj with eq | h
    · simp [eq,ne]
    · have z : j ≠ i := by
        intro e
        exact once (e ▸ h)
      have le := cut.2.1 j (List.mem_cons.mpr (Or.inr h))
      simpa [z] using Int.le_trans le (Int.le_of_lt b)
  · intro j hj
    rcases List.mem_cons.mp hj with eq | h
    · simpa [eq] using cross
    · have t := first j h
      have z : j ≠ i := by
        intro e
        rw [e] at t
        omega
      simpa [z] using t

theorem countChange {i v : α} {rest : List α} {row : α → Nat}
    (diff : row i ≠ row v) :
    (i :: rest).countP (fun j => decide (row j = row i)) =
      (v :: rest).countP (fun j => decide (row j = row i)) + 1 := by
  simp [Ne.symm diff]

theorem splitDepth {d b n : Nat}
    (shallow : d ≤ b ∨ d+b ≥ n) :
    min d (n-d) ≤ b+1 ∧ min (d-1) (n-(d-1)) ≤ b+1 := by
  omega

#print axioms exchange
#print axioms countChange
#print axioms splitDepth
#print axioms projective
#print axioms displacement
#print axioms slopeSeparation
#print axioms abscissaSeparation
#print axioms translate
#print axioms mixed
#print axioms strictMixed
#print axioms margin
#print axioms integrality
#print axioms perturb
#print axioms mongeTM
#print axioms offsets
#print axioms atRank
#print axioms raiseCell
#print axioms mono
#print axioms add
#print axioms constant
#print axioms swap
#print axioms coupled
#print axioms access

end ProfileLower
