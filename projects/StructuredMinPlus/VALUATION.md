# Scalar valuation encodings of min-plus convolution

17 December 2026 · model-specific deduction · priority open

[Tests](check_valuation.py) · [Previous ATG example](TENSOR.md)

The previous note starts with a congruence promise on an integer tensor.
Here a decision to **decode by exact prime valuation** forces the necessary
support and precision, even when the local encodings are arbitrary.
The main claims in Sections 1–2 need no tensor-geometry theorem.

## 1. Model and classification

Take nonempty finite sets $A,B\subset\mathbb Z$, output labels $C=A+B$,
an integer cost bound $M\ge1$ and prime $p$. Write $E_c$ for the matching
of pairs summing to $c$ and $r=\max_c |E_c|$. Every input coordinate
varies independently over $\{0,\ldots,M\}$. Choose fixed integer functions
$\alpha_a,\beta_b$ and fixed integer coefficients $Z_{abc}$. Demand, for
all inputs and every output,

$$
v_p\left(\sum_{a,b}Z_{abc}\alpha_a(x_a)\beta_b(y_b)\right)
=\min_{(a,b)\in E_c}(x_a+y_b).
$$

Here $v_p(0)=+\infty$. The decoder has no truncation, offset, side
information or extra channel. The encoding functions need not agree
between coordinates.

**Proposition.** Such a scheme exists exactly when $p>r$. Every correct
scheme satisfies

* $v_p(\alpha_a(t))=v_p(\beta_b(t))=t$ for all applicable indices and costs.
* $Z_{abc}$ is a unit modulo $p$ on $E_c$ and is divisible by $p^M$
  elsewhere. Off the matching, if neither endpoint occurs on $E_c$,
  divisibility improves to $p^{2M}$.

**Proof.** Fix $a,b,c$. Start with all costs $M$. Compare the four
outputs **before** decoding when $x_a$ and $y_b$ independently stay at
$M$ or drop to zero. Their mixed difference is
$Z_{abc}(\alpha_a(0)-\alpha_a(M))(\beta_b(0)-\beta_b(M))$.
On the matching exactly one corner is a unit and the others are multiples
of $p^M$. Every input index participates in a matching. Thus both local
differences are units and all matched coefficients are units. Off the
matching all four corners are multiples of $p^M$, or $p^{2M}$ when
neither endpoint occurs. This proves the coefficient assertions.

Keep every $x$ at $M$ and change only $y_b$ from $M$ to zero. Both
outputs are divisible by $p^M$. Cancel the unit difference in $\beta_b$.
For $c=a+b$ only $a$ can contribute a coefficient nonzero modulo $p^M$,
so $p^M$ divides $\alpha_a(M)$. Exchange the inputs for $\beta_b(M)$.
Consequently every zero-cost code is a unit.

Now put $x_a=t$, $y_b=0$ and all remaining costs at $M$, reading $c=a+b$.
All terms except $(a,b)$ are divisible by $p^M$. For $t<M$ the required
valuation $t$ therefore forces $v_p(\alpha_a(t))=t$. For $t=M$, each
other term has either two maximum-cost factors or a maximum-cost factor
and an off-matching coefficient. They are multiples of $p^{2M}$, which
forces valuation exactly $M$ for $\alpha_a(M)$. Again exchange the inputs.

For any given $c$, set the endpoints of any nonempty subset of $E_c$
to zero and everything else to $M$. The subset's matched unit
contributions must have nonzero sum modulo $p$, since a matching has no
other edge between its chosen endpoints. If there were at least $p$
units, the $p+1$ partial sums including the empty one would repeat.
The intervening nonempty subset would sum to zero. Hence $r<p$.
Conversely use the incidence tensor and encode each $t$ by $p^t$.
The minimum exponent has multiplicity between 1 and $r$, so no carry
hides that exponent. This proves existence, without claiming that every
choice of coefficients with the stated divisibilities works.

**Bit cost.** Each materialized maximum-cost code has magnitude at least
$p^M$, and a pre-decoding result on the all-$M$ input has magnitude at
least $p^{2M}$. The construction attains these scales up to an extra
factor $r$ in the output. Thus arbitrary local integer coding within
this model cannot remove the $\Omega(M\log p)$ bit cost. Storing an
exponent symbolically or using multiple moduli changes the model.

## 2. Tightness and collisions

Even with $A=B=\{0,1\}$, two witnesses make $p=2$ impossible.
For $p=3$ take the standard codes and add just $Z_{0,0,1}=-3^M$ to
the incidence tensor. The extra term can tie the true minimum only
when $x_0=y_0=0$ and $x_1=y_1=M$, in which case the leading coefficient
is $2-1=1$. Thus $p^M$ cannot always be strengthened to $p^{M+1}$.

When $|E_c|=p-1\ge2$ all zero-cost contributions on $E_c$ agree modulo
$p$. Indeed, in any ordering the $p$ partial sums must exhaust the field.
Swapping two neighbors changes at most one partial sum, so cannot change
it. Thus the neighbors agree. The same argument holds for any assignment
of splits $t_i+s_i=k<M$ on the matching, using the normalized units
$u_i(t)=\alpha_{a_i}(t)/p^t$ and $v_i(s)=\beta_{b_i}(s)/p^s$ modulo $p$.
To test subsets, set both endpoints of each unused edge to $M$.
Off-matching terms vanish after division by $p^k$.

If $M\ge2$ this implies further rigidity. For $k=M$ compare a selected
split with another edge assigned the interior split $(1,M-1)$, putting
all other chosen edges at that same interior split. No off-matching
term then has two zero-cost endpoints, so the subset argument still
works. Thus for all $k\le M$, the leading contribution
$Z_{a_i b_i c}u_i(t)v_i(k-t)$ depends only on $k$. At $k=1$ the ratio
of the common contribution to its value at 0 is a common unit $\lambda$.
Comparing splits $(t,0)$ and $(t-1,1)$ and exchanging the sides gives

$$
u_i(t)=u_i(0)\lambda^t,\qquad v_i(t)=v_i(0)\lambda^t
\quad\text{in }\mathbb F_p .
$$

The interior split matters. At $M=1$, $A=B=\{0,1\}$, $p=3$, the middle
output with codes $\alpha=(1,3)$, $\beta=(1,6)$ and coefficient matrix
$((3,1),(1,3))$ works without a common ratio. Use the ordinary matched
coefficient 1 alone on each of the outer outputs. For the middle output
a unique minimum of 0 gives a unit, and a double minimum of 0 gives 2.
A unique minimum of 1 has no interfering term of valuation 1. For two
minima of 1 the leading residues are either equal or supplemented by
one off-matching unit, preventing cancellation. All-maximum costs give
valuation 2. The finite checks include this example.

## 3. A wire bound from the forced support

Put $m=|A|$ and $n=|B|$. Suppose the complex tensor $Z$ is a sum of
blocks. Block $i$ is contained in the tensor product of three subspaces
of dimensions $a_i,b_i,c_i$. For example a restriction of a product
of three wires with dimensions $d_{12},d_{23},d_{31}$ has these three
dimensions at most $d_{12}d_{31},d_{12}d_{23},d_{23}d_{31}$, respectively.
The cost on a unit equilateral triangle is
$W_i=\log_2(d_{12}d_{23}d_{31})$.

For **any** joint law of $(X,Y)$ on $A\times B$, write $h$ for Shannon
entropy in bits. Then

$$
\sum_i 2^{2W_i/3}\ \ge\
\sum_i (a_i b_i c_i)^{1/3}\ \ge\
2^{(h(X)+h(Y)+h(X+Y))/3}.
$$

Here is a proof using only the support of the reduction of $Z$ modulo
$p$. In particular it covers nonzero weights on the matching, and
requires no reduction of the individual complex wire maps.

**Vanishing subspaces survive reduction.** Suppose an integer trilinear
form vanishes on a product of three complex subspaces of specified
dimensions. Choose basis matrices with identity pivot minors. The
vanishing equations and the specified minors are polynomial equations
over the rationals. By the weak Nullstellensatz they have a solution
over the algebraic numbers, hence over a number field. Choose a prime
above $p$ and use its discrete valuation. For each basis matrix choose
a full-sized minor of minimum valuation among the nonzero ones and
change basis to make it the identity. Cramer's rule gives integral
entries at this prime and the identity minor ensures full rank after
reduction. Vanishing is preserved by the change and the reduction.
A zero-dimensional factor is immediate. This is the standard
specialization argument for Grassmannians.

**Uniform marginals.** Suppose a restricted integer tensor on coordinate
sets of sizes $l_1,l_2,l_3$ reduces modulo $p$ to a tensor supported on
$a+b=c$, with nonzero weights on a set of triples carrying a probability
law with uniform marginals. Labels may be tuples, with lexicographic
order. Partition the complex blocks into three groups, charging each to
one factor. In the dual of that factor take the common annihilator of
the charged spaces. The tensor vanishes on the product of the three
annihilators. Each codimension is at most the sum of the charged dimensions.

Reduce these vanishing spaces as above and take echelon bases. For the
first two factors use the least nonzero label of each vector as pivot,
and for the third use the greatest. No supported edge can have all
three labels in the corresponding pivot sets. Evaluating on its three
basis vectors would have exactly one surviving term, since increasing
either input label strictly increases the sum and the output label can
only decrease. This contradicts vanishing. Thus every sampled edge
misses a pivot on some axis. The union bound and uniform marginals
force the sum of the three codimensions divided by their respective
$l_j$ to be at least one. Assign each block to the cheapest axis. Then

$$
1\le\sum_i \min\{a_i/l_1,b_i/l_2,c_i/l_3\}
\le\sum_i(a_i b_i c_i/(l_1l_2l_3))^{1/3}.
$$

**General marginals.** Start with rational probabilities and take
$k$ a multiple of their common denominator. In $Z^{\otimes k}$ keep
only words of the three marginal types. Permuting one joint sample of
the prescribed counts uniformly gives exactly uniform marginals on
the three type classes and uses only supported edges. The logarithms
of their sizes are $k$ times the respective entropies up to $O(\log k)$
for fixed supports, by the multinomial formula. The block decomposition
tensors as well. Its sum of dimension geometric means is bounded by
$(\sum_i(a_i b_i c_i)^{1/3})^k$ after restriction. Apply the preceding
inequality, take $k$th roots and pass to the limit. Continuity handles
all laws. This proves the wire bound.

For independent uniform $X,Y$, conditional entropy gives
$h(X+Y)\ge\max(\log_2 m,\log_2 n)$. If all $mn$ sums are distinct, the
lower bound becomes $(mn)^{2/3}$. The proof applies
to sums of blocks and arbitrary sum collisions.

## What to pursue

The wire argument is closely related to Strassen's support functionals,
tight supports and weighted slice rank. Compare
[Christandl, Vrana and Zuiddam](https://doi.org/10.1145/3188745.3188766),
[Christandl, Lysikov and Zuiddam](https://doi.org/10.1016/j.matpur.2023.02.006)
and [Sakabe et al.](https://doi.org/10.48550/arXiv.2601.21553).
The [ATG derivation](TENSOR.md) motivated the question. Its particular
wire inequality already follows by this route, so we do not count it as
an independent use of the two-error theorem. Priority for the exact
valuation model and the modular-lift argument is unconfirmed.

The explicit scalar-code precision requirement is the most directly
relevant obstruction for our algorithm search. This certificate says
nothing about comparisons, arbitrary encodings with several channels,
or the number of operations needed by the [matrix search](MASKED.md).
It is no substitute for a general MinConv lower bound.
