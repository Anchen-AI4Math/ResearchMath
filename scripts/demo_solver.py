from scipy.optimize import linprog
from fractions import Fraction
import json, subprocess, sys
from pathlib import Path
Path("logs").mkdir(exist_ok=True)
# x <= 0, -2x <= -1. Normalize the weighted RHS to -1.
res = linprog([0,0],A_eq=[[1,-2],[0,-1]],b_eq=[0,-1],bounds=(0,None),method="highs")
if not res.success:
    raise RuntimeError(res.message)
ys = [str(Fraction(float(x)).limit_denominator()) for x in res.x]
print("candidate",ys,flush=True)
term = subprocess.check_output([sys.executable,"scripts/weights.py"],input=json.dumps(ys),
                               text=True,encoding="utf8").strip()
Path("logs/Solver.lean").write_text("""module
import ResearchMath.Computational.LinearProgramming.Separation
import Mathlib.Algebra.Order.Ring.Rat
import Mathlib.Data.Fintype.Sets
open ResearchMath.Separation
example : ¬ ∃ x, feasible (fun (i : Fin 2) (_ : Unit) => if i.val = 0 then (1 : ℚ) else -2)
    (fun i => if i.val = 0 then 0 else -1) x :=
  check_sound (c := """+term+""") (by decide +kernel)
""",encoding="utf8")
subprocess.run(["lean","logs/Solver.lean"],check=True)
print("Lean solver replay passed")
