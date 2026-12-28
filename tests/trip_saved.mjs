// The Node half of tests/test_trip_saved.py: answers from src/trip_saved.js as JSON.
import { createRequire } from "node:module";
const S = createRequire(import.meta.url)("../src/trip_saved.js");
const link = "stockholm/paris.2/vienna.1@1100/stockholm/2027-05-03/0600/0900/night/se/late/fastbus";
const odd = "k%C3%B8benhavn/l'hospitalet.1/frankfurt_(oder).0/k%C3%B8benhavn/2027-05-03/0600/0900/no-night/dk";
const out = "helsinki/stockholm.1/rome.2@0800/palermo/2026-12-28/0600/0900/night/fi/youth";
const home = "palermo/budapest.1/tallinn.0/helsinki/2027-01-13/0700/1000/no-night/se/late";
const many = Array.from({ length: S.MAX + 5 }, (_, i) => ({ name: "Trip " + i, hash: `a/b.${i}/a/2027-05-03/0600/0900/night/se`, at: "2026-12-28" }));
process.stdout.write(JSON.stringify({
  key: S.KEY, max: S.MAX,
  okHash: [link, odd].map(S.okHash),
  badHash: ["", "a b", "a/<script>", 'a/"x"', "a/b#c", "a?b", "x".repeat(2001), null, 5, {}].map(S.okHash),
  parseGarbage: ["", "not json", "null", "{}", "5", '"text"', '[1, null, "a", {"name": "no link"}]'].map(S.parse),
  parse: S.parse(JSON.stringify([
    { name: "  Spring   trip\n", hash: link, at: "2026-12-28", extra: "dropped" },
    { name: "the same trip again", hash: link, at: "2026-12-29" },
    { name: "", hash: odd, at: "yesterday" },
    { name: "bad link", hash: "a b" },
    { name: "x".repeat(200), hash: "a/b/2027-05-03" }])),
  capped: [S.clean(many).length, S.clean(many)[0].name, S.clean(many)[S.MAX - 1].name],
  add: S.add([{ name: "Old", hash: "a/b", at: "2026-12-01" }], " New  one ", link, "2026-12-28"),
  addAgain: S.add([{ name: "Old", hash: "a/b", at: "2026-12-01" }, { name: "First name", hash: link, at: "2026-12-02" }], "Renamed", link, "2026-12-28"),
  addBad: S.add([{ name: "Old", hash: "a/b", at: "2026-12-01" }], "x", "not a link!", "2026-12-28"),
  addFull: (l => [l.length, l[0].name, l[l.length - 1].name])(S.add(many.slice(0, S.MAX), "Newest", link, "2026-12-28")),
  remove: S.remove([{ name: "A", hash: "a/b", at: "" }, { name: "B", hash: link, at: "" }], "a/b"),
  removeMissing: S.remove([{ name: "A", hash: "a/b", at: "" }], "c/d"),
  name: S.defaultName(["Stockholm", "Paris", "Vienna", "Stockholm"], "2027-05-03"),
  nameOneWay: S.defaultName(["Berlin", "Prague"], "2027-12-24"),
  nameLong: S.defaultName(["Helsinki", "Stockholm", "Copenhagen", "Hamburg", "Paris", "Madrid", "Lisbon", "Helsinki"], "2027-06-08"),
  nameNoDate: S.defaultName(["A", null, "B"], "soon"),
  nameCut: S.defaultName(Array(5).fill("Llanfairpwllgwyngyllgogerychwyrndrobwll"), "2027-05-03").length,
  // combining (IDEA-37, D-90): parts in the order travelled
  split: [link, "berlin/prague/2027-12-24/0600/0900/night/de", "2027-05-03/0600", "a/2027-05-03", "a b", null].map(S.split),
  join: S.combine([out, home]),
  joinGap: S.combine(["helsinki/stockholm.1/rome/2026-12-28/0600/0900/night/fi", home]),
  joinThree: S.combine(["a/b/2027-05-03/0600/0900/night/se", "b/c.2@1100/b/2027-06-01/0700/1000/no-night/x", "b/d/2027-07-01/0600/0900/night/se/fastbus"]),
  joinOdd: S.combine([odd, odd]),
  joinBad: [S.combine([]), S.combine([out]), S.combine([out, "not a link!"]), S.combine([out, "2027-05-03/0600"]), S.combine("text"), S.combine(null),
            S.combine(Array(40).fill("a/" + "b".repeat(60) + ".1/a/2027-05-03/0600/0900/night/se"))],
}));
