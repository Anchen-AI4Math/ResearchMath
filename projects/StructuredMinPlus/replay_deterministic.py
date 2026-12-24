"""Checks for Deterministic selection in totally monotone matrices.

CPython 3.11+, with assertions enabled. A full replay can take more
than an hour on a laptop. Use --tables with --full to reproduce
the tables. For auxiliary timing runs use check_elapsed.py --full.
"""
import argparse
from pathlib import Path
import platform
from subprocess import run
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
DRIVERS = ("rank_short", "rank_bands", "rank_adaptive", "depth_ceiling",
           "shallow", "deterministic", "band_tables", "global_entries",
           "aligned", "rank_chains", "variation", "profile_edges", "profile_lower",
           "profile_parity")


def table_lines(name,out):
    if name == "band_tables":
        a,b,uniform = [],[],{}
        for s in out.splitlines():
            if not s.startswith("band,") or s.startswith("band,label"):
                continue
            prefix, label, N, kind, schedule, *numbers = s.split(",")
            n = int(N)
            lo,hi,bands,repairs,moves,epochs,chunks,tests,worst,A,D,total = map(int,numbers)
            assert D <= min(total,A) and total == n*n and moves <= 2*repairs
            if label.startswith("latitude"):
                if schedule == "uniform":
                    b.append(("L"+label[8:],n,bands,repairs,A,D))
            elif kind == "vary":
                b.append(("V",n,bands,repairs,A,D))
            elif schedule == "uniform":
                assert lo == hi and bands == 1
                uniform[label,n] = ({"quadratic":"Q","flip":"R"}[label],n,lo,moves,A,D)
            else:
                a.append((*uniform.pop((label,n)),D))
        assert not uniform
        for vals in a:
            yield "Table 1", vals
        for vals in b:
            yield "Table 2", vals
    if name == "global_entries":
        codes = {"extreme":"E","one":"O","spread":"S","concentrated":"C","balanced":"B"}
        for s in out.splitlines():
            a = s.split(",")
            if a[0]=="global" and a[2]=="512":
                H,Z,attempts,calls,requests,peak,repairs,A,D = map(int,a[3:])
                assert D<=min(A,512**2)
                yield "Table 3", (codes[a[1]],H,Z,requests,A,D)
    if name == "profile_lower":
        for s in out.splitlines():
            a = s.split(",")
            if len(a)==11 and a[0].isdigit():
                m,n,k,z,g,u,v,I,Z,h,bits = map(int,a)
                assert z==m*m*h and Z<=z
                yield "Table 4", (m,n,k,h,I,bits)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--full",action="store_true")
    p.add_argument("--only",nargs="+",choices=DRIVERS)
    p.add_argument("--tables",action="store_true")
    args = p.parse_args()
    if not __debug__ or sys.version_info<(3,11):
        raise SystemExit("Use Python 3.11+ with assertions enabled.")
    if args.tables and not args.full:
        raise SystemExit("Add --full for the tables.")
    start = perf_counter()
    print(platform.python_implementation(),platform.python_version(),
          platform.system(),platform.machine(),flush=True)
    todo = list(dict.fromkeys(args.only or DRIVERS))
    rows = []
    for key in todo:
        cmd = ["-B","-S","-u",f"check_{key}.py"]
        if args.full:
            cmd.append("--full")
        print("\n+ python",*cmd,flush=True)
        t = perf_counter()
        obj = run([sys.executable,*cmd],cwd=HERE,stdout=-1,stderr=-2,
                  encoding="utf-8",errors="replace")
        print(obj.stdout,end="",flush=True)
        obj.check_returncode()
        print(f"PASS {key} {perf_counter()-t:.3f} s",flush=True)
        if args.tables:
            rows.extend(table_lines(key,obj.stdout))
    if args.tables:
        for label,values in rows:
            print(label," & ".join(map(str,values)),r"\\")
        expected = {"band_tables":(8,6,0,0), "global_entries":(0,0,5,0),
                    "profile_lower":(0,0,0,4)}
        for j in range(4):
            assert sum(t == f"Table {j+1}" for t,v in rows)==sum(
                v[j] for k,v in expected.items() if k in todo)
    print(f"PASS {len(todo)} drivers {perf_counter()-start:.3f} s",flush=True)


if __name__=="__main__":
    main()
