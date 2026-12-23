import Init

/-!
Deterministic implications used in the journal manuscript. These
statements concern the mathematical orders and counts. They do not
model execution times, distributions, the SMAWK implementation or Python.
-/
namespace ReportCore

abbrev Order := Nat → Nat → Nat
abbrev Mask := Nat → Prop

def Strict (v : Order) : Prop :=
  ∀ i a b, v i a = v i b → a = b

def TM (v : Order) : Prop :=
  ∀ i j a b, i ≤ j → a < b → v i b < v i a → v j b < v j a

def Winner (v : Order) (g : Mask) (i w : Nat) : Prop :=
  g w ∧ ∀ a, g a → v i w ≤ v i a

def Prefix (v : Order) (hit : Nat → Nat → Prop) : Prop :=
  ∀ r a b, v r a ≤ v r b → hit r b → hit r a

variable {v : Order} {g : Mask} {hit : Nat → Nat → Prop}

theorem persistentLeft (strict : Strict v) (tm : TM v) {i j a b : Nat}
    (ij : i ≤ j) (ab : a < b) (later : v j a < v j b) : v i a < v i b := by
  have ne : v i a ≠ v i b := fun eq => Nat.ne_of_lt ab (strict i a b eq)
  have no : ¬v i b < v i a := fun bad => Nat.lt_asymm later (tm i j a b ij ab bad)
  omega

theorem orderedWinners (strict : Strict v) (tm : TM v) {i j a b : Nat}
    (ij : i ≤ j) (wa : Winner v g i a) (wb : Winner v g j b) : a ≤ b := by
  apply Nat.le_of_not_gt
  intro ba
  have earlier := wa.2 b wb.1
  have ne : v i b ≠ v i a := fun eq => Nat.ne_of_lt ba (strict i b a eq)
  have later := tm i j b a ij ba (by omega)
  exact Nat.not_lt_of_ge (wb.2 a wa.1) later

/-- On the winner list, keys strictly decrease to the row winner. -/
theorem descending (strict : Strict v) (tm : TM v) {i r a b w : Nat}
    (ab : a < b) (bw : b ≤ w) (aIn : g a) (wi : Winner v g i b)
    (wr : Winner v g r w) : v r b < v r a := by
  have ne : v r b ≠ v r a := fun eq => Nat.ne_of_gt ab (strict r b a eq)
  by_cases ir : i ≤ r
  · have h := wi.2 a aIn
    have d : v i b ≠ v i a := fun eq => Nat.ne_of_gt ab (strict i b a eq)
    exact tm i r a b ir ab (by omega)
  · have wb := orderedWinners strict tm (Nat.le_of_not_ge ir) wr wi
    have eq : w = b := by omega
    have h := wr.2 a aIn
    rw [eq] at h
    omega

/-- On the other side of the winner list keys strictly increase. -/
theorem ascending (strict : Strict v) (tm : TM v) {i r a b w : Nat}
    (ab : a < b) (wa : w ≤ a) (bIn : g b) (wi : Winner v g i a)
    (wr : Winner v g r w) : v r a < v r b := by
  have ne : v r a ≠ v r b := fun eq => Nat.ne_of_lt ab (strict r a b eq)
  by_cases ri : r ≤ i
  · have h := wi.2 b bIn
    have d : v i a ≠ v i b := fun eq => Nat.ne_of_lt ab (strict i a b eq)
    exact persistentLeft strict tm ri ab (by omega)
  · have aw := orderedWinners strict tm (Nat.le_of_not_ge ri) wi wr
    have eq : w = a := by omega
    have h := wr.2 b bIn
    rw [eq] at h
    omega

theorem leftCover (strict : Strict v) (tm : TM v) (pref : Prefix v hit)
    {i r a x : Nat} (ri : r ≤ i) (ax : a < x) (loss : v i a < v i x)
    (yes : hit r x) : hit r a :=
  pref r a x (Nat.le_of_lt (persistentLeft strict tm ri ax loss)) yes

theorem rightCover (tm : TM v) (pref : Prefix v hit)
    {j r x b : Nat} (jr : j ≤ r) (xb : x < b) (loss : v j b < v j x)
    (yes : hit r x) : hit r b :=
  pref r b x (Nat.le_of_lt (tm j r x b jr xb loss)) yes

/-- With two sides, the portions to scan are disjoint even if the active
    rows have gaps. leftCover and rightCover also work for one-sided cuts. -/
theorem boundary (strict : Strict v) (tm : TM v) (pref : Prefix v hit)
    {i j r a x b : Nat} (ij : i < j) (active : r ≤ i ∨ j ≤ r)
    (ax : a < x) (xb : x < b) (lossA : v i a < v i x) (lossB : v j b < v j x)
    (yes : hit r x) : (r ≤ i ∧ hit r a ∧ ¬j ≤ r) ∨ (j ≤ r ∧ hit r b ∧ ¬r ≤ i) := by
  rcases active with h | h
  · exact Or.inl ⟨h, leftCover strict tm pref h ax lossA yes, by omega⟩
  · exact Or.inr ⟨h, rightCover tm pref h xb lossB yes, by omega⟩

/-- A winning test against the compressed minimum also beats every
    sampled column light on a larger, fixed row set. -/
theorem survive (light : Mask) (incl : ∀ y, light y → g y)
    {i w x : Nat} (win : Winner v g i w) (beat : v i x < v i w) :
    ∀ y, light y → v i x < v i y := by
  intro y hy
  exact Nat.lt_of_lt_of_le beat (win.2 y (incl y hy))

theorem compress {smaller larger : Mask} {i w : Nat}
    (win : Winner v larger i w) (retain : smaller w)
    (incl : ∀ y, smaller y → larger y) : Winner v smaller i w :=
  ⟨retain, fun y hy => win.2 y (incl y hy)⟩

#print axioms persistentLeft
#print axioms orderedWinners
#print axioms descending
#print axioms ascending
#print axioms leftCover
#print axioms rightCover
#print axioms boundary
#print axioms survive
#print axioms compress
end ReportCore

namespace ReportCore

/-- Prefix counts are measured in eighths of a hit. No rounding or
    division is needed, even when the bin width is below one hit. -/
theorem cover {left right firstEnd lastEnd q : Nat}
    (near : right < left + q)
    (short : left + 8*q ≤ firstEnd)
    (long : lastEnd < right + 16*q) :
    right + 7*q ≤ firstEnd ∧ lastEnd ≤ left + 17*q := by
  omega

/-- Cut at the first row reaching a multiple of 2n. Adjacent overshoots
    are in [0,n]. The same bounds cover the two ends. -/
theorem segment {n earlier later width : Nat} (low : earlier ≤ n) (high : later ≤ n)
    (gap : earlier + width = 2*n + later) :
    n ≤ width ∧ width ≤ 3*n := by
  omega

/-- If a later call shares the common intersection, the earlier call's
    completed sample is small there, or its enclosing sample did not fit.
    The assumptions state the exact inclusions between sample counts,
    the retained histogram on the intersection, and the child sum. -/
theorem earlier {n sampleI sampleJ sampleR recordedI recordedChild : Nat}
    (enclosed : sampleJ ≤ sampleR)
    (nestedFirst : sampleJ ≤ 32*n → sampleI ≤ recordedI)
    (keepsI : recordedI ≤ recordedChild)
    (cut : recordedChild ≤ 3*n) :
    sampleI ≤ 3*n ∨ 32*n < sampleR := by
  omega

/-- Two disjoint children cannot both provide too few parent keys.
    The bound counts the distinct columns in the first h-1 positions. -/
theorem pivot {h s t : Nat} (hs : (h+1)/2 ≤ s) (ht : (h+1)/2 ≤ t) :
    h ≤ s+t := by
  omega

/-- The rank in any retained interval must subtract the number below
    its lower endpoint in the original candidate stream. -/
theorem inside {k before count : Nat} :
    (before < k ∧ k ≤ before+count) ↔ (1 ≤ k-before ∧ k-before ≤ count) := by
  omega

/-- The two shrinkage tests force a block of length at most 36S.
    Inputs a,b,c are squared lengths, upper is S squared. -/
theorem twoCuts {n a b c upper : Nat}
    (first : n*b ≤ 36*a) (second : n*c ≤ 36*b)
    (start : a ≤ n*(n*upper)) (nz : 0 < n) :
    c ≤ 1296*upper := by
  have h := Nat.mul_le_mul_left n second
  rw [Nat.mul_left_comm n 36 b] at h
  have hc : n*(n*c) ≤ 1296*(n*(n*upper)) := by omega
  rw [Nat.mul_left_comm 1296 n, Nat.mul_left_comm 1296 n] at hc
  exact Nat.le_of_mul_le_mul_left (Nat.le_of_mul_le_mul_left hc nz) nz

#print axioms cover
#print axioms segment
#print axioms earlier
#print axioms pivot
#print axioms inside
#print axioms twoCuts
end ReportCore
