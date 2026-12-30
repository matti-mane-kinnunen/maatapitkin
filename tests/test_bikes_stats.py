#!/usr/bin/env python3
"""The bicycles page in numbers (IDEA-41, D-94): data/bikes_coding.txt and src/bikes_stats.py.

The coded values are typed by hand beside sentences that change. So: every line must rest on words that
are in its cell (read_coding refuses the others - tried here on a small file), the counts must add up,
a cell that is wholly "< to be checked >" must come out as "not known", and the part of the page must be
made of escaped texts, with anchors of its own. The notes on readings are typed by hand as well: what they
say of single entries must be in those entries (check_readings).

    python3 -m unittest tests.test_bikes_stats
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import bikes_stats  # noqa: E402
import make_bikes  # noqa: E402
import make_dogs  # noqa: E402
from make_dogs import MARK  # noqa: E402

SMALL = """
sources:
  a: {label: "a.example", url: "https://a.example/bikes"}
countries:
  title: "By country"
  anchor: by-country
  fields: {operator: "Operator", trains: "Trains", night_trains: "Night trains", ticket: "Ticket", reservation: "Reservation",
           limits: "Limits", folding: "Folding", packed: "Packed", special: "Special", buy: "Buy", status: "Status", src: "Sources"}
  entries:
    Aland:
      operator: "A-Rail"
      trains: "All trains: 4-8 spaces. Not on the <b>Flyer</b>."
      night_trains: "< to be checked >"
      ticket: "5 euros, whatever the distance"
      reservation: "Compulsory."
      limits: "At most 180 cm."
      folding: "Free when folded to 90 × 60 × 40 cm."
      packed: "< to be checked >"
      special: "E-bikes: yes."
      buy: "Online."
      status: "Made up for the tests."
      checked: 2026-12-30
      src: [a]
    Bland:
      operator: "B-Rail"
      trains: "Assembled bicycles are not carried."
      night_trains: "None."
      ticket: "< to be checked >"
      reservation: "< to be checked >"
      limits: "< to be checked >"
      folding: "Something about a page elsewhere: < to be checked >"
      packed: "< to be checked >"
      special: "< to be checked >"
      buy: "< to be checked >"
      status: "Made up for the tests."
      checked: 2026-12-29
      src: [a]
international:
  title: "International trains"
  anchor: international-trains
  fields: {operator: "Operator", trains: "Trains", ticket: "Ticket", reservation: "Reservation", folding: "Folding",
           packed: "Packed", special: "Special", buy: "Buy", status: "Status", src: "Sources"}
  entries:
    a-b-express:
      name: "A–B Express"
      operator: "A-Rail and B-Rail"
      trains: "Some trains carry bicycles."
      ticket: "10 kr"
      reservation: "< to be checked >"
      folding: "< to be checked >"
      packed: "< to be checked >"
      special: "< to be checked >"
      buy: "Online."
      status: "Made up for the tests."
      checked: 2026-12-30
      src: [a]
"""
GOOD = """
# a comment, and a blank line after it

Aland | ld | all | trains | All trains
Aland | spaces | 4-8 | trains | 4-8 spaces
Aland | excluded | the <b>Flyer</b> | trains | Not on the <b>Flyer</b>.
Aland | price_model | flat | ticket | 5 euros, whatever the distance
Aland | price | 5 EUR | ticket | 5 euros
Aland | res | compulsory | reservation | Compulsory.
Aland | folding | free | folding | Free when folded
Aland | maxlen | 180 | limits | At most 180 cm.
Bland | ordinary | no | trains | Assembled bicycles are not carried.
Bland | ld | none | trains | Assembled bicycles are not carried.
Bland | night | none | night_trains | None.
a-b-express | carried | some | trains | Some trains carry bicycles.
"""


def small():
    data = yaml.safe_load(SMALL)
    assert make_dogs.check(data) == [], make_dogs.check(data)
    return data


class TheCoding(unittest.TestCase):
    """data/bikes_coding.txt against data/bikes.yaml as they are."""

    @classmethod
    def setUpClass(cls):
        cls.data = make_dogs.load(ROOT / "data" / "bikes.yaml")
        text = (ROOT / "data" / bikes_stats.CODING).read_text(encoding="utf-8")
        cls.coding, cls.bad, cls.lines = bikes_stats.read_coding(text, cls.data)
        cls.st = bikes_stats.compute(cls.data, cls.coding, cls.lines)
        cls.names = list(cls.data["countries"]["entries"])

    def test_every_line_rests_on_words_that_are_in_its_cell(self):
        self.assertEqual(self.bad, [])
        self.assertGreater(self.lines, 300)

    def test_the_notes_on_readings_rest_on_words_that_are_in_their_cells(self):
        self.assertEqual(bikes_stats.check_readings(self.data), [])
        self.assertGreater(len(bikes_stats.READINGS_REST_ON), 15)

    def test_every_count_adds_up_and_names_each_country_once(self):
        for var, rows in self.st["tallies"].items():
            named = [n for r in rows for n in r["entries"]]
            self.assertEqual(sorted(named), sorted(self.names), var)
            self.assertEqual(sum(r["n"] for r in rows), len(self.names), var)

    def test_a_cell_that_is_all_mark_is_not_known(self):
        for var, field in bikes_stats.FIELD_OF.items():
            unknown = set(next(r for r in self.st["tallies"][var] if r["value"] == "unknown")["entries"])
            whole = {n for n, e in self.data["countries"]["entries"].items() if str(e[field]).strip() == MARK}
            self.assertLessEqual(whole, unknown, var)
            self.assertEqual(sorted(unknown - whole), sorted(self.st["text_but_no_value"][var]), var)

    def test_ordinary_follows_from_the_long_distance_answer(self):
        ld = {n: r["value"] for r in self.st["tallies"]["ld"] for n in r["entries"]}
        ordinary = {n: r["value"] for r in self.st["tallies"]["ordinary"] for n in r["entries"]}
        for n in self.names:
            if ld[n] not in ("none", "unknown"):
                self.assertEqual(ordinary[n], "yes", n)

    def test_the_prices_hang_together(self):
        p = self.st["prices"]
        models = {n: r["value"] for r in self.st["tallies"]["price_model"] for n in r["entries"]}
        self.assertEqual(len(p["rows"]), sum(1 for v in models.values() if v != "unknown"))
        self.assertEqual(sorted(p["free"] + p["paid_with_an_amount"] + p["without_an_amount"]), sorted(r["entry"] for r in p["rows"]))
        for r in p["rows"]:
            if r.get("high_eur") is not None:
                self.assertLessEqual(r["low_eur"], r["high_eur"], r["entry"])
        self.assertEqual(p["paid"]["middle"]["n"], len(p["paid_with_an_amount"]))

    def test_the_marks_counted_are_the_marks_of_the_file(self):
        c = self.st["completeness"]
        fields = lambda sec: [f for f in self.data[sec]["fields"] if f not in ("status", "src", "operator")]
        for sec in ("countries", "international"):
            marks = sum(str(e[f]).count(MARK) for e in self.data[sec]["entries"].values() for f in fields(sec))
            self.assertEqual(c[sec]["marks"], marks)
            self.assertEqual(c[sec]["clear"] + c[sec]["partly"] + c[sec]["whole"], c[sec]["cells"])

    def test_in_short_is_whole_sentences(self):
        for line in self.st["in_short"]:
            self.assertTrue(line.endswith("."), line)
            for hole in ("None", "nan", "{", "}"):
                self.assertNotIn(hole, line)

    def test_the_numbers_can_be_written_out(self):
        self.assertEqual(json.loads(json.dumps(self.st))["meta"]["countries"], len(self.names))
        self.assertIn("In numbers", bikes_stats.markdown(self.st))


class ReadCoding(unittest.TestCase):
    """What read_coding refuses, on a small file."""

    def wrong(self, line):
        coding, bad, n = bikes_stats.read_coding(GOOD + line + "\n", small())
        self.assertEqual(len(bad), 1, bad)
        self.assertEqual(n, 12)                     # the good lines are still read
        return bad[0]

    def test_the_small_file_reads(self):
        coding, bad, n = bikes_stats.read_coding(GOOD, small())
        self.assertEqual((bad, n), ([], 12))
        self.assertEqual(coding["Aland"]["ld"][0]["value"], "all")
        self.assertFalse(coding["Aland"]["ld"][0]["marked"])

    def test_words_that_are_not_in_the_cell(self):
        self.assertIn("not in Aland / buy", self.wrong("Aland | buy_online | yes | buy | On the web."))

    def test_a_cell_that_is_all_mark(self):
        self.assertIn("nothing to code", self.wrong(f"Bland | buy_online | no | buy | {MARK}"))

    def test_an_entry_a_variable_a_value_or_a_field_that_is_not_there(self):
        self.assertIn("no entry", self.wrong("Cland | ld | all | trains | All trains"))
        self.assertIn("not a variable", self.wrong("Aland | speed | all | trains | All trains"))
        self.assertIn("cannot be", self.wrong("Aland | ebike | perhaps | special | E-bikes: yes."))
        self.assertIn("not a field", self.wrong("Aland | ebike | yes | status | Made up"))

    def test_a_variable_in_the_wrong_part(self):
        self.assertIn("is for the entries of international", self.wrong("Aland | carried | yes | trains | All trains"))

    def test_the_same_thing_twice(self):
        self.assertIn("coded twice", self.wrong("Aland | ld | most | trains | All trains"))

    def test_a_line_that_is_not_five_parts(self):
        self.assertIn("write it as", self.wrong("Aland | ebike | yes | special"))

    def test_a_price_that_cannot_be_read(self):
        self.assertIn("no rate", self.wrong("a-b-express | price | 10 XYZ | ticket | 10 kr"))
        self.assertIn("price", self.wrong("a-b-express | price | cheap EUR | ticket | 10 kr"))
        self.assertIn("highest figure", self.wrong("a-b-express | spaces | 4-? | trains | Some trains"))

    def test_a_coding_with_a_fault_stops_the_page(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "coding.txt"
            path.write_text(GOOD + "Aland | ld | most | trains | All trains\n", encoding="utf-8")
            with self.assertRaises(SystemExit) as stop:
                bikes_stats.stats(small(), path, rest_on=[])
            self.assertIn("--without-numbers", str(stop.exception))

    def test_a_note_whose_words_are_gone_stops_the_page(self):
        import tempfile
        here, gone = ("Aland", "trains", "All trains"), ("Aland", "trains", "Every train")
        self.assertEqual(bikes_stats.check_readings(small(), [here]), [])
        bad = bikes_stats.check_readings(small(), [here, gone, ("Cland", "trains", "All trains"), ("Aland", "speed", "All trains")])
        self.assertEqual(len(bad), 3)
        self.assertIn("Aland / trains: 'Every train'", bad[0])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "coding.txt"
            path.write_text(GOOD, encoding="utf-8")
            self.assertEqual(bikes_stats.stats(small(), path, rest_on=[here])["meta"]["countries"], 2)
            with self.assertRaises(SystemExit) as stop:
                bikes_stats.stats(small(), path, rest_on=[gone])
            self.assertIn("READINGS", str(stop.exception))


class ThePart(unittest.TestCase):
    """The part of the page, made from the small file: nothing typed by hand becomes HTML."""

    @classmethod
    def setUpClass(cls):
        cls.data = small()
        coding, bad, n = bikes_stats.read_coding(GOOD, cls.data)
        cls.part = bikes_stats.section(bikes_stats.compute(cls.data, coding, n))

    def test_no_text_becomes_html(self):
        self.assertNotIn("<b>", self.part["html"])                 # from a cell, and from a coded value
        self.assertIn("the &lt;b&gt;Flyer&lt;/b&gt;", self.part["html"])

    def test_one_line(self):
        self.assertNotIn("\n", self.part["html"])

    def test_its_anchors_are_its_own(self):
        anchors = [a for _, a in self.part["contents"]]
        self.assertEqual(len(anchors), len(set(anchors)))
        self.assertTrue(all(a.startswith("numbers-") for a in anchors))
        for a in anchors:
            self.assertIn(f'id="{a}"', self.part["html"])

    def test_names_link_to_their_entries(self):
        self.assertIn('<a href="#aland">Aland</a>', self.part["html"])
        self.assertIn('<a href="#a-b-express">A–B Express</a>', self.part["html"])

    def test_the_page_takes_it(self):
        page = make_dogs.page(self.data, more=self.part)
        self.assertIn('<h2 id="in-numbers">In numbers</h2>', page)
        self.assertIn('<a href="#in-numbers"><strong>In numbers</strong></a>', page)
        page.encode("ascii")

    def test_an_anchor_that_is_taken_stops_the_page(self):
        data = small()
        data["countries"]["entries"]["In numbers"] = dict(data["countries"]["entries"]["Bland"])
        with self.assertRaises(SystemExit):
            make_dogs.page(data, more=self.part)


class ThePage(unittest.TestCase):
    def test_the_bicycles_page_ends_with_its_numbers(self):
        data = make_dogs.load(ROOT / "data" / "bikes.yaml")
        with_numbers, without = make_bikes.page(data), make_bikes.page(data, with_numbers=False)
        self.assertEqual(without, make_dogs.page(data, make_bikes.INTRO))
        self.assertIn('<h2 id="in-numbers">', with_numbers)
        self.assertNotIn("in-numbers", without)
        self.assertLess(with_numbers.index('id="snalltaget"'), with_numbers.index('id="in-numbers"'))


if __name__ == "__main__":
    unittest.main()
