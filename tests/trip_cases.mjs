// The Node half of tests/test_trip_cases.py: reads the cases (each with its network as
// router_data.export writes it) on stdin, runs Router.trip in src/router.js, writes the answers.
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
const require = createRequire(import.meta.url);
const R = require("../src/router.js");

const clock = t => `day ${Math.floor(t / R.DAY) + 1} ${String(Math.floor((t % R.DAY) / 60)).padStart(2, "0")}:${String(t % 60).padStart(2, "0")}`;
const cases = JSON.parse(readFileSync(0, "utf8"));
const out = cases.map(c => {
  const r = new R.Router(R.loadNetwork(c.data), c.date, { nightTrains: c.night_trains });
  const stops = c.stops.map(([place, nights, leave]) => ({ place, nights, leave: leave ? R.hm(leave) : undefined }));
  const opt = c.leave ? { leave: R.hm(c.leave) } : {};
  const res = r.trip("A", stops, c.end, R.hm(c.start), opt);
  if (res.fail !== undefined) return { arrival: null, fail: res.fail };
  const j = res.steps, legs = j.filter(s => s.kind === "leg");
  return {
    arrival: clock(legs[legs.length - 1].arr), fail: null,
    departures: legs.map(s => clock(s.dep)),
    stays: j.filter(s => s.kind === "stay").map(s => [s.place, s.nights]),
    stopovers: j.filter(s => s.kind === "stopover").map(s => [s.place, s.asked, s.added, s.nights, clock(s.from), clock(s.to)]),
  };
});
process.stdout.write(JSON.stringify(out));
