module
public import Init

@[expose] public section
namespace ResearchMath.Search
universe u v w

/-- The tree supplies the proposed child states, never the proof of coverage. -/
inductive Tree (S : Type u) (L : Type v) where
  | leaf (witness : L)
  | split (left right : S) (a b : Tree S L)

variable {S : Type u} {L : Type v} {X : Type w}

structure Rules (S : Type u) (L : Type v) (X : Type w) where
  valid : S → X → Prop
  branch : S → S → S → Bool
  reject : S → L → Bool
  covers : ∀ s l r, branch s l r = true → ∀ x, valid s x → valid l x ∨ valid r x
  excludes : ∀ s w, reject s w = true → ∀ x, ¬ valid s x

def check (R : Rules S L X) (s : S) : Tree S L → Bool
  | .leaf w => R.reject s w
  | .split l r a b => R.branch s l r && check R l a && check R r b

theorem check_sound {R : Rules S L X} {s : S} {t : Tree S L}
    (ok : check R s t = true) : ¬ ∃ x, R.valid s x := by
  induction t generalizing s with
  | leaf w =>
    rintro ⟨x,hx⟩
    exact R.excludes s w ok x hx
  | split l r a b ih jh =>
    simp only [check, Bool.and_eq_true] at ok
    rintro ⟨x,hx⟩
    cases R.covers s l r ok.1.1 x hx with
    | inl h => exact ih ok.1.2 ⟨x,h⟩
    | inr h => exact jh ok.2 ⟨x,h⟩

/-- Exact union on list membership. Repetition and overlap are harmless. -/
def lists [DecidableEq X] (good : X → Bool) : Rules (List X) Unit X where
  valid s x := x ∈ s ∧ good x = true
  branch s l r := decide ((∀ x ∈ s, x ∈ l ∨ x ∈ r) ∧ (∀ x ∈ l, x ∈ s) ∧ ∀ x ∈ r, x ∈ s)
  reject s _ := decide (∀ x ∈ s, good x = false)
  covers := by
    intro s l r h x hx
    exact ((of_decide_eq_true h).1 x hx.1).imp (fun hl => ⟨hl,hx.2⟩) (fun hr => ⟨hr,hx.2⟩)
  excludes := by
    intro s w h x hx
    have bad := of_decide_eq_true h x hx.1
    exact Bool.false_ne_true (bad.symm.trans hx.2)

end ResearchMath.Search
