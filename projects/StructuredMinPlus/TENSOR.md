# What arithmetic tensor geometry says about convolution

**17 December.** [A follow-up on prime valuation decoding](VALUATION.md)
derives the required support in a restricted scalar model. Its direct
support argument also gives the wire inequality here without invoking
the ATG two-error theorem.

16 December 2026 · A derived example, with no priority claim.
[Finite tests](check_tensor.py) · [Min-plus algorithm](PRODUCT.md)

## Source and model

We use [OpenAI, *Arithmetic tensor geometry*, Theorem 1.1, pp. 2–3](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L234-L286)
in the 11 December edition. See the [release history](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/history.md)
and [formalization scope](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/lean/docs/382.md#L24).
The general tensor bound is outside that Comparator statement. We use the
paper theorem as an input. We have not independently certified its proof.

Place the two input legs and output leg at the vertices of a unit
equilateral triangle. Write $\Delta=3/2$ for the half-perimeter. All logs
are binary. A wire between two vertices is a shared index of dimension
$d$ and cost $\log d$. For a product of wires their costs add. A restriction
acts by a separate complex linear map at each vertex.

For a tensor $V$ on the three vertices let $\mathcal P(V)$ be the supremum
over the paper's compatible planar functionals $H=\Delta\log\varphi$.
Each $\varphi$ is monotone under restriction, multiplicative on products,
and additive on direct sums with disjoint blocks at every vertex.
On a wire product $H$ equals the total wire cost. On the three-leg diagonal
$D_m$ it equals $\Delta\log m$. We need a special case of Theorem 1.1.
If an integer tensor $U$ is congruent to $D_m$ modulo two, then

$$
\mathcal P(U)\ \ge\ \Delta\log m-\Delta\log 3.
$$

Indeed, in the theorem take $Y=D_m$, $Z=U$, $G=D_m-U$, $L=0$, $b=0$, $q=1$.
The two relative error parameters vanish. The constant disappears below
by taking powers. The paper also gives a [sharper modular statement](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L2030-L2064).

## Application to arbitrary integer supports

Let $A,B$ be finite nonempty sets of integers and $n=\min(|A|,|B|)$.
For **ordinary coefficient convolution** the incidence tensor is

$$
T_{a,b,c}=\mathbf 1_{a+b=c},\qquad (a,b,c)\in A\times B\times(A+B).
$$

Let $Z$ be any integer tensor of this shape congruent to $T$ modulo two.
Suppose $Z$ is a sum of $s$ restrictions of wire products, of respective
costs $W_1,\ldots,W_s$. The individual maps and summands may be complex.
Then the cited theorem implies

$$
\mathcal P(Z)\ge \tfrac32\log n,\qquad
\sum_{\ell=1}^s 2^{2W_\ell/3}\ge n.
$$

In particular some summand costs at least $\tfrac32\log(n/s)$.
This last inequality is informative when $s<n$.

**Proof.** Choose $n$ elements of each input support and enumerate each
list in increasing order as $a_i,b_i$. Fix $n$ and take the $r$th tensor
power. Group words of length $r$ over $n$ symbols by the number of
occurrences of each symbol. The largest class $S$ has

$$
|S|\ge n^r/(r+1)^n .
$$

Select input rows indexed by the tuples $a_x=(a_{x_t})_t$ and
$b_y=(b_{y_t})_t$ for $x,y\in S$. Select output coordinates
$a_z+b_z$ for $z\in S$. These output labels are distinct because
$i\mapsto a_i+b_i$ is strictly increasing.

If $a_x+b_y=a_z+b_z$, squaring Euclidean norms and cancelling the two
fixed marginal sums of squares gives
$\langle a_x,b_y\rangle=\langle a_z,b_z\rangle$. The right side is
the maximum for these two multisets by rearrangement. An inverted pair
of distinct ranks would strictly increase the left side under a swap.
Since both rank histograms agree, equality forces identical ranks at
each position. Equivalently, sort the positions by $x_t$, breaking ties
by $y_t$. Then $y_t$ must also be sorted and the lists coincide. Thus
$x=y=z$. Here labels use integer addition even when tensor entries
are compared modulo two.

Consequently the selected subtensor of $T^{\otimes r}$ is exactly
$D_{|S|}$. The same coordinate restriction on $Z^{\otimes r}$ is congruent
to that diagonal modulo two. Monotonicity and the modular estimate give

$$
r\mathcal P(Z)=\mathcal P(Z^{\otimes r})
\ge\Delta(r\log n-n\log(r+1)-\log 3).
$$

Divide by $r$ and let $r$ tend to infinity. For each fixed functional,
a sum is a restriction of a direct sum by adding the disjoint blocks
locally at the three legs. Therefore
$\varphi(Z)\le\sum_\ell 2^{W_\ell/\Delta}$.
Taking the supremum after this inequality proves the claim.

For consecutive equal supports one can take the largest layer of equal
squared norm instead. There are at most $1+r(n-1)^2$ layers on
$\{0,\ldots,n-1\}^r$. With output coordinates $2z$, equality $x+y=2z$
within a layer implies $x=y=z$ by strict convexity.

## Boundaries of the application

* For exact ordinary polynomial multiplication over the complex numbers,
  interpolation on $n$ distinct points already yields a diagonal for
  consecutive supports. The modular argument treats integer lifts even
  when the separate complex maps have no reduction modulo two. The type
  argument is a standard asymptotic subrank technique. We have no
  independent evidence of novelty for this corollary.
* A wire cost counts shared labels. No simulation converts a unit of that
  cost into a comparable number of RAM steps here. Matrix multiplication
  over a field and the distance product over $(\min,+)$ have different
  operations. [The upper bound](PRODUCT.md) uses order and comparisons.
* In subset sum, two witnesses can cancel modulo two. Two distinct
  weight-one items make 1 reachable, but its coefficient in
  $(1+x)^2$ is 2. In min-plus convolution, for nonnegative integer
  costs one may instead encode a cost $v$ as $D^v$, for a power of two
  $D>n$. Each output has at most $n$ pairs, so the least nonzero
  base-$D$ digit position of the ordinary product gives the minimum.
  Already two zero-cost pairs generate a carry for $D=2$. With
  $D=2^{\lceil\log_2(n+1)\rceil}$ and costs through $M$, the encoding
  can take $\Theta(1+M\log(n+1))$ bits per input. Treating those as
  single machine words loses the polynomially bounded input model.

The practical question is whether any useful restricted algorithm has
a provable cost-preserving translation to this tensor model. Until such
a translation exists this is a separate observation. It gives no
MinConv hardness assumption or end-to-end subset-sum speedup.
