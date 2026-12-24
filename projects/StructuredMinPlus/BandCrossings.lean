import Init

/-!
A finite charging proof for shallow adjacent swaps. Starting with any
list, adjacent steps move a larger original column number to the left.
No sampling and no geometric realization are used in this argument.
-/
namespace BandCrossings

/-- Number of larger labels before the first occurrence of x. -/
def ahead (x : Nat) : List Nat → Nat
  | [] => 0
  | y :: ys => if x = y then 0 else (if x < y then 1 else 0) + ahead x ys

theorem before {x : Nat} {p : List Nat} (s : List Nat) (hx : x ∉ p) :
    ahead x (p ++ x::s) ≤ p.length := by
  induction p with
  | nil => simp [ahead]
  | cons a p ih =>
    simp only [List.mem_cons, not_or] at hx
    have b := ih hx.2
    simp only [List.cons_append, ahead, hx.1, ite_false, List.length_cons]
    split <;> omega

theorem step {i j : Nat} {p : List Nat} (s : List Nat) (lt : i < j) (ok : i ∉ p) :
    ahead i (p ++ j::i::s) = ahead i (p ++ i::j::s) + 1 := by
  induction p with
  | nil => simp [ahead,Nat.ne_of_lt lt,lt]
  | cons a p ih =>
    simp only [List.mem_cons,not_or] at ok
    simp only [List.cons_append,ahead,ok.1,ite_false,ih ok.2]
    omega

theorem others {i j x : Nat} (p s : List Nat) (lt : i < j) (ne : x ≠ i) :
    ahead x (p ++ j::i::s) = ahead x (p ++ i::j::s) := by
  induction p with
  | nil =>
    by_cases eq : x = j
    · subst x
      simp [ahead,ne,Nat.not_lt_of_ge (Nat.le_of_lt lt)]
    · simp only [List.nil_append,ahead,eq,ne,ite_false]
      omega
  | cons a p ih =>
    simp only [List.cons_append,ahead,ih]

def credit (cols : List Nat) (h : Nat) (s : List Nat) : Nat :=
  (cols.map (fun x => min h (ahead x s))).sum

theorem capacity (cols : List Nat) (h : Nat) (s : List Nat) :
    credit cols h s ≤ cols.length*h := by
  induction cols with
  | nil => simp [credit]
  | cons a cols ih =>
    simp only [credit,List.map_cons,List.sum_cons,List.length_cons,Nat.succ_mul] at ih ⊢
    omega

theorem increased {i j : Nat} (p s cols : List Nat) (h : Nat)
    (lt : i<j) (ok : i ∉ p) :
    credit cols h (p ++ i::j::s) ≤ credit cols h (p ++ j::i::s) := by
  induction cols with
  | nil => exact Nat.le_refl _
  | cons a cols ih =>
    simp only [credit,List.map_cons,List.sum_cons] at ih ⊢
    apply Nat.add_le_add _ ih
    by_cases eq : a = i
    · subst a
      rw [step s lt ok]
      omega
    · rw [others p s lt eq]
      exact Nat.le_refl _

theorem paid {i j : Nat} (p s cols : List Nat) (h : Nat) (lt : i<j)
    (ok : i ∉ p) (mem : i ∈ cols) (low : p.length < h) :
    credit cols h (p ++ i::j::s) + 1 ≤ credit cols h (p ++ j::i::s) := by
  induction cols with
  | nil => simp at mem
  | cons a cols ih =>
    rcases List.mem_cons.mp mem with eq | m
    · subst a
      have delta := step s lt ok
      have b := before (j::s) ok
      have rest := increased p s cols h lt ok
      simp only [credit,List.map_cons,List.sum_cons] at rest ⊢
      omega
    · have rest := ih m
      have one := increased p s [a] h lt ok
      simp only [credit,List.map_cons,List.map_nil,List.sum_cons,List.sum_nil] at one rest ⊢
      omega

/-- The statistic is the number of swaps at one-based positions ≤ h. -/
inductive Wiring (cols : List Nat) (h : Nat) :
    List Nat → List Nat → Nat → Prop
  | start (l : List Nat) : Wiring cols h l l 0
  | swap {l p s : List Nat} {i j k : Nat} :
     Wiring cols h l (p ++ i::j::s) k → i < j → i ∈ cols → i ∉ p →
     Wiring cols h l (p ++ j::i::s) (k + if p.length < h then 1 else 0)

theorem budget {cols l r : List Nat} {h k : Nat} (f : Wiring cols h l r k) :
    credit cols h l + k ≤ credit cols h r := by
  induction f with
  | start => simp
  | @swap p s i j k _ lt mem ok ih =>
    split
    · next low =>
      have q := paid p s cols h lt ok mem low
      omega
    · have q := increased p s cols h lt ok
      omega

/-- In particular, taking cols to be all n original column labels
    proves the nh bound for every such interpolation. -/
theorem shallow {cols l r : List Nat} {h k : Nat} (f : Wiring cols h l r k) :
    k ≤ cols.length*h := by
  have e := budget f
  have c := capacity cols h r
  omega

#print axioms before
#print axioms step
#print axioms others
#print axioms capacity
#print axioms increased
#print axioms paid
#print axioms budget
#print axioms shallow

end BandCrossings
