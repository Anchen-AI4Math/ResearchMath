"""Small reproducible batches, run with python -B -S batch_quotas.py."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter

from check_quotas import batch


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    t = perf_counter()
    root = Path(__file__).resolve().parent
    names = ("quotas.py", "check_quotas.py", "batch_quotas.py")
    digests = {s: sha256((root/s).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
               for s in names}
    data = [dict(seed=s, **batch(s, 1500)) for s in range(271218, 271226)]
    print(json.dumps(dict(parts=data, sha256=digests, python=sys.version.split()[0],
                          seconds=round(perf_counter()-t, 3)), sort_keys=True))
