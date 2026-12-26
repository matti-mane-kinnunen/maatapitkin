#!/usr/bin/env python3
"""lookup_week.py: which week the timetable lookup samples - next week, but never a holiday week."""
from __future__ import annotations

import datetime as dt
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import lookup_week as W  # noqa: E402

D = dt.date


class Easter(unittest.TestCase):
    def test_known_years(self):
        for y, m, d in ((2024, 3, 31), (2025, 4, 20), (2026, 4, 5), (2027, 3, 28), (2028, 4, 16), (2038, 4, 25)):
            self.assertEqual(W.easter(y), D(y, m, d))

    def test_always_a_sunday_in_spring(self):
        for y in range(2020, 2060):
            e = W.easter(y)
            self.assertEqual(e.weekday(), 6, y)
            self.assertTrue(D(y, 3, 22) <= e <= D(y, 4, 25), e)


class Holidays(unittest.TestCase):
    def test_2027(self):
        h = W.holidays(2027)
        for day in (D(2027, 1, 1), D(2027, 1, 6), D(2027, 5, 1), D(2027, 12, 24), D(2027, 12, 25), D(2027, 12, 26), D(2027, 12, 31),
                    D(2027, 3, 26),                     # Good Friday
                    D(2027, 3, 28), D(2027, 3, 29),     # Easter Sunday and Monday
                    D(2027, 5, 6),                      # Ascension Day
                    D(2027, 5, 16), D(2027, 5, 17)):    # Whit Sunday and Monday
            self.assertIn(day, h)
        self.assertNotIn(D(2027, 2, 9), h)
        self.assertEqual(len(h), 13)


class LookupTuesday(unittest.TestCase):
    def test_an_ordinary_week_is_next_week(self):
        for today in (D(2026, 11, 2), D(2026, 11, 5), D(2026, 11, 8)):      # Monday, Thursday, Sunday of one week
            self.assertEqual(W.lookup_tuesday(today), D(2026, 11, 10), today)

    def test_christmas_new_year_and_epiphany_are_skipped(self):
        # 17.12.2026: the weeks of 21.12. (Christmas), 28.12. (New Year) and 4.1. (Epiphany) all have a holiday
        self.assertEqual(W.lookup_tuesday(D(2026, 12, 17)), D(2027, 1, 12))
        self.assertEqual(W.lookup_tuesday(D(2026, 12, 26)), D(2027, 1, 12))

    def test_easter_is_skipped(self):
        # Good Friday 26.3.2027 and Easter Monday 29.3. spoil two weeks in a row
        self.assertEqual(W.lookup_tuesday(D(2027, 3, 18)), D(2027, 4, 6))

    def test_may_day_ascension_and_whitsun(self):
        # four weeks in a row in 2027: 1.5. (Saturday), Ascension Day 6.5., Whit Sunday 16.5., Whit Monday 17.5.
        self.assertEqual(W.lookup_tuesday(D(2027, 4, 22)), D(2027, 5, 25))
        self.assertEqual(W.lookup_tuesday(D(2027, 5, 12)), D(2027, 5, 25))
        self.assertEqual(W.lookup_tuesday(D(2027, 4, 15)), D(2027, 4, 20))   # the week before them is ordinary

    def test_every_day_of_three_years(self):
        day = D(2026, 1, 1)
        while day < D(2029, 1, 1):
            tue = W.lookup_tuesday(day)
            week = [tue + dt.timedelta(days=k) for k in range(-1, 6)]
            self.assertEqual(tue.weekday(), 1, day)                           # a Tuesday
            self.assertGreater(week[0], day, day)                             # in a week after this one
            self.assertLessEqual((tue - day).days, 8 + 4 * 7, day)            # at most four weeks skipped (spring 2027)
            self.assertFalse(any(d in W.holidays(d.year) for d in week), day)
            day += dt.timedelta(days=1)

    def test_today_is_the_default(self):
        self.assertEqual(W.lookup_tuesday(), W.lookup_tuesday(dt.date.today()))


if __name__ == "__main__":
    unittest.main()
