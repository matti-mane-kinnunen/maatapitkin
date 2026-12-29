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

/* What a pass does for one leg: {cover: "pass" | "none" | "skip", fee: [low, high] | null, unknownFee, berth, plus}.
   plus (the rule's `plus`, D-84): what an Interrail Plus Pass does to the fee - 0: included, n: included
   for n of the pass's credits, undefined: nothing, the fee is paid as with any pass. */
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
    return { cover: "pass", fee: range(r.fee, cfg) || [0, 0], unknownFee: r.fee === null, berth: r.fee === "night_berth", plus: r.plus ?? undefined };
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
  const own = (cfg.separate || {}).country_rates || {};           // by hand first (Morocco: no Greenpeace routes)
  const one = (c, k) => (own[c] || {})[k] ?? ((r.countries || {})[c] || {})[k] ?? region(c)[k] ?? r.all[k];
  return ca === cb ? one(ca, "domestic") : (one(ca, "cross_border") + one(cb, "cross_border")) / 2;
}

/* The separate-ticket price of a leg: [low, typical, high]. soon: the train leaves within
   rates.soon_days of today (bought a few days ahead: rates.soon_factor dearer). late: every ticket
   times this instead (tickets bought the day before or on the day, D-85; 0: not asked). factor: the
   traveller's (cfg.travellers[...].separate), on the ticket, not on a berth. A bus: x cfg.separate.bus_factor.
   A night ferry: + cfg.hotel_night for each night on board. */
function separatePrice(leg, places, cfg, berth = false, soon = false, factor = 1, late = 0) {
  // a berth only on the trains the night-train rule names (a seat train running at night has none)
  const s = cfg.separate, r = cfg.rates, a = places[leg.frm], b = places[leg.to];
  const f = (late || (soon && r ? r.soon_factor : 1)) * (leg.mode === "bus" ? s.bus_factor ?? 1 : 1);   // a bus: cheaper than a train
  // a night on a ferry (night flag): a cabin or a hotel night's worth, cfg.hotel_night (Matti, 12.12.2026)
  // - one for each night on board: the midnights it sails through, at least one (Portsmouth - Bilbao: two)
  const onBoard = leg.timed && leg.dep != null ? Math.max(1, Math.floor((leg.dep + leg.duration) / DAY)) : 1;
  const cabin = leg.mode === "ferry" && leg.night ? (cfg.hotel_night ?? 60) * onBoard : 0;
  const typ = (a && b ? km(a, b) * s.route_factor * rate(a.country, b.country, cfg) * f * factor : 0) + (berth ? s.night_berth : 0) + cabin;
  return [typ * (r ? r.low : s.low), typ, typ * (r ? r.high : s.high)];
}

/* steps: Router.trip's steps; startDay: the router's startDay; residence: a country code;
   today: today's day number (as startDay), for the bought-late factor (null: none);
   traveller: a key of cfg.travellers (adult, youth, senior) - the pass price and the separate-ticket factor.
   buy (D-85): "early" - the cheapest advance fares, as the rates are (trains within a week of today x
   soon_factor); "late" - every ticket x cfg.separate.late_factor; a number - every ticket x it (verdict()).
   Returns {legs, days, uncovered, separateOnly, options, best, close, notes}. */
function analyse(steps, places, cfg, startDay, residence, today = null, traveller = "adult", buy = "early") {
  const factor = ((cfg.travellers || {})[traveller] || {}).separate ?? 1;
  const late = buy === "late" ? (cfg.separate || {}).late_factor ?? 1 : typeof buy === "number" ? buy : 0;
  const legs = steps.filter(s => s.kind === "leg").map(s => {
    const c = classify(s.leg, places, cfg);
    const dep = places[s.leg.frm] || {}, arr = places[s.leg.to] || {}, day = startDay + fdiv(s.dep, DAY);
    const soon = !late && today != null && cfg.rates != null && day - today < cfg.rates.soon_days;
    return { from: s.leg.frm, to: s.leg.to, service: s.leg.service, mode: s.leg.mode || "train", night: !!s.leg.night,
             day, dep: s.dep, soon, ...c, price: separatePrice(s.leg, places, cfg, c.berth, soon, factor, late),
             home: residence != null && (dep.country === residence || arr.country === residence) };
  });
  const notes = [], noteKeys = [];     // noteKeys: the same notes as text keys for the page (D-79)
  // the home country (Interrail Global Pass): one journey out - the trains up to the first one that
  // arrives abroad - and one back - from the last one that leaves from abroad -, each on one travel day
  // with as many trains as it takes (Kuopio - Helsinki - Turku); any other train in the home country
  // needs its own ticket. interrail.com: "1 travel day to leave your country of residence ... and
  // 1 travel day to return ..., with multiple train transfers included"
  if (residence != null) {
    const C = l => [(places[l.from] || {}).country, (places[l.to] || {}).country];
    const firstOut = legs.findIndex(l => l.cover === "pass" && C(l)[1] !== residence);
    let lastIn = -1;
    legs.forEach((l, i) => { if (l.cover === "pass" && C(l)[0] !== residence) lastIn = i; });
    const homeLegs = legs.filter(l => l.cover === "pass" && l.home);
    // no pass train with an end abroad: the whole trip is at home. (firstOut < 0 alone is also a one-way
    // trip that ends at home, Paris - Mannheim - Berlin: that is the journey back, the branch below)
    if (homeLegs.length && firstOut < 0 && lastIn < 0) {
      homeLegs.forEach(l => { l.cover = "separate"; });
      notes.push(`The whole trip is in your country of residence (${residence}), where an Interrail Global Pass doesn't apply.`); noteKeys.push({ k: "note_home_only", res: residence });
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
      if (legs.some(l => l.why === "middle")) {
        notes.push(`Trains in ${residence} in the middle of the trip need their own tickets: a Global Pass covers only one journey out of your country and one back.`);
        noteKeys.push({ k: "note_home_middle", res: residence });
      }
      if (legs.some(l => l.why === "second day")) {
        notes.push(`The journey out of (or back into) ${residence} takes more than one day; the pass covers only one of them.`);
        noteKeys.push({ k: "note_home_long", res: residence });
      }
    }
  }
  if (legs.some(l => l.unknownFee)) { notes.push("Some trains need a reservation whose fee isn't in our data yet; it is not counted."); noteKeys.push({ k: "note_unknown_fee" }); }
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
  const mid = r => (r[0] + r[1]) / 2, fees = ls => [sum(ls, l => l.fee[0]), sum(ls, l => l.fee[1])];
  const options = [];
  options.push({ name: "Separate tickets", kind: "separate", price: 0, covers: [],
                 low: fixed[0] + sum(days, d => d.sep[0]), typical: fixed[1] + sum(days, d => d.sep[1]), high: fixed[2] + sum(days, d => d.sep[2]) });
  const sale = 1 - (cfg.sale_pct || 0) / 100;
  if (days.length) for (const p of cfg.passes || []) {
    const k = p.days || Infinity, price = Math.round((traveller === "adult" ? p.price : p[traveller] ?? p.price) * sale * 100) / 100;
    // an Interrail Plus Pass (p.plus; beta, D-84): a reservation whose rule says plus: 0 is included; one
    // with plus: n is included for n of the pass's credits (below: the dearest first); the rest are paid
    const included = l => !!p.plus && l.plus === 0;
    const res = d => fees(d.legs.filter(l => !included(l)));
    // best set of days: for each window start, the k days in it that save most (only those that save)
    let best = null;
    for (const s of days) {
      const end = windowEnd(s.day, p.window);
      const inside = days.filter(d => d.day >= s.day && d.day <= end)
        .map(d => [d, d.sep[1] - mid(res(d))]).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]).slice(0, k).map(([d]) => d);
      const gain = sum(inside, d => d.sep[1] - mid(res(d)));
      if (!best || gain > best.gain) best = { covers: inside, gain };
    }
    const cov = new Set(best.covers), rest = days.filter(d => !cov.has(d));
    if (!cov.size) continue;
    let fee = fees(best.covers.flatMap(d => d.legs).filter(l => !included(l))), plus;
    if (p.plus) {
      const on = best.covers.flatMap(d => d.legs).filter(l => l.fee[1] > 0);
      const free = on.filter(included), spent = spendCredits(on.filter(l => l.plus > 0), p.credits || 0);
      if (!free.length && !spent.legs.length) continue;      // it includes nothing on this trip: the same pass, dearer
      fee = [fee[0] - sum(spent.legs, l => l.fee[0]), fee[1] - sum(spent.legs, l => l.fee[1])];
      plus = { included: free.length + spent.legs.length, credits: spent.used, of: p.credits || 0,
               paid: on.length - free.length - spent.legs.length };
    }
    options.push({ name: p.name, kind: p.plus ? "plus" : p.days ? "flexi" : "continuous", price, covers: best.covers.map(d => d.date).sort(),
                   paidDays: rest.map(d => d.date), ...(plus ? { plus } : {}),
                   low: price + fee[0] + sum(rest, d => d.sep[0]) + fixed[0],
                   typical: price + mid(fee) + sum(rest, d => d.sep[1]) + fixed[1],
                   high: price + fee[1] + sum(rest, d => d.sep[2]) + fixed[2] });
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
  return { legs, days, uncovered, separateOnly, options: shown, best, close, notes, noteKeys,
           uncoveredEstimate: [sum(uncovered, l => l.price[0]), sum(uncovered, l => l.price[1]), sum(uncovered, l => l.price[2])] };
}

/* A Plus Pass's credits (D-84): which of the reservations that take credits (leg.plus > 0) to spend
   them on - the set that saves most, with the fewest credits when two save the same. A trip has a
   handful of such trains: every set is tried (the dearest twelve, should there ever be more). */
function spendCredits(legs, credits) {
  const mid = l => (l.fee[0] + l.fee[1]) / 2, ls = [...legs].sort((a, b) => mid(b) - mid(a)).slice(0, 12);
  let best = { legs: [], used: 0, saved: 0 };
  for (let m = 1; m < 1 << ls.length; m++) {
    const pick = ls.filter((l, i) => m >> i & 1), used = pick.reduce((n, l) => n + l.plus, 0), saved = pick.reduce((n, l) => n + mid(l), 0);
    if (used <= credits && (saved > best.saved || (saved === best.saved && used < best.used))) best = { legs: pick, used, saved };
  }
  return best;
}

/* Pass or separate tickets - and does it depend on when the tickets are bought? (IDEA-34, D-85)
   analyse() both ways: early (the cheapest advance fares) and late (x cfg.separate.late_factor).
   kind: "pass" - a pass is cheapest even against early tickets; "tickets" - separate tickets are
   cheapest even bought late; "depends" - tickets early, a pass late; null - no pass applies.
   breakEven: the factor on the cheapest fares from which a pass is the cheapest option (two decimals),
   looked for up to cfg.separate.late_high; null when a pass wins anyway or never does. A dearer ticket
   never makes separate tickets better against a pass, so the first such factor is found by halving. */
function verdict(steps, places, cfg, startDay, residence, today = null, traveller = "adult") {
  const run = buy => analyse(steps, places, cfg, startDay, residence, today, traveller, buy);
  const pass = f => !!f.best && f.best.kind !== "separate";
  const early = run("early"), late = run("late");
  if (early.options.length < 2 && late.options.length < 2) return { early, late, kind: null, breakEven: null };
  const kind = pass(early) ? "pass" : pass(late) ? "depends" : "tickets";
  let breakEven = null;
  if (kind !== "pass") {
    const sep = cfg.separate || {};
    let lo = 1, hi = Math.max(sep.late_high ?? 0, sep.late_factor ?? 1);
    if (pass(run(hi))) {
      for (let i = 0; i < 20 && hi - lo > 0.005; i++) { const m = (lo + hi) / 2; if (pass(run(m))) hi = m; else lo = m; }
      breakEven = Math.round(hi * 100) / 100;
    }
  }
  return { early, late, kind, breakEven };
}

/* The cheapest route (IDEA-28, Matti 11.12.2026): the same trip worked out a few ways, each priced
   with analyse() - the best ticket option plus the ferries and buses no pass covers - plus
   cfg.hotel_night for every night the route itself adds (hotel nights on the way, a night added for a
   late arrival, a stay that runs longer because nothing leaves that day). Only routes home at most
   maxLater after the fastest count, that save at least cfg.cheapest_min_saving, and none that passes the same place twice on one stretch
   (fewest_hotels can ride a night train out and back rather than sleep in a hotel). makeTrip(variant) -> {steps, startDay} or
   {fail}; variant: {key, label, objective, noFees} (noFees: a stretch with no other train keeps its
   fee trains - makeTrip passes a Router without skip as opt.fallback). Returns {fastest, cheapest, all} (cheapest null
   when no route is cheaper than the fastest). */
const VARIANTS = [
  { key: "fastest", label: "the fastest route" },
  { key: "nofees", label: "no trains with reservation fees", noFees: true },
  { key: "hotels", label: "fewest hotel nights", objective: "fewest_hotels" },
  { key: "both", label: "fewest hotel nights, no trains with reservation fees", objective: "fewest_hotels", noFees: true },
];
// a leg a pass covers only with a known paid reservation (not a night-train berth, not an unknown fee)
function hasFee(leg, places, cfg) {
  const c = classify(leg, places, cfg);
  return c.cover === "pass" && !c.berth && !!c.fee && c.fee[1] > 0;
}
// a stretch (between the trip's own stops) that comes to the same place twice
function loops(steps) {
  let seen = null;
  for (const s of steps) {
    if (s.kind === "stopover") { seen = null; continue; }
    if (s.kind !== "leg") continue;
    if (!seen) seen = new Set([s.leg.frm]);
    if (seen.has(s.leg.to)) return true;
    seen.add(s.leg.to);
  }
  return false;
}
function extraNights(steps) {
  let n = 0;
  for (const s of steps) {
    if (s.kind === "stay") n += s.nights;
    else if (s.kind === "stopover") n += Math.max(0, s.nights - s.asked);
  }
  return n;
}
function routes(makeTrip, places, cfg, residence, today = null, traveller = "adult", maxLater = DAY, buy = "early") {
  const night = cfg.hotel_night ?? 60, all = [];
  let fees = true, nights = true;          // can a variant find anything else? (each one costs a full search)
  for (const v of VARIANTS) {
    if ((v.noFees && !fees) || (v.objective === "fewest_hotels" && !nights)) continue;
    const r = makeTrip(v);
    if (!r || r.fail !== undefined) continue;
    const legs = r.steps.filter(s => s.kind === "leg");
    if (v.key === "fastest" && r.fail === undefined) {
      // no fee train on the fastest route: avoiding them changes nothing; no night added: nothing to save
      fees = legs.some(l => hasFee(l.leg, places, cfg));
      nights = extraNights(r.steps) > 0;
    }
    if (v.key !== "fastest" && loops(r.steps)) continue;
    const f = analyse(r.steps, places, cfg, r.startDay, residence, today, traveller, buy);
    const hotels = extraNights(r.steps);
    const sig = legs.map(l => l.leg.idx + "@" + l.dep).join(",");
    if (all.some(x => x.sig === sig)) continue;                 // the same route again
    all.push({ ...v, res: r, f, hotels, end: legs[legs.length - 1].arr, sig,
               total: f.best.typical + f.uncoveredEstimate[1] + hotels * night, ticket: f.best.typical + f.uncoveredEstimate[1] });
  }
  const fastest = all.find(x => x.key === "fastest") || null;
  if (!fastest) return { fastest: null, cheapest: null, all };
  const ok = all.filter(x => x !== fastest && x.end <= fastest.end + maxLater && x.total <= fastest.total - (cfg.cheapest_min_saving ?? 20));
  ok.sort((a, b) => a.total - b.total || a.end - b.end);
  return { fastest, cheapest: ok[0] || null, all };
}

const API = { classify, separatePrice, rate, analyse, verdict, spendCredits, windowEnd, km, VARIANTS, hasFee, extraNights, routes };
if (typeof module !== "undefined" && module.exports) module.exports = API;
else root.MPFares = API;
})(typeof self !== "undefined" ? self : this);
