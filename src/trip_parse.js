/* The trip planner's sentence reader (IDEA-28, D-75): "start from Stockholm, visit Paris, Milan,
   Vienna and Berlin, one night in each, back to Stockholm" -> {start, stops, end, date, ...}.
   Deterministic and in the browser - never an LLM (Matti, Q-10): the city list it fills is the
   real input and the place to fix its mistakes. English words in v1; place names in every
   language we have (places.yaml aliases, names.yaml) and nearby towns (nearby.yaml -> their hub).
   vocab: [[name, place, near?]], near = {town, by, time}. today: "YYYY-MM-DD" (dates without a
   year are the next such date). */
(function (root) {
"use strict";
const TR = { "ø": "o", "æ": "ae", "ß": "ss", "ł": "l", "đ": "d", "ı": "i", "œ": "oe", "þ": "th", "ð": "d" };
function norm(s) {
  return String(s).toLowerCase().replace(/[øæßłđıœþð]/g, c => TR[c]).normalize("NFD")
    .replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9]+/g, " ").trim();
}
const NUM = { one: 1, a: 1, an: 1, single: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7 };
const MONTHS = { jan: 1, january: 1, feb: 2, february: 2, mar: 3, march: 3, apr: 4, april: 4, may: 5, jun: 6, june: 6,
  jul: 7, july: 7, aug: 8, august: 8, sep: 9, sept: 9, september: 9, oct: 10, october: 10, nov: 11, november: 11, dec: 12, december: 12 };
const STOP = new Set(("i id would like love want wish plan planning to and then from start starting in at on for each every " +
  "visit visiting see seeing via stay staying night nights day days return returning back home go going travel travelling " +
  "traveling trip train trains by with without no not avoid avoiding the a an of my we our us me please also maybe around " +
  "about week weekend leave leaving depart departing end ending finish finishing first next after before finally cities " +
  "city capital capitals europe ticket tickets interrail eurail pass passes cheap cheapest fast fastest best route sleeper " +
  "overnight there here this that it is are be can could should how much cost costs separate rail by monday tuesday " +
  "wednesday thursday friday saturday sunday morning evening").split(" "));
const START_W = new Set(["from", "start", "starting", "leave", "leaving", "depart", "departing", "begin", "beginning"]);
const END_W = new Set(["return", "returning", "back", "end", "ending", "finish", "finishing", "home"]);

function lev(a, b, max) {
  if (Math.abs(a.length - b.length) > max) return max + 1;
  let prev = Array.from({ length: b.length + 1 }, (_, j) => j);
  for (let i = 1; i <= a.length; i++) {
    const cur = [i];
    let best = i;
    for (let j = 1; j <= b.length; j++) {
      cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      best = Math.min(best, cur[j]);
    }
    if (best > max) return max + 1;
    prev = cur;
  }
  return prev[b.length];
}

function makeVocab(list) {
  const byName = new Map(), single = [];
  let maxWords = 1;
  for (const [name, place, near] of list) {
    const n = norm(name);
    if (!n || byName.has(n)) continue;
    const e = { name, place, near: near || null };
    byName.set(n, e);
    const w = n.split(" ").length;
    maxWords = Math.max(maxWords, w);
    if (w === 1 && n.length >= 4) single.push([n, e]);
  }
  return { byName, single, maxWords };
}

const iso = (y, m, d) => `${y}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
function fixYear(m, d, y, today) {
  if (y) return iso(y < 100 ? 2000 + y : y, m, d);
  const t = today.split("-").map(Number);
  let yy = t[0];
  if (iso(yy, m, d) < today) yy++;
  return iso(yy, m, d);
}
const valid = (m, d) => m >= 1 && m <= 12 && d >= 1 && d <= 31;
// a day the calendar has: not 31.4. or 29.2.2027 (the page's date field would empty itself on one)
const real = s => { const [y, m, d] = s.split("-").map(Number), t = new Date(Date.UTC(y, m - 1, d));
  return t.getUTCFullYear() === y && t.getUTCMonth() === m - 1 && t.getUTCDate() === d; };
// finds one date in the text; returns [iso, text with the date blanked] or [null, text] - or, for a date
// the calendar does not have, [null, text with it blanked, the date as written]
function findDate(text, today) {
  const mon = Object.keys(MONTHS).join("|");
  const pats = [
    [/\b(\d{4})-(\d{2})-(\d{2})\b/, m => valid(+m[2], +m[3]) && iso(+m[1], +m[2], +m[3])],
    [/\b(\d{1,2})\.(\d{1,2})\.(\d{2,4})?(?!\d)/, m => valid(+m[2], +m[1]) && fixYear(+m[2], +m[1], m[3] && +m[3], today)],
    [new RegExp(`\\b(\\d{1,2})(?:st|nd|rd|th)?\\s+(?:of\\s+)?(${mon})\\b\\.?(?:,?\\s+(\\d{4}))?`, "i"),
      m => valid(MONTHS[m[2].toLowerCase()], +m[1]) && fixYear(MONTHS[m[2].toLowerCase()], +m[1], m[3] && +m[3], today)],
    [new RegExp(`\\b(${mon})\\.?\\s+(\\d{1,2})(?:st|nd|rd|th)?\\b(?:,?\\s+(\\d{4}))?`, "i"),
      m => valid(MONTHS[m[1].toLowerCase()], +m[2]) && fixYear(MONTHS[m[1].toLowerCase()], +m[2], m[3] && +m[3], today)],
  ];
  for (const [re, f] of pats) {
    const m = re.exec(text);
    if (m) { const d = f(m); if (d) { const rest = text.slice(0, m.index) + " " + text.slice(m.index + m[0].length);
      return real(d) ? [d, rest] : [null, rest, m[0].trim()]; } }
  }
  return [null, text];
}

// --- reading a sentence, in four steps (FIX-29) --------------------------------------------------
// parse():  1 tokenise - the words become items: places, numbers, other words
//           2 findRoles - what each place is: start, end, dest (where the trip turns), pass, stop
//           3 readNights - which number of nights belongs to which place
//           4 assemble - the trip: start, stops in order, end, notes

// "no night trains", "I don't like night trains", "not by night train" -> false; "night trains are fine" -> true
function nightTrains(n0) {
  // a "no" word, then at most five filler words
  if (/\b(no|without|avoid|avoiding|not|dont|don t|skip|hate|dislike)( (any|the|a|by|with|on|in|like|love|want|to|take|taking|use|using|travel|sleep)){0,5} (night trains?|sleepers?|sleeper trains?)\b/.test(n0)) return false;
  if (/\b(night trains?|sleepers?) (are |is )?(ok|fine|allowed|welcome)\b|\b(with|by|love|like) (a )?(night trains?|sleepers?)\b/.test(n0)) return true;
  return null;
}

// a misspelt name ("Vianna"): the one place within one letter (two for long words), or nothing
function fuzzyPlace(w, V) {
  if (!(w.length >= 4 && !STOP.has(w) && !(w in MONTHS) && !/^\d+$/.test(w))) return null;
  const max = w.length >= 7 ? 2 : 1;
  let best = max + 1, cands = [];
  for (const [n, e] of V.single) {
    const d = lev(w, n, max);
    if (d < best) { best = d; cands = [e]; } else if (d === best && !cands.some(c => c.place === e.place)) cands.push(e);
  }
  return best <= max && cands.length === 1 ? cands[0] : null;
}

// 1. The sentence as items - {t: "place", e, raw, fuzzy?}, {t: "num", n}, {t: "word", w} - and the
//    names it did not know (words with a capital letter that are no place)
function tokenise(text, V) {
  // tokens with their original spelling (for unknown names)
  const raw = text.match(/[\p{L}\p{N}]+(?:['’\-][\p{L}\p{N}]+)*/gu) || [];
  const toks = raw.map(r => ({ r, n: norm(r) })).filter(t => t.n);
  const items = [], unknown = [];
  for (let i = 0; i < toks.length;) {
    let hit = null;
    for (let k = Math.min(V.maxWords, toks.length - i); k >= 1 && !hit; k--) {      // the longest name first
      const n = toks.slice(i, i + k).map(t => t.n).join(" ");
      if (n.length === 1 && /^[a-z]$/i.test(toks[i].r)) continue;   // "a week" is not Å (Moskenes); a typed "Å" is
      const e = V.byName.get(n);
      if (e) hit = [e, k];
    }
    if (hit) { items.push({ t: "place", e: hit[0], raw: toks.slice(i, i + hit[1]).map(t => t.r).join(" ") }); i += hit[1]; continue; }
    const w = toks[i].n, nextW = (toks[i + 1] || {}).n;
    if (/^\d{1,2}$/.test(w)) items.push({ t: "num", n: +w });
    else if (w in NUM && /^(nights?|days?)$/.test(nextW || "")) items.push({ t: "num", n: NUM[w] });
    else if (w === "overnight") { items.push({ t: "num", n: 1 }); items.push({ t: "word", w: "night" }); }
    else {
      const fz = fuzzyPlace(w, V);
      if (fz) items.push({ t: "place", e: fz, raw: toks[i].r, fuzzy: true });
      else {
        items.push({ t: "word", w });
        if (/^\p{Lu}/u.test(toks[i].r) && i > 0 && !STOP.has(w) && !(w in MONTHS) && w.length >= 3 && toks[i].r !== "I")
          unknown.push(toks[i].r);
      }
    }
    i++;
  }
  return { items, unknown };
}

const CONN = new Set(["to", "in", "at"]), TO = new Set(["to"]), THROUGH = new Set(["through"]), CHANGE = new Set(["change", "changing"]);
// is item j one of these words?
const isWord = (items, j, set) => j >= 0 && items[j].t === "word" && set.has(items[j].w);
// is one of these words among the `span` items before item k, with no place in between?
function wordBefore(items, k, set, span = 3) {
  for (let j = k - 1; j >= Math.max(0, k - span); j--) {
    if (items[j].t === "place") return false;
    if (items[j].t === "word" && set.has(items[j].w)) return true;
  }
  return false;
}

// 2. What each place is: [{k (its item), it, role}]. Roles: start, end, dest, listed, pass, stop.
function findRoles(items) {
  const places = [];
  // the end: "back to X", "return to X", "end in X", "home to X" - an end word, then to/in/at, then X
  const endBefore = k => isWord(items, k - 1, END_W) || (isWord(items, k - 1, CONN) && isWord(items, k - 2, END_W));
  items.forEach((it, k) => {
    if (it.t !== "place") return;
    // "From X to Y via A, B [and back]" (Matti): Y, right after "to", is where the trip turns (dest)
    const role = places.length === 0 && wordBefore(items, k, START_W) ? "start"
      : endBefore(k) ? "end"
      : places.length && !places.some(p => p.role === "dest") && wordBefore(items, k, TO, 1) ? "dest"
      : wordBefore(items, k, THROUGH, 1) || wordBefore(items, k, CHANGE, 3) ? "pass"
      : "stop";                                   // "via A" is a stop like any other: a night by default (Matti)
    places.push({ k, it, role });
  });
  // Y turns the trip only in "from X to Y via A, B", or when nothing but changes ("change in A") follows it.
  // "From X to Y, A and B" is a plain list: the visitor's order is kept (Y becomes "listed").
  const di = places.findIndex(p => p.role === "dest");
  if (di >= 0) {
    const d = places[di], next = places[di + 1];
    const between = next ? items.slice(d.k + 1, next.k).filter(x => x.t === "word").map(x => x.w) : [];
    const via = between.includes("via") && !between.some(w => END_W.has(w));   // "... and return via A" is the way back
    const others = places.slice(di + 1).some(p => p.role === "stop" && p.it.e.place !== d.it.e.place);
    if (!via && others) d.role = "listed";
  }
  return places;
}

// 3. Nights: "N nights in each", "N nights in X", "X for N nights", "X N" / "X (N)".
//    of: place item -> nights; named: the places given as "N nights in X"; each: "N nights in each", or null
function readNights(items, places) {
  const of = new Map(), named = new Set();
  let each = null;
  items.forEach((it, k) => {
    if (it.t !== "num") return;
    const nx = items[k + 1], unit = nx && nx.t === "word" && /^(nights?|days?)$/.test(nx.w);
    if (unit) {
      const ahead = items.slice(k + 2, k + 6);
      if (ahead.some(x => x.t === "word" && (x.w === "each" || x.w === "every"))) { each = it.n; return; }
      const nextPlace = ahead.findIndex(x => x.t === "place");
      const gap = nextPlace < 0 ? null : ahead.slice(0, nextPlace);
      if (gap && gap.length && gap.every(x => x.t === "word" && ["in", "at", "for"].includes(x.w))) { of.set(k + 2 + nextPlace, it.n); named.add(k + 2 + nextPlace); return; }
    }
    for (let j = k - 1; j >= Math.max(0, k - 3); j--) {
      // "Berlin, Prague and Vienna, each for 2 nights", "every city 3 nights": each, not only the last place
      if (unit && items[j].t === "word" && (items[j].w === "each" || items[j].w === "every")) { each = it.n; return; }
      if (items[j].t === "place") { if (unit || it.n <= 14) of.set(j, it.n); return; }
      if (items[j].t === "num") return;
    }
    if (unit && each === null && !places.length) each = it.n;
  });
  return { of, named, each };
}

// 4. The trip: the places in the visitor's order, with their nights; the start, the end, the notes
function assemble(out, items, places, nights) {
  const words = new Set(items.filter(x => x.t === "word").map(x => x.w));
  const roundTrip = words.has("back") || words.has("return") || words.has("returning") || words.has("round") || words.has("home");
  const dflt = nights.each != null ? nights.each : 1;
  const listed = places.find(p => p.role === "listed");
  let dest = null;
  for (const { k, it, role } of places) {
    const place = it.e.place;
    if (it.e.near) {
      const nr = it.e.near;
      out.notes.push(`${nr.town} isn't a stop on our map: it is about ${nr.time.replace(":", " h ")} by ${nr.by} from ${place}, so ${place} is used.`);
    }
    if (it.fuzzy) out.notes.push(`"${it.raw}" read as ${place}.`);
    if (role === "start") { out.start = place; continue; }
    if (role === "end") { out.end = place; continue; }
    const n = nights.of.has(k) ? nights.of.get(k) : role === "pass" ? 0 : dflt;
    const stop = { place, nights: n, given: nights.of.has(k) || role === "pass" || nights.each != null };
    if (role === "dest") { dest = stop; continue; }
    if (nights.named.has(k)) {                    // "to Rome and Paris, 3 nights in Rome": the same stay, not a second one
      const same = listed && listed.k < k && listed.it.e.place === place && out.stops.find(x => x.place === place);
      if (same) { same.nights = n; same.given = true; continue; }
    }
    const last = out.stops.length ? out.stops[out.stops.length - 1].place : out.start;
    if (last === place) continue;                 // said twice in a row, or a nearby town of the city before
    out.stops.push(stop);
  }
  if (dest) {                                     // named again ("3 nights in Barcelona"): one stay, with those nights
    const again = out.stops.findIndex(x => x.place === dest.place);
    if (again >= 0) { const [x] = out.stops.splice(again, 1); if (x.given) { dest.nights = x.nights; dest.given = true; } }
  }
  if (dest) {                                     // the turning point comes after the via cities
    if (out.end || roundTrip) {
      const last = out.stops.length ? out.stops[out.stops.length - 1].place : out.start;
      if (last !== dest.place) out.stops.push(dest);
    } else out.end = dest.place;                  // "From X to Y via ..." without "and back": one way
  }
  if (!out.start && out.stops.length) out.start = out.stops.shift().place;
  if (!out.end && out.stops.length && out.stops[out.stops.length - 1].place === out.start) out.end = out.stops.pop().place;
  if (!out.end && out.start) {
    out.end = out.start;
    if (!roundTrip) out.notes.push(`Back to ${out.start} at the end - change the end if you go elsewhere.`);
  }
  return out;
}

function parse(text, vocab, today) {
  const V = vocab.byName ? vocab : makeVocab(vocab);
  const [date, rest, badDate] = findDate(String(text || ""), today);
  const { items, unknown } = tokenise(rest, V);
  const places = findRoles(items);
  const nights = readNights(items, places);
  return assemble({ start: null, end: null, stops: [], date, night: nightTrains(norm(rest)),
                    notes: badDate ? [`"${badDate}" is not a day in the calendar - choose the date below.`] : [], unknown,
                    defaultNights: nights.each }, items, places, nights);
}

const API = { parse, makeVocab, norm, findDate, lev };
if (typeof module !== "undefined" && module.exports) module.exports = API;
else root.MPTripParse = API;
})(typeof self !== "undefined" ? self : this);
