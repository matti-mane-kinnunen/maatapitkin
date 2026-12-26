#!/usr/bin/env python3
"""src/page_common.js: what the map pages and the trip planner share (FIX-28) - the bahn.de link,
the stretches of trains a link covers, the calendar file. Runs in Node; skipped without it.

    python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import shutil
import subprocess
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
NODE = shutil.which("node")


@unittest.skipUnless(NODE, "Node is not installed")
class PageCommon(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = json.loads(subprocess.run([NODE, str(HERE / "page_common.mjs")], capture_output=True, text=True, check=True).stdout)

    def test_bahn_link(self):
        self.assertEqual(self.r["bahn"], "https://www.bahn.de/buchung/fahrplan/suche#sts=true&so=M%C3%BCnchen&zo=Z%C3%BCrich%20HB"
                                         "&soid=A%3D1%40L%3D8000261%40&zoid=A%3D1%40L%3D8503000%40&hd=2027-02-09T07:05:00&hza=D")

    def test_bahn_link_on_a_later_day(self):
        self.assertIn("&hd=2027-02-10T23:59:00&", self.r["bahnNextDay"])

    def test_no_link_without_two_different_stations(self):
        self.assertEqual(self.r["bahnNone"], [None, None, None])

    def test_stretches_on_a_map_page(self):
        # A-B-C by train and local; the ferry ends it; D-E has no train; E-F-G; the bus ends it; H-I
        self.assertEqual(self.r["mapStretches"], [[2, {"from": "A", "dep": 480, "trains": 1, "to": "C", "last": 2}],
                                                  [7, {"from": "E", "dep": 1900, "trains": 2, "to": "G", "last": 7}],
                                                  [10, {"from": "H", "dep": 3100, "trains": 1, "to": "I", "last": 10}]])

    def test_stretches_in_the_trip_planner_are_the_same(self):
        self.assertEqual(self.r["tripStretches"], self.r["mapStretches"])

    def test_calendar_time_and_text(self):
        self.assertEqual(self.r["time"], "20270209T070509Z")
        self.assertEqual(self.r["text"], "a\\,b\\;c\\\\d\\ne f")

    def test_lines_are_folded_at_75_bytes(self):
        self.assertTrue(all(n <= 75 for n in self.r["fold"]), self.r["fold"])
        self.assertGreater(len(self.r["fold"]), 1)
        self.assertEqual(self.r["foldShort"], "SUMMARY:short")

    def test_calendar_file(self):
        c = self.r["cal"]
        self.assertEqual(c[:6], ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//T//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
                                 "X-WR-CALNAME:A → B\\; C"])
        self.assertEqual(c[6:15], ["BEGIN:VEVENT", "UID:20270209T080000Z-0@t", "DTSTAMP:20270209T080000Z", "DTSTART:20270209T120000Z",
                                   "DTEND:20270209T130000Z", "SUMMARY:ICE 71 Hamburg → Köln\\, x", "LOCATION:Hamburg",
                                   "DESCRIPTION:one\\ntwo\\; three\\\\", "END:VEVENT"])
        # an event that would end before it starts lasts a minute; no place, no LOCATION line
        self.assertEqual(c[15:], ["BEGIN:VEVENT", "UID:20270209T080000Z-1@t", "DTSTAMP:20270209T080000Z", "DTSTART:20270209T120000Z",
                                  "DTEND:20270209T120100Z", "SUMMARY:S", "DESCRIPTION:d", "END:VEVENT", "END:VCALENDAR", ""])


if __name__ == "__main__":
    unittest.main()
