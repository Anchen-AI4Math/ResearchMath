# ResearchMath board · 2026-12-13

[Machine-readable assignments](tasks.json) include scope, prerequisites,
acceptance, branches, input, limits, evidence and Git links. Budgets are
planning ceilings for repeat work, not measured usage or account quotas.
PRs #1 through #6 merged into `main` in order. The review column links to
the merge commits. Build links refer to the tested PR heads recorded in
`tasks.json`. Each merge produced the same tree as its tested head.

|Task|State|Goal|Review|Build|
|---|---|---|---|---|
|M0|MERGED|Bootstrap Lean and verify Git consumer, audit and replay|[#1](https://github.com/Anchen-AI4Math/ResearchMath/pull/1) [87ed9a2](https://github.com/Anchen-AI4Math/ResearchMath/commit/87ed9a2aea364200abb074e86bc34f8ae485a08d)|[Actions](https://github.com/Anchen-AI4Math/ResearchMath/actions/runs/49077174939)|
|M1|MERGED|Map candidate dependencies and proof preconditions|[#2](https://github.com/Anchen-AI4Math/ResearchMath/pull/2) [ffeaed4](https://github.com/Anchen-AI4Math/ResearchMath/commit/ffeaed497151a44e53b137ad26af9531c1fc98e8)|[Actions](https://github.com/Anchen-AI4Math/ResearchMath/actions/runs/49077175050)|
|P0-A|MERGED|Transport two subsets using joint counts|[#3](https://github.com/Anchen-AI4Math/ResearchMath/pull/3) [ef78e0a](https://github.com/Anchen-AI4Math/ResearchMath/commit/ef78e0aeddb4666ae11b75c13102aecad476b2ae)|[Actions](https://github.com/Anchen-AI4Math/ResearchMath/actions/runs/49077173726)|
|P0-B|MERGED|Exclude feasible assignments by exact dual and menu gaps|[#4](https://github.com/Anchen-AI4Math/ResearchMath/pull/4) [866d548](https://github.com/Anchen-AI4Math/ResearchMath/commit/866d548e9bf5a3d76db2e7ca20603c85a4d1dd08)|[Actions](https://github.com/Anchen-AI4Math/ResearchMath/actions/runs/49077174060)|
|P0-C|MERGED|Prove search cover soundness|[#5](https://github.com/Anchen-AI4Math/ResearchMath/pull/5) [3f2eaf3](https://github.com/Anchen-AI4Math/ResearchMath/commit/3f2eaf3701e3a1de314a4bf6858c92f8dc17e197)|[Actions](https://github.com/Anchen-AI4Math/ResearchMath/actions/runs/49077204587)|
|M3-M4|MERGED|Document methods and synchronize theorem types, axioms and dependencies|[#6](https://github.com/Anchen-AI4Math/ResearchMath/pull/6) [6d74bba](https://github.com/Anchen-AI4Math/ResearchMath/commit/6d74bba6c4b840f80b1bf380445f4aad567fcb6d)|[Actions](https://github.com/Anchen-AI4Math/ResearchMath/actions/runs/49077622238)|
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
worktree based on the latest `main`. A1, B1, C1 and D1 have disjoint file scopes. A maintainer integrates
new modules into root imports and the index after individual checks. Until then
compile new files directly with Lean and keep them DRAFT. No cloud calls are
allocated until the [resource policy](RESOURCE_POLICY.md) checks are complete.
Each worker must log the exact statement, build output, failure cases and
remaining assumptions. Keep logs sanitized before publication.
