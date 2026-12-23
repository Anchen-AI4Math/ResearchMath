import Init

/-!
Strict blank-last extensions. A partial row gives each defined column a
positive rank, with zero reserved for blanks. Index 0 in the extension
is an auxiliary row ordered by column. The rank of a defined item is
used only for within-row comparisons. Finite inputs can be padded with
empty rows and never-defined columns. See paper/journal/scope.tex.
-/
namespace TopOrder

abbrev Profile := Nat → Nat → Nat
abbrev Orders := Nat → Nat → Nat → Prop

def RowOrder (p : Nat → Nat → Prop) : Prop :=
  (∀ x, ¬p x x) ∧ (∀ x y z, p x y → p y z → p x z) ∧
    (∀ x y, x ≠ y → p x y ∨ p y x)

def Strict (v : Profile) : Prop :=
  ∀ i a b, v i a ≠ 0 → v i a = v i b → a = b

def Forced (v : Profile) (r x y : Nat) : Prop :=
  v r x ≠ 0 ∧ (v r y = 0 ∨ v r x < v r y)

def Compatible (v : Profile) : Prop :=
  ∀ i j a b, i < j → a < b → Forced v i b a → ¬Forced v j a b

def TM (o : Orders) : Prop :=
  ∀ i j a b, i ≤ j → a < b → o i b a → o j b a

def Extends (v : Profile) (o : Orders) : Prop :=
  ∀ i a b, Forced v i a b → o (i+1) a b

/-- Inherit the order of the previous row between two blank entries.
    This is Algorithm E of Elkind et al. with a fixed initial row. -/
def history (v : Profile) : Orders
  | 0 => fun x y => x < y
  | i+1 => fun x y => Forced v i x y ∨ (v i x = 0 ∧ v i y = 0 ∧ history v i x y)

theorem strictHistory {v : Profile} (hv : Strict v) (i : Nat) :
    RowOrder (history v i) := by
  induction i with
  | zero =>
    simp only [history, RowOrder]
    exact ⟨Nat.lt_irrefl, fun _ _ _ => Nat.lt_trans,
      fun _ _ h => Nat.lt_or_gt_of_ne h⟩
  | succ i ih =>
    obtain ⟨ir, tr, all⟩ := ih
    refine ⟨?_, ?_, ?_⟩
    · intro x
      simp only [history, Forced]
      rintro (bad | ⟨_, _, prev⟩)
      · omega
      · exact ir x prev
    · intro x y z xy yz
      simp only [history, Forced] at xy yz ⊢
      rcases xy with a | ⟨xx, yy, hxy⟩
      · omega
      · rcases yz with b | ⟨_, zz, hyz⟩
        · omega
        · exact Or.inr ⟨xx, zz, tr x y z hxy hyz⟩
    · intro x y ne
      simp only [history, Forced]
      have diff : v i x ≠ 0 → v i x ≠ v i y := fun h eq => ne (hv i x y h eq)
      rcases all x y ne with h | h <;> simp only [h, and_true] <;> omega

theorem extendsHistory (v : Profile) : Extends v (history v) := by
  intro i a b win
  rw [history]
  exact Or.inl win

theorem fromForced {v : Profile} {r a b : Nat}
    (ab : a < b) (win : history v r b a) :
    ∃ k, k < r ∧ Forced v k b a := by
  induction r with
  | zero =>
    rw [history] at win
    exact False.elim (Nat.lt_asymm ab win)
  | succ r ih =>
    rw [history] at win
    rcases win with now | ⟨_, _, prev⟩
    · exact ⟨r, Nat.lt_succ_self _, now⟩
    · obtain ⟨k, kr, old⟩ := ih prev
      exact ⟨k, Nat.lt_succ_of_lt kr, old⟩

theorem monotoneHistory {v : Profile} (hv : Strict v) (compatible : Compatible v) :
    TM (history v) := by
  intro i j a b ij ab win
  induction ij with
  | refl => exact win
  | @step j _ prev =>
    obtain ⟨k, kj, old⟩ := fromForced ab prev
    have ok := compatible k j a b kj ab old
    have diff : v j a ≠ 0 → v j a ≠ v j b :=
      fun h eq => Nat.ne_of_lt ab (hv j a b h eq)
    rw [history]
    simp only [Forced] at ok ⊢
    by_cases ha : v j a = 0
    · by_cases hb : v j b = 0
      · exact Or.inr ⟨hb, ha, prev⟩
      · exact Or.inl ⟨hb, Or.inl ha⟩
    · omega

theorem compatible_iff {v : Profile} (hv : Strict v) :
    Compatible v ↔ ∃ o : Orders, (∀ i, RowOrder (o i)) ∧ TM o ∧ Extends v o := by
  constructor
  · intro h
    exact ⟨history v, strictHistory hv, monotoneHistory hv h, extendsHistory v⟩
  · rintro ⟨o, so, tm, ext⟩ i j a b ij ab first last
    have later := tm (i+1) (j+1) a b (by omega) ab (ext i b a first)
    exact (so (j+1)).1 a ((so (j+1)).2.1 a b a (ext j a b last) later)

#print axioms strictHistory
#print axioms extendsHistory
#print axioms fromForced
#print axioms monotoneHistory
#print axioms compatible_iff
end TopOrder

namespace TopOrder

abbrev Pattern := Nat → Nat → Bool

def DefinedOn (v : Profile) (d : Pattern) : Prop :=
  ∀ i x, d i x = true ↔ v i x ≠ 0

/-- Monotonicity need only be checked on fully defined rectangles. -/
def PartialTM (v : Profile) : Prop :=
  ∀ i j a b, i < j → a < b →
    v i a ≠ 0 → v i b ≠ 0 → v j a ≠ 0 → v j b ≠ 0 →
    v i b < v i a → v j b < v j a

def Cross (d : Pattern) : Prop :=
  ∀ i j a b, i < j → a < b → d i b = true → d j a = true →
    d i a = true ∧ d j b = true

/-- Put one preferred column first wherever it occurs, then use index order. -/
def preferred (d : Pattern) (x i c : Nat) : Nat :=
  if d i c then (if c = x then 1 else c+2) else 0

theorem preferredSpec (d : Pattern) (x : Nat) :
    Strict (preferred d x) ∧ DefinedOn (preferred d x) d ∧ PartialTM (preferred d x) := by
  have avail (i c : Nat) (nz : preferred d x i c ≠ 0) : d i c = true := by
    cases h : d i c with
    | true => rfl
    | false => simp [preferred, h] at nz
  refine ⟨?_, ?_, ?_⟩
  · intro i a b nz eq
    have ha := avail i a nz
    have hb := avail i b (eq ▸ nz)
    simp only [preferred, ha, hb, ↓reduceIte] at eq
    split at eq <;> split at eq <;> omega
  · intro i c
    refine ⟨?_, avail i c⟩
    intro h
    simp only [preferred, h, ↓reduceIte]
    split <;> omega
  · intro i j a b _ _ na nb ma mb win
    simp only [preferred, avail _ _ na, avail _ _ nb, avail _ _ ma, avail _ _ mb,
      ↓reduceIte] at win ⊢
    exact win

theorem cross_iff (d : Pattern) :
    Cross d ↔ ∀ v, Strict v → DefinedOn v d → PartialTM v →
      ∃ o : Orders, (∀ i, RowOrder (o i)) ∧ TM o ∧ Extends v o := by
  constructor
  · intro cross v strict defn partialOrder
    apply (compatible_iff strict).mp
    intro i j a b ij ab win lose
    have nb := win.1
    have ma := lose.1
    obtain ⟨ha, hb⟩ := cross i j a b ij ab ((defn i b).mpr nb) ((defn j a).mpr ma)
    have na := (defn i a).mp ha
    have mb := (defn j b).mp hb
    exact Nat.lt_asymm (partialOrder i j a b ij ab na nb ma mb (win.2.resolve_left na))
      (lose.2.resolve_left mb)
  · intro all i j a b ij ab ib ja
    have ne := Nat.ne_of_lt ab
    have comp : ∀ x, Compatible (preferred d x) := by
      intro x
      obtain ⟨str, defn, part⟩ := preferredSpec d x
      exact (compatible_iff str).mpr (all _ str defn part)
    constructor
    · apply Classical.byContradiction
      intro ia
      have forced := comp a i j a b ij ab
      apply forced
      · simp [Forced, preferred, ia, ib, ne.symm]
      · simp only [Forced, preferred, ja, ne.symm, ↓reduceIte]
        split <;> omega
    · apply Classical.byContradiction
      intro jb
      have forced := comp b i j a b ij ab
      apply forced
      · simp only [Forced, preferred, ib, ne, ↓reduceIte]
        split <;> omega
      · simp [Forced, preferred, ja, jb, ne]

#print axioms preferredSpec
#print axioms cross_iff
end TopOrder
