# Journal study, started 23 December 2026

This is a local continuation of the matrix-search study, on
`research/tm-journal` at `a227f078bf23465f3f3957b858e8e2237cdb7748`.
The coordination snapshot is `b6ed11d9e40e6ae302d1d354e748f72e1028e5ce`.
Both library boards were read before work. The GitHub pull-request search
returned eight open drafts, the coordinator #8, clique #9, LRAT #10,
matrix search #11, subset sum #12, reductions #13, bit DP #14 and
cache update #15. The root source and verification scripts at this base
match local `main` at `916c9042a63d5314bacc5c42ed8c170d3aef6669`.
The existing worktrees are kept separate. No author or venue commitment.

## Decision tests

1. Check the exact statements and operation model in Chan's three theorems,
   and search for superseding work. Trace the two attempts in the quota
   reduction, all effects of shared labels, and storage on rejected draws.
2. Try to remove variable-length randomness from both selectors even
   for arbitrarily tall inputs. Require a bound on work **including**
   attempts reached after previous failures, a deterministic exact
   fallback, and tests forcing the fallback.
3. Try to exploit the reporting bound beyond complete inputs.
   Count all extra copies, searches and endpoint access. Exclude any
   claim for which a direct known method gives the same result.
4. Prepare a self-contained journal manuscript, an artifact that
   runs from a clean directory, a record of literature and verification,
   and separate guidance about authorship and eligibility. Keep local
   qualifications and private material outside the public paper.
5. Use only research inputs suitable for the repository, with no external
   material redistributed. Check the entire library root and rejected
   certificates. Local finite checks cannot certify asymptotic bounds,
   priority, journal acceptance or academic credit.

## Result · 24 December 2026 (UTC+8)

Local **DRAFT** for independent review. The proposed bounds are in
[the journal manuscript](paper/journal/README.md). The files belong to
the experiment directory and have not been added to the library root.
No external peer review, priority decision or publication. Earlier
public work and overlap are identified in [the literature record](ROUND10_PRIOR.md).
See [the review map](REVIEW10.md) and [replay instructions](REPRODUCE.md).

- Complete matrices, three listing interfaces. The proposed algorithms
  achieve expected $O(m+n+D)$ time, worst-case $O(m+n)$ working words
  with write-only output and worst-case $O(\log(2n))$ fair bits.
  The main new space argument groups possible calls in a deterministic
  cover even though they share a cubic. The selection attempts use a
  finite tape plus a fallback. The restricted entropy argument concerns
  full scans on input-independent chains. The three-wise example
  incurs at least $Kh/8$ expected pending width at the first split.
- A proposed answer in nondecreasing row order has a deterministic
  one-pass check on complete matrices. Omitted cells are covered by
  missed winners. The least excluded key permits a single comparison
  between blocks for global selection. The time bound is worst-case
  $O(m+n+D')$ for $D'$ proposed pairs, with $O(n)$ working words.
- Arbitrary interval columns under the four-defined-entry promise.
  Two algorithms use $O_\epsilon(n+m^{1+\epsilon}+D)$ or
  $O(m+n+u\alpha(N)L(N)+D)$ expected time where $u$ is the number of
  proper nonempty domains, $N=\max(1,\min(m,u))$, $L(N)=\Theta(\log\log(4N))$.
  The latter uses two endpoint types, fixed-row conflict moments and
  a backward walk. Equal quotas and monotone endpoints are unnecessary.
- Optional restarts use a counting sink, an expander walk and geometric
  budgets. The expectation and order of worst-case space are preserved.
  With $O(\log(2n))$ bits, the tail guarantee allows an additional
  logarithmic time factor for inverse-polynomial failure probability.
  Failure here concerns time only. The Python probe clock measures a
  strict subset of costs.

### Root verification and pins

The warm local root used for verification was at
`64153e5e8009a9434a54e407ba832904e7a0e458`. Excluding the experiment
directory, the only file differing from the journal base was
`.github/workflows/update-toolchain.yml`. The library, tests, examples,
pins and verification scripts match. `python -B -S scripts/check.py`
also passed in this journal worktree. No external checkout was modified.

Lean 4.36.0, commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`,
Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`,
CPython 3.14.7, Windows AMD64. Local Mathlib searches preceded the
standalone work. No root additions or broad imports were needed.

| Step of the root verification | Observed wall seconds | Result |
|---|---:|---|
| Source policy and pins | 0.15 | Passed |
| Six Python tests | 0.33 | Passed |
| Warm Lake build | 19.85 | 1,766 jobs |
| Cover, Joint, Separation, Smoke | 10.38, 24.75, 13.95, 13.99 | Passed including rejected covers, nonzero columns, zero gaps, wrong signs and bad patterns |
| Three examples | 5.75, 10.41, 11.71 | Passed |
| Audit of the full library root | 19.07 | 99 declarations |
| Independent export and replay | 13.12 | Kernel accepted, Nanoda checked 5,301 declarations without typechecker errors, one axiom-printing diagnostic |
| Index check | 0.18 | 9 synchronized |

### Separate artifact replay

The software archive was unpacked into a new directory, and its SHA-256
manifest was verified before execution. All five usage examples passed.
Running `python -B -S -u replay_journal.py --full --legacy` took
521.946 seconds for 17 drivers. The subtotals below are observations
from this run. No external data, networking, installed Python packages
or solver outputs were used in these tests.

| Driver | Wall seconds | Scope |
|---|---:|---|
| check_guards | 107.038 | 45,300 two-row and 867,000 three-row cases |
| check_short_seed | 4.725 | Fixed labels and earlier rejection controls |
| check_bounded | 31.351 | Constant and exhausted tapes, widths and caps |
| check_coins | 6.082 | 3,123 cubic tapes for the restricted lower-bound inputs |
| check_moments | 16.227 | 17,764 cubic tuples and 2,720 affine masks |
| check_streaming | 126.673 | 14,850 caps and polynomials, repeated mass group |
| check_stream_select | 73.487 | Rejected brackets, 8,100 fallback ranks, 18,319,404 cells checked on the two-refinement input |
| check_partial | 4.723 | 73,857 systems of top orders, 9,907 extendible |
| check_intervals | 33.155 | 1,643 interval systems, 824 lacking a blank-last completion |
| check_vertical | 52.254 | 299,224 reports, 66,366 cells, 200,438 endpoint cases, production cap failures |
| check_restart | 2.225 | 10,000 schedules, 300 exact walk counts, aborted runs and final replay |
| check_verifier | 18.148 | 58,176 proposed sets for each selector, 74,496 reporting decisions, 750 production streams |
| check_access | 13.012 | Two instance families, 32 seeds per size |
| check_workspace | 23.828 | Traced allocations with cyclic collection disabled |
| check_samples | 4.886 | Earlier stochastic controls |
| global_selection | 2.630 | 4,200 earlier global cases |
| check_storage | 1.338 | Earlier caps and forced restorations |

`python -B -S -u audit_lean.py --nanoda` took 31.582 seconds with the
pinned toolchain. Each file imports Init only. The command checked all
83 printed theorem dependencies, compiled with warnings treated as errors,
exported only the requested closures, and replayed them with leanchecker
and Nanoda. Lean found no dependencies outside propext, Classical.choice
and Quot.sound. Nanoda issued one "Unable to print axioms" diagnostic per
export and no typechecker errors. The exported closures overlap.

| File | Theorems | Compile s | Export s | Kernel replay s | Nanoda s | Declarations |
|---|---:|---:|---:|---:|---:|---:|
| ReportingCore | 15 | 3.354 | 1.542 | 0.874 | 0.467 | 1,642 |
| Completion | 7 | 1.917 | 1.397 | 0.692 | 0.367 | 1,600 |
| QuotaCut | 4 | 1.118 | 1.191 | 0.123 | 0.028 | 184 |
| VerticalCore | 16 | 1.621 | 1.454 | 0.742 | 0.423 | 1,654 |
| FiniteMoment | 23 | 2.610 | 1.696 | 1.658 | 0.924 | 3,034 |
| Restart | 7 | 1.257 | 1.386 | 0.570 | 0.283 | 1,576 |
| StreamCheck | 11 | 1.292 | 1.493 | 0.730 | 0.326 | 1,768 |

These statements are components with hypotheses. In particular the
probabilistic analysis, interpolation, complexity bounds and the
executable algorithms lack end-to-end formal proofs. The independent
checkers validate proof objects and do not constitute a mathematical
review of the full paper. The original public working draft, the current
manuscript and the original library are distinct objects.


The checked software package (SHA-256
d2424c0e96162d1962d473df5d2cccfb64289d6c539b61cd5c8da86dd388e554)
contains its own digest list, the pinned toolchain file and the
original license and notice. The one-pass checker has a separate
iterative SMAWK routine. It imports only a counter from the Python
standard library. The error tests include a repeated pair, a missing
pair, a wrong rank and a false global cut spanning 482 blocks.
