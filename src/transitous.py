"""Shared helpers for talking to Transitous (https://transitous.org, MOTIS API).

Used by check_timetables.py and add_leg.py. Transitous is volunteer-run: keep the
request rate low and identify yourself with the User-Agent below.
"""
from __future__ import annotations

import datetime as dt
import http.client
import json
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

from geo import km_places
from journeys import zone_name

API = "https://api.transitous.org"
UA = "maatapitkin/0.3 (https://github.com/matti-mane-kinnunen/maatapitkin)"
# City transport at either end of an answer (metro to the station etc.) is trimmed off.
URBAN = {"WALK", "BIKE", "CAR", "SUBWAY", "METRO", "TRAM", "SUBURBAN", "BUS", "CABLE_CAR",
         "FUNICULAR", "AERIAL_LIFT", "ODM", "FLEX", "RENTAL"}
NO_GO = {"AIRPLANE", "AIR", "FLIGHT"}


AGAIN = (429, 500, 502, 503, 504)         # a busy or briefly broken server: worth asking once more


def tz_of(place: dict) -> ZoneInfo:
    """The place's time zone, by the build's own rule (journeys.zone_name). This file had a table of
    its own until 29.12.2026, and it had fallen behind: no Morocco, so Central European Time there."""
    return ZoneInfo(zone_name(place))


def get(path: str, params: dict, tries: int = 3) -> dict:
    """One GET, as JSON. A busy or briefly broken server (429, 500, 502-504, a timeout, a dropped
    connection) is asked again - `tries` times in all, after the wait it names (Retry-After) or 5 s,
    then 10 s. Any other answer is an error at once: 404 means "not this API version" to plan()."""
    url = f"{API}{path}?{urllib.parse.urlencode(params)}"
    for attempt in range(tries):
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code not in AGAIN or attempt == tries - 1:
                raise
            named = str((e.headers or {}).get("Retry-After") or "")
            wait = int(named) if named.isdigit() else 5 * (attempt + 1)
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException):
            if attempt == tries - 1:
                raise
            wait = 5 * (attempt + 1)
        time.sleep(min(wait, 60))


_plan_path = None


def plan(params: dict) -> dict:
    """Call the MOTIS plan endpoint, discovering which API version the server speaks."""
    global _plan_path
    candidates = [_plan_path] if _plan_path else [f"/api/v{v}/plan" for v in (5, 4, 3, 2, 1)]
    last = None
    for path in candidates:
        try:
            res = get(path, params)
            _plan_path = path
            return res
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (404, 410):
                continue
            raise
    raise last


def clock(t: dt.datetime) -> str:
    """A time as the timetable shows it: '07:05'."""
    return f"{t:%H:%M}"


def parse_t(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def label(l: dict) -> str:
    parts = []
    for k in ("displayName", "routeShortName", "tripShortName"):
        v = str(l.get(k) or "").strip()
        if v and v not in parts and not any(v in p for p in parts):
            parts.append(v)
    return " ".join(parts) or l.get("mode", "?")


def numbers(text: str) -> set[str]:
    """Train numbers in a service name: digit groups of 2+ digits, leading zeros dropped.
    'EN 000345' -> {'345'}, 'ICE 228 + RE1' -> {'228'}, '20N 060471' -> {'20', '60471'}, 'EC87' -> {'87'}."""
    return {d.lstrip("0") for d in re.findall(r"\d+", str(text)) if len(d.lstrip("0")) >= 2}


def same_number(a: str, b: str) -> bool:
    """Equal numbers match. Night trains get operator prefixes (NJ471 = 40471 = 060471),
    so a 3+ digit number may also match the end of a 5+ digit one - but 577 is not 1577."""
    if a == b:
        return True
    short, long_ = sorted((a, b), key=len)
    return len(short) >= 3 and len(long_) >= 5 and long_.endswith(short)


def core(legs: list[dict]) -> list[dict]:
    """Drop walking and city transport at both ends of the answer."""
    legs = [l for l in legs if l.get("mode") != "WALK"]
    while legs and legs[0].get("mode") in URBAN and len(legs) > 1:
        legs = legs[1:]
    while legs and legs[-1].get("mode") in URBAN and len(legs) > 1:
        legs = legs[:-1]
    return legs


def near_km(pa: dict, pb: dict) -> float:
    """How close to A and B a train must start and end: 40 % of the A-B distance, 8-25 km
    (Istanbul Halkalı is 22 km out; Malmö -> Copenhagen is only 28 km in all)."""
    return min(25.0, max(8.0, 0.4 * km_places(pa, pb)))


def stop_km(stop: dict, place: dict) -> float | None:
    """Distance from a leg's stop to a place, or None if the answer has no coordinates."""
    if not stop or stop.get("lat") is None or stop.get("lon") is None:
        return None
    return km_places(stop, place)


def reaches(legs: list[dict], pa: dict, pb: dict, km: float | None = None) -> bool:
    """Do these legs really run from A to B? Trimming city transport (core) can leave e.g.
    an AVE Madrid -> Málaga from an answer that ends with a bus to Algeciras (D-33)."""
    if not legs:
        return False
    km = km if km is not None else near_km(pa, pb)
    d_a, d_b = stop_km(legs[0].get("from"), pa), stop_km(legs[-1].get("to"), pb)
    return (d_a is None or d_a <= km) and (d_b is None or d_b <= km)


def clock_diff(found: dt.datetime, stored_min: int) -> int:
    d = (found.hour * 60 + found.minute - stored_min) % 1440
    return d - 1440 if d > 720 else d




def geocode(text: str) -> list[dict]:
    """Stations and places matching `text`, best first."""
    last = None
    for v in (5, 4, 3, 2, 1):
        try:
            res = get(f"/api/v{v}/geocode", {"text": text})
            return res if isinstance(res, list) else res.get("matches", res.get("results", []))
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (404, 410):
                continue
            raise
    raise last


# Letters that Unicode does not take apart into a letter and an accent, as it does ö: read as the
# trip page's sentence reader reads them (TR in src/trip_parse.js; casefold already makes ß ss)
PLAIN = str.maketrans({"ø": "o", "æ": "ae", "ł": "l", "đ": "d", "ı": "i", "œ": "oe", "þ": "th", "ð": "d"})


def fold(s: str) -> str:
    """Compare names without case or accents: 'Malmö' == 'malmo', 'Bodø' == 'bodo', 'Łódź' == 'lodz'."""
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    return s.casefold().translate(PLAIN).strip()


def day_itineraries(params: dict, day_start: dt.datetime, day_end: dt.datetime,
                    pause: float = 1.0, max_requests: int = 30, stop=None):
    """Yield itineraries departing between day_start and day_end, page by page.

    Uses the API's nextPageCursor when given, otherwise steps the search time forward.
    `stop(itinerary)` may return True to end the search early.

    The search never goes back: `latest` is the latest start any answer has shown - the whole
    itinerary's, walk included, as that is the order the server pages in. When a page (cursor)
    brings nothing to use, or the same page comes again, the search goes on by time from there -
    until 29.12.2026 it went back to two hours after the time the paging began, and read the same
    pages again until the requests ran out."""
    seen, t, cursor = set(), day_start, None
    latest, used = day_start, set()
    for _ in range(max_requests):
        q = dict(params)
        paged = bool(cursor)
        if paged:
            q["pageCursor"] = cursor
            used.add(cursor)
        else:
            q["time"] = t.isoformat()
        res = plan(q)
        its = res.get("itineraries", [])
        newest, fresh, before = None, False, latest
        for it in its:
            legs = it.get("legs", [])
            began = it.get("startTime") or next((l["startTime"] for l in legs if l.get("startTime")), None)
            if began:
                latest = max(latest, parse_t(began))
            if any(l.get("mode") in NO_GO for l in legs):
                continue
            c = core(legs)
            if not c:
                continue
            start = parse_t(c[0]["startTime"])
            key = (start, tuple(label(x) for x in c))
            newest = start if newest is None or start > newest else newest
            if key in seen or start > day_end:
                continue
            seen.add(key)
            fresh = True
            yield it
            if stop and stop(it):
                return
        if latest >= day_end:                  # the answers have reached the end of the day
            return                             # (by the whole itinerary's start: a train after midnight whose
                                               # walk began at 23:40 does not end the day for the 23:50 on the next page)
        if newest is None:                     # nothing to use in this answer
            # after a search by time: look later in the day; after a page: go on right after the latest start seen
            t = max(t, latest) + dt.timedelta(minutes=1) if paged else t + dt.timedelta(hours=2)
            cursor = None
            if t > day_end:
                return
            time.sleep(pause)
            continue
        cursor = res.get("nextPageCursor")
        if cursor and (cursor in used or (paged and not fresh and latest <= before)):
            cursor = None                      # the same page again: leave the paging, go on by time
            t = max(t, latest) + dt.timedelta(minutes=1)
        elif not cursor:
            if newest <= t:
                newest = t + dt.timedelta(minutes=30)
            t = newest + dt.timedelta(minutes=1)
        time.sleep(pause)
