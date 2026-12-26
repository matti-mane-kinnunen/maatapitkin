"""Distances between places - the one home of the great-circle formula (FIX-34).

It was written out in six files (co2.py, transitous.py, db_stations.py, fetch_wiki.py,
reverse_lines.py, fares_from_greenpeace.py); they all use this now.
"""
from __future__ import annotations

import math

EARTH_KM = 6371


def km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Straight-line (great-circle) distance in km between two points given in degrees."""
    la1, lo1, la2, lo2 = map(math.radians, (lat1, lon1, lat2, lon2))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return EARTH_KM * 2 * math.asin(math.sqrt(h))


def km_places(a: dict, b: dict) -> float:
    """The same between two places (anything with "lat" and "lon", as in places.yaml)."""
    return km(a["lat"], a["lon"], b["lat"], b["lon"])
