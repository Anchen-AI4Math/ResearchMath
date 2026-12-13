module
import ResearchMath.Computational.FiniteSearch.Cover
open ResearchMath.Search
private def good (n : Nat) := decide (n = 3)
example : check (lists good) [0,1] (.split [0] [1] (.leaf ()) (.leaf ())) = true := by decide
-- Omitted feasible point.
example : check (lists good) [0,1,3] (.split [0] [1] (.leaf ()) (.leaf ())) = false := by decide
-- Spurious child even though both leaves would be rejected.
example : check (lists good) [0,1] (.split [0,2] [1] (.leaf ()) (.leaf ())) = false := by decide
-- Valid cover but an illegal leaf.
example : check (lists good) [0,3] (.split [0] [3] (.leaf ()) (.leaf ())) = false := by decide
