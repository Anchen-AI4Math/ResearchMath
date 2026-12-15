import Std.Tactic.BVDecide.LRAT.Checker
import Std.Tactic.BVDecide.LRAT.Parser

open Std.Sat Std.Tactic.BVDecide

namespace CompactLRAT

/-- A delayed batch cannot change a lookup that does not expire by the batch boundary. -/
def flush {α : Type} (db : Nat → Option α) (last : Nat → Nat) (t : Nat) (id : Nat) :=
  if last id ≤ t then none else db id

/-- Every future ordered hint sequence sees the same clauses after the flush.
    This lemma concerns one fixed database and one batch only. -/
theorem flush_reads {α : Type} (db : Nat → Option α) (last : Nat → Nat)
    (t : Nat) (hints : List Nat) (h : ∀ i ∈ hints, t < last i) :
    hints.map (flush db last t) = hints.map db := by
  apply List.map_congr_left
  intro i hi
  simp [flush, Nat.not_le_of_gt (h i hi)]

#print axioms flush_reads
#print axioms LRAT.check_sound
end CompactLRAT

-- Only for the simple DIMACS produced by bench.py. Not a general DIMACS reader.
def readFormula (path : String) : IO (CNF Nat) := do
  let lines := (← IO.FS.readFile path).splitOn "\n"
  let mut clauses := #[]
  for line in lines.drop 1 do
    if line.isEmpty then continue
    let mut lits := #[]
    for tok in line.splitOn " " do
      let some x := tok.toInt? | throw (IO.userError "invalid token")
      if x != 0 then lits := lits.push (x.natAbs - 1, decide (x > 0))
    clauses := clauses.push (CNF.Clause.ofLiterals lits.toList)
  return ⟨clauses⟩

def main (args : List String) : IO Unit := do
  for stem in args do
    let cnf ← readFormula (stem ++ ".cnf")
    for kind in ["raw", "trim", "batch", "bad"] do
      let file := stem ++ "." ++ kind ++ ".lrat"
      let proof ← LRAT.loadLRATProof file
      let accepted := LRAT.check proof cnf
      IO.println s!"{file} {accepted}"
      if accepted != (kind != "bad") then throw (IO.userError "unexpected verdict")
