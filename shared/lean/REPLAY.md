# Why a replay cannot touch a later dormant bucket

17 December 2026 · [Local Lean check](Replay.lean) · [Fourth-round proof, §1](https://github.com/Anchen-AI4Math/ResearchMath/blob/547fd064d29867c4a23e11007a1f5a517b3552f4/projects/StructuredMinPlus/QUOTAS.md) · [Implementation reviewed](https://github.com/Anchen-AI4Math/ResearchMath/blob/547fd064d29867c4a23e11007a1f5a517b3552f4/projects/StructuredMinPlus/quotas.py)

## Count the empty slots

Number buckets from zero. Just after a pop at $d$, let $F$ be the total
number of free slots in buckets $0$ through $d$, excluding challenger
lists. Let $W$ count this batch's work, including newly queued nested
replays but excluding the rest of the input stream. Initially $W=q_d$
and the popped bucket alone has $q_d$ free slots.

While $0<W\le F$, some bucket through $d$ has room. Every insert or
comparison touches at most the first bucket with room, since all active
levels are full. Thus the next event cannot reach $d+1$. The following
changes preserve $W\le F$.

| Event | Change in $F$ | Change in $W$ |
| --- | ---: | ---: |
| Append to a bucket | $-1$ | $-1$ |
| Wait for more challengers or discard | $0$ | $-1$ |
| Pop level $h$ and requeue its challengers | $q_h$ | $q_h-1$ |

This proves confinement by induction over *events*, without assuming a
bound on the effect of an entire nested call. The argument needs no order
on the positive quotas. Nonincrease is used separately for the safety of
permanent deletions. Each pop requeues as many columns as it permanently
deletes, so at most $n$ replay arrivals supplement the $n$ original ones.

## Column order on paper

Induct chronologically on arrivals, treating each replay as a batch in
front of the interrupted stream. A fresh column follows all stored
positions. For a batch created at level $d$, only the prefix through $d$
matters by confinement. Its buckets and pending lists, after clearing
the popping list, all precede the first replay column. Indeed lower
active levels were frozen while $d$ was active, and each challenger
arrived after the stored prefix including all earlier challengers there.
Thus the batch itself is strictly increasing in arrival order.

Before each next sibling, only earlier siblings and columns already in
that prefix could have entered it. Nested pops only redistribute or
remove such columns and finish before the next sibling. The same reasoning
applies to their own smaller prefixes. This maintains the arrival invariant
without comparing an older replay column to a later dormant column. The
explicit stream pushes a reversed batch onto its tail, so popping the
tail realizes precisely this order. No issue found in the previous proof.

## Verification boundary

`Run` records gaps, queue counts and the highest bucket touched at each
event. It permits arbitrary comparison outcomes and can stop at any
finite prefix. `protectedPrefix` proves the prefix bound and monotone
slack $F-W$. `replay` derives the needed initial budget from a pop. The
three examples exercise a nested pop, a two-item crossing with one free
slot in the protected prefix, and rejection of that crossing under a
one-item replay budget. The mapping from Python, identities, column order,
termination, deletion correctness and running time remain paper arguments.

From the coordination root at plan 581cc0a, Windows x64, Lean 4.36.0,
run `lean -j1 -DwarningAsError=true shared/lean/Replay.lean`. Exit 0,
1.557 s. All four printed dependencies lie within propext, Classical.choice
and Quot.sound. The first attempt used deprecated conditional lemmas and
left an existential endpoint unresolved. Explicit constructor chains and
current lemma names fixed both. Mathlib fc4f59e5 was checked for existing
stack machinery. Only Init is imported. This stand-alone check is outside
the library root audit.
