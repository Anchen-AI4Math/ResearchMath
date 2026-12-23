# Selecting into a write-only stream

The algorithms in [stream_select.py](stream_select.py) have the same
output-sensitive expected time as [the materialized selectors](FIXED_TAPE.md),
and use $O(m+n)$ words **including all temporary answers**. The output
stream itself cannot be read or overwritten. The input is fixed, with
globally distinct comparable cell keys for the global problem. The
field and word conventions are those of the manuscript.

## Row prefixes

Ignore zero requests, then batch consecutive positive requests, closing
a batch as soon as its total reaches $n$. Each batch asks for fewer
than $2n$ pairs, except that the last batch can also be short.
Use the materialized quota selector, emit the result and release the
batch. The partition is deterministic, so the same tape of $24(w+5)$
fair bits serves every batch by linearity of expectation. Their number
is at most $1+Q/n$. This proves $O(m+n+Q)$ expected time, with no
change in the probability calculation for an individual batch.

## Global ranks in a candidate set

Prune to $u=\min(m,k)$ rows, $k>0$, and put $S=u+n$. First use the
column-offset pivot from FIXED_TAPE.md. For $un\le128k$ use the entire
retained rectangle instead. The initial candidate set is a global
prefix. Its size $L_0$ has mean $O(k)$ and lies in $[k,128k]$ except
with probability at most $5/16$. Check that condition and reject a
failed trial. An oversized set can be detected by early termination.
Replay the original candidate set as needed by a direct scan in the
rectangle case, or by [streaming reporting](STREAMING.md) with one
common independent cubic. Every replay has exactly the same input.

Maintain a closed key interval within this original set. Keep its
size $L$ and the desired one-based rank $r$ within it. Initially the
interval is unbounded, $L=L_0$, $r=k$. For $L\le64S$, collect its keys
by a replay and find the desired key by linear selection. Otherwise
perform one refinement, with **at most two refinements per attempt**.

### Refinement

Use fresh uniform $a,b,c\in\mathbb F_p$ for the ideal single-attempt
analysis. For retained row index $i$ and column $j$ sample cells of
the current interval satisfying
$$
 (a(i\bmod p)+bj+c)\bmod p < h,\qquad
 h=\lceil 64Sp/L\rceil,\qquad\theta=h/p.
$$
Both indices are zero based. Since $L>64S$, $h\le p$. The sample
need not include a common pivot in every row or every column.
Use at most $128S$ sample slots, rejecting if another is needed.
Set $W=\lceil u/n\rceil$ and $d=\lceil80\sqrt{WS}\rceil$.
By two linear selections take the keys of sample ranks
$$
 l=\lfloor\theta r\rfloor-d,\qquad
 v=\lceil\theta r\rceil+d .
$$
Inherit the old lower bound for $l\le0$ and the old upper bound if
$v$ exceeds the sample size. Reject if $l$ exceeds the sample size.
Use these new inclusive bounds and count by replay. Reject unless the
global target remains inside and the new size $L'$ satisfies
$n(L')^2\le36L^2$. One can count all original candidates strictly below
the new lower bound and subtract from $k$ to update the local rank.
No cell is sent to the final output during such a trial.

### Why two refinements suffice

Fix the current interval before drawing these three coefficients.
Write $X(t)$ for the sample count among its first $t$ ranks. Distinct
pairs $(i\bmod p,j)$ have pairwise independent affine values. Equal
pairs may occur up to $\lceil u/p\rceil\le W$ times, so
$$
 \mathbb E X(t)=\theta t,\qquad
 \operatorname{Var}X(t)\le W\theta t\le65WS .
$$
Indeed $L/p\le S$. Chebyshev gives probability at most $65/6400$
of a deviation of at least $d$ for any one $t$. Take
$\Delta=\lceil(2d+1)/\theta\rceil$. Require deviations strictly
below $d$ at $L,r,\max(0,r-\Delta),\min(L,r+\Delta)$.
With probability at least $1-260/6400$ these four tests hold.

Since $L>64S$ implies $n>64$ and $W\le S/n$, we have
$65S+d<128S$. Also $l\le X(r)<v$, so both sample endpoints bracket
the target, allowing inherited bounds. If $r-\Delta\ge1$, then
$X(r-\Delta)<l$, putting the low endpoint strictly above that rank.
If $r+\Delta\le L$, then $X(r+\Delta)\ge v$, putting the high
endpoint at most that far to the right. Thus
$$
 L'\le2\Delta+1\le(4d+2)L/(64S)+3\le6L/\sqrt n .
$$
The last step uses $d\le80S/\sqrt n+1$, $S\ge\sqrt n$ and $L>64S$.
After two accepted steps the length is at most $36L_0/n\le36S$,
even for arbitrarily tall inputs. The failure probability of one
ideal trial is bounded by $5/16+520/6400<1/2$.

### Work, tape and fallback

The ten trial coordinates (four for the pivot and six for refinements)
determine success without the reporting seed, since the exact counts
and order statistics are independent of the order of enumeration.
Conditional on the coordinates, a constant number of full replays
dominates all partial runs. Their expected work over one independent
reporting cubic is $O(S+L_0)$, including the work before rejection.
The initial pivot costs $O(S)$, so a trial has mean $O(S+k)$.
The arithmetic tests use integer operations. The square root for the
margin can be computed by binary search within the linear budget.

Use ten quartics for the $n$ trials as in FIXED_TAPE.md and the common
reporting cubic. Earlier successes remain four-wise independent
conditional on all current coordinates and the reporting cubic.
The same $O(t^{-2})$ bound pays for trial $t$ after $t$ failures.
On complete exhaustion, scan the rectangle repeatedly to select the
next $\min(S,\text{remaining rank})$ keys strictly beyond the previous
cutoff, retaining a buffer of at most $2S$ keys. At most $n$ passes
of $O(un)$ cost $O(n^2S)$, paid for by failure probability $O(n^{-2})$.
All routes yield the same exact key of rank $k$. A final report up
to that key always has a **fixed input independent of all coins**.
It streams the exact answer in expected $O(S+k)$ time. Row pruning
costs $O(m+n)$ once.

There are 54 field elements. With $w+6$ fair bits per residue the
density ratio of the entire tape is at most $(65/64)^{54}<3$.
Consequently $54(w+6)$ bits suffice in the worst case. This includes
all retries, replays and the final report. The theorem concerns
total expected time, with no bound on delay between consecutive writes.
