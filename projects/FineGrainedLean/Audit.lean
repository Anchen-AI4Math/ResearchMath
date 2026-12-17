import Return
import Lean.Elab.Command
import Lean.Util.CollectAxioms

/-! Local audit of the standalone experiment and the pinned machine module. -/

open Lean in
run_meta do
  let env ← getEnv
  let mut count := 0
  for mod in #[`EndStatement, `Reduction, `Machine, `Encoder, `Table, `Link, `Return] do
    let mut localCount := 0
    for (n, _) in env.constants do
      let some idx := env.getModuleIdxFor? n | continue
      unless env.header.moduleNames[idx.toNat]! == mod do continue
      for ax in ← collectAxioms n do
        unless #[`propext, `Classical.choice, `Quot.sound].contains ax do
          throwError "forbidden axiom {ax} in {n}"
      localCount := localCount + 1
    if localCount == 0 then throwError "missing module {mod}"
    IO.println s!"{mod} audited {localCount} declarations"
    count := count + localCount
  IO.println s!"audited {count} declarations total"
