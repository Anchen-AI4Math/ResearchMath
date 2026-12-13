#!/usr/bin/env python3
"""Find a newer, mutually compatible stable Lean/Mathlib release.

Only this template's single direct Mathlib dependency is supported. No proof
sources are modified. Run with gh authenticated to GitHub's public API.
"""
import argparse
import base64
import json
import os
from pathlib import Path
import re
import subprocess
import tomllib

ROOT = Path(__file__).resolve().parent.parent
LEAN = "leanprover/lean4"
MATHLIB = "leanprover-community/mathlib4"
STABLE = re.compile(r"v(\d+)\.(\d+)\.(\d+)")
SHA = re.compile(r"[0-9a-f]{40}")
STATE = ROOT / ".cache" / "toolchain-update.json"


def version(tag):
    match = STABLE.fullmatch(tag)
    if not match:
        raise ValueError(f"Not a stable version: {tag}")
    return tuple(map(int, match.groups()))


def stable_tags(releases):
    return {
        row["tag_name"] for row in releases
        if not row.get("draft", False) and not row.get("prerelease", False)
        and STABLE.fullmatch(row.get("tag_name", ""))
    }


def candidates(lean_releases, mathlib_releases, current):
    common = stable_tags(lean_releases) & stable_tags(mathlib_releases)
    return sorted((tag for tag in common if version(tag) > version(current)),
                  key=version, reverse=True)


def api(endpoint):
    return json.loads(subprocess.check_output(
        ["gh", "api", endpoint], text=True, timeout=120))


def read_upstream(path, sha):
    response = api(f"repos/{MATHLIB}/contents/{path}?ref={sha}")
    if response.get("encoding") != "base64":
        raise ValueError(f"Unexpected encoding for upstream {path}")
    return base64.b64decode(response["content"]).decode("utf-8")


def select():
    toolchain = (ROOT / "lean-toolchain").read_text().strip()
    prefix = LEAN + ":"
    if not toolchain.startswith(prefix):
        raise ValueError("Expected official Lean toolchain")
    current = toolchain[len(prefix):]
    version(current)
    config = tomllib.loads((ROOT / "lakefile.toml").read_text())
    req = config.get("require", [])
    if len(req) != 1 or req[0].get("name") != "mathlib":
        raise ValueError("Automatic upgrades require a single direct Mathlib dependency")
    old_sha = req[0].get("rev", "")
    if not SHA.fullmatch(old_sha):
        raise ValueError("Mathlib must be pinned to a full SHA")
    if req[0].get("git") != "https://github.com/leanprover-community/mathlib4.git":
        raise ValueError("Expected official Mathlib repository")
    tags = candidates(api(f"repos/{LEAN}/releases?per_page=100"),
                      api(f"repos/{MATHLIB}/releases?per_page=100"), current)
    for tag in tags:
        sha = api(f"repos/{MATHLIB}/commits/{tag}")["sha"]
        if not SHA.fullmatch(sha):
            raise ValueError("Unexpected Mathlib commit")
        if read_upstream("lean-toolchain", sha).strip() != prefix + tag:
            print(f"Skipping {tag}: Mathlib toolchain is not the matching stable Lean.")
            continue
        lock = json.loads(read_upstream("lake-manifest.json", sha))
        pins = {p["name"]: p["rev"] for p in lock["packages"]}
        if not all(SHA.fullmatch(s) for s in pins.values()):
            raise ValueError("Upstream transitive dependencies are not fully pinned")
        return {"old": current, "new": tag, "sha": sha,
                "old_sha": old_sha, "pins": pins}
    print(f"No newer compatible stable release found (current {current}).")
    return None


def prepare(check_only=False):
    candidate = select()
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a") as f:
            f.write("version=" + (candidate["new"] if candidate else "") + "\n")
            f.write("old_version=" + (candidate["old"] if candidate else "") + "\n")
    if not candidate:
        return
    print(f"Candidate: {candidate['old']} -> {candidate['new']}; "
          f"Mathlib {candidate['sha']}")
    if check_only:
        return
    lakefile = ROOT / "lakefile.toml"
    source = lakefile.read_text()
    old_line = 'rev = "' + candidate["old_sha"] + '"'
    new_line = 'rev = "' + candidate["sha"] + '"'
    if source.count(old_line) != 1:
        raise ValueError("Expected exactly one matching Mathlib revision line")
    lakefile.write_text(source.replace(old_line, new_line), encoding="utf-8")
    (ROOT / "lean-toolchain").write_text(LEAN + ":" + candidate["new"] + "\n")
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(candidate, indent=2) + "\n")


def check_lock():
    c = json.loads(STATE.read_text())
    if (ROOT / "lean-toolchain").read_text().strip() != LEAN + ":" + c["new"]:
        raise ValueError("Lake changed the selected toolchain")
    cfg = tomllib.loads((ROOT / "lakefile.toml").read_text())
    if cfg["require"][0]["rev"] != c["sha"]:
        raise ValueError("Mathlib pin changed unexpectedly")
    lock = json.loads((ROOT / "lake-manifest.json").read_text())
    actual = {p["name"]: p["rev"] for p in lock["packages"]}
    expected = {**c["pins"], "mathlib": c["sha"]}
    if actual != expected:
        raise ValueError(f"Resolved pins differ from official Mathlib release:\n"
                         f"expected {expected}\nactual {actual}")
    print("Toolchain and all resolved dependency commits match the selected release.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["prepare", "check-only", "check-lock"])
    args = parser.parse_args()
    if args.mode == "check-lock":
        check_lock()
    else:
        prepare(check_only=args.mode == "check-only")
