import Init

namespace Fine

/-- Binary vectors, one list per row. Theorems require matching lengths. -/
def dot : List Bool → List Bool → Nat
  | x :: xs, y :: ys => (x && y).toNat + dot xs ys
  | _, _ => 0

def ham : List Bool → List Bool → Nat
  | x :: xs, y :: ys => (x != y).toNat + ham xs ys
  | _, _ => 0

def red (x : Bool) := [x, x, false]
def blue (y : Bool) := [!y, false, y]

theorem shape (xs : List Bool) :
    (xs.flatMap red).length = 3 * xs.length ∧
    (xs.flatMap blue).length = 3 * xs.length := by
  induction xs with
  | nil => exact ⟨rfl, rfl⟩
  | cons x xs ih =>
    simp only [List.flatMap_cons, List.length_append, ih.1, ih.2, List.length_cons]
    simp only [red, blue, List.length_cons, List.length_nil]
    omega

theorem distance (xs ys : List Bool) (h : xs.length = ys.length) :
    ham (xs.flatMap red) (ys.flatMap blue) = xs.length + 2 * dot xs ys := by
  induction xs generalizing ys with
  | nil => cases ys with
    | nil => rfl
    | cons => contradiction
  | cons x xs ih =>
    cases ys with
    | nil => contradiction
    | cons y ys =>
      have he := ih ys (Nat.succ.inj h)
      cases x <;> cases y <;>
        simp [List.flatMap_cons, red, blue, ham, dot, Bool.toNat] at he ⊢ <;> omega

variable {I J : Type}
def ov (A : I → List Bool) (B : J → List Bool) : Prop :=
  ∃ i j, dot (A i) (B j) = 0

def close (A : I → List Bool) (B : J → List Bool) (r : Nat) : Prop :=
  ∃ i j, ham (A i) (B j) ≤ r

theorem ov_iff (A : I → List Bool) (B : J → List Bool) (d : Nat)
    (ha : ∀ i, (A i).length = d) (hb : ∀ j, (B j).length = d) :
    ov A B ↔ close (fun i => (A i).flatMap red) (fun j => (B j).flatMap blue) d := by
  have he (i : I) (j : J) := distance (A i) (B j) ((ha i).trans (hb j).symm)
  constructor
  · rintro ⟨i,j,h⟩
    exact ⟨i,j, by rw [he, ha, h]; simp⟩
  · rintro ⟨i,j,h⟩
    rw [he, ha] at h
    exact ⟨i,j, by omega⟩

/-- Clauses use a side-tagged variable and the satisfying bit. -/
abbrev Clause (X Y : Type) := List (Sum X Y × Bool)
abbrev Formula (X Y : Type) := List (Clause X Y)
variable {X Y : Type}

def hit (u : X → Bool) (v : Y → Bool) (c : Clause X Y) : Bool :=
  c.any fun (z,s) => Sum.elim u v z == s

def left (u : X → Bool) (c : Clause X Y) : Bool :=
  !(c.any fun (z,s) => Sum.elim (fun x => u x == s) (fun _ => false) z)

def right (v : Y → Bool) (c : Clause X Y) : Bool :=
  !(c.any fun (z,s) => Sum.elim (fun _ => false) (fun y => v y == s) z)

theorem miss (u : X → Bool) (v : Y → Bool) (c : Clause X Y) :
    (left u c && right v c) = !(hit u v c) := by
  induction c with
  | nil => rfl
  | cons z c ih =>
    rcases z with ⟨a,s⟩
    cases a <;> simp only [left, right, hit, List.any_cons, Sum.elim_inl, Sum.elim_inr,
      Bool.false_or, Bool.not_or, Bool.and_assoc, Bool.and_left_comm] at ih ⊢
    · rw [← ih]
    · rw [← ih]

theorem split (u : X → Bool) (v : Y → Bool) (f : Formula X Y) :
    dot (f.map (left u)) (f.map (right v)) = 0 ↔ f.all (hit u v) = true := by
  induction f with
  | nil => simp [dot]
  | cons c f ih =>
    simp only [List.map_cons, dot, miss, Nat.add_eq_zero_iff, ih, List.all_cons]
    cases hit u v c <;> simp [Bool.toNat]

theorem chain (f : Formula X Y) :
    (∃ u v, f.all (hit u v) = true) ↔
    close (fun u => (f.map (left u)).flatMap red)
      (fun v => (f.map (right v)).flatMap blue) f.length := by
  rw [← ov_iff (fun u => f.map (left u)) (fun v => f.map (right v)) f.length
    (by simp) (by simp)]
  simp only [ov, split]

/-- Non-adaptive OR reductions with explicit local charges. -/
structure Batch (α β : Type) where
  queries : α → List β
  localCost : α → Nat

variable {α β γ : Type}

def total (q : List α) (T : α → Nat) : Nat := (q.map T).sum

def Batch.cost (r : Batch α β) (T : β → Nat) (x : α) :=
  r.localCost x + total (r.queries x) T

def Batch.comp (r : Batch α β) (s : Batch β γ) : Batch α γ :=
  ⟨fun x => (r.queries x).flatMap s.queries, r.cost s.localCost⟩

def Batch.reduces (r : Batch α β) (P : α → Prop) (Q : β → Prop) :=
  ∀ x, P x ↔ ∃ y ∈ r.queries x, Q y

theorem Batch.valid (r : Batch α β) (s : Batch β γ)
    (P : α → Prop) (Q : β → Prop) (R : γ → Prop)
    (hr : r.reduces P Q) (hs : s.reduces Q R) :
    (r.comp s).reduces P R := by
  intro x
  unfold Batch.reduces at hr hs
  simp only [hr, hs, comp, List.mem_flatMap]
  constructor
  · rintro ⟨y,hy,z,hz,h⟩
    exact ⟨z,⟨y,hy,hz⟩,h⟩
  · rintro ⟨z,⟨y,hy,hz⟩,h⟩
    exact ⟨y,hy,z,hz,h⟩

theorem Batch.account (r : Batch α β) (s : Batch β γ) (T : γ → Nat) (x : α) :
    (r.comp s).cost T x = r.cost (s.cost T) x := by
  simp only [comp, cost, total]
  induction r.queries x with
  | nil => simp
  | cons y ys ih =>
    simp only [List.flatMap_cons, List.map_cons, List.sum_cons, List.map_append, List.sum_append,
      cost, total] at ih ⊢
    omega

theorem cap (q : List α) (T : α → Nat) (b : Nat) (h : ∀ y ∈ q, T y ≤ b) :
    total q T ≤ q.length * b := by
  induction q with
  | nil => simp [total]
  | cons y ys ih =>
    have ht := ih (fun z hz => h z (List.mem_cons_of_mem y hz))
    have hy := h y (by simp)
    simp only [total, List.map_cons, List.sum_cons, List.length_cons, Nat.succ_mul] at ht ⊢
    omega

/-- Two indexed families with an explicit dimension promise. -/
structure Vectors (I J : Type) where
  dim : Nat
  A : I → List Bool
  B : J → List Bool
  ha : ∀ i, (A i).length = dim
  hb : ∀ j, (B j).length = dim

def first (f : Formula X Y) : Vectors (X → Bool) (Y → Bool) :=
  ⟨f.length, fun u => f.map (left u), fun v => f.map (right v), by simp, by simp⟩

def second (p : Vectors I J) : Vectors I J × Nat :=
  (⟨3 * p.dim, fun i => (p.A i).flatMap red, fun j => (p.B j).flatMap blue,
    fun i => (shape (p.A i)).1.trans (by rw [p.ha]),
    fun j => (shape (p.B j)).2.trans (by rw [p.hb])⟩, p.dim)

def query (f : α → β) (C : α → Nat) : Batch α β := ⟨fun x => [f x], C⟩

def near (z : Vectors I J × Nat) := close z.1.A z.1.B z.2

theorem composed (C : Formula X Y → Nat) (D : Vectors (X → Bool) (Y → Bool) → Nat) :
    ((query first C).comp (query second D)).reduces
      (fun f => ∃ u v, f.all (hit u v) = true) near := by
  apply Batch.valid _ _ _ (fun p => ov p.A p.B) _
  · intro f
    simp only [query, List.mem_singleton, exists_eq_left, first, ov, split]
  · intro p
    simp only [query, List.mem_singleton, exists_eq_left]
    exact ov_iff p.A p.B p.dim p.ha p.hb

theorem charges (C : Formula X Y → Nat) (D : Vectors (X → Bool) (Y → Bool) → Nat)
    (T : Vectors (X → Bool) (Y → Bool) × Nat → Nat) (f : Formula X Y) :
    ((query first C).comp (query second D)).cost T f =
      C f + (D (first f) + T (second (first f))) := by
  rw [Batch.account]
  simp [query, Batch.cost, total]

#print axioms composed
#print axioms charges

def spike (n : Nat) := if n = 1 then 100 else 1
example : 1 ≤ 2 ∧ total [1] spike > 1 * spike 2 := by decide
example : ham ([true].flatMap red) ([true].flatMap blue) = 3 := by decide
example : ham ([true].flatMap red) ([].flatMap blue) ≠ 1 + 2 * dot [true] [] := by decide

#print axioms shape
#print axioms distance
#print axioms ov_iff
#print axioms miss
#print axioms split
#print axioms chain
#print axioms Batch.valid
#print axioms Batch.account
#print axioms cap
end Fine
