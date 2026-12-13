module
import ResearchMath.Computational.FiniteSearch.Cover
open ResearchMath.Search

-- Both possible edge states violate the local test.
example : ¬ ∃ x, (lists (fun b : Bool => b && !b)).valid [true,false] x :=
  check_sound (t := .split [true] [false] (.leaf ()) (.leaf ())) (by decide)

-- Overlapping search intervals for a square root.
example : ¬ ∃ x, (lists (fun n : Nat => decide (n*n = 7))).valid [1,2,3] x :=
  check_sound (t := .split [1,2] [2,3] (.leaf ()) (.leaf ())) (by decide)
