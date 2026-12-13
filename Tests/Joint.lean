module
import ResearchMath
open ResearchMath.Joint
example : expected 4 3 3 2 (false,false) = 0 := by decide
example : expected 5 4 4 4 (false,false) = 1 := by decide
example : (cell ({1,2,3} : Finset ℕ) {1,2} {2,3} (true,false)) = {1} := by decide
example : (cell (∅ : Finset ℕ) ∅ ∅ (false,false)).card = 0 := by decide
