#!/usr/bin/env python3
"""add_leg.py: how a pairs.txt line is read (FIX-26). No Transitous and no data files needed:
parse_line() takes the line apart, every_entry() and own_entry() make the legs.yaml entry
for lines with their own times.

    python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import add_leg as A  # noqa: E402

TODAY = "2026-12-26"


def parse(svc: str) -> A.Line:
    return A.parse_line(f"Rome -> Naples : {svc}")


class ParseLine(unittest.TestCase):
    def test_a_named_train(self):
        ln = A.parse_line("Stockholm -> Malmö : X2 523")
        self.assertEqual((ln.a, ln.b, ln.service), ("Stockholm", "Malmö", "X2 523"))
        self.assertEqual((ln.flags, ln.near, ln.runs, ln.every, ln.times), (frozenset(), None, None, None, None))
        self.assertFalse(ln.own_times)

    def test_spaces_around_the_parts_do_not_matter(self):
        ln = A.parse_line("  Frankfurt (Oder)->Poznań:EC 41  ")
        self.assertEqual((ln.a, ln.b, ln.service), ("Frankfurt (Oder)", "Poznań", "EC 41"))

    def test_not_a_line(self):
        for text in ("nonsense", "A -> B", "A -> B :", "-> B : x", ""):
            self.assertIsNone(A.parse_line(text), text)

    def test_star_lines(self):
        self.assertEqual(parse("*").service, "*")
        self.assertEqual(parse("EST*").service, "EST*")
        ln = parse("* bus")
        self.assertEqual((ln.service, ln.flags, ln.mode), ("*", {"bus"}, "bus"))
        self.assertEqual(parse("* train").flags, {"train"})

    def test_look_from_about_a_time(self):
        ln = parse("ICE 271 @08:30")
        self.assertEqual((ln.service, ln.near), ("ICE 271", "08:30"))
        self.assertEqual(parse("ICE 271 @ 8:30").near, "8:30")

    def test_own_times(self):
        ln = A.parse_line("Helsinki -> Tallinn : Megastar 07:30-09:30 ferry")
        self.assertEqual((ln.service, ln.times, ln.flags, ln.mode), ("Megastar", ("07:30", "09:30", 0), {"ferry"}, "ferry"))
        self.assertTrue(ln.own_times)
        self.assertEqual(parse("Bus 7:05–9:10").times, ("7:05", "9:10", 0))          # an en dash works too

    def test_own_times_a_day_later(self):                                           # FIX-19: Canary ferries
        ln = parse("Baleària ferry night 16:00-02:30+1 tue")
        self.assertEqual((ln.service, ln.times, ln.runs, ln.flags), ("Baleària", ("16:00", "02:30", 1), "tue", {"ferry", "night"}))

    def test_every(self):
        ln = parse("Topo every 30 06:00-22:30 0:45 mon-fri")
        self.assertEqual((ln.service, ln.every, ln.runs, ln.times), ("Topo", (30, "06:00", "22:30", "0:45"), "mon-fri", None))
        self.assertTrue(ln.own_times)

    def test_run_days(self):
        self.assertEqual(parse("Bus 07:00-08:00 sat,sun").runs, "sat,sun")
        self.assertEqual(parse("Bus 07:00-08:00 Mon-Fri").runs, "mon-fri")
        self.assertIsNone(parse("Coach 07:00-08:00 daily").runs)                    # daily = no 'runs' at all
        self.assertEqual(parse("Coach 07:00-08:00 daily").service, "Coach")

    def test_run_days_count_only_after_own_times(self):
        ln = parse("RE 5 sat")                         # a lookup line: 'sat' stays in the name it looks for
        self.assertEqual((ln.service, ln.runs), ("RE 5 sat", None))

    def test_a_flag_word_in_the_name_is_not_a_flag(self):                           # FIX-13
        ln = parse("Bus 20:30 bus 20:30-23:50")
        self.assertEqual((ln.service, ln.flags, ln.times), ("Bus 20:30", {"bus"}, ("20:30", "23:50", 0)))
        ln = parse("Night Ferry Express 22:00-07:00 ferry")
        self.assertEqual((ln.service, ln.flags), ("Night Ferry Express", {"ferry"}))

    def test_a_name_of_flag_words_only_is_read_as_flags(self):
        ln = parse("Night Ferry 22:00-07:00")          # nothing but flag words before the times: no name is left
        self.assertEqual((ln.service, ln.flags), ("", {"night", "ferry"}))

    def test_flags_in_any_order_and_case(self):
        ln = parse("FlixBus Alt BUS 06:30-07:59")
        self.assertEqual((ln.service, ln.flags, ln.mode), ("FlixBus", {"alt", "bus"}, "bus"))
        self.assertEqual(parse("NJ 294 night 18:10-09:33").mode, "train")

    def test_own_times_without_a_name(self):
        self.assertEqual(parse("07:00-08:00 bus").service, "")

    def test_own_times_says_the_same_as_parse_line(self):
        for svc, own in (("X2 523", False), ("*", False), ("ICE 271 @08:30", False), ("Bus 07:00-08:00", True),
                         ("Bus 07:00-08:00 sat", True), ("Bus 16:00-02:30+1", True), ("x every 60 07:00-21:00 2:17", True),
                         ("x every 60 07:00-21:00 2:17 mon-fri", True), ("IC 21:02", False)):
            self.assertEqual(A.own_times(f"Rome -> Naples : {svc}"), own, svc)
        self.assertFalse(A.own_times("nonsense"))


class OwnEntries(unittest.TestCase):
    def test_own_times_entry(self):
        e = A.own_entry(parse("FlixBus bus 6:30-07:59 mon-fri"), "Rome", "Naples", TODAY)
        self.assertEqual(e, {"from": "Rome", "to": "Naples", "dep": "06:30", "arr": "07:59", "service": "FlixBus",
                             "mode": "bus", "night": False, "runs": "mon-fri", "checked": TODAY, "source": "manual"})

    def test_night_flag_and_days(self):
        self.assertTrue(A.own_entry(parse("NJ 294 night 18:10-09:33"), "Rome", "Naples", TODAY)["night"])
        e = A.own_entry(parse("Baleària ferry 16:00-02:30+1"), "Rome", "Naples", TODAY)
        self.assertEqual((e["days"], e["night"], e["mode"]), (1, True, "ferry"))
        self.assertNotIn("days", A.own_entry(parse("Bus 07:00-08:00"), "Rome", "Naples", TODAY))

    def test_night_only_through_the_small_hours(self):                               # FIX-23, the router's rule (D-27)
        night = lambda times: A.own_entry(parse(f"Coach bus {times}"), "Rome", "Naples", TODAY)["night"]
        self.assertFalse(night("16:45-00:05"))         # an evening bus that ends just after midnight
        self.assertFalse(night("23:13-00:43"))         # short, and over before 01:00
        self.assertFalse(night("00:30-02:00"))         # under 3 hours
        self.assertTrue(night("22:11-08:21"))
        self.assertTrue(night("21:00-01:30"))          # runs into 01:00-05:00
        self.assertTrue(night("02:30-13:00"))          # leaves after midnight (the Palermo ferry)
        self.assertFalse(night("05:00-09:00"))
        self.assertTrue(A.own_entry(parse("Coach bus night 16:45-00:05"), "Rome", "Naples", TODAY)["night"])   # said so

    def test_alt_and_no_name(self):
        e = A.own_entry(parse("07:00-08:00 bus alt"), "Rome", "Naples", TODAY)
        self.assertEqual((e["service"], e["alternative"]), ("?", True))
        self.assertNotIn("alternative", A.own_entry(parse("Bus 07:00-08:00"), "Rome", "Naples", TODAY))

    def test_every_entry(self):
        e = A.every_entry(parse("Topo every 30 6:00-22:30 0:45 mon-fri"), "Hendaye", "Irun", TODAY)
        self.assertEqual(e, {"from": "Hendaye", "to": "Irun", "service": "Topo", "every": 30, "first": "06:00",
                             "last": "22:30", "duration": "0:45", "runs": "mon-fri", "mode": "train", "night": False,
                             "checked": TODAY, "source": "manual"})

    def test_every_entry_refuses_bad_values(self):
        for svc, word in (("x every 3 07:00-21:00 2:17", "between 5 and 720"), ("x every 900 07:00-21:00 2:17", "between 5 and 720"),
                          ("x every 60 21:00-07:00 2:17", "last departure"), ("x every 60 07:00-21:00 0:00", "journey time")):
            e = A.every_entry(parse(svc), "Rome", "Naples", TODAY)
            self.assertIsInstance(e, str, svc)
            self.assertIn(word, e)


LEGS = """legs:
  - {from: A, to: B, dep: "08:00", arr: "09:00", service: IC 1}
  - {from: A, to: B, service: RE, times: ["10:00-11:00", "12:00-13:00"], query: "*", source: transitous}
  - {from: B, to: C, dep: "09:30", arr: "10:30", service: IC 2, note: "R&B: 5"}   # a comment
"""


def entry(**kw) -> dict:
    return {"mode": "train", "checked": TODAY, "source": "manual", **kw}


class WriteEntries(unittest.TestCase):
    """legs.yaml on disk: entries are added, replaced and removed as text, and a broken file is never
    written (FIX-41: checked without parsing all of the file slowly for every saved line)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.legs = Path(self.tmp.name) / "legs.yaml"
        self.legs.write_text(LEGS)
        self.patch = mock.patch.object(A, "LEGS", self.legs)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.tmp.cleanup()

    def services(self):
        return [e["service"] for e in yaml.safe_load(self.legs.read_text())["legs"]]

    def test_a_new_entry_goes_to_the_end(self):
        A.write_entries([entry(**{"from": "C", "to": "D", "dep": "07:00", "arr": "08:00", "service": "X 9", "mode": "bus"})], [])
        self.assertEqual(self.services(), ["IC 1", "RE", "IC 2", "X 9"])
        self.assertIn(A.SECTION, self.legs.read_text())

    def test_an_entry_is_replaced_where_it_was(self):
        olds = A.existing_all("A", "B", "RE", "*")
        self.assertEqual(len(olds), 1)
        A.write_entries([entry(**{"from": "A", "to": "B", "service": "RE", "times": ["10:05-11:05"] + ["%02d:00-%02d:50" % (h, h) for h in range(11, 20)],
                                  "query": "*", "source": "transitous"}),          # more than six times: the entry takes two lines
                         entry(**{"from": "A", "to": "B", "service": "RE", "times": ["14:00-15:00"], "runs": "sat", "query": "*", "source": "transitous"})], olds)
        legs = yaml.safe_load(self.legs.read_text())["legs"]
        self.assertEqual([e["service"] for e in legs], ["IC 1", "RE", "RE", "IC 2"])
        self.assertEqual((legs[1]["times"][0], len(legs[1]["times"]), legs[2]["runs"]), ("10:05-11:05", 10, "sat"))
        self.assertIn("# a comment", self.legs.read_text())            # the rest of the file is left as it was

    def test_entries_are_removed(self):
        A.write_entries([], A.existing_all("A", "B", "IC 1"))
        self.assertEqual(self.services(), ["RE", "IC 2"])

    def test_a_broken_new_entry_is_not_written(self):
        with mock.patch.object(A, "entry_text", lambda e: "  - {from: A, to: [}"):
            with self.assertRaises(yaml.YAMLError):
                A.write_entries([entry(**{"from": "A", "to": "B"})], [])
        self.assertEqual(self.legs.read_text(), LEGS)

    def test_a_file_that_would_not_read_is_not_written(self):
        broken = LEGS + "  - {from: A, to: B, service: [unclosed\n"
        self.legs.write_text(broken)
        with self.assertRaises(yaml.YAMLError):
            A.write_entries([entry(**{"from": "C", "to": "D", "dep": "07:00", "arr": "08:00", "service": "X 9"})], [])
        self.assertEqual(self.legs.read_text(), broken)

    def test_the_fast_parser_is_a_safe_one(self):
        # like yaml.safe_load: plain data only, never Python objects
        with self.assertRaises(yaml.YAMLError):
            yaml.load("a: !!python/object/apply:os.getcwd []", Loader=A.FAST_LOADER)
        self.assertEqual(yaml.load(LEGS, Loader=A.FAST_LOADER), yaml.safe_load(LEGS))

    def test_entries_are_read_again_after_every_save(self):
        text = self.legs.read_text()
        first = [(m.group(0), d) for m, d in A.parsed_blocks(text)]
        self.assertEqual([d["service"] for _, d in first], ["IC 1", "RE", "IC 2"])
        A.write_entries([entry(**{"from": "A", "to": "B", "dep": "08:10", "arr": "09:10", "service": "IC 1"})], A.existing_all("A", "B", "IC 1"))
        after = A.parsed_blocks(self.legs.read_text())
        self.assertEqual([(d["service"], d.get("dep")) for _, d in after], [("IC 1", "08:10"), ("RE", None), ("IC 2", "09:30")])
        for m, d in after:                                             # each entry is what its own text says
            self.assertEqual(d, yaml.safe_load(m.group(0).strip()[2:]))
            self.assertEqual(self.legs.read_text()[m.start():m.end()], m.group(0))
        self.assertEqual(A.existing_all("A", "B", "IC 1")[0].group(0).count("08:10"), 1)


if __name__ == "__main__":
    unittest.main()
