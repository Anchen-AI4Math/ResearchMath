import Init

/-!
A scaled finite version of the centered fourth-moment bound in Eq. (4).
The list of outcomes is uniform (repetitions allowed). Columns take integer
values in [0,L], with integer means. Rational inputs can be scaled to obtain
these assumptions. The factorization assumption is deliberately explicit.
No assertion about a program's random generator is used.
-/
namespace FiniteMoment
variable {Ω ι : Type}

def total (u : List Ω) (f : Ω → Int) : Int :=
  match u with
  | [] => 0
  | a :: as => f a + total as f

def mass (u : List Ω) := total u (fun _ => 1)
def sumX (x : ι → Ω → Int) (js : List ι) : Ω → Int :=
  fun w => total js (fun i => x i w)
def four (u : List Ω) (a b c d : Ω → Int) :=
  total u (fun w => a w * b w * c w * d w)

theorem mono (u : List Ω) {a b : Ω → Int} (h : ∀ w, a w ≤ b w) :
    total u a ≤ total u b := by
  induction u with
  | nil => exact Int.le_refl 0
  | cons w ws ih => exact Int.add_le_add (h w) ih

theorem scale (u : List Ω) (a : Ω → Int) (d : Int) :
    total u (fun w => d * a w) = d * total u a := by
  induction u with
  | nil => simp [total]
  | cons w ws ih => rw [total, ih, total, Int.mul_add]

theorem zero (u : List Ω) :
    total u (fun _ => 0) = 0 := by
  induction u with
  | nil => rfl
  | cons w ws ih => rw [total, ih, Int.add_zero]

theorem four_swap (u : List Ω) (a b c d : Ω → Int) :
    four u a b c d = four u a b d c := by
  apply congrArg (total u)
  funext w
  grind

theorem four_turn (u : List Ω) (a b c d : Ω → Int) :
    four u a b c d = four u b c d a := by
  apply congrArg (total u)
  funext w
  grind

theorem four_last (u : List Ω) (a b c : Ω → Int) (x : ι → Ω → Int)
    (i : ι) (js : List ι) :
    four u a b c (sumX x (i::js)) =
      four u a b c (x i) + four u a b c (sumX x js) := by
  induction u with
  | nil => rfl
  | cons w ws ih =>
    unfold four at *
    simp only [total]
    rw [ih]
    simp only [sumX, total]
    grind

theorem expand (u : List Ω) (a b : Ω → Int) :
    four u (fun w => a w+b w) (fun w => a w+b w)
      (fun w => a w+b w) (fun w => a w+b w) =
      four u a a a a + 4*four u a a a b + 6*four u a a b b +
      4*four u a b b b + four u b b b b := by
  induction u with
  | nil => rfl
  | cons w ws ih =>
    unfold four at *
    simp only [total] at *
    rw [ih]
    grind

theorem off (u : List Ω) (a b c : Ω → Int) (x : ι → Ω → Int) (js : List ι)
    (single : ∀ j ∈ js, four u a b c (x j) = 0) :
    four u a b c (sumX x js) = 0 := by
  induction js with
  | nil => simpa [four, sumX, total] using zero u
  | cons i is ih =>
    rw [four_last, single i (by simp), ih (fun j h => single j (by simp [h]))]
    rfl

def Lone (u : List Ω) (x : ι → Ω → Int) : Prop :=
  ∀ i j k l, i ≠ j → i ≠ k → i ≠ l → four u (x i) (x j) (x k) (x l) = 0

theorem triple (u : List Ω) (x : ι → Ω → Int) (i : ι) (js : List ι)
    (mix : Lone u x) (fresh : i ∉ js) :
    four u (x i) (sumX x js) (sumX x js) (sumX x js) = 0 := by
  apply off
  intro j hj
  rw [four_swap]
  apply off
  intro k hk
  -- Move the remaining sum to the last position.
  rw [four_turn, four_turn]
  apply off
  intro l hl
  rw [four_turn, four_turn]
  exact mix _ _ _ _ (by rintro rfl; contradiction)
    (by rintro rfl; contradiction) (by rintro rfl; contradiction)

theorem pairBound (u : List Ω) (x : ι → Ω → Int) (v : ι → Int)
    (mix : Lone u x) (i : ι) (js : List ι)
    (pair : ∀ a b, a ≠ b → four u (x a) (x a) (x b) (x b) ≤ mass u * v a * v b)
    (nd : js.Nodup) (fresh : i ∉ js) :
    four u (x i) (x i) (sumX x js) (sumX x js) ≤ mass u * v i * total js v := by
  induction js with
  | nil => simp [four, sumX, total, zero]
  | cons j js ih =>
    have hn := List.nodup_cons.mp nd
    have ne : i ≠ j := by intro e; apply fresh; simp [e]
    have z : four u (x i) (x i) (x j) (sumX x js) = 0 := by
      apply off
      intro k hk
      rw [four_turn, four_turn]
      exact mix _ _ _ _ (by rintro rfl; exact hn.1 hk) (Ne.symm ne) (Ne.symm ne)
    have ht := ih hn.2 (fun h => fresh (by simp [h]))
    rw [four_last, four_swap _ _ _ _ (x j), four_last, z,
        four_swap _ _ _ _ (sumX x js), four_last,
        four_swap _ _ _ (sumX x js) (x j), z, total, Int.mul_add]
    simpa using Int.add_le_add (pair i j ne) ht

theorem bound (u : List Ω) (x : ι → Ω → Int) (v : ι → Int) (L : Int)
    (mix : Lone u x)
    (single : ∀ i, four u (x i) (x i) (x i) (x i) ≤ mass u * (L^2 * v i))
    (pair : ∀ i j, i ≠ j → four u (x i) (x i) (x j) (x j) ≤ mass u * v i * v j)
    (js : List ι) (nd : js.Nodup) :
    four u (sumX x js) (sumX x js) (sumX x js) (sumX x js)
      ≤ mass u * (L^2 * total js v + 3 * (total js v)^2) := by
  induction js with
  | nil => simp [four, sumX, total, zero]
  | cons i js ih =>
    have hn := List.nodup_cons.mp nd
    have eq : sumX x (i :: js) = fun w => x i w + sumX x js w := rfl
    have z : four u (x i) (x i) (x i) (sumX x js) = 0 := by
      apply off
      intro j hj
      have ne : j ≠ i := by rintro rfl; exact hn.1 hj
      rw [four_turn, four_turn, four_turn]
      exact mix _ _ _ _ ne ne ne
    have mass_pos : 0 ≤ mass u := by
      unfold mass
      have h := mono u (a := fun _ => 0) (b := fun _ => 1) (by intro; decide)
      simpa only [zero] using h
    have up := Int.mul_nonneg mass_pos (Int.sq_nonneg (v i))
    have cross := Int.mul_le_mul_of_nonneg_left
      (pairBound u x v mix i js pair hn.2 hn.1) (show (0:Int) ≤ 6 by decide)
    rw [eq, expand, z, triple u x i js mix hn.1, total]
    have h := Int.add_le_add (Int.add_le_add (single i) cross) (ih hn.2)
    simp only [Int.mul_zero, Int.add_zero]
    refine Int.le_trans h ?_
    have h₀ := Int.mul_nonneg (show (0:Int) ≤ 3 by decide) up
    have alg : mass u * (L^2 * v i) + 6*(mass u * v i * total js v) +
        mass u * (L^2 * total js v + 3 * (total js v)^2) + 3*(mass u * (v i)^2) =
        mass u * (L^2 * (v i + total js v) + 3 * (v i + total js v)^2) := by grind
    rw [←alg]
    omega

/-- Independence in product form. Indices j, k and l may coincide.
    Constants in the last slots yield lower-order factorizations. -/
def Factors (u : List Ω) (x : ι → Ω → Int) : Prop :=
  ∀ i j k l, i ≠ j → i ≠ k → i ≠ l →
  ∀ f g h t : Int → Int,
    mass u * total u (fun w => f (x i w) * g (x j w) * h (x k w) * t (x l w)) =
    total u (fun w => f (x i w)) *
      total u (fun w => g (x j w) * h (x k w) * t (x l w))

def sq (u : List Ω) (a : Ω → Int) :=
  total u (fun w => a w ^ 2)

theorem posSq (u : List Ω) (a : Ω → Int) : 0 ≤ sq u a := by
  have h := mono u (a := fun _ => 0) (b := fun w => a w ^ 2) (fun _ => Int.sq_nonneg _)
  simpa only [zero, sq] using h

theorem center (u : List Ω) (a : Ω → Int) (t : Int) :
    total u (fun w => a w - t) = total u a - mass u * t := by
  induction u with
  | nil => simp [total, mass]
  | cons w ws ih =>
    unfold mass at *
    simp only [total]
    rw [ih]
    grind

theorem variance (u : List Ω) (a : Ω → Int) (t : Int) :
    sq u (fun w => a w - t) = sq u a - 2*t*total u a + mass u*t^2 := by
  induction u with
  | nil => simp [total, mass, sq]
  | cons w ws ih =>
    unfold sq mass at *
    simp only [total]
    rw [ih]
    grind

theorem varBound (u : List Ω) (a : Ω → Int) (t L : Int)
    (pos : 0 < mass u) (mean : total u a = mass u * t)
    (range : ∀ w, 0 ≤ a w ∧ a w ≤ L) :
    sq u (fun w => a w-t) ≤ mass u * (L*t) := by
  have h : sq u a ≤ L * total u a := by
    rw [←scale]
    apply mono
    intro w
    rw [show a w ^ 2 = a w * a w by grind]
    exact Int.mul_le_mul_of_nonneg_right (range w).2 (range w).1
  rw [variance, mean]
  rw [mean] at h
  have eq : sq u a - 2*t*(mass u*t) + mass u*t^2 = sq u a - mass u*t^2 := by grind
  have mul : 0 ≤ mass u*t^2 := Int.mul_nonneg (by omega) (Int.sq_nonneg t)
  rw [eq, Int.mul_left_comm (mass u) L t]
  omega

theorem fourthOne (u : List Ω) (a : Ω → Int) (t L : Int)
    (pos : 0 < mass u) (mean : total u a = mass u * t)
    (mt : 0 ≤ t ∧ t ≤ L) (range : ∀ w, 0 ≤ a w ∧ a w ≤ L) :
    let y := fun w => a w-t
    four u y y y y ≤ mass u * (L^2 * (L*t)) := by
  let y := fun w => a w-t
  have h : four u y y y y ≤ L^2 * sq u y := by
    unfold sq
    rw [←scale]
    apply mono
    intro w
    have z : (y w)^2 ≤ L^2 := by
      have h1 := range w
      have h2 := Int.mul_nonneg (show 0 ≤ L-y w by unfold y; omega)
                          (show 0 ≤ L+y w by unfold y; omega)
      have e : (L - y w)*(L + y w) = L^2 - (y w)^2 := by grind
      omega
    have e : y w*y w*y w*y w = (y w)^2 * (y w)^2 := by grind
    rw [e]
    exact Int.mul_le_mul_of_nonneg_right z (Int.sq_nonneg _)
  refine Int.le_trans h ?_
  rw [Int.mul_left_comm (mass u) (L^2)]
  exact Int.mul_le_mul_of_nonneg_left (varBound u a t L pos mean range) (Int.sq_nonneg _)

def centered (x : ι → Ω → Int) (t : ι → Int) : ι → Ω → Int :=
  fun i w => x i w-t i

theorem cancelLone (u : List Ω) (x : ι → Ω → Int) (t : ι → Int)
    (pos : 0 < mass u) (mean : ∀ i, total u (x i) = mass u * t i)
    (ind : Factors u x) : Lone u (centered x t) := by
  intro i j k l ij ik il
  have a := ind i j k l ij ik il (fun z => z-t i) (fun z => z-t j)
                             (fun z => z-t k) (fun z => z-t l)
  rw [center, mean i, Int.sub_self, Int.zero_mul] at a
  exact (Int.mul_eq_zero.mp a).resolve_left (by omega)

theorem pairFactor (u : List Ω) (x : ι → Ω → Int) (t : ι → Int)
    (ind : Factors u x) (i j : ι) (ij : i ≠ j) :
    let y := centered x t
    mass u * four u (y i) (y i) (y j) (y j) = sq u (y i)*sq u (y j) := by
  have a := ind i j j j ij ij ij (fun z => (z-t i)^2)
              (fun z => (z-t j)^2) (fun _ => 1) (fun _ => 1)
  simp only [Int.mul_one] at a
  have e : (fun w => (x i w-t i)^2 * (x j w-t j)^2) =
      fun w => (x i w-t i) * (x i w-t i) * (x j w-t j) * (x j w-t j) := by
    funext w
    grind
  rw [e] at a
  exact a

theorem pairEstimate (u : List Ω) (x : ι → Ω → Int) (t : ι → Int) (L : Int)
    (pos : 0 < mass u) (mean : ∀ i, total u (x i) = mass u * t i)
    (range : ∀ i w, 0 ≤ x i w ∧ x i w ≤ L)
    (ind : Factors u x) (i j : ι) (ij : i ≠ j) :
    let y := centered x t
    four u (y i) (y i) (y j) (y j) ≤ mass u * (L*t i) * (L*t j) := by
  let y := centered x t
  change four u (y i) (y i) (y j) (y j) ≤ _
  apply Int.le_of_mul_le_mul_left _ pos
  have a : sq u (y i) ≤ mass u*(L*t i) := varBound u _ _ _ pos (mean i) (range i)
  have b : sq u (y j) ≤ mass u*(L*t j) := varBound u _ _ _ pos (mean j) (range j)
  have c := Int.mul_le_mul_of_nonneg_right a (posSq u (y j))
  have d := Int.mul_le_mul_of_nonneg_left b (Int.le_trans (posSq u (y i)) a)
  have p : mass u * four u (y i) (y i) (y j) (y j) =
           sq u (y i)*sq u (y j) := pairFactor u x t ind i j ij
  rw [p, show mass u * (mass u * (L*t i)*(L*t j)) =
          (mass u*(L*t i))*(mass u*(L*t j)) by grind]
  exact Int.le_trans c d

/-- If X_i = x_i / L and μ = (∑ t_i) / L, this is
    E((∑ X_i - μ)^4) ≤ μ + 3μ² after clearing the denominators.
    The repeated-outcome list permits arbitrary rational probabilities. -/
theorem fourthMoment (u : List Ω) (x : ι → Ω → Int) (t : ι → Int) (L : Int)
    (pos : 0 < mass u) (mean : ∀ i, total u (x i) = mass u * t i)
    (mt : ∀ i, 0 ≤ t i ∧ t i ≤ L)
    (range : ∀ i w, 0 ≤ x i w ∧ x i w ≤ L)
    (ind : Factors u x) (js : List ι) (nd : js.Nodup) :
    let y := sumX (centered x t) js
    total u (fun w => (y w)^4) ≤
        mass u * (L^3 * total js t + 3 * L^2 * (total js t)^2) := by
  let a := centered x t
  let y := sumX a js
  have h := bound u a (fun i => L*t i) L (cancelLone u x t pos mean ind)
    (fun i => fourthOne u _ _ _ pos (mean i) (mt i) (range i))
    (pairEstimate u x t L pos mean range ind) js nd
  have e : (fun w => (y w)^4) = fun w => y w*y w*y w*y w := by
    funext w
    grind
  change total u (fun w => (y w)^4) ≤ _
  rw [e, show mass u * (L^3 * total js t + 3 * L^2 * (total js t)^2) =
            mass u * (L^2 * (L*total js t) + 3 * (L * total js t)^2) by grind]
  rw [scale] at h
  exact h

theorem sumCenter (js : List ι) (x : ι → Ω → Int) (t : ι → Int) (w : Ω) :
    sumX (centered x t) js w = sumX x js w - total js t := by
  induction js with
  | nil => rfl
  | cons i js ih =>
    unfold sumX centered at *
    simp only [total]
    rw [ih]
    omega

theorem fourthIncl (a r : Int) (h : a ≤ -r ∨ r ≤ a) (hr : 0 ≤ r) : r^4 ≤ a^4 := by
  have s : 0 ≤ (a-r)*(a+r) := by
    cases h with
    | inl hl =>
      rw [show (a-r)*(a+r) = (r-a)*(-a-r) by grind]
      exact Int.mul_nonneg (by omega) (by omega)
    | inr hh => exact Int.mul_nonneg (by omega) (by omega)
  have h' := Int.mul_nonneg s (Int.add_nonneg (Int.sq_nonneg a) (Int.sq_nonneg r))
  rw [show (a-r)*(a+r)*(a^2+r^2) = a^4-r^4 by grind] at h'
  omega

def misses (u : List Ω) (y : Ω → Int) (r : Int) :=
  total u (fun w => if y w ≤ -r ∨ r ≤ y w then 1 else 0)

theorem fourthTail (u : List Ω) (x : ι → Ω → Int) (t : ι → Int) (L : Int)
    (pos : 0 < mass u) (mean : ∀ i, total u (x i) = mass u * t i)
    (mt : ∀ i, 0 ≤ t i ∧ t i ≤ L)
    (range : ∀ i w, 0 ≤ x i w ∧ x i w ≤ L)
    (ind : Factors u x) (js : List ι) (nd : js.Nodup) (r : Int) (hr : 0 ≤ r) :
    r^4 * misses u (fun w => sumX x js w-total js t) r ≤
        mass u * (L^3 * total js t + 3 * L^2 * (total js t)^2) := by
  refine Int.le_trans ?_ (fourthMoment u x t L pos mean mt range ind js nd)
  unfold misses
  rw [←scale]
  apply mono
  intro w
  rw [sumCenter]
  split
  · rw [Int.mul_one]
    exact fourthIncl _ _ (by assumption) hr
  · rw [Int.mul_zero]
    have h := Int.sq_nonneg ((sumX x js w-total js t)^2)
    rw [show ((sumX x js w-total js t)^2)^2 = (sumX x js w-total js t)^4 by grind] at h
    exact h

#print axioms mono
#print axioms scale
#print axioms zero
#print axioms four_swap
#print axioms four_turn
#print axioms four_last
#print axioms expand
#print axioms off
#print axioms triple
#print axioms pairBound
#print axioms bound
#print axioms posSq
#print axioms center
#print axioms variance
#print axioms varBound
#print axioms fourthOne
#print axioms cancelLone
#print axioms pairFactor
#print axioms pairEstimate
#print axioms fourthMoment
#print axioms sumCenter
#print axioms fourthIncl
#print axioms fourthTail
end FiniteMoment
