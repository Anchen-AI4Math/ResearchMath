module
import ResearchMath
#check ResearchMath.Joint.card_cell
#check ResearchMath.Joint.relabel
#check ResearchMath.Separation.check_sound
#check ResearchMath.Search.check_sound

example : ResearchMath.Search.check (ResearchMath.Search.lists (fun _ : Nat => false))
    [1] (.leaf ()) = true := by decide
