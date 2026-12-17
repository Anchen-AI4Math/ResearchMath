"""Assemble the pinned studies outside the tracked tree. No checkout or merge."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
NOTES = ("LITERATURE", "HYPOTHESES", "PROGRESS", "RESULTS", "FAILED", "NEXT")
SUFFIXES = {".py", ".lean", ".csv", ".json", ".md"}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def files(rev, *paths):
    for record in git("ls-tree", "-rz", rev, "--", *paths).split(b"\0"):
        if not record:
            continue
        meta, raw = record.decode("utf8").split("\t", 1)
        mode, kind, digest = meta.split()
        path = PurePosixPath(raw)
        if (kind != "blob" or mode not in ("100644", "100755")
                or path.is_absolute() or ".." in path.parts
                or not re.fullmatch(r"[A-Za-z0-9_./-]+", raw)):
            raise ValueError(f"unexpected entry {raw}")
        yield raw, git("cat-file", "blob", digest)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new directory only")
    args = parser.parse_args()
    rev = git("rev-parse", "HEAD").decode().strip()
    bundle = dict(files(rev, "RESEARCH_BOARD.md", "shared", "research", "docs",
                        "lean-toolchain", "lake-manifest.json", "LICENSE", "NOTICE",
                        "README.md", "AGENTS.md", "CONTRIBUTING.md", "lakefile.toml",
                        "ResearchMath", "ResearchMath.lean", "Examples", "methods",
                        "theorems.jsonl", "Tests", "scripts", ".gitignore"))
    manifest = json.loads(bundle["shared/studies.json"])
    if len(manifest["studies"]) != 6:
        raise ValueError("six studies required")
    for name, study in manifest["studies"].items():
        pin = study["commit"]
        if not re.fullmatch("[a-f0-9]{40}", pin) or not re.fullmatch("[A-Za-z]+", name):
            raise ValueError("invalid pin or project name")
        folder = "projects/" + name
        task = folder + "/TASK.md"
        bundle[task] = git("show", rev + ":" + task)
        if subprocess.call(["git", "cat-file", "-e", pin + "^{commit}"], cwd=ROOT):
            raise SystemExit(f"Missing snapshot for {name}. Fetch {pin} first.")
        for path, body in files(pin, folder):
            if (path in bundle or not path.startswith(folder + "/")
                    or (PurePosixPath(path).suffix not in SUFFIXES
                        and PurePosixPath(path).name != ".gitignore"
                        and path != "projects/StructuredMinPlus/paper/reporting.tex")):
                raise ValueError(f"unexpected study artifact {path}")
            bundle[path] = body
        for note in NOTES:
            if not bundle.get(f"{folder}/{note}.md", b"").strip():
                raise ValueError(f"missing or empty note for {name}: {note}")
        if not any(key in bundle[folder + "/LITERATURE.md"] for key in (b"https://", b"http://")):
            raise ValueError(f"no primary source links for {name}")
    bundle["BOARD_REVISION"] = (rev + "\n").encode()
    digest = "".join(f"{sha256(b).hexdigest()}  {p}\n" for p, b in sorted(bundle.items()))
    bundle["SHA256SUMS"] = digest.encode()
    out = args.destination.resolve()
    out.mkdir(parents=True, exist_ok=False)
    for path, body in bundle.items():
        target = out / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(body)
    print(f"{rev[:12]} / 6 projects / 36 notes / {len(bundle)} files")


if __name__ == "__main__":
    main()
