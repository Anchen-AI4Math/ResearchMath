# M0 replay · 2026-12-15

Branch `m0/fine` from 916c9042a63d5314bacc5c42ed8c170d3aef6669. Reviewed both boards, PR status and the Mathlib computability interfaces before implementation. DRAFT, outside the library root. No solver inputs or changes to external checkouts.

From this project directory, run the following with the repository toolchain.

```sh
lean -j1 -DwarningAsError=true Reduction.lean
python replay.py
```

The script fetches the one [licensed public source](LITERATURE.md) at commit 0c6cfff904fce422ccef62617faff4a468673589 and checks SHA-256 `4291e3f05781cea42f9d672ff73ceac1f6d1a0c3021038e94372fa8f7e1ad987`. For offline replay use `python replay.py PATH_TO_PUBLIC_3SUM_CHECKOUT`. This tested mode uses git show at the same commit. Both modes build in a temporary directory with one Lean thread and warnings as errors.

Windows x86-64, CPython 3.14.7, Lean 4.36.0 commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9. The source package originally targets 4.33.1. Only its standalone EndStatement was rebuilt. Offline clean module compilation times were 0.950 s for EndStatement, 1.791 s for Reduction and 0.955 s for Machine. Each exited 0. All 13 named theorem axiom reports contained only a subset of propext, Classical.choice and Quot.sound. Six concrete examples passed including unequal lengths, a cost spike and width edge cases. The root verification script excludes these project files. The checks give no whole-program runtime certificate.
