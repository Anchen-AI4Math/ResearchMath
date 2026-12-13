"""Static policy and import coverage. Run from repository root."""
import json, re, tomllib
from pathlib import Path

cfg = tomllib.loads(Path("lakefile.toml").read_text())
pins = json.loads(Path("lake-manifest.json").read_text())["packages"]
if (not all(re.fullmatch("[a-f0-9]{40}", p["rev"]) for p in pins)
        or [p["rev"] for p in pins if p["name"] == "mathlib"] != [cfg["require"][0]["rev"]]):
    raise SystemExit("Invalid dependency lock")
root = Path("ResearchMath.lean")
src = root.read_text(encoding="utf8")
for path in [root, *Path("ResearchMath").rglob("*.lean"), *Path("Tests").rglob("*.lean"),
             *Path("Examples").rglob("*.lean")]:
    text = path.read_text(encoding="utf8")
    if path.parts[0] == "ResearchMath" and "import " + ".".join(path.with_suffix("").parts) not in src:
        raise SystemExit(f"Missing root import: {path}")
    if re.search(r"\b(sorry|admit|axiom|sorryAx|native_decide|implemented_by|unsafe)\b|import Mathlib\s*$", text, re.M):
        raise SystemExit(f"Review proof source: {path}")
    if any(line.rstrip() != line for line in text.splitlines()):
        raise SystemExit(f"Trailing spaces: {path}")
print("Source policy and pins OK")
