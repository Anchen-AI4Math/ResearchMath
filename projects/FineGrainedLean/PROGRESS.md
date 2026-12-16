# M0 replay · 2026-12-15

Branch `m0/fine` from 916c9042a63d5314bacc5c42ed8c170d3aef6669. Reviewed both boards, PR status and the Mathlib computability interfaces before implementation. DRAFT, outside the library root. No solver inputs or changes to external checkouts.

From this project directory, run the following with the repository toolchain.

```sh
lean -j1 -DwarningAsError=true Reduction.lean
python replay.py
```

The script fetches the one [licensed public source](LITERATURE.md) at commit 0c6cfff904fce422ccef62617faff4a468673589 and checks SHA-256 `4291e3f05781cea42f9d672ff73ceac1f6d1a0c3021038e94372fa8f7e1ad987`. For offline replay use `python replay.py PATH_TO_PUBLIC_3SUM_CHECKOUT`. This tested mode uses git show at the same commit. Both modes build in a temporary directory with one Lean thread and warnings as errors.

Windows x86-64, CPython 3.14.7, Lean 4.36.0 commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9. The source package originally targets 4.33.1. Only its standalone EndStatement was rebuilt. Offline clean module compilation times were 0.950 s for EndStatement, 1.791 s for Reduction and 0.955 s for Machine. Each exited 0. All 13 named theorem axiom reports contained only a subset of propext, Classical.choice and Quot.sound. Six concrete examples passed including unequal lengths, a cost spike and width edge cases. The root verification script excludes these project files. The checks give no whole-program runtime certificate.

## Second review · 2026-12-16

Continued on `m0/fine` from [59278e3](https://github.com/Anchen-AI4Math/ResearchMath/commit/59278e3a8750dc105198f0debd1d28fb188cffe3).
The first review above describes that version. Rechecked the project task,
open PRs, resource policy and Mathlib pin. The new proof uses core Lean
and the previously pinned EndStatement. The standalone audit additionally
imports Lean.Elab.Command and Lean.Util.CollectAxioms. No changes to the library root.

Run `python -B replay.py PATH_TO_PUBLIC_3SUM_CHECKOUT` from this folder
for the tested offline path. The no-argument option uses the same public
source and SHA-256 via HTTPS. Use one Lean thread. The script builds new
modules in a fresh temporary directory and checks every declaration in the
five imported modules against the three-axiom policy. The script exits on
the first build, hash or audit failure.

| Module | Seconds | Declarations audited |
| --- | ---: | ---: |
| EndStatement | 2.948 | 118 |
| Reduction | 2.842 | 116 |
| Machine | 1.218 | 13 |
| Encoder | 5.257 | 281 |
| Table | 1.623 | 25 |
| Audit | 5.305 | driver |

Windows x86-64, Python 3.14.7, Lean 4.36.0
(`611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`), exit 0.
The 553 imported declarations include generated helpers. The four local
proof files have 48 explicit named theorems and 13 examples, including
signed overflow and lost dimensions. All checks passed with warnings as
errors. During development, the first width proof required an explicit
cast between natural and integer powers of two. The table proof required
an explicit bound on Boolean payloads. Both are now discharged.
[Results](RESULTS.md) and [counterexamples](FAILED.md) delimit the claim.
No end-to-end solver composition or novelty claim follows.
