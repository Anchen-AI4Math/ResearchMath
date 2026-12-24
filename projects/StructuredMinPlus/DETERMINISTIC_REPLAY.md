# Computational supplement

**Deterministic selection in totally monotone matrices**

This is an AI-generated research draft for independent assessment.
The main bounds are proposed mathematical results. No human author
has yet independently established the claims. Do not infer publication,
peer review, priority or author approval from these checks.

## Quick start

Unpack into a new folder. Work in the folder containing this README.
No separate download, internet connection, numerical package or
compiler is needed for the Python checks. The public-domain latitude
sample is included. See BAND_DATA.md for its origin and checksum.
Use CPython 3.11 or later.
The reference run used CPython 3.14.7 on 64-bit Windows. Do not use
optimization flags that disable assertions.

~~~sh
python -B -S replay_deterministic.py
python -B -S replay_deterministic.py --full --tables
~~~

The first command is a smoke test. The second checks the main
implementation, enumerates the small cases, checks the integer
constructions and prints all four tables. Each driver runs in a
separate process. The same commands work offline. Large runs can take over an hour. The scripts neither
download the input nor require the journal template. The timings are
observations on one machine, not reproduction targets.

~~~sh
python -B -S replay_deterministic.py --full --only rank_short rank_bands deterministic
python -B -S replay_deterministic.py --full --tables --only band_tables global_entries profile_lower
python -B -S check_elapsed.py --full
~~~

To verify the archive after extraction, run the following from that
folder. The manifest does not cover itself. Extraction into an empty
directory avoids mixing different versions.

~~~sh
python -B -S -c "from pathlib import Path; from hashlib import sha256; rows=Path('SHA256SUMS.txt').read_text().splitlines(); assert rows and all(sha256(Path(p).read_bytes()).hexdigest()==h for h,p in (s.split('  ',1) for s in rows)); print(len(rows),'files verified')"
~~~

## Entry access and examples

Rows and column identifiers are zero based, ranks one based. The
fixed matrix may be accessed at any coordinate, including future
rows. Within a row the order is strict. If a later column is smaller
than an earlier column, this remains true at all later rows. For a
global selection use globally distinct keys. These are input
promises, not properties checked by reading all cells.

~~~python
from rank_bands import row_columns, deterministic, verify, batch_oracle
from rank_short import ShortRows
from rank_adaptive import AdaptiveRows
from rank_shallow import shallow
from rank_profile import threshold_counts

A = ((1,2,4), (3,5,6))
key = lambda i,j: A[i][j]
assert row_columns(2,3,key,[1,0],[2,3]) == [1,2]
online = ShortRows(2,3,key)
assert online.count(0,3) == 2
assert online.select(0,2) == 1
assert online.select(1,3) == 2
assert deterministic(2,3,3,key) == (3,(2,1))
assert shallow(2,3,3,key) == (3,(2,1))
adaptive = AdaptiveRows(2,3,key)
first = adaptive.select(0,2)
assert first == 1 and adaptive.count(0,2) == 2
assert adaptive.select(1,first+2) == 2
fixed = AdaptiveRows(2,3,key,common=2)
assert fixed.select(1,2) == 1
assert threshold_counts(3,[3,3],batch_oracle(3,key)) == (2,1)
assert verify(2,3,3,key,3,(2,1))
assert not verify(2,3,3,key,4,(3,0))
assert not verify(2,3,3,key,3.5,(2,1))
~~~

ShortRows is the short-sequence solver. AdaptiveRows handles arbitrary
adaptive rank and threshold requests on nondecreasing row numbers.
Use common=q for a sequence restricted to a single rank q. No future
query is needed. As in the paper, the whole matrix must be accessible.
shallow first tries an optional small explicit-tail certificate and
falls back to deterministic on failure. row_columns accepts an offline list, including repetitions,
and returns the original columns in request order. deterministic
returns the global key and inclusive counts. It needs only an entry
function. verify recomputes boundary ranks independently of the
search transcript. The threshold solver returns the vector of counts.
The options prefixed with an underscore in the entry points are test
hooks. They can override the schedule or the small-case finish rule.
Use defaults for the analyzed algorithm.

## Map of implementations and checks

* rank_envelopes.py maintains minima and maxima on a compressed
  column trie. rank_short.py uses these trees for equal histories,
  AVL concatenation, reference intervals and weighted selection.
  check_rank_short.py also compares the implicit classes to explicit
  hit words, scans all test pivots and tests invalid requests.
* rank_bands.py handles the five buckets, exchange logs, choice of
  widths by integer roots and the calls to the short solver.
  check_rank_bands.py uses a separate simulation of adjacent swaps
  and computes the full clipped potential, including at long jumps.
  The large cases include both ends of the clamp and empty epochs.
* rank_adaptive.py implements shared partitions with expiration tests
  and summary searches (rank_frontier.py) and positive and negative
  multisets (rank_window.py). check_rank_adaptive.py tests the local
  separation invariant, full cuts, short blocks, signed counts, reuse
  of full subtrees and queries chosen from earlier answers.
  check_depth_ceiling.py separately checks strict Monge examples for
  the row-query lower bound, including depth arithmetic.
* rank_shallow.py uses the explicit tails of rank_direct.py for a
  bounded early check. check_shallow.py tests the two failure modes
  and the complete fallback on comparison-only keys. For the large
  examples the cost reported is that of the early check alone.
  check_global_entries.py reproduces Table 3 using the deterministic
  entry algorithm without this optional check. The complete comparison
  also runs sizes 64, 256 and 1024. Its large cases are slow in Python.
* rank_aligned.py, rank_chains.py and rank_variation.py handle global
  selection, monotone chains and arbitrary low/high padding. The
  entry-only wrappers in rank_bands.py supply deterministic ranks
  even on implicit padded matrices. rank_profile.py includes counting,
  verification and independent reference adapters. rank_direct.py
  supports auxiliary comparisons in the outer reduction tests.
* check_deterministic.py uses the actual entry algorithms with
  comparison-only objects, short budgets, complete matrices and
  deliberately false proposals. It also tests an auxiliary extension
  to partial matrices (rank_intervals.py). No theorem about that
  extension is needed for this article.
* check_band_tables.py produces Tables 1 and 2, using a fresh external
  bit vector for each method. No key is obtained from this vector.
  It and the reference answers are outside the workspace analysis.
  The ordinary timings printed here include counting overhead.
  check_elapsed.py separately times four runs in alternating order
  without that counter after a short warm-up. Every answer is checked.
* check_aligned.py, check_rank_chains.py, check_variation.py and
  check_profile_edges.py isolate individual reductions. Some use
  explicitly sorted lists for diagnosis and synthetic prices.
  check_rank_direct.py and check_rank_profile.py supply common
  test generators. These reference procedures are not counted as
  executions of the deterministic entry-only algorithm.
* profile_lower.py and check_profile_lower.py construct strict
  integer Monge instances, examine perturbations and produce Table 4.
  The large cases are checked row by row. Neither finite enumeration
  nor timing evidence certifies an asymptotic statement.
* profile_parity.py builds a family with a common cut and histogram.
  The only unknowns are the orientations of pairs of fixed keys.
  check_profile_parity.py compares entire small families, recomputes
  adjacency without the majority rule and checks optimal exact decision
  depths by subset dynamic programming. It also streams the larger
  instances and checks the public key pairs, the two halves and the
  strict Monge slack. This is a separate construction from Table 4.

For a small example using no guessed asymptotic parameters, try

~~~python
from profile_parity import family
from rank_bands import deterministic

f = family(19,17,161,2,1,2)
w = f.canonical
_,other = next(f.neighbors(w))
def read_cut(w):
    A = f.matrix(w)
    x,d = deterministic(f.m,f.n,f.k,lambda i,j:A[i][j])
    return x, sorted(d), sorted(v for row in A for v in row), sum(d[:f.m//2])%2
u,v = read_cut(w),read_cut(other)
assert u[:3]==v[:3] and u[3]!=v[3]
~~~

The algorithms can use sorting and direct indexing for all maps.
The Python prototype uses some ordinary dictionaries for convenience
and diagnostics. The mathematical worst-case guarantee does not
assume worst-case constant time for hashing.

## Optional Lean replay

Lean 4.36.0, commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9. The
nine files use only Init. The toolchain pin is included. Install the
pinned tools ahead of a disconnected replay. Run in this directory.

~~~sh
python -B -S audit_lean.py --only BandHistory BandPotential BandCrossings ProfileCore ProfileLower ProfileSweep ProfileVariation BandOnline ProfileParity
python -B -S audit_lean.py --nanoda --only BandHistory BandPotential BandCrossings ProfileCore ProfileLower ProfileSweep ProfileVariation BandOnline ProfileParity
~~~

The shared driver knows about other project modules. Use --only as
above for this archive. The first command compiles the 206 theorems
and checks all their printed axiom reports. The second exports their
closures and additionally runs leanchecker and nanoda_bin when
installed. Use --replay in place of --nanoda for just the former.
The local run observed one Nanoda pretty-printer error per module
while printing axioms, but zero typechecking errors. Lean's own
#print axioms is checked separately against propext, Classical.choice
and Quot.sound. No Mathlib or solver trace is needed.

BandHistory, BandPotential and BandCrossings cover statements about
history order and pivots, clipped payments and a sequence of adjacent
transpositions, respectively. BandOnline covers short gaps, failure
persistence, the two cuts, the signed pivot search and depth arithmetic.
The Profile files cover supporting lemmas on search, verification,
padding and lower bounds. In particular, ProfileParity.treeBound
charges probes in a well-founded adaptive decision tree, given a
regular neighbor graph with disjoint differences and opposite true
answers. Its sample is a finite list, which can include finite random
tapes. Constructing that graph from the integer grids is a mathematical
argument in the paper. This
does not certify the Python, geometric bounds, full algorithms or
their complexity. The paper gives the mathematical arguments
to be assessed. The computational checks and this text were
generated with OpenAI Codex.
