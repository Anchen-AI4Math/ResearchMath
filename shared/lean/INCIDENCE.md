# Counting light columns after insertion

17 December 2026 · [Lean source](Incidence.lean) · DRAFT

This verifies the finite counting step in §5 of `GUARDS.md` at
StructuredMinPlus commit `35c9a2f23c92d54c8a44c4b4c6d3e49e222aa9f5`.

## Statement

Fix $v$ columns $C$, rows $H$, a lightness predicate $L$ and
natural-number ranks distinct within each row of $H$ on $C$. Smaller ranks are better.
A candidate $(B,x)$ has $B\subseteq C$, $|B|=b$, $x\in C\setminus B$
and $L(x)$. Some row in $H$ ranks $x$ at least as well as every light
column of $B$. With no light sampled column, any row of $H$ suffices.

For **any finite set** $P$ of distinct such pairs, `Incidence.count` proves

$$
|P| \le \binom{v}{b+1}|H|.
$$

Choose one witnessing row $r$ per pair. Send the pair to
$(B\cup\{x\},r)$. If two pairs have the same image and different
omitted columns, each omitted column lies in the other sample.
Both are light, so each must rank at least as well as the other in
the shared row. Strictness rules this out. Erasing the common omitted
column recovers the sample by freshness. This is `Incidence.recover`.

`Incidence.count` applies `Finset.card_le_card_of_injective` to this map.
The codomain is the product of the size-$(b+1)$ subsets of $C$ and $H$.
At $b=\lfloor v/2\rfloor$, `Incidence.halfSample` applies
`Nat.choose_le_middle` to give $|P|\le\binom{v}{b}|H|$. This bounds the
total over all samples. One particular sample can have more than $|H|$
candidates. For example, with one row, all four columns light and ranks
$0,1,2,3$, drawing the two worst columns leaves two candidates.

## Scope and counterexamples

In the application, $H=H_t$ and $L(x)$ means $e_x\le t$ in the original
node. The actual active rows may vary with the sample. To use the lemma
one must show every light survivor has a witness in $H_t$. This step,
the connection to [the guard checks](GUARD.md), the distribution of
samples, expected costs and the recursive algorithm remain outside this
proof. Total monotonicity is unnecessary for the counting step.

`Incidence.collision` checks two failures with one row and the pairs
$(\{0\},1)$ and $(\{1\},0)$. Both map to the same augmented set and
row, giving $2>\binom{2}{2}\cdot 1$.

* With both columns light and both ranks zero, tied minima qualify.
* With rank equal to column ID, declaring only the omitted column light
  separately for each sample makes both comparisons vacuous.

## Replay

Coordination base `fa5e25554b42454c679de4b150eb50ecc9cff96c`.
The cached main checkout at `916c9042a63d5314bacc5c42ed8c170d3aef6669`
has identical `lean-toolchain`, `lakefile.toml` and `lake-manifest.json`.
Windows x64, Lean 4.36.0 `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`,
Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`. Only
`Mathlib.Data.Finset.Powerset` and `Mathlib.Data.Finset.Prod` are imported.

From the root of the checkout with cached dependencies, pass the absolute
path to the file in the worktree or assembled snapshot.

~~~powershell
lake env lean -j1 -DwarningAsError=true "$Snapshot/shared/lean/Incidence.lean"
~~~

The worktree check exited 0 in 21.199 s including Lake startup. Git
normalized the final CRLF to LF for blob `1de409ce0a347d3e8c2cbd85dc19dcc5fcb4c3ed`.
All four `#print axioms` reports list only `propext`, `Classical.choice` and
`Quot.sound`. This standalone
check is outside the library root audit.
