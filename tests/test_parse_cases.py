"""The trip planner's sentence reader (src/trip_parse.js, IDEA-28) on tests/parse_cases.yaml,
with the real vocabulary from data/ (make_trip.vocab). Runs in Node; skipped without it.

Run:  python3 tests/test_parse_cases.py
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
import make_trip  # noqa: E402

CASES = yaml.safe_load((HERE / "parse_cases.yaml").read_text())


def answers():
    node = shutil.which("node")
    if not node:
        return None
    payload = {"vocab": make_trip.vocab(HERE.parent / "data"), "today": "2026-12-11",
               "cases": [{"text": c["text"]} for c in CASES]}
    p = subprocess.run([node, str(HERE / "parse_cases.mjs")], input=json.dumps(payload),
                       capture_output=True, text=True, timeout=60)
    if p.returncode:
        raise RuntimeError(p.stderr)
    return json.loads(p.stdout)


class Parse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js = answers()

    def check(self, i, c):
        if self.js is None:
            self.skipTest("no node")
        got = self.js[i]
        for f in ("start", "end", "stops", "date", "night", "unknown"):
            if f in c:
                self.assertEqual(got[f], c[f], f"{c['name']} ({f}) - all: {got}")
        if "notes" in c:
            if isinstance(c["notes"], int):
                self.assertEqual(len(got["notes"]), c["notes"], f"{c['name']} (notes) {got['notes']}")
            else:
                for s in c["notes"]:
                    self.assertTrue(any(s in n for n in got["notes"]), f"{c['name']}: no note with {s!r} in {got['notes']}")


class Examples(unittest.TestCase):
    """The page's example sentences (make_trip.EXAMPLES) read without unknown names, with stops and an end."""

    def test_examples(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("no node")
        payload = {"vocab": make_trip.vocab(HERE.parent / "data"), "today": "2026-12-11",
                   "cases": [{"text": t} for t in make_trip.EXAMPLES]}
        p = subprocess.run([node, str(HERE / "parse_cases.mjs")], input=json.dumps(payload), capture_output=True, text=True, timeout=60)
        for t, r in zip(make_trip.EXAMPLES, json.loads(p.stdout)):
            with self.subTest(example=t):
                self.assertEqual(r["unknown"], [])
                self.assertTrue(r["start"] and r["end"] and r["stops"], r)


for _i, _c in enumerate(CASES):
    setattr(Parse, "test_%02d_%s" % (_i, "".join(ch if ch.isalnum() else "_" for ch in _c["name"])[:50]),
            lambda self, i=_i, c=_c: self.check(i, c))

if __name__ == "__main__":
    unittest.main()
