"""Statistics from the Maata pitkin network: night trains, time budget, hubs, reach, history.

Input: out/batch*.jsonl (batch.cjs: journeys from every capital and Hamburg, worked out with the project's
routing rules), data/legs.yaml and data/places.yaml of the repository, out/history.json (history.py),
out/whatif_*.jsonl (whatif.cjs). Output: out/stats/<name>.json, each {rows, meta}.

Travel day: Tue 12.1.2027 (the week the timetable data was looked up for).
"The shortest journey of the day": among all departures on that day, the journey with the least time from
first departure to arrival (door to door, corrected for time zones).
"""
import collections
import glob
import inspect
import json
import os
import statistics as st
import sys
from math import fsum          # sums of decimals: the same in every Python version (plain sum() changed in 3.12)

from lib import CAPS, DATES, DAY, DAYNAME, fmt_clock, km, LATER, LEGS, MAPS, PATCHED, PLACES, read_batch, REPO, take_apart, TUE
from lib import OUT as STUDY_OUT

OUT = sys.argv[1] if len(sys.argv) > 1 else str(STUDY_OUT / "stats")     # python3 stats.py [another folder for the tables]
os.makedirs(OUT, exist_ok=True)
P, F, STEPS = read_batch()
ORIGINS = [o for o in MAPS + sorted(c for c in CAPS if c not in MAPS) if (o, TUE, 1) in P and (o, TUE, 0) in P]
assert all((o, nt) in PATCHED for o in ORIGINS for nt in (1, 0)), "run patch.cjs first"
CAP_ORIGINS = [o for o in ORIGINS if o in CAPS]
WAKE = (360, 1320)            # 06:00 - 22:00: the hours of the day one would rather not spend travelling


def h(mins, nd=1):
    return None if mins is None else round(mins / 60, nd)


def rd(x, nd=2):
    return None if x is None else round(x, nd)


def med(xs):
    xs = [x for x in xs if x is not None]
    return st.median(xs) if xs else None


def mean(xs):
    xs = [x for x in xs if x is not None]
    return fsum(xs) / len(xs) if xs else None


def waking(dep, arr):
    """Minutes of [dep, arr) that fall between 06:00 and 22:00 (router clock)."""
    tot = 0
    for d in range(dep // DAY, arr // DAY + 1):
        tot += max(0, min(arr, d * DAY + WAKE[1]) - max(dep, d * DAY + WAKE[0]))
    return tot


def shortest(o, nt, date=TUE):
    """dest -> the shortest journey of the day (taken apart), and the fewest waking minutes among the day's journeys."""
    out = {}
    for d, pairs in P[(o, date, nt)].items():
        if not pairs:                      # nothing worth taking leaves on Tuesday: the first journey after it
            lt = LATER.get((o, nt), {}).get(d)
            if not lt:
                continue
            pairs = [lt]
        best = min(pairs, key=lambda p: (p[1] - p[0] - p[2], p[0]))
        j = take_apart(date, best)
        j["waking"] = min(waking(p[0], p[1]) for p in pairs)
        j["n_pairs"] = len(pairs)
        j["leaves_day"] = best[0] // DAY    # 0 = Tuesday
        out[d] = j
    return out


BEST = {(o, nt): shortest(o, nt) for o in ORIGINS for nt in (1, 0)}


def night_trains_in(j):
    return sum(1 for idx, _, _ in j["legs"] if LEGS[idx].night and LEGS[idx].mode != "ferry")


def night_ferries_in(j):
    return sum(1 for idx, _, _ in j["legs"] if LEGS[idx].night and LEGS[idx].mode == "ferry")


def comp6(j):
    """Minutes in six kinds: day train, night train, ferry, bus (and the Rome metro), waiting, hotel."""
    m = j["mins"]
    return {"train": m["train_day"], "night_train": m["train_night"], "ferry": m["ferry_day"] + m["ferry_night"],
            "bus": m["bus_day"] + m["bus_night"] + m["local"], "wait": m["wait"], "hotel": m["hotel"]}


KINDS = ["train", "night_train", "ferry", "bus", "wait", "hotel"]
NKIND = {}                    # (origin, dest) -> hours by kind without night trains (kept out of the od table)


# --- one row per pair of cities ------------------------------------------------------------------------
def table_od():
    rows = []
    for o in ORIGINS:
        y, n = BEST[(o, 1)], BEST[(o, 0)]
        for d in CAPS:
            if d == o:
                continue
            jy, jn = y.get(d), n.get(d)
            r = {"origin": o, "dest": d, "capital_origin": 1 if o in CAPS else 0, "km": round(km(o, d))}
            if jy:
                c = comp6(jy)
                r.update(h_with=h(jy["d2d"], 2), dep_with=fmt_clock(jy["dep"]), changes_with=jy["changes"],
                         night_trains=night_trains_in(jy), night_ferries=night_ferries_in(jy),
                         hotel_with=jy["hotel_nights"], kmh=round(km(o, d) / (jy["d2d"] / 60), 1),
                         wake_with=h(jy["waking"], 2), via=" – ".join(jy["path"][1:-1]),
                         leaves=["Tue", "Wed", "Thu", "Fri", "Sat", "Sun", "Mon"][jy["leaves_day"] % 7],
                         **{f"w_{k}": h(c[k], 2) for k in KINDS})
            if jn:
                c = comp6(jn)
                r.update(h_without=h(jn["d2d"], 2), dep_without=fmt_clock(jn["dep"]), changes_without=jn["changes"],
                         hotel_without=jn["hotel_nights"], wake_without=h(jn["waking"], 2))
                NKIND[(o, d)] = {k: c[k] / 60 for k in KINDS}
            if jy and jn:
                r["saved_h"] = h(jn["d2d"] - jy["d2d"], 2)
                r["saved_pct"] = round(100 * (jn["d2d"] - jy["d2d"]) / jn["d2d"], 1)
                r["wake_saved_h"] = h(jn["waking"] - jy["waking"], 2)
            for s, lab in ((360, "06"), (1020, "17")):
                a1, a0 = F[(o, TUE, 1, s)].get(d), F[(o, TUE, 0, s)].get(d)
                if a1:
                    r[f"ready{lab}_with"] = h(a1[1] - a1[2] - s, 2)
                if a1 and a0:
                    r[f"late{lab}_h"] = h(a0[1] - a1[1], 2)
            rows.append(r)
    return rows


def kind_h(r, pre, k):
    """Hours of one kind in a row of the od table: with night trains from the row, without from NKIND."""
    return r.get(f"w_{k}", 0) if pre == "w" else NKIND.get((r["origin"], r["dest"]), {}).get(k, 0)


# --- one row per starting city -------------------------------------------------------------------------
def table_origins(od):
    rows = []
    by = collections.defaultdict(list)
    for r in od:
        by[r["origin"]].append(r)
    for o in ORIGINS:
        rs = by[o]
        both = [r for r in rs if "saved_h" in r]
        w = [r["h_with"] for r in rs if "h_with" in r]
        wo = [r["h_without"] for r in rs if "h_without" in r]
        sav = [r["saved_h"] for r in both]
        row = {"origin": o, "map": 1 if o in MAPS else 0, "capital": 1 if o in CAPS else 0,
               "lat": PLACES[o]["lat"], "lon": PLACES[o]["lon"],
               "reached_with": len(w), "reached_without": len(wo),
               "median_h_with": rd(med(w), 1), "median_h_without": rd(med(wo), 1),
               "mean_h_with": rd(mean(w), 1), "mean_h_without": rd(mean(wo), 1),
               "saved_mean_h": rd(mean(sav), 1), "saved_median_h": rd(med(sav), 1),
               "saved_total_h": rd(fsum(sav), 0) if sav else None,
               "saved_pct": rd(100 * fsum(sav) / fsum(r["h_without"] for r in both), 1) if both else None,
               "helped": sum(1 for x in sav if x >= 0.5),
               "helped_pct": rd(100 * sum(1 for x in sav if x >= 0.5) / len(both), 0) if both else None,
               "helped_2h": sum(1 for x in sav if x >= 2),
               "night_train_used": sum(1 for r in rs if r.get("night_trains", 0) > 0),
               "night_train_used_pct": rd(100 * sum(1 for r in rs if r.get("night_trains", 0) > 0) / len(w), 0),
               "late06_mean_h": rd(mean([r.get("late06_h") for r in rs]), 1),
               "late17_mean_h": rd(mean([r.get("late17_h") for r in rs]), 1),
               "wake_with_mean_h": rd(mean([r.get("wake_with") for r in rs]), 1),
               "wake_without_mean_h": rd(mean([r.get("wake_without") for r in rs]), 1),
               "changes_mean": rd(mean([r.get("changes_with") for r in rs]), 1),
               "hotel_nights_with": rd(mean([r.get("hotel_with") for r in rs]), 2),
               "hotel_nights_without": rd(mean([r.get("hotel_without") for r in rs]), 2),
               "kmh_median": rd(med([r.get("kmh") for r in rs]), 0)}
        if both:
            top = max(both, key=lambda r: r["saved_h"])
            row["most_helped"] = top["dest"]; row["most_helped_h"] = top["saved_h"]
        for lim in (12, 24, 36, 48):
            row[f"within{lim}_with"] = sum(1 for x in w if x <= lim)
            row[f"within{lim}_without"] = sum(1 for x in wo if x <= lim)
        for pre, key in (("w", "h_with"), ("n", "h_without")):
            tot = fsum(r[key] for r in rs if key in r)
            for k in KINDS:
                row[f"{pre}_{k}_pct"] = rd(100 * fsum(kind_h(r, pre, k) for r in rs if key in r) / tot, 1) if tot else None
            row[f"{pre}_total_h"] = rd(tot, 0)
        rows.append(row)
    return rows


# --- time budget, long form (for stacked bars) -----------------------------------------------------------
LABEL = {"train": "Day trains", "night_train": "Night trains", "ferry": "Ferries", "bus": "Buses",
         "wait": "Waiting at changes", "hotel": "Hotel nights"}


def table_budget(od):
    rows = []
    for o in ORIGINS + ["All capitals"]:
        rs = [r for r in od if (r["origin"] == o) or (o == "All capitals" and r["capital_origin"])]
        for pre, key, mode in (("w", "h_with", "with night trains"), ("n", "h_without", "without night trains")):
            ok = [r for r in rs if key in r]
            tot = fsum(r[key] for r in ok)
            if not ok:
                continue
            for k in KINDS:
                x = fsum(kind_h(r, pre, k) for r in ok)
                rows.append({"origin": o, "mode": mode, "kind": LABEL[k], "hours": round(x, 1),
                             "share_pct": round(100 * x / tot, 1), "hours_per_journey": round(x / len(ok), 2),
                             "journeys": len(ok)})
    return rows


# --- one row per destination -----------------------------------------------------------------------------
def table_dest(od):
    rows = []
    for d in CAPS:
        rs = [r for r in od if r["dest"] == d and r["capital_origin"]]
        both = [r for r in rs if "saved_h" in r]
        w = [r["h_with"] for r in rs if "h_with" in r]
        wo = [r["h_without"] for r in rs if "h_without" in r]
        rows.append({"dest": d, "country": PLACES[d].get("country"), "lat": PLACES[d]["lat"], "lon": PLACES[d]["lon"],
                     "reached_from_with": len(w), "reached_from_without": len(wo),
                     "median_h_with": rd(med(w), 1), "median_h_without": rd(med(wo), 1),
                     "saved_mean_h": rd(mean([r["saved_h"] for r in both]), 1) if both else None,
                     "helped_pct": rd(100 * sum(1 for r in both if r["saved_h"] >= 0.5) / len(both), 0) if both else None,
                     "kmh_median": rd(med([r.get("kmh") for r in rs]), 0),
                     "hotel_nights_with": round(mean([r.get("hotel_with") for r in rs]), 2)})
    return rows


# --- where the time goes: hotel towns, long waits, hubs, connections -------------------------------------
def capital_journeys(nt=1):
    for o in CAP_ORIGINS:
        for d, j in BEST[(o, nt)].items():
            yield o, d, j


def table_places():
    """Per place: journeys passing through, hotel nights spent there, long waits (an hour or more) there."""
    thru, hotel_n, hotel_h, wait_n, wait_h, change_n = (collections.Counter() for _ in range(6))
    hotel_next, wait_next = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    total = 0
    for o, d, j in capital_journeys(1):
        total += 1
        for p in set(j["path"][1:-1]):
            thru[p] += 1
        for place, nights, gap, prev, nxt in j["stays"]:
            hotel_n[place] += 1; hotel_h[place] += gap; hotel_next[place][LEGS[nxt].to] += 1
        for place, gap, prev, nxt in j["waits"]:
            change_n[place] += 1
            if gap >= 60:
                wait_n[place] += 1; wait_h[place] += gap; wait_next[place][LEGS[nxt].to] += 1
    rows = []
    for p in sorted(set(thru) | set(hotel_n) | set(wait_n), key=lambda p: (-thru[p], p)):     # ties by name: the same order at every run
        rows.append({"place": p, "country": PLACES[p].get("country"), "capital": 1 if PLACES[p].get("capital") else 0,
                     "lat": PLACES[p]["lat"], "lon": PLACES[p]["lon"],
                     "journeys_through": thru[p], "through_pct": round(100 * thru[p] / total, 1),
                     "changes_here": change_n[p],
                     "hotel_stays": hotel_n[p], "hotel_hours": round(hotel_h[p] / 60, 1),
                     "hotel_before": ", ".join(f"{k} ({v})" for k, v in hotel_next[p].most_common(3)),
                     "long_waits": wait_n[p], "long_wait_hours": round(wait_h[p] / 60, 1),
                     "long_wait_before": ", ".join(f"{k} ({v})" for k, v in wait_next[p].most_common(3))})
    return rows


def table_links():
    """Per connection (two places, both directions together): how many of the shortest journeys ride it."""
    use, use_night, modes, hours = collections.Counter(), collections.Counter(), collections.defaultdict(set), collections.Counter()
    total = 0
    for o, d, j in capital_journeys(1):
        total += 1
        seen = set()
        for idx, dep, arr in j["legs"]:
            l = LEGS[idx]; k = tuple(sorted((l.frm, l.to)))
            modes[k].add(("night " if l.night else "") + l.mode)
            if k in seen:
                continue
            seen.add(k); use[k] += 1; hours[k] += l.duration
            if l.night:
                use_night[k] += 1
    dep_day = collections.Counter(); night_pairs = set()
    for l in LEGS:
        k = tuple(sorted((l.frm, l.to))); dep_day[k] += 1
        if l.night and l.mode != "ferry":
            night_pairs.add(k)
    rows = []
    for k, n in use.most_common():
        rows.append({"link": f"{k[0]} – {k[1]}", "a": k[0], "b": k[1], "journeys": n, "journeys_pct": round(100 * n / total, 1),
                     "on_night_service": use_night[k], "kinds": ", ".join(sorted(modes[k])),
                     "km": round(km(*k)), "departures_in_data": dep_day[k],
                     "has_night_train": 1 if k in night_pairs else 0,
                     "a_lat": PLACES[k[0]]["lat"], "a_lon": PLACES[k[0]]["lon"], "b_lat": PLACES[k[1]]["lat"], "b_lon": PLACES[k[1]]["lon"]})
    return rows


# --- reach, direction, weekday, departure hour ----------------------------------------------------------
def table_reach(od):
    rows = []
    for o in ORIGINS:
        w = sorted(r["h_with"] for r in od if r["origin"] == o and "h_with" in r)
        wo = sorted(r["h_without"] for r in od if r["origin"] == o and "h_without" in r)
        for lim in list(range(4, 49, 4)) + [60, 72, 96, 120]:
            rows.append({"origin": o, "hours": lim, "capitals_with": sum(1 for x in w if x <= lim),
                         "capitals_without": sum(1 for x in wo if x <= lim)})
    return rows


def table_direction(od):
    """A to B against B to A: the shortest journey of the day each way."""
    t = {(r["origin"], r["dest"]): r for r in od if r["capital_origin"] and "h_with" in r}
    rows = []
    for (a, b), r in t.items():
        if a < b and (b, a) in t:
            x, y = r["h_with"], t[(b, a)]["h_with"]
            rows.append({"pair": f"{a} – {b}", "a": a, "b": b, "a_to_b_h": x, "b_to_a_h": y, "diff_h": round(abs(x - y), 2),
                         "diff_pct": round(100 * abs(x - y) / min(x, y), 1), "slower_way": f"{a} → {b}" if x > y else f"{b} → {a}"})
    rows.sort(key=lambda r: -r["diff_h"])
    return rows


def table_weekday():
    """Ready at 06:00 / 17:00 on Tue, Fri, Sat, Sun: hours until arrival (night trains allowed)."""
    rows = []
    for o in ORIGINS:
        for s, lab in ((360, "06:00"), (1020, "17:00")):
            per = {}
            for date in DATES:
                per[date] = {d: r[1] - r[2] - s for d, r in F[(o, date, 1, s)].items()}
            common = set.intersection(*(set(v) for v in per.values()))
            row = {"origin": o, "ready": lab, "capitals": len(common)}
            for date in DATES:
                row[DAYNAME[date].lower() + "_mean_h"] = round(mean([per[date][d] for d in common]) / 60, 2)
            spread = {d: max(per[x][d] for x in DATES) - min(per[x][d] for x in DATES) for d in common}
            row["spread_mean_h"] = round(mean(spread.values()) / 60, 2)
            row["spread_2h_plus"] = sum(1 for v in spread.values() if v >= 120)
            worst = min(spread, key=lambda d: (-spread[d], d))     # the largest spread; of equal ones the first by name
            row["most_sensitive"] = worst; row["most_sensitive_h"] = round(spread[worst] / 60, 1)
            best_day = min(DATES, key=lambda x: mean([per[x][d] for d in common]))
            row["best_day"] = DAYNAME[best_day]
            rows.append(row)
    return rows


def table_dephour():
    """When do the shortest journeys leave? Per hour of the day, the number of city pairs."""
    cw, cn = collections.Counter(), collections.Counter()
    for o, d, j in capital_journeys(1):
        cw[j["dep"] // 60] += 1
    for o, d, j in capital_journeys(0):
        cn[j["dep"] // 60] += 1
    return [{"hour": hr, "label": f"{hr:02d}", "with_night_trains": cw[hr], "without_night_trains": cn[hr]} for hr in range(24)]


def table_length(od):
    """Night-train saving by length of the journey without night trains."""
    bins = [(0, 8), (8, 12), (12, 16), (16, 24), (24, 36), (36, 48), (48, 72), (72, 400)]
    rows = []
    for lo, hi in bins:
        rs = [r for r in od if r["capital_origin"] and "saved_h" in r and lo <= r["h_without"] < hi]
        if not rs:
            continue
        rows.append({"length": f"{lo}–{hi} h" if hi < 400 else f"{lo} h +", "from_h": lo, "pairs": len(rs),
                     "helped": sum(1 for r in rs if r["saved_h"] >= 0.5),
                     "helped_pct": round(100 * sum(1 for r in rs if r["saved_h"] >= 0.5) / len(rs), 1),
                     "saved_mean_h": round(mean([r["saved_h"] for r in rs]), 2),
                     "saved_pct": round(100 * fsum(r["saved_h"] for r in rs) / fsum(r["h_without"] for r in rs), 1)})
    return rows


# --- the network and its history -----------------------------------------------------------------------
def table_history():
    hist = json.load(open(STUDY_OUT / "history.json"))
    first_caps = None
    rows = []
    for b in hist:
        s = b["summary"].get("Helsinki") or {}
        caps = s.get("capitals") or {}
        first = next(iter(caps.values()), {}) if isinstance(caps, dict) else {}
        pr = s.get("places_reached"); pr = next(iter(pr.values()), None) if isinstance(pr, dict) else pr
        m = (b["maps"].get("Helsinki") or {}).get("modes", {}).get("main", {}).get("times", {})
        if first_caps is None and m:
            first_caps = set(m)
        common = [m[c] for c in (first_caps or []) if c in m]
        rows.append({"build": b["when"][:16].replace("T", " "), "date": b["when"][:10], "commit": b["sha"],
                     "week": b["subject"].split("of ")[-1][:10], "departures": b["departures"],
                     "pairs_lines": b["pairs_lines"], "maps": len(b["summary"]), "places_reached": pr,
                     "capitals_with": first.get("with_night_trains"), "capitals_without": first.get("without"),
                     "helsinki_median_h": round(st.median(common) / 60, 1) if len(common) >= 20 else None,
                     "helsinki_same_capitals": len(common)})
    return rows


def table_network(od):
    entries = collections.Counter(); ent_mode = {}
    for l in LEGS:
        entries[l.group] += 1; ent_mode[l.group] = l.mode
    pairs = {tuple(sorted((l.frm, l.to))) for l in LEGS}
    nightp = {tuple(sorted((l.frm, l.to))) for l in LEGS if l.night and l.mode != "ferry"}
    ferryp = {tuple(sorted((l.frm, l.to))) for l in LEGS if l.mode == "ferry"}
    busp = {tuple(sorted((l.frm, l.to))) for l in LEGS if l.mode == "bus"}
    cap_od = [r for r in od if r["capital_origin"]]
    facts = [("Places", len(PLACES)), ("Capitals", len(CAPS)), ("Countries", len({p.get("country") for p in PLACES.values()})),
             ("Timetable entries (legs.yaml)", len(entries)), ("Departures", len(LEGS)),
             ("Connections (pairs of places)", len(pairs)), ("Connections with a night train", len(nightp)),
             ("Connections by ferry", len(ferryp)), ("Connections by bus", len(busp)),
             ("Night departures", sum(1 for l in LEGS if l.night)),
             ("Departures that do not run every day", sum(1 for l in LEGS if l.weekdays is not None)),
             ("Pairs of capitals", len(cap_od)),
             ("Pairs of capitals reached, night trains allowed", sum(1 for r in cap_od if "h_with" in r)),
             ("Pairs of capitals reached without night trains", sum(1 for r in cap_od if "h_without" in r))]
    return [{"fact": k, "value": v} for k, v in facts]


def table_summary(od, origins):
    """The headline numbers of the page, one row."""
    cap = [r for r in od if r["capital_origin"] and "saved_h" in r]
    helped = [r for r in cap if r["saved_h"] >= 0.5]
    co = [r for r in origins if r["capital"]]
    best = min(co, key=lambda r: r["median_h_with"]); worst = max(co, key=lambda r: r["median_h_with"])
    cs = [r for r in co if r["saved_mean_h"] is not None]
    topo = max(cs, key=lambda r: r["saved_mean_h"]); lowo = min(cs, key=lambda r: r["saved_mean_h"])
    allw = [r for r in od if r["capital_origin"] and "h_with" in r]
    tot_w = fsum(r["h_with"] for r in allw)
    comp = {k: round(100 * fsum(r[f"w_{k}"] for r in allw) / tot_w, 1) for k in KINDS}
    return [{"pairs": len(cap), "helped": len(helped), "helped_pct": round(100 * len(helped) / len(cap), 1),
             "saved_mean_h": round(mean([r["saved_h"] for r in cap]), 2),
             "saved_mean_helped_h": round(mean([r["saved_h"] for r in helped]), 2),
             "saved_pct": round(100 * fsum(r["saved_h"] for r in cap) / fsum(r["h_without"] for r in cap), 1),
             "median_h_with": round(med([r["h_with"] for r in allw]), 1), "median_h_without": round(med([r["h_without"] for r in cap]), 1),
             "pairs_with": len(allw),
             "best_origin": best["origin"], "best_origin_h": best["median_h_with"],
             "worst_origin": worst["origin"], "worst_origin_h": worst["median_h_with"],
             "top_saving_origin": topo["origin"], "top_saving_h": topo["saved_mean_h"],
             "low_saving_origin": lowo["origin"], "low_saving_h": lowo["saved_mean_h"],
             "moving_pct": round(comp["train"] + comp["night_train"] + comp["ferry"] + comp["bus"], 1),
             "wait_pct": comp["wait"], "hotel_pct": comp["hotel"], "train_pct": comp["train"],
             "night_train_pct": comp["night_train"], "ferry_pct": comp["ferry"], "bus_pct": comp["bus"],
             "whatif_baseline_h": round(sum(r[1] - r[2] - st0 for o in CAP_ORIGINS for st0 in (360, 1020)
                                            for r in F[(o, TUE, 1, st0)].values()) / 2 / 60),
             "travel_day": "Tue 12.1.2027", "data_generated": "2026-12-29"}]


GROUPS = {"R1": "Night train removed", "R2": "Connection removed", "A1": "New direct link", "A2": "More departures",
          "A3": "New night train", "A4": "Named what-if"}


def hm_text(m):
    return f"{int(m) // 60} h {int(m) % 60:02d}"


def table_whatif():
    """One row per scenario of whatif.cjs: hours of later (removal) or earlier (addition) arrival, summed over
    all pairs of capitals and averaged over the two start times (06:00, 17:00)."""
    info = json.load(open(STUDY_OUT / "scenario_info.json"))
    rows = []
    for fn in sorted(glob.glob(str(STUDY_OUT / "whatif[01].jsonl"))):
        for line in open(fn):
            if not line.endswith("\n"):
                continue
            r = json.loads(line); i = info[r["id"]]; g = r["id"].split("|")[0]
            removal = g in ("R1", "R2")
            total = r["total"] / 2 / 60                      # hours, mean of the two start times
            row = {"id": r["id"], "group": GROUPS[g], "label": i.get("label") or f"{i['a']} – {i['b']}",
                   "effect_h": max(0, round(total if removal else -total)), "pairs30": r["pairs30"],
                   "lost_pairs": r["lost"] // 2 if removal else 0}
            if "a" in i:
                row.update(a=i["a"], b=i["b"], km=i["km"], a_lat=PLACES[i["a"]]["lat"], a_lon=PLACES[i["a"]]["lon"],
                           b_lat=PLACES[i["b"]]["lat"], b_lon=PLACES[i["b"]]["lon"])
            if removal:
                row["uses"] = i.get("journeys_using")
                if g == "R1":
                    nk = sorted({l.mode for l in LEGS if l.night and l.mode != "ferry" and {l.frm, l.to} == {i["a"], i["b"]}})
                    row["kinds"] = "night " + " and night ".join(nk)
                    if nk == ["bus"]:
                        row["label"] += " (night bus)"
                else:
                    row["kinds"] = i.get("modes")
            if g == "A1":
                row["assumed"] = f"{i['kind']}, {hm_text(i['assumed_minutes'])}, {i['departures_per_day']} a day each way"
            elif g == "A2":
                row["assumed"] = f"{i['mode']}, {hm_text(i['assumed_minutes'])}, hourly (now {i['departures_now']} a day)" if i["mode"] != "ferry" else f"ferry, {hm_text(i['assumed_minutes'])}, twice a day every day (now {i['departures_now']} sailings in the data)"
                row["waited_h_today"] = i["waited_hours_today"]
            elif g == "A3":
                row["assumed"] = f"night train, leaves 21:30, {hm_text(i['assumed_minutes'])}"
            elif g == "A4":
                row["assumed"] = i["assumed"]; row["basis"] = i["basis"]; row["short"] = i["label"].split(":")[0]
            if i.get("today_minutes") is not None:
                row["today_h"] = round(i["today_minutes"] / 60, 1)
            by = sorted(r["byOrigin"].items(), key=lambda kv: kv[1], reverse=removal)
            if by:
                txt = ", ".join(f"{o} ({abs(v) / 2 / 60:.0f} h)" for o, v in by[:3])
                row["worst" if removal else "best"] = "from " + txt
            rows.append(row)
    rows.sort(key=lambda r: (r["group"], -r["effect_h"]))
    return rows


def table_basemap():
    """Country outlines for the maps: data/basemap.geojson (Natural Earth 1:110m, public domain), one row per country."""
    g = json.load(open(REPO / "data/basemap.geojson"))
    return [{"name": f["properties"].get("name"), "geometry": json.dumps(f["geometry"], separators=(",", ":"))} for f in g["features"]]


def write(name, rows, fn, note, inputs="out/batch*.jsonl (batch.cjs), data/legs.yaml, data/places.yaml"):
    meta = [{"label": "What it is", "value": note},
            {"label": "Input", "value": inputs},
            {"label": f"stats.py: {fn.__name__}", "value": inspect.getsource(fn), "type": "code", "lang": "python"}]
    json.dump({"rows": rows, "meta": meta}, open(f"{OUT}/{name}.json", "w"), ensure_ascii=False, allow_nan=False)
    print(f"{name}: {len(rows)} rows, {os.path.getsize(f'{OUT}/{name}.json') // 1024} KB")


if __name__ == "__main__":
    print("origins computed:", len(ORIGINS), "of 50")
    od = table_od(); origins = table_origins(od)
    write("od", od, table_od, "One row per pair of cities: the shortest journey of Tue 12.1.2027 with and without night trains, what the time is made of, and arrival when ready at 06:00 or 17:00.")
    write("origins", origins, table_origins, "One row per starting city: journeys to the other capitals summed up.")
    write("budget", table_budget(od), table_budget, "Share of door-to-door time by kind, per starting city, with and without night trains.")
    write("dest", table_dest(od), table_dest, "One row per destination capital: journeys from the other 48 capitals summed up.")
    write("places", table_places(), table_places, "Per place: how many of the 2,352 shortest capital-to-capital journeys pass through, sleep or wait there.")
    write("links", table_links(), table_links, "Per connection: how many of the shortest capital-to-capital journeys ride it.")
    write("reach", table_reach(od), table_reach, "How many capitals are reached within N hours, per starting city.")
    write("direction", table_direction(od), table_direction, "The same pair of capitals in both directions.")
    write("weekday", table_weekday(), table_weekday, "Hours from being ready (06:00, 17:00) to arrival, by travel day.")
    write("dephour", table_dephour(), table_dephour, "Hour of departure of the shortest journeys.")
    write("length", table_length(od), table_length, "Night-train saving by the length of the journey.")
    write("history", table_history(), table_history, "Every build the update workflow committed: size of the network and what it reached.", inputs="git history of out/summary.json, out/routes.md and pairs.txt (history.py)")
    write("network", table_network(od), table_network, "The network in numbers.")
    write("summary", table_summary(od, origins), table_summary, "The headline numbers.")
    write("basemap", table_basemap(), table_basemap, "Country outlines for the maps.", inputs="data/basemap.geojson (Natural Earth, public domain)")
    if glob.glob(str(STUDY_OUT / "whatif[01].jsonl")):
        write("whatif", table_whatif(), table_whatif, "What-if runs: a connection taken out, or a synthetic one put in, and every journey worked out again.",
              inputs="out/whatif*.jsonl (whatif.cjs), out/scenario_info.json (candidates.py)")
