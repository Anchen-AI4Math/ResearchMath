# Next decision · 16 December

Keep the [edit theorem](PRODUCT.md) as the lead candidate for independent
scrutiny. The [first review](PRIORITY.md) identified much stronger baselines
than the exception-by-exception scan.

1. Locate full texts on per-row selection, incompatible indices and offline
   queries, starting with Chan, Kravets–Park, Weiß et al. and the Gabow–Tarjan
   special case. Trace forward citations to earlier proofs involving marked
   shifts, removed winners or degrees in both dimensions. Record exactly
   which input, access, determinism and storage assumptions match.
2. Try to derive the product time **and** linear space directly from the
   best competitor. Use $a$ of order $N/\log N$ and $b$ of order $\log N$
   as a diagnostic. Check whether an existing result already gets linear
   time here. Independently check the edit-to-mask reduction, clean jumps,
   block scans and exponent transfer. Treat general integer MinConv as an algorithmic competitor. Stop a separate algorithm paper
   if the central theorem follows directly and no distinct contribution
   remains.
3. Test whether a full Monge matrix with just $H$ listed forbidden entries
   admits deterministic $O(R+u+H)$ offline repair. The current cost uses
   the degree bound and repeatable column access. Keep this generalization
   separate until proved. Look for a family defeating the window cost first.
4. Seek an improvement in the transition from $ab$ to general integer
   MinConv, with all bit costs included. The [ATG example](TENSOR.md)
   concerns a different resource. Only use it for a running-time claim
   after a quantitative simulation theorem.
5. Use the [one-merge obstruction](COMPOSITION.md) before pursuing a knapsack
   application. A total bound across a real merge tree is still missing.

Do not launch a large Lean formalization or rely on wall-clock comparisons
as evidence of novelty.
