"""Test the current commit across a real Git dependency boundary."""
import os, subprocess, tempfile, shutil
from pathlib import Path

root = Path.cwd()
rev = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
with tempfile.TemporaryDirectory() as d:
    work = Path(d)
    shutil.copy("lean-toolchain", work)
    shutil.copy("Tests/Smoke.lean", work / "Main.lean")
    (work / "lakefile.toml").write_text(f'''name = "Outside"
[[require]]
name = "ResearchMath"
git = "{root.as_uri()}"
rev = "{rev}"
''')
    os.environ.update(MATHLIB_NO_CACHE_ON_UPDATE="1", LEAN_NUM_THREADS="2")
    for args in (["--keep-toolchain", "update"], ["exe","cache","get"], ["env","lean","Main.lean"]):
        if args[0] == "env":
            subprocess.run(["lake","build","ResearchMath"], cwd=d, check=True)
        subprocess.run(["lake", *args], cwd=d, check=True)
