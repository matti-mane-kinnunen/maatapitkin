const R = require((process.env.MAATAPITKIN_REPO || __dirname + "/..") + "/src/router.js");
const fs = require("fs");
const net = R.loadNetwork(JSON.parse(fs.readFileSync(__dirname + "/router-data.json", "utf8")));
console.log("legs", net.legs.length);
for (const [origin, st] of [["Helsinki","17:00"],["Stockholm","16:00"],["Rome","06:00"]]) {
  let t0 = Date.now();
  const r = new R.Router(net, "2027-01-12", {nightTrains: true});
  const best = r.search(origin, R.hm(st), "fastest");
  const t1 = Date.now();
  const j = r.journey("Paris"); const legs = j.filter(x => x.kind === "leg");
  console.log(origin, st, "search ms", t1 - t0, "states", r._lab.size, "Paris dep", R.clock(legs[0].dep), "arr day", Math.floor(legs[legs.length-1].arr/1440), R.clock(legs[legs.length-1].arr));
}
