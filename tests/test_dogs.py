#!/usr/bin/env python3
"""data/dogs.yaml and the blog page made from it (IDEA-39, D-92).

The file is edited by hand and its texts are typed from other people's pages. So: the file must be
whole, check() must catch what a hand edit gets wrong, and nothing in a text may become HTML (as
tests/test_page_safety.py for the timetable data, D-47). The page's last part, "In numbers", has its
own tests (tests/test_dogs_stats.py, D-95); here it is only seen to be there.

    python3 -m unittest tests.test_dogs
"""
from __future__ import annotations

import copy
import datetime as dt
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import make_dogs  # noqa: E402

# The anchors of the page as it was first made on 29.12.2026: they may be in links people have shared.
# Renaming a key in dogs.yaml changes its anchor and breaks those links. If that is meant, change this
# list too. A new entry need not be added here, but then nothing protects its anchor.
PUBLISHED = """
toc by-country international-trains
austria belgium denmark finland france germany greece hungary italy netherlands norway poland portugal romania
spain sweden switzerland united-kingdom
eurostar-london eurostar-continental nightjet european-sleeper tgv-inoui-international ave-internacional
frecciarossa-paris-milan eurocity-zurich-milan db-international eurocity-amsterdam-brussels sj-euronight
snalltaget mav-international euskotren
in-numbers
""".split()                                    # in-numbers: the part added on 30.12.2026 (D-95)

SMALL = """
sources:
  a: {label: "a.example", url: "https://a.example/dogs"}
  b: {label: "b.example - night trains", url: "https://b.example/night?x=1&y=2"}
countries:
  title: "By country"
  anchor: by-country
  fields: {operator: "Operator", ticket: "Ticket", status: "Status", src: "Sources"}
  entries:
    France: {operator: "SNCF", ticket: "10 euros, see Nightjet", status: "Operator page.", checked: 2026-12-29, src: [a]}
    United Kingdom: {operator: "National Rail", ticket: "< to be checked >", status: "Not checked.", checked: 2026-12-20, src: [a, b]}
international:
  title: "International trains"
  anchor: international-trains
  fields: {operator: "Operator", ticket: "Ticket", status: "Status", src: "Sources"}
  entries:
    nightjet: {name: "Nightjet", operator: "OBB", ticket: 29, status: "Operator page, see Nightjet.", checked: 2027-01-05, src: [b]}
"""


def small() -> dict:
    """A file as small as check() accepts."""
    return yaml.safe_load(SMALL)


class Seen(HTMLParser):
    """What a browser would find in the page: tags, attributes, anchors, links, and the words."""

    def __init__(self, text: str):
        super().__init__(convert_charrefs=True)
        self.tags, self.attrs, self.ids, self.hrefs, self.words = set(), set(), [], [], []
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.add(tag)
        for k, v in attrs:
            self.attrs.add(k)
            if k == "id":
                self.ids.append(v)
            if k == "href":
                self.hrefs.append(v)

    def handle_data(self, data):
        self.words.append(data)


class TheFile(unittest.TestCase):
    data = make_dogs.load(ROOT / "data" / "dogs.yaml")

    def test_it_is_whole(self):
        self.assertEqual(make_dogs.check(self.data), [])

    def test_no_anchor_that_is_out_there_is_gone(self):
        ids = set(Seen(make_dogs.page(self.data, more=make_dogs.numbers(self.data, ROOT))).ids)      # the page as it is published
        gone = [a for a in PUBLISHED if a not in ids]
        self.assertEqual(gone, [], "links to these parts of the blog page would break (see PUBLISHED above)")

    def test_its_page_has_one_table_for_each_entry(self):
        n = sum(len(self.data[s]["entries"]) for s in make_dogs.SECTIONS)
        self.assertGreaterEqual(n, 31)
        self.assertEqual(make_dogs.page(self.data).count('<div class="dot-card">'), n)


class Check(unittest.TestCase):
    """check() says what is wrong, in words that tell how to put it right."""

    def bad(self, change, *words):
        d = small()
        change(d)
        found = make_dogs.check(d)
        self.assertEqual(len(found), 1, found)
        for w in words:
            self.assertIn(w, found[0])

    def test_the_small_file_is_fine(self):
        self.assertEqual(make_dogs.check(small()), [])

    def test_a_field_left_out(self):
        self.bad(lambda d: d["countries"]["entries"]["France"].pop("ticket"), "France", "ticket is missing", make_dogs.MARK)

    def test_a_field_spelled_wrong(self):
        def change(d):
            e = d["international"]["entries"]["nightjet"]
            e["tiket"] = e.pop("ticket")
        d = small()
        change(d)
        found = make_dogs.check(d)
        self.assertEqual(len(found), 2, found)                       # the right one is missing, the wrong one is unknown
        self.assertIn("tiket is not one of the fields", " ".join(found))

    def test_an_empty_text(self):
        self.bad(lambda d: d["countries"]["entries"]["France"].update(operator="  "), "operator", "in quotes")

    def test_a_source_that_is_not_in_the_table(self):
        self.bad(lambda d: d["countries"]["entries"]["France"].update(src=["a", "c"]), "'c' is not in sources")

    def test_an_entry_without_sources(self):
        self.bad(lambda d: d["international"]["entries"]["nightjet"].update(src=[]), "nightjet", "src must name")

    def test_a_source_nobody_uses(self):
        self.bad(lambda d: d["sources"].update(c={"label": "c.example", "url": "https://c.example/"}), "sources, c", "no entry uses it")

    def test_a_link_can_only_start_with_https(self):
        for url in ("http://a.example/dogs", "javascript:alert(1)", "//a.example/dogs", "a.example/dogs",
                    "https://a.example/dogs page", 'https://a.example/"onmouseover="x', "https://", None):
            with self.subTest(url=url):
                self.bad(lambda d: d["sources"]["a"].update(url=url), "sources, a", "https://")

    def test_checked_must_be_a_date(self):
        for value in ("29.12.2026", 20261229, None, dt.datetime(2026, 12, 29, 12, 0)):
            with self.subTest(value=value):
                self.bad(lambda d: d["countries"]["entries"]["France"].update(checked=value), "France", "checked must be a date")

    def test_words_that_yaml_reads_as_yes_and_no(self):
        # NO without quotes is false in YAML (as the country codes in places.yaml, tests/test_data.py)
        d = yaml.safe_load(SMALL.replace("    France:", "    NO:").replace('operator: "SNCF"', "operator: yes"))
        found = make_dogs.check(d)
        self.assertEqual(len(found), 1, found)                       # the entry is not read further
        self.assertIn("False is not text - write it in quotes", found[0])
        self.bad(lambda d: d["countries"]["entries"]["France"].update(operator=True), "operator is True", "in quotes")

    def test_two_entries_with_one_anchor(self):
        def twice(d):
            d["international"]["entries"]["FRANCE"] = dict(d["international"]["entries"]["nightjet"], name="France again")
        self.bad(twice, "FRANCE", "#france is already countries, France")
        for taken in ("toc", "By country"):
            with self.subTest(taken=taken):
                def change(d):
                    d["international"]["entries"][taken] = dict(d["international"]["entries"]["nightjet"])
                self.bad(change, "is already")

    def test_a_name_that_gives_no_anchor(self):
        def change(d):
            d["countries"]["entries"]["\u65e5\u672c"] = dict(d["countries"]["entries"]["France"])
        self.bad(change, "no anchor can be made")

    def test_a_file_that_is_not_there_in_parts(self):
        d = small()
        del d["international"]
        self.assertIn("international: missing", make_dogs.check(d))
        self.assertEqual(make_dogs.check(None), ["dogs.yaml: nothing to read"])


class Page(unittest.TestCase):
    def test_one_line_of_plain_ascii(self):
        # Blogger has turned line breaks in pasted HTML into <br>; ASCII survives any editor on the way there
        d = small()
        d["countries"]["entries"]["France"]["operator"] = "SNCF \u2013 Intercit\u00e9s,\nOUIGO \u20ac10"
        text = make_dogs.page(d)
        self.assertNotIn("\n", text)
        self.assertTrue(text.isascii())
        self.assertIn("SNCF &#8211; Intercit&#233;s,<br>OUIGO &#8364;10", text)
        self.assertIn("SNCF \u2013 Intercit\u00e9s,OUIGO \u20ac10", "".join(Seen(text).words))

    def test_every_link_inside_the_page_lands(self):
        seen = Seen(make_dogs.page(small()))
        self.assertEqual(len(seen.ids), len(set(seen.ids)))
        self.assertEqual(sorted(seen.ids), ["by-country", "france", "international-trains", "nightjet", "toc", "united-kingdom"])
        inside = [h[1:] for h in seen.hrefs if h.startswith("#")]
        self.assertGreaterEqual(len(inside), 9)                      # contents: 2 parts + 3 entries; a way back from each entry; a "see"
        self.assertEqual([h for h in inside if h not in seen.ids], [])

    def test_no_text_becomes_html(self):
        evil = '</td></table><script>alert(1)</script><img src=x onerror=alert(1)> R&B "5" <b>'
        d = small()
        d["countries"]["title"] = d["countries"]["fields"]["ticket"] = d["sources"]["a"]["label"] = evil
        e = d["countries"]["entries"]["France"]
        e["operator"] = e["status"] = evil
        d["international"]["entries"]["nightjet"]["name"] = evil
        self.assertEqual(make_dogs.check(d), [])                     # odd, but text is text
        text = make_dogs.page(d)
        seen = Seen(text)
        # only the page's own tags and attributes: no script, no img, no onerror
        self.assertLessEqual(seen.tags, {"style", "div", "p", "a", "strong", "ul", "li", "h2", "h3", "table", "tr", "th", "td", "span", "br"})
        self.assertLessEqual(seen.attrs, {"class", "id", "href", "scope"})
        self.assertEqual(text.count("&lt;script&gt;alert(1)&lt;/script&gt;"), 10)    # 6 places, 4 of them twice on the page
        self.assertEqual("".join(seen.words).count(evil), 10)                         # and a reader sees it as it was written

    def test_links_go_to_the_sources_and_nowhere_else(self):
        d = small()
        out = [h for h in Seen(make_dogs.page(d)).hrefs if not h.startswith("#")]
        self.assertEqual(sorted(set(out)), sorted({make_dogs.SEAT61, *(s["url"] for s in d["sources"].values())}))
        self.assertIn('href="https://b.example/night?x=1&amp;y=2"', make_dogs.page(d))

    def test_the_mark_is_shown_as_it_is_written(self):
        text = make_dogs.page(small())
        self.assertIn('<td><span class="dot-tbc">&lt; to be checked &gt;</span></td>', text)
        self.assertIn(make_dogs.MARK, "".join(Seen(text).words))

    def test_see_and_a_name_becomes_a_link_but_not_to_itself(self):
        text = make_dogs.page(small())
        self.assertIn('10 euros, see <a href="#nightjet">Nightjet</a>', text)       # in France
        self.assertIn("Operator page, see Nightjet.", text)                          # in Nightjet itself

    def test_each_entry_says_when_it_was_read_and_the_top_says_the_newest(self):
        text = make_dogs.page(small())
        for d in ("29.12.2026", "20.12.2026", "5.1.2027"):
            self.assertIn(f'<th scope="row">Status (read {d})</th>', text)
        self.assertIn("Compiled on 5.1.2027,", text)

    def test_a_whole_number_is_shown_as_it_is(self):
        self.assertIn('<th scope="row">Ticket</th><td>29</td>', make_dogs.page(small()))


class Build(unittest.TestCase):
    def test_it_writes_the_page_and_refuses_a_broken_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data").mkdir()
            (root / "data" / "dogs.yaml").write_text(SMALL, encoding="utf-8")
            out = make_dogs.build(root, quiet=True, with_numbers=False)        # this small file has no dogs_coding.txt
            self.assertEqual(out, root / "out" / "dogs-page.html")
            self.assertEqual(out.read_bytes().decode("ascii"), make_dogs.page(small()))
            broken = copy.deepcopy(small())
            broken["countries"]["entries"]["France"]["src"] = ["nobody"]
            (root / "data" / "dogs.yaml").write_text(yaml.safe_dump(broken), encoding="utf-8")
            out.unlink()
            with self.assertRaises(SystemExit) as stop:
                make_dogs.build(root, quiet=True, with_numbers=False)
            self.assertIn("'nobody' is not in sources", str(stop.exception))
            self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
