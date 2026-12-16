"""Differential check of the compressed-stream argument. Standard library only."""
from time import perf_counter

from pilot import encode, optimal_count


def append(out, length, value, full):
    if length == 0:
        return
    assert length > 0 and (length == 1 or value in (0, full))
    if out and value in (0, full) and out[-1][1] == value:
        out[-1] = (out[-1][0] + length, value)
    else:
        out.append((length, value))


def shifted(records, offset, p):
    """Yield the shifted stream. The consumer stops at the original capacity."""
    full = (1 << p) - 1
    q, r = divmod(offset, p)
    if q:
        yield q, 0
    if r == 0:
        yield from records
        return
    carry = 0
    for length, value in records:
        yield 1, carry | ((value << r) & full)
        carry = value >> (p - r)
        if length > 1:
            yield length - 1, value


def update(records, offset, cap, p):
    """The old stream covers ceil((cap+1)/p) words including padded zeros."""
    if offset < 0:
        raise ValueError("nonnegative items only")
    if offset > cap:
        return records
    full = (1 << p) - 1
    tail = (1 << (cap % p + 1)) - 1
    source = shifted(records, offset, p)
    out = []
    left = 0
    for i, (length, value) in enumerate(records):
        while length:
            if not left:
                left, other = next(source)
            take = min(length, left)
            union = value | other
            if i == len(records)-1 and take == length:
                append(out, take-1, union, full)
                append(out, 1, union & tail, full)
            else:
                append(out, take, union, full)
            left -= take
            length -= take
    return out


def dense_oracle(code, bits, p):
    """Only for small cases. Encode from individual payload words."""
    full = (1 << p) - 1
    out = []
    for j in range(0, bits, p):
        append(out, 1, (code >> j) & full, full)
    return out


def wah_words(records, w):
    """Number of physical words with a w-2 bit counter, including split fills."""
    max_count = (1 << (w-2)) - 1
    return sum((n + max_count - 1) // max_count for n, _ in records)


def run():
    sizes = cases = 0
    for w in (4, 5, 8):
        for p in (w-1, w):
            for bits in range(1, 11):
                for code in range(1 << bits):
                    s = [i for i in range(bits) if code >> i & 1]
                    cost = optimal_count(s, w)
                    stream = dense_oracle(code, bits, p)
                    assert len(stream) <= 6 * cost + 1
                    if p == w-1:
                        assert wah_words(stream, w) <= 2 * len(stream)
                    sizes += 1
                    for x in range(bits+2):
                        want = (code | (code << x)) & ((1 << bits)-1)
                        got = update(stream, x, bits-1, p)
                        assert got == dense_oracle(want, bits, p), (s, x, bits, p)
                        cases += 1

    # Several-word fills, counters at and beyond their limit, partial last groups.
    boundaries = 0
    for w in (4, 5, 8, 16, 32, 64):
        for p in (w-1, w):
            for bits in (2**w - 1, 2**w):
                # Huge cases must never be expanded.
                blocks, rem = divmod(bits, p)
                full = (1 << p) - 1
                all_ones = [(blocks, full)] + ([(1, (1 << rem)-1)] if rem else [])
                singleton = [(1, 1), (blocks + bool(rem) - 1, 0)]
                if p == w-1:
                    assert wah_words(singleton, w) <= 2 * len(singleton)
                for x in (0, 1, p-1, p, p+1, bits-1, bits):
                    assert update(all_ones, x, bits-1, p) == all_ones
                    boundaries += 1
                k, h = divmod(bits-1, p)
                assert update(singleton, bits-1, bits-1, p) == [(1, 1), (k-1, 0), (1, 1 << h)]
                boundaries += 1
    # A literal, then a repeated clean word, then a literal. The carry must
    # leave the last clean word in the run, even when its first word changed.
    for p in (3, 7, 31, 63, 64):
        for fill in (0, (1 << p) - 1):
            stream = [(1, 1 << (p-1)), (5, fill), (1, 1)]
            code = (1 << (p-1)) | sum(fill << (j*p) for j in range(1, 6)) | (1 << (6*p))
            for x in range(1, 2*p):
                want = (code | (code << x)) & ((1 << (7*p))-1)
                assert update(stream, x, 7*p-1, p) == dense_oracle(want, 7*p, p)
                boundaries += 1
    # Reachable states approaching the factor three, with no target clipping.
    for w in (16, 32, 64):
        s = {0}
        for item in [1]*(2*w-1) + [4*w+1]*(w-1):
            s |= {v + item for v in s}
        assert optimal_count(s, w) == w and len(encode(s, w)) == 3*w-2
    try:
        update([(1, 1)], -1, 0, 4)
    except ValueError:
        pass
    else:
        raise AssertionError("accepted a negative item")
    print(f"sizes={sizes} updates={cases} boundary={boundaries} reachable=3 rejected=1")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("run without -O")
    start = perf_counter()
    run()
    print(f"elapsed={perf_counter()-start:.3f}s")
