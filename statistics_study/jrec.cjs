/* A journey of the last search as a record, and its first departure.
   One case needs care: a journey that starts with a leg without a timetable (the Rome - Vatican metro,
   "20 min, any time"). The search boards it at the start time, whenever that is; what counts as the
   departure is the latest moment that still catches the first timed train: its departure, less the
   change time, less the ride. A journey of such legs only (Rome -> Vatican) can leave at any time. */
"use strict";
const { R, DAY, fdiv } = require("./fast.cjs");

function make(net, C) {
  const offCache = new Map();
  const off = (place, dn) => { const k = place + "|" + dn; let v = offCache.get(k); if (v === undefined) { v = R.utcOffset(net, place, dn, 720); offCache.set(k, v); } return v; };

  /* {dep, arr, anytime?, adj?} for destination D, or null */
  function first(f, D) {
    const b = f.best[C.pid.get(D)];
    if (b === undefined || b < 0 || b === C.n) return null;
    let st = b, second = -1;
    while (f.par[st] !== C.n) { second = st; st = f.par[st]; }
    const arr = f.lt[b];
    if (C.timed[st]) return { dep: f.pdep[st], arr };
    if (second < 0) return { dep: f.pdep[st], arr, anytime: true };          // only the untimed leg
    if (!C.timed[second]) return { dep: f.pdep[st], arr };                     // two untimed legs first: as found
    const place = C.to[st], t1 = f.pdep[second];
    const ct = C.ferry[second] ? f.ctFerry[place] : C.ukes[second] ? f.eurostarCheckin : f.ctNorm[place];
    const eff = t1 - ct - C.dur[st];
    const ok = eff >= f.pdep[st] && (C.night[st] || !f.inQuiet(eff)) && f.stayNights(eff + C.dur[st], t1, C.night[second]) === 0;
    return ok ? { dep: eff, arr, adj: eff } : { dep: f.pdep[st], arr };
  }

  /* [dep, arr, shift, changes, hotel nights, [leg, dep, nights before, ...]] */
  function rec(f, origin, D, e) {
    const j = f.journey(D); if (!j || !j.length) return null;
    const flat = []; let nb = 0, dep0 = null, last = null, ch = 0, hn = 0, nlegs = 0;
    for (const x of j) {
      if (x.kind === "stay") {
        if (e && e.adj != null && nlegs === 1) { ch++; nb = 0; }      // the wait for the first train is only a change now
        else { nb = x.nights; ch++; hn += x.nights; }
      } else if (x.kind === "change") { nb = 0; ch++; }
      else {
        const d = (e && e.adj != null && nlegs === 0) ? e.adj : x.dep;
        flat.push(x.leg.idx, d, nb); nb = 0; if (dep0 === null) dep0 = d; last = x.arr; nlegs++;
      }
    }
    return [dep0, last, off(D, f.startDay + fdiv(last, DAY)) - off(origin, f.startDay + fdiv(dep0, DAY)), ch, hn, flat];
  }
  return { first, rec, off };
}
module.exports = { make };
