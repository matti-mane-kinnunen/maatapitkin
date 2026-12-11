#!/usr/bin/env python3
"""Propose the way back: reversed pairs.txt lines so every capital can get home (IDEA-28).

The network was built for journeys out from the map cities (D-43), so many connections run
one way only - fine for the maps, but a trip (trip planner, D-75) also needs the way back.
For every capital and every map origin (settings.origins) this finds a route in the
connections legs.yaml already has, reversing as few one-way connections as possible:

  - a one-way connection looked up with `*` in pairs.txt is proposed reversed (`B -> A : *`);
  - a one-way connection with own times (ferry, bus, single train) cannot be reversed by a
    lookup: it is listed for return times by hand, and used only where nothing else works.

Chosen reversals are reused for the next capitals, so the list stays short. Among routes
with the same number of reversals the shortest in km wins. Timetables are not looked at:
this only asks "is there a connection back?", the weekly lookup finds the trains.

    python3 reverse_lines.py            # print the proposal, change nothing
    python3 reverse_lines.py --append   # add the proposed * lines to pairs.txt
"""
from __future__ import annotations

import argparse
import heapq
import math
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).parent
STAR, HAND = 10_000, 1_000_000          # cost of a reversed * line / of one needing hand times (km on top)


def km(p, q) -> float:
    la1, lo1, la2, lo2 = map(math.radians, (p["lat"], p["lon"], q["lat"], q["lon"]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--append", action="store_true", help="add the proposed * lines to pairs.txt")
    a = ap.parse_args()
    P = yaml.safe_load((ROOT / "data" / "places.yaml").read_text())
    places, origins = P["places"], list(P["settings"]["origins"])
    alias = {}
    for k, v in places.items():
        alias[k.lower()] = k
        for al in (v or {}).get("aliases") or []:
            alias.setdefault(str(al).lower(), k)
    have = {(l["from"], l["to"]) for l in yaml.safe_load((ROOT / "data" / "legs.yaml").read_text())["legs"]}
    star, lines = set(), set()                         # pairs.txt pairs looked up with * / any line
    for raw in (ROOT / "pairs.txt").read_text().splitlines():
        m = re.match(r"^(.*?)\s*->\s*(.*?)\s*:\s*(.*)$", raw.split("#", 1)[0].strip())
        if m:
            pair = (alias.get(m[1].lower(), m[1]), alias.get(m[2].lower(), m[2]))
            lines.add(pair)
            if m[3].strip().endswith("*"):
                star.add(pair)
    out: dict[str, list[tuple[str, int]]] = {}
    for f, t in have:
        if f in places and t in places:
            out.setdefault(f, []).append((t, 0))
    for f, t in lines - have:                          # in pairs.txt, not looked up yet: counts as there
        if f in places and t in places:
            out.setdefault(f, []).append((t, 0))
    have_or_pending = have | lines
    for f, t in have:                                  # one way only: may be reversed, at a cost
        if (t, f) in have_or_pending or f not in places or t not in places:
            continue
        out.setdefault(t, []).append((f, STAR if (f, t) in star else HAND))
    chosen: dict[tuple[str, str], int] = {}            # reversal -> cost class
    stuck = []

    def route(src: str, dst: str):
        dist, prev, pq = {src: 0.0}, {}, [(0.0, src)]
        while pq:
            d, u = heapq.heappop(pq)
            if u == dst:
                break
            if d > dist[u]:
                continue
            for v, c in out.get(u, []):
                if (u, v) in chosen:
                    c = 0
                nd = d + c + km(places[u], places[v])
                if nd < dist.get(v, float("inf")):
                    dist[v], prev[v] = nd, (u, c)
                    heapq.heappush(pq, (nd, v))
        if dst not in dist:
            return None
        path, v = [], dst
        while v != src:
            u, c = prev[v]
            path.append((u, v, c))
            v = u
        return path[::-1]

    capitals = sorted(k for k, v in places.items() if (v or {}).get("capital"))
    for cap in capitals:
        for o in origins:
            if o == cap:
                continue
            path = route(cap, o)
            if path is None:
                stuck.append((cap, o))
                continue
            for u, v, c in path:
                if c:
                    chosen[(u, v)] = c
    rev_star = sorted(k for k, c in chosen.items() if c == STAR)
    rev_hand = sorted(k for k, c in chosen.items() if c == HAND)
    print(f"{len(capitals)} capitals x {len(origins)} map cities.")
    print(f"\nReversed * lines proposed ({len(rev_star)}):")
    for u, v in rev_star:
        print(f"  {u} -> {v} : *")
    print(f"\nNeeded too, with times by hand - one-way own-time connections ({len(rev_hand)}):")
    for u, v in rev_hand:
        print(f"  {u} -> {v}        (only {v} -> {u} has times)")
    if stuck:
        print(f"\nNo way back even with reversals ({len(stuck)}):", ", ".join(sorted({c for c, _ in stuck})))
    if a.append and rev_star:
        with open(ROOT / "pairs.txt", "a") as fh:
            fh.write("# The way back (reverse_lines.py, IDEA-28): reversed * lines so every capital reaches the map cities\n")
            for u, v in rev_star:
                fh.write(f"{u} -> {v} : *\n")
        print(f"\nAppended {len(rev_star)} lines to pairs.txt.")


if __name__ == "__main__":
    main()
