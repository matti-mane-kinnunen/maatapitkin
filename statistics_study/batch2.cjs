/* The journeys. Per origin, travel date and night-train setting: the profile of the day (every departure worth
   taking) and the journeys when ready at 06:00 / 17:00. The first departure is worked out by jrec.cjs, which
   knows about legs without a timetable. (batch.cjs is the first version, without that; kept for the record.)
     node batch2.cjs "Rome,Algiers,..." out/file.jsonl        a list of origins
     node batch2.cjs all out/batch0.jsonl 0 2                 all 49 capitals and Hamburg: worker 0 of 2 (then 1 of 2) */
"use strict";
const { R, Fast, compile, DAY } = require("./fast.cjs");
const fs = require("fs");
const OUT = process.argv[3], W = parseInt(process.argv[4] || "0", 10), NW = parseInt(process.argv[5] || "1", 10);
const net = R.loadNetwork(JSON.parse(fs.readFileSync(__dirname + "/router-data.json", "utf8")));
const C = compile(net), J = require("./jrec.cjs").make(net, C);
const MAPS = ["Helsinki", "Stockholm", "Copenhagen", "London", "Berlin", "Paris", "Rome", "Hamburg"];
const caps = Object.keys(net.places).filter(p => net.places[p].capital);
const list = process.argv[2] === "all" ? [...MAPS, ...caps.filter(c => !MAPS.includes(c))].filter((_, i) => i % NW === W) : process.argv[2].split(",");
console.log(`origins (${list.length}): ${list.join(", ")}`);
const DATES = ["2027-01-12", "2027-01-15", "2027-01-16", "2027-01-17"];
const OWN = { Helsinki: [300, 1020], Stockholm: [360, 960], Copenhagen: [360, 960] };
const fd = fs.openSync(OUT, "w"); const t00 = Date.now(); let nsearch = 0;
for (const origin of list) {
  if (!net.places[origin]) throw new Error("unknown origin " + origin);
  const dests = caps.filter(c => c !== origin), isMap = MAPS.includes(origin);
  for (const date of DATES) for (const nt of [true, false]) {
    const f = new Fast(C, date, { nightTrains: nt });
    if (date === DATES[0] || isMap) {
      const pairs = {}; for (const D of dests) pairs[D] = [];
      let s = 0, steps = 0;
      while (s < DAY) {
        f.search(origin, s); nsearch++; steps++;
        let minDep = Infinity;
        for (const D of dests) {
          const e = J.first(f, D); if (!e) continue;
          const L = pairs[D], last = L[L.length - 1];
          if (e.anytime) { if (!last) L.push(J.rec(f, origin, D, e)); continue; }
          if (e.dep < minDep) minDep = e.dep;
          if (e.dep >= DAY) continue;
          if (last && e.arr < last[1]) throw new Error(`arrival went back: ${origin} ${D} ${date} ${nt} start ${s}`);
          if (!last || e.arr > last[1]) L.push(J.rec(f, origin, D, e));
          else if (e.dep > last[0]) L[L.length - 1] = J.rec(f, origin, D, e);
        }
        if (minDep === Infinity) break;
        s = Math.max(s + 1, minDep + 1);
      }
      fs.writeSync(fd, JSON.stringify({ k: "P", o: origin, date, nt: nt ? 1 : 0, steps, d: pairs }) + "\n");
    }
    const starts = [...new Set([360, 1020, ...(OWN[origin] || [])])].sort((a, b) => a - b);
    for (const s of starts) {
      f.search(origin, s); nsearch++;
      const d = {}; for (const D of dests) { const r = J.rec(f, origin, D, null); if (r) d[D] = r; }
      fs.writeSync(fd, JSON.stringify({ k: "F", o: origin, date, nt: nt ? 1 : 0, s, d }) + "\n");
    }
  }
  console.log(`${new Date().toISOString().slice(11, 19)} ${origin} done, ${nsearch} searches, ${((Date.now() - t00) / 1000).toFixed(0)} s`);
}
fs.closeSync(fd);
console.log(`finished: ${nsearch} searches in ${((Date.now() - t00) / 1000).toFixed(0)} s`);
