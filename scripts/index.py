"""Search the committed index or synchronize after scripts/Audit.lean."""
import argparse, hashlib, json, re, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf8")
index = Path("theorems.jsonl")
# Editorial metadata. The declaration name, module, type, direct constants and
# axiom closure come exclusively from the imported Lean environment.
methods = {
    "Joint": ("Joint", "3213bb8d0b935e938855c774f89f02f492cd5d28",
              ["combinatorics","fibers","relabeling","联合计数"]),
    "Separation": ("Separation", "e6ee29eea86d452b6b8a80ee87fc1ad96aee53d3",
                   ["linear programming","certificate","binary","线性分离"]),
    "Search": ("Cover", "a5019e4e36326109426cee3640041f0917707dd0",
               ["finite search","coverage","certificate","搜索覆盖"]),
}
notes = {
    "Joint.partition": "Each member has a unique joint membership label.",
    "Joint.disjoint": "Distinct joint cells are disjoint.",
    "Joint.bounds": "Intersection bounds prevent truncated subtraction.",
    "Joint.card_cell": "Compute each Boolean cell from the margins and overlap.",
    "Joint.relabel": "Transport both subsets by one equivalence.",
    "Separation.combine": "Swap finite sums to collect weighted coefficients.",
    "Separation.check_sound": "Nonnegative cancellation with a negative RHS rules out feasibility.",
    "Separation.patterns_sound": "A strict gap rules out every selection from the finite menus.",
    "Search.check_sound": "Accepted recursive cover excludes a valid root witness.",
}
def rows(path):
    return [json.loads(s) for s in path.read_text(encoding="utf8").splitlines()]

def generate():
    env = {r["name"].removeprefix("ResearchMath."): r for r in rows(Path("logs/environment.jsonl"))}
    result = []
    for k,desc in sorted(notes.items()):
        row = env[k]
        source = Path(*row["module"].split(".")).with_suffix(".lean")
        text = source.read_text(encoding="utf8")
        method,rev,tags = methods[k.split(".")[0]]
        row["module_sha256"] = hashlib.sha256(text.encode()).hexdigest()
        for field in ["direct","axioms"]:
            row[field].sort()
        row["editorial"] = dict(description=desc, tags=tags, introduced=rev,
            method=f"methods/{method}.md", example=f"Examples/{method}.lean")
        result.append(json.dumps(row, ensure_ascii=False, sort_keys=True))
    for f in Path("ResearchMath").rglob("*.lean"):
        text = f.read_text(encoding="utf8")
        for name in re.findall(r"^(?:theorem|lemma)\s+([\w.]+)",text,re.M):
            mod = ".".join(f.with_suffix("").parts)
            if not any(r in notes and v["module"] == mod and r.endswith("."+name) for r,v in env.items()):
                raise SystemExit(f"Unindexed declaration {mod} / {name}")
    return "\n".join(result)+"\n"

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("words", nargs="*")
for field in ("module","type","method"):
    p.add_argument("--"+field, default="")
p.add_argument("--sync", choices=["write","check"])
a = p.parse_intermixed_args()
if a.sync:
    out = generate()
    if a.sync == "write":
        index.write_text(out, encoding="utf8",newline="\n")
    elif index.read_text(encoding="utf8") != out:
        raise SystemExit("Stale index. Run python scripts/verify.py --index")
    print("Index synchronized",len(notes))
else:
    for r in rows(index):
        if (all(w.casefold() in str(r).casefold() for w in a.words)
                and a.module.casefold() in r["module"].casefold()
                and a.type.casefold() in r["type"].casefold()
                and a.method.casefold() in r["editorial"]["method"].casefold()):
            print(r["name"],r["editorial"]["method"],"\n",r["type"])
