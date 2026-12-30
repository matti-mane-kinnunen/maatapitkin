// The fast search on a network with synthetic legs, and with legs left out, against src/router.js on the same network.
const { R, Fast, compile, withLegs } = require("./fast.cjs");
const fs = require("fs");
const data = JSON.parse(fs.readFileSync(__dirname + "/router-data.json", "utf8"));
const scen = JSON.parse(fs.readFileSync(__dirname + "/out/scenarios.json", "utf8"));
const pick = (id) => scen.find((s) => s.id === id);
let bad = 0, n = 0;
function compare(net, opt, origin, start, what) {
  const C = compile(net);
  const ref = new R.Router(net, "2027-01-12", { nightTrains: true, skip: opt.skip }); ref.search(origin, start, "fastest");
  const f = new Fast(C, "2027-01-12", { nightTrains: true, skip: opt.skip }); f.search(origin, start);
  let diff = 0, labels = 0;
  for (const [st, v] of ref._lab) { labels++; const i = st === -1 ? C.n : st; if (f.lt[i] !== v.l[2] || f.lc[i] !== v.l[0] || f.lh[i] !== v.l[1]) diff++; }
  let fl = 0; for (let i = 0; i <= C.n; i++) if (f.lt[i] !== 0x3fffffff) fl++;
  n++; if (diff || fl !== labels) bad++;
  console.log(`${what}, from ${origin} at ${R.clock(start)}: ${labels} labels, ${diff} differ, fast has ${fl}`);
}
for (const [id, origin, start] of [["A4|fehmarn", "Stockholm", 360], ["A4|railbaltica", "Tallinn", 1020], ["A3|Sofia|Vienna", "Sofia", 1020], ["A2|Palermo|Tunis", "Rome", 360]]) {
  const sc = pick(id); if (!sc) { console.log("no scenario", id); continue; }
  compare(withLegs(data, sc.add), {}, origin, start, "added " + id);
}
{
  const net = R.loadNetwork(data), key = new Set(["Bucharest|Budapest", "Budapest|Bucharest"]);
  const removed = new Set(net.legs.filter((l) => key.has(l.frm + "|" + l.to) && l.night && l.mode !== "ferry").map((l) => l.idx));
  compare(net, { skip: (l) => removed.has(l.idx) }, "Bucharest", 1020, `removed ${removed.size} night departures Bucharest - Budapest`);
}
console.log(`${n - bad} of ${n} cases identical`);
