import Init

/-!
The deterministic short solver. Thresholds are inclusive. Words are
read from newest to oldest. This is a semantic argument about history
classes and estimates, independent of any particular tree implementation.
-/
namespace BandHistory

structure Query where
  row : Nat
  value : Int

abbrev Matrix := Nat → Nat → Int

def Persists (A : Matrix) :=
  ∀ {r s u v : Nat}, r ≤ s → u < v → A r v < A r u → A s v < A s u

def bit (A : Matrix) (x : Nat) (t : Query) : Nat :=
  if A t.row x ≤ t.value then 1 else 0

def wt (A : Matrix) (x : Nat) (ts : List Query) : Nat :=
  (ts.map (bit A x)).sum

theorem weightStep (A : Matrix) (x : Nat) (t : Query) (ts : List Query) :
    wt A x (t::ts) = bit A x t + wt A x ts := by rfl

theorem monotoneSum {A : Matrix} {x y : Nat} {ts : List Query}
    (h : ∀ t ∈ ts, bit A y t ≤ bit A x t) : wt A y ts ≤ wt A x ts := by
  induction ts with
  | nil => exact Nat.le_refl _
  | cons q ts ih =>
    rw [weightStep,weightStep]
    exact Nat.add_le_add (h q (by simp)) (ih (fun t m => h t (by simp [m])))

theorem lostOnce {A : Matrix} {x y : Nat} {ts : List Query}
    (h : wt A x ts < wt A y ts) :
    ∃ t ∈ ts, A t.row y ≤ t.value ∧ t.value < A t.row x := by
  apply Classical.byContradiction
  intro none
  apply Nat.not_le_of_gt h
  apply monotoneSum
  intro t ht
  have nn : ¬ (A t.row y ≤ t.value ∧ t.value < A t.row x) :=
    fun f => none ⟨t,ht,f⟩
  unfold bit
  split <;> split <;> omega

inductive Leads (A : Matrix) (x y : Nat) : List Query → Prop
  | now {q : Query} {ts : List Query} :
      A q.row x ≤ q.value → q.value < A q.row y → Leads A x y (q::ts)
  | past {q : Query} {ts : List Query} :
      bit A x q = bit A y q → Leads A x y ts → Leads A x y (q::ts)

def Earlier (r : Nat) (ts : List Query) := ∀ t ∈ ts, t.row ≤ r

def Chronological : List Query → Prop
  | [] => True
  | t::ts => Earlier t.row ts ∧ Chronological ts

theorem decisive {A : Matrix} (tm : Persists A) {x y k i : Nat}
    (ord : i ≤ k) (lost : A i y < A i x) (won : A k x < A k y) :
    y < x ∧ ∀ r, k ≤ r → A r x < A r y := by
  have lt : y < x := by
    rcases Nat.lt_trichotomy x y with h|h|h
    · have a := tm ord h lost
      omega
    · subst y
      omega
    · exact h
  exact ⟨lt,fun _ later => tm later lt won⟩

/-- The first differing bit in newest-first order determines all future
    comparisons between distinct classes with the same number of hits. -/
theorem classOrder {A : Matrix} (tm : Persists A) {x y r : Nat} {ts : List Query}
    (lead : Leads A x y ts) (same : wt A x ts = wt A y ts)
    (ordered : Chronological ts) (time : Earlier r ts) :
    y < x ∧ A r x < A r y := by
  induction lead with
  | @now q ts hx hy =>
    rw [weightStep,weightStep] at same
    have gap : wt A x ts < wt A y ts := by
      simp only [bit,hx,Int.not_le.mpr hy,ite_true,ite_false] at same
      omega
    obtain ⟨t,member,left,right⟩ := lostOnce gap
    change Earlier q.row ts ∧ Chronological ts at ordered
    have past : t.row ≤ q.row := ordered.1 t member
    have z := decisive tm past (Int.lt_of_le_of_lt left right)
      (Int.lt_of_le_of_lt hx hy)
    exact ⟨z.1,z.2 r (time q (by simp))⟩
  | @past q ts equal _ ih =>
    rw [weightStep,weightStep,equal] at same
    change Earlier q.row ts ∧ Chronological ts at ordered
    exact ih (Nat.add_left_cancel same) ordered.2
      (fun t ht => time t (by simp [ht]))

theorem splitWeight {A : Matrix} {x y : Nat} {q : Query} {ts : List Query}
    (xhit : A q.row x ≤ q.value) (ymiss : q.value < A q.row y)
    (adj : wt A x ts + 1 = wt A y ts) :
    wt A x (q::ts) = wt A y (q::ts) ∧ Leads A x y (q::ts) := by
  refine ⟨?_,.now xhit ymiss⟩
  rw [weightStep,weightStep]
  simp only [bit,xhit,Int.not_le.mpr ymiss,ite_true,ite_false]
  omega

theorem hitPrefix {a b t : Int} (ab : a < b) (hb : b ≤ t) : a ≤ t := by omega

theorem smallCharge {a b t : Nat} (sum : a+b=t) : 2*min a b ≤ t := by omega

/-- Incident inversions count all possible drift, even if the column
    moves in both directions among the intermediate orders. -/
theorem drift {first last both up down r : Nat}
    (u : up + both ≤ first) (d : down + both ≤ last) (rank : r+up = first+down) :
    (first-r)+(r-first) ≤ first+last-2*both := by omega

theorem middle {s j k inv : Nat}
    (left : s/3 ≤ j) (right : j+s/3 < s)
    (close : (j-k)+(k-j) ≤ inv) (good : 12*inv ≤ s) :
    s ≤ 4*(k+1) ∧ s ≤ 4*(s-k) := by omega

theorem survived {s w j kept : Nat}
    (small : 7*s ≤ 8*w) (central : s ≤ 4*j)
    (lost : j ≤ kept + (s-w)) (sub : w ≤ s) : w ≤ 8*kept := by omega

theorem inLevel {a b w u : Nat}
    (pivot : w ≤ 8*u) (central : b ≤ a+w) :
    a+w+b ≤ 16*(a+u) := by omega

theorem amongLevels {s w good : Nat}
    (half : s ≤ 2*w) (weight : w ≤ 16*good) : s ≤ 32*good := by omega

theorem shrink {n j : Nat} (large : 64 < n) (weak : n ≤ 32*(n-j+1))
    (range : j ≤ n) : 64*j ≤ 63*n := by omega

theorem snapshotBound {s segments : Nat}
    (pairs : (segments-1)*(s*s) < 36*(s*s)) : segments ≤ 36 := by
  have h : segments-1 < 36 := Nat.lt_of_mul_lt_mul_right pairs
  omega

#print axioms weightStep
#print axioms monotoneSum
#print axioms lostOnce
#print axioms decisive
#print axioms classOrder
#print axioms splitWeight
#print axioms hitPrefix
#print axioms smallCharge
#print axioms drift
#print axioms middle
#print axioms survived
#print axioms inLevel
#print axioms amongLevels
#print axioms shrink
#print axioms snapshotBound

end BandHistory
