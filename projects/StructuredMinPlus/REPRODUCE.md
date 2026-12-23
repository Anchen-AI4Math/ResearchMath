# Output-sensitive search in totally monotone matrices

Research software for the journal manuscript. The input is generated locally. The Python code uses the standard library only. There are no network requests, downloaded datasets or solver files. Use Python 3.11 or later, with assertions enabled. The recorded platform is CPython 3.14.7 on 64-bit Windows. Timing, garbage collection and traced allocation sizes are implementation dependent.

## Replay

From the extracted directory run one of the following commands. The second includes large cases and three legacy controls. The full replay may take several minutes.

~~~sh
python -B -S -u replay_journal.py
python -B -S -u replay_journal.py --full --legacy
~~~

The final line of the second command must show PASS for 17 drivers. A failed assertion, malformed example, missing module or subprocess failure stops the run. Each test may also be run directly from this directory. Indices are zero based. A positive requested count includes the entry having that one-based rank.

| Command after python -B -S | What it exercises |
|---|---|
| check_guards.py --full | Exhaustive small total orders, prefix lengths and half samples. Recomputes uncompressed sample winners and surviving candidates. |
| check_short_seed.py | Cubic labels, forced tapes, row windows and controls with unbounded retries. |
| check_bounded.py | Interpolation, repeated rejections, full exhaustion, constant tapes and the quota cap. |
| check_coins.py | Explicit inputs that charge the prescribed chain. The lower bound applies only to the procedure specified in the paper. |
| check_moments.py --full | Exact weighted fourth moments over cubic coefficients for five primes. An affine three-wise independent counterexample counts the surviving columns at the first split over all 2,720 masks for four sizes. |
| check_streaming.py --full | Histograms for all caps, multiple overflowing levels, a repeated mass group and invalid requests. |
| check_stream_select.py --full | Global rank rejection tests, fallback, quotas and both refinements on an implicit 6053 by 6053 matrix. |
| check_partial.py --full | Top orders, all blank patterns at three sizes, brute force over possible extensions and the three streaming interfaces. |
| check_intervals.py --full | The interval partition, all feasible requests on all eligible 3 by 3 inputs, blank pivots, forced failures and random instances. |
| check_vertical.py --full | The envelope hierarchy, 299,224 reports on 3 by 3 inputs, direct rebuilding of 66,366 cells and their conflict lists, all quota and global counts, the worked example, 200,438 batch and interval cases, forced splitting and larger inputs. |
| check_restart.py --full | Exact paths on small tori, inverse edges, integer timeouts, 10,000 schedules, a slow initial tape, rejected calls and six selector replays. |
| check_verifier.py --full | 58,176 proposed subsets for each selector, 74,496 threshold submissions, an indispensable nonwinner miss, interblock errors and 750 streams piped directly from the complete algorithms. |
| check_access.py --full | Counts key and predicate calls, comparing repeated removal, sampling and the optional deterministic front end. Reports medians for 32 fixed seeds. |
| check_workspace.py --full | Peak Python allocations during enumeration without retaining pairs at the consumer. Disables cyclic garbage collection. |
| check_samples.py, global_selection.py, check_storage.py | Earlier randomized controls and rejection paths, enabled with --legacy. |

The brute-force references, counters and verification hooks may use output-sized or larger arrays. They are excluded from the mathematical working-space bound. The access experiment measures oracle calls and does not compare wall-clock speed. Algorithms are illustrated with deterministic seeds, which make no claim about the statistical independence of a software generator. The bit model counts requests to a source of independent fair bits, not the implementation cost of seeding Python's generator.

## Interfaces implementing the main result

~~~python
from random import Random
from streaming import stream_report
from stream_select import stream_global, stream_quotas
from adaptive import adaptive_report

key = lambda i, j: (abs(i-j), i, j)
hit = lambda i, j: abs(i-j) <= 1
expected = [(0,0), (0,1), (1,0), (1,1), (1,2), (2,1), (2,2), (2,3)]
for reporter in (stream_report, adaptive_report):
    assert sorted(reporter(3, 11, key, hit, rng=Random(19))) == expected
assert sorted(stream_quotas(11, key, [1,0,2], rng=Random(19))) == [(0,0),(2,1),(2,2)]
assert sorted(stream_global(3, 11, key, 3, rng=Random(19))) == [(0,0),(1,1),(2,2)]
~~~

Sorting in this example is only for comparison. Consume pairs as they arrive to keep linear space. Order can depend on the tape. Exhaust a generator to populate its optional stats Counter. Never mutate an oracle or its input mid-run. The expected time is over independent fair bits for a fixed input. A supplied tape can produce unusually slow execution. The materializing controls in bounded.py and older entry points in short_seed.py do not carry the same collection of guarantees.

Every row must be strictly ordered. For columns a < b, a win by b over a persists at every later row. A hit predicate is a prefix of that row order. For global selection use globally distinct comparable keys extending every row order. If strictly lower costs of the later column persist use (cost, row, column). If weakly lower costs persist use (cost, row, -column). Do not use NaNs or other values that break the order. The algorithms assume these promises, they do not check the whole matrix. Partial inputs use partial.completed_key together with a last-occurrence oracle, or short_seed.window_key for monotone windows. Clip quotas and the global count to available sizes. Blanks always miss.

## One-pass answer verification

Theorem 2 is implemented in verify_answers.py, which needs only the Python standard library. It has its own iterative SMAWK routine. A proposed answer is a one-pass sequence of zero-based coordinate pairs in nondecreasing row order, with any order allowed within a row. The checker returns a Boolean and has no random inputs. It assumes a valid matrix and fixed strict keys as above. Omit None as a key. The quota vector is a read-only indexable sequence.

~~~python
from random import Random
from verify_answers import check_report, check_quotas, check_global
from streaming import stream_report

key = lambda i, j: (abs(i-j), i, j)
hit = lambda i, j: i == j
source = stream_report(4, 5, key, hit, rng=Random(17))
assert check_report(4, 5, key, hit, source)
assert not check_report(4, 5, key, hit, [(0,0), (1,1), (3,3)])
assert check_quotas(5, key, [2,0,1], [(0,1), (0,0), (2,2)])
assert not check_global(4, 5, key, 2, [(0,0), (3,3)])
~~~

The basic stream_report, stream_quotas and stream_global implementations emit in the required row order. The adaptive front end may emit multiple layers in succession, and the interval algorithms may emit by rectangle. They have no such guarantee. Use the checker for complete matrices with the specified stream order. Supplying a valid but out-of-order set is a format error. None of these procedures certifies that the input itself is totally monotone.

## Column intervals

For Theorem 3, supply half-open intervals of rows, one per column. The keys must obey the implication on fully defined rectangles. The code never queries the key or hit predicate on a blank. This example forces decreasing row minima, so a blank-last totally monotone completion is impossible. The three searches still apply.

~~~python
from random import Random
from column_intervals import ColumnIntervals

defined = {(0, 1): 7, (1, 0): 2}
input_matrix = ColumnIntervals(2, [(1, 2), (0, 1)], lambda i, j: defined[i,j])
assert sorted(input_matrix.report(lambda i, j: defined[i,j] <= 7, rng=Random(9))) == [(0,1), (1,0)]
assert sorted(input_matrix.quotas([1,1], rng=Random(9))) == [(0,1), (1,0)]
assert list(input_matrix.global_best(1, rng=Random(9))) == [(1,0)]
~~~

The fixed depth parameter d defaults to 6, sufficient for an exponent of 3/2 in the common bound on the row term. Choose d at least max(2, 3/epsilon), rounded up, for the stated exponent 1+epsilon. The constants can depend on d.

Theorem 4 uses the same input convention. It also returns row minima. An empty row receives None. Both algorithms use linear workspace. The hierarchy handles only columns with a domain boundary inside the current rows. Completely defined and completely blank columns use separate complete searches. A quota batch closes on reaching n entries. The test counters record the largest demand and the sum of partial column counts at batch roots.

~~~python
from random import Random
from vertical import VerticalSearch

defined = {(0, 1): 7, (1, 0): 2}
matrix = VerticalSearch(3, [(1, 2), (0, 1)], lambda i, j: defined[i, j])
assert matrix.minima(rng=Random(9)) == [1, 0, None]
assert sorted(matrix.report(lambda i, j: True, rng=Random(9))) == [(0,1), (1,0)]
assert sorted(matrix.quotas([1,1,0], rng=Random(9))) == [(0,1), (1,0)]
assert list(matrix.global_best(1, rng=Random(9))) == [(1,0)]
~~~

## Optional restarts

The restart module implements the deterministic budget schedule on an explicit clock. A search takes a replayable bit source and a function charging one step. It yields answers, each charged separately. Aborted trial outputs are discarded. The same tape is run again after the first successful dry run. Keep all trial state local and supply the same input every time. The search must be deterministic given the tape. For the full time theorem the clock counts all machine steps. The probe adapter is a smaller experiment using one tick per key or predicate call, one per output and a fixed initialization charge. It cannot interrupt uninstrumented bookkeeping between probes. Its counts have no wall-clock interpretation.

~~~python
from collections import Counter
from random import Random
from restart import probe_report

st = Counter()
answers = list(probe_report(8, 13, lambda i, j: (abs(i-j), j),
                            lambda i, j: i == j, 2, rng=Random(71), stats=st))
assert sorted(answers) == [(i, i) for i in range(8)]
assert st["outputs"] == 8 and st["bits"] == 16+42
~~~

## Lean checks

Optional standalone checks use Lean 4.36.0 (commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9), importing only Init. Run the following with that toolchain installed. No Mathlib or Lake package download is required.

~~~sh
python -B -S -u audit_lean.py
python -B -S -u audit_lean.py --replay
python -B -S -u audit_lean.py --nanoda
~~~

The first command compiles seven files with warnings treated as errors and checks the printed axiom dependencies of all 83 theorems. The second also uses leanexport and leanchecker from the same toolchain, with an explicit list of names for each export. The third adds nanoda_bin if installed. On the recorded toolchain Nanoda reports no typechecker errors and emits an axiom-printing diagnostic for each file. Use the Lean output to inspect dependencies. The checks allow only propext, Classical.choice and Quot.sound. To inspect an individual file run, for example, lean -j1 -DwarningAsError=true FiniteMoment.lean.

ReportingCore proves implications about winner order, the two sides of a filter, the cover, cuts and rank arithmetic. Some conclusions explicitly assume count inclusions established in the paper. Completion proves the forced-comparison criterion and its universal pattern version. QuotaCut checks separate earlier deterministic quota rules. VerticalCore covers selected claims about interval endpoints, alternations, conflicts, assigning rows and the sum of partial widths over batches. FiniteMoment proves the centered fourth-moment inequality and a tail bound for a finite table of scaled integer values, given mean and factorization assumptions. This covers a finite rational version of the moment argument. Interpolation, the remaining probability estimates, the complexity theorems and the Python programs have no end-to-end formal proof.

Restart checks deterministic budget inequalities and the rational tail arithmetic conditional on the standard walk estimate. The expansion theorem is an external mathematical input cited in the paper. It is not among these Lean results.

StreamCheck proves that a missed marked winner dominates the skipped part of its side, combines such covers, and proves the membership and strict global separation tests from a trace meeting the declared coverage and distinctness premises. It does not derive these premises from the Python implementation.

## Provenance

Developed from ResearchMath, StructuredMinPlus at a227f078bf23465f3f3957b858e8e2237cdb7748. The distribution includes the repository's Apache-2.0 license and notice. This revision changes product_bound.py, short_seed.py and threshold.py and adds the fixed-tape, streaming, adaptive and partial-input implementations and checks. OpenAI Codex assisted with the algorithms, reasoning, code, tests and exposition. Independent review remains necessary.
