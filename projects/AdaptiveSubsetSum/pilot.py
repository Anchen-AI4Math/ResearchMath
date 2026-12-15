"""Exact prefix set DP pilot. No dependencies or external inputs."""
from heapq import merge
from itertools import groupby, product
from random import Random
from statistics import median
from time import perf_counter_ns


def tokens(left, right, w):
    """Half-open bit interval to (start word, end word exclusive, mask)."""
    if left >= right:
        return
    a, l = divmod(left, w)
    b, r = divmod(right, w)
    if a == b:
        yield a, a + 1, (1 << r) - (1 << l)
        return
    if l:
        yield a, a + 1, (1 << w) - (1 << l)
        a += 1
    if a < b:
        yield a, b, (1 << w) - 1
    if r:
        yield b, b + 1, (1 << r) - 1


def events(state, shift, end, w, parity):
    full = (1 << w) - 1
    # Non-neighbouring source tokens have disjoint destination word spans.
    for i in range(parity, len(state), 2):
        a, b, bits = state[i]
        left = a * w + shift
        if left >= end:
            break
        if bits == full:
            for u, v, mask in tokens(left, min(end, b * w + shift), w):
                yield u, mask
                yield v, mask
        else:
            j, offset = divmod(left, w)
            bits &= (1 << min(w, end - left)) - 1
            low = (bits << offset) & full
            high = bits >> (w - offset)
            yield j, low
            yield j + 1, low ^ high
            yield j + 2, high


def mixed(state, item, cap, w):
    """Combine original and translated tokens by a four-stream sweep."""
    def tagged(d, p):
        for x, mask in events(state, d * item, cap + 1, w, p):
            yield x, d, mask

    streams = [tagged(d, p) for d in (0, 1) for p in (0, 1)]
    result, live = [], [0, 0]
    prev = 0
    full = (1 << w) - 1
    for x, changes in groupby(merge(*streams, key=lambda t: t[0]), lambda t: t[0]):
        bits = live[0] | live[1]
        if bits and x > prev:
            if bits == full and result and result[-1][1:] == (prev, full):
                result[-1] = result[-1][0], x, full
            else:
                assert bits == full or x == prev + 1
                result.append((prev, x, bits))
        for _, d, mask in changes:
            live[d] ^= mask
        prev = x
    assert live == [0, 0]
    return result


def step(mode, state, item, cap, w):
    if item == 0 or item > cap:
        return state
    if mode == "mixed":
        return mixed(state, item, cap, w)
    if mode == "packed":
        total = state | (state << item)
        return total if total.bit_length() <= cap + 1 else total & ((1 << (cap + 1)) - 1)
    out = []
    if mode == "sparse":
        shifted = (v + item for v in state if v <= cap - item)
        for v in merge(state, shifted):
            if not out or out[-1] != v:
                out.append(v)
    else:
        shifted = ((l + item, min(cap + 1, h + item)) for l, h in state if l <= cap - item)
        for l, h in merge(state, shifted):
            if out and l <= out[-1][1]:
                out[-1] = out[-1][0], max(out[-1][1], h)
            else:
                out.append((l, h))
    return out


def initial():
    return dict(packed=1, sparse=[0], runs=[(0, 1)], mixed=[(0, 1, 1)])


def encode(values, w):
    words = {}
    full = (1 << w) - 1
    for x in values:
        j, b = divmod(x, w)
        words[j] = words.get(j, 0) | (1 << b)
    out = []
    for j, mask in sorted(words.items()):
        if mask == full and out and out[-1][1:] == (j, full):
            out[-1] = out[-1][0], j + 1, full
        else:
            out.append((j, j + 1, mask))
    return out


def optimal_count(values, w):
    # Exact greedy mixed cover. The first uncovered point must belong to a token.
    remaining = set(values)
    k = 0
    while remaining:
        x = min(remaining)
        y = x
        while y in remaining:
            y += 1
        remaining = {v for v in remaining if v >= max(y, x + w)}
        k += 1
    return k


def check(xs, cap, w):
    states, oracle = initial(), {0}
    for x in xs:
        oracle |= {v + x for v in oracle if v + x <= cap}
        for mode, old in states.items():
            states[mode] = step(mode, old, x, cap, w)
        assert states["sparse"] == sorted(oracle)
        assert states["packed"] == sum(1 << i for i in oracle)
        assert states["mixed"] == encode(oracle, w)
        intervals = states["runs"]
        assert {i for a, b in intervals for i in range(a, b)} == oracle
        assert all(u[1] < v[0] for u, v in zip(intervals, intervals[1:]))
    return len(xs)


def tests():
    cases = sum(check(xs, cap, w) for xs in product(range(6), repeat=4)
                for cap in (0, 5, 10) for w in (1, 2, 3, 4, 8))
    rng = Random(47)
    for _ in range(300):
        w = rng.choice((3, 7, 8, 31, 32, 63, 64, 65))
        cases += check([rng.randrange(2*w + 1) for _ in range(18)], 7*w, w)
    tight = 0
    for code in range(1, 1 << 12):
        s = {i for i in range(12) if code >> i & 1}
        for w in (1, 2, 3, 4, 5, 8):
            k, h = optimal_count(s, w), len(encode(s, w))
            assert k <= h <= 3*k
            tight += h == 3*k
    s, costs = {0}, []
    for x in (33, 30, 24, 4, 31, 32, 2, 1):
        s |= {z + x for z in s}
        costs.append((sum(z-1 not in s for z in s), len({z//8 for z in s})))
    assert costs[-4:] == [(19, 11), (12, 14), (18, 14), (6, 16)]
    print(cases, "prefix checks,", 4095*6, "cover checks,", tight, "tight cases")


def benchmark():
    rng = Random(71)
    print("family,cap,n,mode,median_us,min_us,max_us,input_units")
    for name, xs, cap in [
        ("sparse", [500000 + rng.randrange(30000) for _ in range(96)], 550000),
        ("dense", [rng.randrange(1, 100) for _ in range(95)], 8191),
        ("even", [2*rng.randrange(1, 100) for _ in range(95)], 8191),
        ("switch", [1 << i for i in range(1, 11)] + [1, 2048, 4096, 8192, 16384], 32767),
        ("mixed", [1 << i for i in range(1, 11)] + [65, 4096, 8192, 16384], 32767),
    ]:
        w = 64
        check(xs, cap, w)
        elapsed = {m: [] for m in initial()}
        units = {}
        modes = list(elapsed)
        for rep in range(10):
            modes = modes[1:] + modes[:1]
            for mode in modes:
                state = initial()[mode]
                start = perf_counter_ns()
                for x in xs:
                    state = step(mode, state, x, cap, w)
                duration = perf_counter_ns() - start
                if rep:
                    elapsed[mode].append(duration)
        for mode, state in initial().items():
            units[mode] = 0
            for x in xs:
                units[mode] += (state.bit_length()+w-1)//w if mode == "packed" else len(state)
                state = step(mode, state, x, cap, w)
            times = elapsed[mode]
            print(name, cap, len(xs), mode,
                  *(round(f(times)/1000, 2) for f in (median, min, max)), units[mode], sep=",")


if __name__ == "__main__":
    import sys
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    benchmark() if "--bench" in sys.argv else tests()
