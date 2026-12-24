"""Compile the standalone Lean certificate files. Optional external replay.

Run from this script's directory with the pinned Lean installed. Replay requires
leanexport and leanchecker for the same toolchain. Nanoda is optional.
"""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from time import perf_counter

BASE = Path(__file__).resolve().parent
FILES = {"ReportingCore": 15, "Completion": 7, "QuotaCut": 4, "VerticalCore": 16,
         "FiniteMoment": 23, "Restart": 7, "StreamCheck": 11, "MinorityCore": 25,
         "ProfileCore": 60, "ProfileLower": 23, "ProfileSweep": 25, "ProfileVariation": 18,
         "BandHistory": 15, "BandPotential": 16, "BandCrossings": 8, "BandOnline": 19,
         "ProfileParity": 22}
AXIOMS = {"propext", "Quot.sound", "Classical.choice"}
BAD = re.compile(r"\b(sorry|admit|axiom|sorryAx|native_decide|implemented_by|unsafe)\b")


def capture(command, env):
    start = perf_counter()
    obj = subprocess.run(command, cwd=BASE, env=env, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, encoding="utf-8", errors="replace",
                         timeout=300)
    if obj.returncode:
        raise RuntimeError(obj.stdout[-1500:])
    return obj.stdout, perf_counter()-start


def statements(module, lines):
    namespace = re.search(r"^namespace (\w+)$", lines, re.M)[1]
    names = re.findall(r"^theorem (\w+)", lines, re.M)
    ids = re.findall(r"^#print axioms (\w+)$", lines, re.M)
    assert len(names) == len(set(names)) == len(ids) == FILES[module]
    assert set(names) == set(ids)
    assert re.findall(r"^import .*$", lines, re.M) == ["import Init"]
    assert not BAD.search(lines) and not any(s.rstrip() != s for s in lines.splitlines())
    return {namespace+"."+x for x in names}


def check_output(names, out):
    seen = set()
    for line in out.splitlines():
        row = re.fullmatch(r"'([^']+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]*)\])", line)
        assert row and row[1] in names and row[1] not in seen, line
        if row[2]:
            assert set(row[2].split(", ")) <= AXIOMS, line
        seen.add(row[1])
        print(line)
    assert seen == names


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true",
                        help="export the explicitly named closures and run leanchecker")
    parser.add_argument("--nanoda", action="store_true",
                        help="also run the optional Nanoda checker on the same exports")
    parser.add_argument("--only", nargs="+", choices=FILES,
                        help="audit only the named modules, without extensions")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Enable assertions.")
    env = dict(os.environ, LEAN_NUM_THREADS="1")
    root = Path(capture(["lean", "--print-prefix"], env)[0].strip())/"bin"
    def exe(name):
        target = root/(name+(".exe" if os.name == "nt" else ""))
        if not target.is_file():
            raise SystemExit(f"Optional checker {name} unavailable in the installed toolchain.")
        return str(target)
    lean = exe("lean")
    version = capture([lean, "--version"], env)[0].strip()
    print(version)
    if not re.search(r"\b4\.36\.0\b", version):
        raise SystemExit("This replay uses Lean 4.36.0.")
    start = perf_counter()
    with tempfile.TemporaryDirectory(prefix="tm-lean-") as outdir:
        temp = Path(outdir)
        env.update(LEAN_PATH=str(temp))
        selected = list(dict.fromkeys(args.only)) if args.only else list(FILES)
        for stem in selected:
            src = stem+".lean"
            names = statements(stem, (BASE/src).read_text(encoding="utf-8"))
            out, seconds = capture([lean, "-j1", "-DwarningAsError=true", "-o",
                                    str(temp/(stem+".olean")), src], env)
            check_output(names, out)
            print("PASS", src, len(names), f"{seconds:.3f} s", flush=True)
            if not (args.replay or args.nanoda):
                continue
            export = temp/(stem+".jsonl")
            a = perf_counter()
            assert names and len(names) == FILES[stem]
            with export.open("wb") as stream:
                subprocess.run([exe("leanexport"), stem, "--", *sorted(names)],
                               cwd=BASE, env=env, stdout=stream, check=True, timeout=300)
            print("export", stem, export.stat().st_size, "bytes", f"{perf_counter()-a:.3f} s")
            out, seconds = capture([exe("leanchecker"), "--from-export", str(export)], env)
            print(out.strip(), f"{seconds:.3f} s", flush=True)
            if args.nanoda:
                config = temp/(stem+".json")
                config.write_text(json.dumps(dict(export_file_path=str(export),
                    permitted_axioms=sorted(AXIOMS), unpermitted_axiom_hard_error=True,
                    nat_extension=True, string_extension=True, pp_declars=[],
                    print_success_message=True)), encoding="utf-8")
                out, seconds = capture([exe("nanoda_bin"), str(config)], env)
                print(out.strip(), f"{seconds:.3f} s", flush=True)
                if "no typechecker errors" not in out:
                    raise RuntimeError("Inspect external checker output.")
    print("PASS", len(selected), "files", sum(FILES[s] for s in selected), "theorems",
          f"{perf_counter()-start:.3f} s")


if __name__ == "__main__":
    main()
