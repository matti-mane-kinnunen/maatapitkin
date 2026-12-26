#!/usr/bin/env python3
"""src/co2.py: the rough CO2 figure of a journey and of the direct flight (IDEA-07, D-41, D-51)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from co2 import CO2  # noqa: E402
from geo import km_places  # noqa: E402

PLACES = {"Helsinki": {"lat": 60.17, "lon": 24.94, "country": "FI"}, "Turku": {"lat": 60.45, "lon": 22.27, "country": "FI"},
          "Stockholm": {"lat": 59.33, "lon": 18.06, "country": "SE"}, "Hamburg": {"lat": 53.55, "lon": 10.0, "country": "DE"},
          "Paris": {"lat": 48.86, "lon": 2.35, "country": "FR"}, "London": {"lat": 51.51, "lon": -0.13, "country": "GB"},
          "Kyiv": {"lat": 50.45, "lon": 30.52, "country": "UA", "no_flights": True}}
CFG = {"factors": {"rail": 0.019, "rail_nordic": 0.004, "coach": 0.030, "ferry": 0.186, "flight": 0.117},
       "nordic_countries": ["FI", "SE", "NO"], "route_factor": 1.2, "flight_uplift": 1.0}


def leg(frm, to, mode="train", service="IC 1"):
    return SimpleNamespace(frm=frm, to=to, mode=mode, service=service)


class Factor(unittest.TestCase):
    c = CO2(CFG, PLACES)

    def test_by_mode(self):
        self.assertEqual(self.c.factor(leg("Hamburg", "Paris")), 0.019)
        self.assertEqual(self.c.factor(leg("Hamburg", "Paris", "bus")), 0.030)
        self.assertEqual(self.c.factor(leg("Helsinki", "Stockholm", "ferry")), 0.186)

    def test_nordic_trains_only_between_two_nordic_places(self):
        self.assertEqual(self.c.factor(leg("Helsinki", "Turku")), 0.004)
        self.assertEqual(self.c.factor(leg("Stockholm", "Hamburg")), 0.019)
        self.assertEqual(self.c.factor(leg("Helsinki", "Turku", "bus")), 0.030)        # a bus is a bus, also in the north

    def test_nordic_countries_have_a_default(self):
        c = CO2({"factors": CFG["factors"]}, PLACES)
        self.assertEqual(c.factor(leg("Helsinki", "Stockholm")), 0.004)

    def test_eurostar_only_when_the_source_has_a_figure(self):
        self.assertEqual(self.c.factor(leg("Paris", "London", service="EST 9010")), 0.019)
        c = CO2({"factors": {**CFG["factors"], "international_rail": 0.004}}, PLACES)
        self.assertEqual(c.factor(leg("Paris", "London", service="EST 9010")), 0.004)
        self.assertEqual(c.factor(leg("Paris", "London", service="Eurostar 9010")), 0.004)
        self.assertEqual(c.factor(leg("Paris", "Hamburg", service="ICE 71")), 0.019)

    def test_diesel_unless_both_ends_are_on_electric_lines(self):                      # the US maps, D-67
        c = CO2({"factors": {"rail": 0.02, "rail_diesel": 0.09, "coach": 0.03, "ferry": 0.2, "flight": 0.1},
                 "electric_places": ["Paris", "London"]}, PLACES)
        self.assertEqual(c.factor(leg("Paris", "London")), 0.02)
        self.assertEqual(c.factor(leg("Paris", "Hamburg")), 0.09)


class Kilograms(unittest.TestCase):
    c = CO2(CFG, PLACES)

    def test_a_leg_is_factor_times_distance_times_route_factor(self):
        km = km_places(PLACES["Hamburg"], PLACES["Paris"])
        self.assertAlmostEqual(self.c.leg_kg(leg("Hamburg", "Paris")), 0.019 * km * 1.2)

    def test_route_factor_and_flight_uplift_have_defaults(self):
        c = CO2({"factors": CFG["factors"]}, PLACES)
        km = km_places(PLACES["Hamburg"], PLACES["Paris"])
        self.assertAlmostEqual(c.leg_kg(leg("Hamburg", "Paris")), 0.019 * km * 1.2)
        self.assertAlmostEqual(c.flight_kg("Hamburg", "Paris"), km * 1.08 * 0.117)

    def test_the_flight_is_the_straight_line(self):
        self.assertAlmostEqual(self.c.flight_kg("Hamburg", "Paris"), km_places(PLACES["Hamburg"], PLACES["Paris"]) * 0.117)

    def test_an_unknown_place_counts_nothing(self):
        self.assertEqual(self.c.leg_kg(leg("Hamburg", "Nowhere")), 0.0)
        self.assertEqual(self.c.flight_kg("Nowhere", "Paris"), 0.0)


class Journey(unittest.TestCase):
    c = CO2(CFG, PLACES)

    def test_sum_of_the_legs_rounded_and_the_flight(self):
        legs = [leg("Helsinki", "Turku"), leg("Turku", "Stockholm", "ferry"), leg("Stockholm", "Hamburg")]
        r = self.c.journey(legs, "Helsinki", "Hamburg")
        self.assertEqual(r["co2"], round(sum(self.c.leg_kg(l) for l in legs)))
        self.assertEqual(r["co2_flight"], round(self.c.flight_kg("Helsinki", "Hamburg")))
        self.assertIsInstance(r["co2"], int)

    def test_the_ferry_weighs_most(self):
        # README, "What it means": Helsinki - Stockholm by ferry shows more than flying
        r = self.c.journey([leg("Helsinki", "Stockholm", "ferry")], "Helsinki", "Stockholm")
        self.assertGreater(r["co2"], r["co2_flight"])

    def test_a_long_train_journey_is_far_below_the_flight(self):
        r = self.c.journey([leg("Hamburg", "Paris")], "Hamburg", "Paris")
        self.assertLess(r["co2"], r["co2_flight"] * 0.25)

    def test_no_comparison_where_nothing_flies(self):
        for a, b in (("Hamburg", "Kyiv"), ("Kyiv", "Hamburg")):
            r = self.c.journey([leg(a, b)], a, b)
            self.assertIn("co2", r)
            self.assertNotIn("co2_flight", r)

    def test_switched_off_without_all_four_factors(self):
        self.assertIsNone(CO2(None, PLACES).journey([leg("Hamburg", "Paris")], "Hamburg", "Paris"))
        self.assertIsNone(CO2({"factors": {"rail": 0.02, "coach": 0.03, "ferry": 0.2}}, PLACES).journey([], "Hamburg", "Paris"))
        self.assertTrue(CO2(CFG, PLACES).on)


class OurSettings(unittest.TestCase):
    """places.yaml as it is: the figures are switched on, and 'NO' is Norway (unquoted, YAML reads it as false)."""

    def test_settings(self):
        for network in ("data", "data/us"):
            cfg = (yaml.safe_load((ROOT / network / "places.yaml").read_text(encoding="utf-8")).get("settings") or {}).get("co2")
            if cfg is None:
                continue
            with self.subTest(network):
                self.assertTrue(CO2(cfg, {}).on)
                for c in cfg.get("nordic_countries") or []:
                    self.assertIsInstance(c, str)
                self.assertTrue(all(isinstance(v, (int, float)) and 0 < v < 1 for v in cfg["factors"].values()))


if __name__ == "__main__":
    unittest.main()
