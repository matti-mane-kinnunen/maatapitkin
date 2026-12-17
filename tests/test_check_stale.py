import datetime as dt
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_stale as S  # noqa: E402

D = dt.date


class StaleTest(unittest.TestCase):
    data = {"defaults": {"checked": D(2023, 4, 25)}, "legs": [
        {"from": "A", "to": "B", "service": "Ferry", "mode": "ferry", "checked": D(2026, 5, 1), "source": "manual"},
        {"from": "A", "to": "B", "service": "Ferry 2", "mode": "ferry", "checked": D(2026, 4, 1), "source": "manual"},
        {"from": "A", "to": "B", "service": "IC", "mode": "train", "checked": D(2026, 12, 1), "source": "transitous"},
        {"from": "C", "to": "D", "service": "IC", "mode": "train"},
        {"from": "R", "to": "V", "service": "Metro", "mode": "local"},
    ]}

    def test_months_back(self):
        self.assertEqual(S.months_back(D(2026, 12, 17), 6), D(2026, 6, 17))
        self.assertEqual(S.months_back(D(2026, 8, 31), 6), D(2026, 2, 28))
        self.assertEqual(S.months_back(D(2027, 1, 5), 6), D(2026, 7, 5))

    def test_rows(self):
        rows = S.stale(self.data, D(2026, 6, 17))
        self.assertEqual([(r["from"], r["to"], r["n"]) for r in rows], [("C", "D", 1), ("A", "B", 2)])
        self.assertTrue(rows[0]["undated"])
        self.assertEqual(rows[1]["checked"], D(2026, 4, 1))
        self.assertEqual(rows[1]["services"], ["Ferry", "Ferry 2"])

    def test_report(self):
        self.assertEqual(S.report([], 6), "")
        txt = S.report(S.stale(self.data, D(2026, 6, 17)), 6)
        self.assertIn("| C → D | 25.4.2023 (no date of its own) | - | 1 | IC |", txt)
        self.assertNotIn("Metro", txt)


if __name__ == "__main__":
    unittest.main()
