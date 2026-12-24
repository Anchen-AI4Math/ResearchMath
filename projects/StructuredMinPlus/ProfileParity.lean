import Init

/-!
Partial checks of the fixed-cut parity construction. The distributional
lemma uses a list of instances (which may include finite random tapes).
Regularity is an explicit hypothesis on the list of neighbor endpoints.
The proof charges visits to edges directly to the recorded probe lists.
-/
namespace ProfileParity

theorem evenGroups {g h : Nat} (two : 2 ≤ h) (lo : h ≤ g) (hi : g < h+2) :
    2 ≤ g ∧ g ≤ 2*h := by omega

theorem slack {a b c d i j k l U : Int} (base : a+d+14 ≤ b+c)
    (pos : 0 < U) (u : i < 3*U) (v : l < 3*U) (p : 0 ≤ j) (q : 0 ≤ k) :
    (a*U+i)+(d*U+l)+8*U < (b*U+j)+(c*U+k) := by
  have h := Int.mul_le_mul_of_nonneg_right base (Int.le_of_lt pos)
  simp only [Int.add_mul] at h
  omega

theorem sentinel {D r s t : Int} (b : r < D)
    (c : 0 < s) (d : s < D) (e : 0 < t) :
    r < D+s ∧ D+s < 2*D+t := by omega

theorem complementDepth {v b x y n : Nat} (cap : b ≤ v)
    (s : x+y ≤ b) :
    min (x+y) (n-(x+y)) ≤ v ∧ min (n-(x+y)) (x+y) ≤ v := by omega

theorem oddPart {u : Nat} (pos : 0 < u) :
    2*((u+1)/2)-1 ≤ u ∧ u ≤ 2*((u+1)/2) ∧ 0 < (u+1)/2 := by omega

theorem majorityFlip {a b : Nat} (larger : a = b+1) :
    a-1 = b ∧ b+1 = a ∧ 2*a = (a+b)+1 ∧ a ≠ b := by omega

theorem pairedCounts (base h : Nat) (other : List Nat) :
    List.Perm ((base+h+1)::(base+h)::other) ((base+h)::(base+h+1)::other) ∧
    (base+h+1)+(base+h) = (base+h)+(base+h+1) ∧
    (other.sum+(base+h+1))%2 ≠ (other.sum+(base+h))%2 := by
  exact ⟨List.Perm.swap _ _ _,by omega,by omega⟩

theorem degreeShare {I b u D : Nat} (incidences : 2*u + 2*b ≥ I)
    (many : 4*b ≤ I) (choices : 2*D ≥ u) : I ≤ 8*D := by omega

theorem blockSizes {r m : Nat} (fit : 2*r ≤ m) :
    m/2-r + r = m/2 ∧ (m/2-r)+(m-m/2-r) = m-2*r := by omega

variable {α β : Type}

theorem countUnion (ns : List α) (p q : α → Bool) :
    ns.countP (fun a => p a || q a) ≤ ns.countP p + ns.countP q := by
  induction ns with
  | nil => simp
  | cons a ns ih =>
    cases h : p a <;> cases e : q a <;> simp only [List.countP_cons,h,e] <;> simp <;> omega

/-- Each probe can see the difference to at most one outgoing neighbor. -/
theorem touches (ns : List α) (xs : List β) (change : α → β → Bool)
    (disjoint : ∀ b, ns.countP (fun v => change v b) ≤ 1) :
    ns.countP (fun v => xs.any (change v)) ≤ xs.length := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    simp only [List.any_cons, List.length_cons]
    have t := countUnion ns (fun v => change v a) (fun v => xs.any (change v))
    have d := disjoint a
    omega

theorem cover (ns : List α) (p q : α → Bool)
    (ok : ∀ x ∈ ns, p x = true ∨ q x = true) :
    ns.length ≤ ns.countP p + ns.countP q := by
  induction ns with
  | nil => simp
  | cons x ns ih =>
    have h := ih (fun y hy => ok y (List.mem_cons.mpr (Or.inr hy)))
    simp only [List.countP_cons,List.length_cons]
    rcases ok x (by simp) with hp | hq
    · rw [ite_eq_left hp]
      omega
    · rw [ite_eq_left hq]
      omega

theorem oneInput (u : α) (ns : List α) (truth answer : α → Bool)
    (xs : List β) (change : α → β → Bool)
    (disjoint : ∀ b, ns.countP (fun v => change v b) ≤ 1)
    (flip : ∀ v ∈ ns, truth u ≠ truth v)
    (same : ∀ v ∈ ns, xs.any (change v) = false → answer u = answer v) :
    ns.length ≤ xs.length + (if answer u ≠ truth u then ns.length else 0) +
      ns.countP (fun v => decide (answer v ≠ truth v)) := by
  by_cases err : answer u ≠ truth u
  · rw [ite_eq_left err]
    omega
  rw [ite_eq_right err]
  have h : answer u = truth u := Classical.byContradiction err
  have c := cover ns (fun v => xs.any (change v))
    (fun v => decide (answer v ≠ truth v)) (by
      intro v hv
      by_cases b : xs.any (change v) = true
      · exact Or.inl b
      refine Or.inr (decide_eq_true ?_)
      have a := same v hv (by cases t : xs.any (change v) <;> simp_all)
      exact fun e => flip v hv (h.symm.trans (a.trans e)))
  have l := touches ns xs change disjoint
  omega

def mass (s : List α) (f : α → Nat) := (s.map f).sum

theorem edgeCount (s : List α) (N : α → List α) (bad : α → Bool) :
    mass s (fun u => (N u).countP bad) = (s.flatMap N).countP bad := by
  induction s with
  | nil => simp [mass]
  | cons a s ih =>
    simp [mass] at ih ⊢
    omega

theorem weighted (s : List α) (bad : α → Bool) (D : Nat) :
    mass s (fun u => if bad u then D else 0) = s.countP bad * D := by
  induction s with
  | nil => simp [mass]
  | cons a s ih =>
    cases e : bad a <;> simp [mass,e,Nat.add_mul] at ih ⊢ <;> omega

theorem replicated (s : List α) (bad : α → Bool) (D : Nat) :
    (s.flatMap (fun u => List.replicate D u)).countP bad = s.countP bad * D := by
  rw [← edgeCount,← weighted]
  have aux (u : α) : (List.replicate D u).countP bad = if bad u then D else 0 := by
    induction D with
    | zero => simp
    | succ d ih => cases e : bad u <;> simp [List.replicate_succ,e] at ih ⊢ <;> omega
  simp only [aux]

theorem aggregate (s : List α) (D : Nat) (f g h : α → Nat)
    (le : ∀ a ∈ s, D ≤ f a + g a + h a) :
    s.length * D ≤ mass s f + mass s g + mass s h := by
  induction s with
  | nil => simp [mass]
  | cons a s ih =>
    have t := le a (by simp)
    have b := ih (fun v hv => le v (List.mem_cons.mpr (Or.inr hv)))
    simp only [mass,List.map_cons,List.sum_cons,List.length_cons,Nat.succ_mul] at b ⊢
    omega

/-- Uniform input and finite tapes. Multiply the desired expectation by
    the number of samples, keeping the error term on the right. -/
theorem averageAccess (s : List α) (D : Nat) (N : α → List α)
    (truth answer : α → Bool) (reads : α → List β)
    (change : α → α → β → Bool)
    (degree : ∀ u ∈ s, (N u).length = D)
    (regular : List.Perm (s.flatMap N) (s.flatMap (List.replicate D)))
    (disjoint : ∀ u ∈ s, ∀ b, (N u).countP (fun v => change u v b) ≤ 1)
    (flip : ∀ u ∈ s, ∀ v ∈ N u, truth u ≠ truth v)
    (same : ∀ u ∈ s, ∀ v ∈ N u, (reads u).any (change u v) = false → answer u = answer v) :
    s.length*D ≤ mass s (fun u => (reads u).length) +
      2*(s.countP (fun u => decide (answer u ≠ truth u))*D) := by
  let bad := fun u => decide (answer u ≠ truth u)
  have b := aggregate s D (fun u => (reads u).length)
    (fun u => if bad u then D else 0) (fun u => (N u).countP bad) (by
      intro u hu
      have h := oneInput u (N u) truth answer (reads u) (change u)
        (disjoint u hu) (flip u hu) (same u hu)
      rw [degree u hu] at h
      simpa [bad] using h)
  rw [weighted,edgeCount,regular.countP_eq bad,replicated] at b
  rw [Nat.two_mul,← Nat.add_assoc]
  exact b

/-- Two fixed key values exchange places. The multiset of all keys
    and the number at most the public cut are unchanged. -/
theorem swapKeys (r : List Int) (lo hi x : Int) :
    List.Perm (lo::hi::r) (hi::lo::r) ∧
    (lo::hi::r).countP (fun y => decide (y ≤ x)) =
    (hi::lo::r).countP (fun y => decide (y ≤ x)) := by
  have p : List.Perm (lo::hi::r) (hi::lo::r) := List.Perm.swap _ _ _
  exact ⟨p,p.countP_eq _⟩

theorem oneBit {u v x : Int} (a : u ≤ x) (b : x < v) (rest : List Int) :
    (u::rest).countP (fun y => decide (y ≤ x)) % 2 ≠
    (v::rest).countP (fun y => decide (y ≤ x)) % 2 := by
  have f := Int.not_le.mpr b
  simp [a,f]
  omega

/-- Each tree is fixed when the random tape and the public side
    information are fixed. There is no bound on the fanout at a probe. -/
inductive ProbeTree (ι : Type) where
  | finish (bit : Bool)
  | read (address : ι) (next : Int → ProbeTree ι)

def record : ProbeTree β → (β → Int) → List β
  | .finish _,_ => []
  | .read b tail,A => b :: record (tail (A b)) A

def result : ProbeTree β → (β → Int) → Bool
  | .finish x,_ => x
  | .read b tail,A => result (tail (A b)) A

theorem indistinguishable (T : ProbeTree β) (A B : β → Int)
    (miss : (record T A).any (fun j => decide (A j ≠ B j)) = false) :
    result T A = result T B ∧ record T A = record T B := by
  induction T with
  | finish => exact ⟨rfl,rfl⟩
  | read j tail ih =>
    simp only [record,List.any_cons,Bool.or_eq_false_iff] at miss
    have key : A j = B j := by simpa using miss.1
    have h := ih (A j) miss.2
    simp [result,record,← key,h.1,h.2]

/-- The tape is constant across an edge. Thus the preceding charging
    theorem applies to fully adaptive well-founded decision trees. -/
theorem treeBound (s : List α) (D : Nat) (N : α → List α)
    (truth : α → Bool) (A : α → β → Int) (tree : α → ProbeTree β)
    (degree : ∀ u ∈ s, (N u).length = D)
    (regular : List.Perm (s.flatMap N) (s.flatMap (List.replicate D)))
    (disjoint : ∀ u ∈ s, ∀ j, (N u).countP (fun v => decide (A u j ≠ A v j)) ≤ 1)
    (flip : ∀ u ∈ s, ∀ v ∈ N u, truth u ≠ truth v)
    (coupled : ∀ u ∈ s, ∀ v ∈ N u, tree u = tree v) :
    s.length*D ≤ mass s (fun u => (record (tree u) (A u)).length) +
      2*(s.countP (fun u => decide (result (tree u) (A u) ≠ truth u))*D) := by
  refine averageAccess s D N truth (fun u => result (tree u) (A u))
    (fun u => record (tree u) (A u)) (fun u v j => decide (A u j ≠ A v j))
    degree regular disjoint flip ?_
  intro u hu v hv miss
  rw [← coupled u hu v hv]
  exact (indistinguishable (tree u) (A u) (A v) miss).1

#print axioms evenGroups
#print axioms slack
#print axioms sentinel
#print axioms complementDepth
#print axioms oddPart
#print axioms majorityFlip
#print axioms pairedCounts
#print axioms degreeShare
#print axioms blockSizes
#print axioms countUnion
#print axioms touches
#print axioms cover
#print axioms oneInput
#print axioms edgeCount
#print axioms weighted
#print axioms replicated
#print axioms aggregate
#print axioms averageAccess
#print axioms swapKeys
#print axioms oneBit
#print axioms indistinguishable
#print axioms treeBound

end ProfileParity
