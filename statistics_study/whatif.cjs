/* What if a connection were missing, or a new one existed?
   Baseline: from each of the 49 capitals, ready at 06:00 and at 17:00 on Tue 12.1.2027, night trains allowed,
   the earliest arrival at each other capital (2 x 49 x 48 journeys). A scenario removes legs or adds synthetic
   ones; the same journeys are worked out again and compared: minutes earlier or later, summed.
     node whatif.cjs scenarios.json out.jsonl [worker] [workers]
   scenario: {id, remove: {pairs: [[A, B], ...], what: "all" | "night_train" | "night"}}   (both directions)
          or {id, add: [{frm, to, mode, night, service, slots: [[dep, arr, duration], ...]}, ...]}        */
"use strict";
const { R, Fast, compile, withLegs, DAY, INF } = require("./fast.cjs");
const fs = require("fs");
const scen = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const OUT = process.argv[3], W = parseInt(process.argv[4] || "0", 10), NW = parseInt(process.argv[5] || "1", 10);
const data = JSON.parse(fs.readFileSync(__dirname + "/router-data.json", "utf8"));
const net = R.loadNetwork(data), C = compile(net);
const caps = Object.keys(net.places).filter(p => net.places[p].capital);
const STARTS = [360, 1020], DATE = "2027-01-12";

function run(Cx, origin, start, opt) {         // arrivals at the capitals, and the legs those journeys use
  const f = new Fast(Cx, DATE, { nightTrains: true, ...opt });
  f.search(origin, start);
  const arr = {}, used = new Set();
  for (const d of caps) {
    if (d === origin) continue;
    let s = f.best[Cx.pid.get(d)];
    if (s < 0) { arr[d] = null; continue; }
    arr[d] = f.lt[s];
    while (s !== Cx.n) { if (used.has(s)) break; used.add(s); s = f.par[s]; }
  }
  return { arr, used };
}
const t0 = Date.now();
const base = {};
for (const o of caps) for (const s of STARTS) base[o + "|" + s] = run(C, o, s);
console.log(`worker ${W}: baseline ${caps.length * STARTS.length} searches in ${((Date.now() - t0) / 1000).toFixed(0)} s`);

const fd = fs.openSync(OUT, "w");
scen.forEach((sc, si) => {
  if (si % NW !== W) return;
  const t1 = Date.now();
  let Cx = C, opt = {}, removed = null, nsearch = 0;
  if (sc.remove) {
    const key = new Set(); for (const [a, b] of sc.remove.pairs) { key.add(a + "|" + b); key.add(b + "|" + a); }
    const what = sc.remove.what || "all";
    const hit = l => key.has(l.frm + "|" + l.to) && (what === "all" || (what === "night" && l.night) || (what === "night_train" && l.night && l.mode !== "ferry"));
    removed = new Set(net.legs.filter(hit).map(l => l.idx));
    opt = { skip: l => removed.has(l.idx) };
  } else {
    Cx = compile(withLegs(data, sc.add));
  }
  const res = { id: sc.id, removed: removed ? removed.size : 0, total: 0, byStart: {}, lost: 0, pairs: {}, byOrigin: {}, byDest: {}, top: [] };
  const all = [];
  for (const s of STARTS) res.byStart[s] = 0;
  for (const o of caps) for (const s of STARTS) {
    const b = base[o + "|" + s];
    let cur = b;
    if (!removed || [...removed].some(i => b.used.has(i))) { cur = run(Cx, o, s, opt); nsearch++; }
    for (const d of caps) {
      if (d === o) continue;
      const a0 = b.arr[d], a1 = cur.arr[d];
      if (a0 == null) continue;
      if (a1 == null) { res.lost++; all.push([INF, o, d, s]); continue; }
      const delta = a1 - a0;
      if (!delta) continue;
      res.total += delta; res.byStart[s] += delta;
      res.byOrigin[o] = (res.byOrigin[o] || 0) + delta; res.byDest[d] = (res.byDest[d] || 0) + delta;
      const k = o + "|" + d; res.pairs[k] = (res.pairs[k] || 0) + delta / STARTS.length;
      all.push([delta, o, d, s]);
    }
  }
  all.sort((x, y) => Math.abs(y[0]) - Math.abs(x[0]));
  res.top = all.slice(0, 12);
  const pv = Object.values(res.pairs);
  res.pairs30 = pv.filter(v => Math.abs(v) >= 30).length;
  res.pairsAny = pv.length; delete res.pairs;
  res.searches = nsearch; res.secs = (Date.now() - t1) / 1000;
  fs.writeSync(fd, JSON.stringify(res) + "\n");
  console.log(`worker ${W}: ${sc.id}: total ${(res.total / 60).toFixed(0)} h, pairs>=30min ${res.pairs30}, lost ${res.lost}, ${nsearch} searches ${res.secs.toFixed(0)} s`);
});
fs.closeSync(fd);
console.log(`worker ${W} done in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
