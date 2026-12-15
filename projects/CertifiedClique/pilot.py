"""Maximum clique cache pilot. Python 3.11+, standard library, no downloads."""

import argparse
import csv
import hashlib
import itertools
import random
import statistics
import sys
import time


def vertices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def graph(n, edges):
    adj = [0] * n
    for i, j in edges:
        adj[i] |= 1 << j
        adj[j] |= 1 << i
    return adj


def generate(family, seed):
    rng = random.Random(seed)
    if family.startswith("er"):
        n, p = {"er35": (128, .35), "er65": (84, .65), "er80": (60, .80)}[family]
        return graph(n, ((i, j) for i in range(n) for j in range(i) if rng.random() < p))
    # Disjoint independent pairs over a random base. Optionally perturb each pair.
    n = 38
    adj = graph(2*n, ((2*i+a, 2*j+b) for i in range(n) for j in range(i)
                      if rng.random() < .58 for a in range(2) for b in range(2)))
    if family == "near":
        for i in range(n):
            u = 2*i
            v = 2*((i + rng.randrange(1, n)) % n)+1
            adj[u] ^= 1 << v
            adj[v] ^= 1 << u
    return adj


def reorder(adj, quotient):
    order = range(len(adj))
    if quotient:
        order = {adj[v]: v for v in order}.values()
    order = sorted(order, key=lambda v: -adj[v].bit_count())
    index = [0] * len(adj)
    for i, v in enumerate(order):
        index[v] = 1 << i
    return [sum(index[w] for w in vertices(adj[v])) for v in order], order


def coloring(adj, mask):
    # Greedy independent sets in static order. Each prefix uses <= its final color.
    result = []
    color = 0
    while mask:
        color += 1
        available = mask
        while available:
            v = available & -available
            mask ^= v
            available ^= v
            available &= ~adj[v.bit_length()-1]
            result.append((v, color))
    return result


class Search:
    def __init__(self, adj, mode, trace):
        self.adj = adj
        self.exact = {} if mode in ("exact", "superset") else None
        self.post = [[] for _ in adj] if mode == "superset" else None
        self.trace = trace
        self.nodes = self.same = self.strict = 0
        self.witness = 0
        self.best = 0

    def cached(self, mask, need):
        if self.exact.get(mask, sys.maxsize) <= need:
            self.same += 1
            return True
        if self.post is not None:
            candidates = min((self.post[i] for i in vertices(mask)), key=len)
            for old in reversed(candidates):
                if mask & old == mask and self.exact[old] <= need:
                    self.strict += 1
                    return True
        return False

    def visit(self, mask, prefix, depth):
        self.nodes += 1
        if self.trace is not None:
            self.trace.append((True, mask, self.best-depth))
        if self.exact is not None and self.cached(mask, self.best-depth):
            return
        remain = mask
        for v, color in reversed(coloring(self.adj, mask)):
            if depth + color <= self.best:
                break
            remain ^= v
            child = remain & self.adj[v.bit_length()-1]
            if child:
                self.visit(child, prefix | v, depth+1)
            elif depth + 1 > self.best:
                self.best, self.witness = depth+1, prefix | v
        bound = self.best-depth
        if self.exact is not None and bound < self.exact.get(mask, sys.maxsize):
            if self.post is not None and mask not in self.exact:
                for i in vertices(mask):
                    self.post[i].append(mask)
            self.exact[mask] = bound
        if self.trace is not None:
            self.trace.append((False, mask, bound))


def solve(adj, mode, trace=None):
    a, order = reorder(adj, mode == "quotient")
    s = Search(a, mode, trace)
    available = (1 << len(a))-1
    root = available
    while available:
        v = available & -available
        s.witness |= v
        s.best += 1
        available &= a[v.bit_length()-1]
    if root:
        s.visit(root, 0, 0)
    return s.best, sum(1 << order[i] for i in vertices(s.witness)), s.nodes, s.same, s.strict


def offline(trace):
    # Independent slow scan. No unfinished ancestor is an available bound.
    done = {}
    equal = proper = use_equal = use_proper = 0
    for enter, mask, slack in trace:
        if not enter:
            done[mask] = min(slack, done.get(mask, sys.maxsize))
            continue
        equal += mask in done
        use_equal += done.get(mask, sys.maxsize) <= slack
        bound = min((b for old, b in done.items() if mask != old and old & mask == mask),
                    default=sys.maxsize)
        proper += bound != sys.maxsize
        use_proper += bound <= slack
    return equal, proper, use_equal, use_proper


def reference(adj):
    # Bron-Kerbosch with pivot and cardinality cutoff in original vertex labels.
    best = 0

    def visit(p, x, d):
        nonlocal best
        if d + p.bit_count() <= best:
            return
        if not p:
            best = max(best, d)
            return
        pivot = max(vertices(p | x), key=lambda v: (p & adj[v]).bit_count())
        for v in vertices(p & ~adj[pivot]):
            visit(p & adj[v], x & adj[v], d+1)
            p ^= 1 << v
            x |= 1 << v
    visit((1 << len(adj))-1, 0, 0)
    return best


def check(adj, expected, result):
    size, witness = result[:2]
    if not (size == expected == witness.bit_count() and witness < (1 << len(adj))
            and all(witness ^ (1 << v) == witness & adj[v] for v in vertices(witness))):
        raise ValueError("invalid size or witness")


MODES = ("plain", "exact", "superset", "quotient")
FAMILIES = ("er35", "er65", "er80", "twins", "near")


def test():
    checked = 0
    for n in range(6):
        pairs = list(itertools.combinations(range(n), 2))
        for code in range(1 << len(pairs)):
            adj = graph(n, (pairs[v] for v in vertices(code)))
            omega = max(m.bit_count() for m in range(1 << n)
                        if all(adj[i] >> j & 1 for i, j in itertools.combinations(vertices(m), 2)))
            if reference(adj) != omega:
                raise ValueError("reference")
            for mode in MODES:
                check(adj, omega, solve(adj, mode))
            checked += 1
    for bad in [(2, 5), (2, 1), (1, 1), (2, 9)]:
        try:
            check(graph(3, [(0, 1)]), 2, bad)
        except ValueError:
            continue
        raise ValueError("accepted invalid witness")
    print(f"{checked} labelled graphs passed, 4 invalid claims rejected")


def experiment(repeats):
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["family", "seed", "n", "sha256", "omega", "nodes", "equal", "proper",
                  "usable_equal", "usable_proper", "exact_nodes", "exact_cuts", "superset_nodes",
                  "superset_exact_cuts", "superset_strict_cuts", "quotient_nodes",
                  *[f"{m}_us" for m in MODES]])
    for family in FAMILIES:
        for seed in range(10):
            adj = generate(family, seed)
            digest = hashlib.sha256(str(adj).encode("ascii")).hexdigest()
            optimum = reference(adj)
            trace = []
            plain = solve(adj, "plain", trace)
            stats = offline(trace)
            warm = {m: solve(adj, m) for m in MODES}
            for result in warm.values():
                check(adj, optimum, result)
            elapsed = {m: [] for m in MODES}
            for r in range(repeats):
                offset = (r + seed) % len(MODES)
                for m in MODES[offset:] + MODES[:offset]:
                    start = time.perf_counter_ns()
                    result = solve(adj, m)
                    elapsed[m].append(time.perf_counter_ns()-start)
                    if result != warm[m]:
                        raise ValueError("nondeterminism")
            out.writerow([family, seed, len(adj), digest, optimum, plain[2], *stats,
                          *warm["exact"][2:4], *warm["superset"][2:], warm["quotient"][2],
                          *[round(statistics.median(elapsed[m])/1000, 1) for m in MODES]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bench", action="store_true")
    parser.add_argument("--repeats", type=int, default=12)
    args = parser.parse_args()
    if args.bench:
        experiment(args.repeats)
    else:
        test()
