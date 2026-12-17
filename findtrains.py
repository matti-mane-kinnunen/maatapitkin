#!/usr/bin/env python3
"""Trains between two places on one day, from Transitous - for checking timetables by hand.

    python3 findtrains.py Hamburg Strasbourg 2027-01-11
    python3 findtrains.py "Santiago de Compostela" Porto 2027-01-12 --direct

Places: a place in data/places.yaml (its name, an alias or a names.yaml name), else any name the
service knows. Times are local at each end, as in pairs.txt. Prints what Transitous returns; it
writes nothing. bahn.de and Trainline are not asked: bahn.de answered a script with 403 Forbidden at
once (Matti, 17.12.2026) and Trainline blocks scripts - check those in the browser.
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import transitous as T  # noqa: E402



# --- places -----------------------------------------------------------------------------------
def find_place(text: str) -> tuple[str, dict | None]:
    """(name, places.yaml entry or None) for what was typed."""
    P = yaml.safe_load((ROOT / "data" / "places.yaml").read_text())["places"]
    names = {}
    f = ROOT / "data" / "names.yaml"
    for k, d in ((yaml.safe_load(f.read_text()) or {}) if f.exists() else {}).items():
        for n in (d or {}).values():
            names.setdefault(T.fold(str(n)), k)
    want = T.fold(text)
    for k, v in P.items():
        if T.fold(k) == want or want in (T.fold(str(a)) for a in (v or {}).get("aliases") or []):
            return k, v
    if want in names and names[want] in P:
        return names[want], P[names[want]]
    return text, None


def hm(t: dt.datetime) -> str:
    return t.strftime("%H:%M")


def dur(a: dt.datetime, b: dt.datetime) -> str:
    m = int((b - a).total_seconds() // 60)
    return f"{m // 60}:{m % 60:02d}"


def plus_days(a: dt.datetime, b: dt.datetime) -> str:
    n = (b.date() - a.date()).days
    return f" +{n}" if n > 0 else ""


# --- Transitous ---------------------------------------------------------------------------------
def transitous(a: str, pa: dict | None, b: str, pb: dict | None, day: dt.date, args) -> None:
    print(f"\n== Transitous: {a} -> {b}, {day:%a %d.%m.%Y}")
    def where(name, p):
        if p:
            return {"lat": p["lat"], "lon": p["lon"], "country": p.get("country")}, f"{p['lat']},{p['lon']}"
        hits = T.geocode(name)
        if not hits:
            raise SystemExit(f"Transitous does not know '{name}'")
        h = hits[0]
        print(f"  ('{name}' -> {h.get('name')}, {h.get('country', '')})")
        return {"lat": h["lat"], "lon": h["lon"], "country": None}, h.get("id") or f"{h['lat']},{h['lon']}"
    qa, fa = where(a, pa)
    qb, fb = where(b, pb)
    tz_a, tz_b = T.tz_of(qa), T.tz_of(qb)
    start = dt.datetime.combine(day, dt.time(0, 0), tz_a)
    end = dt.datetime.combine(day, dt.time(23, 59), tz_a)
    params = {"fromPlace": fa, "toPlace": fb, "arriveBy": "false", "numItineraries": 10}
    rows = []
    for it in T.day_itineraries(params, start, end, pause=args.pause, max_requests=args.max_requests):
        c = T.core(it.get("legs", []))
        if not c or (args.direct and len(c) != 1):
            continue
        d = T.parse_t(c[0]["startTime"]).astimezone(tz_a)
        e = T.parse_t(c[-1]["endTime"]).astimezone(tz_b)
        trains, changes = [], []
        for i, l in enumerate(c):
            trains.append(T.label(l) + ("" if l.get("mode") in ("RAIL", "HIGHSPEED_RAIL", "LONG_DISTANCE", "REGIONAL_RAIL",
                                                                 "REGIONAL_FAST_RAIL", "NIGHT_RAIL") else f" ({l.get('mode', '?').lower()})"))
            if i:
                changes.append(f"{(l.get('from') or {}).get('name', '?')} {hm(T.parse_t(c[i - 1]['endTime']).astimezone(tz_b))}-{hm(T.parse_t(l['startTime']).astimezone(tz_b))}")
        rows.append((d, e, trains, changes, (c[0].get("from") or {}).get("name", "?"), (c[-1].get("to") or {}).get("name", "?")))
    if not rows:
        print("  nothing found")
    for d, e, trains, changes, s0, s1 in sorted(rows, key=lambda r: r[0]):
        print(f"  {hm(d)}-{hm(e)}{plus_days(d, e)}  {dur(d, e):>6}  {' / '.join(trains)}")
        print(f"        {s0} -> {s1}" + (f"; change {', '.join(changes)}" if changes else "  (direct)"))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("frm"); ap.add_argument("to"); ap.add_argument("date", help="YYYY-MM-DD")
    ap.add_argument("--direct", action="store_true", help="direct trains only (no changes)")
    ap.add_argument("--pause", type=float, default=1.5, help="seconds between requests")
    ap.add_argument("--max-requests", type=int, default=12, help="pages to ask for")
    args = ap.parse_args()
    day = dt.date.fromisoformat(args.date)
    a, pa = find_place(args.frm)
    b, pb = find_place(args.to)
    try:
        transitous(a, pa, b, pb, day, args)
    except (urllib.error.URLError, KeyError, ValueError) as e:
        print(f"  Transitous: failed - {e}")


if __name__ == "__main__":
    main()
