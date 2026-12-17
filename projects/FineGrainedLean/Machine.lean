import EndStatement
import Reduction

namespace Fine
open EndStatement

/-- Two input bits in cells 0 and 1. Two scratch cells and six output cells. -/
def gadget : List Instr :=
  [.one 2, .sub 3 2 2, .add 4 0 3, .add 5 0 3, .sub 6 2 2,
   .sub 7 2 1, .sub 8 2 2, .add 9 1 3, .accept]

def word (W : Nat) (x : Bool) : BitVec W := BitVec.ofNat W x.toNat

theorem pair_run {W : Nat} (x y : Bool) (m : Int → BitVec W)
    (hx : m 0 = word W x) (hy : m 1 = word W y) :
    ∃ m', exec gadget 9 0 m = some (true,m') ∧
      [m' 4, m' 5, m' 6, m' 7, m' 8, m' 9] = ((red x ++ blue y).map (word W)) ∧
      ∀ i, i < 2 ∨ 9 < i → m' i = m i := by
  refine ⟨_, rfl, ?_, ?_⟩
  · cases x <;> cases y <;> simp [red, blue, hx, hy, word, Bool.toNat]
  · intro i hi
    simp [show i ≠ 2 by omega, show i ≠ 3 by omega, show i ≠ 4 by omega,
      show i ≠ 5 by omega, show i ≠ 6 by omega, show i ≠ 7 by omega,
      show i ≠ 8 by omega, show i ≠ 9 by omega]

theorem timeout {W : Nat} (m : Int → BitVec W) :
    exec gadget 8 0 m = none := by rfl

example : word 0 true = word 0 false := by decide
example : (word 1 true).toInt = -1 := by decide
example : (word 2 true).toInt = 1 := by decide

#print axioms pair_run
#print axioms timeout
end Fine
