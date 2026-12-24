import Init

/-!
Lemmas for adaptive rank queries on a fixed matrix. The calendar
uses short gaps and a first failure search. Position clamps here
have different centers at different cuts of the same partition.
This is a component check, not verification of the program.
-/
namespace BandOnline

/-- Any transitive relation on indexed nonempty buckets which holds
    for gaps two and three holds for every larger gap. -/
theorem shortGaps (n : Nat) (before : Nat → Nat → Prop)
    (trans : ∀ i j k, before i j → before j k → before i k)
    (localOk : ∀ i j, j < n → (j = i+2 ∨ j = i+3) → before i j)
    (d i : Nat) (gap : 2 ≤ d) (fits : i+d < n) : before i (i+d) := by
  induction d using Nat.strongRecOn generalizing i with
  | ind d ih =>
    by_cases small : d ≤ 3
    · exact localOk i (i+d) fits (by omega)
    · have head := localOk i (i+2) (by omega) (Or.inl rfl)
      have tail := ih (d-2) (by omega) (i+2) (by omega) (by omega)
      rw [show i+2+(d-2)=i+d by omega] at tail
      exact trans i (i+2) (i+d) head tail

theorem splitWitness {l r m : Nat} (left : l < m) (right : m ≤ r) :
    l+2 ≤ r ↔ (l+1 < m ∨ m < r) := by omega

theorem earlyEnough {a r i : Nat} (first : i ≤ a)
    (nonNeighbor : a+2 ≤ r) : i+2 ≤ r := by omega

theorem shortPrefix {left i j : Nat} (first : i < left)
    (far : left+2 ≤ j) : i+2 ≤ j := by omega

def Persistent (A : Nat → Nat → Int) :=
  ∀ {i j x y : Nat}, i ≤ j → x < y → A i y < A i x → A j y < A j x

/-- A separated pair of buckets can subsequently fail only on a suffix
    as long as their membership does not change. -/
theorem expires {A : Nat → Nat → Int} (tm : Persistent A)
    {a i j x y : Nat} (t : a ≤ i) (t' : i ≤ j)
    (ok : A a x < A a y) (bad : A i y < A i x) :
    x < y ∧ A j y < A j x := by
  have lt : x < y := by
    rcases Nat.lt_trichotomy x y with h|h|h
    · exact h
    · subst y
      omega
    · have h' := tm t h ok
      omega
  exact ⟨lt,tm t' lt bad⟩

def cut (c b r : Int) := min (c + 2*b + 1) (max (c-2*b) r)

theorem monotone {c b x y : Int} (le : x ≤ y) : cut c b x ≤ cut c b y := by
  unfold cut
  omega

theorem crosses {c b r : Int} (hit : cut c b r ≠ cut c b (r+1)) :
    c-2*b ≤ r ∧ r ≤ c+2*b ∧ cut c b (r+1) = cut c b r + 1 := by
  unfold cut at *
  omega

theorem fiveOnly {c c' b r : Int} (p : 0 < b)
    (apart : c+5*b ≤ c') (one : cut c b r ≠ cut c b (r+1))
    (two : cut c' b r ≠ cut c' b (r+1)) : False := by
  have a := crosses one
  have d := crosses two
  omega

theorem shallow {c b r h : Int} (endBound : c ≤ h+2*b)
    (hit : cut c b r ≠ cut c b (r+1)) : r ≤ h+4*b := by
  have a := crosses hit
  omega

def payment (c b v z : Int) := max 0 (cut c b v - cut c b z)

/-- The first exchange, if made, crosses the cut at c+b. The second
    crosses c. The total decrease at just these two cuts already pays b.
    c is the last nominal rank of the leftmost offending bucket. -/
theorem paysTwoCuts {b c x z u v w : Int} (pos : 0 < b)
    (left : c ≤ x) (right : z ≤ c+b+1) (bad : z < x)
    (span : b ≤ v-u+1) (updated : w ≤ u) :
    b ≤ payment (c+b) b v z + payment c b x w := by
  have first : 0 ≤ payment (c+b) b v z := by unfold payment; omega
  have last : 0 ≤ payment c b x w := by unfold payment; omega
  by_cases lo : w < c-b
  · have : b ≤ payment c b x w := by unfold payment cut; omega
    omega
  by_cases hi : c+2*b+1 < v
  · have : b ≤ payment (c+b) b v z := by unfold payment cut; omega
    omega
  have p : v - min (c+2*b+1) (max (c-b) z) ≤ payment (c+b) b v z := by
    unfold payment cut
    omega
  have q : min (c+2*b+1) (max (c-b) x) - w ≤ payment c b x w := by
    unfold payment cut
    omega
  have h : min (c+2*b+1) (max (c-b) z) < min (c+2*b+1) (max (c-b) x) := by
    omega
  omega

/-- A replacement preserves the representation by a difference of
    multisets. State it for each original column independently. -/
theorem replaceOne {p n live arrive depart after : Nat}
    (diff : p = n+live) (change : after+depart = live+arrive) :
    p+arrive = n+depart+after := by omega

theorem signedCounts {p₁ p₂ n₁ n₂ l r q : Nat}
    (below : p₁ = n₁+l) (through : p₂ = n₂+r)
    (unique : l ≤ r ∧ r ≤ l+1) (hit : p₁-n₁ < q ∧ q ≤ p₂-n₂) :
    r = l+1 ∧ q = r := by omega

theorem quarter {n heavy good : Nat} (median : n ≤ 2*heavy)
    (centers : heavy ≤ 2*good) : n ≤ 4*good := by omega

theorem strictPrune {n lo hi : Nat} (order : lo ≤ hi ∧ hi ≤ n)
    (left : n ≤ 4*hi) (right : n ≤ 4*(n-lo)) :
    4*lo ≤ 3*n ∧ 4*(n-hi) ≤ 3*n := by omega

theorem logSize {b init moves : Nat} (win : init ≤ 3*b)
    (count : moves ≤ b) : init+moves+moves ≤ 5*b := by omega

theorem thresholdBracket {c n h : Nat} (low : h ≤ c)
    (high : c < n+1-h) : 2*h ≤ n ∧ 2*h ≤ 2*min c (n-c) := by omega

theorem nearerRank {q n : Nat} (ok : 1 ≤ q ∧ q ≤ n) :
    1 ≤ min q (n+1-q) ∧ min q (n+1-q) ≤ (n+1)/2 := by omega

theorem lowerDepth {c n v : Nat} (ok : c ≤ n)
    (cap : min c (n-c) ≤ v) :
    min (max c 1) (n+1-max c 1) ≤ v+1 := by omega

theorem lowerCeiling {w z m₂ : Nat} (large : 2*m₂ ≤ w)
    (choice : z = w/2) : z+m₂ ≤ w := by omega

#print axioms shortGaps
#print axioms splitWitness
#print axioms earlyEnough
#print axioms shortPrefix
#print axioms expires
#print axioms monotone
#print axioms crosses
#print axioms fiveOnly
#print axioms shallow
#print axioms paysTwoCuts
#print axioms replaceOne
#print axioms signedCounts
#print axioms quarter
#print axioms strictPrune
#print axioms logSize
#print axioms thresholdBracket
#print axioms nearerRank
#print axioms lowerDepth
#print axioms lowerCeiling

end BandOnline
