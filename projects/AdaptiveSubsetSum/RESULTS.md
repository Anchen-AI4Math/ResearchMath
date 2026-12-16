# Exact online DP with a mixed cover comparator

## Claim and model

For nonnegative items in arrival order let S₀ = {0} and
Sᵢ₊₁ = (Sᵢ ∪ (Sᵢ + xᵢ₊₁)) ∩ [0,T]. Updates maintain an exact
compressed set. Explicitly listing its members, retaining historical copies,
reporting witnesses and answering extra queries are separate costs.

A token denotes an integer interval of arbitrary length or an arbitrary subset
of w consecutive integers at any offset (one mask). Define K(S) as the fewest
tokens whose union is exactly S. Overlaps are allowed. There are no subtractions.
The comparator can change every token for free at every prefix.

**Proposition.** There is a deterministic online DP using O(K(Sᵢ)) work per
transition out of Sᵢ, O(1 + Σᵢ₌₀ⁿ⁻¹ K(Sᵢ)) work overall and O(maxᵢ K(Sᵢ))
working storage. Use a word RAM with w-bit Boolean operations, shifts,
comparison and addition in constant time. Allow constant-time quotient and
remainder by w or take w a power of two. T, input coordinates and intermediate
indices fit a constant number of words. Assume the workspace is addressable. Store endpoints as word/offset pairs and update them by quotient, remainder and carry. Skip weights above T before arithmetic.
This is a scan bound against representation sizes. An arbitrary implementation
can avoid even reading unchanged portions.

## Proof

Partition [0,∞) into aligned w-bit words. Discard empty words, store one token per
partial word and one interval per maximal consecutive group of full words.
Write H for this canonical token count.

1. K ≤ H ≤ 3K. The left inequality follows from feasibility. An interval of an
   optimal cover splits into at most two partial boundary words and one block
   of full words. A mask hits at most two words. Take the union of all full
   blocks and OR partial contributions at each remaining word. A resulting
   partial word consumes at least one boundary contribution there. Each new
   full block either contains an original full block or consumes at least one
   boundary contribution at one of its own words. These charges are disjoint.
   Thus H never exceeds the number of pieces. With w ≥ 2, [1,2w] inclusive
   gives H = 3 and K = 1.
2. Translate each canonical token by x and clip at T. Endpoints of a full
   block give at most three pieces as above. A partial mask splits by left
   and right shifts at its destination word boundary. Keep only in-range
   bits. A shift by the word width is implemented as zero on a machine with
   masked shift counts. Thus each of the old and translated sets emits only
   O(H) pieces even across arbitrarily long full blocks or empty gaps.
3. Each source copy has disjoint bit contributions. Sweep boundary events,
   XORing entering and leaving masks within each copy, then OR the two live
   masks. XOR across copies would be wrong. For sorted event generation,
   separate odd and even token indices. Tokens two indices apart have at
   least one intervening source word, so their translated **word** spans cannot
   overlap. Each parity stream is sorted by boundary position, including
   ties. Four-way merge and grouping cost linear time. The live OR between
   consecutive event positions is constant. Only full or empty masks can
   persist across several words since each partial contribution lasts one
   word. Emit partial words and coalesce adjacent full spans, ignoring empty
   spans. The canonical output has O(H) tokens. All local conversions, endpoint
   discovery and clipping are included. No scan of the entire capacity,
   enumeration of members or population count is needed.
4. The OR implements exactly the two choices of taking or omitting the item.
   Nonnegativity makes discarding sums above T permanent. Induction from {0}
   proves correctness, including duplicates and zero. Summing steps 1–3 gives
   the stated bounds.

An independent cover oracle starts at the least uncovered point u. It takes
whichever reaches farther, the full consecutive run starting at u or all points
in [u,u+w). Any token covering u reaches no farther into the remaining set.
Replacement preserves coverage there. Induction proves greedy optimality.

## Fixed formats and conversions

Let s, r, D, W count points, maximal consecutive runs, nonempty words and
words through the maximum, respectively. K ≤ min(s,r,D,W). Merging a sorted
point list or runs with a clipped translated copy costs O(s) or O(r). A dense
shift-OR costs O(W′) words with W′ through min(T,max S+x), including zero
initialization. Sparse packed words cost O(D) by merging translated masks.
Points to runs cost O(s), runs to points O(r+s), runs to dense O(r+W).
Dense to runs costs O(W+r) given constant-time bit scan by enumerating word
transition bits and handling boundary carry. Point-to-dense and the reverse
cost O(W+s) under the same assumption. The mixed sweep avoids all whole-set
conversions.

## Separation for full scans

Let w be a sufficiently large power of two, M = 2^(w/2), R = 2Mw+1 and
T = R+Mw−1. Use items R, then 2,4,…,M/2 (doubling), then 1, then
M,2M,…,Mw/2 (doubling). Coordinates fit in w bits. Before adding 1, S
is two separated copies of {0,2,…,M−2}. Thus any fixed point-list or run
scan incurs Ω(M) work just at that update. After 1 both copies become
intervals. Immediately before the final item each has length Mw/2, forcing
Ω(M) word reads in either fixed packed scan, even when zero words are omitted.
The mixed cost through the even phase is O(log M + M/w) by summing a geometric
sequence of occupied word counts. The remaining interval phase costs O(log w).
The total is O(M/w), giving an Ω(w) separation from the best of these four
fixed whole-state scans. For any input r ≤ wK since each token alone has at
most w runs, so the order of this separation is tight for the **scan-size**
comparison. Reordering, lazy updates, GCD preprocessing or a compressed bitmap
fall outside this lower bound.

## Status

Paper proof for this comparator only. No novelty, state-of-the-art speed,
formal verification or general subset-sum lower bound is claimed. See
[measurements](PROGRESS.md) and [overlap](LITERATURE.md).

## Second review · 2026-12-16

[Compressed-stream derivation](REVIEW.md) recovers the whole update guarantee
using a standard run-length scan and the known shift mechanism. Legal
subset-sum states approach the factor three. The original pilot's timing
losses stand. Archive this paper direction.
