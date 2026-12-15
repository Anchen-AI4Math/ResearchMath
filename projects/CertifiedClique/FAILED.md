# Negative results

* In 30 ER cases, inclusive caching ran slower in all 30. It reduced recursive entries from 10,611 to 10,590. Exact reduced them to 10,594. A successful lookup may avoid only a terminal coloring. In er35 there were 25 strict containment opportunities and zero usable bounds.
* Exact caching beat plain time on all ten twins inputs. A single open-neighborhood quotient beat the cache on every one of these. The positive control reveals no advantage over this simple alternative.
* Near-twin exact wins in 7 of 10 cases with a median ratio of 0.976 are too small to distinguish reliably from noise. Inclusive lost all ten.
* Recording a partial incumbent as an upper bound before completion is invalid. With a two-vertex edge and current best 1, the root still permits a clique of size 2. Reversing inclusion also fails since a singleton bound cannot cap that edge.
