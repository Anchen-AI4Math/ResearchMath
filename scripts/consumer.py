"""A separate package. ResearchMath enters only via a Git URL and SHA."""
import os, subprocess, tempfile, shutil, json, re
from pathlib import Path

root = Path.cwd()
rev = os.getenv("CONSUMER_REV") or subprocess.check_output(["git","rev-parse","HEAD"], text=True).strip()
if not re.fullmatch("[a-f0-9]{40}", rev):
    raise ValueError("Expected full Git SHA")
url = "https://github.com/Anchen-AI4Math/ResearchMath.git" if os.getenv("CONSUMER_REV") else root.as_uri()
with tempfile.TemporaryDirectory() as d:
    work = Path(d)
    shutil.copy("lean-toolchain", work)
    shutil.copy("Tests/Smoke.lean", work / "Main.lean")
    (work / "lakefile.toml").write_text(f'''name = "Outside"
[[require]]
name = "ResearchMath"
git = "{url}"
rev = "{rev}"
''')
    os.environ.update(MATHLIB_NO_CACHE_ON_UPDATE="1", LEAN_NUM_THREADS="2")
    def lake(*args):
        print("lake", *args, flush=True)
        subprocess.run(["lake", *args], cwd=d, check=True)
    # Reuse only pinned third-party checkouts on a clean CI runner.
    if os.getenv("RUNNER_ENVIRONMENT") == "github-hosted":
        deps = work / ".lake/packages"
        deps.mkdir(parents=True)
        for p in json.loads(Path("lake-manifest.json").read_text())["packages"]:
            src = root / ".lake/packages" / p["name"]
            if src.is_dir() and p["name"] != "ResearchMath":
                (deps / src.name).symlink_to(src, target_is_directory=True)
    lake("--keep-toolchain","update")
    manifest = json.loads((work / "lake-manifest.json").read_text())
    if [(p["type"],p["rev"]) for p in manifest["packages"] if p["name"]=="ResearchMath"] != [("git",rev)]:
        raise ValueError("Wrong ResearchMath dependency")
    if os.getenv("RUNNER_ENVIRONMENT") != "github-hosted":
        lake("exe","cache","get")
    lake("build","ResearchMath")
    lake("env","lean","Main.lean")
    print("Verified consumer", url, rev)
