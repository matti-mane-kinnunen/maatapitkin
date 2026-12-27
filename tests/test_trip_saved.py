#!/usr/bin/env python3
"""src/trip_saved.js: the rules of the trip planner's "My trips" (IDEA-35, D-86) - what may be kept in
the browser's localStorage, how a trip is added, renamed and removed, the name that is offered.
Runs in Node; skipped without it.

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
LINK = "stockholm/paris.2/vienna.1@1100/stockholm/2027-05-03/0600/0900/night/se/late/fastbus"
ODD = "k%C3%B8benhavn/l'hospitalet.1/frankfurt_(oder).0/k%C3%B8benhavn/2027-05-03/0600/0900/no-night/dk"


@unittest.skipUnless(NODE, "Node is not installed")
class SavedTrips(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = json.loads(subprocess.run([NODE, str(HERE / "trip_saved.mjs")], capture_output=True, text=True, check=True).stdout)

    def test_the_key_is_ours_alone(self):
        self.assertEqual(self.r["key"], "mp-trip-saved")

    def test_a_trip_link_is_accepted(self):
        # also places with an accent, an apostrophe and brackets, as encodeURIComponent leaves them
        self.assertEqual(self.r["okHash"], [True, True])

    def test_anything_else_is_not_a_link(self):
        self.assertEqual(self.r["badHash"], [False] * 10)

    def test_unreadable_storage_is_an_empty_list(self):
        self.assertEqual(self.r["parseGarbage"], [[]] * 7)

    def test_what_is_read_back_is_cleaned(self):
        # the name tidied; the same trip once (the first); no name: the link; a bad date dropped;
        # a bad link left out; a long name cut; nothing but name, hash and at kept
        self.assertEqual(self.r["parse"], [
            {"name": "Spring trip", "hash": LINK, "at": "2026-12-28"},
            {"name": ODD[:80], "hash": ODD, "at": ""},
            {"name": "x" * 80, "hash": "a/b/2027-05-03", "at": ""}])

    def test_at_most_thirty_and_the_first_ones_stay(self):
        self.assertEqual(self.r["capped"], [self.r["max"], "Trip 0", "Trip 29"])
        self.assertEqual(self.r["max"], 30)

    def test_a_saved_trip_goes_first(self):
        self.assertEqual(self.r["add"], [{"name": "New one", "hash": LINK, "at": "2026-12-28"},
                                         {"name": "Old", "hash": "a/b", "at": "2026-12-01"}])

    def test_saving_the_same_trip_again_renames_it(self):
        self.assertEqual(self.r["addAgain"], [{"name": "Renamed", "hash": LINK, "at": "2026-12-28"},
                                              {"name": "Old", "hash": "a/b", "at": "2026-12-01"}])

    def test_a_bad_link_is_not_saved(self):
        self.assertEqual(self.r["addBad"], [{"name": "Old", "hash": "a/b", "at": "2026-12-01"}])

    def test_past_the_limit_the_oldest_falls_off(self):
        self.assertEqual(self.r["addFull"], [30, "Newest", "Trip 28"])

    def test_remove(self):
        self.assertEqual(self.r["remove"], [{"name": "B", "hash": LINK, "at": ""}])
        self.assertEqual(self.r["removeMissing"], [{"name": "A", "hash": "a/b", "at": ""}])

    def test_the_name_that_is_offered(self):
        self.assertEqual(self.r["name"], "Stockholm – Paris – Vienna – Stockholm · 3.5.2027")
        self.assertEqual(self.r["nameOneWay"], "Berlin – Prague · 24.12.2027")
        self.assertEqual(self.r["nameLong"], "Helsinki – Stockholm – … – Lisbon – Helsinki · 8.6.2027")
        self.assertEqual(self.r["nameNoDate"], "A – B")
        self.assertEqual(self.r["nameCut"], 80)


if __name__ == "__main__":
    unittest.main()
