"""Global unit-cost edit distance on strings. All inputs in this pilot are generated."""

from itertools import product
from random import Random
from time import perf_counter


def scalar(pattern, text):
    prev = list(range(len(pattern) + 1))
    for j, b in enumerate(text, 1):
        curr = [j]
        for i, a in enumerate(pattern, 1):
            curr.append(min(prev[i] + 1, curr[i - 1] + 1, prev[i - 1] + (a != b)))
        prev = curr
    return prev[-1]


def packed(pattern, text, word=64, limit=None, *, fault=None):
    """Return (distance if within limit else None, number of limb updates).

    The fault keyword is reserved for mutation tests.
    """
    if type(word) is not int or word < 1:
        raise ValueError("positive word size required")
    if limit is not None and (type(limit) is not int or limit < 0):
        raise ValueError("nonnegative integer limit required")
    m, n = len(pattern), len(text)
    if limit is not None and abs(m - n) > limit:
        return None, 0
    if not m or not n:
        return m + n, 0

    # For a path of cost <= limit the diagonal d = i-j satisfies
    # abs(d) + abs(m-n-d) <= limit. Round rows outwards to full limbs.
    if limit is not None:
        low, high = (m - n - limit + 1) // 2, (m - n + limit) // 2
    size = (m + word - 1) // word
    match = [{} for _ in range(size)]
    for i, a in enumerate(pattern):
        q, r = divmod(i, word)
        match[q][a] = match[q].get(a, 0) | (1 << r)
    width = [word] * size
    width[-1] = m - (size - 1) * word
    masks = [(1 << bits) - 1 for bits in width]
    pv, mv = masks.copy(), [0] * size

    bottom = score = steps = 0
    for j, b in enumerate(text, 1):
        first, last = 0, size - 1
        if limit is not None:
            first = (max(1, j + low) - 1) // word
            last = (min(m, j + high) - 1) // word
        new_bottom = min(m, (last + 1) * word)
        # Newly entering limbs still store all +1 vertical differences.
        score += new_bottom - bottom
        bottom = new_bottom
        hp, hm = int(fault != "injection"), 0
        for q in range(first, last + 1):
            steps += 1
            w, mask = width[q], masks[q]
            p, v, eq = pv[q], mv[q], match[q].get(b, 0)
            xv = eq | v
            total = (eq & p) + p + (0 if fault == "addition" else hm)
            xh = ((total ^ p) | eq) & mask
            ph = (v | ~(xh | p)) & mask
            mh = p & xh
            top = word - 1 if fault == "padding" else w - 1
            out_p, out_m = ph >> top, mh >> top
            if fault is None and (total >> w != out_m or ph & mh):
                raise ArithmeticError("broken carry or horizontal encoding")
            sp = ((ph << 1) | (0 if fault == "positive" and q > first else hp)) & mask
            sm = ((mh << 1) | (0 if fault == "negative" else hm)) & mask
            pv[q], mv[q] = (sm | ~(xv | sp)) & mask, sp & xv
            hp, hm = out_p, out_m
        score += hp - hm
    return (score if limit is None or score <= limit else None), steps


def check(a, b, w, k, d):
    got, steps = packed(a, b, w, k)
    expected = d if k is None or d <= k else None
    if got != expected:
        raise AssertionError((a, b, w, k, got, expected))
    return steps


def tests():
    start = perf_counter()
    seq = ["".join(s) for l in range(6) for s in product("ab", repeat=l)]
    faults = dict.fromkeys(("addition", "positive", "negative", "injection", "padding"))
    full = band = 0
    for a, b in product(seq, repeat=2):
        d = scalar(a, b)
        for w in (1, 2, 3, 4, 8):
            check(a, b, w, None, d)
            full += 1
            for k in range(6):
                check(a, b, w, k, d)
                band += 1
            for f, witness in faults.items():
                if witness is None and w == 2:
                    bad = packed(a, b, w, fault=f)[0]
                    if bad != d:
                        faults[f] = (a, b, d, bad)
    if None in faults.values():
        raise AssertionError(faults)

    rng = Random(20261215)
    wide = 0
    for w, limbs, delta in product((8, 16, 32, 64), (1, 2, 3), (-1, 0, 1)):
        length = limbs * w + delta
        x = "".join(rng.choices("abcd", k=length))
        y = "".join(rng.choices("abcd", k=length + 3))
        for a, b in ((x, x), (x, y), (x, x[1:]), (x, "z"+x), (x, x[::-1]),
                     ("a"*length, "b"*length), ("a"*length, "a"*length)):
            d = scalar(a, b)
            for k in (None, 0, 1, max(0, d - 1), d, d + 1):
                check(a, b, w, k, d)
                wide += 1
    for w, k in ((0, 1), (-1, 0), (1, -1), (1.5, 1), (8, 1.5)):
        try:
            packed("a", "b", w, k)
        except ValueError:
            continue
        raise AssertionError("invalid parameter accepted")

    print(f"{full=} {band=} {wide=} rejected=5")
    print("w=2 witnesses (pattern, text, expected, mutant)", faults)
    x = "".join(rng.choices("abcd", k=1024))
    for edits in (0, 8, 64, 256, 1024):
        y = "z" * edits + x[edits:]
        # 'z' is absent from x. Each costs at least one edit.
        exact = check(x, y, 64, None, edits)
        capped = check(x, y, 64, edits, edits)
        print(f"{edits=} {exact=} {capped=}")
    print(f"elapsed={perf_counter()-start:.3f}s")


if __name__ == "__main__":
    tests()
