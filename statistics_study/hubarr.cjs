/* For the night-train screen: from each hub, ready at each full hour 05:00-12:00 on the Tuesday, the arrival
   at every capital (minutes since Tuesday 00:00, local clock; -1 = not reached). */
"use strict";
const { R, Fast, compile } = require("./fast.cjs");
const fs = require("fs");
const [W, NW, OUT] = [parseInt(process.argv[2], 10), parseInt(process.argv[3], 10), process.argv[4]];
const net = R.loadNetwork(JSON.parse(fs.readFileSync(__dirname + "/router-data.json", "utf8")));
const C = compile(net), hubs = JSON.parse(fs.readFileSync(__dirname + "/out/hubs.json", "utf8"));
const caps = Object.keys(net.places).filter(p => net.places[p].capital);
const f = new Fast(C, "2027-01-12", { nightTrains: true });
const fd = fs.openSync(OUT, "w"); const t0 = Date.now();
hubs.forEach((o, i) => {
  if (i % NW !== W) return;
  const h = {};
  for (let s = 300; s <= 720; s += 60) { f.search(o, s); h[s] = caps.map(d => { const b = f.best[C.pid.get(d)]; return b < 0 ? -1 : f.lt[b]; }); }
  fs.writeSync(fd, JSON.stringify({ o, h }) + "\n");
});
fs.closeSync(fd); console.log(`worker ${W} done in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
