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


    # ---- combining saved trips into one (IDEA-37, D-90)

    def test_a_link_in_parts(self):
        self.assertEqual(self.r["split"][0], {"start": "stockholm", "stops": ["paris.2", "vienna.1@1100"], "end": "stockholm",
                                              "rest": ["2027-05-03", "0600", "0900", "night", "se", "late", "fastbus"]})
        self.assertEqual(self.r["split"][1], {"start": "berlin", "stops": [], "end": "prague",
                                              "rest": ["2027-12-24", "0600", "0900", "night", "de"]})
        self.assertEqual(self.r["split"][2:], [None] * 4)      # no places, one place, not a link, nothing

    def test_two_trips_become_one(self):
        # where the first ends and the second starts: a stop of one night; the stops keep their nights
        # and leaving times; the date and the settings are the first trip's, the second's are dropped
        self.assertEqual(self.r["join"], {
            "hash": "helsinki/stockholm.1/rome.2@0800/palermo.1/budapest.1/tallinn.0/helsinki/2026-12-28/0600/0900/night/fi/youth",
            "joints": ["palermo"]})

    def test_parts_that_do_not_meet_get_two_stops(self):
        self.assertEqual(self.r["joinGap"], {
            "hash": "helsinki/stockholm.1/rome.1/palermo.1/budapest.1/tallinn.0/helsinki/2026-12-28/0600/0900/night/fi",
            "joints": ["rome", "palermo"]})

    def test_three_trips_in_the_order_given(self):
        self.assertEqual(self.r["joinThree"], {"hash": "a/b.1/c.2@1100/b.1/d/2027-05-03/0600/0900/night/se", "joints": ["b", "b"]})

    def test_combined_place_names_stay_as_the_link_has_them(self):
        k = "k%C3%B8benhavn"
        self.assertEqual(self.r["joinOdd"]["hash"],
                         f"{k}/l'hospitalet.1/frankfurt_(oder).0/{k}.1/l'hospitalet.1/frankfurt_(oder).0/{k}/2027-05-03/0600/0900/no-night/dk")

    def test_what_cannot_be_combined(self):
        # nothing, one trip, a part that is no link, a part without places, not a list, and a whole too long to save
        self.assertEqual(self.r["joinBad"], [None] * 7)


if __name__ == "__main__":
    unittest.main()
