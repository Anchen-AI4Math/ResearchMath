"""Regression for the non-closure construction. No external inputs."""

from itertools import pairwise
from time import perf_counter

from convolution import solve


def witness(h):
    u, m = 8*h, 2*h + 1
    a = [0] * (u + 1)
    a[4*h] = -2*h
    b = [abs(i - 4*h) for i in range(u + 1)]
    c, _ = solve(a, b)
    if c[4*h:12*h+1] != [min(0, abs(t-8*h) - 2*h) for t in range(4*h, 12*h+1)]:
        raise AssertionError("profile")
    used = set()
    for r in range(h):
        ids = (4*h + r, 5*h + r, 7*h + r)
        if used.intersection(ids) or [c[i] for i in ids] != [0, 0, -h-r]:
            raise AssertionError("disjoint witnesses")
        used.update(ids)

    # Direct multiple-choice DP with slack allowed at every capacity.
    opt = [0] * (2*u + 1)
    for group in [[m*i - v for i, v in enumerate(a)],
                  [m*j + 4*h - v for j, v in enumerate(b)]]:
        if group[0] or any(y <= x for x, y in pairwise(group)):
            raise AssertionError("profit order")
        opt = [max(opt[t-w] + group[w] for w in range(min(u, t)+1))
               for t in range(2*u+1)]
    if opt != [m*t + 4*h - v for t, v in enumerate(c)]:
        raise AssertionError("capacity DP")


if __name__ == "__main__":
    start = perf_counter()
    for h in range(1, 33):
        witness(h)
    print(f"32 profiles, 528 disjoint triples checked in {perf_counter()-start:.3f}s")
