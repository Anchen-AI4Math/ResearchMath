import Link

/-! Both verdicts return in place of the old halting step. -/
namespace Fine.Encoder.Return
open EndStatement
variable {W : Nat}

def redirect (loc out : Nat → Nat) : Instr → Instr
  | .accept => .bltz (-9) (out 1)
  | .reject => .bltz (-9) (out 0)
  | .bltz i j => .bltz i (loc j)
  | i => i

/-- The fetch hypothesis covers implicit rejections too. A host can implement
    loc by clamping all out-of-range targets to an explicit rejection stub. -/
theorem resume (P H : List Instr) (loc out : Nat → Nat)
    (fetch : ∀ i, H.getD (loc i) .reject = redirect loc out (P.getD i .reject))
    (succPc : ∀ i, P.getD i .reject ≠ .reject → loc (i+1) = loc i + 1)
    (t pc : Nat) (m r : Mem W) (b : Bool)
    (hit : exec P (t+1) pc m = some (b,r)) (miss : exec P t pc m = none)
    (neg : (r (-9)).toInt < 0) (s : Nat) :
    exec H (t+1+s) (loc pc) m = exec H s (out b.toNat) r := by
  induction t generalizing pc m with
  | zero =>
    rw [exec] at hit
    rw [Nat.add_comm 1 s, exec, fetch]
    cases e : P.getD pc .reject <;> simp only [e, redirect, exec] at hit ⊢ <;>
      try contradiction
    all_goals cases hit <;> rw [ite_eq_left neg] <;> rfl
  | succ t ih =>
    rw [exec] at hit miss
    have step := succPc pc (by intro h; rw [h] at miss; contradiction)
    rw [show t+1+1+s = t+1+s+1 by omega, exec, fetch]
    have choose (c : Prop) [Decidable c] (x y : Nat) :
        (if c then loc x else loc y) = loc (if c then x else y) := by
      by_cases h : c <;> simp [h]
    cases e : P.getD pc .reject <;> simp only [e, redirect, ← step, choose] at hit miss ⊢ <;>
      first | contradiction | exact ih _ _ hit miss

/-- Start from [nd, paired bits ..., d, n] with positive n,d.
    Shift the linked program ten places. Re-enter its scanner at 38. -/
def allPairs : List Instr :=
  [.one (-1), .sub (-2) (-1) (-1), .sub (-9) (-2) (-1),
   .add (-3) 0 0, .add (-3) (-3) (-1), .load (-10) (-3),
   .add (-3) (-3) (-1), .load (-13) (-3),
   .sub (-11) (-1) (-1), .sub (-12) (-1) (-1)] ++
  Link.code.map (redirect (fun i => 10 + min i 56) (fun b => if b = 1 then 67 else 68)) ++
  [.bltz (-9) 68, .accept,
   .add (-12) (-12) (-1), .sub (-2) (-12) (-13), .bltz (-2) 38,
   .sub (-12) (-1) (-1), .add (-11) (-11) (-1), .sub (-2) (-11) (-13),
   .bltz (-2) 38, .reject]

def run (xs : List Int) (t : Nat) :=
  (exec allPairs t 0 (loadWords 10 xs)).map Prod.fst

example : allPairs.length = 76 := by decide
example : run [1,0,1,1,1] 66 = some true := by decide +kernel
example : run [1,1,1,1,1] 73 = some false := by decide +kernel
example : run [2,1,1,1,0,1,2] 116 = some true := by decide +kernel
example : run [2,1,1,0,1,1,2] 150 = none := by decide +kernel
example : run [2,1,1,0,1,1,2] 151 = some true := by decide +kernel
example : run [2,1,1,1,1,1,2] 189 = some false := by decide +kernel

-- Incorrect n = 1 silently discards the second blue row.
example : run [2,1,1,1,0,1,1] 92 = some false := by decide +kernel

-- Appending a new instruction changes a former implicit rejection.
example : (exec [.one 1] 2 0 (loadWords 5 [])).map Prod.fst = some false := by decide
example : (exec [.one 1, .accept] 2 0 (loadWords 5 [])).map Prod.fst = some true := by decide

#print axioms resume
end Fine.Encoder.Return
