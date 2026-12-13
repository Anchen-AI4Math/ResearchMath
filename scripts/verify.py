"""Project replay. Official dependency artifacts are permitted."""
import os, subprocess, sys, time, shutil
from pathlib import Path

os.environ.setdefault("LEAN_NUM_THREADS", "2")
Path("logs").mkdir(exist_ok=True)
def run(*args):
    start = time.monotonic()
    print("+", *args, flush=True)
    rc = subprocess.call(args)
    print(f"exit {rc}, {time.monotonic()-start:.2f}s", flush=True)
    if rc:
        raise SystemExit(rc)

if "--cold" in sys.argv:
    os.environ.update(LAKE_NO_CACHE="1", LAKE_ARTIFACT_CACHE="false", LAKE_CACHE_DIR="")
    build = Path(".lake/build")
    if build.exists():
        if build.resolve() != Path.cwd() / build:
            raise SystemExit("Unexpected build directory")
        shutil.rmtree(build)
run("git", "rev-parse", "HEAD")
run("lean", "--version")
run(sys.executable, "scripts/check.py")
run(sys.executable, "-m", "unittest", "discover", "-s", "scripts")
if "--cache" in sys.argv:
    run("lake", "exe", "cache", "get")
run("lake", "build")
for folder in ["Tests", "Examples"]:
    for f in sorted(Path(folder).rglob("*.lean")):
        run("lake", "env", "lean", "-DwarningAsError=true", str(f))
run("lake", "env", "lean", "scripts/Audit.lean")
run("lake", "env", sys.executable, "scripts/independent.py")
run(sys.executable, "scripts/index.py", "--sync", "write" if "--index" in sys.argv else "check")
if "--pack" in sys.argv:
    if "--cold" not in sys.argv:
        raise SystemExit("Pack requires --cold")
    if os.name == "nt":
        run(sys.executable, "scripts/pack_windows.py")
    else:
        run("lake", "pack")
