// Does fast.cjs give exactly what src/router.js gives? Every label, every parent, every best state.
const { R, Fast, compile } = require("./fast.cjs");
const fs = require("fs");
const data = JSON.parse(fs.readFileSync(__dirname + "/router-data.json", "utf8"));
const net = R.loadNetwork(data);
const C = compile(net);
const args = process.argv.slice(2);
const N = parseInt(args[0] || "12", 10), seed0 = parseInt(args[1] || "1", 10);
let seed = seed0; const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
const caps = Object.keys(net.places).filter(p => net.places[p].capital);
const all = Object.keys(net.places);
const dates = ["2027-01-12", "2027-01-15", "2027-01-16", "2027-01-17", "2027-01-13"];
let bad = 0, tRef = 0, tFast = 0, states = 0;
for (let k = 0; k < N; k++) {
  const origin = k < 3 ? ["Helsinki", "Stockholm", "Rome"][k] : (rnd() < 0.7 ? caps[Math.floor(rnd() * caps.length)] : all[Math.floor(rnd() * all.length)]);
  const date = k < 3 ? dates[0] : dates[Math.floor(rnd() * dates.length)];
  const start = k < 3 ? [1020, 960, 360][k] : Math.floor(rnd() * 1440);
  const nightTrains = k < 3 ? true : rnd() < 0.5;
  let t0 = Date.now();
  const ref = new R.Router(net, date, { nightTrains }); const rb = ref.search(origin, start, "fastest");
  let t1 = Date.now();
  const f = new Fast(C, date, { nightTrains }); const fb = f.search(origin, start);
  let t2 = Date.now(); tRef += t1 - t0; tFast += t2 - t1;
  const probs = [];
  let nlab = 0;
  for (const [st, v] of ref._lab) {
    nlab++;
    const i = st === -1 ? C.n : st;
    if (f.lt[i] !== v.l[2] || f.lc[i] !== v.l[0] || f.lh[i] !== v.l[1]) { probs.push(`label ${st}: ref ${v.l} fast ${[f.lc[i], f.lh[i], f.lt[i]]}`); continue; }
    const p = ref._parent.get(st);
    if (p) { const pp = p[0] === -1 ? C.n : p[0]; if (f.par[i] !== pp || f.pdep[i] !== p[1]) probs.push(`parent ${st}: ref ${p} fast ${[f.par[i], f.pdep[i]]}`); }
  }
  let flab = 0; for (let i = 0; i <= C.n; i++) if (f.lt[i] !== 0x3fffffff) flab++;
  if (flab !== nlab) probs.push(`labelled states: ref ${nlab} fast ${flab}`);
  for (const [node, st] of rb) { const b = fb[C.pid.get(node)]; if ((st === -1 ? C.n : st) !== b) probs.push(`best ${node}: ref ${st} fast ${b}`); }
  // journeys, step by step, for every place
  for (const p of all) {
    const a = ref.journey(p), b = f.journey(p);
    const norm = j => j ? j.map(x => x.kind === "leg" ? ["l", x.leg.idx, x.dep, x.arr] : [x.kind, x.place, x.from, x.to, x.nights || 0]) : null;
    if (JSON.stringify(norm(a)) !== JSON.stringify(norm(b))) probs.push(`journey ${p} differs`);
  }
  states += nlab;
  if (probs.length) { bad++; console.log(`DIFF ${origin} ${date} ${R.clock(start)} nt=${nightTrains}: ${probs.length} problems; first: ${probs.slice(0, 3).join(" | ")}`); }
  else console.log(`same  ${origin} ${date} ${R.clock(start)} nt=${nightTrains}: ${nlab} states, ref ${t1 - t0} ms, fast ${t2 - t1} ms (boards ${f.stats.boards}, iter ${f.stats.iter})`);
}
console.log(`\n${N - bad}/${N} cases identical; reference ${(tRef / N).toFixed(0)} ms, fast ${(tFast / N).toFixed(0)} ms per search`);
process.exit(bad ? 1 : 0);
