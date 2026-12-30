#!/usr/bin/env python3
"""data/bikes.yaml and the blog page made from it (IDEA-40, D-93).

The page is made by the code of the dogs page (src/make_dogs.py), which tests/test_dogs.py tests:
what check() catches, and that no text becomes HTML. Here: this file is whole, its page comes out
as one line of ASCII with every link landing, and the anchors that are out there stay. The page is
tested as it is published: with its last part, "In numbers" (tests/test_bikes_stats.py, D-94).

    python3 -m unittest tests.test_bikes
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import make_bikes  # noqa: E402
import make_dogs  # noqa: E402

# The anchors of the page as it was first made on 29.12.2026 (see tests/test_dogs.py on why they are kept).
PUBLISHED = """
toc by-country international-trains
albania austria belgium bosnia-and-herzegovina bulgaria croatia czechia denmark estonia finland france
georgia germany greece hungary ireland italy latvia lithuania luxembourg moldova montenegro netherlands
north-macedonia norway poland portugal romania serbia slovakia slovenia spain sweden switzerland turkiye
united-kingdom
eurostar-london eurostar-continental tgv-international ice-international intercity-berlin
eurocity-amsterdam-brussels intercity-brussels-luxembourg nightjet european-sleeper
eurocity-berlin-prague-budapest eurocity-berlin-warsaw oresund-trains snalltaget
in-numbers
""".split()                                    # in-numbers: the part added on 30.12.2026 (D-94)


class Seen(HTMLParser):
    """The tags, ids and links of a page."""

    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.tags, self.ids, self.hrefs = set(), [], []
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.add(tag)
        for k, v in attrs:
            if k == "id":
                self.ids.append(v)
            elif k == "href":
                self.hrefs.append(v)


class TheFile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = make_dogs.load(ROOT / "data" / "bikes.yaml")
        cls.html = make_bikes.page(cls.data)
        cls.seen = Seen(cls.html)

    def test_the_file_is_whole(self):
        self.assertEqual(make_dogs.check(self.data), [])

    def test_no_published_anchor_is_gone(self):
        self.assertEqual([a for a in PUBLISHED if a not in self.seen.ids], [])

    def test_no_anchor_twice(self):
        self.assertEqual(len(self.seen.ids), len(set(self.seen.ids)))

    def test_one_line_of_ascii(self):
        self.assertNotIn("\n", self.html)
        self.html.encode("ascii")

    def test_every_link_within_the_page_lands(self):
        inside = [h[1:] for h in self.seen.hrefs if h.startswith("#")]
        self.assertTrue(inside)
        self.assertEqual([h for h in inside if h not in self.seen.ids], [])

    def test_links_go_only_to_the_sources_and_the_pages_named_above_the_contents(self):
        allowed = {s["url"] for s in self.data["sources"].values()} | {make_bikes.SEAT61, make_bikes.ECF, make_bikes.RAILEUROPE, make_bikes.NIGHT_TRAINS}
        self.assertEqual({h for h in self.seen.hrefs if not h.startswith("#")} - allowed, set())

    def test_only_the_tags_of_the_dogs_page(self):
        self.assertLessEqual(self.seen.tags, set("style div p a strong ul li h2 h3 table tr th td span br".split()))

    def test_the_words_above_name_the_starting_points_and_the_two_other_pages(self):
        self.assertIn(make_bikes.NIGHT_TRAINS, self.html)
        self.assertIn(make_bikes.SEAT61, self.html)
        self.assertIn(make_bikes.ECF, self.html)
        self.assertIn(make_bikes.RAILEUROPE, self.html)
        self.assertNotIn("guide to taking a dog", self.html)        # make_dogs' own words are not used here


class Build(unittest.TestCase):
    def test_it_writes_the_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = make_bikes.build(ROOT, Path(tmp) / "bikes.html", quiet=True)
            self.assertEqual(out.read_text(encoding="ascii"), make_bikes.page(make_dogs.load(ROOT / "data" / "bikes.yaml")))

    def test_the_dogs_page_is_still_made_from_its_own_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = make_dogs.build(ROOT, Path(tmp) / "dogs.html", quiet=True).read_text(encoding="ascii")
            self.assertIn("guide to taking a dog", text)
            self.assertNotIn("Cyclists Love Trains", text)


if __name__ == "__main__":
    unittest.main()
