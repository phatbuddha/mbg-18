#!/usr/bin/env python3
"""Deterministic exhaustive proof generator. Python 3.10+, standard library."""
from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from itertools import permutations
from pathlib import Path
import hashlib
import json

N, ROUNDS = 18, 5
FULL = (1 << N) - 1
EDGE_TEXT = (
    "0-1 0-2 1-3 2-4 2-6 2-10 3-5 3-7 3-11 4-8 4-12 "
    "5-9 5-13 6-14 6-17 7-15 7-16 8-16 9-17 10-11 12-13 14-15"
)
EDGES = [tuple(map(int, e.split("-"))) for e in EDGE_TEXT.split()]
DEGREE_LISTS = [(5, 3, 3, 3), (4, 4, 3, 3),
                (4, 3, 3, 3, 3), (3, 3, 3, 3, 3, 3)]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def adjacency(edges):
    adj = [0] * N
    for u, v in edges:
        require(type(u) is int and type(v) is int and 0 <= u < N and 0 <= v < N and u != v, "invalid edge")
        require(not (adj[u] & (1 << v)), "duplicate edge")
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return tuple(adj)


def schedule(adj, source):
    """Return one valid schedule, or None after exhaustive search."""
    @lru_cache(None)
    def search(informed, remaining):
        if informed == FULL:
            return ()
        if remaining == 0 or informed.bit_count() * (1 << remaining) < N:
            return None
        senders = [(u, adj[u] & ~informed) for u in bits(informed)
                   if adj[u] & ~informed]
        senders.sort(key=lambda uv: uv[1].bit_count())
        need = (N + (1 << (remaining - 1)) - 1) // (1 << (remaining - 1))

        def match(i, reached, calls):
            if reached.bit_count() + len(senders) - i < need:
                return None
            if i == len(senders):
                if not calls:
                    return None  # an empty round can always be omitted
                tail = search(reached, remaining - 1)
                if tail is not None:
                    return (tuple(calls),) + tail
                return None
            u, targets = senders[i]
            for v in bits(targets & ~reached):
                answer = match(i + 1, reached | (1 << v), calls + [(u, v)])
                if answer is not None:
                    return answer
            return match(i + 1, reached, calls)

        return match(0, informed, [])

    return search(1 << source, ROUNDS)


def verify_certificate(edges, source, rounds):
    """Set-based witness checker, not a call to the solver."""
    require(len(edges) == 22, "wrong witness edge count")
    adjacency(edges)
    require(type(source) is int and source in range(N), "invalid source")
    require(len(rounds) == ROUNDS, "wrong number of rounds")
    allowed = {frozenset(e) for e in edges}
    informed = {source}
    for calls in rounds:
        used = set()
        for u, v in calls:
            require(type(u) is int and type(v) is int, "invalid call labels")
            require(frozenset((u, v)) in allowed, "call is not an edge")
            require(u in informed and v not in informed, "invalid information flow")
            require(not ({u, v} & used), "round is not a matching")
            used.update((u, v))
        informed.update(v for _, v in calls)
    require(informed == set(range(N)), "not all vertices informed")


def all_kernels(degrees):
    """Enumerate multigraphs with specified labeled degrees; loops count twice."""
    h = len(degrees)
    cells = [(u, v) for u in range(h) for v in range(u, h)]
    rem = list(degrees)
    edges = []

    def fill(i):
        if i == len(cells):
            if not any(rem):
                yield tuple(edges)
            return
        u, v = cells[i]
        cap = rem[u] // 2 if u == v else min(rem[u], rem[v])
        for number in range(cap + 1):
            rem[u] -= number
            rem[v] -= number
            edges.extend([(u, v)] * number)
            if v != h - 1 or rem[u] == 0:
                yield from fill(i + 1)
            if number:
                del edges[-number:]
            rem[u] += number
            rem[v] += number

    yield from fill(0)


def unique_kernels(degrees):
    h = len(degrees)
    perms = [p for p in permutations(range(h))
             if all(degrees[i] == degrees[p[i]] for i in range(h))]
    seen = set()
    for edges in all_kernels(degrees):
        if edges in seen:
            continue
        yield edges
        for p in perms:
            seen.add(tuple(sorted(tuple(sorted((p[u], p[v]))) for u, v in edges)))


def expand(kernel, h, lengths):
    edges = []
    next_vertex = h
    for (u, v), k in zip(kernel, lengths):
        for _ in range(k):
            edges.append((u, next_vertex))
            u = next_vertex
            next_vertex += 1
        edges.append((u, v))
    require(next_vertex == N and len(edges) == 21, "incorrect expansion")
    return edges


def subdivisions(kernel, h):
    """All allowed expansions, sorting lengths on parallel edges."""
    lengths = []

    def fill(i, left):
        if not 0 <= left <= 2 * (len(kernel) - i):
            return
        if i == len(kernel):
            if not left:
                yield tuple(lengths)
            return
        u, v = kernel[i]
        if u == v:
            low = 2
        elif i and kernel[i] == kernel[i - 1]:
            low = max(1, lengths[-1])
        else:
            low = 0
        for k in range(low, 3):
            lengths.append(k)
            yield from fill(i + 1, left - k)
            lengths.pop()

    yield from fill(0, N - h)


def distant_pair(adj):
    """A pair whose distance exceeds five (possibly disconnected), or None."""
    for source in range(N):
        seen = frontier = 1 << source
        for _ in range(ROUNDS):
            nxt = 0
            for u in bits(frontier):
                nxt |= adj[u]
            frontier = nxt & ~seen
            seen |= frontier
            if seen == FULL:
                break
        if seen != FULL:
            return source, next(bits(FULL & ~seen))
    return None


def generate():
    require(len(EDGES) == 22, "wrong witness edge count")
    adj = adjacency(EDGES)
    witness = []
    for s in range(N):
        rounds = schedule(adj, s)
        require(rounds is not None, f"source {s} fails")
        verify_certificate(EDGES, s, rounds)
        witness.append(rounds)
    print("18/18 witness certificates verified.")
    groups = []
    print("degree list | kernels | expansions | diameter <=5 | broadcast")
    for degrees in DEGREE_LISTS:
        h = len(degrees)
        group = {"degrees": degrees, "kernels": []}
        counts = Counter(kernels=0, expansions=0, diameter_pass=0, broadcast_pass=0)
        for kernel in unique_kernels(degrees):
            counts["kernels"] += 1
            cases = []
            for lengths in subdivisions(kernel, h):
                counts["expansions"] += 1
                adj = adjacency(expand(kernel, h, lengths))
                require(all(x.bit_count() >= 2 for x in adj), "degree underflow")
                pair = distant_pair(adj)
                if pair:
                    # [length code, source, target] : distance exceeds five
                    cases.append(["".join(map(str, lengths)), *pair])
                    continue
                counts["diameter_pass"] += 1
                for s in list(range(h, N)) + list(range(h)):
                    if schedule(adj, s) is None:
                        # [length code, source] : exhaustive broadcast failure
                        cases.append(["".join(map(str, lengths)), s])
                        break
                else:
                    counts["broadcast_pass"] += 1
                    raise ValueError(f"COUNTEREXAMPLE to the lower bound: {kernel}, {lengths}")
            group["kernels"].append({"edges": kernel, "cases": cases})
        group["counts"] = dict(counts)
        groups.append(group)
        print(degrees, *counts.values(), flush=True)
    return {"schema": "broadcast18-proof-v1", "n": N, "rounds": ROUNDS,
            "upper": {"edges": EDGES, "schedules": witness}, "lower": groups}


def encode(proof):
    return (json.dumps(proof, ensure_ascii=True, separators=(",", ":"), sort_keys=True) + "\n").encode()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", type=Path, help="directory for reproducible JSON and browser payload")
    parser.add_argument("--check", type=Path, help="compare regenerated artifacts with this directory")
    args = parser.parse_args()
    proof = generate()
    payload = encode(proof)
    artifacts = {
        "proof.json": payload,
        "proof-data.js": b"window.BROADCAST18_PROOF = " + payload.rstrip(b"\n") + b";\n",
        "SHA256SUMS": (hashlib.sha256(payload).hexdigest() + "  proof.json\n").encode(),
    }
    if args.write:
        args.write.mkdir(parents=True, exist_ok=True)
        for name, data in artifacts.items():
            (args.write / name).write_bytes(data)
    if args.check:
        for name, data in artifacts.items():
            require((args.check / name).read_bytes() == data, f"artifact mismatch: {name}")
        print("All committed artifacts reproduce byte-for-byte.")
    print("Conclusion: B(18) = 22 under the stated telephone model.")


if __name__ == "__main__":
    main()
