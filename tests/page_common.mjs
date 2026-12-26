// The Node half of tests/test_page_common.py: answers from src/page_common.js as JSON.
import { createRequire } from "node:module";
const C = createRequire(import.meta.url)("../src/page_common.js");
const day = Date.UTC(2027, 1, 9, 12);                         // Tue 9.2.2027
const map = [                                                 // steps as the map pages have them
  { kind: "leg", from: "A", to: "B", mode: "train", dep: 480 }, { kind: "change" },
  { kind: "leg", from: "B", to: "C", mode: "local", dep: 600 },
  { kind: "leg", from: "C", to: "D", mode: "ferry", dep: 700 },
  { kind: "leg", from: "D", to: "E", mode: "local", dep: 900 },     // no train in it: no link
  { kind: "stay" },
  { kind: "leg", from: "E", to: "F", mode: "train", dep: 1900 }, { kind: "leg", from: "F", to: "G", mode: "train", dep: 2000 },
  { kind: "stopover" }, { kind: "leg", from: "G", to: "H", mode: "bus", dep: 3000 },
  { kind: "leg", from: "H", to: "I", mode: "train", dep: 3100 }];
const trip = map.map(s => s.kind === "leg" ? { kind: "leg", dep: s.dep, leg: { frm: s.from, to: s.to, mode: s.mode === "train" ? undefined : s.mode } } : s);
const tripSt = C.railStretches(trip, s => ({ from: s.leg.frm, to: s.leg.to, mode: s.leg.mode || "train" }), s => s);
const cal = C.icsCalendar({ prodid: "-//T//EN", name: "A → B; C", uid: "@t", now: "20270209T080000Z", events: [
  { start: day, end: day + 3600000, summary: "ICE 71 Hamburg → Köln, <b>x</b>", where: "Hamburg", desc: "one\ntwo; three\\" },
  { start: day, end: day - 5, summary: "S", where: "", desc: "d" }] });
process.stdout.write(JSON.stringify({
  bahn: C.bahnUrl("München", "Zürich HB", 8000261, 8503000, day, 7 * 60 + 5),
  bahnNextDay: C.bahnUrl("A", "B", 1, 2, day, 1440 + 23 * 60 + 59),
  bahnNone: [C.bahnUrl("A", "B", 0, 2, day, 0), C.bahnUrl("A", "B", 1, undefined, day, 0), C.bahnUrl("A", "B", 5, 5, day, 0)],
  mapStretches: [...C.railStretches(map).entries()],
  tripStretches: [...tripSt.entries()].map(([k, v]) => [trip.indexOf(k), { ...v, last: trip.indexOf(v.last) }]),
  time: C.icsTime(Date.UTC(2027, 1, 9, 7, 5, 9, 123)),
  text: C.icsText("a,b;c\\d\ne <i>f</i>"),
  fold: C.icsFold("SUMMARY:" + "ä".repeat(60)).split("\r\n").map(l => Buffer.byteLength(l)),
  foldShort: C.icsFold("SUMMARY:short"),
  cal: cal.split("\r\n"),
}));
