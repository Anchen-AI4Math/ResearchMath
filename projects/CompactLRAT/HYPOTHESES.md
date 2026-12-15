# CompactLRAT · Decision question

Given an already trimmed positive-hint proof, hold the CNF, addition order,
clause IDs, literals and ordered hint lists fixed. Can batching expired clause
deletions lower total validation cost while retaining the smallest possible
peak number of live clauses?

* Mathematical endpoint — minimize deletion record count at that peak. Unit
  clause cost, unbounded batch length, no obligation to empty the database
  at the end. See [proof](RESULTS.md).
* Practical endpoint — compare preprocessing plus replay with LRAT-Trim
  followed by the same replay. Also compare a single direct check of the raw
  solver output. Require both correctness and a reproducible end-to-end gain.
* Novelty risk — the batching objective is narrower than general proof
  compression and may follow from standard lazy reclamation. A potential
  contribution would require a realistic cost model, a distinct algorithmic
  guarantee and an improvement against mature checkers.
