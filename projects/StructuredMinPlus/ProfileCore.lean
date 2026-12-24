import Init

/-!
For an abstract sorted row, cnt v is the number of original keys ≤ v.
Key labels are positive natural numbers. lo and hi are the positions h
and n-h, a and b the keys at lo and hi+1. The same representation can
describe full rows in exact mode, when the endpoint data are ignored.
The oracle answering true row ranks is outside this model.
-/
namespace ProfileCore

inductive Mode
  | live | low | high | exact
  deriving DecidableEq

structure Row where
  cnt : Nat → Nat
  mono : ∀ {x y}, x ≤ y → cnt x ≤ cnt y
  lo : Nat
  hi : Nat
  ordered : lo ≤ hi
  a : Nat
  b : Nat
  first : ∀ x, a ≤ x ↔ lo ≤ cnt x
  last : ∀ x, b ≤ x ↔ hi < cnt x
  mode : Mode

def lower (r : Row) (x : Nat) : Nat :=
  if r.a ≤ x ∧ x < r.b then r.hi else r.cnt x

def upper (r : Row) (x : Nat) : Nat :=
  if r.a ≤ x ∧ x < r.b then r.lo else r.cnt x

def view (lowFill : Bool) (r : Row) (x : Nat) : Nat :=
  match r.mode with
  | .live => if lowFill then lower r x else upper r x
  | .low => lower r x
  | .high => upper r x
  | .exact => r.cnt x

def Safe (x : Nat) (r : Row) : Prop :=
  (r.mode = .low → x < r.a) ∧ (r.mode = .high → r.b ≤ x)

def Width (w : Nat) (r : Row) : Prop := r.mode = .live → r.hi = r.lo + w

def bit (P : Prop) [Decidable P] := if P then 1 else 0

theorem bitMono {P Q : Prop} [Decidable P] [Decidable Q] (h : P → Q) :
    bit P ≤ bit Q := by
  by_cases p : P
  · simp [bit, p, h p]
  · simp [bit, p]

def cross (x : Nat) (r : Row) : Nat :=
  bit (r.mode = .live ∧ r.a ≤ x ∧ x < r.b)
def enter (l x : Nat) (r : Row) : Nat :=
  bit (r.mode = .live ∧ l < r.a ∧ r.a ≤ x)
def leave (x y : Nat) (r : Row) : Nat :=
  bit (r.mode = .live ∧ x < r.b ∧ r.b ≤ y)

variable {r : Row} {x y l u w k : Nat}

theorem endpoints (r : Row) : r.a ≤ r.b := by
  have f := r.first r.b
  have t := (r.last r.b).mp (Nat.le_refl _)
  have h := r.ordered
  exact f.mpr (by omega)

theorem between (r : Row) (x : Nat) : r.a ≤ x ∧ x < r.b ↔
    r.lo ≤ r.cnt x ∧ r.cnt x ≤ r.hi := by
  rw [r.first, ← Nat.not_le, r.last, Nat.not_lt]

theorem lowerMono (r : Row) (xy : x ≤ y) : lower r x ≤ lower r y := by
  have m := r.mono xy
  have f := r.first y
  have t := r.last y
  have s := between r y
  unfold lower
  split <;> split <;> omega

theorem upperMono (r : Row) (xy : x ≤ y) : upper r x ≤ upper r y := by
  have m := r.mono xy
  have f := r.first x
  have t := r.last x
  have s := between r x
  unfold upper
  split <;> split <;> omega

theorem viewMono (r : Row) (d : Bool) (xy : x ≤ y) : view d r x ≤ view d r y := by
  have h := lowerMono r xy
  have g := upperMono r xy
  have a := r.mono xy
  cases d <;> cases hr : r.mode <;> simp [view, hr] <;> omega

theorem noSpurious (r : Row) (d : Bool) (e : r.cnt x = r.cnt y) :
    view d r x = view d r y := by
  have a : lower r x = lower r y := by
    simp only [lower, between, e]
  have b : upper r x = upper r y := by
    simp only [upper, between, e]
  cases d <;> cases hr : r.mode <;> simp [view, hr, a, b, e]

theorem frozen (safe : Safe x r) (stop : r.mode ≠ .live) (d : Bool) :
    view d r x = r.cnt x := by
  obtain ⟨a,b⟩ := safe
  cases hr : r.mode with
  | live => exact False.elim (stop hr)
  | exact => simp [view, hr]
  | low => simp [view, hr, lower, Nat.not_le.mpr (a hr)]
  | high => simp [view, hr, upper, Nat.not_lt.mpr (b hr)]

theorem upperLeft (safe : Safe x r) (yx : y ≤ x) : view false r y ≤ r.cnt y := by
  have h : upper r y ≤ r.cnt y := by
    unfold upper
    split
    · rename_i p
      exact ((between r y).mp p).1
    · exact Nat.le_refl _
  cases hr : r.mode with
  | low => simp [view, hr, lower, Nat.not_le.mpr (Nat.lt_of_le_of_lt yx (safe.1 hr))]
  | _ => simp [view, hr, h]

theorem discrepancy (safe : Safe x r) (width : Width w r) :
    r.cnt x ≤ view true r x ∧ view true r x ≤ r.cnt x + w * cross x r ∧
    view false r x ≤ r.cnt x ∧ r.cnt x ≤ view false r x + w * cross x r := by
  by_cases live : r.mode = .live
  · have eq := width live
    by_cases h : r.a ≤ x ∧ x < r.b
    · have z := (between r x).mp h
      simp [view, lower, upper, cross, bit, live, h] <;> omega
    · simp [view, lower, upper, cross, bit, live, h]
  · simp [frozen safe live]

theorem lowerJump (width : Width w r) (lx : l ≤ x) :
    view true r l + w * enter l x r ≤ view true r x := by
  by_cases h : r.mode = .live ∧ l < r.a ∧ r.a ≤ x
  · have e := width h.1
    have f := r.first l
    have t := r.last x
    have one : enter l x r = 1 := by simp [enter, bit, h.1, h.2.1, h.2.2]
    rw [one, Nat.mul_one]
    simp only [view, h.1, ite_true, lower]
    split <;> split <;> omega
  · simpa [enter, bit, h] using viewMono r true lx

theorem upperJump (width : Width w r) (xy : x ≤ y) :
    view false r x + w * leave x y r ≤ view false r y := by
  by_cases h : r.mode = .live ∧ x < r.b ∧ r.b ≤ y
  · have e := width h.1
    have f := r.first x
    have t := r.last y
    have one : leave x y r = 1 := by simp [leave, bit, h.1, h.2.1, h.2.2]
    rw [one, Nat.mul_one]
    simp only [view, h.1, Bool.false_eq_true, ite_false, upper]
    split <;> split <;> omega
  · simpa [leave, bit, h] using viewMono r false xy

def total (rs : List Row) (f : Row → Nat) : Nat := (rs.map f).sum

variable {rs : List Row} {f g : Row → Nat}

theorem sumMono (h : ∀ r ∈ rs, f r ≤ g r) : total rs f ≤ total rs g := by
  induction rs with
  | nil => exact Nat.le_refl _
  | cons a as ih =>
    simp only [total, List.map_cons, List.sum_cons]
    exact Nat.add_le_add (h a (by simp)) (ih (fun r hr => h r (by simp [hr])))

theorem sumEqual (h : ∀ r ∈ rs, f r = g r) : total rs f = total rs g :=
  Nat.le_antisymm (sumMono (fun r hr => Nat.le_of_eq (h r hr)))
    (sumMono (fun r hr => Nat.le_of_eq (h r hr).symm))

theorem sumAdd (rs : List Row) (f g : Row → Nat) :
    total rs (fun r => f r + g r) = total rs f + total rs g := by
  induction rs with
  | nil => rfl
  | cons a as ih =>
    simp only [total, List.map_cons, List.sum_cons] at ih ⊢
    omega

theorem sumMul (rs : List Row) (w : Nat) (f : Row → Nat) :
    total rs (fun r => w * f r) = w * total rs f := by
  induction rs with
  | nil => simp [total]
  | cons a as ih =>
    simp only [total, List.map_cons, List.sum_cons, Nat.mul_add] at ih ⊢
    rw [ih]

theorem sumStep (d : Row → Nat) (h : ∀ r ∈ rs, f r + w * d r ≤ g r) :
    total rs f + w * total rs d ≤ total rs g := by
  rw [← sumMul, ← sumAdd]
  exact sumMono h

theorem sumError (d : Row → Nat) (h : ∀ r ∈ rs, f r ≤ g r + w * d r) :
    total rs f ≤ total rs g + w * total rs d := by
  rw [← sumMul, ← sumAdd]
  exact sumMono h

def actual (rs : List Row) (x : Nat) := total rs (fun r => r.cnt x)
def through (rs : List Row) (d : Bool) (x : Nat) := total rs (fun r => view d r x)

def AtRank (F : Nat → Nat) (k x : Nat) := F (x-1) < k ∧ k ≤ F x

theorem throughMono (rs : List Row) (d : Bool) (xy : x ≤ y) :
    through rs d x ≤ through rs d y :=
  sumMono (fun r _ => viewMono r d xy)

theorem orderKey {F : Nat → Nat} (m : ∀ {a b}, a ≤ b → F a ≤ F b)
    (lt : F x < k) (ge : k ≤ F y) : x < y := by
  apply Nat.lt_of_not_ge
  intro yx
  exact Nat.not_le_of_gt lt (Nat.le_trans ge (m yx))

theorem uniqueKey {F : Nat → Nat} (m : ∀ {a b}, a ≤ b → F a ≤ F b)
    (h : AtRank F k x) (g : AtRank F k y) : x = y := by
  have a := orderKey m h.1 g.2
  have b := orderKey m g.1 h.2
  omega

theorem lowerBounds (safe : ∀ r ∈ rs, Safe x r) (width : ∀ r ∈ rs, Width w r) :
    actual rs x ≤ through rs true x ∧
    through rs true x ≤ actual rs x + w * total rs (cross x) := by
  constructor
  · exact sumMono (fun r hr => (discrepancy (safe r hr) (width r hr)).1)
  · exact sumError _ (fun r hr => (discrepancy (safe r hr) (width r hr)).2.1)

theorem upperBounds (safe : ∀ r ∈ rs, Safe x r) (width : ∀ r ∈ rs, Width w r) :
    through rs false (x-1) ≤ actual rs (x-1) ∧
    actual rs x ≤ through rs false x + w * total rs (cross x) := by
  constructor
  · exact sumMono (fun r hr => upperLeft (safe r hr) (Nat.sub_le _ _))
  · exact sumError _ (fun r hr => (discrepancy (safe r hr) (width r hr)).2.2.2)

/-- The two pivots enclose the original key. Counts use the same weights
    at active rows, even if the older frozen rows have different widths. -/
theorem enclose (safe : ∀ r ∈ rs, Safe x r) (width : ∀ r ∈ rs, Width w r)
    (rank : AtRank (actual rs) k x) (low : AtRank (through rs true) k l)
    (high : AtRank (through rs false) k u) : l ≤ x ∧ x ≤ u := by
  have le := Nat.le_trans rank.2 (lowerBounds safe width).1
  have lt := Nat.lt_of_le_of_lt (upperBounds safe width).1 rank.1
  have a := orderKey (fun h => throughMono rs true h) low.1 le
  have b := orderKey (fun h => throughMono rs false h) lt high.2
  omega

theorem fewLeft (pos : 0 < w) (safe : ∀ r ∈ rs, Safe x r)
    (width : ∀ r ∈ rs, Width w r) (eq : actual rs x = k)
    (lx : l ≤ x) (kl : k ≤ through rs true l) :
    total rs (enter l x) ≤ total rs (cross x) := by
  have a : through rs true l + w * total rs (enter l x) ≤ through rs true x :=
    sumStep _ (fun r hr => lowerJump (width r hr) lx)
  have b := (lowerBounds safe width).2
  apply Nat.le_of_mul_le_mul_left _ pos
  omega

theorem fewRight (pos : 0 < w) (safe : ∀ r ∈ rs, Safe x r)
    (width : ∀ r ∈ rs, Width w r) (eq : actual rs x = k)
    (uk : through rs false (u-1) < k) :
    total rs (leave x (u-1)) ≤ total rs (cross x) := by
  by_cases xu : x ≤ u-1
  · have a : through rs false x + w * total rs (leave x (u-1)) ≤ through rs false (u-1) :=
      sumStep _ (fun r hr => upperJump (width r hr) xu)
    have b := (upperBounds safe width).2
    apply Nat.le_of_mul_le_mul_left _ pos
    omega
  · apply sumMono
    intro r _
    have h : ¬ (r.mode = .live ∧ x < r.b ∧ r.b ≤ u-1) := by omega
    simp [leave, bit, h]

/-- A total preorder on a finite list has a last selected element, if
    any element is selected. No uniqueness of row keys is used here. -/
theorem lastChosen (rs : List Row) (s : Row → Prop) [DecidablePred s]
    (rel : Row → Row → Prop) [DecidableRel rel]
    (compare : ∀ a b, rel a b ∨ rel b a)
    (trans : ∀ {a b c}, rel a b → rel b c → rel a c) :
    (∀ r ∈ rs, ¬s r) ∨
    (∃ r ∈ rs, s r ∧ ∀ t ∈ rs, s t → rel t r) := by
  induction rs with
  | nil => simp
  | cons a as ih =>
    by_cases ha : s a
    · right
      have aa : rel a a := (compare a a).elim id id
      rcases ih with none | ⟨b,hb,sb,last⟩
      · refine ⟨a, by simp, ha, ?_⟩
        intro t ht st
        rcases List.mem_cons.mp ht with h|h
        · exact h ▸ aa
        · exact (none t h st).elim
      · rcases compare a b with h|h
        · refine ⟨b, by simp [hb], sb, ?_⟩
          intro t ht st
          rcases List.mem_cons.mp ht with e|e
          · exact e ▸ h
          · exact last t e st
        · refine ⟨a, by simp, ha, ?_⟩
          intro t ht st
          rcases List.mem_cons.mp ht with e|e
          · exact e ▸ aa
          · exact trans (last t e st) h
    · rcases ih with none | ⟨b,hb,sb,last⟩
      · left
        simpa [ha] using none
      · right
        refine ⟨b, by simp [hb], sb, ?_⟩
        intro t ht st
        rcases List.mem_cons.mp ht with e|e
        · exact (ha (e ▸ st)).elim
        · exact last t e st

theorem sumZero (h : ∀ r ∈ rs, f r = 0) : total rs f = 0 := by
  induction rs with
  | nil => rfl
  | cons a as ih =>
    have e := ih (fun r hr => h r (by simp [hr]))
    simp [total, h a (by simp)] at e ⊢
    exact e

variable {c : Nat}

theorem prefixCap (rs : List Row) (c : Nat) (s : Row → Prop) [DecidablePred s]
    (rel : Row → Row → Prop) [DecidableRel rel]
    (compare : ∀ a b, rel a b ∨ rel b a)
    (trans : ∀ {a b d}, rel a b → rel b d → rel a d)
    (bound : ∀ r ∈ rs, s r → total rs (fun q => bit (s q ∧ rel q r)) ≤ c) :
    total rs (fun r => bit (s r)) ≤ c := by
  rcases lastChosen rs s rel compare trans with none | ⟨r,hr,sr,last⟩
  · rw [sumZero (fun r hr => by simp [bit, none r hr])]
    exact Nat.zero_le _
  · refine Nat.le_trans (sumMono ?_) (bound r hr sr)
    intro t ht
    by_cases st : s t
    · simp [bit, st, last t ht st]
    · simp [bit, st]

def rightRank (u b : Nat) (r : Row) : Nat :=
  bit (r.mode = .live ∧ b ≤ r.b ∧ r.b < u)

def L (rs : List Row) (l c : Nat) (r : Row) :=
  r.a ≤ l ∨ total rs (enter l r.a) ≤ c

def R (rs : List Row) (u c : Nat) (r : Row) :=
  u ≤ r.b ∨ total rs (rightRank u r.b) ≤ c

instance (rs : List Row) (l c : Nat) (r : Row) : Decidable (L rs l c r) := by
  unfold L
  infer_instance

instance (rs : List Row) (u c : Nat) (r : Row) : Decidable (R rs u c r) := by
  unfold R
  infer_instance

theorem safeLeft (few : total rs (enter l x) ≤ c) (out : ¬ L rs l c r) :
    x < r.a := by
  apply Nat.lt_of_not_ge
  intro ax
  apply out
  right
  refine Nat.le_trans (sumMono ?_) few
  intro t _
  exact bitMono (fun h => ⟨h.1, h.2.1, Nat.le_trans h.2.2 ax⟩)

theorem safeRight (few : total rs (leave x (u-1)) ≤ c) (out : ¬ R rs u c r) :
    r.b ≤ x := by
  apply Nat.le_of_not_gt
  intro xb
  apply out
  right
  refine Nat.le_trans (sumMono ?_) few
  intro t _
  apply bitMono
  rintro ⟨e,tb,tu⟩
  exact ⟨e, by omega, by omega⟩

def extraL (rs : List Row) (l c : Nat) (r : Row) :=
  r.mode = .live ∧ l < r.a ∧ total rs (enter l r.a) ≤ c

def extraR (rs : List Row) (u c : Nat) (r : Row) :=
  r.mode = .live ∧ r.b < u ∧ total rs (rightRank u r.b) ≤ c

instance (rs : List Row) (l c : Nat) (r : Row) : Decidable (extraL rs l c r) := by
  unfold extraL
  infer_instance

instance (rs : List Row) (u c : Nat) (r : Row) : Decidable (extraR rs u c r) := by
  unfold extraR
  infer_instance

theorem extraLeftCap (rs : List Row) (l c : Nat) :
    total rs (fun r => bit (extraL rs l c r)) ≤ c := by
  apply prefixCap rs c _ (fun t r => t.a ≤ r.a) (fun t r => Nat.le_total t.a r.a)
    (fun e f => Nat.le_trans e f)
  intro r _ h
  refine Nat.le_trans (sumMono ?_) h.2.2
  intro t _
  exact bitMono (fun h => ⟨h.1.1, h.1.2.1, h.2⟩)

theorem extraRightCap (rs : List Row) (u c : Nat) :
    total rs (fun r => bit (extraR rs u c r)) ≤ c := by
  apply prefixCap rs c _ (fun t r => r.b ≤ t.b) (fun t r => Nat.le_total r.b t.b)
    (fun e f => Nat.le_trans f e)
  intro r _ h
  refine Nat.le_trans (sumMono ?_) h.2.2
  intro t _
  exact bitMono (fun h => ⟨h.1.1, h.2, h.1.2.1⟩)

def kept (rs : List Row) (l u c : Nat) (r : Row) :=
  bit (r.mode = .live ∧ L rs l c r ∧ R rs u c r)

def atUpper (u : Nat) (r : Row) := bit (r.mode = .live ∧ r.b = u)

theorem chargeKept (rs : List Row) (lx : l ≤ x) (xu : x ≤ u) (c : Nat) (r : Row) :
    kept rs l u c r ≤ cross x r + bit (extraL rs l c r) +
      bit (extraR rs u c r) + atUpper u r := by
  by_cases h : r.mode = .live ∧ L rs l c r ∧ R rs u c r
  · have a := h.1
    have b := h.2.1
    have d := h.2.2
    unfold L at b
    unfold R at d
    have e : kept rs l u c r = 1 := by simp [kept, bit, a, h.2.1, h.2.2]
    rw [e]
    by_cases k : x < r.a
    · have j : extraL rs l c r := ⟨a, by omega, by omega⟩
      have t : bit (extraL rs l c r) = 1 := by simp [bit, j]
      omega
    by_cases g : x < r.b
    · have j : cross x r = 1 := by simp [cross, bit, a, Nat.le_of_not_gt k, g]
      omega
    by_cases eq : r.b = u
    · have j : atUpper u r = 1 := by simp [atUpper, bit, a, eq]
      omega
    · have j : extraR rs u c r := ⟨a, by omega, by omega⟩
      have t : bit (extraR rs u c r) = 1 := by simp [bit, j]
      omega
  · simp [kept, bit, h]

/-- Distinctness is needed here only for a unit bound on the true jump. -/
theorem uniqueBoundary (pos : 0 < u)
    (jump : actual rs u ≤ actual rs (u-1) + 1) : total rs (atUpper u) ≤ 1 := by
  have bound : actual rs (u-1) + total rs (atUpper u) ≤ actual rs u := by
    unfold actual
    rw [← sumAdd]
    apply sumMono
    intro r _
    by_cases b : r.mode = .live ∧ r.b = u
    · have m := r.last (u-1)
      have n := r.last u
      have e := b.2
      have h : atUpper u r = 1 := by simp [atUpper, bit, b.1, b.2]
      rw [h]
      omega
    · simpa [atUpper, bit, b] using r.mono (Nat.sub_le u 1)
  omega

theorem survivors (lx : l ≤ x) (xu : x ≤ u) (few : total rs (cross x) ≤ c)
    (unit : total rs (atUpper u) ≤ 1) : total rs (kept rs l u c) ≤ 3*c+1 := by
  have a := sumMono (rs := rs) (fun r _ => chargeKept rs lx xu c r)
  rw [sumAdd, sumAdd, sumAdd] at a
  have b := extraLeftCap rs l c
  have d := extraRightCap rs u c
  omega

/-- A complete one-scale guarantee for the two cutoffs and the cap. -/
theorem safePrune (safe : ∀ r ∈ rs, Safe x r) (width : ∀ r ∈ rs, Width w r)
    (pos : 0 < w) (px : 0 < x) (rank : AtRank (actual rs) k x)
    (eq : actual rs x = k) (low : AtRank (through rs true) k l)
    (high : AtRank (through rs false) k u)
    (few : total rs (cross x) ≤ c) (jump : actual rs u ≤ actual rs (u-1) + 1) :
    l ≤ x ∧ x ≤ u ∧ total rs (kept rs l u c) ≤ 3*c+1 ∧
      ∀ r : Row, (¬ L rs l c r → x < r.a) ∧ (¬ R rs u c r → r.b ≤ x) ∧
        (L rs l c r ∨ R rs u c r) := by
  obtain ⟨lx,xu⟩ := enclose safe width rank low high
  have a := Nat.le_trans (fewLeft pos safe width eq lx low.2) few
  have b := Nat.le_trans (fewRight pos safe width eq high.1) few
  have d := uniqueBoundary (Nat.lt_of_lt_of_le px xu) jump
  refine ⟨lx, xu, survivors lx xu few d, ?_⟩
  intro r
  refine ⟨safeLeft a, safeRight b, ?_⟩
  by_cases g : L rs l c r
  · exact Or.inl g
  · right
    apply Decidable.byContradiction
    intro h
    have p := safeLeft a g
    have q := safeRight b h
    have e := endpoints r
    omega

theorem rigid (mono : ∀ r ∈ rs, f r ≤ g r) (eq : total rs f = total rs g) :
    ∀ r ∈ rs, f r = g r := by
  induction rs with
  | nil => simp
  | cons a as ih =>
    have h := mono a (by simp)
    have m : ∀ r ∈ as, f r ≤ g r := fun r hr => mono r (by simp [hr])
    have sub := sumMono m
    have e : f a + total as f = g a + total as g := by simpa [total] using eq
    intro r hr
    rcases List.mem_cons.mp hr with rfl|hr
    · omega
    · exact ih m (by omega) r hr

theorem flat (d : Bool) (xy : x ≤ y) (eq : actual rs x = actual rs y) :
    through rs d x = through rs d y := by
  have h := rigid (fun r _ => r.mono xy) eq
  exact sumEqual (fun r hr => noSpurious r d (h r hr))

theorem finalCounts (d : Bool) (stop : ∀ r ∈ rs, r.mode ≠ .live)
    (safe : ∀ r ∈ rs, Safe x r) : through rs d x = actual rs x :=
  sumEqual (fun r hr => frozen (safe r hr) (stop r hr) d)

/-- Even a run using an incorrect guess can only accept a true order
    statistic. Each reported inclusive row count is individually exact. -/
theorem certified (d : Bool) (stop : ∀ r ∈ rs, r.mode ≠ .live)
    (safe : ∀ r ∈ rs, Safe y r) (found : AtRank (through rs d) k y)
    (check : through rs d y = k) :
    AtRank (actual rs) k y ∧ actual rs y = k ∧
      ∀ r ∈ rs, view d r y = r.cnt y := by
  have eq := finalCounts d stop safe
  have last : actual rs y = k := eq.symm.trans check
  refine ⟨⟨?_, Nat.le_of_eq last.symm⟩, last, fun r hr => frozen (safe r hr) (stop r hr) d⟩
  have m : actual rs (y-1) ≤ actual rs y := sumMono (fun r _ => r.mono (Nat.sub_le y 1))
  apply Nat.lt_of_not_ge
  intro h
  have t := flat d (Nat.sub_le y 1) (rs := rs) (by omega)
  have g := found.1
  omega

theorem guaranteed (stop : ∀ r ∈ rs, r.mode ≠ .live)
    (safe : ∀ r ∈ rs, Safe x r) (rank : AtRank (actual rs) k x)
    (eq : actual rs x = k) (found : AtRank (through rs false) k y) :
    y = x ∧ through rs false y = k := by
  have h := finalCounts false stop safe
  have lt : through rs false (x-1) ≤ actual rs (x-1) :=
    sumMono (fun r hr => upperLeft (safe r hr) (Nat.sub_le _ _))
  have m := Nat.lt_of_le_of_lt lt rank.1
  have atX : AtRank (through rs false) k x := ⟨m, Nat.le_of_eq (h.trans eq).symm⟩
  have z := uniqueKey (fun xy => throughMono rs false xy) found atX
  exact ⟨z, by rw [z, h, eq]⟩

/-- Contributions in an active row agree with the two-sided depth test. -/
theorem depthTest {n h : Nat} (live : r.mode = .live) (lo : r.lo = h)
    (hi : r.hi + h = n) (positive : 0 < h) :
    cross x r = bit (h ≤ min (r.cnt x) (n-r.cnt x)) := by
  have d : (r.a ≤ x ∧ x < r.b) ↔ (h ≤ min (r.cnt x) (n-r.cnt x)) := by
    rw [between]
    omega
  simp [cross, live, d]

/-- Integer version of the active budget after a guessed upper bound. -/
theorem budget {p h c U : Nat}
    (profile : h * (p*p) ≤ U) (cut : U < h * ((c+1)*(c+1))) : p ≤ c := by
  apply Nat.le_of_not_gt
  intro gt
  have h1 : c+1 ≤ p := gt
  have q := Nat.mul_le_mul_left h (Nat.mul_le_mul h1 h1)
  omega

/-- A batch at depth in (h,2h] contains r rows and has rank sum K.
    The premises concern only earlier caps, also available on a failed run. -/
theorem batchMass {r b h U K : Nat} (cap : r ≤ 3*b+1)
    (sum : K ≤ 2*h*r) (scale : h*(b*b) ≤ U) :
    r*K ≤ 32*U + 2*h := by
  by_cases zero : b = 0
  · have one : r ≤ 1 := by omega
    have t := Nat.mul_le_mul_left (2*h) one
    have s := Nat.mul_le_mul_right K one
    simp at t s
    omega
  · have e : r ≤ 4*b := by omega
    have s := Nat.mul_le_mul_left r sum
    have t := Nat.mul_le_mul e (Nat.mul_le_mul_left (2*h) e)
    have eq : 4*b*(2*h*(4*b)) = 32*(h*(b*b)) := by
      rw [show (32 : Nat) = 4*2*4 from rfl]
      simp only [Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]
    rw [eq] at t
    omega

/-- high and low are the sums of retained upper cutoffs and discarded
    low lengths, measured in the current intervals before shrinking. -/
theorem shrink {N rank E W low high C : Nat} (blocks : 8*E ≤ N)
    (largest : 8*(W-1) ≤ N) (long : 8 < N)
    (before : rank ≤ low + E + W)
    (last : C < rank + W)
    (after : high ≤ C + E) :
    4*(high-low) ≤ 3*N := by omega

/- Rectangles can have different widths. All discrepancies and jump
   charges are summed on the entire collection before restricting to a
   group. A group's order agrees with the global order of list indices. -/

def gap (r : Row) := r.hi - r.lo
def weighted (rs : List Row) (f : Row → Nat) := total rs (fun r => gap r * f r)

theorem ownGap (r : Row) : Width (gap r) r := by
  intro _
  have h := r.ordered
  unfold gap
  omega

theorem subTotal {ts : List Row} (sub : ts.Sublist rs) (f : Row → Nat) :
    total ts f ≤ total rs f := by
  induction sub with
  | slnil => exact Nat.le_refl _
  | cons _ _ ih =>
    simp only [total, List.map_cons, List.sum_cons] at ih ⊢
    omega
  | cons_cons _ _ ih =>
    simp only [total, List.map_cons, List.sum_cons] at ih ⊢
    omega

theorem gapCounts (safe : ∀ r ∈ rs, Safe x r) :
    actual rs x ≤ through rs true x ∧
    through rs true x ≤ actual rs x + weighted rs (cross x) ∧
    actual rs x ≤ through rs false x + weighted rs (cross x) := by
  refine ⟨sumMono (fun r hr => (discrepancy (safe r hr) (ownGap r)).1), ?_, ?_⟩
  · unfold through actual weighted
    rw [← sumAdd]
    exact sumMono (fun r hr => (discrepancy (safe r hr) (ownGap r)).2.1)
  · unfold through actual weighted
    rw [← sumAdd]
    exact sumMono (fun r hr => (discrepancy (safe r hr) (ownGap r)).2.2.2)

theorem gapEnclosure (safe : ∀ r ∈ rs, Safe x r)
    (rank : AtRank (actual rs) k x) (low : AtRank (through rs true) k l)
    (high : AtRank (through rs false) k u) : l ≤ x ∧ x ≤ u := by
  have le := Nat.le_trans rank.2 (gapCounts safe).1
  have lt : through rs false (x-1) < k :=
    Nat.lt_of_le_of_lt (sumMono (fun r hr => upperLeft (safe r hr) (Nat.sub_le _ _))) rank.1
  have a := orderKey (fun h => throughMono rs true h) low.1 le
  have b := orderKey (fun h => throughMono rs false h) lt high.2
  omega

theorem gapJumps (safe : ∀ r ∈ rs, Safe x r) (eq : actual rs x = k)
    (lx : l ≤ x) (kl : k ≤ through rs true l) (uk : through rs false (u-1) < k) :
    weighted rs (enter l x) ≤ weighted rs (cross x) ∧
    weighted rs (leave x (u-1)) ≤ weighted rs (cross x) := by
  obtain ⟨_,e,f⟩ := gapCounts safe
  constructor
  · have a : through rs true l + weighted rs (enter l x) ≤ through rs true x := by
      unfold through weighted
      rw [← sumAdd]
      exact sumMono (fun r _ => lowerJump (ownGap r) lx)
    omega
  · by_cases xu : x ≤ u-1
    · have a : through rs false x + weighted rs (leave x (u-1)) ≤ through rs false (u-1) := by
        unfold through weighted
        rw [← sumAdd]
        exact sumMono (fun r _ => upperJump (ownGap r) xu)
      omega
    · apply sumMono
      intro r _
      have h : ¬ (r.mode = .live ∧ x < r.b ∧ r.b ≤ u-1) := by omega
      simp [leave, bit, h]

variable {ts : List Row} {E W : Nat}

theorem groupExtract (sub : ts.Sublist rs) (wide : ∀ r ∈ ts, W ≤ gap r)
    (pos : 0 < W) (bound : weighted rs f ≤ E) : total ts f ≤ E/W := by
  refine (Nat.le_div_iff_mul_le pos).mpr ?_
  rw [Nat.mul_comm, ← sumMul]
  apply Nat.le_trans _ bound
  apply Nat.le_trans _ (subTotal sub (fun r => gap r * f r))
  exact sumMono (fun r hr => Nat.mul_le_mul_right _ (wide r hr))

/-- A sufficient global budget on the weighted crossings gives safety
    and a cap for any group of width at least W. -/
theorem safeGroup (sub : ts.Sublist rs) (wide : ∀ r ∈ ts, W ≤ gap r)
    (pos : 0 < W) (safe : ∀ r ∈ rs, Safe x r) (px : 0 < x)
    (rank : AtRank (actual rs) k x) (eq : actual rs x = k)
    (low : AtRank (through rs true) k l) (high : AtRank (through rs false) k u)
    (bound : weighted rs (cross x) ≤ E) (jump : actual rs u ≤ actual rs (u-1) + 1) :
    l ≤ x ∧ x ≤ u ∧ total ts (kept ts l u (E/W)) ≤ 3*(E/W)+1 ∧
      ∀ r : Row, (¬ L ts l (E/W) r → x < r.a) ∧ (¬ R ts u (E/W) r → r.b ≤ x) ∧
        (L ts l (E/W) r ∨ R ts u (E/W) r) := by
  obtain ⟨lx,xu⟩ := gapEnclosure safe rank low high
  obtain ⟨j1,j2⟩ := gapJumps safe eq lx low.2 high.1
  have a := groupExtract sub wide pos (Nat.le_trans j1 bound)
  have b := groupExtract sub wide pos (Nat.le_trans j2 bound)
  have d := Nat.le_trans (subTotal sub _) (uniqueBoundary (Nat.lt_of_lt_of_le px xu) jump)
  refine ⟨lx, xu, survivors lx xu (groupExtract sub wide pos bound) d, ?_⟩
  intro r
  refine ⟨safeLeft a, safeRight b, ?_⟩
  by_cases g : L ts l (E/W) r
  · exact Or.inl g
  · right
    apply Decidable.byContradiction
    intro h
    have p := safeLeft a g
    have q := safeRight b h
    have e := endpoints r
    omega

structure Bin where
  rows : List Row
  base : Nat
  depth : Nat
  quota : Nat

def fee (g : Bin) := (2*g.base-1)*g.quota
def bill (gs : List Bin) := (gs.map fee).sum

theorem weightPerm {qs : List Row} (s : rs.Perm qs) (f : Row → Nat) :
    weighted rs f = weighted qs f := by
  induction s with
  | nil => rfl
  | cons _ _ ih =>
    simp only [weighted, total, List.map_cons, List.sum_cons] at ih ⊢
    rw [ih]
  | swap =>
    simp only [weighted, total, List.map_cons, List.sum_cons]
    omega
  | trans _ _ ih jh => exact ih.trans jh

theorem weightAppend (rs ts : List Row) (f : Row → Nat) :
    weighted (rs++ts) f = weighted rs f + weighted ts f := by
  simp [weighted, total, List.sum_append]

theorem binFee (g : Bin) (narrow : ∀ r ∈ g.rows, gap r < 2*g.base)
    (limit : total g.rows (cross x) ≤ g.quota) : weighted g.rows (cross x) ≤ fee g := by
  apply Nat.le_trans _ (Nat.mul_le_mul_left (2*g.base-1) limit)
  rw [← sumMul]
  apply sumMono
  intro r hr
  have a := narrow r hr
  exact Nat.mul_le_mul_right _ (by omega)

theorem gapBudget {gs : List Bin} {fixed : List Row}
    (part : rs.Perm (fixed ++ (gs.map Bin.rows).flatten))
    (done : ∀ r ∈ fixed, r.mode ≠ .live)
    (narrow : ∀ g ∈ gs, ∀ r ∈ g.rows, gap r < 2*g.base)
    (limit : ∀ g ∈ gs, total g.rows (cross x) ≤ g.quota) :
    weighted rs (cross x) ≤ bill gs := by
  have zero : weighted fixed (cross x) = 0 :=
    sumZero (fun r hr => by simp [cross, bit, done r hr])
  rw [weightPerm part, weightAppend, zero, Nat.zero_add]
  clear part
  induction gs with
  | nil => simp [weighted, total, bill]
  | cons a as ih =>
    simp only [List.map_cons, List.flatten_cons, weightAppend]
    exact Nat.add_le_add (binFee a (narrow a (by simp)) (limit a (by simp)))
      (ih (fun g hg => narrow g (by simp [hg])) (fun g hg => limit g (by simp [hg])))

/-- This comparison works at either power, without real roots. -/
theorem price {p h U : Nat} (g : Bin)
    (priority : h * g.base^p ≤ g.depth * W^p)
    (limit : g.depth * g.quota^p ≤ U) :
    h * fee g ^ p ≤ (2*W)^p * U := by
  have a : fee g ≤ 2*g.base*g.quota := Nat.mul_le_mul_right _ (Nat.sub_le _ _)
  calc
    _ ≤ h * (2*g.base*g.quota)^p := Nat.mul_le_mul_left _ (Nat.pow_le_pow_left a _)
    _ = 2^p*((h * g.base^p)*g.quota^p) := by
      simp only [Nat.mul_pow, Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]
    _ ≤ 2^p*((g.depth * W^p)*g.quota^p) :=
      Nat.mul_le_mul_left _ (Nat.mul_le_mul_right _ priority)
    _ = (2*W)^p*(g.depth*g.quota^p) := by
      simp only [Nat.mul_pow, Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]
    _ ≤ _ := Nat.mul_le_mul_left _ limit

theorem largestFee {gs : List Bin} {p h M : Nat}
    (cost : ∀ g ∈ gs, h * fee g ^ p ≤ M) (positive : 0 < p) :
    ∃ t, bill gs ≤ gs.length*t ∧ h*t^p ≤ M := by
  induction gs with
  | nil => exact ⟨0, by simp [bill], by simp [Nat.zero_pow positive]⟩
  | cons a as ih =>
    obtain ⟨b,hb,eb⟩ := ih (fun g hg => cost g (by simp [hg]))
    have ca := cost a (by simp)
    simp only [bill, List.map_cons, List.sum_cons, List.length_cons] at hb ⊢
    rcases Nat.le_total (fee a) b with le | le
    · exact ⟨b, by rw [Nat.add_mul, Nat.one_mul]; omega, eb⟩
    · have q := Nat.mul_le_mul_left as.length le
      exact ⟨fee a, by rw [Nat.add_mul, Nat.one_mul]; omega, ca⟩

/-- Even a rejected trial has a bound on the cutoff in a group
    whose priority is maximal. -/
theorem chargeCap {gs : List Bin} {p h U : Nat} (pos : 0 < W) (positive : 0 < p)
    (priority : ∀ g ∈ gs, h * g.base^p ≤ g.depth * W^p)
    (limit : ∀ g ∈ gs, g.depth * g.quota^p ≤ U) :
    h * (bill gs / W)^p ≤ (2*gs.length)^p * U := by
  obtain ⟨b,hb,cb⟩ := largestFee
    (fun g hg => price g (priority g hg) (limit g hg)) positive
  apply Nat.le_of_mul_le_mul_left _ (Nat.pow_pos (n := p) pos)
  calc
    _ = h*(W*(bill gs/W))^p := by
      simp only [Nat.mul_pow, Nat.mul_left_comm]
    _ ≤ h*(gs.length*b)^p := Nat.mul_le_mul_left _
      (Nat.pow_le_pow_left (Nat.le_trans (Nat.mul_div_le _ _) hb) _)
    _ = gs.length^p*(h*b^p) := by
      simp only [Nat.mul_pow, Nat.mul_assoc, Nat.mul_comm]
    _ ≤ gs.length^p*((2*W)^p*U) := Nat.mul_le_mul_left _ cb
    _ = _ := by simp only [Nat.mul_pow, Nat.mul_comm, Nat.mul_left_comm]

#print axioms weightPerm
#print axioms weightAppend
#print axioms binFee
#print axioms gapBudget
#print axioms price
#print axioms largestFee
#print axioms chargeCap
#print axioms ownGap
#print axioms subTotal
#print axioms gapCounts
#print axioms gapEnclosure
#print axioms gapJumps
#print axioms groupExtract
#print axioms safeGroup
#print axioms bitMono
#print axioms endpoints
#print axioms between
#print axioms lowerMono
#print axioms upperMono
#print axioms viewMono
#print axioms noSpurious
#print axioms frozen
#print axioms upperLeft
#print axioms discrepancy
#print axioms lowerJump
#print axioms upperJump
#print axioms sumMono
#print axioms sumEqual
#print axioms sumAdd
#print axioms sumMul
#print axioms sumStep
#print axioms sumError
#print axioms throughMono
#print axioms orderKey
#print axioms uniqueKey
#print axioms lowerBounds
#print axioms upperBounds
#print axioms enclose
#print axioms fewLeft
#print axioms fewRight
#print axioms lastChosen
#print axioms sumZero
#print axioms prefixCap
#print axioms safeLeft
#print axioms safeRight
#print axioms extraLeftCap
#print axioms extraRightCap
#print axioms chargeKept
#print axioms uniqueBoundary
#print axioms survivors
#print axioms safePrune
#print axioms rigid
#print axioms flat
#print axioms finalCounts
#print axioms certified
#print axioms guaranteed
#print axioms depthTest
#print axioms budget
#print axioms batchMass
#print axioms shrink

end ProfileCore
