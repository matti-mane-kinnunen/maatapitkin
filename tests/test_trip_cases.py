"""Trip cases (trip planner, IDEA-28) through Router.trip in src/router.js.

The trip is worked out only in the browser, so these cases have no Python half: each network
is loaded with the real load() and exported as the browser gets it (as tests/test_router_cases.py
does), then tests/trip_cases.mjs runs it in Node. Without Node the tests are skipped.

Run:  python3 tests/test_trip_cases.py
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
sys.path.insert(0, str(HERE))
from router_data import export  # noqa: E402
from test_router_cases import TUESDAY, network  # noqa: E402

CASES = yaml.safe_load((HERE / "trip_cases.yaml").read_text())
FIELDS = ("arrival", "departures", "stays", "stopovers", "fail", "pass_days", "costs", "best", "separate_only", "route_costs",
          "verdict", "break_even", "plus", "notes")


def answers() -> list[dict] | None:
    node = shutil.which("node")
    if not node:
        return None
    payload = [{"data": export(network(c)), "date": str(c.get("date", TUESDAY)), "start": c.get("start", "06:00"),
                "stops": c["stops"], "end": c.get("end", "A"), "leave": c.get("leave"),
                "night_trains": c.get("night_trains", True), "fares": c.get("fares"),
                "residence": c.get("residence"), "today": c.get("today"), "traveller": c.get("traveller", "adult"), "cheapest": c.get("cheapest"),
                "buy": c.get("buy")} for c in CASES]
    p = subprocess.run([node, str(HERE / "trip_cases.mjs")], input=json.dumps(payload),
                       capture_output=True, text=True, timeout=120)
    if p.returncode:
        raise RuntimeError("trip_cases.mjs failed:\n" + p.stderr)
    return json.loads(p.stdout)


class Trips(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js = answers()

    def check(self, i: int, case: dict):
        if self.js is None:
            self.skipTest("no node")
        if "cheapest_key" in case:
            self.assertEqual(self.js[i].get("cheapest"), case["cheapest_key"], f"{case['name']} (cheapest)")
        for field in FIELDS:
            if field in case:
                self.assertEqual(self.js[i].get(field), case[field], f"{case['name']} ({field})")


for _i, _case in enumerate(CASES):
    _name = "test_%02d_%s" % (_i, "".join(ch if ch.isalnum() else "_" for ch in _case["name"])[:50])
    setattr(Trips, _name, lambda self, i=_i, c=_case: self.check(i, c))

if __name__ == "__main__":
    unittest.main()
