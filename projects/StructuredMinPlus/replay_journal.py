"""Offline reproducibility entry point for the journal manuscript."""
from pathlib import Path
from subprocess import run
from time import perf_counter
import argparse
import platform
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true",
                        help="include exhaustive, adversarial and large-rank tests")
    parser.add_argument("--legacy", action="store_true",
                        help="also check earlier independent-sample controls")
    parser.add_argument("--compressed", action="store_true",
                        help="also exercise the counting and compact-output extensions")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    if sys.version_info < (3, 11):
        raise SystemExit("Use Python 3.11 or later.")
    todo = [["check_guards.py"] + (["--full"] if args.full else []),
            ["check_short_seed.py"], ["check_bounded.py"], ["check_coins.py"],
            ["check_moments.py"] + (["--full"] if args.full else []),
            ["check_streaming.py"] + (["--full"] if args.full else []),
            ["check_stream_select.py"] + (["--full"] if args.full else []),
            ["check_partial.py"] + (["--full"] if args.full else []),
            ["check_intervals.py"] + (["--full"] if args.full else []),
            ["check_vertical.py"] + (["--full"] if args.full else []),
            ["check_restart.py"] + (["--full"] if args.full else []),
            ["check_verifier.py"] + (["--full"] if args.full else []),
            ["check_access.py"] + (["--full"] if args.full else []),
            ["check_workspace.py"] + (["--full"] if args.full else [])]
    if args.legacy:
        todo += [["check_samples.py"], ["global_selection.py"], ["check_storage.py"]]
    if args.compressed:
        todo.extend([[name] + (["--full"] if args.full else [])
                     for name in ("check_count_search.py", "check_minority.py")])
    start = perf_counter()
    print(platform.python_implementation(), platform.python_version(),
          platform.system(), platform.machine(), flush=True)
    for test in todo:
        print("\n+ python -B -S", *test, flush=True)
        t = perf_counter()
        run([sys.executable, "-B", "-S", "-u", *test],
            cwd=Path(__file__).resolve().parent, check=True)
        print(f"PASS {test[0]} {perf_counter()-t:.3f} s", flush=True)
    print(f"PASS {len(todo)} drivers {perf_counter()-start:.3f} s", flush=True)


if __name__ == "__main__":
    main()
