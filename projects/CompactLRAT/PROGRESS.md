# CompactLRAT · M0 pilot, 2026-12-15

Status **DRAFT / L1** for the practical research question. A restricted
scheduling lemma has a paper proof and its single-batch lookup invariant
compiles in Lean. The performance gate failed. No claim of originality.

## Reproduction

Run at `projects/CompactLRAT` with the repository toolchain, Python 3.11+
and GCC available. The first command fetches [MIT-licensed sources and two
fixtures](https://github.com/arminbiere/lrat-trim/tree/423194927df747528d5b7364806b5b77b2660c12)
and builds locally. The subsequent commands are offline when Lean is installed.

```sh
python build.py
lean -DwarningAsError=true Replay.lean
python bench.py
```

The benchmark regenerates four simple CNFs plus the two upstream regression
formulas, solves with deterministic default settings, and writes the local
measurement file to `.local/pilot.json`. Compare its counts to [pilot.json](pilot.json).
Files under `.local/` include raw solver output and are ignored. Only aggregate
counts, local timings and hashes are tracked. Hashes cover exact file bytes,
whereas size comparisons normalize CRLF to LF.

* Base 916c9042a63d5314bacc5c42ed8c170d3aef6669. Windows x86-64, CPython
  3.14.7, MinGW GCC 6.4.0, Lean 4.36.0 commit
  611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9 and its CaDiCaL 2.1.2.
  LRAT-Trim 0.2.1-rc3 pinned in [build.py](build.py) with SHA-256 checks
  for the source and both CNFs. On MinGW, only internal time and RSS
  measurement functions were stubbed out. Timings use Python's wall clock.
* Inputs include pigeonhole formulas with 5–7 holes and a two-color
  triangle avoidance encoding on six vertices. The public fixtures are
  `test/check/add16.cnf` and `test/check/prime65537.cnf`. The script
  reads and rewrites one clause per line before invoking the solver.
* Build, warning-as-error Lean check and benchmark each exited 0.
  The local `#print axioms` for `CompactLRAT.flush_reads` returned
  `propext` and `Quot.sound`. The standard checker soundness theorem also
  uses `Classical.choice`. This experiment stays outside the library root.
* For each CNF, LRAT-Trim in forward mode and Lean Std accepted the solver,
  trimmed and batched files and rejected a final empty clause with only
  hint 1. Across both tools that gives 18 accepts and 6 rejects **per tool**.
  The separate filter rejected six malformed or out-of-scope examples.
  `Replay.lean` uses a limited DIMACS reader for these inputs. Running the
  checker supplies a verdict and does not export an UNSAT theorem.
