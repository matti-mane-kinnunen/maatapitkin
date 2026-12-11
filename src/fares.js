/* Fares for the trip planner (IDEA-28, D-75): Interrail travel days and "pass or separate
   tickets?" for a trip worked out by Router.trip (src/router.js). Browser and Node, like router.js.
   Rough by design: pass prices are list prices, reservation fees are Interrail's own, separate
   tickets are per-km averages shown as a range (data/fares_rates.yaml, from Greenpeace). Nothing here books or promises. */
(function (root) {
"use strict";
const R = typeof module !== "undefined" && module.exports ? require("./router.js") : root.MPRouter;
const DAY = R.DAY, fdiv = (a, b) => Math.floor(a / b);

function km(a, b) {
  const rad = x => x * Math.PI / 180;
  const h = Math.sin((rad(b.lat) - rad(a.lat)) / 2) ** 2
    + Math.cos(rad(a.lat)) * Math.cos(rad(b.lat)) * Math.sin((rad(b.lon) - rad(a.lon)) / 2) ** 2;
  return 6371 * 2 * Math.asin(Math.sqrt(h));
}
const isoDay = n => new Date(n * 864e5).toISOString().slice(0, 10);
const dayOfIso = s => Math.round(Date.parse(s + "T00:00:00Z") / 864e5);
// last day (day number) of a pass window that starts on day n: 15d, 22d, 1m, 2m, 3m
function windowEnd(n, w) {
  const m = /^(\d+)([dm])$/.exec(w);
  if (!m) throw new Error("bad window " + w);
  if (m[2] === "d") return n + +m[1] - 1;
  const d = new Date(n * 864e5);
  return dayOfIso(new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth() + +m[1], d.getUTCDate())).toISOString().slice(0, 10)) - 1;
}
const range = (v, cfg) => v == null ? null : Array.isArray(v) ? v : v === "night_berth" ? [cfg.separate.night_berth, cfg.separate.night_berth] : [v, v];

/* What a pass does for one leg: {cover: "pass" | "none" | "skip", fee: [low, high] | null, unknownFee} */
function classify(leg, places, cfg) {
  if (leg.mode === "local") return { cover: "skip", fee: null };
  const a = (places[leg.frm] || {}).country, b = (places[leg.to] || {}).country, svc = String(leg.service || "");
  for (const r of cfg.rules || []) {
    if (r.service && !new RegExp(r.service, "i").test(svc)) continue;
    if (r.night != null && !!leg.night !== r.night) continue;
    if (r.mode && r.mode !== (leg.mode || "train")) continue;
    if (r.countries) {
      const [x, y] = r.countries;
      const ok = (p, q) => (x === "*" || x === p) && (y === "*" || y === q);
      if (!ok(a, b) && !ok(b, a)) continue;
    }
    if (r.cover === "none") return { cover: "none", fee: null };
    if ((leg.mode || "train") !== "train" && !r.cover) break;     // a rule for trains never covers a bus or ferry
    return { cover: "pass", fee: range(r.fee, cfg) || [0, 0], unknownFee: r.fee === null, berth: r.fee === "night_berth" };
  }
  if ((leg.mode || "train") !== "train") return { cover: "none", fee: null };
  return { cover: "pass", fee: [0, 0] };
}

/* EUR per km for a leg from a to b (countries): cfg.rates (data/fares_rates.yaml, from Greenpeace's
   2025 fare survey) - a country's domestic rate inside it, the mean of the two countries' cross-border
   rates across a border, falling back to the country's region and then to all routes; without
   cfg.rates the flat cfg.separate.per_km. */
function rate(ca, cb, cfg) {
  const r = cfg.rates;
  if (!r) return cfg.separate.per_km;
  const region = c => Object.values(r.regions || {}).find(g => g.countries.split(" ").includes(c)) || {};
  const one = (c, k) => ((r.countries || {})[c] || {})[k] ?? region(c)[k] ?? r.all[k];
  return ca === cb ? one(ca, "domestic") : (one(ca, "cross_border") + one(cb, "cross_border")) / 2;
}

/* The separate-ticket price of a leg: [low, typical, high]. soon: the train leaves within
   rates.soon_days of today (bought late: rates.soon_factor dearer). factor: the traveller's
   (cfg.travellers[...].separate), on the ticket, not on a berth. */
function separatePrice(leg, places, cfg, berth = false, soon = false, factor = 1) {
  // a berth only on the trains the night-train rule names (a seat train running at night has none)
  const s = cfg.separate, r = cfg.rates, a = places[leg.frm], b = places[leg.to];
  const f = soon && r ? r.soon_factor : 1;
  const typ = (a && b ? km(a, b) * s.route_factor * rate(a.country, b.country, cfg) * f * factor : 0) + (berth ? s.night_berth : 0);
  return [typ * (r ? r.low : s.low), typ, typ * (r ? r.high : s.high)];
}

/* steps: Router.trip's steps; startDay: the router's startDay; residence: a country code;
   today: today's day number (as startDay), for the bought-late factor (null: none);
   traveller: a key of cfg.travellers (adult, youth, senior) - the pass price and the separate-ticket factor.
   Returns {legs, days, uncovered, separateOnly, options, best, close, notes}. */
function analyse(steps, places, cfg, startDay, residence, today = null, traveller = "adult") {
  const factor = ((cfg.travellers || {})[traveller] || {}).separate ?? 1;
  const legs = steps.filter(s => s.kind === "leg").map(s => {
    const c = classify(s.leg, places, cfg);
    const dep = places[s.leg.frm] || {}, arr = places[s.leg.to] || {}, day = startDay + fdiv(s.dep, DAY);
    const soon = today != null && cfg.rates != null && day - today < cfg.rates.soon_days;
    return { from: s.leg.frm, to: s.leg.to, service: s.leg.service, mode: s.leg.mode || "train", night: !!s.leg.night,
             day, dep: s.dep, soon, ...c, price: separatePrice(s.leg, places, cfg, c.berth, soon, factor),
             home: residence != null && (dep.country === residence || arr.country === residence) };
  });
  const notes = [];
  // the home country (Interrail Global Pass): one journey out - the trains up to the first one that
  // arrives abroad - and one back - from the last one that leaves from abroad -, each on one day;
  // any other train in the home country needs its own ticket
  if (residence != null) {
    const C = l => [(places[l.from] || {}).country, (places[l.to] || {}).country];
    const firstOut = legs.findIndex(l => l.cover === "pass" && C(l)[1] !== residence);
    let lastIn = -1;
    legs.forEach((l, i) => { if (l.cover === "pass" && C(l)[0] !== residence) lastIn = i; });
    const homeLegs = legs.filter(l => l.cover === "pass" && l.home);
    if (homeLegs.length && firstOut < 0) {
      homeLegs.forEach(l => { l.cover = "separate"; });
      notes.push(`The whole trip is in your country of residence (${residence}), where an Interrail Global Pass doesn't apply.`);
    } else if (homeLegs.length) {
      const dayOf = l => (l || {}).day;
      const outDay = dayOf(legs.find((l, i) => i <= firstOut && l.cover === "pass" && l.home));
      const inDay = dayOf(legs.find((l, i) => i >= lastIn && l.cover === "pass" && l.home));
      legs.forEach((l, i) => {
        if (l.cover !== "pass" || !l.home) return;
        const isOut = i <= firstOut, isIn = i >= lastIn;
        if (!isOut && !isIn) { l.cover = "separate"; l.why = "middle"; }
        else if (!(isOut && l.day === outDay) && !(isIn && l.day === inDay)) { l.cover = "separate"; l.why = "second day"; }
      });
      if (legs.some(l => l.why === "middle"))
        notes.push(`Trains in ${residence} in the middle of the trip need their own tickets: a Global Pass covers only one journey out of your country and one back.`);
      if (legs.some(l => l.why === "second day"))
        notes.push(`The journey out of (or back into) ${residence} takes more than one day; the pass covers only one of them.`);
    }
  }
  if (legs.some(l => l.unknownFee)) notes.push("Some trains need a reservation whose fee isn't in our data yet; it is not counted.");
  // pass days: distinct departure dates of covered legs
  const byDay = new Map();
  for (const l of legs) if (l.cover === "pass") {
    if (!byDay.has(l.day)) byDay.set(l.day, { day: l.day, date: isoDay(l.day), legs: [], sep: [0, 0, 0], res: [0, 0] });
    const d = byDay.get(l.day);
    d.legs.push(l);
    l.price.forEach((v, i) => { d.sep[i] += v; });
    d.res[0] += l.fee[0]; d.res[1] += l.fee[1];
  }
  const days = [...byDay.values()].sort((a, b) => a.day - b.day);
  const sum = (xs, f) => xs.reduce((n, x) => n + f(x), 0);
  const separateOnly = legs.filter(l => l.cover === "separate");
  const uncovered = legs.filter(l => l.cover === "none");
  const fixed = [sum(separateOnly, l => l.price[0]), sum(separateOnly, l => l.price[1]), sum(separateOnly, l => l.price[2])];
  const resTyp = d => (d.res[0] + d.res[1]) / 2;
  const options = [];
  options.push({ name: "Separate tickets", kind: "separate", price: 0, covers: [],
                 low: fixed[0] + sum(days, d => d.sep[0]), typical: fixed[1] + sum(days, d => d.sep[1]), high: fixed[2] + sum(days, d => d.sep[2]) });
  const sale = 1 - (cfg.sale_pct || 0) / 100;
  if (days.length) for (const p of cfg.passes || []) {
    const k = p.days || Infinity, price = Math.round((traveller === "adult" ? p.price : p[traveller] ?? p.price) * sale * 100) / 100;
    // best set of days: for each window start, the k days in it that save most (only those that save)
    let best = null;
    for (const s of days) {
      const end = windowEnd(s.day, p.window);
      const inside = days.filter(d => d.day >= s.day && d.day <= end)
        .map(d => [d, d.sep[1] - resTyp(d)]).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]).slice(0, k).map(([d]) => d);
      const gain = sum(inside, d => d.sep[1] - resTyp(d));
      if (!best || gain > best.gain) best = { covers: inside, gain };
    }
    const cov = new Set(best.covers), rest = days.filter(d => !cov.has(d));
    if (!cov.size) continue;
    options.push({ name: p.name, kind: p.days ? "flexi" : "continuous", price, covers: best.covers.map(d => d.date).sort(),
                   paidDays: rest.map(d => d.date),
                   low: price + sum(best.covers, d => d.res[0]) + sum(rest, d => d.sep[0]) + fixed[0],
                   typical: price + sum(best.covers, d => resTyp(d)) + sum(rest, d => d.sep[1]) + fixed[1],
                   high: price + sum(best.covers, d => d.res[1]) + sum(rest, d => d.sep[2]) + fixed[2] });
  }
  options.sort((a, b) => a.typical - b.typical || a.price - b.price);
  // keep only the cheapest pass of each kind that covers the same days (a 7-day pass for 4 days is no news)
  const seen = new Set(), shown = [];
  for (const o of options) {
    const key = o.kind + "|" + (o.covers || []).join(",");
    if (o.kind !== "separate" && seen.has(key)) continue;
    seen.add(key); shown.push(o);
  }
  const best = shown[0], second = shown[1];
  const close = !!second && second.typical - best.typical < 0.1 * best.typical;
  return { legs, days, uncovered, separateOnly, options: shown, best, close, notes,
           uncoveredEstimate: [sum(uncovered, l => l.price[0]), sum(uncovered, l => l.price[1]), sum(uncovered, l => l.price[2])] };
}

const API = { classify, separatePrice, rate, analyse, windowEnd, km };
if (typeof module !== "undefined" && module.exports) module.exports = API;
else root.MPFares = API;
})(typeof self !== "undefined" ? self : this);
