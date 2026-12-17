"""The week the timetable lookup samples (Tue, Fri, Sat, Sun), skipping holiday weeks.

Next week by default - but a week with Christmas, New Year, Easter, May Day, Ascension or Whitsun in it
gives holiday timetables: on Fri 25.12. and Sat 26.12.2026 many trains don't run, and the lookup then
stored them as not running on Fridays and Saturdays at all (Matti, 17.12.2026). So such a week is
skipped and the next ordinary one used. Used by add_leg.py (its default --date) and the workflow.

    python3 lookup_week.py            # tue=YYYY-MM-DD and dates=... for $GITHUB_OUTPUT
"""
from __future__ import annotations

import datetime as dt


def easter(y: int) -> dt.date:
    """Western Easter Sunday (anonymous Gregorian algorithm)."""
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    return dt.date(y, month, (h + l - 7 * m + 114) % 31 + 1)


def holidays(y: int) -> set[dt.date]:
    """Days with holiday timetables in much of Europe."""
    e = easter(y)
    fixed = {dt.date(y, 1, 1), dt.date(y, 1, 6), dt.date(y, 5, 1),
             dt.date(y, 12, 24), dt.date(y, 12, 25), dt.date(y, 12, 26), dt.date(y, 12, 31)}
    moving = {e + dt.timedelta(days=k) for k in (-2, 0, 1, 39, 49, 50)}   # Good Friday, Easter, Easter Monday, Ascension, Whitsun
    return fixed | moving


def lookup_tuesday(today: dt.date | None = None) -> dt.date:
    """Tuesday of next week, or of the first later week with no holiday (Mon-Sun)."""
    today = today or dt.date.today()
    tue = today + dt.timedelta(days=7 - today.weekday() + 1)
    while True:
        week = [tue + dt.timedelta(days=k) for k in range(-1, 6)]
        if not any(d in holidays(d.year) for d in week):
            return tue
        tue += dt.timedelta(days=7)


if __name__ == "__main__":
    tue = lookup_tuesday()
    print(f"tue={tue}")
    print("dates=" + ",".join(str(tue + dt.timedelta(days=k)) for k in (0, 3, 4, 5)))
