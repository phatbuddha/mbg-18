#!/usr/bin/env python3
"""Check the direct four-schedule/automorphism certificate in docs/SHORT_PROOF.md."""
from pathlib import Path
import re


def require(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    text = (Path(__file__).parent / "docs" / "SHORT_PROOF.md").read_text(encoding="utf-8")
    edge_text, permutation_text, schedule_text = re.findall(r"```text\n(.*?)\n```", text, re.S)
    vset = set(range(18))
    edges = [tuple(map(int, x.split("-"))) for x in edge_text.split()]
    edge_set = {frozenset(e) for e in edges}
    require(len(edges) == len(edge_set) == 22 and
            all(len(e) == 2 and e <= vset for e in edge_set), "invalid graph")

    automorphisms = []
    for line in permutation_text.splitlines():
        p = list(range(18))
        swaps = [tuple(map(int, x)) for x in re.findall(r"\((\d+) (\d+)\)", line)]
        labels = [v for pair in swaps for v in pair]
        require(len(labels) == len(set(labels)) and set(labels) <= vset, "invalid permutation")
        for a, b in swaps:
            p[a], p[b] = p[b], p[a]
        require({frozenset(p[v] for v in e) for e in edge_set} == edge_set,
                "permutation does not preserve the graph")
        automorphisms.append(p)
    require(len(automorphisms) == 3, "expected three automorphisms")

    reached = set()
    for line in schedule_text.splitlines():
        source_text, rounds_text = line.split(":")
        source = int(source_text)
        rounds = rounds_text.split("|")
        require(source in vset and len(rounds) == 5, "invalid source or round count")
        informed = {source}
        for round_text in rounds:
            used = set()
            for call in round_text.split():
                u, v = map(int, call.split(">"))
                require(frozenset((u, v)) in edge_set and u in informed
                        and v not in informed and not ({u, v} & used), "invalid call")
                used.update((u, v))
            informed.update(used)
        require(informed == vset, "incomplete broadcast")
        orbit = {source}
        while True:
            enlarged = orbit | {p[v] for v in orbit for p in automorphisms}
            if enlarged == orbit:
                break
            orbit = enlarged
        require(not (reached & orbit), "repeated orbit")
        reached |= orbit
        print(f"Source {source}: valid schedule; orbit {sorted(orbit)}")
    require(reached == vset, "sources do not cover every orbit")
    print("Four explicit schedules and three automorphisms certify B(18) <= 22.")
    print("The analytic lower bound in SHORT_PROOF.md is a separate human proof.")


if __name__ == "__main__":
    main()
