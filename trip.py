#!/usr/bin/env python3
"""Try the trip planner (IDEA-28) from the command line, before it has a page.

    python3 trip.py Stockholm Paris Milan Vienna Berlin Stockholm
    python3 trip.py Stockholm Paris:2 Milan Vienna:1@11:00 Berlin Stockholm --date 2027-01-12 --no-night

The first place is the start, the last the end; between them PLACE[:NIGHTS][@LEAVE]
(default 1 night, leave 09:00). The trip is worked out by Router.trip in src/router.js
(Node), on the network exported as the browser gets it - the same code the page will run.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import make_trip  # noqa: E402

from journeys import load  # noqa: E402
from router_data import export  # noqa: E402

JS = r"""
const R = require(process.argv[1] + "/src/router.js");
const a = JSON.parse(require("fs").readFileSync(0, "utf8"));
const net = R.loadNetwork(a.data), r = new R.Router(net, a.date, { nightTrains: a.night, alternatives: a.fastbus, avoid: a.noferry ? ["ferry"] : [] });
const res = r.trip(a.start, a.stops.map(s => ({ place: s[0], nights: s[1], leave: s[2] == null ? undefined : R.hm(s[2]) })),
                   a.end, R.hm(a.time), { leave: R.hm(a.leave) });
const wd = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
const day = t => { const d = new Date((r.startDay + Math.floor(t / R.DAY)) * 864e5);
  return `${wd[d.getUTCDay()]} ${d.getUTCDate()}.${d.getUTCMonth() + 1}.`; };
const clk = t => { const m = ((t % R.DAY) + R.DAY) % R.DAY; return String(Math.floor(m / 60)).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0"); };
let last = null;
const head = t => { const d = day(t); if (d !== last) { console.log(`\n${d}`); last = d; } };
for (const s of res.steps) {
  if (s.kind === "leg") { head(s.dep); console.log(`  ${clk(s.dep)} ${s.leg.frm} -> ${s.leg.to} ${clk(s.arr)}${Math.floor(s.arr / R.DAY) > Math.floor(s.dep / R.DAY) ? "+1" : ""}  ${s.leg.service}${s.leg.mode !== "train" ? " (" + s.leg.mode + ")" : ""}${s.leg.night ? " [night]" : ""}`); }
  else if (s.kind === "stay") console.log(`  -- hotel night on the way in ${s.place} (${s.nights})`);
  else if (s.kind === "stopover") console.log(`  == ${s.place}: ${s.nights} night(s)${s.added ? " (one added: late arrival)" : ""}, ${day(s.from)} ${clk(s.from)} - ${day(s.to)} ${clk(s.to)}`);
}
if (res.fail !== undefined) { const p = [...a.stops.map(s => s[0]), a.end][res.fail]; console.log(`\nCannot reach ${p}.`); process.exit(1); }
const legs = res.steps.filter(s => s.kind === "leg"), end = legs[legs.length - 1].arr;
console.log(`\nHome ${day(end)} ${clk(end)} - ${Math.floor(end / R.DAY) + 1} days, ${legs.length} legs, ` +
  `${res.steps.filter(s => s.kind === "stay" || (s.kind === "stopover" && s.asked === 0)).reduce((n, s) => n + s.nights, 0)} hotel nights on the way`);
const F = require(process.argv[1] + "/src/fares.js");
const today0 = Math.round(Date.parse(a.today + "T00:00:00Z") / 864e5);
const f = F.analyse(res.steps, net.places, a.fares, r.startDay, a.residence, today0, a.traveller, a.buy);
const eur = x => "€" + Math.round(x);
console.log(`\nInterrail travel days: ${f.days.length} (residence ${a.residence}, ${a.traveller})`);
for (const d of f.days) console.log(`  ${d.date}  ${d.legs.map(l => l.from + "-" + l.to).join(", ")}  ` +
  `separate ~${eur(d.sep[1])}, reservations ${d.res[0] === d.res[1] ? eur(d.res[0]) : eur(d.res[0]) + "-" + eur(d.res[1])}`);
for (const l of f.separateOnly) console.log(`  own ticket needed: ${l.from}-${l.to} ${l.service} ~${eur(l.price[1])}`);
if (f.uncovered.length) console.log(`Not included: ${f.uncovered.map(l => `${l.from}-${l.to} (${l.mode})`).join(", ")}` +
  ` - about ${eur(f.uncoveredEstimate[0])}-${eur(f.uncoveredEstimate[2])}`);
console.log(`\nTickets (${a.traveller}, 2nd class, bought ${a.buy}; rough):`);
for (const o of f.options) console.log(`  ${(o.name + (o.price ? " (" + eur(o.price) + ")" : "")).padEnd(38)} ${eur(o.typical).padStart(6)}   ${eur(o.low)}-${eur(o.high)}` +
  (o.paidDays && o.paidDays.length ? `   + separate tickets on ${o.paidDays.join(", ")}` : "") +
  (o.plus ? `   [${o.plus.included} reservations included, ${o.plus.credits} of ${o.plus.of} credits, ${o.plus.paid} still paid]` : ""));
console.log(f.close ? `\nToo close to call between ${f.options[0].name} and ${f.options[1].name}.` : `\nCheapest: ${f.best.name}.`);
const v = F.verdict(res.steps, net.places, a.fares, r.startDay, a.residence, today0, a.traveller);      // early or late tickets (D-85)
if (v.kind) console.log(`Early: ${v.early.best.name} ${eur(v.early.best.typical)}. Late (x${a.fares.separate.late_factor ?? 1}): ${v.late.best.name} ${eur(v.late.best.typical)}. ` +
  (v.kind === "pass" ? "A pass either way." : v.kind === "tickets" ? "Separate tickets either way." : "It depends on when the tickets are bought.") +
  (v.breakEven ? ` A pass pays off from x${v.breakEven} of the cheapest fares.` : ""));
for (const n of f.notes) console.log("Note: " + n);
if (a.cheapest) {                      // the same trip worked out a few ways (F.VARIANTS), priced with hotel nights
  const today = Math.round(Date.parse(a.today + "T00:00:00Z") / 864e5);
  const make = v => { const r2 = new R.Router(net, a.date, { nightTrains: a.night, alternatives: a.fastbus, avoid: a.noferry ? ["ferry"] : [], skip: v.noFees ? l => F.hasFee(l, net.places, a.fares) : undefined });
    return { ...r2.trip(a.start, a.stops.map(s => ({ place: s[0], nights: s[1], leave: s[2] == null ? undefined : R.hm(s[2]) })),
                        a.end, R.hm(a.time), { leave: R.hm(a.leave), objective: v.objective,
                          fallback: v.noFees ? new R.Router(net, a.date, { nightTrains: a.night, alternatives: a.fastbus, avoid: a.noferry ? ["ferry"] : [] }) : undefined }), startDay: r2.startDay }; };
  const rr = F.routes(make, net.places, a.fares, a.residence, today, a.traveller, undefined, a.buy);
  console.log(`\nRoutes compared (tickets + ${eur(a.fares.hotel_night ?? 60)} per hotel night the route adds; at most a day slower counts):`);
  for (const x of rr.all) console.log(`  ${x.label.padEnd(55)} ${eur(x.total).padStart(6)}  (tickets ${eur(x.ticket)}, ${x.hotels} nights)  home ${day(x.end)} ${clk(x.end)}` +
    `  ${x.res.steps.filter(s => s.kind === "leg").map(s => s.leg.to).join(" ")}${x === rr.cheapest ? "  <- cheapest" : ""}`);
  if (!rr.cheapest) console.log("  The fastest route is also the cheapest found.");
}
"""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("places", nargs="+", help="START  STOP[:NIGHTS][@HH:MM] ...  END")
    ap.add_argument("--date", default=None, help="first day (default: next Tuesday)")
    ap.add_argument("--start", default="06:00", help="leave the start from (default 06:00)")
    ap.add_argument("--leave", default="09:00", help="leave each stop at (default 09:00)")
    ap.add_argument("--no-night", action="store_true", help="no night trains")
    ap.add_argument("--residence", default=None, help="country of residence, e.g. SE (default: the start's country)")
    ap.add_argument("--no-ferries", action="store_true", help="no ferries (as the maps' own settings)")
    ap.add_argument("--fastbus", action="store_true", help="also faster buses where a train goes too (D-68)")
    ap.add_argument("--cheapest", action="store_true", help="also work the trip out the cheap ways and compare (IDEA-28)")
    ap.add_argument("--traveller", default="adult", choices=["adult", "youth", "senior"], help="pass price and separate-ticket factor (data/fares.yaml)")
    ap.add_argument("--late", action="store_true", help="separate tickets bought late - the day before or on the day (D-85)")
    a = ap.parse_args()
    if len(a.places) < 2:
        ap.error("give a start and an end (and stops between them)")
    net, _ = load(ROOT / "data")
    known = {p.lower(): p for p in net.places}
    for p, place in list(net.places.items()):
        for al in (place.get("aliases") or []) if isinstance(place, dict) else getattr(place, "aliases", []) or []:
            known.setdefault(str(al).lower(), p)

    def name(s: str) -> str:
        if s.lower() not in known:
            sys.exit(f"Unknown place: {s}")
        return known[s.lower()]

    stops = []
    for s in a.places[1:-1]:
        s, _, leave = s.partition("@")
        s, _, n = s.partition(":")
        stops.append([name(s), int(n) if n else 1, leave or None])
    date = a.date or (dt.date.today() + dt.timedelta(days=(1 - dt.date.today().weekday()) % 7 or 7)).isoformat()
    payload = {"data": export(net), "date": date, "time": a.start, "leave": a.leave, "night": not a.no_night,
               "start": name(a.places[0]), "end": name(a.places[-1]), "stops": stops,
               "fares": make_trip.fares(ROOT / "data"), "today": dt.date.today().isoformat(),
               "residence": a.residence or net.places[name(a.places[0])]["country"], "traveller": a.traveller, "cheapest": a.cheapest, "fastbus": a.fastbus, "noferry": a.no_ferries,
               "buy": "late" if a.late else "early"}
    node = shutil.which("node") or sys.exit("trip.py runs src/router.js in Node, which was not found. On a Mac: brew install node")
    p = subprocess.run([node, "-e", JS, str(ROOT)], input=json.dumps(payload), text=True)
    sys.exit(p.returncode)


if __name__ == "__main__":
    main()
