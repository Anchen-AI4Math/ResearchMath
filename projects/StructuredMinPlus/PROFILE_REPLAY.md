# Computational supplement

**Adaptive selection in totally monotone matrices**

This is an AI-generated research draft for independent assessment.
The main bounds are proposed mathematical results. No human author
has yet independently established the claims. Do not infer publication,
peer review, priority or author approval from these checks.

## Quick start

Unpack into a new folder. Work in the folder containing this README.
No separate download, internet connection, numerical package or
compiler is needed for the Python checks. The public-domain latitude
sample is included. See INDEX_DATA.md for its origin and checksum.
Use CPython 3.11 or later.
The reference run used CPython 3.14.7 on 64-bit Windows. Do not use
optimization flags that disable assertions.

~~~sh
python -B -S replay_profile.py
python -B -S replay_profile.py --full --tables
~~~

The first command is a smoke test. The second enumerates small cases,
builds the large integer matrices, reruns both reference reductions and
the entry-based alternatives, and prints all four tables at the end.
Allow tens of minutes and several GB of available memory for large
cached experiments. Each check runs in its own process. No external
calls are made. Keep the process output if a record of runtimes is
wanted. Timings depend on hardware and background load. The order
statistics, checks and table measurements use no wall-clock decisions.

Individual experiments can be selected. For example,

~~~sh
python -B -S replay_profile.py --full --only aligned rank_chains
python -B -S replay_profile.py --full --tables --only comparison profile_lower latitudes
~~~

To verify the archive after extraction, run the following from that
folder. The manifest does not cover itself. Extraction into an empty
directory avoids mixing different versions.

~~~sh
python -B -S -c "from pathlib import Path; from hashlib import sha256; rows=Path('SHA256SUMS.txt').read_text().splitlines(); assert rows and all(sha256(Path(p).read_bytes()).hexdigest()==h for h,p in (s.split('  ',1) for s in rows)); print(len(rows),'files verified')"
~~~

## Interfaces and a small example

The Python interfaces use zero-based rows and columns and one-based
order statistics. Keys are globally distinct. The decisive comparison
in a row is strict. On numerical ties use a strict ordering satisfying
the total monotonicity implication. All matrix algorithms assume the
input promise. They do not spend quadratic time testing it.

~~~python
from rank_aligned import aligned, aligned_direct
from rank_index import RankIndex
from rank_chains import reference_common
from rank_profile import reference_batch, threshold_counts, verify_prefixes
from rank_intervals import Layout, interval_select, verify_interval_counts, reference_oracle

A = ((1,2,4), (3,5,6))
key = lambda i,j: A[i][j]
batch = reference_batch(3,key)
target = (3,(2,1))
assert aligned(2,3,3,batch,common=reference_common(key)) == target
assert aligned(2,3,3,batch,common=reference_common(key),variation=True) == target
index=RankIndex(2,3,key)
assert aligned(2,3,3,index.batch,diversity=False) == index.select(3) == target
assert index.locate(0,2) == (2,1)
assert index.through(0,3)==2 and index.verify(3,*target)
assert aligned_direct(2,3,3,key,compact=True) == (3,(2,1),((2,),(0,)))
assert threshold_counts(3,[3,3],batch) == (2,1)
assert verify_prefixes(3,3,3,(2,1),batch)
assert not verify_prefixes(3,3,4,(3,0),batch)
layout = Layout(2,[[(0,2)],[(0,1)],[(1,2)]])
assert interval_select(layout,3,key=key) == target
assert verify_interval_counts(layout,3,3,(2,1),reference_oracle(key))
~~~

* **aligned** takes a batched row procedure. Each call receives row ids
  in increasing order, corresponding positive ranks and a Boolean.
  If true, measure ranks from the largest end. Return keys, without
  transforming their values. Pass an additional common-rank callback
  to price and use monotone padding. A Chain provides local rows,
  width, one rank and an implicit cell method read(key,i,j). The common
  callback returns the selected transformed Label in each local row.
  The decoder checks real labels and direction. The interface assumes
  the numerical answers of the row callbacks are correct. Use
  variation=True with a common procedure that also accepts TwoSided
  plans to enable all three bounds. The width, rank, rows, read and
  decode interfaces are shared. The two-sided option is off for the
  monotone-only and unpadded ablations in the paper.
* **reference_batch**, **reference_common** and **reference_oracle**
  sort selected rows. The formula-based callbacks in the benchmarks
  exploit the input generator's known order. None implements the
  geometric algorithms of Chan, SODA 2021, Theorems 3.3 and 3.5
  ([DOI](https://doi.org/10.1137/1.9781611976465.89)). The direct entry
  algorithms are runnable alternatives with their own weaker bounds.
* **aligned_direct** uses explicit tails and endpoint sweeps.
  **rank_direct.direct** uses explicit tails and the two completions.
  With compact=True the payload in row i lists selected columns if
  twice its count is at most the width, otherwise excluded columns.
  With memo=True each distinct cell is read only once. With memo=False
  probes count all calls, including repeats.
* **RankIndex** builds persistent orders directly from the matrix. The
  optional queries parameter is the anticipated number of row queries,
  a positive integer. The default is m. For a global selection use
  select(k), which searches all m times s lists at once. The other
  methods support repeated queries on the same input. Pass groups=s
  to force a specific number of groups instead of the adaptive policy.
  The optional cache is off by default. For a batch callback use
  index.batch. It is an alternative with its own deterministic bound.
* **Layout** accepts sorted disjoint half-open runs of defined rows per
  column. Supply either key or batch to interval_select. Empty rows
  return zero counts. No ordering of the interval endpoints between
  columns is needed. The interval verifier accepts physical counts
  without a split among pieces.
* **threshold_counts** and **verify_prefixes** take the same batch
  interface. The default grouping tests the profile bound. The wrapper
  rank_chains.chain_batch supplies the padding alternative.
* Passing stats collects counters. Signatures starting with underscores
  provide internal invariant and failure tests. A zero trial budget is
  raised to one on rejection. A group price is the corresponding integer
  cost expression before logarithmic factors. It is neither time nor
  a count of physical probes.
* **profile_lower** constructs strict integer Monge matrices. The
  incidence generator takes the number of nonpositive residuals before
  adding residues. The counts-only construction reserves one more such
  position than the requested rank. Large examples stream one row at
  a time in the test drivers. The optional materialized constructors
  may require substantially more memory.

## Evidence map

| Driver name for --only | Main checks |
|---|---|
| aligned | Displacement inequality on integer histograms, exhaustive ranks, tiny budgets, empty suffixes, price caps, unsorted TM tables |
| rank_chains | Longest subsequences, all fully defined comparisons in small padded matrices, invalid labels, row-order experiments |
| variation | Minimum widths by breadth-first search, two-sided padding, variation of colored classes, cap and label rejection, prices |
| profile_edges | Row thresholds, candidate keys and deliberately false count vectors |
| rank_profile | Virtual completion search and rejected guesses, independent of the endpoint sweeps |
| profile_rounds | Additional comparison with a weighted-median union selector |
| rank_direct | SMAWK and retained intervals, original column numbers, caching and boundary cases |
| comparison | Tables 1 and 2, repeated ranks, common budgets, seeded permutations and implicit Monge costs |
| rank_intervals | Arbitrary missing-cell masks, unusual lengths and multiple runs, rejected physical certificates |
| profile_lower | Table 3, floor bounds, padding, residuals, strict inequalities, single-cell and whole-line changes |
| count_lower | Fixed thresholds, complementary ranks and exchanges with the reserved incidence |
| index | Persistent ordering, split and merge, all choices of group count, incorrect proposals, simultaneous changes and skipped rows |
| latitudes | Table 4, input verification, complete-sort reference, fresh caches per method, three levels of coordinate detail |

Table 1 rows are identified by separated, one, spread, concentrated,
balanced and decaying. Table 2 also prints percentages. The integer
bit lengths in Table 3 refer to absolute entry values. Table 4 uses
zero for an ungrouped query latitude. Scripts print
additional trials not shown in the paper. A local inequality check
and a complete resort are counted separately.

## Optional Lean checks

Use the lean-toolchain file with Lean 4.36.0. Each checked file imports
only Init. The script can be run independently of a Lake build.

~~~sh
python -B -S audit_lean.py --only ProfileSweep ProfileCore ProfileLower ProfileVariation
python -B -S audit_lean.py --nanoda --only ProfileSweep ProfileCore ProfileLower ProfileVariation
~~~

The second command needs leanexport, leanchecker and nanoda_bin in the
toolchain bin directory. Use --replay without --nanoda if only the first
two are installed. The shared script names additional, unrelated files
from the parent project, which is why the --only arguments are explicit.
It inventories theorem names, checks individual axiom reports and audits
the exported closures. The allowed foundational assumptions are propext,
Quot.sound and Classical.choice. Nanoda can issue a final pretty-printing
warning on the exported closure despite successful type checking. The
Lean axiom reports are checked independently.

ProfileSweep checks integer displacement, charging, endpoint set
inclusion, aligned spacing and padding facts. ProfileCore checks an
abstract row-count model for completions, weighted errors and acceptance.
ProfileVariation checks the exact minimum width and rank in a discrete
schedule of low dummy counts, necessity for binary bands, preservation
of the comparison implication, and the change in variation on a class.
ProfileLower checks coordinate identities, conditional integer margins,
rank changes and the finite uniformly weighted version of the randomized
probe lemma. The scripts do not prove the correctness of Python, the
external rank algorithms, analytic asymptotics, priority, or the whole
manuscript. These require independent examination.

The LICENSE and NOTICE are retained from the research repository.
Publisher templates, external papers and machine-specific data are
excluded.
