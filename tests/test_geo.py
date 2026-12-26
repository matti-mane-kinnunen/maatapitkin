#!/usr/bin/env python3
"""src/geo.py: the one distance formula (FIX-34)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import geo  # noqa: E402

HELSINKI = {"lat": 60.1719, "lon": 24.9414}
TALLINN = {"lat": 59.4400, "lon": 24.7372}
LISBON = {"lat": 38.7139, "lon": -9.1222}


class Km(unittest.TestCase):
    def test_known_distances(self):
        self.assertAlmostEqual(geo.km_places(HELSINKI, TALLINN), 82, delta=1)
        self.assertAlmostEqual(geo.km_places(HELSINKI, LISBON), 3362, delta=10)

    def test_a_degree_of_latitude(self):
        self.assertAlmostEqual(geo.km(0, 0, 1, 0), 111.19, places=2)

    def test_same_point_and_both_ways(self):
        self.assertEqual(geo.km_places(HELSINKI, HELSINKI), 0)
        self.assertEqual(geo.km_places(HELSINKI, LISBON), geo.km_places(LISBON, HELSINKI))

    def test_places_and_numbers_agree(self):
        self.assertEqual(geo.km_places(HELSINKI, TALLINN), geo.km(60.1719, 24.9414, 59.4400, 24.7372))


if __name__ == "__main__":
    unittest.main()
