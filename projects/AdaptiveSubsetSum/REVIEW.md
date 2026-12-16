# Second review · 2026-12-16

**Archive the current paper direction.** Word-aligned run-length encoding,
a known compressed shift, and a standard stream merge give the [M0 bound](RESULTS.md)
with modest bookkeeping. The mixed-cover comparison is our derivation below.
We did not find an explicit statement of that comparison in the inspected
sources. Its short derivation and the negative timing pilots make it weak
evidence for an independent contribution.

## What the sources establish

The distinction between an algorithmic technique and a specific library's
memory allocation matters here. The following are primary source inspections.
No third-party implementation was copied, compiled or benchmarked.

* **FastBit, WAH.** The [format and length restriction](https://github.com/gingi/fastbit/blob/5370ce2877c9e435b39d81f66b0550e7d740a8fe/src/bitvector.h#L32-L51)
  reserve one tag bit and use a second bit plus a count for uniform words.
  See the [constants](https://github.com/gingi/fastbit/blob/5370ce2877c9e435b39d81f66b0550e7d740a8fe/src/bitvector.cpp#L18-L31),
  [coalescing](https://github.com/gingi/fastbit/blob/5370ce2877c9e435b39d81f66b0550e7d740a8fe/src/bitvector.h#L696-L760) and
  [compressed OR](https://github.com/gingi/fastbit/blob/5370ce2877c9e435b39d81f66b0550e7d740a8fe/src/bitvector.cpp#L2870-L2934).
  The [dispatcher](https://github.com/gingi/fastbit/blob/5370ce2877c9e435b39d81f66b0550e7d740a8fe/src/bitvector.cpp#L1438-L1471) can choose an
  uncompressed output. For the analysis we always coalesce the output.
  [Redistribution terms](https://github.com/gingi/fastbit/blob/5370ce2877c9e435b39d81f66b0550e7d740a8fe/COPYING).
* **JavaEWAH.** [Shift](https://github.com/lemire/javaewah/blob/86f37ab370b74282989e40917b2786ad9fb65f94/src/main/java/com/googlecode/javaewah/EWAHCompressedBitmap.java#L2078-L2146) divides the offset into
  whole words and a remainder. It carries bits between literals and treats
  the first word of a fill separately, copying the rest as a fill.
  [OR](https://github.com/lemire/javaewah/blob/86f37ab370b74282989e40917b2786ad9fb65f94/src/main/java/com/googlecode/javaewah/EWAHCompressedBitmap.java#L997-L1081) scans runs and literals together.
  [Masking the last word](https://github.com/lemire/javaewah/blob/86f37ab370b74282989e40917b2786ad9fb65f94/src/main/java/com/googlecode/javaewah/EWAHCompressedBitmap.java#L1413-L1436) is supported within that word.
  But shift preallocates the old buffer size plus the rounded word offset
  [here](https://github.com/lemire/javaewah/blob/86f37ab370b74282989e40917b2786ad9fb65f94/src/main/java/com/googlecode/javaewah/EWAHCompressedBitmap.java#L2091-L2097), backed by a [long array](https://github.com/lemire/javaewah/blob/86f37ab370b74282989e40917b2786ad9fb65f94/src/main/java/com/googlecode/javaewah/LongArray.java#L24-L34).
  For a singleton shifted by $2^{26}$ bits, this asks for 1,048,576 extra
  64-bit slots despite a single zero fill being sufficient for the gap.
  Also, the [run count uses 32 bits](https://github.com/lemire/javaewah/blob/86f37ab370b74282989e40917b2786ad9fb65f94/src/main/java/com/googlecode/javaewah/RunningLengthWord.java#L150-L162).
  Our argument changes the allocation and truncates the stream while consuming it.
  [Apache-2.0](https://github.com/lemire/javaewah/blob/86f37ab370b74282989e40917b2786ad9fb65f94/LICENSE).
* **CRoaring.** [Offset](https://github.com/RoaringBitmap/CRoaring/blob/d50605d4cfebaaf81fe562a847e3a6cfc470f025/src/roaring.c#L2554-L2621) splits a
  displacement into a container offset and a 16-bit remainder, drops values
  outside the 32-bit universe and can produce two output containers.
  [OR](https://github.com/RoaringBitmap/CRoaring/blob/d50605d4cfebaaf81fe562a847e3a6cfc470f025/src/roaring.c#L890-L922) merges container keys. A long
  interval can span many containers even with one run per container.
  This implementation supplies an additional precedent for the operation.
  [Apache-2.0 or MIT](https://github.com/RoaringBitmap/CRoaring/blob/d50605d4cfebaaf81fe562a847e3a6cfc470f025/LICENSE).

The abstracts of [Wu, Otoo and Shoshani, 2004](https://doi.org/10.2172/841308)
and [Lemire, Kaser and Aouiche](https://doi.org/10.1016/j.datak.2009.08.006)
discuss compressed bitmap operations. The specific shift and allocation
observations above come from the code. Our literature screen used semantic
searches on WAH logical operations and compressed subset-sum shift and union.
It cannot establish exhaustive priority.

## Direct derivation

Fix the original nonnegative DP and let $K=K(S)$ use arbitrary intervals
and masks of width $w$. Divide $[0,T]$ into groups of $p$ consecutive bits
with zero padding at the high end. Use $p=w$ for the original RAM model.
A second option, $p=w-1$, describes WAH payloads. Store a mixed word as one
literal and each maximal run of zero or full words as one record.

**Size.** Count only mixed literals and full runs for a moment. Every
interval in an optimal cover gives at most two boundary fragments and one
full run. A mask meets at most two groups since $w\le p+1$. In the union,
charge each mixed word to its own fragment and each full run to an original
full run within it or, if there is none, a fragment within it. These charges
are disjoint. Thus there are at most $3K$ nonzero records. At most one
zero run occurs per gap or end, so the stream has at most $6K+1$ records.
Every DP prefix contains zero, hence $K\ge1$.

**Shift.** Write the item as $x=qp+r$, $0\le r<p$, skipping $x>T$.
Emit the initial $q$ zero words as one run if nonempty. For $r=0$ copy
the stream. Otherwise start with carry zero and read words low bits first.
For an input word $v$, emit the low $p$ bits of $v$ shifted left $r$,
OR the previous carry. The next carry is the top $r$ bits of $v$, aligned
to the low end. These are exactly the bits crossing into the next word.
For a uniform run of length $l$ execute this rule once. All remaining
$l-1$ words have the original value since the carry now agrees with the
run. The outgoing carry stays unchanged. This is the shift used in the
JavaEWAH source above. At most two records per input record plus one
initial run suffice.

**Merge, clipping and costs.** Consume the original stream and this shifted
stream together. OR their values over the shorter remaining span, decrement
both lengths, and advance any exhausted record. Every iteration consumes at
least one record. End when the original stream ends. There is no need for
the shifted final carry beyond that point. In the final span mask its last
word separately to remove padding. Coalesce uniform runs as they are emitted.
This implements $(S\cup(S+x))\cap[0,T]$ exactly. The output buffer can be
sized by the two stream bounds, or emitted twice for exact allocation.
All work and storage are $O(K)$, including initial zeros, clipping, and
allocation. For $p=w$ the M0 canonical tokens are exactly the nonzero
records up to start indices. A linear pass inserts zero gaps or drops them
and recovers start indices with a running count, even for a huge capacity.
The initial singleton needs only a literal and possibly a zero run. Thus
there is no hidden conversion cost or scan over the full universe.

### Width and count caveats

* For $p=w$, use ordinary run-length records with a tag, a payload or
  a count held in a constant number of words. The original assumptions
  cover division by $w$, shifts and endpoint arithmetic. Guard the zero
  shift case and use a full mask for an exactly filled last word. This
  construction uses no division by $w-1$ or fixed packed counter layout.
* For actual WAH fields take $w\ge4$, assume constant-time quotient
  and remainder by $w-1$, and initially restrict to $T<2^w$.
  A counter holds at most $F=2^{w-2}-1$ groups. There are at most
  $\lceil2^w/(w-1)\rceil\le2F$ groups, so each run requires at most
  two physical words. Store $T+1$ with a carry bit if needed. The FastBit
  API itself requires the bit count to fit in one word.
* For unrestricted constant-word coordinates this fixed-field conclusion
  fails. With $T=2^{2w}-1$, the reachable state $\{0,T\}$ has $K=2$,
  yet its interior zero gap needs $\Omega(2^w/w)$ WAH fills if that format
  is extended by splitting long runs. This explains the full-word record
  choice. The fixed counts of other bitmap libraries also need checking
  before asymptotic generalization.

## Tightness on reachable states

The M0 example attaining $H=3K$ omits zero. The factor is still approached
by legal inputs. Use $2w-1$ copies of 1 and $w-1$ copies of $4w+1$, with
capacity the total weight. The reachable set has $w$ disjoint length-$2w$
intervals whose starting residues modulo $w$ are $0,1,\ldots,w-1$.
No permitted token spans a gap. Consequently $K=w$. The first interval
gives one full run and each other interval gives three nonzero records.
For $p=w$, $H=3w-2$. This tightness also applies to the nonzero part of
the familiar bitmap encoding.

[Reproduction and limitations](PROGRESS.md) · [Small differential test](stream_check.py)
