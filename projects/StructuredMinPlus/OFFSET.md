# Output offsets and saturation in the scalar model

17 December 2026 · supplementary paper argument · [base model](VALUATION.md) · [finite checks](check_offset.py)

Allow a fixed integer offset $d_c$ for each output. Allow the readout to
saturate at any positive integer $T\ge M$. With the same finite supports,
independent integer costs $0,\ldots,M$, $M\ge1$, and a prime $p$, require

$$
\min\{T,v_p(\sum_{a,b}Z_{abc}\alpha_a(x_a)\beta_b(y_b))-d_c\}
=\min\{T,\min_{a+b=c}(x_a+y_b)\}.
$$

Use $v_p(0)=+\infty$. An uncapped readout also works in the argument.
At zero minimum the raw valuation must be $d_c$, so all feasible offsets
are nonnegative. With any prescribed nonnegative offsets a scheme exists
**if and only if** $p>r$, with $r$ the largest output matching. Put
$u_a=v_p(\alpha_a(0)-\alpha_a(M))$ and define $w_b$ analogously.
For each $t<M$ all exact schemes satisfy

$$
v_p(\alpha_a(t))=u_a+t,\qquad v_p(\beta_b(t))=w_b+t.
$$

At $M$ the equalities hold when $T>M$, including the uncapped case.
At $T=M$ they become lower bounds and zero maximum-cost codes are
possible. These statements concern the single-channel scalar model.

## Proof

Use the mixed difference on costs 0 and $M$ from the base note. On a
matched pair exactly one corner has valuation $d_c$, while all other
corners have valuation at least $d_c+M$. Off the matching all four
corners have at least that valuation. Every endpoint occurs in a
matching. Hence $u_a,w_b$ are finite nonnegative integers. The
normalized coefficients

$$
D_{abc}=p^{u_a+w_b-d_c}Z_{abc}
$$

are integers, units on the matching and multiples of $p^M$ off it.
Initially the normalized codes $A_a(t)=p^{-u_a}\alpha_a(t)$ and
$B_b(t)=p^{-w_b}\beta_b(t)$ are only rationals. Their endpoint
differences are units. The normalized output is the original one divided
by $p^{d_c}$.

To justify integrality at maximum cost, fix any $b$. With all $x$ at
$M$, change just $y_b$ between $M$ and zero. Both normalized outputs have
valuation at least $M$. Divide their difference by the unit difference
of $B_b$ to infer
$v_p(\sum_a D_{abc}A_a(M))\ge M$ for every $c$.
If the smallest valuation $s$ among the $A_a(M)$ were below $M$, take
an attaining index $a_0$ and $c=a_0+b$. Only its term has valuation $s$.
All other terms have at least $s+M$. This contradicts the inequality.
Exchanging the inputs proves the claim for $B$. The zero-cost codes
are therefore units.

For $c=a+b$, put just $x_a=t$ and $y_b=0$, with the rest at maximum
cost. Away from the chosen pair a term either has two maximum-cost
factors, or one such factor and an off-matching coefficient. For $t<M$
the latter kind involving $A_a(t)$ might not yet be integral. Write
the normalized output as $U A_a(t)+V$, where $U$ is a unit (matched
unit plus terms of valuation at least $2M$) and $v_p(V)\ge2M$.
The required valuation $t$ forces $v_p(A_a(t))=t$. The same argument
works at $t=M$ when $T>M$. Exchanging inputs completes the code bounds.

Finally every nonempty subset of matching edges can be made exactly the
zero-cost witnesses. Its normalized contributions must sum to a unit.
The partial-sum collision proof of [the original classification](VALUATION.md)
forces $p>r$. Conversely multiply the incidence coefficients by $p^{d_c}$
and use $p^t$ for both codes.

**Boundary.** At $T=M$ replace only the maximum-cost code in that
construction by zero. Contributions containing it never affect a
minimum below $M$. If the true minimum is at least $M$ every remaining
term is still divisible by the required power, including the case of
no terms. For $M\ge2$ materializing cost $M-1$ still requires at least
$(M-1)\log_2 p$ bits of magnitude. More generally the classification
above does not guarantee a bit lower bound at $M$ itself under this cap.

The tests enumerate coefficient residues for one two-edge matching,
standard codes, offset 1 and $T=2$, and check the cap example on a
singleton support. They do not exhaust arbitrary encoders. No ATG
necessity, priority or unrestricted RAM lower bound is claimed.
