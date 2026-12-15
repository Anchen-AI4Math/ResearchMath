# Reproduction · 2026-12-15

Branch `m0/clique`, base `916c9042a63d5314bacc5c42ed8c170d3aef6669`. Checked the research board and open PRs (none at start). Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` has `SimpleGraph.IsNClique` in `Mathlib.Combinatorics.SimpleGraph.Clique`. No Lean changes. DRAFT, L1 pilot.

From `projects/CertifiedClique` with CPython 3.14.7, standard library only, Windows 11 build 26300, Intel64 family 6 model 183, one process:

```sh
python pilot.py
python pilot.py --bench > replay.csv
python summary.py replay.csv
python ceiling.py replay.csv
python ceiling.py
```

Use UTF-8 redirection. The last command checks committed graph hashes and deterministic fields against fresh searches. SHA-256 input is Python's ASCII `str(adj)` of the list of integer adjacency masks. Only generated inputs, no external data. Run time here was 0.55 s for tests, 10.68 s for the benchmark including reference and diagnostics, 2.38 s for the committed replay, all successful. No CPU isolation.

Seeds 0–9 per family. ER samples use (n,p) = (128,.35), (84,.65), (60,.80). Twins blow up each vertex of G(38,.58) to two independent copies. Near uses the same base and flips one edge per even copy to a random odd copy from a different pair. Cross-family samples share seeds. Each mode has a warmup and 12 timed runs with cyclic order. Per-instance medians in microseconds include degree sorting, remapping, greedy initialization, search, cache and witness mapping. Generation, tracing, verification and independent reference are excluded. Timing ratios in [RESULTS](RESULTS.md) are medians of paired ratios.

All 1,100 labelled graphs on 0–5 vertices passed exhaustive subset comparison against a pivoting Bron–Kerbosch reference and all four variants. Four invalid claims were rejected (nonedge, wrong cardinality, wrong optimum, out-of-range vertex). For 50 benchmark graphs, reference and all witnesses agreed. These finite checks give no machine-checked proof.
