/* "My trips" in the trip planner (IDEA-35, D-86): trips the visitor saves in their own browser - a
   name and the trip's link, kept in localStorage and sent nowhere. Browser and Node, like fares.js.
   Only the list's own rules are here, so that they can be tested (tests/test_trip_saved.py); the page
   (src/trip_template.html) does the reading, writing and drawing. */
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

const API = { KEY, MAX, NAME_MAX, okHash, clean, parse, add, remove, defaultName };
if (typeof module !== "undefined" && module.exports) module.exports = API;
else root.MPSaved = API;
})(typeof self !== "undefined" ? self : this);
