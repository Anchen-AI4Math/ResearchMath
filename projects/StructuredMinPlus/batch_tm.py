"""Run on the remote worker with python -B -S batch_tm.py. No dependencies."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from platform import python_version
from random import Random
from time import perf_counter

from stress_tm import check


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    start = perf_counter()
    files = ["arbitrary.py", "product_bound.py", "convolution.py", "stress_tm.py", "batch_tm.py"]
    digests = {name: sha256(Path(__file__).with_name(name).read_bytes().replace(
        b"\r\n", b"\n")).hexdigest() for name in files}
    parts = []
    for seed in range(171216, 171224):
        rng, totals = Random(seed), Counter()
        for i in range(1800):
            check(rng.randrange(1, 65), rng.randrange(1, 65), i, rng, totals)
        parts.append(dict(seed=seed, **totals))
    print(json.dumps(dict(python=python_version(), seconds=round(perf_counter()-start, 3),
                          parts=parts, sha256=digests), sort_keys=True))
