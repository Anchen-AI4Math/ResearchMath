"""Replay a pinned word-RAM experiment without writing to the source checkout."""
from hashlib import sha256
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from time import perf_counter
from urllib.request import urlopen
import os
import sys

PIN = "0c6cfff904fce422ccef62617faff4a468673589"
SOURCE = "results/2026-10-15_1p960614/proof-source/Submission/EndStatement.lean"
SHA = "4291e3f05781cea42f9d672ff73ceac1f6d1a0c3021038e94372fa8f7e1ad987"


def replay():
    here = Path(__file__).resolve().parent
    if len(sys.argv) == 2:
        data = run(["git", "-C", sys.argv[1], "show", PIN + ":" + SOURCE],
                   capture_output=True, check=True).stdout
    elif len(sys.argv) == 1:
        url = f"https://raw.githubusercontent.com/Anchen-AI4Math/3sum/{PIN}/{SOURCE}"
        with urlopen(url, timeout=30) as response:
            data = response.read()
    else:
        raise SystemExit("Usage: python replay.py [path-to-public-3sum-checkout]")
    if sha256(data).hexdigest() != SHA:
        raise ValueError("unexpected model source")
    run(["lean", "--version"], cwd=here, check=True)
    with TemporaryDirectory(dir=here) as temp:
        path = Path(temp)
        (path / "EndStatement.lean").write_bytes(data)
        modules = ("Reduction", "Machine", "Encoder", "Table", "Link", "Return", "Audit")
        for name in modules:
            (path / f"{name}.lean").write_bytes((here / f"{name}.lean").read_bytes())
        for name in ("EndStatement", *modules):
            start = perf_counter()
            run(["lean", "-j1", "-DwarningAsError=true", "-o", f"{name}.olean",
                 f"{name}.lean"], cwd=path, env=dict(os.environ, LEAN_PATH=temp),
                check=True)
            print(f"{name}: exit 0, {perf_counter()-start:.3f}s", flush=True)


if __name__ == "__main__":
    replay()
