#!/usr/bin/env python3
"""The dogs page in numbers (IDEA-42, D-95): data/dogs_coding.txt and src/dogs_stats.py.

The method and its code are those of the bicycles page (tests/test_bikes_stats.py tries what the reader of
the coding refuses). Here: every line and every note of the dogs coding rests on words that are in its cell,
the counts add up, what is all "< to be checked >" comes out as "not known", the book of the dogs page is the
one in use, and the part of the page is made of escaped texts with anchors of its own.

    python3 -m unittest tests.test_dogs_stats
"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import bikes_stats  # noqa: E402
import dogs_stats  # noqa: E402
import make_dogs  # noqa: E402
from make_dogs import MARK  # noqa: E402

FIELDS = """{operator: "Operator", trains: "Trains", small_dog: "Small dog", small_ticket: "Small dog: ticket",
           large_dog: "Large dog", large_ticket: "Large dog: ticket", buy: "Buy", %smax_per_passenger: "Max",
           status: "Status", src: "Sources"}"""
SMALL = f"""
sources:
  a: {{label: "a.example", url: "https://a.example/dogs"}}
countries:
  title: "By country"
  anchor: by-country
  fields: {FIELDS % 'night_trains: "Night trains", '}
  entries:
    Aland:
      operator: "A-Rail"
      trains: "All trains. Not in the bistro."
      small_dog: "In a carrier of at most 60 × 40 × 30 cm."
      small_ticket: "Free"
      large_dog: "On a lead and muzzled. Papers: a <b>pass</b>."
      large_ticket: "5 euros, whatever the distance"
      buy: "Online."
      night_trains: "< to be checked >"
      max_per_passenger: "2 dogs"
      status: "Made up for the tests."
      checked: 2026-12-30
      src: [a]
    Bland:
      operator: "B-Rail"
      trains: "All trains."
      small_dog: "No size classes."
      small_ticket: "Free"
      large_dog: "< to be checked >"
      large_ticket: "Free"
      buy: "No ticket needed."
      night_trains: "Only with a compartment to yourself."
      max_per_passenger: "< to be checked >"
      status: "Made up for the tests."
      checked: 2026-12-29
      src: [a]
international:
  title: "International trains"
  anchor: international-trains
  fields: {FIELDS % ''}
  entries:
    a-b-express:
      name: "A–B Express"
      operator: "A-Rail and B-Rail"
      trains: "Dogs welcome."
      small_dog: "< to be checked >"
      small_ticket: "Free"
      large_dog: "< to be checked >"
      large_ticket: "10 kr"
      buy: "< to be checked >"
      max_per_passenger: "< to be checked >"
      status: "Made up for the tests."
      checked: 2026-12-30
      src: [a]
    b-c-express:
      name: "B–C Express"
      operator: "B-Rail"
      trains: "No pets."
      small_dog: "Not carried"
      small_ticket: "Not carried"
      large_dog: "Not carried"
      large_ticket: "Not carried"
      buy: "Not carried"
      max_per_passenger: "Not carried"
      status: "Made up for the tests."
      checked: 2026-12-30
      src: [a]
"""
GOOD = """
# a comment, and a blank line after it

Aland | small_ticket | free | small_ticket | Free
Aland | small_def | size | small_dog | In a carrier of at most 60 × 40 × 30 cm.
Aland | large_ticket | flat | large_ticket | 5 euros, whatever the distance
Aland | price | 5 EUR | large_ticket | 5 euros
Aland | muzzle | always | large_dog | On a lead and muzzled.
Aland | lead | yes | large_dog | On a lead and muzzled.
Aland | papers | a <b>pass</b> | large_dog | Papers: a <b>pass</b>.
Aland | no_dining | yes | trains | Not in the bistro.
Aland | max | 2 | max_per_passenger | 2 dogs
Aland | buy_online | yes | buy | Online.
Bland | small_ticket | free | small_ticket | Free
Bland | small_def | none | small_dog | No size classes.
Bland | large_ticket | free | large_ticket | Free
Bland | night | private | night_trains | Only with a compartment to yourself.
Bland | buy_online | not_needed | buy | No ticket needed.
a-b-express | carried | yes | trains | Dogs welcome.
a-b-express | small_ticket | free | small_ticket | Free
a-b-express | large_ticket | flat | large_ticket | 10 kr
a-b-express | price | 10 SEK | large_ticket | 10 kr
b-c-express | carried | no | trains | No pets.
"""
LINES = 20


def small():
    data = yaml.safe_load(SMALL)
    assert make_dogs.check(data) == [], make_dogs.check(data)
    return data


class TheCoding(unittest.TestCase):
    """data/dogs_coding.txt against data/dogs.yaml as they are."""

    @classmethod
    def setUpClass(cls):
        cls.data = make_dogs.load(ROOT / "data" / "dogs.yaml")
        text = (ROOT / "data" / dogs_stats.CODING).read_text(encoding="utf-8")
        cls.coding, cls.bad, cls.lines = bikes_stats.read_coding(text, cls.data, dogs_stats.BOOK)
        cls.st = dogs_stats.compute(cls.data, cls.coding, cls.lines)
        cls.names = list(cls.data["countries"]["entries"])
        cls.trains = list(cls.data["international"]["entries"])

    def test_every_line_rests_on_words_that_are_in_its_cell(self):
        self.assertEqual(self.bad, [])
        self.assertGreater(self.lines, 300)

    def test_the_notes_on_readings_rest_on_words_that_are_in_their_cells(self):
        self.assertEqual(bikes_stats.check_readings(self.data, dogs_stats.READINGS_REST_ON), [])
        self.assertGreater(len(dogs_stats.READINGS_REST_ON), 25)

    def test_every_count_adds_up_and_names_each_country_once(self):
        for var, rows in self.st["tallies"].items():
            named = [n for r in rows for n in r["entries"]]
            self.assertEqual(sorted(named), sorted(self.names), var)
            self.assertEqual(sum(r["n"] for r in rows), len(self.names), var)

    def test_a_cell_that_is_all_mark_is_not_known(self):
        for var, field in dogs_stats.FIELD_OF.items():
            unknown = set(next(r for r in self.st["tallies"][var] if r["value"] == "unknown")["entries"])
            whole = {n for n, e in self.data["countries"]["entries"].items() if str(e[field]).strip() == MARK}
            self.assertLessEqual(whole, unknown, var)
            self.assertEqual(sorted(unknown - whole), sorted(self.st["text_but_no_value"][var]), var)

    def test_a_guide_that_an_entry_only_names_is_not_counted_as_its_source(self):
        sb = self.st["source_basis"]
        for sec in ("countries", "international"):
            entries = self.data[sec]["entries"]
            self.assertEqual(set(sb[sec]["uses_seat61"]) & set(sb[sec]["names_seat61"]), set(), sec)
            self.assertEqual(sb[sec]["uses_seat61"], [n for n, e in entries.items() if "seat61" in e["src"]], sec)
            for n in sb[sec]["names_seat61"]:
                self.assertTrue(any("Seat61" in str(v) for f, v in entries[n].items() if f not in ("status", "src", "checked")), n)

    def test_a_railway_without_size_classes_is_counted_alike_on_both_sides(self):
        value = lambda var: {n: r["value"] for r in self.st["tallies"][var] for n in r["entries"]}
        small_dog, small_ticket, large_ticket = value("small_def"), value("small_ticket"), value("large_ticket")
        alike = [n for n in self.names if small_dog[n] == "none"]
        self.assertGreaterEqual(len(alike), 3)
        for n in alike:
            self.assertEqual(small_ticket[n] == "free", large_ticket[n] == "free", n)

    def test_a_train_that_takes_no_dogs_is_in_no_other_count(self):
        it = self.st["international"]
        refused = next(r for r in it["carried"] if r["value"] == "no")["entries"]
        self.assertEqual(sorted(it["taking"] + refused), sorted(self.trains))
        for var in ("small_ticket", "small_def", "large_ticket", "muzzle", "lead", "first", "buy_online"):
            named = [n for r in it[var] for n in r["entries"]]
            self.assertEqual(sorted(named), sorted(it["taking"]), var)
        for n in refused:
            self.assertEqual(set(self.coding[n]), {"carried"}, n)

    def test_the_prices_hang_together(self):
        p = self.st["prices"]
        models = {n: r["value"] for r in self.st["tallies"]["large_ticket"] for n in r["entries"]}
        self.assertEqual(len(p["rows"]), sum(1 for v in models.values() if v != "unknown"))
        self.assertEqual(sorted(p["free"] + p["paid_with_an_amount"] + p["without_an_amount"]), sorted(r["entry"] for r in p["rows"]))
        for r in p["rows"]:
            if r.get("high_eur") is not None:
                self.assertLessEqual(r["low_eur"], r["high_eur"], r["entry"])
        self.assertEqual(p["paid"]["middle"]["n"], len(p["paid_with_an_amount"]))
        self.assertTrue(all(models[n] == "free" for n in p["free"]))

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
            for hole in ("None", "nan", "{", "}", "()"):
                self.assertNotIn(hole, line)

    def test_the_numbers_can_be_written_out(self):
        self.assertEqual(json.loads(json.dumps(self.st))["meta"]["countries"], len(self.names))
        self.assertIn("# Dogs on trains in numbers", dogs_stats.markdown(self.st))


class TheBook(unittest.TestCase):
    """What may be coded for dogs is the dogs page's own book, on a small file."""

    def wrong(self, line):
        coding, bad, n = bikes_stats.read_coding(GOOD + line + "\n", small(), dogs_stats.BOOK)
        self.assertEqual(len(bad), 1, bad)
        self.assertEqual(n, LINES)                  # the good lines are still read
        return bad[0]

    def test_the_small_file_reads(self):
        coding, bad, n = bikes_stats.read_coding(GOOD, small(), dogs_stats.BOOK)
        self.assertEqual((bad, n), ([], LINES))
        self.assertEqual(coding["Aland"]["muzzle"][0]["value"], "always")

    def test_a_variable_of_the_bicycles_page_is_not_one_of_this_page(self):
        self.assertIn("src/dogs_stats.py", self.wrong("Aland | ld | all | trains | All trains."))
        self.assertIn("dogs.yaml has no entry", self.wrong("Cland | muzzle | always | large_dog | On a lead and muzzled."))

    def test_a_variable_in_the_wrong_part(self):
        self.assertIn("is for the entries of international", self.wrong("Aland | carried | yes | trains | All trains."))
        self.assertIn("is for the entries of countries", self.wrong("a-b-express | night | yes | trains | Dogs welcome."))

    def test_a_number_of_dogs_that_cannot_be_read(self):
        self.assertIn("number of dogs", self.wrong("Bland | max | 2-? | trains | All trains."))
        self.assertIn("no rate", self.wrong("Bland | daypass | 3 XYZ | trains | All trains."))

    def test_a_note_may_rest_on_the_cell_of_an_international_train(self):
        here, gone = ("a-b-express", "trains", "Dogs welcome."), ("a-b-express", "trains", "No pets.")
        self.assertEqual(bikes_stats.check_readings(small(), [here]), [])
        bad = bikes_stats.check_readings(small(), [here, gone, ("c-d-express", "trains", "Dogs welcome.")], "src/dogs_stats.py")
        self.assertEqual(len(bad), 2, bad)
        self.assertIn("a-b-express / trains", bad[0])

    def test_a_fault_in_the_coding_or_in_a_note_stops_the_page(self):
        here, gone = ("Aland", "trains", "All trains."), ("Aland", "trains", "Every train")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "coding.txt"
            path.write_text(GOOD, encoding="utf-8")
            self.assertEqual(dogs_stats.stats(small(), path, rest_on=[here])["meta"]["countries"], 2)
            with self.assertRaises(SystemExit) as stop:
                dogs_stats.stats(small(), path, rest_on=[gone])
            self.assertIn("READINGS in src/dogs_stats.py", str(stop.exception))
            path.write_text(GOOD + "Aland | muzzle | part | large_dog | On a lead and muzzled.\n", encoding="utf-8")
            with self.assertRaises(SystemExit) as stop:
                dogs_stats.stats(small(), path, rest_on=[])
            self.assertIn("make_dogs.py --without-numbers", str(stop.exception))


class ThePart(unittest.TestCase):
    """The part of the page, made from the small file: nothing typed by hand becomes HTML."""

    @classmethod
    def setUpClass(cls):
        cls.data = small()
        coding, bad, n = bikes_stats.read_coding(GOOD, cls.data, dogs_stats.BOOK)
        cls.st = dogs_stats.compute(cls.data, coding, n)
        cls.part = dogs_stats.section(cls.st)

    def test_no_text_becomes_html(self):
        self.assertNotIn("<b>", self.part["html"])                 # from a cell, and from a coded value
        self.assertIn("a &lt;b&gt;pass&lt;/b&gt;", self.part["html"])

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

    def test_the_small_counts(self):
        it = self.st["international"]
        self.assertEqual(it["taking"], ["a-b-express"])
        self.assertEqual(next(r["n"] for r in self.st["tallies"]["night"] if r["value"] == "unknown"), 1)
        self.assertEqual([r["entry"] for r in self.st["carriers"]], ["Aland"])

    def test_details_that_are_least_known_alike_are_all_named(self):
        # Aland's night trains, Bland's large dog and Bland's number of dogs are each wholly "< to be checked >"
        line = next(s for s in self.st["in_short"] if s.startswith("Still to be checked"))
        self.assertIn("the least known are 'Large dog', 'Night trains' and 'Max' (1 of 2 countries each).", line)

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
    def test_the_dogs_page_ends_with_its_numbers(self):
        data = make_dogs.load(ROOT / "data" / "dogs.yaml")
        with tempfile.TemporaryDirectory() as tmp:
            with_numbers = make_dogs.build(ROOT, Path(tmp) / "with.html", quiet=True).read_text(encoding="ascii")
            without = make_dogs.build(ROOT, Path(tmp) / "without.html", quiet=True, with_numbers=False).read_text(encoding="ascii")
        self.assertEqual(without, make_dogs.page(data))
        self.assertEqual(with_numbers, make_dogs.page(data, more=make_dogs.numbers(data, ROOT)))
        self.assertIn('<h2 id="in-numbers">', with_numbers)
        self.assertNotIn("in-numbers", without)
        self.assertLess(with_numbers.index('id="euskotren"'), with_numbers.index('id="in-numbers"'))
        self.assertNotIn("\n", with_numbers)

    def test_every_link_inside_the_page_lands(self):
        import re
        data = make_dogs.load(ROOT / "data" / "dogs.yaml")
        page = make_dogs.page(data, more=make_dogs.numbers(data, ROOT))
        ids = set(re.findall(r'id="([^"]+)"', page))
        self.assertEqual([h for h in re.findall(r'href="#([^"]+)"', page) if h not in ids], [])


if __name__ == "__main__":
    unittest.main()
