"""Optional deterministic front end for threshold reporting.

Use the exact same layer operation as the sampled reporter. Invoke
sampling only if the next layer exceeds the deterministic width budget
and even a direct scan of the remainder is too expensive.
"""
from collections import Counter

from streaming import stream_report
from threshold import _layer


def adaptive_report(m, n, key, hit, *, rng=None, stats=None):
    """Yield every hit once. Stop the deterministic phase before drawing coins."""
    if any(type(x) is not int or x < 0 for x in (m, n)):
        raise ValueError("dimensions")
    if not m or not n:
        return

    rows, cols = list(range(m)), list(range(n))
    spent = written = 0
    st = Counter()
    while rows and cols and spent+len(cols) <= n+written:
        st["front_layers"] += 1
        spent += len(cols)
        layer = _layer(rows, cols, key, hit)
        while True:
            try:
                pair = next(layer)
            except StopIteration as done:
                rows, cols = done.value
                break
            written += 1
            yield pair
    assert spent <= n+written
    st["front_width"] = spent
    st["front_hits"] = written
    if rows and cols:
        st["residual_cols"] = len(cols)
        if len(rows)*len(cols) <= m+n+written:
            st["residual_scan"] = len(rows)*len(cols)
            for i in rows:
                for j in cols:
                    if hit(i, j):
                        written += 1
                        yield i, j
        else:
            aux = Counter()
            for i, j in stream_report(len(rows), len(cols),
                                      lambda x, y: key(rows[x], cols[y]),
                                      lambda x, y: hit(rows[x], cols[y]),
                                      rng=rng, stats=aux):
                written += 1
                yield rows[i], cols[j]
            st["bits"] = aux["bits"]
            st["residual_hits"] = aux["outputs"]
    st["outputs"] = written
    if stats is not None:
        stats.update(st)
