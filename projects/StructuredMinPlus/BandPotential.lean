import Init

/-!
Clipped rearrangement potential for the fixed-width band solver.
One-based rank coordinates. The proof tracks a full repair, even
when the first exchange changes the minimum used by the second.
-/
namespace BandPotential

def clamp (a c t : Int) := min c (max a t)

theorem mono {a c u v : Int} (le : u ≤ v) : clamp a c u ≤ clamp a c v := by
  unfold clamp
  omega

theorem adjacent (a c u : Int) :
    clamp a c u ≤ clamp a c (u+1) ∧ clamp a c (u+1) ≤ clamp a c u+1 := by
  unfold clamp
  omega

theorem flat {a c u : Int} (out : u < a ∨ c ≤ u) :
    clamp a c u = clamp a c (u+1) := by
  unfold clamp
  omega

theorem swapDifference (i j x y : Int) :
    (i*y+j*x)-(i*x+j*y) = (j-i)*(x-y) := by grind

theorem gain {i j x y : Int} (gap : i<j) (order : y ≤ x) :
    x-y ≤ (i*y+j*x)-(i*x+j*y) := by
  rw [swapDifference]
  have h := Int.mul_le_mul_of_nonneg_right (show 1 ≤ j-i by omega)
    (show 0 ≤ x-y by omega)
  simpa using h

/-- If the extreme keys are interchanged only when inverted, the
    guaranteed gain is at least the positive part of their gap.
    Here x is the earlier bucket's large key. -/
def exchange (a c i j x y : Int) :=
  if y < x then (i*clamp a c y + j*clamp a c x) -
    (i*clamp a c x+j*clamp a c y) else 0

theorem exchangeBound {a c i j x y : Int} (gap : i<j) :
    max 0 (clamp a c x-clamp a c y) ≤ exchange a c i j x y := by
  unfold exchange
  split
  · next h =>
      have e := mono (a:=a) (c:=c) (Int.le_of_lt h)
      have z := gain gap e
      omega
  · next h =>
      have e := mono (a:=a) (c:=c) (show x ≤ y by omega)
      omega

theorem widthOfMiddle {u v b : Int} (first : 1 ≤ b)
    (contained : b ≤ v-u+1) : u ≤ v := by omega

theorem strictInside {a c b x z : Int} (bpos : 0<b) (room : a+b ≤ c)
    (left : a+b ≤ x) (right : z+b ≤ c) (wrong : z<x) :
    clamp a c z < clamp a c x := by
  unfold clamp
  omega

theorem twoGaps {a c b x z u v w : Int}
    (pos : 0 < b) (room : a+b ≤ c)
    (left : a+b ≤ x) (right : z+b ≤ c) (wrong : z<x)
    (middle : b ≤ v-u+1) (updated : w ≤ u) :
    b ≤ max 0 (clamp a c v - clamp a c z) +
      max 0 (clamp a c x - clamp a c w) := by
  have hz := strictInside pos room left right wrong
  have low : a+b ≤ clamp a c x := by unfold clamp; omega
  have high : clamp a c z+b ≤ c := by unfold clamp; omega
  by_cases cut : w < a
  · have hw : clamp a c w = a := by unfold clamp; omega
    omega
  by_cases far : c < v
  · have hv : clamp a c v = c := by unfold clamp; omega
    omega
  have hw : clamp a c w = w := by unfold clamp; omega
  have hv : clamp a c v = v := by unfold clamp; omega
  omega

/-- The two swaps of one repair. u and v are original minimum and
    maximum positions of the middle bucket. w is its new minimum.
    Either exchange can have zero gain. -/
theorem repair {a c b x z u v w i k j : Int} (ik : i < k) (kj : k < j)
    (pos : 0 < b) (room : a+b ≤ c)
    (left : a+b ≤ x) (right : z+b ≤ c) (wrong : z<x)
    (middle : b ≤ v-u+1) (updated : w ≤ u) :
    b ≤ exchange a c k j v z + exchange a c i k x w := by
  exact Int.le_trans (twoGaps pos room left right wrong middle updated)
    (Int.add_le_add (exchangeBound kj) (exchangeBound ik))

theorem disturbance {a c t i j : Int} (i0 : 0 ≤ i) (i4 : i ≤ 4)
    (j0 : 0 ≤ j) (j4 : j ≤ 4) :
    let x := clamp a c (t+1)
    let y := clamp a c t
    (-4 : Int) ≤ (i*y+j*x)-(i*x+j*y) ∧ (i*y+j*x)-(i*x+j*y) ≤ 4 := by
  dsimp
  rw [swapDifference]
  obtain ⟨h,h'⟩ := adjacent a c t
  rcases (show clamp a c (t+1)-clamp a c t = 0 ∨
      clamp a c (t+1)-clamp a c t = 1 by omega) with hz|hz
  · simp [hz]
  · rw [hz, Int.mul_one]
    omega

/-- Potential starts at zero. A visible crossing raises it by at most
    four. A repair consumes at least b. Invisible steps never raise it. -/
inductive Run (b : Int) : Int → Nat → Nat → Prop
  | initial : Run b 0 0 0
  | visible {p q : Int} {s r : Nat} :
      Run b p s r → q ≤ p+4 → Run b q (s+1) r
  | quiet {p q : Int} {s r : Nat} :
      Run b p s r → q ≤ p → Run b q s r
  | fixed {p q : Int} {s r : Nat} :
      Run b p s r → q+b ≤ p → Run b q s (r+1)

theorem account {b p : Int} {s r : Nat} (trace : Run b p s r) :
    p + b*r ≤ 4*s := by
  induction trace with
  | initial => simp
  | visible _ _ ih => omega
  | quiet _ _ ih => omega
  | fixed _ _ ih =>
    rw [Int.natCast_add,Int.natCast_one,Int.mul_add,Int.mul_one]
    omega

theorem charged {b p : Int} {s r : Nat} (trace : Run b p s r) (nonneg : 0 ≤ p) :
    b*r ≤ 4*s := by
  have eq := account trace
  omega

theorem overlap {a a' b r : Int} (p : 0 < b)
    (here : a-2*b ≤ r ∧ r ≤ a+3*b) (there : a'-2*b ≤ r ∧ r ≤ a'+3*b)
    (sep : a+6*b ≤ a') : False := by omega

theorem epochSize {w cnt b : Nat} (window : w ≤ 3*b) (moves : cnt ≤ b) :
    w+2*cnt ≤ 5*b := by omega

theorem shift {q lo old idx bound : Nat} (valid : lo ≤ old) (above : old < q)
    (member : q ≤ old+bound) (inner : idx = q-(old-lo)) :
    1 ≤ idx ∧ idx ≤ bound+lo := by omega

#print axioms mono
#print axioms adjacent
#print axioms flat
#print axioms swapDifference
#print axioms gain
#print axioms exchangeBound
#print axioms widthOfMiddle
#print axioms strictInside
#print axioms twoGaps
#print axioms repair
#print axioms disturbance
#print axioms account
#print axioms charged
#print axioms overlap
#print axioms epochSize
#print axioms shift

end BandPotential
