const { R, Fast, compile, DAY } = require("./fast.cjs");
const fs = require("fs");
const net = R.loadNetwork(JSON.parse(fs.readFileSync(__dirname + "/router-data.json", "utf8")));
const C = compile(net);
for (const nt of [true, false]) for (const s of [450, 451, 600, 888, 889, 1000]) {
  const f = new Fast(C, "2027-01-12", { nightTrains: nt }); f.search("Paris", s);
  const j = f.journey("Tunis");
  if (!j || !j.length) { console.log(nt, s, "unreachable"); continue; }
  console.log(nt, s, j.map(x => x.kind === "leg" ? `${x.leg.frm}>${x.leg.to} ${x.leg.service}${x.leg.night ? " N" : ""} ${Math.floor(x.dep/1440)}d${R.clock(x.dep)}-${Math.floor(x.arr/1440)}d${R.clock(x.arr)}` : `[${x.kind} ${x.place} ${x.nights || ""}]`).join(" | "));
}
