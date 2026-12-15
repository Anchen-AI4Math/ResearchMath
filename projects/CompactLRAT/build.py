"""Build an isolated, pinned LRAT-Trim. Execute from this directory."""
from hashlib import sha256
from pathlib import Path
from subprocess import run
from urllib.request import urlopen
import os

PIN = "423194927df747528d5b7364806b5b77b2660c12"
SHA = "21405022494d3877c3bd96750f8a406778c449defbd98892eda09e5d3cee1870"
base = Path(".local")
base.mkdir(exist_ok=True)
for filename in ("LICENSE", "lrat-trim.c"):
    path = base / filename
    if not path.exists():
        url = f"https://raw.githubusercontent.com/arminbiere/lrat-trim/{PIN}/{filename}"
        with urlopen(url, timeout=30) as response:
            path.write_bytes(response.read())
    if filename == "lrat-trim.c" and sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("unexpected LRAT-Trim source")

source = path
if os.name == "nt":
    # MinGW lacks sys/resource.h. Disable internal time/RSS reporting only.
    text = source.read_text(encoding="utf8")
    text = text[:text.index("#include <sys/resource.h>")] + """
#include <unistd.h>
static double process_time(void) { return 0; }
static double real_time(void) { return 0; }
static size_t maximum_resident_set_size(void) { return 0; }
""" + text[text.index("static double mega_bytes"):]
    source = base / "trim-mingw.c"
    source.write_text(text, encoding="utf8")
exe = base / ("lrat-trim.exe" if os.name == "nt" else "lrat-trim")
run(["gcc", "-O3", "-DNDEBUG", "-o", exe, source], check=True)
run([exe, "-V"], check=True)

fixtures = base / "fixtures"
fixtures.mkdir(exist_ok=True)
for name, digest in {
    "add16": "452dc9e7cae0b91a9bbab034b824b87d0028e7b9966cc5d7c8bb8c7051f51b4d",
    "prime65537": "1c80db379fb75f7e0f90058415aea24db2a1b7c729e00947a427671bd13836f2",
}.items():
    path = fixtures / f"{name}.cnf"
    if not path.exists():
        url = f"https://raw.githubusercontent.com/arminbiere/lrat-trim/{PIN}/test/check/{name}.cnf"
        with urlopen(url, timeout=30) as response:
            path.write_bytes(response.read())
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"unexpected {name} fixture")
