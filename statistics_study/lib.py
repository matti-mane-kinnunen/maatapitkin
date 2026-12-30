"""Reading the batch output and taking a journey apart. Used by check_routes.py and stats.py."""
import datetime as dt
import functools
import glob
import json

from common import DAY, OUT, REPO, Router, fmt_clock, geo, network, overnight, same_data, utc_offset

__all__ = ["DAY", "OUT", "REPO", "Router", "fmt_clock", "overnight", "NET", "WARN", "LEGS", "PLACES", "CAPS", "MAPS", "TUE",
           "DATES", "DAYNAME", "off", "km", "read_batch", "LATER", "PATCHED", "CATS", "take_apart", "fmt"]

NET, WARN = network()
LEGS, PLACES = NET.legs, NET.places
CAPS = [p for p, v in PLACES.items() if v.get("capital")]
MAPS = ["Helsinki", "Stockholm", "Copenhagen", "London", "Berlin", "Paris", "Rome", "Hamburg"]
TUE = "2027-01-12"
DATES = ["2027-01-12", "2027-01-15", "2027-01-16", "2027-01-17"]
DAYNAME = {"2027-01-12": "Tue", "2027-01-15": "Fri", "2027-01-16": "Sat", "2027-01-17": "Sun"}

@functools.lru_cache(maxsize=None)
def off(place: str, date_iso: str) -> int:
    """Minutes ahead of UTC at a place on a date (noon)."""
    return utc_offset(PLACES[place], dt.date.fromisoformat(date_iso), 720)

def km(a: str, b: str) -> float:
    return geo.km_places(PLACES[a], PLACES[b])

def read_batch(pattern=str(OUT / "batch*.jsonl"), patch=str(OUT / "patch*.jsonl")):
    """P[(origin, date, nt)][dest] = [[dep, arr, shift, changes, hotel nights, flat legs], ...]
       F[(origin, date, nt, start)][dest] = [dep, arr, shift, changes, hotel nights, flat legs]
    With the second pass (patch.cjs) applied to Tuesday: a last pair that a departure after Tuesday matches is
    dropped; LATER[(origin, nt)][dest] is the first journey after Tuesday for a destination left with none."""
    ok, why = same_data()
    if not ok:
        raise SystemExit(why)
    P, F, steps = {}, {}, {}
    LATER.clear()
    for fn in sorted(glob.glob(pattern)):
        for line in open(fn):
            if not line.endswith("\n"):
                continue                      # a line still being written
            r = json.loads(line)
            if r["k"] == "P":
                P[(r["o"], r["date"], r["nt"])] = r["d"]; steps[(r["o"], r["date"], r["nt"])] = r["steps"]
            else:
                F[(r["o"], r["date"], r["nt"], r["s"])] = r["d"]
    for fn in sorted(glob.glob(patch)):
        for line in open(fn):
            if not line.endswith("\n"):
                continue
            r = json.loads(line)
            block = P.get((r["o"], TUE, r["nt"]))
            if block is None:
                continue
            for d in r["dominated"]:
                if block.get(d):
                    block[d] = block[d][:-1]
            LATER[(r["o"], r["nt"])] = r["later"]
            PATCHED.add((r["o"], r["nt"]))
    return P, F, steps

LATER, PATCHED = {}, set()
CATS = ["train_day", "train_night", "ferry_day", "ferry_night", "bus_day", "bus_night", "local", "wait", "hotel"]

def take_apart(date_iso: str, rec) -> dict:
    """A journey record -> minutes per kind of time, the places passed, the hotel stays, the waits.
    Riding time is true time: a leg's clock time less the time-zone step between its two ends."""
    dep, arr, shift, changes, hotel_nights, flat = rec
    d0 = dt.date.fromisoformat(date_iso)
    mins = dict.fromkeys(CATS, 0)
    legs, stays, waits, path = [], [], [], []
    prev_arr, prev_leg, nob = None, None, 0
    for k in range(0, len(flat), 3):
        idx, ldep, nb = flat[k], flat[k + 1], flat[k + 2]
        leg = LEGS[idx]
        larr = ldep + leg.duration
        day_dep = (d0 + dt.timedelta(days=ldep // DAY)).isoformat()
        day_arr = (d0 + dt.timedelta(days=larr // DAY)).isoformat()
        true = leg.duration - (off(leg.to, day_arr) - off(leg.frm, day_dep))
        cat = "local" if leg.mode == "local" else f"{leg.mode}_{'night' if leg.night else 'day'}"
        mins[cat] += true
        if leg.night:
            nob += 1
        if prev_arr is not None:
            gap = ldep - prev_arr
            if nb:
                mins["hotel"] += gap; stays.append((leg.frm, nb, gap, prev_leg.idx, idx))
            else:
                mins["wait"] += gap
                if gap > 0 or leg.service != prev_leg.service:
                    waits.append((leg.frm, gap, prev_leg.idx, idx))
        else:
            path.append(leg.frm)
        path.append(leg.to)
        legs.append((idx, ldep, larr))
        prev_arr, prev_leg = larr, leg
    d2d = arr - dep - shift
    assert sum(mins.values()) == d2d, (sum(mins.values()), d2d, rec[:5])
    return {"dep": dep, "arr": arr, "shift": shift, "d2d": d2d, "changes": changes, "hotel_nights": hotel_nights,
            "nights_on_board": nob, "mins": mins, "legs": legs, "stays": stays, "waits": waits, "path": path}

def fmt(m):
    return f"{int(m) // 60} h {int(m) % 60:02d}"
