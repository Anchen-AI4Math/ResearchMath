# OpenMathOS resource policy

Cloud CPU, RAM, queue limits, model balance, prices and reset dates are unknown.
Read the current account and scheduler before allocation. Do not store tokens,
credentials or raw private outputs. No paid or unknown-quota model calls by default.

* On this Windows host the initial snapshot showed 20 logical processors,
  about 15.6 GiB visible RAM and 1.9 GiB free. Default to one task, two
  Lean threads and sequential verifier processes. Recheck before starting.
  Reserve 1 GiB free and stop starting jobs if pressure or paging increases.
  For concurrent jobs require independent worktrees, disjoint write scopes,
  available CPUs and RAM based on measured peak plus headroom.
* After approval and quota discovery cap a model task at the smaller of its
  board allocation and available allowed quota. Record model, tokens, time
  and balance before/after. Stop after two failed approaches, a repeat error
  without new information, scope drift or budget exhaustion. Escalate a
  precise subgoal with minimal context and the latest compiler message.
* Prefer deterministic dependency scripts, finite enumeration and exact
  SAT/LP solvers. Solvers propose data only. Retain input hashes, seed,
  command, exit code and resumable batches under ignored logs or artifacts.
  Checkpoint long jobs at least every 15 minutes. Resume only at matching
  toolchain, source and data hashes.
* Reuse pinned Mathlib artifacts and incremental Lake traces. Key artifacts
  by toolchain, manifest, platform and commit. Use a project cold replay
  before release or on suspected staleness. Full dependency-source rebuilds
  need a separate measured allocation. Never share writable build directories
  between workers or use a cache hit as proof of verification.
