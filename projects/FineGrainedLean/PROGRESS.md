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

## Third review · 2026-12-17

Started from `614fa76` on m0/fine. Checked both boards, the preregistered
third-round plan, open PRs #8–14 and Mathlib `fc4f59e5`. The existing
Hamming definitions do not supply instruction semantics. Link imports
only Table. Reused the same 3SUM pin, file digest, toolchain and offline
command as in round two. Waited for memory headroom before starting
single-threaded Lean. The final cold replay started at 1989 MiB available.
All commands in that replay exited 0 with warnings as errors.

| Module | Seconds | Declarations audited |
| --- | ---: | ---: |
| EndStatement | 0.947 | 118 |
| Reduction | 1.872 | 116 |
| Machine | 0.996 | 13 |
| Encoder | 3.685 | 281 |
| Table | 1.125 | 25 |
| Link | 4.630 | 244 |
| Audit | 5.345 | driver |

All 797 imported declarations passed the three-axiom audit. The local
files contain 67 named theorems and 20 examples. The [new cases](FAILED.md)
include an incorrect prediction corrected by kernel evaluation. The
standalone audit covers this project and its pinned machine dependency.
The ResearchMath library root remains separate. Status L1 for the research
direction, with one machine-level composition checked.

## Fourth review · 2026-12-17

At `25d7847`, reviewed both boards, open draft PRs #8–14, the fourth
plan and the existing Hamming and machine modules in Mathlib `fc4f59e5`.
The new file imports only Link. No external source changes. Ran
`python -B replay.py PATH_TO_PUBLIC_3SUM_CHECKOUT` from this folder,
same platform, toolchain and 3SUM pin as in the second review. First
attempt failed at conversion of Boolean to natural verdicts and the
conditional branch through a translated PC. Explicit reduction and a
lemma commuting translation with if-then-else repaired both issues.

Cold single-thread replay started with 2.78 GiB free. Every command
exited 0 with warnings as errors.

| Module | Seconds | Declarations audited |
| --- | ---: | ---: |
| EndStatement | 1.263 | 118 |
| Reduction | 2.366 | 116 |
| Machine | 1.470 | 13 |
| Encoder | 4.643 | 281 |
| Table | 1.288 | 25 |
| Link | 5.716 | 244 |
| Return | 3.201 | 17 |
| Audit | 4.142 | driver |

Total 814 imported declarations passed the three-axiom audit. Local
files contain 68 named theorems and 30 examples. The new theorem
`resume` depends on propext and Quot.sound. Ten new examples include
the program length, positive and negative verdicts, re-entry across
a row boundary (timeout at 150 steps, accept at 151), malformed shape
and implicit rejection. The exact general [all-pairs proof](RESULTS.md)
is on paper. This standalone audit does not cover the ResearchMath
library root.
