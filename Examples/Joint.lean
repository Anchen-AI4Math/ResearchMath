module
import ResearchMath.Combinatorics.Counting.Joint
open ResearchMath.Joint

-- Relabel two pivot rows of a four-vertex block simultaneously.
example : ∃ e : Fin 4 ≃ Fin 4, ∀ x,
    label {1,2} {2,3} (e x) = label {0,1} {1,2} x :=
  relabel rfl (by decide) (by decide) (by decide)

-- Two survey predicates on a finite population.
example {α : Type} [DecidableEq α] (s : Finset α) (p q : α → Bool) (k : Bool × Bool) :
    (cell s (s.filter fun x => p x) (s.filter fun x => q x) k).card =
      expected s.card (s.filter fun x => p x).card (s.filter fun x => q x).card
        ((s.filter fun x => p x) ∩ (s.filter fun x => q x)).card k := by
  exact card_cell (Finset.filter_subset _ _) (Finset.filter_subset _ _) k
