import Encoder

/-! Decode a uniform table of paired coordinates in the final RAM memory.
    The decoding functions specify a layout. They do not execute a Hamming solver. -/

namespace Fine.Encoder
open EndStatement
variable {W n d : Nat}

def bit (m : Mem W) (i : Nat) := decide ((m ↑i).toInt = 1)

def lane (m : Mem W) (a : Nat) : Nat → List Bool
  | 0 => []
  | k+1 => bit m a :: bit m (a+1) :: bit m (a+2) :: lane m (a+6) k

theorem bit_read (hw : W > 0) (h1 : 1 < 2^(W-1))
    (m : Mem W) (a : Nat) (x : Bool) (h : m ↑a = word W x) : bit m a = x := by
  unfold bit
  have small : x.toNat ≤ 1 := by cases x <;> decide
  rw [h, word, addr hw (Nat.lt_of_le_of_lt small h1)]
  cases x <;> decide

theorem row (hw : W > 0) (h1 : 1 < 2^(W-1))
    (m : Mem W) (a : Nat) (xs ys : List Bool) (hlen : xs.length = ys.length)
    (hm : holds m a ((xs.zip ys).flatMap output)) :
    lane m a xs.length = xs.flatMap red ∧ lane m (a+3) xs.length = ys.flatMap blue := by
  induction xs generalizing a ys with
  | nil =>
    cases ys with
    | nil => exact ⟨rfl, rfl⟩
    | cons => contradiction
  | cons x xs ih =>
    cases ys with
    | nil => contradiction
    | cons y ys =>
      rw [List.zip_cons_cons, List.flatMap_cons, holds_append] at hm
      have step (i : Nat) (hi : i < 6) :
          bit m (a+i) = (output (x,y))[i]'hi :=
        bit_read hw h1 _ _ _ (hm.1 i hi)
      have e := ih (a+6) ys (Nat.succ.inj hlen) hm.2
      rw [List.length_cons, lane, lane]
      have first := step 0 (by decide)
      rw [Nat.add_zero] at first
      rw [first, step 1 (by decide), step 2 (by decide),
          step 3 (by decide), step 4 (by decide), step 5 (by decide),
          show a+3+6 = a+6+3 by omega, e.1, e.2]
      exact ⟨rfl, rfl⟩

theorem output_length (xs : List Pair) :
    (xs.flatMap output).length = 6 * xs.length := by
  induction xs with
  | nil => rfl
  | cons p xs ih =>
    rw [List.flatMap_cons, List.length_append, ih, List.length_cons,
      show (output p).length = 6 by rfl]
    omega

theorem rectangular (f : Fin n → List Pair) (hf : ∀ i, (f i).length = d) :
    (List.ofFn f).flatten.length = n*d := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [List.ofFn_succ, List.flatten_cons, List.length_append, hf,
        ih (fun i => f i.succ) (fun i => hf i.succ), Nat.succ_mul, Nat.add_comm]

theorem slice (f : Fin n → List Pair) (hf : ∀ i, (f i).length = d)
    (m : Mem W) (a : Nat) (hm : holds m a ((List.ofFn f).flatten.flatMap output))
    (i : Fin n) : holds m (a+6*d*i.val) ((f i).flatMap output) := by
  induction n generalizing a with
  | zero => exact Fin.elim0 i
  | succ n ih =>
    rw [List.ofFn_succ, List.flatten_cons, List.flatMap_append, holds_append,
        output_length, hf] at hm
    cases i using Fin.cases with
    | zero =>
      rw [Fin.val_zero, Nat.mul_zero, Nat.add_zero]
      exact hm.1
    | succ i =>
      rw [Fin.val_succ, Nat.mul_succ, Nat.add_comm (6*d*i.val), ← Nat.add_assoc]
      exact ih (fun j => f j.succ) (fun j => hf j.succ) (a+6*d) hm.2 i

def pairs (p : Vectors (Fin n) (Fin n)) (i : Fin n) := (p.A i).zip (p.B i)

theorem pairs_length (p : Vectors (Fin n) (Fin n)) (i : Fin n) :
    (pairs p i).length = p.dim := by simp [pairs, p.ha, p.hb]

def cells (p : Vectors (Fin n) (Fin n)) := (List.ofFn (pairs p)).flatten

def family (m : Mem W) (n d offset : Nat) (i : Fin n) :=
  lane m (2*(n*d)+1+6*d*i.val+offset) d

theorem table (p : Vectors (Fin n) (Fin n)) (hw : W ≥ 5*((n*p.dim).log2+1)) :
    ∃ r, exec program (cost (n*p.dim)) 0 (start W (cells p)) = some (true,r) ∧
      frame (start W (cells p)) r (2*(n*p.dim)+1) (6*(n*p.dim)) ∧
      family r n p.dim 0 = (second p).1.A ∧ family r n p.dim 3 = (second p).1.B ∧
      (ov p.A p.B ↔ close (family r n p.dim 0) (family r n p.dim 3) p.dim) := by
  have he : (cells p).length = n*p.dim := rectangular (pairs p) (pairs_length p)
  obtain ⟨hw', hs, h1⟩ := width _ _ hw
  obtain ⟨r, run, out, safe⟩ := (at_cost (cells p) hw' (by rw [he]; exact hs)).1
  rw [he] at run out safe
  have er (i : Fin n) : family r n p.dim 0 i = (second p).1.A i ∧
                    family r n p.dim 3 i = (second p).1.B i := by
    have h := row hw' h1 r _ (p.A i) (p.B i) ((p.ha i).trans (p.hb i).symm)
      (slice (pairs p) (pairs_length p) r _ out i)
    rw [p.ha] at h
    exact h
  have ha := funext (fun i => (er i).1)
  have hb := funext (fun i => (er i).2)
  refine ⟨r, run, safe, ha, hb, ?_⟩
  rw [ha, hb]
  exact ov_iff p.A p.B p.dim p.ha p.hb

/-- Same input bit pairs, different shapes and different OV answers. -/
def singleRow : Vectors (Fin 1) (Fin 1) :=
  ⟨2, fun _ => [true,false], fun _ => [true,false], by simp, by simp⟩
def twoRows : Vectors (Fin 2) (Fin 2) :=
  ⟨1, fun i => [decide (i.val = 0)], fun i => [decide (i.val = 0)], by simp, by simp⟩

example : cells singleRow = cells twoRows := by decide +kernel
example : ¬ ov singleRow.A singleRow.B := by
  rintro ⟨i, j, h⟩
  change 1 = 0 at h
  contradiction
example : ov twoRows.A twoRows.B := ⟨1, 1, rfl⟩

#print axioms table
end Fine.Encoder
