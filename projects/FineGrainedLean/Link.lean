import Table

/-! Replace accepting exits by branches to a consumer at an absolute entry point. -/
namespace Fine.Encoder.Link
open EndStatement
variable {W : Nat}

def patch (entry : Nat) : Instr → Instr
  | .accept => .bltz (-9) entry
  | i => i

def link (P Q : List Instr) := (P.map (patch P.length)) ++ Q

theorem fetch (P Q : List Instr) (pc : Nat) (h : P.getD pc .reject ≠ .reject) :
    (link P Q).getD pc .reject = patch P.length (P.getD pc .reject) := by
  by_cases hpc : pc < P.length
  · simp only [link, List.getD_eq_getElem?_getD, List.getElem?_append_left
      (show pc < (P.map (patch P.length)).length by simpa using hpc),
      List.getElem?_map, List.getElem?_eq_getElem hpc, Option.map_some, Option.getD_some]
  · simp [List.getD_eq_getElem?_getD, List.getElem?_eq_none (by omega : P.length ≤ pc)] at h

/-- An exact successful run of P transfers control at exactly its old cost.
    Q uses absolute labels. Only the exit value of register -9 is constrained. -/
theorem transfer (P Q : List Instr) (t pc : Nat) (m r : Mem W)
    (hit : exec P (t+1) pc m = some (true,r)) (miss : exec P t pc m = none)
    (neg : (r (-9)).toInt < 0) (s : Nat) :
    exec (link P Q) (t+1+s) pc m = exec (link P Q) s P.length r := by
  induction t generalizing pc m with
  | zero =>
    rw [exec] at hit
    rw [Nat.add_comm 1 s, exec, fetch _ _ _ (by intro h; rw [h] at hit; cases hit)]
    cases e : P.getD pc .reject <;> simp only [e, patch, exec] at hit ⊢ <;>
      try contradiction
    all_goals cases hit
    rw [ite_eq_left neg]
  | succ t ih =>
    rw [exec] at hit miss
    rw [show t+1+1+s = t+1+s+1 by omega, exec,
      fetch _ _ _ (by intro h; rw [h] at hit; cases hit)]
    cases e : P.getD pc .reject <;> simp only [e, patch] at hit miss ⊢ <;>
      first | contradiction | exact ih _ _ hit miss

/-- Header cells -9..-12 hold a negative sentinel, d, red index, blue index.
    The encoder's L header is at 0. The consumer uses the same scratch area.
    The red first and blue last components recover the original two bits. -/
def scan : List Instr :=
  [ -- 28..41
    .one (-1), .add (-6) (-1) (-1), .add (-6) (-6) (-1), .add (-6) (-6) (-6),
    .mul (-8) (-6) (-10), .add (-7) 0 0,
    .mul (-2) (-8) (-11), .add (-2) (-2) (-7), .add (-2) (-2) (-1),
    .mul (-3) (-8) (-12), .add (-3) (-3) (-7), .add (-3) (-3) (-6),
    .sub (-5) (-1) (-1), .sub (-4) (-5) (-10),
    -- 42..46. Cell -5 holds minus the dot product.
    .bltz (-4) 47, .sub (-7) (-10) (-5), .sub (-7) (-7) (-5),
    .bltz (-5) 55, .accept,
    -- 47..54
    .load (-7) (-2), .load (-8) (-3), .mul (-7) (-7) (-8),
    .sub (-5) (-5) (-7), .add (-2) (-2) (-6), .add (-3) (-3) (-6),
    .add (-4) (-4) (-1), .bltz (-9) 42,
    -- 55
    .reject ]

def code := link program scan

structure Header (m : Mem W) (L d i j : Nat) : Prop where
  sentinel : (m (-9)).toInt < 0
  size : m 0 = BitVec.ofNat W L
  dim : m (-10) = BitVec.ofNat W d
  redIndex : m (-11) = BitVec.ofNat W i
  blueIndex : m (-12) = BitVec.ofNat W j

def kept (m r : Mem W) := ∀ z : Int, z < -8 ∨ 0 ≤ z → r z = m z

structure State (m : Mem W) (a b k u d : Nat) : Prop where
  sentinel : (m (-9)).toInt < 0
  dim : m (-10) = BitVec.ofNat W d
  one : m (-1) = 1
  six : m (-6) = BitVec.ofNat W 6
  redPtr : m (-2) = BitVec.ofNat W a
  bluePtr : m (-3) = BitVec.ofNat W b
  count : m (-4) = BitVec.ofInt W (-(k : Int))
  score : m (-5) = BitVec.ofInt W (-(u : Int))

def update (m : Mem W) : Instr → Mem W
  | .mul i j k => put m i (m j * m k)
  | ins => write m ins

def setup (m : Mem W) := (scan.take 14).foldl update m
def tick (m : Mem W) := ((scan.drop 19).take 7).foldl update m
def finalMem (m : Mem W) :=
  put (put m (-7) (m (-10) - m (-5))) (-7) (m (-10) - m (-5) - m (-5))

theorem setup_exec (m : Mem W) (t : Nat) :
    exec code (t+14) 28 m = exec code t 42 (setup m) := by rfl

theorem setup_kept (m : Mem W) : kept m (setup m) := by
  intro z hz
  simp (disch := omega) only [setup, scan, List.take_succ_cons, List.take_zero,
    List.foldl_cons, List.foldl_nil, update, write, read_other]

theorem setup_state (m : Mem W) (L d i j : Nat) (h : Header m L d i j) :
    State (setup m) (2*L+1+6*d*i) (2*L+6+6*d*j) d 0 d := by
  constructor
  · rw [setup_kept m _ (by omega)]
    exact h.sentinel
  · rw [setup_kept m _ (by omega)]
    exact h.dim
  all_goals
    simp [setup, scan, update, write, put, h.dim, h.size, h.redIndex, h.blueIndex,
      BitVec.ofInt_neg, ← BitVec.ofNat_add, ← BitVec.ofNat_mul, Nat.two_mul,
      Nat.add_comm, Nat.add_left_comm, Nat.add_assoc]

theorem tick_exec (m : Mem W) (t : Nat) (h : (m (-9)).toInt < 0) :
    exec code (t+8) 47 m = exec code t 42 (tick m) := by
  change exec code t (if (tick m (-9)).toInt < 0 then 42 else 55) (tick m) = _
  have e : tick m (-9) = m (-9) := by rfl
  rw [e, ite_eq_left h]

theorem tick_kept (m : Mem W) : kept m (tick m) := by
  intro z hz
  simp (disch := omega) only [tick, scan, List.drop_succ_cons, List.drop_zero,
    List.take_succ_cons, List.take_zero, List.foldl_cons, List.foldl_nil, update, write, read_other]

theorem score_step (u : Nat) (x y : Bool) :
    BitVec.ofInt W (-(u : Int)) - word W x * word W y =
      BitVec.ofInt W (-((u+(x && y).toNat : Nat) : Int)) := by
  rw [word, word, ← BitVec.ofNat_mul, show x.toNat * y.toNat = (x && y).toNat by
    cases x <;> cases y <;> rfl]
  change BitVec.ofInt W _ - BitVec.ofInt W (↑(x && y).toNat) = _
  rw [BitVec.sub_eq_add_neg, ← BitVec.ofInt_neg, ← BitVec.ofInt_add]
  congr 1
  omega

theorem tick_state (m : Mem W) (a b k u d : Nat) (x y : Bool)
    (hw : W > 0) (ha : a < 2^(W-1)) (hb : b < 2^(W-1))
    (h : State m a b (k+1) u d) (hx : m ↑a = word W x) (hy : m ↑b = word W y) :
    State (tick m) (a+6) (b+6) k (u+(x && y).toNat) d := by
  constructor
  · rw [tick_kept m _ (by omega)]
    exact h.sentinel
  · rw [tick_kept m _ (by omega)]
    exact h.dim
  all_goals
    simp (disch := omega) only [tick, scan, List.drop_succ_cons, List.drop_zero,
      List.take_succ_cons, List.take_zero, List.foldl_cons, List.foldl_nil, update, write,
      read_same, read_other, h.redPtr, h.bluePtr, h.one, h.six, h.count, h.score,
      addr hw, hx, hy, count_inc, score_step]
  all_goals rw [← BitVec.ofNat_add]

def Aligned (m : Mem W) : Nat → List Bool → Prop
  | _, [] => True
  | a, x::xs => m ↑a = word W x ∧ Aligned m (a+6) xs

theorem aligned_pair (m : Mem W) (a : Nat) (xs ys : List Bool)
    (hl : xs.length = ys.length) (h : holds m a ((xs.zip ys).flatMap output)) :
    Aligned m a xs ∧ Aligned m (a+5) ys := by
  induction xs generalizing ys a with
  | nil =>
    cases ys with
    | nil => exact ⟨trivial, trivial⟩
    | cons => contradiction
  | cons x xs ih =>
    cases ys with
    | nil => contradiction
    | cons y ys =>
      rw [List.zip_cons_cons, List.flatMap_cons, holds_append] at h
      obtain ⟨hx,hy⟩ := ih (a+6) ys (Nat.succ.inj hl) h.2
      rw [Aligned, Aligned, show a+5+6 = a+6+5 by omega]
      exact ⟨⟨h.1 0 (Nat.zero_lt_succ 5), hx⟩, ⟨h.1 5 (Nat.lt_succ_self 5), hy⟩⟩

theorem keep_data (m r : Mem W) (h : kept m r) (a : Nat) (xs : List Bool)
    (ha : Aligned m a xs) : Aligned r a xs := by
  induction xs generalizing a with
  | nil => trivial
  | cons x xs ih =>
    rw [Aligned] at ha ⊢
    rw [h _ (by omega)]
    exact ⟨ha.1, ih _ ha.2⟩

theorem read_neg (hw : W > 0) {k : Nat} (hk : k < 2^(W-1)) :
    (BitVec.ofInt W (-(k : Int))).toInt = -(k : Int) := by
  have e : ((2^(W-1) : Nat) : Int) = 2^(W-1) := by simp
  apply BitVec.toInt_ofInt_eq_self hw <;> omega

theorem guard_exec (m : Mem W) (t : Nat) :
    exec code (t+1) 42 m =
      exec code t (if (m (-4)).toInt < 0 then 47 else 43) m := by rfl

/-- Execute all successful guards and their bodies. Bounds apply to
    dereferenced cells, so even a final pointer wrap is harmless. -/
theorem walk (xs ys : List Bool) (m : Mem W) (a b u d : Nat)
    (hw : W > 0) (hd : 3*d < 2^(W-1)) (hu : u + xs.length ≤ d)
    (ha : a+6*xs.length ≤ 2^(W-1)+5) (hb : b+6*xs.length ≤ 2^(W-1)+5)
    (hl : xs.length = ys.length)
    (h : State m a b xs.length u d) (hx : Aligned m a xs) (hy : Aligned m b ys) :
    ∃ r, (∀ t, exec code (t+9*xs.length) 42 m = exec code t 42 r) ∧
      State r (a+6*xs.length) (b+6*xs.length) 0 (u+dot xs ys) d ∧
      u+dot xs ys ≤ d ∧ kept m r := by
  induction xs generalizing ys m a b u with
  | nil =>
    cases ys with
    | nil => exact ⟨m, fun _ => rfl, h, hu, fun _ _ => rfl⟩
    | cons => contradiction
  | cons x xs ih =>
    cases ys with
    | nil => contradiction
    | cons y ys =>
      rw [Aligned] at hx hy
      rw [List.length_cons] at hu ha hb h
      have hs := tick_state m a b xs.length u d x y hw (by omega) (by omega) h hx.1 hy.1
      have keep := tick_kept m
      obtain ⟨r, run, ready, bound, safe⟩ := ih ys (tick m) (a+6) (b+6) (u+(x && y).toNat)
        (by have : (x && y).toNat ≤ 1 := by cases x <;> cases y <;> decide
            omega)
        (by omega) (by omega) (Nat.succ.inj hl) hs
        (keep_data _ _ keep _ _ hx.2) (keep_data _ _ keep _ _ hy.2)
      rw [List.length_cons, dot, ← Nat.add_assoc u,
        show a+6*(xs.length+1) = a+6+6*xs.length by omega,
        show b+6*(xs.length+1) = b+6+6*xs.length by omega]
      refine ⟨r, ?_, ready, bound, fun z hz => (safe z hz).trans (keep z hz)⟩
      intro t
      rw [show t+9*(xs.length+1) = t+9*xs.length+8+1 by omega, guard_exec, h.count,
        read_neg hw (by omega), ite_eq_left (by omega), tick_exec _ _ h.sentinel, run]

def verdict (t u : Nat) (m : Mem W) : Option (Bool × Mem W) :=
  if t = 0 then none else some (decide (u = 0), m)

theorem exit_exec (m : Mem W) (t : Nat) :
    exec code (t+3) 43 m =
      exec code t (if (m (-5)).toInt < 0 then 55 else 46) (finalMem m) := by rfl

theorem exit_run (m : Mem W) (a b u d : Nat) (hw : W > 0) (hd : 3*d < 2^(W-1))
    (hu : u ≤ d) (h : State m a b 0 u d) :
    (∀ t, exec code (t+4) 42 m = verdict t u (finalMem m)) ∧
    (finalMem m (-7)).toInt = ↑(d+2*u) ∧ kept m (finalMem m) := by
  refine ⟨?_, ?_, ?_⟩
  · intro t
    rw [guard_exec, h.count, read_neg hw (by omega), ite_eq_right (by omega),
      exit_exec, h.score, read_neg hw (by omega)]
    by_cases e : u = 0
    · rw [ite_eq_right (by omega), e]
      cases t <;> rfl
    · rw [ite_eq_left (by omega)]
      cases t with
      | zero => rfl
      | succ t =>
        simp only [verdict, Nat.succ_ne_zero, ite_false, decide_eq_false e]
        rfl
  · rw [finalMem, read_same, h.dim, h.score, BitVec.ofInt_neg, BitVec.sub_eq_add_neg,
        BitVec.sub_eq_add_neg]
    simp only [BitVec.neg_neg, BitVec.ofInt_natCast, ← BitVec.ofNat_add]
    rw [addr hw (by omega)]
    omega
  · intro z hz
    simp (disch := omega) only [finalMem, read_other]

theorem scan_run (m : Mem W) (L d i j : Nat) (xs ys : List Bool)
    (hw : W > 0) (hd : 3*d < 2^(W-1))
    (ha : 2*L+1+6*d*i+6*d ≤ 2^(W-1)+5) (hb : 2*L+6+6*d*j+6*d ≤ 2^(W-1)+5)
    (h : Header m L d i j) (lx : xs.length = d) (ly : ys.length = d)
    (hx : Aligned m (2*L+1+6*d*i) xs) (hy : Aligned m (2*L+6+6*d*j) ys) :
    ∃ r, (∀ t, exec code (t+9*d+18) 28 m = verdict t (dot xs ys) r) ∧
      (r (-7)).toInt = ↑(ham (xs.flatMap red) (ys.flatMap blue)) ∧ kept m r := by
  have k := setup_kept m
  have e := setup_state _ _ _ _ _ h
  obtain ⟨q, run, ready, bound, safe⟩ := walk xs ys (setup m)
    (2*L+1+6*d*i) (2*L+6+6*d*j) 0 d hw hd (by omega) (by omega) (by omega)
    (lx.trans ly.symm) (by rw [lx]; exact e)
    (keep_data _ _ k _ _ hx) (keep_data _ _ k _ _ hy)
  rw [lx] at run ready
  rw [Nat.zero_add] at ready bound
  obtain ⟨halt, score, fr⟩ := exit_run _ _ _ _ _ hw hd bound ready
  refine ⟨finalMem q, ?_, ?_, fun z hz => (fr z hz).trans ((safe z hz).trans (k z hz))⟩
  · intro t
    rw [show t+9*d+18 = t+4+9*d+14 by omega, setup_exec, run, halt]
  · rw [score, distance _ _ (lx.trans ly.symm), lx]

theorem row_limit {n : Nat} (i : Fin n) (d : Nat) :
    6*d*i.val+6*d ≤ 6*(n*d) := by
  rw [← Nat.mul_succ, Nat.mul_assoc, Nat.mul_comm d (i.val+1)]
  exact Nat.mul_le_mul_left 6 (Nat.mul_le_mul_right d i.isLt)

def steps (L d : Nat) := cost L + (9*d+19)

/-- End-to-end execution from an interleaved table and a valid query header.
    The chosen indices range independently. -/
theorem linked {n : Nat} (p : Vectors (Fin n) (Fin n)) (i j : Fin n) (m : Mem W)
    (hw : W ≥ 5*((n*p.dim).log2+1))
    (head : Header m (n*p.dim) p.dim i.val j.val)
    (data : holds m 1 ((cells p).flatMap input)) :
    ∃ r, exec code (steps (n*p.dim) p.dim) 0 m =
        some (decide (dot (p.A i) (p.B j) = 0), r) ∧
      (∀ t, t < steps (n*p.dim) p.dim → exec code t 0 m = none) ∧
      (r (-7)).toInt = ↑(ham ((second p).1.A i) ((second p).1.B j)) ∧
      holds r (2*(n*p.dim)+1) ((cells p).flatMap output) ∧
      frame m r (2*(n*p.dim)+1) (6*(n*p.dim)) := by
  have he : (cells p).length = n*p.dim := rectangular (pairs p) (pairs_length p)
  obtain ⟨hw', hs, _⟩ := width _ _ hw
  obtain ⟨q, run, out, safe⟩ := encode (cells p) m hw'
    (by rw [he]; exact hs) (by rw [he]; exact head.size) data
  rw [he] at run out safe
  have hh : Header q (n*p.dim) p.dim i.val j.val := by
    constructor <;> rw [safe _ (by omega)]
    · exact head.sentinel
    · exact head.size
    · exact head.dim
    · exact head.redIndex
    · exact head.blueIndex
  have advance (s : Nat) : exec code (cost (n*p.dim)+s) 0 m = exec code s 28 q := by
    apply transfer program scan (19*(n*p.dim)+7) 0 m q _ _ hh.sentinel
    · rw [show 19*(n*p.dim)+7+1 = 1+19*(n*p.dim)+7 by omega, run]
      rfl
    · rw [show 19*(n*p.dim)+7 = 0+19*(n*p.dim)+7 by omega, run]
      rfl
  have align (k : Fin n) := aligned_pair q _ (p.A k) (p.B k)
    ((p.ha k).trans (p.hb k).symm) (slice (pairs p) (pairs_length p) q _ out k)
  have hy := (align j).2
  rw [show 2*(n*p.dim)+1+6*p.dim*j.val+5 = 2*(n*p.dim)+6+6*p.dim*j.val by omega] at hy
  have bound := Nat.mul_le_mul_right p.dim (show 1 ≤ n from Nat.le_trans (Nat.succ_le_succ (Nat.zero_le _)) i.isLt)
  rw [Nat.one_mul] at bound
  have hi := row_limit i p.dim
  have hj := row_limit j p.dim
  obtain ⟨r, halt, score, fr⟩ := scan_run _ _ _ _ _ _ _ hw'
    (by omega) (by omega) (by omega) hh (p.ha i) (p.hb j) (align i).1 hy
  refine ⟨r, ?_, ?_, score, ?_, ?_⟩
  · rw [steps, advance, show 9*p.dim+19 = 1+9*p.dim+18 by omega, halt]
    rfl
  · intro t ht
    apply early _ _ _ (cost (n*p.dim)+(9*p.dim+18)) _ (by unfold steps at ht; omega)
    rw [advance, show 9*p.dim+18 = 0+9*p.dim+18 by omega, halt]
    rfl
  · intro z hz
    rw [fr _ (by omega), out z hz]
  · intro z hz
    rw [fr _ (by omega), safe z hz]

/-- Missing dimension or jump sentinel changes the observed verdict.
    The intended query has one red row [x] and one blue row [true]. -/
def probe (x : Bool) (d : Nat) (signal : Int) : Option Bool :=
  let m := put (put (start 6 [(x,true)]) (-10) (BitVec.ofNat 6 d))
    (-9) (BitVec.ofInt 6 signal)
  (exec code (steps 1 1) 0 m).map Prod.fst

example : code.length = 56 := by decide
example : probe true 1 (-1) = some false := by decide +kernel
example : probe true 0 (-1) = some true := by decide +kernel
example : probe false 1 (-1) = some true := by decide +kernel
example : probe false 1 0 = some false := by decide +kernel

def cross (j : Nat) : Option Int :=
  let m := put (put (put (start 10 (cells twoRows)) (-10) 1) (-9) (-1))
    (-12) (BitVec.ofNat 10 j)
  (exec code (steps 2 1) 0 m).map fun result => (result.2 (-7)).toInt

example : cross 0 = some 3 := by decide +kernel
example : cross 1 = some 1 := by decide +kernel

#print axioms transfer
#print axioms linked
end Fine.Encoder.Link
