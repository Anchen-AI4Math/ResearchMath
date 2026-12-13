"""Run under lake env. Check exported theorem closures with Nanoda."""
import json, subprocess
from pathlib import Path

bin_dir = Path(subprocess.check_output(["lean", "--print-prefix"], text=True).strip()) / "bin"
names = Path("logs/targets").read_text(encoding="utf8").splitlines()
if not names and list(Path("ResearchMath").rglob("*.lean")):
    raise SystemExit("Empty theorem list")
out = Path("logs/export.jsonl")
with out.open("wb") as f:
    subprocess.run([str(bin_dir / "leanexport"), "ResearchMath", "--", *(names or ["Nat.add_zero"])],
                   stdout=f, check=True)
subprocess.run([str(bin_dir / "leanchecker"), "--from-export", str(out)], check=True)
config = Path("logs/nanoda.json")
config.write_text(json.dumps(dict(export_file_path=str(out),
    permitted_axioms=["propext","Classical.choice","Quot.sound"],
    unpermitted_axiom_hard_error=True, nat_extension=True, string_extension=True,
    pp_declars=[], print_success_message=True)))
subprocess.run([str(bin_dir / "nanoda_bin"), str(config)], check=True)
