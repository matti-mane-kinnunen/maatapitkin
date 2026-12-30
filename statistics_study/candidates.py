"""Which connections to test? The scenario lists for whatif.cjs.

Removal (what the network has):
  R1  every connection with a night train that the baseline journeys ride: its night trains taken away
  R2  the 40 connections most ridden by the baseline journeys: all their trains taken away
Addition (what it does not have) - candidates first screened roughly, the best then worked out properly:
  A1  missing direct links: two places 50-500 km apart with no direct connection in the data.
      Assumed service: every two hours 06:00-20:00 both ways, at 90 km/h over 1.3 x the straight line;
      where the straight line is mostly sea, a ferry twice a day at 35 km/h over 1.15 x the line.
  A2  more departures: connections before which the baseline journeys wait longest.
      Assumed: a departure every hour 05:00-23:00 both ways at the fastest time the data has.
  A3  new night trains: capitals and hubs 450-900 km apart with no night train between them.
      Assumed: leaves 21:30 both ways every day, 80 km/h over 1.3 x the line, at least 9.5 hours.
  A4  a few named projects, with travel times assumed by hand (see NAMED).
Baseline = ready at 06:00 and at 17:00 on Tue 12.1.2027 in each capital, night trains allowed.
"""
import collections
import glob
import json
import math

import numpy as np

from lib import CAPS, DAY, km, LEGS, off, OUT, overnight, PLACES, read_batch, REPO, take_apart, TUE

P, F, STEPS = read_batch()
NAMES = list(PLACES)
IDX = {n: i for i, n in enumerate(NAMES)}
N = len(NAMES)
OFF = np.array([off(n, TUE) for n in NAMES])
KM = np.array([[km(a, b) for b in NAMES] for a in NAMES])

# --- what the data has ---------------------------------------------------------------------------------
direct = collections.defaultdict(list)            # (a, b) directed -> legs
for l in LEGS:
    direct[(l.frm, l.to)].append(l)
und = {tuple(sorted(k)) for k in direct}
night_train_pairs = {tuple(sorted(k)) for k, v in direct.items() if any(x.night and x.mode != "ferry" for x in v)}

# --- land or sea? the basemap's country outlines (Natural Earth 1:110m - rough) ---------------------------
base = json.load(open(REPO / "data/basemap.geojson"))
POLYS = []
for ft in base["features"]:
    g = ft["geometry"]
    for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
        ring = poly[0]
        xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
        POLYS.append((min(xs), max(xs), min(ys), max(ys), ring))


def on_land(lon, lat):
    for x0, x1, y0, y1, ring in POLYS:
        if not (x0 <= lon <= x1 and y0 <= lat <= y1):
            continue
        inside = False
        j = len(ring) - 1
        for i in range(len(ring)):
            xi, yi = ring[i][0], ring[i][1]; xj, yj = ring[j][0], ring[j][1]
            if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
                inside = not inside
            j = i
        if inside:
            return True
    return False


def sea_share(a, b, n=21):
    """Share of the straight line between two places that is not on land (points 1..n-1 of n)."""
    pa, pb = PLACES[a], PLACES[b]
    pts = [(pa["lon"] + (pb["lon"] - pa["lon"]) * k / n, pa["lat"] + (pb["lat"] - pa["lat"]) * k / n) for k in range(1, n)]
    return sum(0 if on_land(x, y) else 1 for x, y in pts) / len(pts)


# --- the synthetic services ------------------------------------------------------------------------------
def slots(a, b, deps, true_minutes):
    """[[dep, arr, clock duration], ...] for a -> b; clock duration = true time + the time-zone step."""
    dur = true_minutes + int(OFF[IDX[b]] - OFF[IDX[a]])
    return [[d, (d + dur) % DAY, dur] for d in deps]


def day_link(a, b, sea):
    if sea:
        t = max(60, round(KM[IDX[a], IDX[b]] * 1.15 / 35 * 60)); deps = [480, 1200]; mode = "ferry"
    else:
        t = max(30, round(KM[IDX[a], IDX[b]] * 1.3 / 90 * 60)); deps = list(range(360, 1201, 120)); mode = "train"
    legs = []
    for x, y in ((a, b), (b, a)):
        for sl in slots(x, y, deps, t):
            legs.append({"frm": x, "to": y, "mode": mode, "night": bool(overnight(sl[0], sl[2])), "service": f"WHATIF {x}-{y}", "slots": [sl]})
    return legs, t, deps, mode


def night_link(a, b):
    t = max(570, round(KM[IDX[a], IDX[b]] * 1.3 / 80 * 60))
    legs = [{"frm": x, "to": y, "mode": "train", "night": True, "service": f"WHATIF NIGHT {x}-{y}", "slots": slots(x, y, [1290], t)}
            for x, y in ((a, b), (b, a))]
    return legs, t


def more_departures(a, b):
    """Hourly 05:00-23:00 at the fastest time the data has (ferries: every day at 09:00 and 21:00).
    None for a connection that already has ten or more departures a day each way."""
    legs, info = [], {}
    for x, y in ((a, b), (b, a)):
        have = [l for l in direct.get((x, y), []) if l.timed and not l.alternative]
        if not have:
            continue
        day = [l for l in have if not l.night] or have
        best = min(day, key=lambda l: l.duration)
        now = len({l.dep for l in have})
        ferry = best.mode == "ferry"
        deps = [540, 1260] if ferry else list(range(300, 1381, 60))
        legs.append({"frm": x, "to": y, "mode": best.mode, "night": False, "service": f"WHATIF {x}-{y}",
                     "slots": [[d, (d + best.duration) % DAY, best.duration] for d in deps]})
        for lg in legs[-1:]:
            lg["slots"] = [sl for sl in lg["slots"]]
        info[f"{x}->{y}"] = {"minutes": best.duration, "departures_now": now, "assumed_per_day": len(deps), "mode": best.mode}
    if not legs or all(v["departures_now"] >= 10 for v in info.values()):
        return None, info
    return legs, info


# --- screening with the all-places table (allpairs.cjs) ---------------------------------------------------
T = np.full((N, N), np.nan); A = {360: np.full((N, N), np.nan), 1020: np.full((N, N), np.nan)}
for line in open(OUT / "allpairs.jsonl"):
    r = json.loads(line); i = IDX[r["o"]]
    t = np.array(r["t"], dtype=float); t[t < 0] = np.nan; T[i] = t
    for s in (360, 1020):
        a = np.array(r[f"a{s}"], dtype=float); a[a < 0] = np.nan; A[s][i] = a
CAPI = np.array([IDX[c] for c in CAPS])


HUB = {}                                             # hub -> {ready minute: arrivals at the capitals}
for fn in sorted(glob.glob(str(OUT / "hubarr*.jsonl"))):
    for line in open(fn):
        r = json.loads(line)
        HUB[r["o"]] = {int(k): np.where(np.array(v, dtype=float) < 0, np.nan, np.array(v, dtype=float)) for k, v in r["h"].items()}
TC = T[np.ix_(CAPI, CAPI)]                           # capital to capital, shortest time the network knows


def screen_day(a, b, true_minutes, change=20):
    """Rough minutes gained over all pairs of capitals if a <-> b took `true_minutes`: for each pair, the
    shortest time today against 'to a as today + the link + on from b as today' - times only, no timetable."""
    gain = 0.0
    for x, y in ((IDX[a], IDX[b]), (IDX[b], IDX[a])):
        to_x = np.where(CAPI == x, 0.0, T[CAPI, x] + change)
        from_y = np.where(CAPI == y, 0.0, T[y, CAPI] + change)
        g = TC - (to_x[:, None] + true_minutes + from_y[None, :])
        g[np.isnan(g)] = 0; g[g < 0] = 0
        np.fill_diagonal(g, 0)
        gain += g.sum()
    return gain


def screen_night(a, b, dep, true_minutes):
    """Rough minutes gained over all pairs of capitals and both start times if a night train left a (and b)
    at `dep` every evening: reach a as today, sleep on the train, go on from b as the network does in the
    morning (arrivals from b when ready at the next full hour, HUB; past noon: the shortest time known)."""
    gain = 0.0
    for x, y in ((a, b), (b, a)):
        ix, iy = IDX[x], IDX[y]
        for s in (360, 1020):
            ready = A[s][CAPI, ix] + 20
            ready[CAPI == ix] = s
            day = np.floor(ready / DAY); clk = ready - day * DAY
            dep_abs = np.where(clk <= dep, day, day + 1) * DAY + dep
            at_y = dep_abs + true_minutes + (OFF[iy] - OFF[ix])
            rb = at_y + 20
            dayb = np.floor(rb / DAY); clkb = rb - dayb * DAY
            slot = np.clip(np.ceil(clkb / 60) * 60, 300, None)
            est = np.full((len(CAPI), len(CAPI)), np.nan)
            for o in range(len(CAPI)):
                if np.isnan(slot[o]):
                    continue
                if slot[o] <= 720 and y in HUB:
                    est[o] = dayb[o] * DAY + HUB[y][int(slot[o])]
                else:
                    est[o] = rb[o] + T[iy, CAPI] + (OFF[CAPI] - OFF[iy])
            est[:, CAPI == iy] = at_y[:, None]
            g = A[s][np.ix_(CAPI, CAPI)] - est
            g[np.isnan(g)] = 0; g[g < 0] = 0
            np.fill_diagonal(g, 0)
            gain += g.sum()
    return gain / 2


def run():
    scen, info = [], {}

    # R1 / R2 - from the baseline journeys (as found when ready at 06:00 / 17:00)
    use, use_nt, wait_before = collections.Counter(), collections.Counter(), collections.Counter()
    for o in CAPS:
        for s in (360, 1020):
            for d, r in F[(o, TUE, 1, s)].items():
                j = take_apart(TUE, r)
                seen = set()
                for idx, dep, arr in j["legs"]:
                    l = LEGS[idx]; k = tuple(sorted((l.frm, l.to)))
                    if k not in seen:
                        seen.add(k); use[k] += 1
                        if l.night and l.mode != "ferry":
                            use_nt[k] += 1
                for place, nights, gap, prev, nxt in j["stays"]:
                    wait_before[tuple(sorted((LEGS[nxt].frm, LEGS[nxt].to)))] += gap
                for place, gap, prev, nxt in j["waits"]:
                    if gap > 60:
                        wait_before[tuple(sorted((LEGS[nxt].frm, LEGS[nxt].to)))] += gap - 20
    for k, n in use_nt.most_common():
        sid = f"R1|{k[0]}|{k[1]}"
        scen.append({"id": sid, "remove": {"pairs": [list(k)], "what": "night_train"}})
        info[sid] = {"kind": "night train removed", "a": k[0], "b": k[1], "km": round(KM[IDX[k[0]], IDX[k[1]]]), "journeys_using": n}
    for k, n in use.most_common(40):
        sid = f"R2|{k[0]}|{k[1]}"
        scen.append({"id": sid, "remove": {"pairs": [list(k)], "what": "all"}})
        info[sid] = {"kind": "connection removed", "a": k[0], "b": k[1], "km": round(KM[IDX[k[0]], IDX[k[1]]]), "journeys_using": n,
                     "modes": ", ".join(sorted({l.mode for l in direct.get(k, []) + direct.get((k[1], k[0]), [])}))}

    # A2 - more departures where journeys wait longest
    n2 = 0
    for k, w in wait_before.most_common(80):
        legs, inf = more_departures(*k)
        if not legs:
            continue
        n2 += 1
        if n2 > 30:
            break
        sid = f"A2|{k[0]}|{k[1]}"
        scen.append({"id": sid, "add": legs})
        info[sid] = {"kind": "more departures", "a": k[0], "b": k[1], "km": round(KM[IDX[k[0]], IDX[k[1]]]),
                     "waited_hours_today": round(w / 60), "detail": inf,
                     "mode": "/".join(sorted({v["mode"] for v in inf.values()})),
                     "departures_now": "/".join(str(v["departures_now"]) for v in inf.values()),
                     "assumed_minutes": min(v["minutes"] for v in inf.values())}

    # A1 - missing direct links, screened
    cands = []
    for i in range(N):
        for j2 in range(i + 1, N):
            a, b = NAMES[i], NAMES[j2]
            d = KM[i, j2]
            if not (50 <= d <= 500) or tuple(sorted((a, b))) in und:
                continue
            if "Vatican" in (a, b):
                continue
            cands.append((a, b, d))
    print("A1 candidates before screening:", len(cands))
    scored = []
    for a, b, d in cands:
        sea = sea_share(a, b)
        is_sea = sea >= 0.4
        if 0.15 <= sea < 0.4:                              # a coast in the way: neither a train nor a ferry line
            continue
        legs, t, deps, mode = day_link(a, b, is_sea)
        today = np.nanmin([T[IDX[a], IDX[b]], T[IDX[b], IDX[a]]]) if not (math.isnan(T[IDX[a], IDX[b]]) and math.isnan(T[IDX[b], IDX[a]])) else float("inf")
        if t > today - 30:                                 # the link must beat today's time between its ends by half an hour
            continue
        g = screen_day(a, b, t, change=45 if is_sea else 20)
        if g > 0:
            scored.append((g, a, b, d, sea, is_sea, t, mode))
    scored.sort(reverse=True)
    print("A1 with any rough gain:", len(scored))
    info["_screen_A1"] = [{"a": a, "b": b, "km": round(d), "sea_share": round(sea, 2), "rough_hours": round(g / 60)} for g, a, b, d, sea, is_sea, t, mode in scored[:150]]
    picked, per_place = [], collections.Counter()
    for g, a, b, d, sea, is_sea, t, mode in scored:
        if per_place[a] >= 3 or per_place[b] >= 3:          # not forty variations around one gap
            continue
        picked.append((g, a, b, d, sea, is_sea, t, mode)); per_place[a] += 1; per_place[b] += 1
        if len(picked) >= 45:
            break
    for g, a, b, d, sea, is_sea, t, mode in picked:
        legs, t, deps, mode = day_link(a, b, is_sea)
        sid = f"A1|{a}|{b}"
        scen.append({"id": sid, "add": legs})
        tab = T[IDX[a], IDX[b]]; tba = T[IDX[b], IDX[a]]
        info[sid] = {"kind": "new ferry" if is_sea else "new direct train", "a": a, "b": b, "km": round(d), "sea_share": round(sea, 2),
                     "assumed_minutes": t, "departures_per_day": len(deps), "screen_hours": round(g / 60),
                     "today_minutes": None if (math.isnan(tab) and math.isnan(tba)) else int(np.nanmin([tab, tba]))}

    # A3 - new night trains between capitals and hubs
    hubs = json.load(open(OUT / "hubs.json"))     # capitals and the 45 places most passed through
    nscored = []
    for i, a in enumerate(hubs):
        for b in hubs[i + 1:]:
            d = KM[IDX[a], IDX[b]]
            if not (450 <= d <= 900) or tuple(sorted((a, b))) in night_train_pairs or sea_share(a, b) >= 0.15:
                continue
            legs, t = night_link(a, b)
            g = screen_night(a, b, 1290, t)
            if g > 0:
                nscored.append((g, a, b, d, t))
    nscored.sort(reverse=True)
    print("A3 candidates with any rough gain:", len(nscored), "of hubs", len(hubs))
    info["_screen_A3"] = [{"a": a, "b": b, "km": round(d), "rough_hours": round(g / 60)} for g, a, b, d, t in nscored[:100]]
    per_place = collections.Counter(); n3 = 0
    for g, a, b, d, t in nscored:
        if per_place[a] >= 3 or per_place[b] >= 3:
            continue
        per_place[a] += 1; per_place[b] += 1; n3 += 1
        legs, t = night_link(a, b)
        sid = f"A3|{a}|{b}"
        scen.append({"id": sid, "add": legs})
        tab = T[IDX[a], IDX[b]]
        info[sid] = {"kind": "new night train", "a": a, "b": b, "km": round(d), "assumed_minutes": t, "screen_hours": round(g / 60),
                     "today_minutes": None if math.isnan(tab) else int(tab),
                     "has_direct_day_train": 1 if tuple(sorted((a, b))) in und else 0}
        if n3 >= 30:
            break

    # A4 - named projects; the times are assumptions written here by hand
    for sid, label, basis, links in NAMED:
        legs = []
        for a, b, minutes, every in links:
            deps = list(range(360, 1201, every))
            for x, y in ((a, b), (b, a)):
                for sl in slots(x, y, deps, minutes):
                    legs.append({"frm": x, "to": y, "mode": "train", "night": False, "service": f"WHATIF {x}-{y}", "slots": [sl]})
        scen.append({"id": sid, "add": legs})
        info[sid] = {"kind": "named project", "label": label, "basis": basis,
                     "assumed": "; ".join(f"{a}–{b} {m // 60} h {m % 60:02d}, every {e // 60} h" for a, b, m, e in links)}
    json.dump(scen, open(OUT / "scenarios.json", "w"), ensure_ascii=False)
    json.dump(info, open(OUT / "scenario_info.json", "w"), ensure_ascii=False, indent=1)
    print("scenarios:", collections.Counter(s["id"].split("|")[0] for s in scen))


# (id, label, where the times come from, [(a, b, minutes, a departure every N minutes 06:00-20:00), ...])
NAMED = [
    ("A4|fehmarn", "Fehmarnbelt tunnel: Hamburg – Copenhagen in 2 h 30",
     "Femern A/S fact sheet (June 2026): Hamburg - Copenhagen 2 1/2 hours in future; a train every 2 h is assumed",
     [("Hamburg", "Copenhagen", 150, 120)]),
    ("A4|railbaltica", "Rail Baltica: Tallinn – Riga – Vilnius – Warsaw",
     "railbaltica.org: Tallinn - Riga 1:42, Riga - Vilnius 1:54, Tallinn - Vilnius 3:38; its service plan: Tallinn - Warsaw 6:30, "
     "Vilnius - Warsaw 3:52, capitals joined every 2 h, Tallinn - Warsaw 4 a day; Riga - Warsaw 4:45 is derived",
     [("Tallinn", "Riga", 102, 120), ("Riga", "Vilnius", 114, 120), ("Tallinn", "Vilnius", 218, 240),
      ("Tallinn", "Warsaw", 390, 240), ("Riga", "Warsaw", 285, 240), ("Vilnius", "Warsaw", 232, 120)]),
    ("A4|lyon-turin", "Lyon – Turin base tunnel: Lyon – Torino 1 h 47, Paris – Milan 4 h 30",
     "FS Italiane: Turin - Lyon 1 h 47 without stops, Milan - Paris 4 1/2 hours; frequencies assumed (every 2 h, every 4 h)",
     [("Lyon", "Torino", 107, 120), ("Paris", "Milan", 270, 240)]),
    ("A4|brenner", "Brenner base tunnel: Munich – Verona in 3 h",
     "press reports of the target: about 3 hours (some say 2 1/2) instead of about 5; a train every 2 h is assumed",
     [("Munich", "Verona", 180, 120)]),
    ("A4|helsinki-tallinn-tunnel", "A Helsinki – Tallinn tunnel: 30 minutes, every hour",
     "no project: time and frequency are an assumption",
     [("Helsinki", "Tallinn", 30, 60)]),
    ("A4|lisbon-madrid", "A direct Lisbon – Madrid day train: 6 h, every 4 h",
     "no such train: time and frequency are an assumption",
     [("Lisbon", "Madrid", 360, 240)]),
]

if __name__ == "__main__":
    missing = [p for sid, lab, basis, links in NAMED for a, b, m, e in links for p in (a, b) if p not in PLACES]
    assert not missing, missing
    run()
