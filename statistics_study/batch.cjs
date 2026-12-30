/* The main run: journeys from every capital (and Hamburg) with the fast search.
   For each origin, travel date and night-train setting:
     P  the exact profile of the day: every (departure, arrival) pair worth taking, per capital - the sweep
        moves the start to one minute after the earliest first departure until the day is over, so every
        "latest departure that still arrives then" is found;
     F  the journey as found when ready at a fixed time (06:00, 17:00 and the map's own start times).
   One JSON line per block. */
"use strict";
const { R, Fast, compile, DAY, mod, fdiv } = require("./fast.cjs");
const fs = require("fs");
const [W, NW, OUT] = [parseInt(process.argv[2], 10), parseInt(process.argv[3], 10), process.argv[4]];
const net = R.loadNetwork(JSON.parse(fs.readFileSync(__dirname + "/router-data.json", "utf8")));
const C = compile(net);
const MAPS = ["Helsinki", "Stockholm", "Copenhagen", "London", "Berlin", "Paris", "Rome", "Hamburg"];
const caps = Object.keys(net.places).filter(p => net.places[p].capital);
const origins = [...MAPS, ...caps.filter(c => !MAPS.includes(c)).sort()];
const DATES = ["2027-01-12", "2027-01-15", "2027-01-16", "2027-01-17"];
const OWN = { Helsinki: [300, 1020], Stockholm: [360, 960], Copenhagen: [360, 960] };
const offCache = new Map();
const off = (place, dn) => { const k = place + "|" + dn; let v = offCache.get(k); if (v === undefined) { v = R.utcOffset(net, place, dn, 720); offCache.set(k, v); } return v; };
const fd = fs.openSync(OUT, "w");
const t00 = Date.now(); let nsearch = 0;

function rec(f, origin, D) {           // [dep, arr, shift, changes, hotel nights, [leg, dep, nights before, ...]] or null
  const j = f.journey(D);
  if (!j || !j.length) return null;
  const flat = []; let nb = 0, first = null, last = null, ch = 0, hn = 0;
  for (const x of j) {
    if (x.kind === "stay") { nb = x.nights; ch++; hn += x.nights; }
    else if (x.kind === "change") { nb = 0; ch++; }
    else { flat.push(x.leg.idx, x.dep, nb); nb = 0; if (first === null) first = x.dep; last = x.arr; }
  }
  const shift = off(D, f.startDay + fdiv(last, DAY)) - off(origin, f.startDay + fdiv(first, DAY));
  return [first, last, shift, ch, hn, flat];
}

for (let oi = 0; oi < origins.length; oi++) {
  if (oi % NW !== W) continue;
  const origin = origins[oi], dests = caps.filter(c => c !== origin), isMap = MAPS.includes(origin);
  for (const date of DATES) for (const nt of [true, false]) {
    const f = new Fast(C, date, { nightTrains: nt });
    if (date === DATES[0] || isMap) {
      const pairs = {}; for (const D of dests) pairs[D] = [];
      let s = 0, steps = 0;
      while (s < DAY) {
        f.search(origin, s); nsearch++; steps++;
        let minDep = Infinity;
        for (const D of dests) {
          const b = f.best[C.pid.get(D)]; if (b < 0) continue;
          // first departure: walk back to the first leg
          let st = b; while (f.par[st] !== C.n) st = f.par[st];
          const dep = f.pdep[st], arr = f.lt[b];
          if (dep < minDep) minDep = dep;
          if (dep >= DAY) continue;
          const L = pairs[D], last = L[L.length - 1];
          if (last && arr < last[1]) throw new Error(`arrival went back: ${origin} ${D} ${date} ${nt} start ${s}`);
          if (!last || arr > last[1]) L.push(rec(f, origin, D));
          else if (dep > last[0]) L[L.length - 1] = rec(f, origin, D);
        }
        if (minDep === Infinity) break;
        s = minDep + 1;
      }
      fs.writeSync(fd, JSON.stringify({ k: "P", o: origin, date, nt: nt ? 1 : 0, steps, d: pairs }) + "\n");
    }
    const starts = [...new Set([360, 1020, ...(OWN[origin] || [])])].sort((a, b) => a - b);
    for (const s of starts) {
      f.search(origin, s); nsearch++;
      const d = {}; for (const D of dests) { const r = rec(f, origin, D); if (r) d[D] = r; }
      fs.writeSync(fd, JSON.stringify({ k: "F", o: origin, date, nt: nt ? 1 : 0, s, d }) + "\n");
    }
  }
  console.log(`${new Date().toISOString().slice(11, 19)} worker ${W}: ${origin} done (${oi + 1}/${origins.length}), ${nsearch} searches, ${((Date.now() - t00) / 1000).toFixed(0)} s`);
}
fs.closeSync(fd);
console.log(`worker ${W} finished: ${nsearch} searches in ${((Date.now() - t00) / 1000).toFixed(0)} s`);
