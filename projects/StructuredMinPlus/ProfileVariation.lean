import Init

/-!
Discrete variation and padding. A schedule records the current rank and
the numbers of low keys on the two sides. Low counts may only decrease
on the left and increase on the right. We prove the exact resource
requirements for every nonempty sequence in this schedule model.
-/
namespace ProfileVariation

def rise (a : Nat) : List Nat → Nat
  | [] => 0
  | b :: bs => (b-a) + rise b bs

def fall (a : Nat) : List Nat → Nat
  | [] => 0
  | b :: bs => (a-b) + fall b bs

def gap (a b : Nat) := (b-a)+(a-b)

def travel (a : Nat) : List Nat → Nat
  | [] => 0
  | b :: bs => gap a b + travel b bs

theorem variation (a : Nat) (tail : List Nat) :
    rise a tail + fall a tail = travel a tail := by
  induction tail generalizing a with
  | nil => rfl
  | cons b bs ih =>
    have bp := ih b
    simp only [rise,fall,travel,gap]
    omega

inductive Schedule (q L R : Nat) : Nat → Nat → Nat → List Nat → Prop
  | nil {a l r : Nat} (rank : a+l+r=q) (lc : l≤L) (rc : r≤R) :
        Schedule q L R a l r []
  | step {a b l r u v : Nat} {bs : List Nat}
      (rank : a+l+r=q) (lc : l≤L) (rc : r≤R)
      (shrink : u≤l) (grow : r≤v) (tail : Schedule q L R b u v bs) :
        Schedule q L R a l r (b::bs)

variable {q L R a l r b u v : Nat} {tail : List Nat}

theorem head (s : Schedule q L R a l r tail) :
    a+l+r=q ∧ l≤L ∧ r≤R := by
  cases s <;> omega

theorem required (s : Schedule q L R a l r tail) :
    rise a tail ≤ l ∧ r + fall a tail ≤ R := by
  induction s with
  | nil =>
    simp only [rise,fall]
    omega
  | step _ _ _ _ _ next ih =>
    have eq := head next
    simp only [rise,fall]
    omega

theorem minimumWidth (s : Schedule q L R a l r tail) :
    travel a tail ≤ L+R := by
  have e := required s
  have f := head s
  have g := variation a tail
  omega

theorem minimumRank (s : Schedule q L R a l r tail) :
    a + rise a tail ≤ q := by
  have e := required s
  have f := head s
  omega

theorem construct (rank : a+l+r=q) (cap : l≤L)
    (initial : rise a tail ≤ l) (last : r+fall a tail ≤ R) :
    Schedule q L R a l r tail := by
  induction tail generalizing a l r with
  | nil =>
    simp only [fall] at last
    exact .nil rank cap (by omega)
  | cons b bs ih =>
    simp only [rise,fall] at initial last
    refine .step (u := l-(b-a)) (v := r+(a-b)) rank cap (by omega)
      (by omega) (by omega) ?_
    apply ih <;> omega

theorem optimal (a : Nat) (tail : List Nat) :
    Schedule (a+rise a tail) (rise a tail) (fall a tail) a (rise a tail) 0 tail ∧
    rise a tail + fall a tail = travel a tail := by
  refine ⟨construct (by omega) (by omega) (by omega) (by omega),variation a tail⟩

theorem shiftRank {pre incl : Nat} (s : Schedule q L R a l r tail)
    (precedes : pre+1=a) (included : incl=a) : pre+l+r+1=q ∧ incl+l+r=q := by
  have e := head s
  omega

inductive Col where
  | left (j : Nat)
  | real (j : Nat)
  | right (j : Nat)

def before : Col → Col → Prop
  | .left i, .left j | .real i, .real j | .right i, .right j => i<j
  | .left _, .real _ | .left _, .right _ | .real _, .right _ => True
  | _, _ => False

/-- Later wins for pairs of columns in their given order. Keys inside
    either added block are increasing. Left and right keys in the same
    band are ordered by physical column. -/
def wins (A : Nat → Nat) (l r : Nat) : Col → Col → Prop
  | .real i, .real j => A j < A i
  | .left i, .real _ => l ≤ i
  | .real _, .right j => j < r
  | .left i, .right j => l ≤ i ∧ j < r
  | _, _ => False

theorem padded (A B : Nat → Nat)
    (tm : ∀ i j, i < j → A j < A i → B j < B i)
    (shrink : u≤l) (grow : r≤v)
    (i j : Col) (order : before i j) (win : wins A l r i j) :
    wins B u v i j := by
  cases i <;> cases j <;> simp only [before,wins] at order win ⊢
  all_goals first | exact tm _ _ order win | omega

/-- Split the dummies with respect to a fixed real column. For each
    row, the low status is comparison with this one reference column.
    It agrees with comparison to every real key by the band convention. -/
def Fits (q : Nat) (left right : List Nat) (low : Nat → Nat → Bool) :
    Nat → Nat → List Nat → Prop
  | i, a, [] => a+(left++right).countP (low i)=q
  | i, a, b::bs => a+(left++right).countP (low i)=q ∧
        Fits q left right low (i+1) b bs

theorem scheduleOfBands {left right : List Nat} {low : Nat → Nat → Bool}
    (leftTM : ∀ i j, j ∈ left → low i j = false → low (i+1) j = false)
    (rightTM : ∀ i j, j ∈ right → low i j = true → low (i+1) j = true)
    {i : Nat} (fit : Fits q left right low i a tail) :
    Schedule q left.length right.length a
      (left.countP (low i)) (right.countP (low i)) tail := by
  induction tail generalizing i a with
  | nil =>
    simp only [Fits,List.countP_append] at fit
    exact .nil (by omega) List.countP_le_length List.countP_le_length
  | cons b bs ih =>
    simp only [Fits,List.countP_append] at fit
    refine .step (by have h := fit.1; omega) List.countP_le_length
      List.countP_le_length ?_ ?_ (ih fit.2)
    · apply List.countP_mono_left
      intro j hj h
      cases old : low i j with
      | true => rfl
      | false => rw [leftTM i j hj old] at h; contradiction
    · exact List.countP_mono_left (rightTM i)

theorem minimalBands {left right : List Nat} {low : Nat → Nat → Bool}
    (leftTM : ∀ i j, j ∈ left → low i j = false → low (i+1) j = false)
    (rightTM : ∀ i j, j ∈ right → low i j = true → low (i+1) j = true)
    {i : Nat} (fit : Fits q left right low i a tail) :
    travel a tail ≤ (left++right).length ∧ a+rise a tail≤q := by
  have sch := scheduleOfBands leftTM rightTM fit
  rw [List.length_append]
  exact ⟨minimumWidth sch,minimumRank sch⟩

theorem triangle (a b c : Nat) : gap a c ≤ gap a b+gap b c := by
  unfold gap
  omega

theorem detour (a b : Nat) (s : List Nat) :
    travel a s ≤ gap a b + travel b s := by
  cases s with
  | nil => simp [travel]
  | cons c cs =>
    have h := triangle a b c
    simp only [travel]
    omega

theorem restrictTravel {s t : List Nat} (sub : s.Sublist t) (a : Nat) :
    travel a s ≤ travel a t := by
  induction sub generalizing a with
  | slnil => exact Nat.le_refl _
  | cons _ _ ih =>
    rw [travel]
    exact Nat.le_trans (ih a) (detour _ _ _)
  | cons_cons _ _ ih =>
    rw [travel,travel]
    exact Nat.add_le_add_left (ih _) _

theorem singleJump {j k x y G : Nat} (small : x < j+16*G) (large : k < y+16*G)
    (separation : j+64*G ≤ k) (pos : 0<G) :
    x < y ∧ gap j k ≤ 2*gap x y := by
  unfold gap
  omega

def nearGrid (G : Nat) (p : Nat × Nat) : Prop :=
  p.1 < p.2+16*G ∧ p.2 < p.1+16*G

def apart (G : Nat) (p t : Nat × Nat) : Prop :=
  p.1=t.1 ∨ p.1+64*G≤t.1 ∨ t.1+64*G≤p.1

theorem pairBound {G : Nat} {p t : Nat × Nat}
    (a : nearGrid G p) (b : nearGrid G t) (dist : apart G p t) :
    gap p.1 t.1 ≤ 2*gap p.2 t.2 := by
  unfold nearGrid at a b
  unfold apart at dist
  unfold gap
  omega

theorem colorBound {G : Nat} {p : Nat × Nat} {ps : List (Nat × Nat)}
    (close : ∀ x ∈ p::ps, nearGrid G x)
    (separate : (p::ps).Pairwise (apart G)) :
    travel p.1 (ps.map Prod.fst) ≤ 2*travel p.2 (ps.map Prod.snd) := by
  induction ps generalizing p with
  | nil => simp [travel]
  | cons v vs ih =>
    have a := List.pairwise_cons.mp separate
    have b := pairBound (close p (by simp)) (close v (by simp))
      (a.1 v (by simp))
    have c := ih (fun x hx => close x (List.mem_cons_of_mem p hx)) a.2
    simp only [List.map_cons,travel]
    omega

theorem splitCharge {n total previous step spent h : Nat}
    (before : h*n+previous≤spent)
    (overflow : n<previous+step) (next : spent+step≤total) :
    (h+1)*n≤total := by
  rw [Nat.add_mul,Nat.one_mul]
  omega

#print axioms variation
#print axioms head
#print axioms required
#print axioms minimumWidth
#print axioms minimumRank
#print axioms construct
#print axioms optimal
#print axioms shiftRank
#print axioms padded
#print axioms scheduleOfBands
#print axioms minimalBands
#print axioms triangle
#print axioms detour
#print axioms restrictTravel
#print axioms singleJump
#print axioms pairBound
#print axioms colorBound
#print axioms splitCharge

end ProfileVariation
