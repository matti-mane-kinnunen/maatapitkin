// The Node half of tests/test_trip_cases.py: reads the cases (each with its network as
// router_data.export writes it) on stdin, runs Router.trip in src/router.js, writes the answers.
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
const require = createRequire(import.meta.url);
const R = require("../src/router.js");
const F = require("../src/fares.js");

const clock = t => `day ${Math.floor(t / R.DAY) + 1} ${String(Math.floor((t % R.DAY) / 60)).padStart(2, "0")}:${String(t % 60).padStart(2, "0")}`;
const cases = JSON.parse(readFileSync(0, "utf8"));
const out = cases.map(c => {
  const r = new R.Router(R.loadNetwork(c.data), c.date, { nightTrains: c.night_trains });
  const stops = c.stops.map(([place, nights, leave]) => ({ place, nights, leave: leave ? R.hm(leave) : undefined }));
  const opt = c.leave ? { leave: R.hm(c.leave) } : {};
  const res = r.trip("A", stops, c.end, R.hm(c.start), opt);
  if (res.fail !== undefined) return { arrival: null, fail: res.fail };
  const j = res.steps, legs = j.filter(s => s.kind === "leg");
  let fares = {};
  if (c.fares) {                                  // src/fares.js on the trip
    const today = c.today == null ? null : r.startDay + c.today;
    const f = F.analyse(j, r.net.places, c.fares, r.startDay, c.residence ?? null, today, c.traveller, c.buy ?? "early");
    const v = F.verdict(j, r.net.places, c.fares, r.startDay, c.residence ?? null, today, c.traveller);
    // the notes as text (trip.py) and as text keys (the page, D-79) must be the same notes
    if (f.notes.length !== f.noteKeys.length) throw new Error(`${f.notes.length} notes but ${f.noteKeys.length} note keys: ${f.noteKeys.map(n => n.k)}`);
    fares = { pass_days: f.days.map(d => `day ${d.day - r.startDay + 1}`), best: f.best.name, notes: f.noteKeys.map(n => n.k),
              costs: Object.fromEntries(f.options.map(o => [o.name, Math.round(o.typical)])),
              separate_only: f.separateOnly.map(l => [l.from, l.to]),
              verdict: v.kind, break_even: v.breakEven,           // early or late tickets (D-85)
              plus: Object.fromEntries(f.options.filter(o => o.plus).map(o => [o.name, [o.plus.included, o.plus.credits, o.plus.paid]])) };   // D-84
  }
  if (c.cheapest) {                               // F.routes: the cheapest of the ways to do the trip
    const make = v => { const r2 = new R.Router(R.loadNetwork(c.data), c.date, { nightTrains: c.night_trains, skip: v.noFees ? l => F.hasFee(l, r.net.places, c.fares) : undefined });
      return { ...r2.trip("A", stops, c.end, R.hm(c.start), { ...opt, objective: v.objective,
        fallback: v.noFees ? new R.Router(R.loadNetwork(c.data), c.date, { nightTrains: c.night_trains }) : undefined }), startDay: r2.startDay }; };
    const rr = F.routes(make, r.net.places, c.fares, c.residence ?? null, null, c.traveller, undefined, c.buy ?? "early");
    fares.cheapest = rr.cheapest ? rr.cheapest.key : null;
    fares.route_costs = Object.fromEntries(rr.all.map(x => [x.key, Math.round(x.total)]));
  }
  return { ...fares,
    arrival: clock(legs[legs.length - 1].arr), fail: null,
    departures: legs.map(s => clock(s.dep)),
    stays: j.filter(s => s.kind === "stay").map(s => [s.place, s.nights]),
    stopovers: j.filter(s => s.kind === "stopover").map(s => [s.place, s.asked, s.added, s.nights, clock(s.from), clock(s.to)]),
  };
});
process.stdout.write(JSON.stringify(out));
