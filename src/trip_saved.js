/* "My trips" in the trip planner (IDEA-35, D-86): trips the visitor saves in their own browser - a
   name and the trip's link, kept in localStorage and sent nowhere. Browser and Node, like fares.js.
   Only the list's own rules are here, so that they can be tested (tests/test_trip_saved.py); the page
   (src/trip_template.html) does the reading, writing and drawing. Also here: how saved trips are
   joined into one (IDEA-37, D-90). */
(function (root) {
"use strict";
const KEY = "mp-trip-saved";          // one name on the whole site: every page under the same github.io host shares localStorage
const MAX = 30, NAME_MAX = 80;

/* A trip's link part as the page's writeLink makes it: place names (encodeURIComponent), nights,
   times, a date and option words between slashes. Anything else in the store is not ours. */
const okHash = h => typeof h === "string" && h.length > 0 && h.length <= 2000 && /^[A-Za-z0-9%._~!*'()@/-]+$/.test(h);
const trim = s => String(s == null ? "" : s).replace(/\s+/g, " ").trim().slice(0, NAME_MAX);

/* The list as we keep it: {name, hash, at} with a usable link and a name, each trip once (the first
   wins - the newest is first), at most MAX. Whatever else was read is dropped. */
function clean(list) {
  const out = [], seen = new Set();
  for (const x of Array.isArray(list) ? list : []) {
    if (!x || typeof x !== "object" || !okHash(x.hash) || seen.has(x.hash)) continue;
    seen.add(x.hash);
    out.push({ name: trim(x.name) || x.hash.slice(0, NAME_MAX), hash: x.hash, at: /^\d{4}-\d{2}-\d{2}$/.test(x.at) ? x.at : "" });
    if (out.length === MAX) break;
  }
  return out;
}

/* What localStorage holds -> the list; anything unreadable is an empty list */
function parse(text) { try { return clean(JSON.parse(text)); } catch (e) { return []; } }

/* Save a trip: the newest first. The same trip again only gets the new name and date. Past MAX the
   oldest falls off. */
function add(list, name, hash, at) {
  return okHash(hash) ? clean([{ name, hash, at }, ...clean(list).filter(x => x.hash !== hash)]) : clean(list);
}
function remove(list, hash) { return clean(list).filter(x => x.hash !== hash); }

/* A name to offer: the places in order and the first day - "Stockholm – Paris – Vienna – Stockholm ·
   3.5.2027"; a long trip keeps its first two and last two places. */
function defaultName(places, iso) {
  const p = (places || []).filter(Boolean), m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso || "");
  const names = p.length > 5 ? [...p.slice(0, 2), "…", ...p.slice(-2)] : p;
  return trim(names.join(" – ") + (m ? ` · ${+m[3]}.${+m[2]}.${m[1]}` : ""));
}

/* A trip link in parts: the places come before the date, the settings from the date on. The stops
   stay as they are written ("paris.2@1100"). null when it is not a trip link. */
function split(hash) {
  if (!okHash(hash)) return null;
  const p = hash.split("/").filter(Boolean), d = p.findIndex(x => /^\d{4}-\d{2}-\d{2}$/.test(x));
  return d < 2 ? null : { start: p[0], stops: p.slice(1, d - 1), end: p[d - 1], rest: p.slice(d) };
}

/* Several saved trips as one (IDEA-37, D-90), in the order given. Where one part ends and the next
   starts becomes a stop of one night - two stops when the places differ, and the planner finds the way
   between them. The date and every setting are the first part's; the later parts' dates are not looked
   at. Each stop keeps its nights and its own leaving time. `joints` are the places (as in the link)
   that got their night here. null with fewer than two parts, a part that is not a trip link, or a
   whole too long to be one. */
function combine(hashes) {
  const parts = (Array.isArray(hashes) ? hashes : []).map(split);
  if (parts.length < 2 || parts.some(x => !x)) return null;
  const stops = [...parts[0].stops], joints = [];
  for (let i = 1; i < parts.length; i++) {
    const a = parts[i - 1].end, b = parts[i].start;
    for (const p of a === b ? [a] : [a, b]) { stops.push(p + ".1"); joints.push(p); }
    stops.push(...parts[i].stops);
  }
  const hash = [parts[0].start, ...stops, parts[parts.length - 1].end, ...parts[0].rest].join("/");
  return okHash(hash) ? { hash, joints } : null;
}

const API = { KEY, MAX, NAME_MAX, okHash, clean, parse, add, remove, defaultName, split, combine };
if (typeof module !== "undefined" && module.exports) module.exports = API;
else root.MPSaved = API;
})(typeof self !== "undefined" ? self : this);
