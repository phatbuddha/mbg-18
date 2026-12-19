#!/usr/bin/env python3
"""Independent certificate audit. Does not import verify.py or trust its counts."""
from argparse import ArgumentParser
from collections import Counter, deque
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations, product
from pathlib import Path
import hashlib
import json

N, T = 18, 5
VERTICES = frozenset(range(N))


def check(ok, message):
    if not ok:
        raise ValueError(message)


def graph(edges, edge_count):
    edges = [tuple(e) for e in edges]
    check(len(edges) == edge_count, "wrong edge count")
    g = [set() for _ in range(N)]
    for a, b in edges:
        check(type(a) is int and type(b) is int and a in VERTICES and b in VERTICES
              and a != b and b not in g[a], "not a simple graph")
        g[a].add(b)
        g[b].add(a)
    return g


def check_upper(upper):
    g = graph(upper["edges"], 22)
    check(len(upper["schedules"]) == N, "expected exactly 18 schedules")
    for s, rounds in enumerate(upper["schedules"]):
        check(len(rounds) == T, "wrong number of rounds")
        time = {s: 0}
        for t, calls in enumerate(rounds, start=1):
            endpoints = set()
            for u, v in calls:
                check(type(u) is int and type(v) is int, "invalid call labels")
                check(u in VERTICES and v in VERTICES and v in g[u], "nonedge call")
                check(u in time and time[u] < t and v not in time, "invalid temporal order")
                check(u not in endpoints and v not in endpoints, "endpoint reused")
                endpoints.update((u, v))
                time[v] = t
        check(set(time) == VERTICES, f"source {s}: incomplete schedule")


def partitions(total, limit):
    """Integer partitions in descending order, using positive parts."""
    if total == 0:
        yield ()
    for first in range(min(total, limit), 0, -1):
        for rest in partitions(total - first, first):
            yield (first,) + rest


def required_degrees():
    # 2m-2n = 6; each path has <=2 internal vertices, so h>=4.
    return {tuple(x + 2 for x in p) for p in partitions(6, 6)
            if 18 - len(p) <= 2 * (len(p) + 3)}


def labeled_kernels(degrees):
    """Independent generation: exhaust the smallest vertex, choosing its loops
    and a multiset of higher-index neighbors, then remove it."""
    h = len(degrees)

    def visit(u, remaining):
        if u == h:
            yield ()
            return
        for loops in range(remaining[u] // 2 + 1):
            out = remaining[u] - 2 * loops
            for targets in combinations_with_replacement(range(u + 1, h), out):
                counts = Counter(targets)
                if any(counts[v] > remaining[v] for v in counts):
                    continue
                new = list(remaining)
                new[u] = 0
                for v, c in counts.items():
                    new[v] -= c
                prefix = ((u, u),) * loops + tuple((u, v) for v in targets)
                for tail in visit(u + 1, new):
                    yield prefix + tail

    return set(visit(0, degrees))


def orbit(edges, degrees):
    for p in permutations(range(len(degrees))):
        if tuple(degrees[i] for i in p) == degrees:
            yield tuple(sorted(tuple(sorted((p[u], p[v]))) for u, v in edges))


def length_codes(edges, h):
    """Brute Cartesian product, then filter and canonicalize parallel paths."""
    positions = {}
    for i, e in enumerate(edges):
        positions.setdefault(e, []).append(i)
    for lengths in product(range(3), repeat=len(edges)):
        if sum(lengths) != N - h:
            continue
        valid = True
        for (u, v), indices in positions.items():
            local = [lengths[i] for i in indices]
            if ((u == v and any(k != 2 for k in local)) or
                    (u != v and (local.count(0) > 1 or local != sorted(local)))):
                valid = False
                break
        if valid:
            yield "".join(map(str, lengths))


def expand(edges, h, code):
    next_id = h
    expanded = []
    for (a, b), c in zip(edges, code):
        k = int(c)
        path = [a] + list(range(next_id, next_id + k)) + [b]
        next_id += k
        expanded.extend(zip(path, path[1:]))
    check(next_id == N, "incorrect path expansion")
    return graph(expanded, 21)


def distances(g, source):
    d = {source: 0}
    q = deque([source])
    while q:
        u = q.popleft()
        for v in g[u] - d.keys():
            d[v] = d[u] + 1
            q.append(v)
    return d


def can_broadcast(g, source, rounds=T):
    """Alternative decision procedure: enumerate receiver subsets and use
    augmenting-path bipartite matching to decide if each subset is feasible.
    No call schedule is generated. A state is a frozenset, not a bit mask."""
    @lru_cache(None)
    def visit(informed, remaining):
        if informed == VERTICES:
            return True
        if remaining == 0 or len(informed) * 2**remaining < N:
            return False
        candidates = sorted(set().union(*(g[u] for u in informed)) - informed)
        min_new = max(1, (N + 2**(remaining-1) - 1) // 2**(remaining-1) - len(informed))
        max_new = min(len(informed), len(candidates))
        if min_new > max_new:
            return False
        neighbors = {v: g[v] & informed for v in candidates}

        def feasible(receivers):
            # sender -> receiver; augment when a sender is already occupied
            match = {}

            def augment(v, seen):
                for u in neighbors[v]:
                    if u in seen:
                        continue
                    seen.add(u)
                    if u not in match or augment(match[u], seen):
                        match[u] = v
                        return True
                return False

            return all(augment(v, set()) for v in receivers)

        for count in range(max_new, min_new - 1, -1):
            for subset in combinations(candidates, count):
                if feasible(subset) and visit(informed.union(subset), remaining - 1):
                    return True
        return False

    return visit(frozenset({source}), rounds)


def audit(proof):
    check(proof["schema"] == "broadcast18-proof-v1" and proof["n"] == N
          and proof["rounds"] == T, "unsupported schema")
    check_upper(proof["upper"])
    print("Independent upper certificate check: 18/18.", flush=True)
    expected_groups = required_degrees()
    totals = Counter()
    for group in proof["lower"]:
        degrees = tuple(group["degrees"])
        check(degrees in expected_groups, "duplicate or unexpected degree group")
        expected_groups.remove(degrees)
        unrepresented = labeled_kernels(degrees)
        counts = Counter(kernels=0, expansions=0, diameter_pass=0, broadcast_pass=0)
        for rep in group["kernels"]:
            edges = tuple(tuple(e) for e in rep["edges"])
            h = len(degrees)
            check(all(type(u) is int and type(v) is int and 0 <= u <= v < h
                      for u, v in edges) and edges == tuple(sorted(edges)), "invalid kernel labels or order")
            images = set(orbit(edges, degrees))
            check(images and images <= unrepresented, "invalid or overlapping kernel orbit")
            unrepresented.difference_update(images)
            counts["kernels"] += 1
            missing = set(length_codes(edges, len(degrees)))
            for case in rep["cases"]:
                check(len(case) in (2, 3), "invalid case record")
                code, source = case[:2]
                check(code in missing, "unexpected or repeated length code")
                missing.remove(code)
                check(type(source) is int and source in VERTICES, "invalid source")
                counts["expansions"] += 1
                g = expand(edges, len(degrees), code)
                if len(case) == 3:
                    target = case[2]
                    check(type(target) is int and target in VERTICES, "invalid target")
                    check(distances(g, source).get(target, N) > T, "false distance obstruction")
                else:
                    check(all(len(d := distances(g, v)) == N and max(d.values()) <= T
                              for v in VERTICES), "incorrect diameter-pass classification")
                    counts["diameter_pass"] += 1
                    check(not can_broadcast(g, source), f"false broadcast obstruction: {degrees}, {edges}, {code}, {source}")
            check(not missing, f"missing {len(missing)} length codes")
        check(not unrepresented, f"missing {len(unrepresented)} labeled kernels")
        check(dict(counts) == group["counts"], "incorrect summary counts")
        totals.update(counts)
        print(degrees, dict(counts), "PASS", flush=True)
    check(not expected_groups, "missing degree group")
    print("Independent lower audit:", dict(totals), flush=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("certificate", nargs="?", type=Path,
                        default=Path(__file__).parent / "docs" / "proof.json")
    args = parser.parse_args()
    payload = args.certificate.read_bytes()
    audit(json.loads(payload))
    print("SHA-256:", hashlib.sha256(payload).hexdigest())
    print("Both bounds verified. B(18) = 22.")


if __name__ == "__main__":
    main()
