"""Avoid localized verbose bsdtar output that Lake expects to be UTF-8."""
import hashlib, re, subprocess, tarfile
from pathlib import Path

version = subprocess.check_output(["lean","--version"], text=True)
target = re.search(r", ([a-zA-Z0-9_-]+-w64-windows-gnu),", version)[1]
out = Path(f".lake/ResearchMath-{target}.tar.gz")
base = Path(".lake/build")
subprocess.run(["tar","-czf",str(out),"-C",str(base),"."], check=True)
files = {f.relative_to(base).as_posix(): f for f in base.rglob("*") if f.is_file()}
with tarfile.open(out) as archive:
    for entry in archive:
        if entry.isdir():
            continue
        if not entry.isfile() or archive.extractfile(entry).read() != files.pop(
                entry.name.removeprefix("./")).read_bytes():
            raise ValueError(entry.name)
if files:
    raise ValueError("Incomplete archive")
print(out, hashlib.sha256(out.read_bytes()).hexdigest())
