// The Node half of tests/test_parse_cases.py: {vocab, today, cases} on stdin -> answers.
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
const require = createRequire(import.meta.url);
const P = require("../src/trip_parse.js");
const { vocab, today, cases } = JSON.parse(readFileSync(0, "utf8"));
const V = P.makeVocab(vocab);
process.stdout.write(JSON.stringify(cases.map(c => {
  const r = P.parse(c.text, V, today);
  return { ...r, stops: r.stops.map(s => [s.place, s.nights]) };
})));
