/* A faster earliest-arrival search with the SAME rules as src/router.js (Router.search, objective
   "fastest"), for statistics that need thousands of searches.

   It is the reference algorithm - Dijkstra over states (place, incoming leg), one label (t, c, h)
   per state, the same change times, boarding rules and hotel-night rules - with two changes that do
   not change the result:
     1. typed arrays instead of Maps and objects;
     2. before the costly boarding rules, a lower bound on what this leg could give from this state
        (first running departure at or after t + change time; changes and hotel nights can only grow);
        if the state's label already beats that bound, the leg is skipped - the same test
        Router.pareto() makes ("beaten before boarding").
   check_fast.cjs compares every label and every journey with router.js.

   Extras for what-if runs: legs can be left out (opt.skip) and synthetic legs added (addLegs). */
"use strict";
const R = require((process.env.MAATAPITKIN_REPO || __dirname + "/..") + "/src/router.js");
const DAY = 1440, INF = 0x3fffffff;
const fdiv = (a, b) => Math.floor(a / b);
const mod = (a, b) => { const r = a % b; return r < 0 ? r + b : r; };
const hm = R.hm;

/* The network in arrays. `net` is R.loadNetwork(...) (possibly with extra legs pushed). */
function compile(net) {
  const names = Object.keys(net.places);
  const pid = new Map(names.map((n, i) => [n, i]));
  // rank of a place name in JavaScript's string order (the reference heap breaks ties on the name)
  const sorted = names.slice().sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
  const rank = new Int32Array(names.length);
  sorted.forEach((n, i) => { rank[pid.get(n)] = i; });
  const n = net.legs.length;
  const C = {
    net, names, pid, rank, n,
    frm: new Int32Array(n), to: new Int32Array(n), dep: new Int32Array(n), arr: new Int32Array(n),
    dur: new Int32Array(n), night: new Uint8Array(n), timed: new Uint8Array(n), ferry: new Uint8Array(n),
    ukes: new Uint8Array(n), wmask: new Uint8Array(n), ns: new Int32Array(n), digit: new Uint8Array(n),
    hasV: new Uint8Array(n),
  };
  const nsId = new Map();
  for (let i = 0; i < n; i++) {
    const l = net.legs[i];
    if (l.idx !== i) throw new Error("leg index out of step at " + i);
    if (!pid.has(l.frm) || !pid.has(l.to)) throw new Error("unknown place in leg " + i);
    C.frm[i] = pid.get(l.frm); C.to[i] = pid.get(l.to);
    C.timed[i] = l.timed ? 1 : 0;
    C.dep[i] = l.timed ? l.dep : -1; C.arr[i] = l.timed ? l.arr : -1;
    C.dur[i] = l.duration; C.night[i] = l.night ? 1 : 0;
    C.ferry[i] = l.mode === "ferry" ? 1 : 0; C.ukes[i] = l.ukEurostar ? 1 : 0;
    let m = 0;
    if (l.weekdays === null) m = 127; else for (const d of l.weekdays) m |= 1 << d;
    C.wmask[i] = m;
    if (!nsId.has(l.ns)) nsId.set(l.ns, nsId.size);
    C.ns[i] = nsId.get(l.ns); C.digit[i] = /\d/.test(l.ns) ? 1 : 0;
    C.hasV[i] = (l.vf != null || l.vt != null) ? 1 : 0;
  }
  return C;
}

class Fast {
  /* opt: nightTrains (default true), alternatives, avoid [modes], skip: leg -> true to leave it out */
  constructor(C, startDate, opt = {}) {
    this.C = C; const net = C.net, s = net.settings;
    this.nightTrains = opt.nightTrains !== false;
    this.startDay = typeof startDate === "number" ? startDate : R.dayNum(startDate);
    this.sw = R.weekday(this.startDay);
    this.minTransfer = parseInt(opt.minTransfer ?? s.min_transfer ?? 10, 10);
    this.ferryCheckin = parseInt(s.ferry_checkin ?? 30, 10);
    this.eurostarCheckin = parseInt(s.eurostar_checkin ?? 45, 10);
    if (s.bus_transfer != null) throw new Error("bus_transfer is not supported by the fast search");
    this.nightPoint = hm(s.night_point ?? "03:00");
    this.morning = hm(s.morning_departure ?? "07:00");
    this.minStay = hm(s.min_hotel_stay ?? "0:00");
    this.maxNights = parseInt(s.max_stay_nights ?? 2, 10);
    const [q0, q1] = String(s.quiet_hours ?? "00:00-05:00").replace("–", "-").split("-");
    this.q0 = hm(q0); this.q1 = hm(q1);
    const P = C.names.length;
    this.ctFerry = new Int32Array(P); this.ctNorm = new Int32Array(P);
    this.mornAt = new Int32Array(P); this.stayAt = new Int32Array(P);
    C.names.forEach((nm, i) => {
      const here = net.places[nm] || {};
      if ("bus_transfer" in here) throw new Error("bus_transfer is not supported by the fast search");
      this.ctFerry[i] = parseInt(here.ferry_checkin ?? this.ferryCheckin, 10);
      this.ctNorm[i] = "min_transfer" in here ? parseInt(here.min_transfer, 10) : this.minTransfer;
      this.mornAt[i] = "morning_departure" in here ? hm(here.morning_departure) : this.morning;
      this.stayAt[i] = "min_hotel_stay" in here ? hm(here.min_hotel_stay) : this.minStay;
    });
    const avoid = new Set(opt.avoid || []);
    const last = this.startDay + parseInt(s.search_days ?? 14, 10);
    const out = C.names.map(() => []);
    for (const leg of net.legs) {
      if (!this.nightTrains && leg.night && leg.mode !== "ferry") continue;
      if (leg.alternative && !opt.alternatives) continue;
      if ((leg.vt != null && leg.vt < this.startDay) || (leg.vf != null && leg.vf > last)) continue;
      if (avoid.has(leg.mode)) continue;
      if (opt.skip && opt.skip(leg)) continue;
      // an ordinary departure inside the quiet hours is never boarded (board() skips every day of it)
      if (leg.timed && !leg.night && this.inQuiet(leg.dep)) continue;
      out[C.frm[leg.idx]].push(leg.idx);
    }
    this.out = out.map(a => Int32Array.from(a));
    const n = C.n;
    this.lt = new Int32Array(n + 1); this.lc = new Int32Array(n + 1); this.lh = new Int32Array(n + 1);
    this.par = new Int32Array(n + 1); this.pdep = new Int32Array(n + 1); this.seq = new Int32Array(n + 1);
    this.done = new Uint8Array(n + 1);
    this.hk = new Float64Array(1 << 16); this.hs = new Int32Array(1 << 16); this.hn = 0;
    this.stats = { pops: 0, iter: 0, boards: 0 };
  }
  inQuiet(t) { const m = mod(t, DAY); return this.q0 <= m && m < this.q1; }
  overlapsQuiet(a, b) {
    for (let d = fdiv(a, DAY) - 1; d < fdiv(b, DAY) + 1; d++)
      if (Math.max(a, d * DAY + this.q0) < Math.min(b, d * DAY + this.q1)) return true;
    return false;
  }
  nightsBetween(a, b) {
    const first = fdiv(a - this.nightPoint, DAY) * DAY + this.nightPoint + DAY;
    return first > b ? 0 : fdiv(b - first, DAY) + 1;
  }
  stayNights(a, b, nxtNight) {          // nxtNight: the next leg is a night service (or no next leg: false)
    if (nxtNight && this.inQuiet(b)) {
      const cut = fdiv(b, DAY) * DAY + this.q0 - 1;
      return cut > a ? this.nightsBetween(a, cut) : 0;
    }
    let n = this.nightsBetween(a, b);
    if (n === 0 && b > a && !nxtNight && this.overlapsQuiet(a, b)) n = 1;
    return n;
  }
  runs(i, day) {                         // does leg i run on day `day` of the search (0 = start date)?
    const C = this.C;
    if (C.hasV[i]) return R.runsOn(C.net.legs[i], this.startDay + day);
    return (C.wmask[i] >> mod(this.sw + day, 7)) & 1;
  }
  /* Router.board for a timed leg; -1 = cannot be boarded */
  board(arrival, ready, i, firstLeg) {
    const C = this.C, d0 = fdiv(ready, DAY), dep = C.dep[i], night = C.night[i], frm = C.frm[i];
    for (let k = 0; k < this.maxNights + 2; k++) {
      const t = (d0 + k) * DAY + dep;
      if (t < ready || !this.runs(i, d0 + k)) continue;
      if (!night && this.inQuiet(t)) continue;
      if (!firstLeg && this.stayNights(arrival, t, night) > 0) {
        if (fdiv(t - arrival, DAY) >= this.maxNights) return -1;
        if (mod(t, DAY) < this.mornAt[frm]) continue;
        if (t - arrival < this.stayAt[frm]) continue;
      }
      return t;
    }
    return -1;
  }
  boardUntimed(arrival, ready, i, firstLeg) {
    const C = this.C, frm = C.frm[i], night = C.night[i];
    let t = ready;
    if (!night && this.inQuiet(t)) t = fdiv(t, DAY) * DAY + this.q1;
    if (!firstLeg && this.stayNights(arrival, t, night) > 0)
      t = Math.max(t, fdiv(t, DAY) * DAY + this.mornAt[frm], arrival + this.stayAt[frm]);
    return t;
  }
  // heap of (key, state); ties on the key: place name, then the incoming leg - as the reference heap
  _less(k1, s1, k2, s2) {
    if (k1 !== k2) return k1 < k2;
    const C = this.C, n = C.n;
    const r1 = this.nodeRank[s1], r2 = this.nodeRank[s2];
    if (r1 !== r2) return r1 < r2;
    return (s1 === n ? -1 : s1) < (s2 === n ? -1 : s2);
  }
  _push(k, s) {
    if (this.hn === this.hk.length) {
      const nk = new Float64Array(this.hn * 2); nk.set(this.hk); this.hk = nk;
      const ns = new Int32Array(this.hn * 2); ns.set(this.hs); this.hs = ns;
    }
    const hk = this.hk, hs = this.hs; let i = this.hn++;
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (!this._less(k, s, hk[p], hs[p])) break;
      hk[i] = hk[p]; hs[i] = hs[p]; i = p;
    }
    hk[i] = k; hs[i] = s;
  }
  _pop() {
    const hk = this.hk, hs = this.hs, top = hs[0]; this.topKey = hk[0];
    const k = hk[--this.hn], s = hs[this.hn], n = this.hn;
    if (n) {
      let i = 0;
      for (;;) {
        let m = 2 * i + 1; if (m >= n) break;
        if (m + 1 < n && this._less(hk[m + 1], hs[m + 1], hk[m], hs[m])) m++;
        if (!this._less(hk[m], hs[m], k, s)) break;
        hk[i] = hk[m]; hs[i] = hs[m]; i = m;
      }
      hk[i] = k; hs[i] = s;
    }
    return top;
  }
  static key(c, h, t) { return (t * 256 + c) * 512 + h; }   // (t, c, h) in order; c < 256, h < 512

  search(originName, start = 0) {
    const C = this.C, n = C.n, HOME = n, origin = C.pid.get(originName);
    if (origin === undefined) throw new Error("unknown origin " + originName);
    const { lt, lc, lh, par, pdep, seq, done } = this;
    lt.fill(INF); done.fill(0); seq.fill(-1);
    this.hn = 0;
    // rank of each state's place, for heap ties: the place a leg arrives at; HOME: the origin
    if (!this.toRank) { this.toRank = new Int32Array(n + 1); for (let i = 0; i < n; i++) this.toRank[i] = C.rank[C.to[i]]; }
    this.toRank[HOME] = C.rank[origin]; this.nodeRank = this.toRank;
    lt[HOME] = start; lc[HOME] = 0; lh[HOME] = 0; par[HOME] = -1; let nseq = 0; seq[HOME] = nseq++;
    this._push(Fast.key(0, 0, start), HOME);
    const { frm, to, dep, arr, dur, night, timed, ferry, ukes, ns, digit } = C;
    const maxK = this.maxNights + 2, st = this.stats;
    while (this.hn) {
      const s = this._pop();
      if (done[s]) continue;
      done[s] = 1; st.pops++;
      const c = lc[s], h = lh[s], t = lt[s];
      const home = s === HOME, node = home ? origin : to[s];
      const outs = this.out[node], ctF = this.ctFerry[node], ctN = this.ctNorm[node];
      const sTimed = !home && timed[s], sNs = home ? -1 : ns[s], sArr = home ? -1 : arr[s], sDigit = !home && digit[s];
      for (let x = 0; x < outs.length; x++) {
        const i = outs[x];
        if (done[i]) continue;
        st.iter++;
        let ct;
        if (home) ct = 0;
        else if (sTimed && timed[i] && sNs === ns[i] && sDigit && sArr === dep[i]) ct = 0;   // the same train
        else if (ferry[i]) ct = ctF;
        else if (ukes[i]) ct = this.eurostarCheckin;
        else ct = ctN;
        let d;
        if (timed[i]) {
          // lower bound: the first running departure at or after t + ct
          const r = t + ct, d0 = fdiv(r, DAY), dp = dep[i];
          let lb = -1;
          for (let k = 0; k < maxK; k++) {
            const tt = (d0 + k) * DAY + dp;
            if (tt < r || !this.runs(i, d0 + k)) continue;
            lb = tt; break;
          }
          if (lb < 0) continue;                           // board() would find nothing either
          const ot = lt[i];
          if (ot !== INF) {
            const lbT = lb + dur[i], lbC = (home || ct === 0) ? c : c + 1;
            if (ot < lbT || (ot === lbT && (lc[i] < lbC || (lc[i] === lbC && lh[i] <= h)))) continue;
          }
          st.boards++;
          d = this.board(t, r, i, home);
          if (d < 0) continue;
        } else {
          d = this.boardUntimed(t, t + ct, i, home);
        }
        const same = !home && ct === 0 && d === t;
        const nc = c + (home || same ? 0 : 1);
        const nh = h + (home ? 0 : this.stayNights(t, d, night[i]));
        const nt = d + dur[i];
        const ot = lt[i];
        if (ot === INF || nt < ot || (nt === ot && (nc < lc[i] || (nc === lc[i] && nh < lh[i])))) {
          if (ot === INF) seq[i] = nseq++;
          lt[i] = nt; lc[i] = nc; lh[i] = nh; par[i] = s; pdep[i] = d;
          if (nc >= 256 || nh >= 512) throw new Error("label out of range for the heap key");
          this._push(Fast.key(nc, nh, nt), i);
        }
      }
    }
    // best state per place: the smallest key, the first labelled on ties (the reference walks its
    // label Map in insertion order)
    const P = C.names.length, best = new Int32Array(P).fill(-1);
    const order = [];
    for (let i = 0; i <= n; i++) if (seq[i] >= 0) order.push(i);
    order.sort((a, b) => seq[a] - seq[b]);
    for (const i of order) {
      const p = i === HOME ? origin : to[i], b = best[p];
      if (b < 0) { best[p] = i; continue; }
      if (lt[i] < lt[b] || (lt[i] === lt[b] && (lc[i] < lc[b] || (lc[i] === lc[b] && lh[i] < lh[b])))) best[p] = i;
    }
    this.best = best; this.origin = origin;
    return best;
  }
  label(place) {
    const b = this.best[this.C.pid.get(place)];
    return b < 0 ? null : [this.lc[b], this.lh[b], this.lt[b]];
  }
  /* The journey to `place` of the last search: steps as Router.journey ({kind: leg|stay|change}). */
  journey(place) {
    const C = this.C, n = C.n;
    let s = this.best[C.pid.get(place)];
    if (s === undefined || s < 0) return null;
    const legs = [];
    while (s !== n && this.par[s] !== -1) {
      legs.push({ leg: C.net.legs[s], dep: this.pdep[s], arr: this.lt[s] });
      s = this.par[s];
    }
    legs.reverse();
    const steps = [];
    legs.forEach((x, i) => {
      if (i) {
        const prev = legs[i - 1], nn = this.stayNights(prev.arr, x.dep, x.leg.night ? 1 : 0);
        if (nn) steps.push({ kind: "stay", place: x.leg.frm, from: prev.arr, to: x.dep, nights: nn });
        else if (x.dep - prev.arr > 0 || x.leg.service !== prev.leg.service)
          steps.push({ kind: "change", place: x.leg.frm, from: prev.arr, to: x.dep });
      }
      steps.push({ kind: "leg", ...x });
    });
    return steps;
  }
}

/* Synthetic legs for what-if runs: pushes them onto net.legs (after the real ones, so real leg
   numbers stay) and returns the new compiled network. spec: {frm, to, service, mode, night, slots:
   [[dep, arr, duration], ...], weekdays: null | [0..6]} */
function withLegs(baseData, specs) {
  const net = R.loadNetwork(baseData);
  for (const sp of specs) for (const [dep, arr, duration] of sp.slots) {
    const service = sp.service || "WHATIF";
    net.legs.push({ idx: net.legs.length, frm: sp.frm, to: sp.to, service, mode: sp.mode || "train", dep, arr, duration,
      night: !!sp.night, timed: true, weekdays: sp.weekdays ? new Set(sp.weekdays) : null, alternative: false,
      vf: null, vt: null, highlight: null, note: null, issue: null, checked: "", synthetic: true,
      ns: String(service).replace(/\s+/g, "").toUpperCase(), ukEurostar: false });
  }
  return net;
}

module.exports = { R, Fast, compile, withLegs, DAY, INF, hm, fdiv, mod };
