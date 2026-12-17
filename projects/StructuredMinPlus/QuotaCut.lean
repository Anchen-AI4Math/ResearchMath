import Init

/-! Local certificates for quota elimination. Ranks are the strict,
    tie-broken order on the columns in this subproblem. -/
namespace Quota
variable {n : Nat} (rank : Nat → Fin n → Nat)

def Outside (r k : Nat) (c : Fin n) : Prop :=
  ∃ ws : List (Fin n), ws.Nodup ∧ k ≤ ws.length ∧ ∀ x ∈ ws, rank r x < rank r c

def TM : Prop :=
  ∀ i j, i ≤ j → ∀ x y, x < y → rank i y < rank i x → rank j y < rank j x

theorem outsideLater (tm : TM rank) {i j k : Nat} (ij : i ≤ j)
    {c : Fin n} (ws : List (Fin n)) (nd : ws.Nodup) (size : k ≤ ws.length)
    (wins : ∀ x ∈ ws, c < x ∧ rank i x < rank i c) :
    Outside rank j k c := by
  refine ⟨ws, nd, size, ?_⟩
  intro x hx
  exact tm i j ij c x (wins x hx).1 (wins x hx).2

theorem earlierWin (tm : TM rank)
    (strict : ∀ r x y, rank r x = rank r y → x = y)
    {i j : Nat} (ij : i ≤ j) {x c : Fin n}
    (xc : x < c) (win : rank j x < rank j c) : rank i x < rank i c := by
  apply Nat.lt_of_le_of_ne
  · exact Nat.le_of_not_gt (fun bad => Nat.lt_asymm win (tm i j ij x c xc bad))
  · intro eq
    exact (Nat.ne_of_lt xc) (congrArg Fin.val (strict i x c eq))

-- A single already excluded guard suffices on an earlier row, even
-- if that row has a larger quota than the current stack level.
theorem inheritExclusion (tm : TM rank)
    (strict : ∀ r x y, rank r x = rank r y → x = y)
    {i j k : Nat} (ij : i ≤ j) {x c : Fin n}
    (xc : x < c) (win : rank j x < rank j c)
    (old : Outside rank i k x) : Outside rank i k c := by
  obtain ⟨ws, nd, sz, all⟩ := old
  exact ⟨ws, nd, sz, fun z hz => Nat.lt_trans (all z hz)
    (earlierWin rank tm strict ij xc win)⟩

-- Two disjoint lists of t winners straddle a cut p. For an unselected
-- column on either side, certify exclusion in the corresponding rows.
theorem cut (tm : TM rank)
    (strict : ∀ r x y, rank r x = rank r y → x = y)
    {i j b k t : Nat} (ij : i ≤ j) (jb : j ≤ b) (kt : k ≤ t)
    (p c : Fin n) (left right : List (Fin n))
    (dl : left.Nodup) (dr : right.Nodup)
    (sl : left.length = t) (sr : right.length = t)
    (hl : ∀ x ∈ left, x ≤ p ∧ rank j x < rank j c)
    (hr : ∀ x ∈ right, p < x ∧ rank j x < rank j c) :
    (p < c → Outside rank i k c) ∧ (c ≤ p → Outside rank b k c) := by
  constructor
  · intro pc
    refine ⟨left, dl, sl.symm ▸ kt, ?_⟩
    intro x hx
    exact earlierWin rank tm strict ij (Nat.lt_of_le_of_lt (n := x.val) (m := p.val) (hl x hx).1 pc) (hl x hx).2
  · intro cp
    apply outsideLater rank tm jb right dr (sr.symm ▸ kt)
    intro x hx
    exact ⟨Nat.lt_of_le_of_lt (n := c.val) (m := p.val) cp (hr x hx).1, (hr x hx).2⟩

#print axioms outsideLater
#print axioms earlierWin
#print axioms inheritExclusion
#print axioms cut
end Quota
