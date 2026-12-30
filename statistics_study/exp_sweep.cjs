// How good is a 30-minute grid of start times for "the shortest journey of the day"?
// Exact: sweep the start forward minute by minute where it matters (every Pareto pair of departure and arrival).
const { R, Fast, compile, DAY } = require("./fast.cjs");
const fs = require("fs");
const net = R.loadNetwork(JSON.parse(fs.readFileSync(__dirname + "/router-data.json", "utf8")));
const C = compile(net);
const caps = Object.keys(net.places).filter(p => net.places[p].capital);
const date = "2027-01-12";
for (const origin of process.argv.slice(2)) for (const nightTrains of [true, false]) {
  const f = new Fast(C, date, { nightTrains });
  const dests = caps.filter(c => c !== origin);
  const get = () => { const o = {}; for (const d of dests) { const j = f.journey(d); if (j && j.length) { const legs = j.filter(x => x.kind === "leg"); o[d] = [legs[0].dep, legs[legs.length - 1].arr]; } } return o; };
  // grid
  let t0 = Date.now();
  const grid = {}; // dest -> best [dur, dep, arr]
  for (let s = 0; s < DAY; s += 30) { f.search(origin, s); const o = get(); for (const d in o) { const [dp, ar] = o[d]; if (dp >= DAY) continue; if (!grid[d] || ar - dp < grid[d][0]) grid[d] = [ar - dp, dp, ar]; } }
  const tg = Date.now() - t0; t0 = Date.now();
  // exact sweep: next start = earliest "first departure" + 1
  const exact = {}; let s = 0, n = 0; const last = {};
  while (s < DAY) {
    f.search(origin, s); n++; const o = get(); let next = Infinity;
    for (const d in o) { const [dp, ar] = o[d]; if (dp < DAY && (!exact[d] || ar - dp < exact[d][0])) exact[d] = [ar - dp, dp, ar]; if (dp < next) next = dp; }
    if (next === Infinity) break; s = next + 1;
  }
  const te = Date.now() - t0;
  let worse = 0, maxd = 0, sum = 0; const ex = [];
  for (const d of dests) { if (!exact[d] || !grid[d]) continue; const diff = grid[d][0] - exact[d][0]; if (diff > 0) { worse++; sum += diff; if (diff > maxd) maxd = diff; ex.push(`${d} +${diff}`); } }
  console.log(`${origin} nt=${nightTrains}: grid 48 searches ${tg} ms; exact sweep ${n} searches ${te} ms; grid longer for ${worse}/${dests.length} capitals, mean of those ${(sum / Math.max(1, worse)).toFixed(0)} min, max ${maxd} min ${ex.slice(0, 8).join(", ")}`);
}
