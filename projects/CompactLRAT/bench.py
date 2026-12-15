"""Fixed-order RUP deletion scheduling pilot. See PROGRESS.md for prerequisites."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import median
from subprocess import run
from time import perf_counter
import json
import os
import platform

BASE = Path(".local")
TRIM = BASE / ("lrat-trim.exe" if os.name == "nt" else "lrat-trim")
COUNT = 5


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(text, m):
    """Restrict to contiguous positive-hint additions and well-scoped deletions.
    This is a structural filter. LRAT-Trim and Lean do the semantic checks.
    """
    live = set(range(1, m + 1))
    additions = []
    peak, batches = m, 0
    for line in text.splitlines():
        tokens = line.split()
        require(len(tokens) >= 3 and tokens[-1] == "0", "incomplete record")
        i = int(tokens[0])
        if tokens[1] == "d":
            require(i == m + len(additions), "deletion id")
            for h in map(int, tokens[2:-1]):
                require(h in live, "non-live deletion")
                live.remove(h)
            batches += 1
        else:
            require(i == m + len(additions) + 1, "non-contiguous id")
            require(not additions or additions[-1][1], "addition after conflict")
            cut = tokens.index("0")
            clause = list(map(int, tokens[1:cut]))
            hints = list(map(int, tokens[cut+1:-1]))
            require(hints and all(h in live for h in hints), "RAT or absent hint")
            additions.append((line, clause, hints))
            live.add(i)
            peak = max(peak, len(live))
    require(additions and not additions[-1][1], "missing conflict")
    return additions, batches, peak


def schedule(m, additions):
    # Time t is immediately after addition t, before addition t+1.
    last = [0] * (m + 1)
    for t, (_, _, hints) in enumerate(additions, 1):
        last.append(t)
        for h in hints:
            last[h] = t
    expired = defaultdict(list)
    for i in range(1, len(last)):
        expired[last[i]].append(i)
    peak = eager = m
    for t in range(len(additions)):
        eager += 1 - len(expired[t])
        peak = max(peak, eager)
    pending = []
    live = m
    out = []
    for t, (line, _, _) in enumerate(additions):
        pending.extend(expired[t])
        if live == peak:
            require(pending, "infeasible cap")
            out.append(f"{m+t} d {' '.join(map(str, pending))} 0")
            live -= len(pending)
            pending.clear()
        out.append(line)
        live += 1
    return "\n".join(out) + "\n", peak


def exhaust():
    # All abstract lifetime patterns for two original and four added clauses.
    # Empty hints here model arbitrary lifetimes, not logical certificates.
    n, m, tested = 4, 2, 0
    for last in product(*(range(max(i-m, 0), n+1) for i in range(1, m+n+1))):
        adds = [("add", [], [i for i, t in enumerate(last, 1) if t == s and i < m+s])
                for s in range(1, n+1)]
        text, peak = schedule(m, adds)
        actual = (peak, text.count(" d "))
        def score(mask):
            live = cap = m
            for t in range(n):
                if (mask >> t) & 1:
                    live = m+t-sum(x <= t for x in last)
                live += 1
                cap = max(cap, live)
            return cap, mask.bit_count()
        require(actual == min(map(score, range(1 << n))), "not optimal")
        tested += 1
    bad = ["3 0 -1 2 0\n", "3 0 0\n", "2 d 1 0\n3 0 1 2 0\n",
           "3 1 0 2 0\n", "4 0 1 2 0\n", "3 0 1 2 0\n4 0 1 2 0\n"]
    for s in bad:
        try:
            read(s, 2)
        except ValueError:
            continue
        raise AssertionError("accepted malformed proof")
    return tested


def public_cnf(name):
    lines = (BASE / "fixtures" / f"{name}.cnf").read_text(encoding="ascii").splitlines()
    clauses = []
    for line in lines[1:]:
        lits = list(map(int, line.split()))
        require(lits and lits[-1] == 0 and 0 not in lits[:-1], "bad fixture")
        clauses.append(lits[:-1])
    require(len(clauses) == int(lines[0].split()[-1]), "wrong clause count")
    return clauses


def pigeonhole(n):
    # n+1 pigeons, n holes
    return [[i*n+j+1 for j in range(n)] for i in range(n+1)] + [
        [-i*n-j-1, -k*n-j-1] for j in range(n) for i, k in combinations(range(n+1), 2)]


def ramsey(n, r):
    edge = {e: i for i, e in enumerate(combinations(range(n), 2), 1)}
    return [[sign * edge[e] for e in combinations(s, 2)]
            for s in combinations(range(n), r) for sign in (1, -1)]


def checked(*args, status=20):
    p = run(args, capture_output=True, timeout=90)
    require(p.returncode == status, (args, p.returncode, p.stderr[:200]))


def stats(path, m):
    data = path.read_bytes()
    adds, batches, peak = read(data.decode("ascii"), m)
    return dict(sha256=sha256(data).hexdigest(), lf_bytes=len(data.replace(b"\r\n", b"\n")),
                additions=len(adds),
                hints=sum(len(a[2]) for a in adds), deletions=batches, peak=peak)


def trial(name, clauses, cadical):
    m = len(clauses)
    n = max(abs(x) for c in clauses for x in c)
    cnf, raw, trim, batch, bad = [
        BASE / f"{name}.{suffix}" for suffix in
        ("cnf", "raw.lrat", "trim.lrat", "batch.lrat", "bad.lrat")]
    cnf.write_text(f"p cnf {n} {m}\n" +
                   "".join(" ".join(map(str, c)) + " 0\n" for c in clauses),
                   encoding="ascii", newline="\n")
    checked(cadical, "-q", "--no-binary", "--lrat", cnf, raw)
    checked(TRIM, "-a", cnf, raw, trim)
    # Keep the exact same additions and ordered hints as LRAT-Trim.
    def transform():
        additions, _, _ = read(trim.read_text(encoding="ascii"), m)
        text, peak = schedule(m, additions)
        batch.write_text(text, encoding="ascii")
        return peak
    cap = transform()
    def verify(path):
        checked(TRIM, "-S", "--no-trim", cnf, path)
    for p in (raw, trim, batch):
        verify(p)
    before, after = [read(p.read_text(encoding="ascii"), m) for p in (trim, batch)]
    require(before[0] == after[0] and after[2] == cap, "changed steps or peak")
    lines = batch.read_text(encoding="ascii").splitlines()
    lines[-1] = lines[-1].split()[0] + " 0 1 0"
    bad.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")
    checked(TRIM, "-S", "--no-trim", cnf, bad, status=1)
    # Include all preprocessing in pipeline measurements. One warmup, rotate.
    def pipeline(extra):
        checked(TRIM, "-a", cnf, raw, trim)
        if extra:
            transform()
        verify(batch if extra else trim)
    jobs = dict(raw=lambda: verify(raw), trim=lambda: verify(trim),
                batch=lambda: verify(batch), baseline=lambda: pipeline(False),
                candidate=lambda: pipeline(True))
    samples = {k: [] for k in jobs}
    order = list(jobs)
    for r in range(COUNT + 1):
        for k in order[r:] + order[:r]:
            start = perf_counter()
            jobs[k]()
            if r:
                samples[k].append(round(1000 * (perf_counter()-start), 3))
    return dict(name=name, initial=m, cnf_sha256=sha256(cnf.read_bytes()).hexdigest(),
                raw=stats(raw, m), trim=stats(trim, m), batch=stats(batch, m),
                wall_ms=samples, median_ms={k: median(v) for k, v in samples.items()})


if __name__ == "__main__":
    tested = exhaust()
    prefix = run(["lean", "--print-prefix"], capture_output=True, text=True,
                 check=True).stdout.strip()
    solver = Path(prefix) / "bin" / ("cadical.exe" if os.name == "nt" else "cadical")
    version = lambda *a: run(a, capture_output=True, text=True, check=True).stdout.strip()
    cases = {"php5": pigeonhole(5), "php6": pigeonhole(6), "php7": pigeonhole(7),
             "r33": ramsey(6, 3), "add16": public_cnf("add16"),
             "prime65537": public_cnf("prime65537")}
    results = dict(python=platform.python_version(), solver=version(solver, "--version"),
                   trimmer=version(TRIM, "-V"), lean=version("lean", "--version"),
                   lifetimes=tested, runs=[])
    for name, case in cases.items():
        result = trial(name, case, solver)
        print(name, result["median_ms"], flush=True)
        results["runs"].append(result)
    run(["lean", "--run", "Replay.lean", *(str(BASE / n) for n in cases)], check=True)
    (BASE / "pilot.json").write_text(json.dumps(results, indent=2) + "\n",
                                      encoding="ascii", newline="\n")
