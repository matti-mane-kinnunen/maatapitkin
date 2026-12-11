#!/usr/bin/env python3
"""Separate-ticket rates for the trip planner (IDEA-28) from Greenpeace's fare survey.

    python3 fares_from_greenpeace.py Price_Analysis_Flight_vs_Trains_2025_Datasheet.ods
    (needs pandas and odfpy: pip install pandas odfpy)

Source: Greenpeace CEE, "Ticket prices of planes vs trains - a Europe-wide analysis" (Aug 2025):
142 routes, the cheapest train fare found for 3 travel dates in each of three booking horizons
(2-7 days, about a month and about three months ahead). The sheet itself is not kept in the repo;
this writes only derived averages to data/fares_rates.yaml (generated - edit this script, not the file).

Distances are ours: straight line x route_factor (as for CO2 and the fares, data/fares.yaml), between
our places (places.yaml, its aliases and names.yaml); routes to places we don't have are left out.
Per country: the median EUR/km of domestic routes, and of cross-border routes that start or end
there, from fares a week or more ahead (mid- and long-term); a country with fewer than MIN fares
falls back to its region, a region to all routes. Low/high: the 25th/75th percentile of all those
fares divided by their median. Soon factor: the per-route median of short-term fares (2-7 days ahead)
over mid-term ones (about a month ahead).
"""
from __future__ import annotations

import datetime as dt
import math
import re
import statistics as st
import sys
import unicodedata
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
MIN = 6
URL = "https://www.greenpeace.org/eu-unit/issues/climate-energy/47717/low-cost-flights-up-to-26-times-cheaper-than-trains/"
REGIONS = {
    "east": "EE LV LT PL CZ SK HU RO BG SI HR RS BA ME MK AL XK MD UA TR GR",
    "nordic": "SE NO DK FI",
    "central": "DE AT CH NL BE LU",
    "southwest": "FR ES PT IT AD MC SM VA MT",
    "british": "GB IE",
}


def norm(s) -> str:
    s = re.sub(r"\s*\(.*?\)", "", str(s))
    return re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())


def main() -> None:
    import pandas as pd
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sheets = pd.read_excel(sys.argv[1], engine="odf" if sys.argv[1].endswith(".ods") else None, sheet_name=None, header=None)
    P = yaml.safe_load((ROOT / "data" / "places.yaml").read_text())["places"]
    N = yaml.safe_load((ROOT / "data" / "names.yaml").read_text()) or {}
    factor = float(yaml.safe_load((ROOT / "data" / "fares.yaml").read_text())["separate"]["route_factor"])
    known = {}
    for k, v in P.items():
        known[norm(k)] = k
        for a in (v or {}).get("aliases") or []:
            known.setdefault(norm(a), k)
    for k, names in N.items():
        for n in (names or {}).values():
            known.setdefault(norm(n), k)

    def km(a, b):
        la1, lo1, la2, lo2 = map(math.radians, (P[a]["lat"], P[a]["lon"], P[b]["lat"], P[b]["lon"]))
        h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
        return 6371 * 2 * math.asin(math.sqrt(h)) * factor

    fares, missing = [], set()                       # (route, horizon, ca, cb, eur_per_km, fare)
    for sheet, hz in (("Short-Term", "short"), ("Mid-Term", "mid"), ("Long-Term", "long")):
        df, route, a, b = sheets[sheet], None, None, None
        for i in range(3, len(df)):
            r = df.iloc[i]
            if pd.notna(r[1]) and str(r[1]).strip().split(".")[0].isdigit():
                route, o, d = int(float(r[1])), r[2], r[3]
                a, b = known.get(norm(o)), known.get(norm(d))
                missing.update(x for x, y in ((o, a), (d, b)) if not y)
            try:
                fare = float(r[9])
            except (TypeError, ValueError):
                continue
            if route is None or not a or not b or a == b or math.isnan(fare):
                continue
            fares.append((route, hz, P[a]["country"], P[b]["country"], fare / km(a, b), fare))
    ahead = [f for f in fares if f[1] in ("mid", "long")]
    med = lambda xs: round(st.median(xs), 4) if xs else None
    dom = lambda cs: [f[4] for f in ahead if f[2] == f[3] and f[2] in cs]
    xb = lambda cs: [f[4] for f in ahead if f[2] != f[3] and (f[2] in cs or f[3] in cs)]
    countries = {}
    for c in sorted({f[2] for f in ahead} | {f[3] for f in ahead}):
        d, x = dom({c}), xb({c})
        e = {}
        if len(d) >= MIN:
            e.update(domestic=med(d), n_domestic=len(d))
        if len(x) >= MIN:
            e.update(cross_border=med(x), n_cross_border=len(x))
        if e:
            countries[c] = e
    regions = {}
    for name, cs in REGIONS.items():
        cs = set(cs.split())
        d, x = dom(cs), xb(cs)
        regions[name] = {"countries": " ".join(sorted(cs)), "domestic": med(d) if len(d) >= MIN else None, "n_domestic": len(d),
                         "cross_border": med(x) if len(x) >= MIN else None, "n_cross_border": len(x)}
    alld, allx, allv = dom(set(c for c in countries) | {f[2] for f in ahead}), [f[4] for f in ahead if f[2] != f[3]], [f[4] for f in ahead]
    q = st.quantiles(allv, n=4)
    by = {}
    for f in fares:
        by.setdefault(f[0], {}).setdefault(f[1], []).append(f[5])
    soon = [st.median(v["short"]) / st.median(v["mid"]) for v in by.values() if "short" in v and "mid" in v]
    out = {
        "source": "Greenpeace CEE, Ticket prices of planes vs trains - a Europe-wide analysis (Aug 2025), datasheet; "
                  "cheapest train fares found, 142 routes x 9 travel dates",
        "credit": "Greenpeace's 2025 Europe-wide study of plane and train fares",
        "url": URL,
        "generated": dt.date.today().isoformat(), "by": "fares_from_greenpeace.py (do not edit by hand)",
        "fares_used": len(ahead), "routes_used": len({f[0] for f in ahead}), "places_not_in_our_data": sorted(missing),
        "all": {"domestic": med([f[4] for f in ahead if f[2] == f[3]]), "cross_border": med(allx)},
        "low": round(q[0] / st.median(allv), 2), "high": round(q[2] / st.median(allv), 2),
        "soon_days": 7, "soon_factor": round(st.median(soon), 2), "soon_routes": len(soon),
        "regions": regions, "countries": countries,
    }
    head = "# Separate-ticket rates (EUR per km on our distances) for the trip planner - GENERATED by fares_from_greenpeace.py\n"
    (ROOT / "data" / "fares_rates.yaml").write_text(head + yaml.safe_dump(out, sort_keys=False, allow_unicode=True, width=120))
    print(f"data/fares_rates.yaml: {len(countries)} countries, {out['fares_used']} fares on {out['routes_used']} routes; "
          f"all domestic {out['all']['domestic']}, cross-border {out['all']['cross_border']}; low x{out['low']}, high x{out['high']}; "
          f"soon x{out['soon_factor']}")


if __name__ == "__main__":
    main()
