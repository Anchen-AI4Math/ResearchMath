# Local proof and band pilot · L1

[Boundary.lean](Boundary.lean) checks four local facts. No global algorithm,
Python code, C++ implementation or asymptotic result has a Lean certificate.

## Boundary algebra

Let west and north costs relative to the northwest cell be v and h, each
in {-1,0,1}. The new cell offset t is min(v+1,h+1,1-match). Its horizontal
and vertical differences are t-v and t-h. These stay in {-1,0,1} since
0 ≤ t ≤ 1 and t = 0 if either input is negative. Encode each difference
as a pair of positive and negative indicators.

Write P and M for the old vertical masks and E for match bits. Within a
limb, let S = (E & P) + P + c modulo the limb width, with carry-in c equal
to the negative incoming horizontal indicator. Write Xh = (S xor P) | E.

* `xh_bit` identifies each Xh bit with match OR incoming bit carry.
* `carry_eq_mh` proves the outgoing bit carry equals the same bit of P & Xh.
  This recovers arithmetic carry from the negative horizontal mask.
* `inject_xh` replaces c by zero while setting the low bit of E if c is
  true, with identical Xh for arbitrary limb width. This directly compares
  two boundary conventions. Xv = E | M must use the original E.
* `cell` checks the four differential output bits against t-v and t-h.
  The incoming negative horizontal indicator plays the role of carry.
  The incoming positive indicator still enters the vertical update.

## Scan argument on paper

At column j, pattern row i has diagonal d=i-j. Any path of cost ≤ k
visiting this cell needs at least |d| edits before it and |m-n-d| after
it. Reject |m-n| > k immediately. Otherwise the necessary interval is
ceil((m-n-k)/2) ≤ d ≤ floor((m-n+k)/2). Intersect its rows with [1,m]
and round outwards to whole limbs, shortening the last at m. Empty inputs
are direct. The unbounded version processes every limb.

The first and last processed rows move monotonically. Extend the previous
column downwards over newly required rows by +1 per row. At the current
column's top predecessor use west+1. Initially column zero stores i,
and row zero correctly grows by one. For j > 1 the first row minus one
lies between the previous first row minus one and previous bottom,
since the unrounded endpoints advance by at most one. Thus the needed
west offsets are available. New limbs have untouched +1 vertical masks.
Add the newly entered row count to the old bottom score and apply the
last horizontal difference at the last valid bit to recover the new bottom.

Every artificial extension is a legal path. All extended cells other
than the exact initial boundaries lie outside the necessary interval.
Consequently computed scores are path costs, and a path of cost ≤ k
cannot lose a needed predecessor. Induction along any such optimal path
gives the exact terminal value. Reject larger terminal costs. This does
not guarantee exact scores at all intermediate cells. At fixed alphabet
size the masks cost O(m) preprocessing and O(ceil(m/w)) words. The scan
uses O(n min(ceil(m/w), 1+ceil((k+1)/w))) word operations because the
interval contains at most k+1 rows before rounding. Assume counters and
indices fit and word arithmetic is constant time. Python uses unbounded
integers for the sum and explicit masks to simulate wrapping.

## Reproducible evidence

[The pilot](pilot.py) matched a scalar recurrence on 19,845 full and
119,070 threshold calls over all ordered binary strings of lengths 0–5,
widths 1,2,3,4,8 and thresholds 0–5. Another 1,512 calls covered widths
8,16,32,64 around one, two and three limbs including partial words.
Five parameter errors were rejected and [five mutants](FAILED.md) detected.

For length 1024 and width 64, replacing the first k symbols by an absent
symbol costs exactly k. One edit can introduce at most one such symbol.

| Supplied k | Full limb updates | Banded limb updates |
| ---: | ---: | ---: |
| 0 | 16384 | 1024 |
| 8 | 16384 | 1144 |
| 64 | 16384 | 1984 |
| 256 | 16384 | 4736 |
| 1024 | 16384 | 12800 |

Counts exclude threshold discovery and preprocessing. They measure work
against the same full scan. They give no evidence of a win over Edlib.
