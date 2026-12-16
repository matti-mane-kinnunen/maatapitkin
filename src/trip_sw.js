// trip-sw.js - the trip planner's service worker: trip.html works with no network and can be put on a
// phone's home screen (Matti, 16.12.2026). Written by src/make_trip.py from src/trip_sw.js - edit that.
// Registered by trip.html with scope "trip", so it serves the trip page only, never the maps.
// Cache first: the page opens at once, also offline. VERSION is a hash of FILES, so each build that
// changes them is a new worker; it fetches the new files in the background and the page offers Reload.
"use strict";
const VERSION = "__VERSION__";
const FILES = [/*__FILES__*/];
const CACHE = "mp-trip-" + VERSION;

self.addEventListener("install", e => {
  // cache: "reload" - straight from the site, not from the browser's HTTP cache (could be the old build)
  e.waitUntil(caches.open(CACHE)
    .then(c => c.addAll(FILES.map(f => new Request(f, { cache: "reload" }))))
    .then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith("mp-trip-") && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener("fetch", e => {
  const r = e.request;
  if (r.method !== "GET" || new URL(r.url).origin !== location.origin) return;   // GoatCounter, bahn.de etc.: as without us
  // ignoreSearch: trip.html?lang=fi is trip.html; the trip itself is in the #part, never sent
  e.respondWith(caches.open(CACHE)
    .then(c => c.match(r, { ignoreSearch: true }))
    .then(hit => hit || fetch(r)));
});
