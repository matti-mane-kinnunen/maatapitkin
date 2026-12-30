/* Travel times between ALL places (not only capitals), for choosing candidate links. From every place,
   ready at 06:00, 10:00, 14:00 and 17:00 on Tue 12.1.2027, night trains allowed:
     t     per destination the shortest "first departure to arrival" among the four (minutes, time zones corrected)
     a360, a1020   arrival (minutes since Tuesday 00:00, local clock) when ready at 06:00 / 17:00
   Rough on purpose - a screen for candidates, not a result. */
"use strict";
const { R, Fast, compile, DAY, fdiv } = require("./fast.cjs");
const fs = require("fs");
const [W, NW, OUT] = [parseInt(process.argv[2], 10), parseInt(process.argv[3], 10), process.argv[4]];
const net = R.loadNetwork(JSON.parse(fs.readFileSync(__dirname + "/router-data.json", "utf8")));
const C = compile(net), names = C.names, n = C.n;
const offCache = new Map();
const off = (p, dn) => { const k = p + "|" + dn; let v = offCache.get(k); if (v === undefined) { v = R.utcOffset(net, p, dn, 720); offCache.set(k, v); } return v; };
const f = new Fast(C, "2027-01-12", { nightTrains: true });
const fd = fs.openSync(OUT, "w"); const t0 = Date.now();
for (let oi = 0; oi < names.length; oi++) {
  if (oi % NW !== W) continue;
  const o = names[oi], best = new Int32Array(names.length).fill(-1), arrs = {};
  for (const s of [360, 600, 840, 1020]) {
    f.search(o, s);
    const a = new Int32Array(names.length).fill(-1);
    for (let p = 0; p < names.length; p++) {
      const b = f.best[p]; if (b < 0 || b === n) continue;
      let st = b; while (f.par[st] !== n) st = f.par[st];
      const dep = f.pdep[st], arr = f.lt[b];
      a[p] = arr;
      const d = arr - dep - (off(names[p], f.startDay + fdiv(arr, DAY)) - off(o, f.startDay + fdiv(dep, DAY)));
      if (best[p] < 0 || d < best[p]) best[p] = d;
    }
    if (s === 360 || s === 1020) arrs["a" + s] = Array.from(a);
  }
  fs.writeSync(fd, JSON.stringify({ o, t: Array.from(best), ...arrs }) + "\n");
  if (oi % 40 === W) console.log(`worker ${W}: ${oi}/${names.length} ${((Date.now() - t0) / 1000).toFixed(0)} s`);
}
fs.closeSync(fd); console.log(`worker ${W} done in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
