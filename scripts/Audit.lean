import ResearchMath
import Lean

open Lean Meta in
run_meta do
  let env ← getEnv
  let mut targets := ""
  let mut rows := ""
  let mut count := 0
  for (n, ci) in env.constants do
    let some idx := env.getModuleIdxFor? n | continue
    let mod := env.header.moduleNames[idx.toNat]!
    unless (`ResearchMath).isPrefixOf mod do continue
    count := count + 1
    let axs ← collectAxioms n
    for ax in axs do
      unless #[`propext, `Classical.choice, `Quot.sound].contains ax do
        throwError "forbidden axiom {ax} in {n}"
    if ci.isTheorem && !n.isInternal && (`ResearchMath).isPrefixOf n then
      targets := targets ++ n.toString ++ "\n"
      let type := (← ppExpr ci.type).pretty 110
      let deps := ci.getUsedConstantsAsSet.toList.map Name.toString
      let row := Json.mkObj [("name", toJson n.toString), ("type", toJson type),
        ("module", toJson mod.toString), ("direct", toJson deps),
        ("axioms", toJson (axs.map Name.toString))]
      rows := rows ++ row.compress ++ "\n"
      IO.println s!"{n} {axs}"
  IO.FS.writeFile "logs/environment.jsonl" rows
  IO.FS.writeFile "logs/targets" targets
  IO.println s!"audited {count} declarations"
