import Machine

/-! A fixed-program transducer for interleaved pairs of Boolean coordinates. -/

namespace Fine.Encoder
open EndStatement
variable {W : Nat}

abbrev Mem (W : Nat) := Int → BitVec W
abbrev Pair := Bool × Bool

def program : List Instr :=
  [ -- 0..5. Initialize ONE, ZERO, negative counter and the two cursors.
   .one (-1), .sub (-5) (-1) (-1), .sub (-4) (-5) 0, .one (-2),
   .add (-3) 0 0, .add (-3) (-3) (-1),
   .bltz (-4) 8, .accept,
   -- 8..15. Emit (x,x,0) and advance the input cursor.
   .load (-6) (-2), .store (-3) (-6), .add (-3) (-3) (-1),
   .store (-3) (-6), .add (-3) (-3) (-1),
   .store (-3) (-5), .add (-3) (-3) (-1), .add (-2) (-2) (-1),
   -- 16..25. Emit (1-y,0,y), advance the input cursor and counter.
   .load (-7) (-2), .sub (-8) (-1) (-7),
   .store (-3) (-8), .add (-3) (-3) (-1),
   .store (-3) (-5), .add (-3) (-3) (-1),
   .store (-3) (-7), .add (-3) (-3) (-1),
   .add (-2) (-2) (-1), .add (-4) (-4) (-1),
   .bltz (-4) 8, .accept]

def input (p : Pair) := [p.1, p.2]
def output (p : Pair) := red p.1 ++ blue p.2

def holds (m : Mem W) (a : Nat) (xs : List Bool) : Prop :=
  ∀ j (h : j < xs.length), m ↑(a+j) = word W xs[j]

def frame (m r : Mem W) (b n : Nat) : Prop :=
  ∀ i : Int, i < -8 ∨ (0 ≤ i ∧ i < b) ∨ (b : Int) + n ≤ i → r i = m i

structure Ready (m : Mem W) (a b n : Nat) : Prop where
  one : m (-1) = 1
  src : m (-2) = BitVec.ofNat W a
  dst : m (-3) = BitVec.ofNat W b
  count : m (-4) = BitVec.ofInt W (-(n : Int))
  zero : m (-5) = 0

def put (m : Mem W) (i : Int) (v : BitVec W) : Mem W :=
  fun j => if j = i then v else m j

def write (m : Mem W) : Instr → Mem W
  | .one i => put m i 1
  | .add i j k => put m i (m j + m k)
  | .sub i j k => put m i (m j - m k)
  | .load i j => put m i (m (m j).toInt)
  | .store i j => put m (m i).toInt (m j)
  | _ => m

def init (m : Mem W) := (program.take 6).foldl write m

def actions : List Instr := (program.drop 8).take 18

def body (m : Mem W) := actions.foldl write m

theorem init_exec (t : Nat) (m : Mem W) :
    exec program (t + 6) 0 m = exec program t 6 (init m) := by rfl

theorem body_exec (t : Nat) (m : Mem W) :
    exec program (t + 18) 8 m = exec program t 26 (body m) := by rfl

theorem addr {a : Nat} (hw : W > 0) (h : a < 2^(W-1)) :
    (BitVec.ofNat W a).toInt = (a : Int) := by
  change (BitVec.ofInt W (a : Int)).toInt = _
  apply BitVec.toInt_ofInt_eq_self hw
  all_goals
    have e : ((2^(W-1) : Nat) : Int) = 2^(W-1) := by simp
    omega

theorem inc (a : Nat) : BitVec.ofNat W a + 1 = BitVec.ofNat W (a + 1) := by
  rw [BitVec.ofNat_add]
  rfl

theorem count_inc (n : Nat) :
    BitVec.ofInt W (-(↑(n+1) : Int)) + 1 = BitVec.ofInt W (-(n : Int)) := by
  change BitVec.ofInt W _ + BitVec.ofInt W 1 = _
  rw [← BitVec.ofInt_add, show -(↑(n+1) : Int) + 1 = -(n : Int) by omega]

theorem flip (y : Bool) : 1 - word W y = word W (!y) := by
  cases y <;> simp [word, Bool.toNat]

theorem init_ready (m : Mem W) (n : Nat) (h : m 0 = BitVec.ofNat W n) :
    Ready (init m) 1 (2*n+1) n := by
  constructor <;> simp [init, program, write, put, h, BitVec.ofInt_neg, ← BitVec.ofNat_add,
    Nat.two_mul]

theorem init_frame (m : Mem W) (i : Int) (hi : i < -8 ∨ 0 ≤ i) : init m i = m i := by
  simp [init, program, write, put, show i ≠ -1 by omega, show i ≠ -2 by omega,
    show i ≠ -3 by omega, show i ≠ -4 by omega, show i ≠ -5 by omega]

theorem read_same (m : Mem W) (i : Int) (v : BitVec W) :
    put m i v i = v := by simp [put]

theorem read_other (m : Mem W) (i j : Int) (v : BitVec W) (h : i ≠ j) :
    put m j v i = m i := by simp [put, h]

def emit (m : Mem W) (a b n : Nat) (x y : Bool) : Mem W :=
  let m := put m (-6) (word W x)
  let m := put m ↑b (word W x)
  let m := put m (-3) (BitVec.ofNat W (b+1))
  let m := put m ↑(b+1) (word W x)
  let m := put m (-3) (BitVec.ofNat W (b+2))
  let m := put m ↑(b+2) 0
  let m := put m (-3) (BitVec.ofNat W (b+3))
  let m := put m (-2) (BitVec.ofNat W (a+1))
  let m := put m (-7) (word W y)
  let m := put m (-8) (word W (!y))
  let m := put m ↑(b+3) (word W (!y))
  let m := put m (-3) (BitVec.ofNat W (b+4))
  let m := put m ↑(b+4) 0
  let m := put m (-3) (BitVec.ofNat W (b+5))
  let m := put m ↑(b+5) (word W y)
  let m := put m (-3) (BitVec.ofNat W (b+6))
  let m := put m (-2) (BitVec.ofNat W (a+2))
  put m (-4) (BitVec.ofInt W (-(n : Int)))

theorem body_eq (m : Mem W) (a b n : Nat) (x y : Bool)
    (hw : W > 0) (hab : a+2 ≤ b) (hb : b+6 ≤ 2^(W-1))
    (hr : Ready m a b (n+1)) (hx : m ↑a = word W x) (hy : m ↑(a+1) = word W y) :
    body m = emit m a b n x y := by
  simp (disch := omega) only [body, actions, program, List.drop_succ_cons, List.drop_zero,
    List.take_succ_cons, List.take_zero, List.foldl_cons, List.foldl_nil, write,
    read_same, read_other, hr.src, hr.dst, hr.one, hr.zero, hr.count, addr hw, hx, hy,
    inc, count_inc, flip]
  rfl

theorem emit_ready (m : Mem W) (a b n : Nat) (x y : Bool)
    (hr : Ready m a b (n+1)) :
    Ready (emit m a b n x y) (a+2) (b+6) n := by
  constructor <;> simp (disch := omega) only [emit, read_same, read_other, hr.one, hr.zero]

theorem emit_frame (m : Mem W) (a b n : Nat) (x y : Bool) :
    frame m (emit m a b n x y) b 6 := by
  intro i hi
  simp (disch := omega) only [emit, read_other]

theorem emit_holds (m : Mem W) (a b n : Nat) (x y : Bool) :
    holds (emit m a b n x y) b (output (x,y)) := by
  intro j h
  change j < 6 at h
  have : j = 0 ∨ j = 1 ∨ j = 2 ∨ j = 3 ∨ j = 4 ∨ j = 5 := by omega
  rcases this with rfl|rfl|rfl|rfl|rfl|rfl <;>
    simp (disch := omega) only [emit, read_other, read_same, Nat.add_zero] <;> rfl

theorem input_length (xs : List Pair) :
    (xs.flatMap input).length = 2 * xs.length := by
  induction xs with
  | nil => rfl
  | cons p xs ih => simp [input] at *; omega

theorem holds_append (m : Mem W) (a : Nat) (xs ys : List Bool) :
    holds m a (xs ++ ys) ↔ holds m a xs ∧ holds m (a + xs.length) ys := by
  constructor
  · intro h
    constructor
    · intro j hj
      rw [h j (by simp; omega), List.getElem_append_left hj]
    · intro j hj
      rw [Nat.add_assoc, h (xs.length+j) (by simp [hj]), List.getElem_append_right (by omega)]
      simp
  · rintro ⟨h₁,h₂⟩ j hj
    rw [List.length_append] at hj
    by_cases h : j < xs.length
    · rw [List.getElem_append_left h, h₁]
    · rw [List.getElem_append_right (by omega)]
      have e := h₂ (j - xs.length) (by omega)
      rw [show a+xs.length+(j-xs.length) = a+j by omega] at e
      exact e

theorem guard (m : Mem W) (pc t : Nat) (hp : pc = 6 ∨ pc = 26) :
    exec program (t+1) pc m =
      exec program t (if (m (-4)).toInt < 0 then 8 else pc+1) m := by
  rcases hp with rfl|rfl <;> rfl

def finish (t : Nat) (m : Mem W) : Option (Bool × Mem W) :=
  if t = 0 then none else some (true,m)

theorem done (m : Mem W) (pc t : Nat) (hp : pc = 6 ∨ pc = 26) :
    exec program t (pc+1) m = finish t m := by
  rcases hp with rfl|rfl <;> cases t <;> rfl

theorem count_read (m : Mem W) (a b n : Nat)
    (hw : W > 0) (hb : b + 6*n ≤ 2^(W-1)) (hr : Ready m a b n) :
    (m (-4)).toInt = -(n : Int) := by
  rw [hr.count]
  have e : ((2^(W-1) : Nat) : Int) = 2^(W-1) := by simp
  have hp := Nat.two_pow_pos (W-1)
  apply BitVec.toInt_ofInt_eq_self hw <;> omega

theorem loop (xs : List Pair) (a b pc : Nat) (m : Mem W)
    (hw : W > 0) (hab : a + 2*xs.length ≤ b)
    (hb : b + 6*xs.length ≤ 2^(W-1))
    (hp : pc = 6 ∨ pc = 26) (hr : Ready m a b xs.length)
    (hi : holds m a (xs.flatMap input)) :
    ∃ r, (∀ t, exec program (t + 19*xs.length + 1) pc m = finish t r) ∧
      holds r b (xs.flatMap output) ∧ frame m r b (6*xs.length) := by
  induction xs generalizing a b pc m with
  | nil =>
    refine ⟨m, ?_, ?_, ?_⟩
    · intro t
      rw [guard m pc _ hp, count_read _ _ _ _ hw hb hr]
      simp only [List.length_nil, Nat.mul_zero, Nat.add_zero, Int.natCast_zero,
        Int.neg_zero, Int.lt_irrefl, ite_false, done m pc t hp]
    · intro j hj
      exact False.elim (Nat.not_lt_zero _ hj)
    · intro i _
      rfl
  | cons p xs ih =>
    rcases p with ⟨x,y⟩
    rw [List.length_cons] at hab hb hr
    rw [List.flatMap_cons, holds_append] at hi
    have hx : m ↑a = word W x := hi.1 0 (Nat.zero_lt_succ 1)
    have hy : m ↑(a+1) = word W y := hi.1 1 (Nat.lt_succ_self 1)
    let next := emit m a b xs.length x y
    have fr : frame m next b 6 := emit_frame _ _ _ _ _ _
    have tail : holds next (a+2) (xs.flatMap input) := by
      intro j hj
      rw [input_length] at hj
      rw [fr _ (by omega)]
      exact hi.2 j (by rw [input_length]; exact hj)
    obtain ⟨r, run, out, safe⟩ := ih (a+2) (b+6) 26 next (by omega) (by omega)
      (Or.inr rfl) (emit_ready _ _ _ _ _ _ hr) tail
    refine ⟨r, ?_, ?_, ?_⟩
    · intro t
      rw [guard m pc _ hp, count_read _ _ _ _ hw hb hr, ite_eq_left (by omega),
        List.length_cons, show t + 19*(xs.length+1) = t + 19*xs.length + 1 + 18 by omega,
        body_exec, body_eq m a b xs.length x y hw (by omega) (by omega) hr hx hy]
      exact run t
    · rw [List.flatMap_cons, holds_append]
      refine ⟨?_, out⟩
      intro j hj
      change j < 6 at hj
      rw [safe _ (by omega)]
      exact emit_holds m a b xs.length x y j hj
    · intro i hi
      rw [List.length_cons] at hi
      rw [safe _ (by omega), fr _ (by omega)]

/-- After initialization the output cursor is 2n+1.
    The highest data address is 8n. No assumption on cells outside the input. -/
theorem encode (xs : List Pair) (m : Mem W) (hw : W > 0)
    (hspace : 8 * xs.length < 2^(W-1))
    (hn : m 0 = BitVec.ofNat W xs.length) (hi : holds m 1 (xs.flatMap input)) :
    ∃ r, (∀ t, exec program (t + 19*xs.length + 7) 0 m = finish t r) ∧
      holds r (2*xs.length+1) (xs.flatMap output) ∧
      frame m r (2*xs.length+1) (6*xs.length) := by
  have hi' : holds (init m) 1 (xs.flatMap input) := by
    intro j hj
    rw [init_frame m _ (by omega), hi]
  obtain ⟨r, run, out, safe⟩ := loop xs 1 (2*xs.length+1) 6 (init m) hw
    (by omega) (by omega) (Or.inl rfl) (init_ready m _ hn) hi'
  refine ⟨r, ?_, out, ?_⟩
  · intro t
    rw [show t+19*xs.length+7 = t+19*xs.length+1+6 by omega, init_exec, run]
  · intro i h
    rw [safe i h, init_frame m i (by omega)]

def bits (xs : List Pair) : List Int :=
  (xs.flatMap input).map (fun x => x.toNat)

def problem : Problem where
  Instance n := {xs : List Pair // xs.length = n}
  input xs := bits xs.val
  output xs out := ∀ j (hj : j < (xs.val.flatMap output).length),
    out j = ((xs.val.flatMap output)[j].toNat : Int)

def start (W : Nat) (xs : List Pair) : Mem W :=
  loadWords W ((xs.length : Int) :: bits xs)

theorem start_input (xs : List Pair) :
    holds (start W xs) 1 (xs.flatMap input) := by
  intro j hj
  simp [start, loadWords, Nat.add_comm 1 j, List.getD_eq_getElem?_getD,
    bits, List.getElem?_eq_getElem hj, word]
  omega

def cost (n : Nat) := 19*n+8

theorem at_cost (xs : List Pair) (hw : W > 0) (hspace : 8 * xs.length < 2^(W-1)) :
    (∃ r, exec program (cost xs.length) 0 (start W xs) = some (true,r) ∧
      holds r (2*xs.length+1) (xs.flatMap output) ∧
      frame (start W xs) r (2*xs.length+1) (6*xs.length)) ∧
    exec program (cost xs.length - 1) 0 (start W xs) = none := by
  have hn : start W xs 0 = BitVec.ofNat W xs.length := by simp [start, loadWords]
  obtain ⟨r, run, out, safe⟩ := encode xs (start W xs) hw hspace hn (start_input xs)
  refine ⟨⟨r, ?_, out, safe⟩, ?_⟩
  · rw [show cost xs.length = 1 + 19*xs.length+7 by unfold cost; omega, run]
    rfl
  · rw [show cost xs.length - 1 = 0 + 19*xs.length+7 by unfold cost; omega, run]
    rfl

theorem width (n W : Nat) (h : W ≥ 5*(Nat.log2 n+1)) :
    W > 0 ∧ 8*n < 2^(W-1) ∧ 1 < 2^(W-1) := by
  have hi := Nat.lt_log2_self (n := n)
  have hpow := Nat.pow_le_pow_right (by decide : 0 < 2)
    (show n.log2+1+3 ≤ W-1 by omega)
  rw [Nat.pow_add (2 : Nat) _ 3] at hpow
  omega

theorem solved (xs : List Pair) (hw : W ≥ 5*(Nat.log2 xs.length+1)) :
    problem.SolvedBy (n := xs.length) ⟨xs, rfl⟩ program W (cost xs.length) := by
  obtain ⟨hw', hspace, hbit⟩ := width _ _ hw
  obtain ⟨r, run, out, _⟩ := (at_cost xs hw' hspace).1
  refine ⟨true, r, run, iff_of_true rfl trivial, ?_⟩
  change ∀ j (hj : j < (xs.flatMap output).length),
    (r ↑(1 + (bits xs).length + j)).toInt = ((xs.flatMap output)[j].toNat : Int)
  intro j hj
  rw [show 1+(bits xs).length = 2*xs.length+1 by
    rw [bits, List.length_map, input_length, Nat.add_comm], out j hj, word]
  apply addr hw'
  cases (xs.flatMap output)[j] <;> simp [Bool.toNat] <;> omega

theorem linear : problem.SolvedInTime 1 := by
  intro κ
  refine ⟨program, 5, cost, ?_, ?_⟩
  · refine ⟨23, ?_⟩
    intro n hn
    change cost n ^ 1 ≤ 23 * n ^ 1
    simp [cost]
    omega
  · intro n x _ W hw
    change {xs : List Pair // xs.length = n} at x
    rcases x with ⟨xs, rfl⟩
    exact solved xs hw

theorem early (P : List Instr) (pc t b : Nat) (m : Mem W)
    (h : t ≤ b) (hb : exec P b pc m = none) : exec P t pc m = none := by
  induction b generalizing t pc m with
  | zero =>
    rw [show t = 0 by omega]
    rfl
  | succ b ih =>
    cases t with
    | zero => rfl
    | succ t =>
      rw [exec] at hb ⊢
      cases eq : P.getD pc .reject <;> simp only [eq] at hb ⊢ <;>
        first | contradiction | exact ih _ _ _ (by omega) hb

theorem insufficient (xs : List Pair) (hw : W > 0) (hspace : 8 * xs.length < 2^(W-1))
    (t : Nat) (h : t < cost xs.length) :
    exec program t 0 (start W xs) = none :=
  early _ _ _ (cost xs.length - 1) _ (by omega) (at_cost xs hw hspace).2

/-- At W=4 the final store to address 8 aliases the register at -8. -/
def lastCell (W : Nat) : Option Int :=
  (exec program (cost 1) 0 (start W [(false, true)])).map fun result =>
    (result.2 8).toInt

example : lastCell 4 = some 0 := by decide +kernel
example : lastCell 5 = some 1 := by decide +kernel
example : cost 0 = 8 := by decide
example : program.length = 28 := by decide

#print axioms linear
#print axioms at_cost
#print axioms encode
#print axioms insufficient

end Fine.Encoder
