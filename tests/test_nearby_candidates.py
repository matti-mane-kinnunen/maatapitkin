"""nearby_candidates.py without the network: parsing Wikidata answers, kinds, marks and the Markdown."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import nearby_candidates as nc  # noqa: E402


def b(**kw):
    return {k: {"value": v} for k, v in kw.items()}


E = "http://www.wikidata.org/entity/"


class TestNearbyCandidates(unittest.TestCase):
    def test_around_dedupes_and_reads_numbers(self):
        rows = [b(item=E + "Q1", itemLabel="Melk Abbey", links="45", dist="72.31", wv="https://en.wikivoyage.org/wiki/Melk"),
                b(item=E + "Q1", itemLabel="Melk Abbey", links="45", dist="72.31", wv="https://en.wikivoyage.org/wiki/Melk2"),
                b(item=E + "Q2", itemLabel="Q2", links="30", dist="20")]
        out = nc.parse_around(rows)
        self.assertEqual([c["qid"] for c in out], ["Q1", "Q2"])
        self.assertEqual(out[0]["km"], 72.3)
        self.assertEqual(out[0]["links"], 45)

    def test_kinds_order_and_population(self):
        rows = [b(item=E + "Q1", kind="nature", pop="1200"), b(item=E + "Q1", kind="town", pop="5300"),
                b(item=E + "Q2", kind="region"), b(item=E + "Q3")]
        k = nc.parse_kinds(rows)
        self.assertEqual(k["Q1"], {"kind": "town", "pop": 5300})    # a town on an island is a town
        self.assertEqual(k["Q2"]["kind"], "region")
        self.assertEqual(k["Q3"]["kind"], "sight")

    def test_marks(self):
        places = {"Salzburg": {"aliases": ["Salzbourg"]}, "Vienna": {"wd": "Q1741"}}
        nearby = {"Prague": [{"name": "Kutná Hora", "aliases": ["Kutna Hora"]}]}
        on_map, listed, ids = nc.known_names(places, nearby, {"Bratislava": {"wd": "Q1780"}})
        m = lambda label, q="Q9": nc.mark({"label": label, "qid": q}, on_map, listed, ids)
        self.assertEqual(m("Salzbourg"), "on the map (Salzburg)")
        self.assertEqual(m("anything", "Q1780"), "on the map (Bratislava)")
        self.assertEqual(m("Kutna Hora"), "in nearby.yaml under Prague")
        self.assertEqual(m("Wachau"), "")

    def test_markdown_is_plain_text(self):
        args = SimpleNamespace(radius=200, min_sitelinks=20, wikivoyage="en", min_km=15, top=2)
        res = [{"place": "Vienna", "candidates": [
            {"qid": "Q1", "label": "Evil | <b>x</b>", "kind": "sight", "km": 70, "links": 40, "pop": None,
             "already": "", "wikivoyage": "https://en.wikivoyage.org/wiki/X"},
            {"qid": "Q2", "label": "Lower Austria", "kind": "region", "km": 40, "links": 90, "pop": 1700000,
             "already": "", "wikivoyage": ""}]},
            {"place": "Rabat", "error": "HTTP 503", "candidates": []}]
        md = nc.markdown(res, args)
        self.assertNotIn("<b>", md)
        self.assertIn("| 1 | Evil", md)
        self.assertIn("Regions: Lower Austria (40 km)", md)
        self.assertIn("Query failed: HTTP 503", md)

    def test_queries_mention_the_inputs(self):
        q = nc.around_query(48.2, 16.37, 150, 25, "en", 95)
        self.assertIn("Point(16.37 48.2)", q)            # WKT: longitude first
        self.assertIn('wikibase:radius "150"', q)
        self.assertIn(">= 25", q)
        self.assertIn("LIMIT 95", q)
        self.assertIn("VALUES ?item { wd:Q1 wd:Q2 }", nc.kinds_query(["Q1", "Q2"]))


if __name__ == "__main__":
    unittest.main()
