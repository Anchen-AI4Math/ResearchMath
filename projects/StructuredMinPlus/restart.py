"""Expander-walk restart schedule with one protected primary computation.

A generic search(rng, step) must be replayable. It calls step() before
each non-output unit to be charged and yields one answer per output unit.
All mutable state of one search must be local to that attempt. A probe
adapter below counts key and predicate calls, not all machine operations.
"""
from collections import Counter
from random import Random

from short_seed import _prime
from streaming import stream_report


class _Timeout(Exception):
    pass


class _Replay:
    def __init__(self, tape, bits):
        self.tape, self.bits = tape, bits

    def getrandbits(self, k):
        if type(k) is not int or not 0 <= k <= self.bits:
            raise ValueError("random tape exhausted")
        value = self.tape & ((1 << k)-1)
        self.bits -= k
        self.tape >>= k
        return value


def _word(rng, k):
    x = rng.getrandbits(k)
    if type(x) is not int or not 0 <= x < 1 << k:
        raise ValueError("invalid random word")
    return x


def _neighbor(x, y, d, edge):
    """Four shears with offsets, and their inverses, modulo 2**d."""
    assert d > 0 and 0 <= edge < 8
    mask = (1 << d)-1
    delta = (edge >> 1) & 1
    sign = 1-2*(edge & 1)
    if edge < 4:
        return (x + sign*(2*y+delta)) & mask, y
    return x, (y + sign*(2*x+delta)) & mask


def _walk(bits, r, rng):
    d = (bits+1)//2
    x, y = _word(rng, d), _word(rng, d)
    keep = (1 << bits)-1
    yield (x + (y << d)) & keep
    for _ in range(7*r):
        x, y = _neighbor(x, y, d, _word(rng, 3))
        yield (x + (y << d)) & keep


class _Budget:
    def __init__(self, base, limit):
        self.used, self.limit = base, limit

    def __call__(self):
        if self.used == self.limit:
            raise _Timeout()
        self.used += 1


def restart(search, base, bits, r, *, rng=None, stats=None):
    """Stream only the replay of a completed dry run.

    base >= 1 is charged once per attempt. bits >= 1 bounds the tape
    consumed by one search. For the paper's space and coin bounds use
    r >= 1 of order at most log(2n). Every emitted item costs one step.
    Timing claims are about the steps actually instrumented by the user.
    """
    if not callable(search) or any(type(x) is not int or x < 1 for x in (base, bits, r)):
        raise ValueError("restart parameters")
    st = Counter()
    tapes = list(_walk(bits, r, Random() if rng is None else rng))
    h = len(tapes)-1
    st["bits"] = bits+bits%2+3*h
    g = base
    while True:
        st["phases"] += 1
        for i, tape in enumerate(tapes):
            limit = g if not i else g//h
            if limit < base:
                break
            st["attempts"] += 1
            meter = _Budget(base, limit)
            seen = 0
            try:
                for _ in search(_Replay(tape, bits), meter):
                    meter()
                    seen += 1
            except _Timeout:
                st["timeout"] += 1
                st["discarded"] += seen
                st["charged"] += meter.used
                continue
            st["winner"] = i
            st["last_budget"] = g
            st["charged"] += meter.used
            replay = _Budget(base, None)
            for item in search(_Replay(tape, bits), replay):
                replay()
                st["outputs"] += 1
                yield item
            if replay.used != meter.used or st["outputs"] != seen:
                raise ValueError("search did not replay deterministically")
            st["charged"] += replay.used
            assert st["charged"] <= 5*g
            if stats is not None:
                stats.update(st)
            return
        g *= 2


def probe_report(m, n, key, hit, r, *, rng=None, stats=None):
    """Complete reporting. Charge one per oracle call and one per answer.

    Use this adapter only for probe counts. It cannot preempt internal
    bookkeeping between oracle calls. Require fixed read-only oracles.
    """
    if any(type(x) is not int or x < 1 for x in (m, n)):
        raise ValueError("dimensions")
    bits = 4*(_prime(n)-1).bit_length()

    def search(tape, step):
        def cost(i, j):
            step()
            return key(i, j)

        def good(i, j):
            step()
            return hit(i, j)
        yield from stream_report(m, n, cost, good, rng=tape)

    yield from restart(search, m+n, bits, r, rng=rng, stats=stats)
