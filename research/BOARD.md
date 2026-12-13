# ResearchMath board · 2026-12-13

[Machine-readable assignments](tasks.json) include scope, prerequisites,
acceptance, branches, input, limits, evidence and Git links. Budgets are
planning ceilings for repeat work, not measured usage or account quotas.
The PRs form a review stack in table order. Main contains only the seed.
Review and retarget dependents in order before merging. No review or merge
is inferred from a green check.

|Task|State|Goal|Review|Build|
|---|---|---|---|---|
|M0|DRAFT|Bootstrap Lean and verify Git consumer, audit and replay|[#1](https://github.com/Anchen-AI4Math/ResearchMath/pull/1) [067cc8c](https://github.com/Anchen-AI4Math/ResearchMath/commit/067cc8cd3afccf7dda4a6f23053a1a70ca1a654f)|[Actions](https://github.com/Anchen-AI4Math/ResearchMath/actions/runs/49077174939)|
|M1|DRAFT|Map candidate dependencies and proof preconditions|[#2](https://github.com/Anchen-AI4Math/ResearchMath/pull/2) [a886779](https://github.com/Anchen-AI4Math/ResearchMath/commit/a88677962a8aeb6a5da9ef2403a660c9538b764f)|[Actions](https://github.com/Anchen-AI4Math/ResearchMath/actions/runs/49077175050)|
|P0-A|KERNEL|Transport two subsets using joint counts|[#3](https://github.com/Anchen-AI4Math/ResearchMath/pull/3) [0487788](https://github.com/Anchen-AI4Math/ResearchMath/commit/04877882f5f111781c97a51f46e40869555adff0)|[Actions](https://github.com/Anchen-AI4Math/ResearchMath/actions/runs/49077173726)|
|P0-B|KERNEL|Exclude feasible assignments by exact dual and menu gaps|[#4](https://github.com/Anchen-AI4Math/ResearchMath/pull/4) [faff95d](https://github.com/Anchen-AI4Math/ResearchMath/commit/faff95da10a1466e65c23d489198f6cd1713a35f)|[Actions](https://github.com/Anchen-AI4Math/ResearchMath/actions/runs/49077174060)|
|P0-C|KERNEL|Prove search cover soundness|[#5](https://github.com/Anchen-AI4Math/ResearchMath/pull/5) [9e682f7](https://github.com/Anchen-AI4Math/ResearchMath/commit/9e682f72dc536bbe49495d809af37226fc709e3a)|[Actions](https://github.com/Anchen-AI4Math/ResearchMath/actions/runs/49077204587)|
|M3-M4|DRAFT|Document methods and synchronize theorem types, axioms and dependencies|[#6](https://github.com/Anchen-AI4Math/ResearchMath/pull/6) [4d6075a](https://github.com/Anchen-AI4Math/ResearchMath/commit/4d6075a765f4c8a2e08dd776c74c3354e690d9e4)|[Actions](https://github.com/Anchen-AI4Math/ResearchMath/actions/runs/49077622238)|
|A1|TODO|Lift label preservation to membership iff for both sets|Unclaimed|Pending|
|B1|TODO|Prove infeasibility for a two-item resource allocation with rational weights|Unclaimed|Pending|
|C1|TODO|Verify an interval split without enumerating points|Unclaimed|Pending|
|D1|TODO|Test the four search modes and stale metadata rejection|Unclaimed|Pending|

KERNEL means actual Lean compilation and a successful standard-axiom audit.
DRAFT includes non-theorem deliverables awaiting review. Use ACTIVE when
claimed, BLOCKED with a concrete reason, REVIEWED after semantic review and
MERGED only after GitHub integration. See [verification](RESULTS.md).

## Next workers

Check open PRs and this board, then claim one row in a dedicated branch and
worktree based on the cumulative tools/theorem-index commit or a reviewed
successor. A1, B1, C1 and D1 have disjoint file scopes. A maintainer integrates
new modules into root imports and the index after individual checks. Until then
compile new files directly with Lean and keep them DRAFT. No cloud calls are
allocated until the [resource policy](RESOURCE_POLICY.md) checks are complete.
Each worker must log the exact statement, build output, failure cases and
remaining assumptions. Keep logs sanitized before publication.
