# ResearchMath

Reusable mathematics and checked certificates for Lean 4 research. Apache-2.0.
Use the checked-in toolchain and manifest. Run `lake exe cache get`, then
`lake build`. Import `ResearchMath` or the individual module you need.

Run `python scripts/verify.py --cold` for a clean project rebuild, API examples,
environment axiom audit, kernel replay and independent Nanoda check.
Add `--cache` to fetch Mathlib artifacts. A fresh clone without dependency
artifacts plus `lake build` rebuilds dependencies too. Project cold timings
exclude that expense. Incremental builds reuse Lake traces.

Run `python scripts/consumer.py` on a committed checkout to test a fresh
Git-only consumer. For remote use set the dependency URL to
https://github.com/Anchen-AI4Math/ResearchMath.git and pin a reviewed SHA.
Weekly stable upgrades run on the default branch and require successful
verification before a PR. Published release tags trigger Linux x86_64
packing, SHA256 and build metadata. Keep tags immutable and include the
Lean version and short commit in release tags. Other platforms build from source.

## Start with a method

| Question | Method | Compiled example |
|---|---|---|
| Can one permutation align two subsets? | [Joint counting](methods/Joint.md) | [Two pivots](Examples/Joint.lean) |
| Can a weighted sum rule out feasibility? | [Separation](methods/Separation.md) | [Incompatible bounds and binary columns](Examples/Separation.lean) |
| Does a finite tree cover every candidate? | [Search](methods/Cover.md) | [Overlapping intervals](Examples/Cover.lean) |

Search with `python scripts/index.py --type feasible`. See the
[reproduction guide](docs/VERIFICATION.md), [source inventory](research/EXTRACTION.md)
and [resource policy](research/RESOURCE_POLICY.md). Only public inputs are used
in the library. No external project certificates are required.

See the [work board](research/BOARD.md) and [verified results](research/RESULTS.md).
