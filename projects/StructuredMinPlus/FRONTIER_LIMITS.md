# A separation, an incorrect scan order and a tight example

[Theorem and notation](FRONTIER.md) · [Tests](check_frontier.py)

## Repeated staircases need two layers

For integer $a\ge2$ take the list with $2^{a-j}$ copies of $2^j$
for $j=a,a-1,\ldots,0$ in this order. Append one separator of size
$2^{a+1}$. Repeat this whole pattern $a$ times. Then
$m=a2^{a+1}$ and take $n=Q=a(a+3)2^a$.
Each falling staircase alone has a right chain as its maximum Cartesian
tree. The separators form another right chain, each with one such left
subtree. Consequently the full tree has order two. The algorithm takes
$O(n)$ time, even as the number of rises and distinct powers diverges.

The previous implementation's two monotone envelopes both pay at least
$2^{a+1}$ per row on all complete interior repetitions, while the full-width
dyadic groups pay $n$ for each of $a+2$ powers. The minimum of those
three **estimated charges** is $\Theta(na)$, or $\Theta(n\log n)$.
This is a separation between two accounting schemes. It gives no
lower bound on other algorithms for the family.

## Why descending priority matters

Use zero-based columns $0,\ldots,64$ and demands $(1,16,8,16,1)$.
Specify rows by column order from best to worst. Use the position in
that order as the numerical matrix value. Write $[a,b]$ for the
ascending list of columns from $a$ to $b$ inclusive. Concatenate lists
in each display line.

~~~text
Rows 0,1   [33,36] [0,27] 32 [28,31] [37,64]
Row  2     [33,36] 32 [0,31] [37,64]
Rows 3,4   [33,64] 32 [0,31]
~~~

Only new inversions are introduced, so this matrix is totally monotone.
The first layer handles rows 1, 3 and 4. The next jobs are rows 0
and 2. For row 0 the right boundary's best four have second column
number 34. Column 32 lies inside the interval and outside that set.
Processing this small job first would remove it. For row 2 the two
boundary lists have size 32 and both omit 32. The two cuts straddle
32. In this row column 32 is fifth, so even the true request of eight
requires it. Descending priority processes row 2 first.

## The layer cost can persist on a Monge matrix

Let $h\ge2$, $m=2^h-1$ and use one-based row indices $i=1,\ldots,m$.
Let $q_i$ be the largest power of two dividing $i$. The Cartesian
tree is perfect with $S=L=h$. Each depth contributes exactly $2^{h-1}$
to $Q=h2^{h-1}$. Set

$$
D=8h,\qquad E=2^{h+1},\qquad n=2E+(m+1)D,\qquad
a_i=E+iD,\qquad M_{ij}=|j-a_i|\quad(0\le j<n).
$$

This is Monge by the uncrossing inequality for distances on a line.
Here $n=\Theta(Q)$. For each job of maximum power $p$, put $t=2p$.
Each present boundary at row $i$ selects $[a_i-t,a_i+t-1]$, since
ties favor earlier columns. Its cut is $a_i-1$, independent of $t$.
Thus different jobs have disjoint open intervals in a layer. In
particular each contains the entire window $|j-a_i|<D/4$ of every
row $i$ inside that job. The windows are disjoint and have
$\Theta(D)$ columns each.

Consider only leaves. A leaf participates in one layer plus the number
of times its path follows an off-path child. Each internal node has
equally many leaves on both sides, so exactly half the leaves below
it follow that child regardless of the tie choice. The average number
of participating layers per leaf is $1+(h-1)/2$. Hence the windows
alone contribute $\Omega(2^{h-1}Dh)=\Omega(nh)$ visits counted with
multiplicity, before subtracting boundary exceptions. Across all jobs,
the unions of the boundary sets have total size at most $8Q$. Thus even
the unmarked, individually assigned columns cost $\Omega(nh)$ in this
explicit reconstruction. It matches the upper bound for this strategy.

The independent check in the coordinator's
`shared/scripts/review_frontier.py` uses the code's rightward tie
choice. In a gap of zero-based rows $[\ell,r)$, use zero-based centers
$A_i=a_{i+1}$. The number of interior nonboundary columns is

$$
\max(0,\ R-L),\quad
L=\begin{cases}0&\ell=0\\A_{\ell-1}+t&\ell>0,\end{cases}
\quad
R=\begin{cases}n&r=m\\A_r-t&r<m.\end{cases}
$$

The counts from this formula and the algorithm agree. The ratios are
counts divided by $nh$.

| $h$ | Rows | Columns | $Q$ | Assigned | Ratio |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 3 | 80 | 4 | 118 | 0.73750 |
| 4 | 15 | 576 | 32 | 1,406 | 0.61024 |
| 6 | 63 | 3,328 | 192 | 11,390 | 0.57041 |
| 8 | 255 | 17,408 | 1,024 | 76,798 | 0.55146 |
| 10 | 1,023 | 86,016 | 5,120 | 464,894 | 0.54047 |

The formula counts assignments in one implementation, not necessary
oracle calls of an arbitrary algorithm. In this same family the answers
are nearest columns and can be generated directly from the centers.
