# Two boundary comparisons for a column outside the sample

17 December 2026 · [Standalone Lean proof](Guard.lean) · DRAFT

## Statement

Reindex the active rows in their given order as $0,\ldots,m-1$ and use
original column order. Each row of a complete matrix has distinct integer
ranks obtained after breaking ties. Smaller ranks are better. Assume that
for $i\le j$ and $c<d$, a win of $d$ over $c$ at $i$ persists at $j$.
The set of eligible sample columns is fixed during the test. Every
active row $r$ has a sample minimum $w(r)$. For empty samples on nonempty
rows no such minimum exists, so keep all untested columns for later work.

Take a column $x$ outside the sample. The winner positions are
nondecreasing. There is a cut $0\le b\le m$ with $w(r)<x$ exactly
when $r<b$. Compare $x$ with $w(b-1)$ in row $b-1$ if $b>0$, and with
$w(b)$ in row $b$ if $b<m$. A check passes when the winner beats $x$.

Both available checks pass **if and only if** $x$ never becomes
a minimum on insertion. Moreover, suppose the checks pass and a row
reports $x$ because its rank is at most that row's cutoff. Then

* for $r<b$, row $r$ also reports column $w(b-1)$,
* for $r\ge b$, row $r$ also reports column $w(b)$.

The guards refer to the boundary winners, even when the current row
has a different winner. Inspect their report lists on the specified
sides and test $x$ against the actual row cutoff. This avoids duplicate
emission when a row reports both guards. Using one-based ranks allows
cutoff zero for an empty prefix.

## Proof and rejection tests

* `monotone` derives winner monotonicity from the strict ordering and
  the persistence rule. `splitExists` uses induction on the number of
  rows to identify the initial segment of winners below $x$.
* `cover` uses contraposition above the left boundary and direct
  persistence below the right boundary. It returns a sample column
  beating $x$ in the row under consideration, together with the
  threshold implication. A missing side has no rows to check.
* `checksIff` compares the current minimum with this guard. The converse
  specializes an all-row win to the boundary rows.
* `needBoth` verifies two rank tables with sample columns 0 and 2,
  test column 1 and cut 1. Each row is shown in column order.

| Missed check | Row 0 | Row 1 | Where column 1 wins |
| --- | --- | --- | --- |
| Right | (0,1,2) | (2,0,1) | Row 1 |
| Left | (1,0,2) | (2,1,0) | Row 0 |

Each table satisfies strict total monotonicity and has sample winners
0 then 2. The unomitted comparison passes in each case. These examples
also show why checking only one row at a change in winner can lose an
answer.

## Replay and limits

Based on coordination commit `4e93719068083a2c634d33981e1d42b6682b09b5`.
Inspected Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` for matrix
search and monotone maps. Only `Init` was needed. Windows x64, Lean 4.36.0
`611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`. Run from the checkout root.

~~~sh
lean -j1 -DwarningAsError=true shared/lean/Guard.lean
~~~

Exit 0 in 5.423 seconds. The axiom reports contain `propext` and
`Quot.sound` for `monotone`, only `propext` for `needBoth`, and
`propext`, `Classical.choice`, `Quot.sound` for the other three.
This verifies one fixed batch of guards. Sample generation, construction
of the winners, changing active rows across rounds, peeling, running
time and probability bounds remain outside the lemma and the root audit.
