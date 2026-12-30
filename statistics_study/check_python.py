"""A second check, straight against the project's Python router (src/journeys.py Router.search): arrival,
changes and hotel nights at every capital, for a handful of origins, start times and night-train settings."""
import datetime as dt
import time

from lib import CAPS, NET, read_batch, Router, TUE

P, F, steps = read_batch()
cases = [("Berlin", TUE, 1, 360), ("Rome", TUE, 0, 1020), ("Sofia", TUE, 1, 360), ("Lisbon", TUE, 1, 1020), ("Vatican", "2027-01-16", 1, 360), ("Tunis", "2027-01-15", 0, 1020)]
tot = bad = 0
for o, date, nt, s in cases:
    t0 = time.time()
    r = Router(NET, dt.date.fromisoformat(date), night_trains=bool(nt))
    best = r.search(o, s, "fastest")
    for d in CAPS:
        if d == o:
            continue
        mine = F[(o, date, nt, s)].get(d)
        ref = r._lab[best[d]] if d in best else None          # (changes, hotel nights, arrival)
        tot += 1
        if (ref is None) != (mine is None) or (ref is not None and (ref[2] != mine[1])):
            bad += 1; print("  DIFF", o, d, date, nt, s, "python", ref, "batch", mine and mine[:5])
        elif ref is not None:
            j = r.journey(d)
            hn = sum(x["nights"] for x in j if x["kind"] == "stay"); ch = sum(1 for x in j if x["kind"] in ("change", "stay"))
            if (ch, hn) != (mine[3], mine[4]):
                bad += 1; print("  DIFF changes/hotel", o, d, (ch, hn), mine[3:5])
    print(f"{o} {date} nt={nt} start {s}: checked in {time.time() - t0:.0f} s, differences so far {bad}")
print(f"{tot - bad} of {tot} journeys the same as the Python router (arrival, changes, hotel nights)")
