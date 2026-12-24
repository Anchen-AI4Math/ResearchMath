"""Run the offline computer checks for Adaptive selection in totally monotone matrices.

Use Python 3.11 or later, assertions enabled. The --full run includes the
large cases behind all tables. It is CPU-intensive and can take tens of
minutes. --only runs a subset. --tables prints the rows used in the paper.
"""
import argparse
from pathlib import Path
import platform
from subprocess import run
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
DRIVERS = ("aligned","rank_chains","variation","profile_edges","rank_profile","profile_rounds",
           "rank_direct","comparison","rank_intervals","profile_lower","count_lower",
           "index","latitudes")


def table_lines(name,out):
    if name=="comparison":
        for s in out.splitlines():
            a = s.split(",")
            if len(a)==15 and a[1]=="512":
                yield "Table 1", (a[0],*a[5:9])
            if a[0]=="direct" and a[1] in ("512","4096"):
                n,h,A,B = map(int,a[1:5])
                yield "Table 2", (n,h,A,B,f"{100*A/n**2:.2f}",f"{100*B/n**2:.2f}")
    if name=="profile_lower":
        for s in out.splitlines():
            a = s.split(",")
            if len(a)==11 and a[0].isdigit():
                m,n,k,z,g,u,v,I,Z,h,bits = map(int,a)
                assert z==m*m*h and Z<=z
                yield "Table 3", (m,n,k,h,I,bits)
    if name=="latitudes":
        for s in out.splitlines():
            a = s.split(",")
            if a[0]=="latitude" and a[1]=="1251":
                assert len(a)==15
                yield "Table 4", (a[2],a[3],a[9],a[11],a[12],a[13],a[14])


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
        if "comparison" in todo:
            assert sum(t=="Table 1" for t,v in rows)==6
            assert sum(t=="Table 2" for t,v in rows)==7
        if "profile_lower" in todo:
            assert sum(t=="Table 3" for t,v in rows)==4
        if "latitudes" in todo:
            assert sum(t=="Table 4" for t,v in rows)==3
    print(f"PASS {len(todo)} drivers {perf_counter()-start:.3f} s",flush=True)


if __name__=="__main__":
    main()
