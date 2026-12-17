#!/usr/bin/env python3
"""Stale legs: timetables in data/legs.yaml not checked for six months (Matti, 17.12.2026).

    python3 check_stale.py > stale.md                 # empty when nothing is old
    python3 check_stale.py --months 3 --today 2027-05-01

The weekly lookup refreshes the 'A -> B : *' lines' legs and their `checked` date, so what ages here is
mostly what was entered by hand (ferries, buses, Serbia ...): nothing else looks at those. Each leg's
date is its own `checked`, or the file's `defaults: checked` (25.4.2023, the .dot conversion) when it has
none - those are listed too, marked "no date of its own". Local legs (metro, city transfers) are left
out. One row per direction and source, oldest first; to clear a row, check the times and update
`checked` (or the pairs.txt line, and the lookup does it).
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
MAX_ROWS = 60


def months_back(day: dt.date, months: int) -> dt.date:
    y, m = divmod(day.year * 12 + day.month - 1 - months, 12)
    m += 1
    for d in range(day.day, 0, -1):          # 31.8. - 6 months -> 28./29.2.
        try:
            return dt.date(y, m, d)
        except ValueError:
            continue
    raise ValueError(day)


def as_date(v) -> dt.date | None:
    if isinstance(v, dt.date):
        return v
    try:
        return dt.date.fromisoformat(str(v))
    except ValueError:
        return None


def stale(data: dict, cutoff: dt.date) -> list[dict]:
    default = as_date((data.get("defaults") or {}).get("checked"))
    rows: dict[tuple, dict] = {}
    for leg in data.get("legs") or []:
        if not isinstance(leg, dict) or leg.get("mode") == "local":
            continue
        own = as_date(leg.get("checked"))
        day = own or default
        if day is None or day >= cutoff:
            continue
        key = (leg.get("from"), leg.get("to"), leg.get("source") or "-")
        r = rows.setdefault(key, {"from": key[0], "to": key[1], "source": key[2], "checked": day,
                                  "undated": False, "services": [], "n": 0})
        r["checked"] = min(r["checked"], day)
        r["undated"] |= own is None
        r["n"] += 1
        s = str(leg.get("service") or "").strip()
        if s and s not in r["services"]:
            r["services"].append(s)
    return sorted(rows.values(), key=lambda r: (r["checked"], r["from"] or "", r["to"] or ""))


def report(rows: list[dict], months: int) -> str:
    if not rows:
        return ""
    out = [f"Legs in data/legs.yaml whose timetable has not been checked for {months} months - mostly own times "
           "(source: manual), which the weekly lookup does not refresh. Check the times and update `checked`.\n",
           "| From → to | Checked | Source | Legs | Services |", "|---|---|---|---|---|"]
    for r in rows[:MAX_ROWS]:
        when = f"{r['checked']:%-d.%-m.%Y}" + (" (no date of its own)" if r["undated"] else "")
        sv = ", ".join(r["services"][:4]) + (" …" if len(r["services"]) > 4 else "")
        out.append(f"| {r['from']} → {r['to']} | {when} | {r['source']} | {r['n']} | {sv} |")
    if len(rows) > MAX_ROWS:
        out.append(f"\n… and {len(rows) - MAX_ROWS} more (run `python3 check_stale.py` for all).")
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--months", type=int, default=6)
    ap.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    ap.add_argument("--legs", type=Path, default=ROOT / "data" / "legs.yaml")
    ap.add_argument("--all", action="store_true", help="no row limit")
    a = ap.parse_args(argv)
    global MAX_ROWS
    if a.all:
        MAX_ROWS = 10 ** 9
    rows = stale(yaml.safe_load(a.legs.read_text(encoding="utf-8")) or {}, months_back(a.today, a.months))
    sys.stdout.write(report(rows, a.months))
    return 0


if __name__ == "__main__":
    sys.exit(main())
