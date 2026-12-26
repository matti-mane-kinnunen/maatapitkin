/* What the map pages and the trip planner both need (FIX-28): the bahn.de link, the stretches of
   trains a link covers, the calendar file (.ics) and the visitor count. It was written out in both
   map_template.html and trip_template.html; make_map.py and make_trip.py put this file into the
   pages at build time (the COMMON marker), as they do router.js. No page state in here: each page
   passes its own data in. Works in Node too (tests/test_page_common.py). */
(function (root) {
"use strict";
const p2 = n => String(n).padStart(2, "0");

// "Check on bahn.de" (IDEA-14, D-55): Deutsche Bahn's planner, opened at a departure. dbFrom/dbTo are
// the places' DB station numbers (places.yaml db:) - no link without both. day0: a moment (ms) on the
// first travel day, read in UTC; t: minutes from that day's midnight (may run past 24 h).
function bahnUrl(from, to, dbFrom, dbTo, day0, t) {
  if (!dbFrom || !dbTo || dbFrom === dbTo) return null;
  const d = new Date(day0 + Math.floor(t / 1440) * 864e5), m = ((t % 1440) + 1440) % 1440;
  const hd = `${d.getUTCFullYear()}-${p2(d.getUTCMonth() + 1)}-${p2(d.getUTCDate())}T${p2(Math.floor(m / 60))}:${p2(m % 60)}:00`;
  const id = n => encodeURIComponent(`A=1@L=${n}@`);
  return `https://www.bahn.de/buchung/fahrplan/suche#sts=true&so=${encodeURIComponent(from)}&zo=${encodeURIComponent(to)}` +
    `&soid=${id(dbFrom)}&zoid=${id(dbTo)}&hd=${hd}&hza=D`;
}

// The stretches one bahn.de link covers: trains (and local hops) in a row, ended by a ferry, a bus,
// a hotel night or a stopover. A Map: the stretch's last leg -> {from, to, dep, trains, last}.
// legOf(step) gives {from, to, mode} of a leg step; keyOf(step, index) is what the Map is keyed by.
function railStretches(steps, legOf = s => s, keyOf = (s, i) => i) {
  const out = new Map(); let cur = null;
  const close = () => { if (cur && cur.trains) out.set(cur.last, cur); cur = null; };
  steps.forEach((s, i) => {
    if (s.kind === "stay" || s.kind === "stopover") return close();
    if (s.kind !== "leg") return;
    const l = legOf(s);
    if (l.mode === "ferry" || l.mode === "bus") return close();
    if (!cur) cur = { from: l.from, dep: s.dep, trains: 0 };
    cur.to = l.to; cur.last = keyOf(s, i);
    if (l.mode === "train") cur.trains++;
  });
  close();
  return out;
}

// --- Add to calendar (IDEA-18): an .ics file made in the browser --------------------------------
const icsTime = ms => new Date(ms).toISOString().replace(/[-:]/g, "").replace(/\.\d+/, "");
// text for a calendar field: no HTML tags, the format's own characters escaped
const icsText = x => String(x).replace(/<[^>]*>/g, "").replace(/\\/g, "\\\\").replace(/;/g, "\\;").replace(/,/g, "\\,").replace(/\n/g, "\\n");
const icsFold = line => {                     // lines of at most 75 bytes (RFC 5545), never splitting a character
  const utf8 = new TextEncoder(), out = []; let cur = "", n = 0;
  for (const ch of line) {
    const b = utf8.encode(ch).length;
    if (n + b > 74) { out.push(cur); cur = " "; n = 1; }
    cur += ch; n += b;
  }
  out.push(cur); return out.join("\r\n");
};
// The whole file. events: [{start, end (ms, UTC), summary, where, desc}]; uid: the end of each event's
// id ("@maatapitkin-trip"); prodid: "-//Maata pitkin//Train map//EN"; now: the time stamp (tests set it).
function icsCalendar({ prodid, name, uid, events, now = icsTime(Date.now()) }) {
  const ev = events.map((e, i) => ["BEGIN:VEVENT", `UID:${now}-${i}${uid}`, `DTSTAMP:${now}`,
    `DTSTART:${icsTime(e.start)}`, `DTEND:${icsTime(Math.max(e.end, e.start + 60000))}`, `SUMMARY:${icsText(e.summary)}`,
    e.where ? `LOCATION:${icsText(e.where)}` : "", `DESCRIPTION:${icsText(e.desc)}`, "END:VEVENT"].filter(Boolean));
  return ["BEGIN:VCALENDAR", "VERSION:2.0", `PRODID:${prodid}`, "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
    `X-WR-CALNAME:${icsText(name)}`, ...ev.flat(), "END:VCALENDAR"].map(icsFold).join("\r\n") + "\r\n";
}
// hand a text to the visitor as a file
function download(text, filename, type) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([text], { type })); a.download = filename;
  document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

// --- Visitor counts (GoatCounter, D-56 / D-72) ---------------------------------------------------
// Only on the published site (github.io), never in tests or local files, nor in automated browsers
// or when the browser asks not to be tracked (Do Not Track, Global Privacy Control).
function canCount(gcUrl) {
  try {
    return !!gcUrl && /\.github\.io$/.test(location.hostname) &&
      !(navigator.webdriver || navigator.doNotTrack === "1" || navigator.globalPrivacyControl);
  } catch (e) { return false; }
}
// one request, the same one GoatCounter's count.js would send - no script of theirs runs on the page
function gcSend(gcUrl, params) {
  try { new Image().src = gcUrl + "?" + new URLSearchParams({ ...params, rnd: Math.random().toString(36).slice(2) }); }
  catch (e) { /* counting must never break the page */ }
}

const API = { bahnUrl, railStretches, icsTime, icsText, icsFold, icsCalendar, download, canCount, gcSend };
if (typeof module !== "undefined" && module.exports) module.exports = API;
else root.MPPage = API;
})(typeof self !== "undefined" ? self : this);
