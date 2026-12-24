import Init

/-!
Selected arguments about compressed matrix answers. Natural numbers denote
ranks in the comparisons. Each entry of a list of keys represents a cell.
The rank definition checks membership and both strict and inclusive counts.
The two input partitions are assumed to be exact. The executable search,
including its random-bit generator, is outside this file.
-/
namespace MinorityCore

/-- Reversing both the column order and each row preference preserves
    the one-direction comparison promise. -/
theorem reverseOrder {n : Nat} (better : Nat → Nat → Nat → Prop)
    (tm : ∀ i j a b, i ≤ j → a < b → b < n →
        better i b a → better j b a)
    (i j a b : Nat) (ij : i ≤ j) (ab : a < b) (bn : b < n)
    (rev : better i (n-1-a) (n-1-b)) :
    better j (n-1-a) (n-1-b) :=
  tm i j _ _ ij (by omega) (by omega) rev

/-- The same bound applies to a lost column covered by two guards, or
    to visits to an unmarked column from its two nearest marks. -/
theorem twoSides {α : Type} {part left right : List α} {t : Nat}
    (unique : part.Nodup) (covered : ∀ i ∈ part, i ∈ left ∨ i ∈ right)
    (l : left.length ≤ t) (r : right.length ≤ t) : part.length ≤ 2*t := by
  have h : part ⊆ left ++ right :=
    fun {i} hi => List.mem_append.mpr (covered i hi)
  have le := unique.length_le_of_subset h
  rw [List.length_append] at le
  omega

def LTn (x : Nat) (s : List Nat) := s.countP (fun y => decide (y < x))
def LEn (x : Nat) (s : List Nat) := s.countP (fun y => decide (y ≤ x))
def Rank (s : List Nat) (x k : Nat) :=
  x ∈ s ∧ LTn x s + 1 = k ∧ LEn x s = k
def Before (s t : List Nat) := ∀ y ∈ s, ∀ z ∈ t, y < z

variable {a a' b b' : List Nat} {q x : Nat}

/-- a is the bottom slice of one side. a' contains all higher keys there. -/
theorem above (ha : Before a a') (len : a' = [] ∨ a.length = q)
    (atQ : Rank (a ++ b) x q) : ∀ y ∈ a', x < y := by
  intro y hy
  rcases len with h | h
  · simp [h] at hy
  apply Nat.lt_of_not_ge
  intro yx
  have all : LTn x a = a.length :=
    List.countP_eq_length.mpr fun z hz => decide_eq_true (Nat.lt_of_lt_of_le (ha z hz y hy) yx)
  have s := atQ.2.1
  unfold LTn at s all
  rw [List.countP_append, all] at s
  omega

/-- b is the top slice of the predicted full rows. b' is below the
    answer at the first crossing or on exhaustion of either side. -/
theorem below (hb : Before b' b) (len : a.length ≤ q)
    (stop : b' = [] ∨ a.length < q ∨ ∃ v ∈ b, ∃ u ∈ a, v < u)
    (atQ : Rank (a ++ b) x q) : ∀ y ∈ b', y < x := by
  intro y hy
  apply Nat.lt_of_not_ge
  intro xy
  have none : LEn x b = 0 := by
    apply List.countP_eq_zero.mpr
    intro z hz h
    have zx : z ≤ x := of_decide_eq_true h
    have yz := hb y hy z hz
    omega
  have s := atQ.2.2
  have lim : LEn x a ≤ a.length := List.countP_le_length
  unfold LEn at s none lim
  rw [List.countP_append, none, Nat.add_zero] at s
  rcases stop with h | h | ⟨v, hv, u, hu, vu⟩
  · simp [h] at hy
  · omega
  have eq : LEn x a = a.length := by unfold LEn; omega
  have ux : u ≤ x := of_decide_eq_true (List.countP_eq_length.mp eq u hu)
  have yv := hb y hy v hv
  omega

/-- Recover the rank among all cells, without assuming any ordering
    inside the two chosen slices. -/
theorem liftRank (ha : Before a a') (hb : Before b' b)
    (len : a.length ≤ q) (enough : a' = [] ∨ a.length = q)
    (stop : b' = [] ∨ a.length < q ∨ ∃ v ∈ b, ∃ u ∈ a, v < u)
    (atQ : Rank (a ++ b) x q) :
    Rank ((a ++ b) ++ (b' ++ a')) x (q+b'.length) := by
  have lo := below hb len stop atQ
  have hi := above ha enough atQ
  have lt : LTn x b' = b'.length :=
    List.countP_eq_length.mpr fun y hy => decide_eq_true (lo y hy)
  have le : LEn x b' = b'.length :=
    List.countP_eq_length.mpr fun y hy => decide_eq_true (Nat.le_of_lt (lo y hy))
  have noLt : LTn x a' = 0 :=
    List.countP_eq_zero.mpr fun y hy h => Nat.lt_asymm (hi y hy) (of_decide_eq_true h)
  have noLe : LEn x a' = 0 :=
    List.countP_eq_zero.mpr fun y hy h => Nat.not_le_of_lt (hi y hy) (of_decide_eq_true h)
  rcases atQ with ⟨mem,s,t⟩
  refine ⟨List.mem_append.mpr (Or.inl mem), ?_, ?_⟩
  · unfold LTn at *
    simp only [List.countP_append] at *
    omega
  · unfold LEn at *
    simp only [List.countP_append] at *
    omega

/-- If no crossing occurred, all t keys in the top slice must be
    excluded. Thus the failed scale costs at most the true deletions. -/
theorem failedScale (hb : Before b' b) (notYet : Before a b)
    (enough : a.length = q)
    (atK : Rank ((a ++ b) ++ (b' ++ a')) x (q+b'.length)) :
    ∀ v ∈ b, x < v := by
  intro v hv
  apply Nat.lt_of_not_ge
  intro vx
  have al : LTn x a = a.length :=
    List.countP_eq_length.mpr fun z hz =>
      decide_eq_true (Nat.lt_of_lt_of_le (notYet z hz v hv) vx)
  have bl : LTn x b' = b'.length :=
    List.countP_eq_length.mpr fun z hz =>
      decide_eq_true (Nat.lt_of_lt_of_le (hb z hz v hv) vx)
  have h := atK.2.1
  unfold LTn at *
  simp only [List.countP_append] at *
  omega

theorem adjustedRank {k l t r : Nat} (given : k = l+r)
    (slice : t ≤ l) : r+t+(l-t) = k := by omega

variable {ι : Type}

def total (rows : List ι) (f : ι → Nat) : Nat :=
  match rows with
  | [] => 0
  | i::rest => f i + total rest f

theorem mono (rows : List ι) {f g : ι → Nat} (le : ∀ i ∈ rows, f i ≤ g i) :
    total rows f ≤ total rows g := by
  induction rows with
  | nil => exact Nat.le_refl 0
  | cons i rest ih =>
    rw [total,total]
    exact Nat.add_le_add (le i (by simp)) (ih (fun j hj => le j (by simp [hj])))

theorem complement (rows : List ι) (n : Nat) (d : ι → Nat) (valid : ∀ i ∈ rows, d i ≤ n) :
    total rows d + total rows (fun i => n-d i) = rows.length*n := by
  induction rows with
  | nil => simp [total]
  | cons i rest ih =>
    have h := ih (fun j hj => valid j (by simp [hj]))
    have z := valid i (by simp)
    rw [total,total,List.length_cons,Nat.add_mul,Nat.one_mul]
    omega

def error (n : Nat) (d pivot : ι → Nat) (x : Nat) (i : ι) :=
  if pivot i ≤ x then n-d i else d i

/-- Cutting the sorted pilot keys at the known number of full rows
    loses at most the disagreement of the unadjusted pilot. -/
theorem deletions (n r : Nat) (d pivot : ι → Nat) (high low : List ι)
    (valid : ∀ i ∈ high, d i ≤ n)
    (size : total high d + total low d = high.length*n+r)
    (cut : ∀ i ∈ high, ∀ j ∈ low, pivot i < pivot j) (x : Nat) :
    total high (fun i => n-d i) ≤
      total high (error n d pivot x) + total low (error n d pivot x) := by
  by_cases p : ∀ i ∈ high, pivot i ≤ x
  · have le : total high (fun i => n-d i) ≤ total high (error n d pivot x) :=
      mono high fun i hi => by simp [error, p i hi]
    omega
  · have miss (j : ι) (hj : j ∈ low) : ¬pivot j ≤ x := by
      intro h
      exact p fun i hi => Nat.le_trans (Nat.le_of_lt (cut i hi j hj)) h
    have le : total low d ≤ total low (error n d pivot x) :=
      mono low fun j hj => by simp [error, miss j hj]
    have eq := complement high n d valid
    omega

/-- A single uniform column has total disagreement 2d(n-d) across
    its n choices, even when row events are dependent. -/
theorem uniformError {n d : Nat} (h : d ≤ n) :
    d*(n-d)+(n-d)*d ≤ n*(2*min d (n-d)) := by
  rw [Nat.mul_left_comm, Nat.mul_comm d, Nat.two_mul]
  rcases Nat.le_total d (n-d) with a | a
  · rw [Nat.min_eq_left a]
    have z := Nat.mul_le_mul_right d (Nat.sub_le n d)
    omega
  · rw [Nat.min_eq_right a, Nat.mul_comm (n-d)]
    have z := Nat.mul_le_mul_right (n-d) h
    omega

/-- With a reduced word, each original column has at most twice
    its uniform probability. L counts the equally likely words. -/
theorem reducedError {n d yes no L : Nat} (valid : d ≤ n) (sum : yes+no = L)
    (yesBound : n*yes ≤ 2*L*d) (noBound : n*no ≤ 2*L*(n-d)) :
    (n-d)*yes+d*no ≤ 3*L*min d (n-d) := by
  rcases Nat.le_total d (n-d) with h | h
  · rw [Nat.min_eq_left h]
    have h1 := Nat.mul_le_mul_right yes (Nat.sub_le n d)
    have h2 := Nat.mul_le_mul_left d (show no ≤ L by omega)
    rw [Nat.mul_comm d L] at h2
    simp only [Nat.mul_assoc] at *
    omega
  · rw [Nat.min_eq_right h]
    have h1 := Nat.mul_le_mul_right no valid
    have h2 := Nat.mul_le_mul_left (n-d) (show yes ≤ L by omega)
    rw [Nat.mul_comm (n-d) L] at h2
    simp only [Nat.mul_assoc] at *
    omega

end MinorityCore

namespace MinorityCore

variable {ι Ω : Type}

theorem add (u : List ι) (f g : ι → Nat) :
    total u (fun i => f i + g i) = total u f + total u g := by
  induction u with
  | nil => rfl
  | cons i rest ih =>
    simp only [total, ih]
    omega

theorem scale (u : List ι) (f : ι → Nat) (a : Nat) :
    total u (fun i => a*f i) = a*total u f := by
  induction u with
  | nil => simp [total]
  | cons i rest ih => simp only [total, ih, Nat.mul_add]

theorem zero (u : List ι) : total u (fun _ => 0) = 0 := by
  induction u with
  | nil => rfl
  | cons i rest ih => exact Nat.zero_add _ |>.trans ih

theorem append (u v : List ι) (f : ι → Nat) :
    total (u ++ v) f = total u f + total v f := by
  induction u with
  | nil => simp [total]
  | cons i rest ih => simp only [List.cons_append, total, ih, Nat.add_assoc]

theorem mapping (u : List ι) (g : ι → Ω) (f : Ω → Nat) :
    total (u.map g) f = total u (fun i => f (g i)) := by
  induction u with
  | nil => rfl
  | cons i rest ih => simp only [List.map_cons, total, ih]

theorem exchange (u : List ι) (v : List Ω) (f : ι → Ω → Nat) :
    total u (fun i => total v (f i)) = total v (fun j => total u (fun i => f i j)) := by
  induction u with
  | nil => simp only [total, zero]
  | cons i rest ih => simp only [total, ih, add]

theorem congruent (u : List ι) {f g : ι → Nat} (h : ∀ i ∈ u, f i = g i) :
    total u f = total u g :=
  Nat.le_antisymm (mono u (fun i hi => Nat.le_of_eq (h i hi)))
                  (mono u (fun i hi => Nat.le_of_eq (h i hi).symm))

theorem periodic (n q : Nat) (f : Nat → Nat) :
    total (List.range (n*q)) (fun j => f (j%n)) = q * total (List.range n) f := by
  induction q with
  | zero => simp [total]
  | succ q ih =>
    rw [Nat.mul_succ, Nat.succ_mul, List.range_add, append, ih, mapping]
    apply congrArg (q * total (List.range n) f + ·)
    apply congruent
    intro i hi
    rw [Nat.mul_add_mod, Nat.mod_eq_of_lt (List.mem_range.mp hi)]

theorem reducedWord (n L : Nat) (hn : 0 < n) (enough : n ≤ L) (f : Nat → Nat) :
    n * total (List.range L) (fun j => f (j%n)) ≤ 2*L * total (List.range n) f := by
  have h := Nat.mod_add_div L n
  have p := Nat.mod_lt L hn
  let q := L/n+1
  have bound : L ≤ n*q ∧ n*q ≤ 2*L := by
    unfold q
    rw [Nat.mul_add, Nat.mul_one]
    omega
  have more : total (List.range L) (fun j => f (j%n)) ≤
      total (List.range (n*q)) (fun j => f (j%n)) := by
    conv => rhs; rw [← Nat.add_sub_of_le bound.1, List.range_add, append]
    omega
  rw [periodic] at more
  have h1 := Nat.mul_le_mul_left n more
  rw [← Nat.mul_assoc] at h1
  exact Nat.le_trans h1 (Nat.mul_le_mul_right _ bound.2)

theorem bitCost (u : List ι) (test : ι → Bool) (a b : Nat) :
    total u (fun i => if test i then a else b) =
      a * total u (fun i => if test i then 1 else 0) +
      b * total u (fun i => if test i then 0 else 1) := by
  rw [← scale, ← scale, ← add]
  apply congruent
  intro i _
  cases test i <;> simp

theorem bitCount (u : List ι) (test : ι → Bool) :
    total u (fun i => if test i then 1 else 0) +
    total u (fun i => if test i then 0 else 1) = u.length := by
  induction u with
  | nil => rfl
  | cons i rest ih =>
    rw [total, total, List.length_cons]
    cases test i <;> simp only [Bool.false_eq_true, ite_false, ite_true] <;> omega

def degree (n : Nat) (hit : Nat → Bool) :=
  total (List.range n) (fun i => if hit i then 1 else 0)

theorem expectedRow (n L : Nat) (hn : 0 < n) (enough : n ≤ L) (hit : Nat → Bool) :
    total (List.range L) (fun j =>
      if hit (j%n) then n-degree n hit else degree n hit)
      ≤ 3*L * min (degree n hit) (n-degree n hit) := by
  have eq := bitCount (List.range n) hit
  rw [List.length_range] at eq
  have sum := bitCount (List.range L) (fun j => hit (j%n))
  rw [List.length_range] at sum
  have h1 := reducedWord n L hn enough (fun i => if hit i then 1 else 0)
  have h2 := reducedWord n L hn enough (fun i => if hit i then 0 else 1)
  unfold degree
  rw [bitCost (List.range L) (fun j => hit (j%n))]
  apply reducedError (by omega) sum h1
  have comp : n-total (List.range n) (fun i => if hit i then 1 else 0) =
      total (List.range n) (fun i => if hit i then 0 else 1) := by omega
  rw [comp]
  exact h2

/-- Unnormalized expectation over a *single shared* uniform word from
    0 to L-1, with reduction modulo n. Rows need not be independent. -/
theorem expectedTotal (rows : List ι) (n L : Nat) (hn : 0 < n) (enough : n ≤ L)
    (hit : ι → Nat → Bool) :
    total (List.range L) (fun j => total rows (fun i =>
      if hit i (j%n) then n-degree n (hit i) else degree n (hit i))) ≤
      3*L * total rows (fun i => min (degree n (hit i)) (n-degree n (hit i))) := by
  rw [← exchange rows (List.range L) (fun i j =>
    if hit i (j%n) then n-degree n (hit i) else degree n (hit i)), ← scale]
  exact mono rows (fun i _ => expectedRow n L hn enough (hit i))

#print axioms reverseOrder
#print axioms twoSides
#print axioms above
#print axioms below
#print axioms liftRank
#print axioms failedScale
#print axioms adjustedRank
#print axioms mono
#print axioms complement
#print axioms deletions
#print axioms uniformError
#print axioms reducedError
#print axioms add
#print axioms scale
#print axioms zero
#print axioms append
#print axioms mapping
#print axioms exchange
#print axioms congruent
#print axioms periodic
#print axioms reducedWord
#print axioms bitCost
#print axioms bitCount
#print axioms expectedRow
#print axioms expectedTotal

end MinorityCore
