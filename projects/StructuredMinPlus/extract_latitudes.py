"""Verify the Natural Earth source archive, then write the derived text to stdout."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import struct
from zipfile import ZipFile


ORIGINAL = "a6ebb4be4672de4cd2b94b04cdc9a1bd5a5cb684d28c0e75f535152e5f07a296"
STEM = "ne_50m_populated_places_simple"


def extract(path):
    if sha256(path.read_bytes()).hexdigest()!=ORIGINAL:
        raise ValueError("archive differs from Natural Earth 5.1.2 used here")
    with ZipFile(path) as z:
        assert z.read(STEM+".VERSION.txt").strip()==b"5.1.2"
        data = z.read(STEM+".shp")
    assert struct.unpack_from("<ii",data,28)==(1000,1)
    assert struct.unpack_from(">i",data,24)[0]*2==len(data)==100+1251*28
    lat = []
    for i in range(1251):
        pos = 100+28*i
        assert struct.unpack_from(">ii",data,pos)==(i+1,10)
        shape,x,y = struct.unpack_from("<idd",data,pos+8)
        assert shape==1 and -180<=x<=180 and -90<=y<=90
        lat.append(round(y*1000000))
    return "".join(f"{y}\n" for y in sorted(lat)).encode("ascii")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("archive",type=Path)
    ap.add_argument("--verify",action="store_true",help="compare with the included values")
    a=ap.parse_args()
    values=extract(a.archive)
    if a.verify:
        data=Path(__file__).resolve().with_name("latitudes.txt").read_bytes()
        assert data.replace(b"\r\n",b"\n")==values
        print("Exact match",len(values.splitlines()),"observations",sha256(values).hexdigest())
    else:
        import sys
        sys.stdout.buffer.write(values)
