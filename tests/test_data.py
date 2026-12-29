"""The data files themselves: what a hand edit gets wrong and nothing else notices.

    python3 -m unittest tests.test_data
"""
import sys
import tempfile
import unittest
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))
import journeys  # noqa: E402
import transitous as T  # noqa: E402

FOLDERS = ("data", "data/us")


def places(folder: str) -> dict:
    return yaml.safe_load((ROOT / folder / "places.yaml").read_text(encoding="utf-8"))["places"]


class Places(unittest.TestCase):
    def test_every_country_is_a_two_letter_code(self):
        # YAML reads NO without quotes as false. Bodø, Moskenes and Kristiansand were written so on 13.12.2026:
        # their trains got the general CO2 figure, not the Nordic one, and no Norwegian reservation fee (found 29.12.2026)
        for folder in FOLDERS:
            for name, p in places(folder).items():
                c = p.get("country")
                self.assertTrue(isinstance(c, str) and len(c) == 2 and c.isalpha() and c.isupper(),
                                f"{folder}/places.yaml, {name}: country {c!r} - write it in quotes (country: \"NO\")")

    def test_every_time_zone_exists(self):
        for folder in FOLDERS:
            for name, p in places(folder).items():
                with self.subTest(place=name):
                    ZoneInfo(journeys.zone_name(p))                     # raises on a name the zone database does not have

    def test_no_name_means_two_places(self):
        # add_leg.find_place takes the first place whose name or alias matches, case and accents aside
        for folder in FOLDERS:
            owner = {}
            for name, p in places(folder).items():
                for n in [name, *(p.get("aliases") or [])]:
                    f = T.fold(str(n))
                    self.assertIn(owner.setdefault(f, name), (name,), f"{folder}: {n!r} is {owner[f]} and also {name}")

    def test_the_build_warns_about_a_country_that_is_not_text(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "places.yaml").write_text("places:\n  A: {lat: 60.0, lon: 10.0, country: NO}\n  B: {lat: 61.0, lon: 10.0, country: \"NO\"}\n"
                                              "  C: {lat: 62.0, lon: 10.0}\n  D: {lat: 63.0, lon: 10.0, country: Norway}\n")
            Path(d, "legs.yaml").write_text("legs:\n  - {from: A, to: B, dep: \"08:00\", arr: \"09:00\", service: T}\n")
            net, warnings = journeys.load(Path(d))
        self.assertIs(net.places["A"]["country"], False)                   # what YAML made of it
        self.assertEqual([w.split(":")[0] for w in warnings], ["place A", "place D"])
        self.assertIn("quotes", warnings[0])


if __name__ == "__main__":
    unittest.main()
