import Init

/-!
Selected order-theoretic claims in the discrete hierarchy. Costs are
natural ranks, with no tie on any defined pair. A permanently available
sentinel that always loses to real columns can represent an empty row.
All endpoints in these statements are inclusive.
-/
namespace VerticalCore

abbrev Domain := Nat → Nat → Prop
abbrev Keys := Nat → Nat → Nat
abbrev Sample := Nat → Prop

def Interval (d : Domain) : Prop :=
  ∀ i j k a, i ≤ j → j ≤ k → d i a → d k a → d j a

def Suffix (d : Domain) : Prop := ∀ i j a, i ≤ j → d i a → d j a
def Prefix (d : Domain) : Prop := ∀ i j a, i ≤ j → d j a → d i a

def TM (d : Domain) (v : Keys) : Prop :=
  ∀ i j a b, i ≤ j → a < b → d i a → d i b → d j a → d j b →
    v i b < v i a → v j b < v j a

def Strict (d : Domain) (v : Keys) : Prop :=
  ∀ i a b, d i a → d i b → v i a = v i b → a = b

def Wins (d : Domain) (v : Keys) (s : Sample) (i a : Nat) : Prop :=
  s a ∧ d i a ∧ ∀ b, s b → d i b → a ≠ b → v i a < v i b

def Beats (d : Domain) (v : Keys) (i a b : Nat) :=
  d i a ∧ d i b ∧ v i a < v i b

def Conflict (d : Domain) (v : Keys) (a b lo hi : Nat) : Prop :=
  ∃ i, lo ≤ i ∧ i ≤ hi ∧ Beats d v i a b

variable {d : Domain} {v : Keys} {s t : Sample} {i j k l r a b : Nat}

theorem middle (tm : TM d v) (ij : i ≤ j) (jk : j ≤ k)
    (neq : a ≠ b) (wa : Wins d v s i a) (wb : Wins d v s j b)
    (wc : Wins d v s k a) (ib : d i b) (ja : d j a) (kb : d k b) : False := by
  have x := wa.2.2 b wb.1 ib neq
  have y := wb.2.2 a wa.1 ja (Ne.symm neq)
  have z := wc.2.2 b wb.1 kb neq
  cases Nat.lt_or_gt_of_ne neq with
  | inl ab => exact Nat.lt_asymm z (tm j k a b jk ab ja wb.2.1 wc.2.1 kb y)
  | inr ba => exact Nat.lt_asymm y (tm i j b a ij ba ib wa.2.1 wb.2.1 ja x)

theorem noFive (tm : TM d v) (dom : Interval d) (neq : a ≠ b)
    (ij : i ≤ j) (jk : j ≤ k) (kl : k ≤ l) (lr : l ≤ r)
    (w1 : Wins d v s i a) (w2 : Wins d v s j b) (w3 : Wins d v s k a)
    (w4 : Wins d v s l b) (w5 : Wins d v s r a) : False := by
  exact middle tm jk kl (Ne.symm neq) w2 w3 w4
    (dom i j k a ij jk w1.2.1 w3.2.1)
    (dom j k l b jk kl w2.2.1 w4.2.1)
    (dom k l r a kl lr w3.2.1 w5.2.1)

theorem noSuffixFour (tm : TM d v) (dom : Suffix d) (neq : a ≠ b)
    (ij : i ≤ j) (jk : j ≤ k) (kl : k ≤ l)
    (w1 : Wins d v s i a) (w2 : Wins d v s j b)
    (w3 : Wins d v s k a) (w4 : Wins d v s l b) : False := by
  exact middle tm jk kl (Ne.symm neq) w2 w3 w4
    (dom i j a ij w1.2.1) (dom j k b jk w2.2.1) (dom k l a kl w3.2.1)

theorem noPrefixFour (tm : TM d v) (dom : Prefix d) (neq : a ≠ b)
    (ij : i ≤ j) (jk : j ≤ k) (kl : k ≤ l)
    (w1 : Wins d v s i a) (w2 : Wins d v s j b)
    (w3 : Wins d v s k a) (w4 : Wins d v s l b) : False := by
  exact middle tm ij jk neq w1 w2 w3
    (dom i j b ij w2.2.1) (dom j k a jk w3.2.1) (dom k l b kl w4.2.1)

/-- On an interval of joint definition a strict win persists to an end. -/
theorem toEndpoint (tm : TM d v) (strict : Strict d v)
    (ij : i ≤ j) (jk : j ≤ k) (ia : d i a) (ib : d i b)
    (ka : d k a) (kb : d k b) (win : Beats d v j a b) :
    Beats d v i a b ∨ Beats d v k a b := by
  have ne : a ≠ b := by
    intro e
    subst b
    exact Nat.lt_irrefl _ win.2.2
  cases Nat.lt_or_gt_of_ne ne with
  | inl ab =>
    left
    refine ⟨ia, ib, ?_⟩
    have h : v i a ≠ v i b := fun eq => ne (strict i a b ia ib eq)
    have no : ¬v i b < v i a := fun bad =>
      Nat.lt_asymm win.2.2 (tm i j a b ij ab ia ib win.1 win.2.1 bad)
    omega
  | inr ba =>
    exact Or.inr ⟨ka, kb, tm j k b a jk ba win.2.1 win.1 kb ka win.2.2⟩

/-- An interior column endpoint cannot be ignored. The two clamped ends
    are exactly the extrema of the common defined interval. -/
theorem endpointTest (tm : TM d v) (strict : Strict d v)
    {lo hi L R : Nat} (span : ∀ u, d u a ↔ L ≤ u ∧ u ≤ R)
    (run : ∀ u, lo ≤ u → u ≤ hi → d u b) :
    Conflict d v a b lo hi ↔
      max lo L ≤ min hi R ∧ (Beats d v (max lo L) a b ∨ Beats d v (min hi R) a b) := by
  constructor
  · rintro ⟨u, hu, hv, win⟩
    have h := (span u).mp win.1
    refine ⟨by omega, toEndpoint tm strict (by omega) (by omega) ?_ ?_ ?_ ?_ win⟩
    · exact (span _).mpr (by omega)
    · exact run _ (by omega) (by omega)
    · exact (span _).mpr (by omega)
    · exact run _ (by omega) (by omega)
  · rintro ⟨h, hit | hit⟩
    · exact ⟨_, by omega, by omega, hit⟩
    · exact ⟨_, by omega, by omega, hit⟩

theorem freshWinner (sub : ∀ c, s c → t c) (old : Wins d v s i a)
    (new : Wins d v t i b) (ne : a ≠ b) :
    t b ∧ ¬s b ∧ Beats d v i b a := by
  have h := new.2.2 a (sub a old.1) old.2.1 (Ne.symm ne)
  exact ⟨new.1, fun hb => Nat.lt_asymm (old.2.2 b hb new.2.1 ne) h, new.2.1, old.2.1, h⟩

theorem transfer (sub : ∀ c, s c → t c) (old : Wins d v s i a)
    (new : Wins d v t i b) {x : Nat} (win : Beats d v i x b) :
    Beats d v i x a := by
  refine ⟨win.1, old.2.1, ?_⟩
  by_cases h : b = a
  · subst b; exact win.2.2
  · exact Nat.lt_trans win.2.2 (new.2.2 a (sub a old.1) old.2.1 h)

def Initial (d : Domain) (v : Keys) (hit : Domain) : Prop :=
  ∀ u x y, d u x → d u y → v u x ≤ v u y → hit u y → hit u x

theorem missedWinner {hit : Domain} (pref : Initial d v hit)
    (win : Wins d v s i b) (miss : ¬hit i b) (valid : d i a) (found : hit i a) :
    Beats d v i a b := by
  have h : ¬v i b ≤ v i a := fun le => miss (pref i b a win.2.1 valid le found)
  exact ⟨valid, win.2.1, by omega⟩

theorem completeList {hit : Domain} (pref : Initial d v hit)
    (win : Wins d v s i b) (miss : ¬hit i b) (valid : d i a)
    (li : l ≤ i) (ir : i ≤ r) :
    hit i a ↔ Conflict d v a b l r ∧ hit i a := by
  exact ⟨fun found => ⟨⟨i, li, ir, missedWinner pref win miss valid found⟩, found⟩,
         fun h => h.2⟩

theorem nestedHit {hit : Domain} (pref : Initial d v hit)
    (sub : ∀ c, s c → t c) (old : Wins d v s i a) (new : Wins d v t i b)
    (found : hit i a) : hit i b := by
  by_cases h : a = b
  · subst a; exact found
  · exact pref i b a new.2.1 old.2.1
        (Nat.le_of_lt (freshWinner sub old new h).2.2.2.2) found

/-- Two distinct assignment levels contradict nesting, independent of
    how the hierarchy was sampled or how long winners persist. -/
theorem uniqueLevel (hit : Nat → Prop) (nested : ∀ i j, i ≤ j → hit i → hit j)
    (a b : Nat) (left : ¬hit a ∧ hit (a+1)) (right : ¬hit b ∧ hit (b+1)) : a = b := by
  have l : ¬a+1 ≤ b := fun h => right.1 (nested _ _ h left.2)
  have r : ¬b+1 ≤ a := fun h => left.1 (nested _ _ h right.2)
  omega

/-- Batch membership is on the original rows. Gaps, including rows
    of zero quota, are harmless provided the batches are ordered. -/
def Separated (g : Domain) : Prop :=
  ∀ b c i j, b < c → g b i → g c j → i < j

def Mixed (d g : Domain) (a b : Nat) : Prop :=
  (∃ i, g b i ∧ d i a) ∧ (∃ j, g b j ∧ ¬ d j a)

theorem noThreeMixed {g : Domain} (dom : Interval d) (sep : Separated g)
    (ij : i < j) (jk : j < k) (x : Mixed d g a i)
    (y : Mixed d g a j) (z : Mixed d g a k) : False := by
  obtain ⟨p, gp, dp⟩ := x.1
  obtain ⟨q, gq, dq⟩ := y.2
  obtain ⟨r, gr, dr⟩ := z.1
  exact dq (dom _ _ _ _ (Nat.le_of_lt (sep _ _ _ _ ij gp gq))
    (Nat.le_of_lt (sep _ _ _ _ jk gq gr)) dp dr)

theorem mixedLength {g : Domain} (dom : Interval d) (sep : Separated g)
    (bs : List Nat) (ord : bs.Pairwise (· < ·)) (charged : ∀ b ∈ bs, Mixed d g a b) :
    bs.length ≤ 2 := by
  match bs with
  | [] | [_] | [_, _] => simp
  | x :: y :: z :: xs =>
    have xy := (List.pairwise_cons.mp ord).1 y (by simp)
    have yz := (List.pairwise_cons.mp (List.pairwise_cons.mp ord).2).1 z (by simp)
    exact False.elim (noThreeMixed dom sep xy yz
      (charged x (by simp)) (charged y (by simp)) (charged z (by simp)))

/-- Double counting by column. Each list contains its mixed batches
    in increasing order. The bound even holds for incomplete lists. -/
theorem endpointCharge {g : Domain} (dom : Interval d) (sep : Separated g)
    (cols : List Nat) (batches : Nat → List Nat)
    (ord : ∀ x, (batches x).Pairwise (· < ·))
    (charged : ∀ x b, b ∈ batches x → Mixed d g x b) :
    (cols.map (fun x => (batches x).length)).sum ≤ 2 * cols.length := by
  induction cols with
  | nil => simp
  | cons x xs ih =>
    have h := mixedLength dom sep (batches x) (ord x) (charged x)
    rw [List.map_cons, List.sum_cons, List.length_cons]
    omega

theorem oneSidedCharge {g : Domain} (dom : Prefix d ∨ Suffix d)
    (sep : Separated g) (ij : i < j) (x : Mixed d g a i) (y : Mixed d g a j) :
    False := by
  cases dom with
  | inl h =>
    obtain ⟨p, gp, dp⟩ := x.2
    obtain ⟨q, gq, dq⟩ := y.1
    exact dp (h _ _ _ (Nat.le_of_lt (sep _ _ _ _ ij gp gq)) dq)
  | inr h =>
    obtain ⟨p, gp, dp⟩ := x.1
    obtain ⟨q, gq, dq⟩ := y.2
    exact dq (h _ _ _ (Nat.le_of_lt (sep _ _ _ _ ij gp gq)) dp)

#print axioms middle
#print axioms noFive
#print axioms noSuffixFour
#print axioms noPrefixFour
#print axioms toEndpoint
#print axioms endpointTest
#print axioms freshWinner
#print axioms transfer
#print axioms missedWinner
#print axioms completeList
#print axioms nestedHit
#print axioms uniqueLevel
#print axioms noThreeMixed
#print axioms mixedLength
#print axioms endpointCharge
#print axioms oneSidedCharge
end VerticalCore
