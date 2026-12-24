import Init

/-!
Integer bounds for the two endpoint sweeps. Entries of ds are row
contributions to a fixed prefix, not individual matrix keys. T and S
are the numbers of rows passing the low and high endpoint tests.
All square-root comparisons are expressed with natural squares.
-/
namespace ProfileSweep

def bit (P : Prop) [Decidable P] : Nat := if P then 1 else 0
def depth (n d : Nat) := min d (n-d)
def total (ds : List Nat) (f : Nat → Nat) := (ds.map f).sum
def T (ds : List Nat) (n h : Nat) := total ds (fun d => bit (h ≤ d ∧ d ≤ n))
def S (ds : List Nat) (n h : Nat) := total ds (fun d => bit (n-h < d))
def P (ds : List Nat) (n h : Nat) := total ds (fun d => bit (h ≤ depth n d))
def layers (ds : List Nat) (n h : Nat) := total ds (fun d => min h (depth n d))
def charge (ds : List Nat) (n h : Nat) := (n-2*h)*P ds n h + layers ds n h

variable {ds : List Nat} {n h U k : Nat}

theorem layerStep (ds : List Nat) (n h : Nat) :
    layers ds n (h+1) = layers ds n h + P ds n (h+1) := by
  induction ds with
  | nil => simp [layers,total,P]
  | cons a as ih =>
    simp only [layers,total,P,List.map_cons,List.sum_cons] at ih ⊢
    unfold bit at ih ⊢
    split <;> omega

theorem crosses (bound : ∀ d ∈ ds, d ≤ n) (half : 2*h ≤ n) :
    T ds n h = S ds n h + P ds n h := by
  induction ds with
  | nil => simp [T,S,P,total]
  | cons a as ih =>
    have a1 := bound a (by simp)
    have b := ih (fun d hd => bound d (by simp [hd]))
    simp only [T,S,P,total,List.map_cons,List.sum_cons] at b ⊢
    have e : bit (h ≤ a ∧ a ≤ n) = bit (n-h < a) + bit (h ≤ depth n a) := by
      unfold bit depth
      split <;> split <;> split <;> omega
    omega

theorem rowError {d : Nat} (bound : d ≤ n) (half : 2*h ≤ n) :
    n*bit (h ≤ d ∧ d ≤ n) ≤ d + ((n-2*h)*bit (h ≤ depth n d) + min h (depth n d)) ∧
    d ≤ n*bit (n-h < d) + ((n-2*h)*bit (h ≤ depth n d) + min h (depth n d)) := by
  unfold bit depth
  split <;> split <;> split <;> simp only [Nat.mul_zero, Nat.mul_one] <;> omega

theorem endpointError (bound : ∀ d ∈ ds, d ≤ n) (half : 2*h ≤ n) :
    n*T ds n h ≤ ds.sum + charge ds n h ∧ ds.sum ≤ n*S ds n h + charge ds n h := by
  induction ds with
  | nil => simp [T,S,P,charge,layers,total]
  | cons a as ih =>
    have row := rowError (bound a (by simp)) half
    have tail := ih (fun d hd => bound d (by simp [hd]))
    simp only [T,S,P,charge,layers,total,List.map_cons,List.sum_cons,Nat.mul_add] at tail ⊢
    omega

theorem amgm (a b : Nat) : 2*(a*b) ≤ a*a+b*b := by
  rcases Nat.le_total a b with h | h
  · have e : a+(b-a)=b := by omega
    generalize b-a = t at e
    rw [← e]
    grind
  · have e : b+(a-b)=a := by omega
    generalize a-b = t at e
    rw [← e]
    grind

theorem prefixStep {s p : Nat}
    (prev : s*s ≤ 4*h*U) (here : (h+1)*(p*p) ≤ U) :
    (s+p)*(s+p) ≤ 4*(h+1)*U := by
  have a := amgm s (2*(h+1)*p)
  have b := Nat.mul_le_mul_left (2*(h+1)+1) prev
  have c := Nat.mul_le_mul_left (4*(h+1)+2) here
  apply Nat.le_of_mul_le_mul_left _ (show 0 < 2*(h+1) by omega)
  grind

theorem layerSquare (profile : ∀ j, 1 ≤ j → j ≤ h → j*(P ds n j * P ds n j) ≤ U) :
    layers ds n h * layers ds n h ≤ 4*h*U := by
  induction h with
  | zero =>
    have z : layers ds n 0 = 0 := by
      induction ds with
      | nil => rfl
      | cons a as ih =>
        simp [layers,total] at ih ⊢
        exact ih (by intro j hj je; omega)
    simp [z]
  | succ h ih =>
    rw [layerStep]
    exact prefixStep (ih (fun j a b => profile j a (by omega)))
      (profile _ (by omega) (Nat.le_refl _))

theorem combine {s p w : Nat} (pos : 0 < h)
    (below : s*s ≤ 4*h*U) (last : h*(p*p) ≤ U) :
    h*((w*p+s)*(w*p+s)) ≤ (w+2*h)*(w+2*h)*U := by
  rcases Nat.le_total s (2*h*p) with small | large
  · have le : w*p+s ≤ (w+2*h)*p := by rw [Nat.add_mul]; omega
    have a := Nat.mul_le_mul_left h (Nat.mul_le_mul le le)
    have b := Nat.mul_le_mul_left ((w+2*h)*(w+2*h)) last
    grind
  · have le : 2*h*(w*p+s) ≤ (w+2*h)*s := by
      have a := Nat.mul_le_mul_left w large
      grind
    have a := Nat.mul_le_mul le le
    have b := Nat.mul_le_mul_left ((w+2*h)*(w+2*h)) below
    apply Nat.le_of_mul_le_mul_left _ (show 0 < 4*h by omega)
    grind

theorem chargeSquare (pos : 0 < h) (half : 2*h ≤ n)
    (profile : ∀ j, 1 ≤ j → j ≤ h → j*(P ds n j * P ds n j) ≤ U) :
    h*(charge ds n h * charge ds n h) ≤ n*n*U := by
  have a := combine (w := n-2*h) pos (layerSquare profile)
    (profile h pos (Nat.le_refl _))
  rw [Nat.sub_add_cancel half] at a
  exact a

theorem displacement {B : Nat} (bound : ∀ d ∈ ds, d ≤ n)
    (pos : 0 < h) (half : 2*h ≤ n)
    (profile : ∀ j, 1 ≤ j → j ≤ h → j*(P ds n j * P ds n j) ≤ U)
    (round : n*n*U < h*((B+1)*(B+1))) :
    n*T ds n h ≤ ds.sum + B ∧ ds.sum ≤ n*S ds n h + B := by
  have c := chargeSquare pos half profile
  have ub : charge ds n h ≤ B := by
    apply Nat.le_of_not_gt
    intro bad
    have v : B+1 ≤ charge ds n h := bad
    have a := Nat.mul_le_mul_left h (Nat.mul_le_mul v v)
    omega
  have both := endpointError bound half
  omega

def H (ds : List Nat) (n : Nat) := total ds (depth n)

theorem directCharge (half : 2*h ≤ n) :
    h*charge ds n h ≤ (n-h)*H ds n := by
  induction ds with
  | nil => simp [charge,P,layers,H,total]
  | cons a as ih =>
    have u : h*((n-2*h)*bit (h ≤ depth n a) + min h (depth n a)) ≤
        (n-h)*depth n a := by
      unfold bit
      split
      · rename_i e
        rw [Nat.mul_one, Nat.min_eq_left e, show n-2*h+h=n-h by omega, Nat.mul_comm h]
        exact Nat.mul_le_mul_left _ e
      · rename_i e
        rw [Nat.mul_zero, Nat.zero_add, Nat.min_eq_right (Nat.le_of_not_ge e)]
        exact Nat.mul_le_mul_right _ (by omega)
    simp only [charge,P,layers,H,total,List.map_cons,List.sum_cons,Nat.mul_add] at ih u ⊢
    omega

variable {a b F B r : Nat}

/-- The integer interval consists of those live counts q satisfying
    k-B ≤ n*(F+q) ≤ k+B. This avoids rounding conventions on negatives. -/
def near (n F k B q : Nat) := k ≤ n*(F+q)+B ∧ n*(F+q) ≤ k+B

theorem window {s t : Nat} (ord : s ≤ t)
    (upper : n*(F+t) ≤ k+B) (lower : k ≤ n*(F+s)+B) :
    near n F k B s ∧ near n F k B t := by
  have le := Nat.mul_le_mul_left n (Nat.add_le_add_left ord F)
  unfold near
  omega

theorem windowSize (minOK : near n F k B a) (maxOK : near n F k B b) :
    n*(b-a) ≤ 2*B := by
  have x := minOK.1
  have y := maxOK.2
  rw [Nat.mul_sub]
  simp only [Nat.mul_add] at x y
  omega

theorem squareBound (pos : 0 < n) (ok : n*r ≤ 2*B)
    (price : h*(B*B) ≤ n*n*U) : h*(r*r) ≤ 4*U := by
  have a := Nat.mul_le_mul_left h (Nat.mul_le_mul ok ok)
  apply Nat.le_of_mul_le_mul_left _ (Nat.mul_pos pos pos)
  grind

theorem explicitBound (pos : 0 < n) (ok : n*r ≤ 2*B)
    (price : h*B ≤ (n-h)*U) : 2*h*r ≤ 4*U := by
  have a := Nat.mul_le_mul_left h ok
  have b := Nat.mul_le_mul_right U (Nat.sub_le n h)
  apply Nat.le_of_mul_le_mul_left _ pos
  grind

theorem mass {K : Nat} (survived : h*(r*r) ≤ 4*U)
    (dist : K ≤ 2*h*r) : r*K ≤ 8*U := by
  have a := Nat.mul_le_mul_left r dist
  grind

variable {α : Type} {s : List α} {f : α → Nat} {x : Nat}

def count (f : α → Nat) (x : Nat) (s : List α) := s.countP (fun i => decide (f i ≤ x))

theorem insidePrefix {i : α} (sorted : s.Pairwise (fun p q => f p ≤ f q))
    (enough : a ≤ count f x s) (taken : i ∈ s.take a) : f i ≤ x := by
  apply Nat.le_of_not_gt
  intro above
  have left : count f x (s.take a) < (s.take a).length := by
    apply Nat.lt_of_le_of_ne List.countP_le_length
    intro eq
    have h := of_decide_eq_true (List.countP_eq_length.mp eq i taken)
    omega
  have right : count f x (s.drop a) = 0 := by
    apply List.countP_eq_zero.mpr
    intro j hj
    have le := sorted.rel_of_mem_take_of_mem_drop taken hj
    have lt := Nat.lt_of_lt_of_le above le
    simp [Nat.not_le.mpr lt]
  unfold count at enough left right
  rw [← List.take_append_drop a s, List.countP_append] at enough
  rw [List.length_take] at left
  omega

theorem suffix {i : α} (sorted : s.Pairwise (fun p q => f p ≤ f q))
    (few : count f x s ≤ b) (outside : i ∈ s.drop b) : x < f i := by
  apply Nat.lt_of_not_ge
  intro below
  have left : count f x (s.take b) = (s.take b).length :=
    List.countP_eq_length.mpr (fun j hj =>
      decide_eq_true (Nat.le_trans (sorted.rel_of_mem_take_of_mem_drop hj outside) below))
  have right : 0 < count f x (s.drop b) :=
    List.countP_pos_iff.mpr ⟨i,outside,decide_eq_true below⟩
  have size : count f x (s.drop b) ≤ (s.drop b).length := List.countP_le_length
  unfold count at few left right size
  rw [← List.take_append_drop b s, List.countP_append] at few
  rw [List.length_take] at left
  rw [List.length_drop] at size
  omega

theorem sweep {u v : α → Nat} {low high : List α} {d : α → Nat}
    (same : high ⊆ low) (half : 2*h ≤ n)
    (sortedLow : low.Pairwise (fun p q => u p ≤ u q))
    (sortedHigh : high.Pairwise (fun p q => v p ≤ v q))
    (first : ∀ i ∈ low, u i ≤ x ↔ h ≤ d i)
    (last : ∀ i ∈ high, v i ≤ x ↔ n-h < d i)
    (few : count u x low ≤ b) (enough : a ≤ count v x high) :
    (∀ i ∈ low.drop b, d i < h) ∧ (∀ i ∈ high.take a, n-h < d i) ∧
      high.take a ⊆ low.take b := by
  have L : ∀ i ∈ low.drop b, d i < h := by
    intro i hi
    have w := first i (List.mem_of_mem_drop hi)
    have t := suffix sortedLow few hi
    omega
  have R : ∀ i ∈ high.take a, n-h < d i :=
    fun i hi => (last i (List.mem_of_mem_take hi)).mp (insidePrefix sortedHigh enough hi)
  refine ⟨L,R,?_⟩
  intro i hi
  have hmem := same (List.mem_of_mem_take hi)
  rw [← List.take_append_drop b low] at hmem
  rcases List.mem_append.mp hmem with hin|hout
  · exact hin
  · have r := R i hi
    have l := L i hout
    omega

/-- Number of representatives of a fixed grid step near any one cut.
    They lie in an integer interval of span less than 32. -/
theorem alignment {lo hi d j g q : Nat} (pos : 0 < g) (size : hi-lo < 16*g)
    (left : lo ≤ d) (right : d ≤ hi) (probe : lo < j ∧ j ≤ hi)
    (grid : j=q*g) : d/g ≤ q+16 ∧ q ≤ d/g+16 := by
  have le : d ≤ j + 16*g := by omega
  have ge : j ≤ d + 16*g := by omega
  have low : d/g*g ≤ d := Nat.div_mul_le_self _ _
  have up : d < (d/g + 1)*g := by rw [Nat.mul_comm]; exact Nat.lt_mul_div_succ d pos
  constructor
  · apply Nat.le_of_mul_le_mul_right _ pos
    rw [Nat.add_mul]
    omega
  · apply Nat.le_of_not_gt
    intro wrong
    have v : d/g+16+1 ≤ q := by omega
    have a1 := Nat.mul_le_mul_right g v
    simp only [Nat.add_mul, Nat.one_mul] at a1 up
    omega

theorem noPivot {N s E W low : Nat} (miss : N < s+E)
    (before : s ≤ low+E+W) (block : 8*E ≤ N) (largest : 8*(W-1) ≤ N)
    (long : 8 < N) : 4*(N-low) ≤ 3*N := by omega

/- An implicit block of increasing dummy columns placed entirely
   to the left or to the right of the real columns. -/
inductive Col where
  | real (j : Nat)
  | dummy (j : Nat)

def earlier (left : Bool) : Col → Col → Prop
  | .real j, .real k => j < k
  | .dummy j, .dummy k => j < k
  | .dummy _, .real _ => left = true
  | .real _, .dummy _ => left = false

/-- The later column wins against the earlier column in a row.
    Exactly the first t dummy columns are low in this row. -/
def laterWins (A : Nat → Nat) (t : Nat) : Col → Col → Prop
  | .real j, .real k => A k < A j
  | .dummy j, .dummy k => k < j
  | .dummy j, .real _ => t ≤ j
  | .real _, .dummy k => k < t

theorem paddingOrder {A B : Nat → Nat} {left : Bool} {q u v : Nat}
    (tm : ∀ i j, i < j → A j < A i → B j < B i)
    (up : left = true → u ≤ v) (down : left = false → v ≤ u)
    (i j : Col) (ij : earlier left i j) (win : laterWins A (q-u) i j) :
    laterWins B (q-v) i j := by
  cases i <;> cases j <;> simp only [earlier,laterWins] at ij win ⊢
  · exact tm _ _ ij win
  · have h := down ij
    omega
  · have h := up ij
    omega
  · exact win

theorem dummyCount {u w : Nat} (small : u ≤ w) :
    (List.range w).countP (fun j => decide (j < u)) = u := by
  induction w with
  | zero =>
    have h : u = 0 := by omega
    simp [h]
  | succ w ih =>
    by_cases le : u ≤ w
    · rw [List.range_succ,List.countP_append,ih le]
      simp [Nat.not_lt.mpr le]
    · have h : u = w+1 := by omega
      have all : (List.range (w+1)).countP (fun j => decide (j < u)) =
          (List.range (w+1)).length :=
        List.countP_eq_length.mpr (fun j hj => decide_eq_true (by
          have a := List.mem_range.mp hj
          omega))
      simpa [h] using all

theorem paddingRank {q u w lower upper : Nat} (requested : u ≤ q)
    (space : q-u ≤ w) (strict : lower+1 = u) (incl : upper = u) :
    let t := (List.range w).countP (fun j => decide (j < q-u))
    lower+t+1 = q ∧ upper+t = q := by
  simp only [dummyCount space]
  omega

/-- Sampling separated representatives forces the same strict order
    in the unknown counts, even with an error of sixteen grid steps. -/
theorem spaced {g a b j k : Nat} (positive : 0 < g)
    (low : a < j+16*g) (high : k < b+16*g)
    (separated : j+33*g ≤ k) : a < b := by omega

#print axioms paddingOrder
#print axioms dummyCount
#print axioms paddingRank
#print axioms spaced
#print axioms directCharge
#print axioms window
#print axioms windowSize
#print axioms squareBound
#print axioms explicitBound
#print axioms mass
#print axioms insidePrefix
#print axioms suffix
#print axioms sweep
#print axioms alignment
#print axioms noPivot
#print axioms layerStep
#print axioms crosses
#print axioms rowError
#print axioms endpointError
#print axioms amgm
#print axioms prefixStep
#print axioms layerSquare
#print axioms combine
#print axioms chargeSquare
#print axioms displacement

end ProfileSweep
