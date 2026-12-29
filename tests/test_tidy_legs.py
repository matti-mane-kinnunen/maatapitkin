#!/usr/bin/env python3
"""tidy_legs.py: which legs.yaml entries no pairs.txt line looks after, and what --apply removes.
It deletes data, so every kind has a test - on a made-up legs.yaml, places.yaml and pairs.txt in a
temporary folder (FIX-19 was an entry removed by mistake: own times with +1)."""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import add_leg as A  # noqa: E402
import tidy_legs as TL  # noqa: E402

PLACES = "places:\n" + "".join(f"  {n}: {{lat: {50 + i}, lon: {10 + i}, country: DE}}\n" for i, n in enumerate("ABCDEF"))
PAIRS = """# made up
A -> B : *
D -> E : Coach 07:00-08:00 bus          # own times
D -> E : Boat ferry night 16:00-02:30+1 tue
"""
LEGS = """legs:
  - {from: A, to: B, service: IC, times: ["08:00-09:00", "10:00-11:00"], query: "*", source: transitous}
  - {from: A, to: B, service: IC, times: ["14:00-15:00"], runs: mon-fri, query: "*", source: transitous}
  - {from: A, to: B, dep: "08:03", arr: "09:05", service: Old covered}
  - {from: A, to: B, dep: "12:00", arr: "13:00", service: Old moved}
  - {from: A, to: B, dep: "14:02", arr: "15:02", service: Old partial}
  - {from: A, to: B, dep: "14:04", arr: "15:04", service: Old weekdays, runs: mon-thu}
  - {from: A, to: B, dep: "14:01", arr: "15:01", service: Old weekend, runs: fri-mon}
  - {from: C, to: D, dep: "09:00", arr: "10:00", service: Old expired, valid_to: 2020-01-01}
  - {from: C, to: D, dep: "09:00", arr: "10:00", service: Old no star}
  - {from: C, to: D, dep: "09:00", arr: "10:00", service: Old valid, valid_to: 2099-01-01}
  - {from: C, to: D, dep: "11:00", arr: "19:00", service: Old ferry, mode: ferry}
  - {from: C, to: D, dep: "11:00", arr: "19:00", service: IC 1 + RE 2}
  - {from: C, to: D, duration: "0:20", service: Metro, mode: local}
  - {from: E, to: F, dep: "06:00", arr: "07:00", service: Gone line, source: manual}
  - {from: E, to: F, service: RE, times: ["06:30-07:30"], query: "*", source: transitous}
  - {from: D, to: E, dep: "07:00", arr: "08:00", service: Coach, mode: bus, source: manual}
  - {from: D, to: E, dep: "16:00", arr: "02:30", service: Boat, mode: ferry, night: true, days: 1, runs: tue, source: manual}
"""


class Days(unittest.TestCase):
    def test_run_days(self):
        week = {"mon", "tue", "wed", "thu", "fri", "sat", "sun"}
        self.assertEqual(TL.days(None), week)
        self.assertEqual(TL.days("daily"), week)
        self.assertEqual(TL.days("mon-fri"), {"mon", "tue", "wed", "thu", "fri"})
        self.assertEqual(TL.days("sat,sun"), {"sat", "sun"})
        self.assertEqual(TL.days("mon-thu, sat"), {"mon", "tue", "wed", "thu", "sat"})
        self.assertEqual(TL.days("tue"), {"tue"})
        # as the router reads them (journeys.parse_weekdays): a range over the weekend, capitals, full names
        self.assertEqual(TL.days("fri-mon"), {"fri", "sat", "sun", "mon"})
        self.assertEqual(TL.days("sun-tue,thu"), {"sun", "mon", "tue", "thu"})
        self.assertEqual(TL.days("Mon-Fri"), {"mon", "tue", "wed", "thu", "fri"})
        self.assertEqual(TL.days("saturday"), {"sat"})
        for runs in ("fri-mon", "sat-sun", "sun-mon", "mon-sun", "daily", "tue,fri-sat"):
            self.assertTrue(TL.days(runs), runs)                 # never no days: that reads as "covered"


class Tidy(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = Path(self.tmp.name)
        (d / "data").mkdir()
        (d / "data" / "places.yaml").write_text(PLACES)
        (d / "data" / "legs.yaml").write_text(LEGS)
        (d / "pairs.txt").write_text(PAIRS)
        self.legs = d / "data" / "legs.yaml"
        self.patches = [mock.patch.object(TL, "ROOT", d), mock.patch.object(A, "LEGS", self.legs),
                        mock.patch.object(A, "PLACES", d / "data" / "places.yaml")]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def kinds(self) -> dict:
        return {d["service"]: kind for kind, _, d in TL.classify()}

    def run_main(self, *args: str) -> str:
        buf = io.StringIO()
        with mock.patch.object(sys, "argv", ["tidy_legs.py", *args]), contextlib.redirect_stdout(buf):
            TL.main()
        return buf.getvalue()

    def services(self) -> list:
        return [e["service"] for e in yaml.safe_load(self.legs.read_text())["legs"]]

    def test_each_kind(self):
        self.assertEqual(self.kinds(), {
            "Old covered": "covered",        # the '*' line has a train within 5 minutes, every day
            "Old moved": "moved",            # the '*' line has trains, none near 12:00
            "Old partial": "partial",        # the '*' line has 14:00 only Mon-Fri, this one claims every day
            "Old weekdays": "covered",       # Mon-Thu is inside Mon-Fri
            "Old weekend": "partial",        # Fri-Mon: the '*' line's 14:00 does not run on Sat and Sun
            "Old expired": "expired",
            "Old no star": "no-star",
            "Old valid": "no-star",          # valid_to in the future: not expired
            "Old ferry": "keep", "IC 1 + RE 2": "keep", "Metro": "keep",
            "Gone line": "orphaned",         # looked up for a pairs.txt line that is no longer there
            "RE": "orphaned"})

    def test_entries_a_pairs_line_looks_after_are_left_out(self):
        k = self.kinds()
        for service in ("IC", "Coach", "Boat"):          # the '*' line; own times; own times with +1 (FIX-19)
            self.assertNotIn(service, k)

    def test_the_report_changes_nothing(self):
        before = self.legs.read_text()
        text = self.run_main()
        self.assertEqual(self.legs.read_text(), before)
        self.assertIn("6 can be removed: python3 tidy_legs.py --apply", text)
        self.assertIn("covered (2):", text)
        self.assertIn("For 'no-star': add 'A -> B : *' lines to pairs.txt", text)

    def test_apply_removes_only_what_is_safe(self):
        text = self.run_main("--apply")
        self.assertIn("Removed 6 entries from legs.yaml.", text)
        self.assertEqual(self.services(), ["IC", "IC", "Old partial", "Old weekend", "Old no star", "Old valid", "Old ferry", "IC 1 + RE 2",
                                           "Metro", "Coach", "Boat"])
        # nothing more to remove, and what was kept is still sorted the same way
        self.assertEqual(sorted(set(self.kinds().values())), ["keep", "no-star", "partial"])
        self.assertNotIn("can be removed", self.run_main())

    def test_a_removed_pairs_line_orphans_its_entries(self):
        (Path(self.tmp.name) / "pairs.txt").write_text("A -> B : *\n")
        k = self.kinds()
        self.assertEqual((k["Coach"], k["Boat"]), ("orphaned", "orphaned"))

    def test_nothing_to_tidy(self):
        self.legs.write_text('legs:\n  - {from: A, to: B, service: IC, times: ["08:00-09:00"], query: "*", source: transitous}\n')
        self.assertEqual(TL.classify(), [])
        self.assertEqual(self.run_main("--apply").strip(), "")


if __name__ == "__main__":
    unittest.main()
