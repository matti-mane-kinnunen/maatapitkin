#!/usr/bin/env python3
"""Thin connections: pairs.txt '*' lines whose lookup found few or no trains (Matti, 14.12.2026).

    python3 check_thin.py > thin.md        # empty when nothing looks thin

The lookup ('A -> B : *') takes only direct trains from our point of A to our point of B. Where most
journeys change trains (Amsterdam - Groningen changes at Zwolle) or leave from another station, it
finds only a few - and the maps quietly route around the gap. This lists, per direction:

  no trains  - the line found no trains at all, and no own times cover it
  lopsided   - fewer than 2 day trains a day, while the way back has at least 3 times as many
  thin       - fewer than 1 day train a day (on average over the week)

Night trains are not counted as day trains, and a direction that has only night trains is not
reported (one night train a day is normal). Directions with own times (source: manual) in legs.yaml are
left out: someone has looked at them. data/thin_ok.txt lists directions that are thin in reality
('A -> B' per line, # comments) - they are not reported again.
"""
from __future__ import annotations

import collections
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))
import journeys as J          # noqa: E402
import add_leg as A           # noqa: E402

PAIR = re.compile(r"^\s*(.+?)\s*->\s*(.+?)\s*:\s*\*")


def star_lines(pairs: Path, places: dict) -> list[tuple[str, str]]:
    out = []
    for raw in pairs.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0]
        m = PAIR.match(line)
        if not m:
            continue
        a, b = A.find_place(m.group(1), places), A.find_place(m.group(2), places)
        if a and b and (a, b) not in out:
            out.append((a, b))
    return out


def ok_list(path: Path, places: dict) -> set[tuple[str, str]]:
    out = set()
    if path.exists():
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.split("#", 1)[0]
            if "->" in line:
                a, b = (A.find_place(x.strip(), places) for x in line.split("->", 1))
                if a and b:
                    out.add((a, b))
    return out


def main() -> int:
    net, _ = J.load(ROOT / "data")
    entries = yaml.safe_load((ROOT / "data" / "legs.yaml").read_text())["legs"]
    places, _ = A.load_places()
    day, night, manual = collections.Counter(), collections.Counter(), set()
    for l in net.legs:
        src = (entries[l.group] or {}).get("source")
        if src == "manual":
            manual.add((l.frm, l.to))
        if l.dep is None:
            continue
        n = 7 if l.weekdays is None else len(l.weekdays)
        (night if l.night else day)[(l.frm, l.to)] += n
    ok = ok_list(ROOT / "data" / "thin_ok.txt", places)
    rows = {"no trains": [], "lopsided": [], "thin": []}
    for a, b in star_lines(ROOT / "pairs.txt", places):
        if (a, b) in manual or (a, b) in ok:
            continue
        d, nt, back = day[(a, b)] / 7, night[(a, b)] / 7, day[(b, a)] / 7     # day trains both ways
        if d == 0 and nt == 0:
            rows["no trains"].append((a, b, d, back))
        elif d == 0:
            continue                                   # night trains only: normal
        elif d < 2 and back >= 2 and back >= 3 * d:
            rows["lopsided"].append((a, b, d, back))
        elif d < 1:
            rows["thin"].append((a, b, d, back))
    if not any(rows.values()):
        return 0
    print("Lines whose lookup found few or no direct trains. Usually the journey changes trains or leaves from")
    print("another station: give the times by hand, add the change as a place, or - if it really is this thin -")
    print("add the line to data/thin_ok.txt. Day trains a day, averaged over the week (night trains not counted):")
    for title, rs in rows.items():
        if not rs:
            continue
        print(f"\n**{title.capitalize()}** ({len(rs)})\n")
        for a, b, d, back in sorted(rs, key=lambda r: (r[2], r[0])):
            print(f"- {a} -> {b}: {d:.1f} a day" + (f" (the way back {back:.1f})" if back else "")
                  + (" + night trains" if night[(a, b)] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
