/* Second pass over the Tuesday profiles: weekly services.
   The sweep of the day keeps, per destination, every (departure, arrival) pair of Tuesday. A pair whose
   arrival is also reached by a departure AFTER Tuesday is not a reason to leave on Tuesday (Paris -> Tunis:
   the Saturday ferry, whenever one sets out). For every origin and night-train setting this pass gives
     dominated: destinations whose last Tuesday pair is such a pair -> dropped by stats.py;
     later:     for destinations then left with no Tuesday pair, the first journey after Tuesday, on its
                latest departure (the sweep goes on until that arrival is lost).
     node patch.cjs worker workers out.jsonl batchfile [batchfile ...]                                    */
"use strict";
const { R, Fast, compile, DAY, fdiv } = require("./fast.cjs");
const fs = require("fs");
const [W, NW, OUT] = [parseInt(process.argv[2], 10), parseInt(process.argv[3], 10), process.argv[4]];
const net = R.loadNetwork(JSON.parse(fs.readFileSync(__dirname + "/router-data.json", "utf8")));
const C = compile(net), J = require("./jrec.cjs").make(net, C), DATE = "2027-01-12";
const blocks = [];
for (const fn of process.argv.slice(5)) for (const line of fs.readFileSync(fn, "utf8").split("\n")) {
  if (!line) continue; const r = JSON.parse(line); if (r.k === "P" && r.date === DATE) blocks.push(r);
}
const fd = fs.openSync(OUT, "w"); const t0 = Date.now(); let ns = 0;
blocks.forEach((b, bi) => {
  if (bi % NW !== W) return;
  const f = new Fast(C, DATE, { nightTrains: !!b.nt });
  f.search(b.o, DAY); ns++;
  const dominated = [], open = new Map(), later = {};
  for (const D of Object.keys(b.d)) {
    const L = b.d[D], e = J.first(f, D); if (!e || e.anytime) continue;
    let n = L.length;
    if (n && L[n - 1][1] === e.arr) { dominated.push(D); n--; }
    if (n === 0) { open.set(D, e); later[D] = J.rec(f, b.o, D, e); }
  }
  let guard = 0;
  while (open.size && guard++ < 600) {
    let s = Infinity; for (const [, e] of open) if (e.dep < s) s = e.dep;
    s += 1; if (s > 8 * DAY) break;
    f.search(b.o, s); ns++;
    for (const [D, e] of [...open]) {
      const nw = J.first(f, D);
      if (nw && nw.arr === e.arr) { if (nw.dep > e.dep) { open.set(D, nw); later[D] = J.rec(f, b.o, D, nw); } }
      else open.delete(D);
    }
  }
  fs.writeSync(fd, JSON.stringify({ k: "X", o: b.o, nt: b.nt, dominated, later }) + "\n");
  if (dominated.length) console.log(`${b.o} nt=${b.nt}: dropped ${dominated.join(", ")}; leaves later: ${Object.keys(later).map(D => D + " +" + fdiv(later[D][0], DAY) + "d").join(", ") || "-"}`);
});
fs.closeSync(fd); console.log(`worker ${W} done: ${ns} searches, ${((Date.now() - t0) / 1000).toFixed(0)} s`);
