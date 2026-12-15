# A one-edit counterexample to closure under convolution

**Proposition.** For every integer $h\ge 1$ there are two arrays of length
$8h+1$ at total convex edit distance one whose min-plus convolution has
convex edit distance at least $h$. Distance counts changed positions at the
original indices, allowing arbitrary finite replacement values.

On $0\le i,j\le 8h$ set

$$
A_i = \begin{cases} -2h & i=4h, \\ 0 & \text{otherwise}, \end{cases}
\qquad B_j=|j-4h|.
$$

$B$ is convex. Replacing the dent in $A$ by zero makes it convex, and the
three entries ending at $4h$ rule out distance zero.

For every $4h\le t\le12h$, the pair $(4h,t-4h)$ costs $|t-8h|-2h$.
Every other pair costs at least zero. When the dent cost is nonnegative,
$(t-4h,4h)$ is a different valid pair with cost zero. Hence on this range

$$
C_t = \min(0, |t-8h|-2h).
$$

For each $r=0,\ldots,h-1$ consider the three positions
$4h+r,5h+r,7h+r$. Their values are $0,0,-h-r$. The first secant slope
is zero and the second is negative. A convex completion must change at
least one value in each triple. These $h$ triples are disjoint, proving
the claim. There are $16h+1$ output positions.

## A capacity interpretation

This also happens in an actual two-group multiple-choice knapsack merge.
In each group take exactly one alternative, with the zero alternative
standing for omission. Use every integer weight from $0$ through $8h$.
For $M=2h+1$ choose profits

$$
P_i=Mi-A_i,\qquad Q_j=Mj+4h-B_j.
$$

Both start at zero and strictly increase, since the largest positive
increment of either cost array is at most $2h$. The optimal total profit
under capacity $t\le16h$ uses exactly $t$ weight. If a feasible pair has
slack, at least one of its weights can be raised by one. Thus its optimal
value is $Mt+4h-C_t$. Adding or subtracting an affine sequence preserves
all secant slope comparisons, hence also convex edit distance. The two
negated input profit profiles are at total distance one, and the negated
merged profile is at distance at least $h$.

This defeats a bound on the output edit count in terms of input edit
counts alone. The example has few affine pieces, so a different representation
can still be efficient. It does not preclude a global amortized argument,
a bound for a narrower family, or a faster knapsack algorithm. It makes no
claim about ordinary independent 0–1 items.

[Executable check](composition.py) compares the formula, the disjoint
triples, the prototype and a separate capacity DP. The proof applies to
every $h$, independently of these finite tests.
