"""Do the stored journeys agree with the route tables the weekly build committed (out/routes*.md)?
Door-to-door minutes for each map's main start, without night trains, and the other start time. Only a table made
for the study's own Tuesday can be compared; a table of another week is named and left out."""
import datetime as dt
import glob
import sys

from lib import PLACES, read_batch, REPO, TUE
import whats_changed as wc           # of the repository: common.py has put it on the path

P, F, steps = read_batch()
OWN = {"Helsinki": (1020, 300), "Stockholm": (960, 360), "Copenhagen": (360, 960)}
tot = bad = 0
for fn in sorted(glob.glob(str(REPO / "out/routes*.md"))):
    m = wc.parse(open(fn, encoding="utf-8").read()); o = m["origin"]
    if (o, TUE, 1) not in P:
        print(o, "- not computed yet"); continue
    if m["date"] != dt.date.fromisoformat(TUE):
        print(f"{o}: its table is for {m['date']}, not for {TUE} - another week's build, not compared"); continue
    tot0, bad0 = tot, bad
    main, other = OWN.get(o, (360, 1020))
    for mode, tab in m["modes"].items():
        lab = tab["label"]
        for cap, want in tab["times"].items():
            if cap not in PLACES or not PLACES[cap].get("capital"):
                continue
            if mode == "main":
                r = F[(o, TUE, 1, main)].get(cap)
            elif mode == "nonight":
                r = F[(o, TUE, 0, main)].get(cap)
            else:                      # the other start: later than main -> as found; earlier -> latest departure for the first arrival
                if other > main:
                    r = F[(o, TUE, 1, other)].get(cap)
                else:
                    prs = [p for p in P[(o, TUE, 1)].get(cap, []) if p[0] >= other]
                    r = prs[0] if prs else None
                    base = F[(o, TUE, 1, main)].get(cap)
                    if r and base and r[1] >= base[1]:
                        r = base       # leaving early does not arrive sooner: the map keeps the default journey
            got = None if r is None else r[1] - r[0] - r[2]
            tot += 1
            if got != want:
                bad += 1
                if bad <= 12: print(f"  DIFF {o} {lab} -> {cap}: table {want} min, batch {got}")
    print(f"{o}: {(tot - tot0) - (bad - bad0)} of {tot - tot0} door-to-door times identical")
print(f"\n{tot - bad} of {tot} door-to-door times identical to the committed route tables of {TUE}")
sys.exit(1 if bad else 0)
