"""src/transitous.py without the network: time zones, names, train numbers, trimming an answer to
its train, paging through a day and asking again after a server error.

    python3 -m unittest tests.test_transitous

The paging tests play a Transitous server from a script: what it answers to a search by time, and to
each page cursor. The answers are shaped as the MOTIS API gives them (an itinerary has its own
startTime, the start of its first leg - a walk included - and its legs).
"""
import datetime as dt
import email.message
import io
import re
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import journeys  # noqa: E402
import transitous as T  # noqa: E402

CET = dt.timezone(dt.timedelta(hours=1))
DAY = dt.datetime(2027, 1, 12, 0, 0, tzinfo=CET)
END = DAY.replace(hour=23, minute=59)


def at(hhmm: str, day: int = 0) -> dt.datetime:
    h, m = map(int, hhmm.split(":"))
    return DAY + dt.timedelta(days=day, hours=h, minutes=m)


class Zones(unittest.TestCase):
    def test_morocco_and_the_rest_by_the_builds_table(self):
        self.assertEqual(str(T.tz_of({"country": "MA"})), "Africa/Casablanca")      # was Central European Time here
        self.assertEqual(str(T.tz_of({"country": "ma"})), "Africa/Casablanca")
        self.assertEqual(str(T.tz_of({"country": "FI"})), "Europe/Helsinki")
        self.assertEqual(str(T.tz_of({"country": "PL"})), "Europe/Berlin")          # the same clock as Europe/Warsaw
        self.assertEqual(str(T.tz_of({"country": "ES", "tz": "Atlantic/Canary"})), "Atlantic/Canary")   # a place's own
        self.assertEqual(str(T.tz_of({})), "Europe/Berlin")
        self.assertFalse(hasattr(T, "TZ"), "transitous.py has a time-zone table of its own again")

    def test_every_place_in_the_data_gets_the_builds_zone(self):
        for folder in ("data", "data/us"):
            places = yaml.safe_load((ROOT / folder / "places.yaml").read_text(encoding="utf-8"))["places"]
            for name, p in places.items():
                with self.subTest(place=name):
                    self.assertEqual(str(T.tz_of(p)), journeys.zone_name(p))
                    for day in (dt.date(2027, 1, 12), dt.date(2027, 7, 13)):       # winter and summer
                        local = dt.datetime.combine(day, dt.time(12, 0), T.tz_of(p))
                        self.assertEqual(local.utcoffset().total_seconds() // 60, journeys.utc_offset(p, day, 720))


class Fold(unittest.TestCase):
    def test_case_and_accents(self):
        for a, b in [("Malmö", "malmo"), ("Gdańsk", "gdansk"), ("İstanbul", "istanbul"), ("Straße", "strasse"),
                     ("  Iași ", "iasi"), ("Tórshavn", "torshavn")]:
            self.assertEqual(T.fold(a), b)

    def test_letters_unicode_does_not_take_apart(self):
        for a, b in [("Bodø", "bodo"), ("København", "kobenhavn"), ("Łódź", "lodz"), ("Wrocław", "wroclaw"),
                     ("Toruń Główny", "torun glowny"), ("Halkalı", "halkali"), ("Æbeltoft", "aebeltoft"),
                     ("Seyðisfjörður", "seydisfjordur"), ("Þórshöfn", "thorshofn"), ("Đakovo", "dakovo"), ("ØRESUNDSTÅG", "oresundstag")]:
            self.assertEqual(T.fold(a), b)
        self.assertEqual(T.fold("Bodø"), T.fold("Bodo"))
        self.assertNotEqual(T.fold("Bodø"), T.fold("Bode"))

    def test_the_same_letters_as_the_trip_pages_sentence_reader(self):
        js = (ROOT / "src" / "trip_parse.js").read_text(encoding="utf-8")
        table = re.search(r"const TR = \{([^}]*)\}", js).group(1)
        pairs = re.findall(r'"(.)":\s*"(\w+)"', table)
        self.assertGreaterEqual(len(pairs), 9)
        for letter, plain in pairs:
            self.assertEqual(T.fold(letter), plain, f"{letter!r}: trip_parse.js reads it as {plain!r}")
            self.assertEqual(T.fold(letter.upper()), plain)


class Numbers(unittest.TestCase):
    def test_numbers_in_a_service_name(self):
        self.assertEqual(T.numbers("EN 000345"), {"345"})
        self.assertEqual(T.numbers("ICE 228 + RE1"), {"228"})
        self.assertEqual(T.numbers("20N 060471"), {"20", "60471"})
        self.assertEqual(T.numbers("EC87"), {"87"})
        self.assertEqual(T.numbers("IC"), set())

    def test_same_number(self):
        self.assertTrue(T.same_number("471", "471"))
        self.assertTrue(T.same_number("471", "40471"))       # a night train with the operator's prefix
        self.assertTrue(T.same_number("60471", "471"))
        self.assertFalse(T.same_number("577", "1577"))       # four digits are a number of their own
        self.assertFalse(T.same_number("71", "40471"))       # two digits are too few to go by

    def test_label_and_clock(self):
        self.assertEqual(T.label({"displayName": "ICE 71", "routeShortName": "ICE", "tripShortName": "71"}), "ICE 71")
        self.assertEqual(T.label({"routeShortName": "RE 5", "tripShortName": "4711"}), "RE 5 4711")
        self.assertEqual(T.label({"mode": "RAIL"}), "RAIL")
        self.assertEqual(T.clock(T.parse_t("2027-01-12T07:05:00Z")), "07:05")
        self.assertEqual(T.clock_diff(at("07:10"), 7 * 60), 10)
        self.assertEqual(T.clock_diff(at("23:55"), 5), -10)   # 23:55 against a stored 00:05: ten minutes before, not 23:50 after


A, X, B = {"lat": 50.0, "lon": 8.0}, {"lat": 50.5, "lon": 8.0}, {"lat": 51.0, "lon": 8.0}     # 56 km apart each


def leg(mode, frm=None, to=None, name="x", start="08:00", end="09:00", day=0):
    return {"mode": mode, "from": frm, "to": to, "routeShortName": name, "startTime": at(start, day).isoformat(), "endTime": at(end, day).isoformat()}


class Trim(unittest.TestCase):
    def test_core_drops_walking_and_city_transport_at_both_ends(self):
        legs = [leg("WALK"), leg("SUBWAY"), leg("RAIL", name="IC 1"), leg("WALK"), leg("TRAM")]
        self.assertEqual([l["routeShortName"] for l in T.core(legs)], ["IC 1"])
        self.assertEqual([l["mode"] for l in T.core([leg("WALK"), leg("BUS"), leg("WALK")])], ["BUS"])   # a lone bus stays
        self.assertEqual([l["mode"] for l in T.core([leg("COACH"), leg("RAIL")])], ["COACH", "RAIL"])    # a long-distance bus is no city transport
        self.assertEqual(T.core([leg("WALK")]), [])

    def test_near_km(self):
        self.assertEqual(T.near_km(A, {"lat": 50.05, "lon": 8.0}), 8.0)           # at least 8 km
        self.assertEqual(T.near_km(A, {"lat": 58.0, "lon": 8.0}), 25.0)           # at most 25 km
        self.assertAlmostEqual(T.near_km(A, X), 0.4 * 55.6, delta=0.2)

    def test_a_trimmed_answer_must_still_run_from_a_to_b(self):
        # Gemini's review, 29.12.2026: two buses, the first one trimmed as city transport. What is left counts as
        # direct only if it still starts near A - the distance check after the trimming (D-33) is the guard.
        far = [leg("BUS", A, X, "1"), leg("BUS", X, B, "2")]
        left = T.core(far)
        self.assertEqual([l["routeShortName"] for l in left], ["2"])
        self.assertFalse(T.reaches(left, A, B))                                   # it starts 56 km from A: not a direct bus
        near_a = {"lat": 50.05, "lon": 8.0}                                       # 5.6 km from A: the bus station across town
        local = T.core([leg("BUS", A, near_a, "city"), leg("BUS", near_a, B, "2")])
        self.assertTrue(T.reaches(local, A, B))
        ave = T.core([leg("RAIL", A, X, "AVE"), leg("BUS", X, B, "bus")])         # a train and a bus on to B (Málaga - Algeciras)
        self.assertEqual([l["routeShortName"] for l in ave], ["AVE"])
        self.assertFalse(T.reaches(ave, A, B))
        self.assertTrue(T.reaches([leg("RAIL", None, None)], A, B))               # an answer without coordinates is not held against it
        self.assertFalse(T.reaches([], A, B))


def train(start, name=None, walk=0, day=0, mode="RAIL"):
    """An itinerary: a train at `start`, after `walk` minutes on foot."""
    t = at(start, day)
    legs = ([{"mode": "WALK", "startTime": (t - dt.timedelta(minutes=walk)).isoformat(), "endTime": t.isoformat()}] if walk else []) + \
           [{"mode": mode, "startTime": t.isoformat(), "endTime": (t + dt.timedelta(hours=1)).isoformat(), "routeShortName": name or start}]
    return {"startTime": legs[0]["startTime"], "legs": legs}


class Server:
    """Answers from a script: `by_time` in order to the searches by time, `pages[cursor]` to a page."""

    def __init__(self, by_time: list, pages: dict | None = None):
        self.by_time, self.pages, self.asked = list(by_time), pages or {}, []

    def plan(self, q: dict) -> dict:
        if "pageCursor" in q:
            self.asked.append(q["pageCursor"])
            its, cursor = self.pages[q["pageCursor"]]
        else:
            self.asked.append(dt.datetime.fromisoformat(q["time"]).strftime("%H:%M"))
            its, cursor = self.by_time.pop(0) if self.by_time else ([], None)
        return {"itineraries": its, "nextPageCursor": cursor}


class Paging(unittest.TestCase):
    def run_day(self, server, **kw):
        with mock.patch.object(T, "plan", server.plan), mock.patch.object(T.time, "sleep") as sleep:
            got = [T.core(it["legs"])[0]["routeShortName"] for it in T.day_itineraries({"fromPlace": "a"}, DAY, END, **kw)]
        self.sleeps = sleep.call_count
        return got

    def test_page_after_page_by_cursor(self):
        s = Server([([train("06:00"), train("07:00")], "c1")],
                   {"c1": ([train("08:00"), train("09:00")], "c2"), "c2": ([train("22:00"), train("05:00", day=1)], "c3")})
        self.assertEqual(self.run_day(s), ["06:00", "07:00", "08:00", "09:00", "22:00"])
        self.assertEqual(s.asked, ["00:00", "c1", "c2"])                           # the next day's train ends the search

    def test_a_page_with_nothing_does_not_start_the_day_over(self):
        # paging since 00:00; then a page with nothing. Before: back to 02:00 and the same pages again
        s = Server([([train("08:00"), train("09:00")], "c1"), ([train("18:00")], "c3")],
                   {"c1": ([train("10:00"), train("11:30")], "c2"), "c2": ([], "c2b"), "c3": ([train("06:00", day=1)], "c4")})
        self.assertEqual(self.run_day(s), ["08:00", "09:00", "10:00", "11:30", "18:00"])
        self.assertEqual(s.asked, ["00:00", "c1", "c2", "11:31", "c3"])            # on by time, right after the latest train seen

    def test_going_on_by_time_starts_after_the_latest_start_walk_included(self):
        # the 12:22 train's walk begins at 11:42: the server lists it before the 12:02 train, which is on a later page.
        # Going on from 12:23 (the train) would lose the 12:02; from 11:43 (the start of the walk) it is found
        s = Server([([train("11:18", walk=40), train("11:35"), train("12:22", walk=40)], "c1"), ([train("12:02"), train("05:00", day=1)], None)],
                   {"c1": ([], "c2")})
        self.assertEqual(self.run_day(s), ["11:18", "11:35", "12:22", "12:02"])
        self.assertEqual(s.asked, ["00:00", "c1", "11:43"])

    def test_nothing_later_at_all_ends_in_a_few_steps(self):
        s = Server([([train("08:00"), train("14:00")], "c1")], {"c1": ([], "c2")})
        self.assertEqual(self.run_day(s, max_requests=40), ["08:00", "14:00"])
        self.assertEqual(s.asked, ["00:00", "c1", "14:01", "16:01", "18:01", "20:01", "22:01"])   # not all 40 requests

    def test_the_same_cursor_again(self):
        s = Server([([train("08:00")], "c1"), ([train("20:00"), train("06:00", day=1)], None)],
                   {"c1": ([train("09:00")], "c1")})                               # the page hands its own cursor back
        self.assertEqual(self.run_day(s), ["08:00", "09:00", "20:00"])
        self.assertEqual(s.asked, ["00:00", "c1", "09:01"])

    def test_the_same_page_again_under_a_new_cursor(self):
        s = Server([([train("08:00")], "c1"), ([train("06:00", day=1)], None)],
                   {"c1": ([train("09:00")], "c2"), "c2": ([train("09:00")], "c3"), "c3": ([train("09:00")], "c4")})
        self.assertEqual(self.run_day(s), ["08:00", "09:00"])
        self.assertEqual(s.asked, ["00:00", "c1", "c2", "09:01"])                  # nothing new and no later: on by time

    def test_a_page_of_trains_seen_but_later_ones_too_goes_on(self):
        # the same train twice (another way to walk to it) is given once; the page still moved on in time
        s = Server([([train("08:00"), train("08:00", walk=10)], "c1")],
                   {"c1": ([train("08:00", walk=3), train("09:00")], "c2"), "c2": ([train("05:00", day=1)], "c3")})
        self.assertEqual(self.run_day(s), ["08:00", "09:00"])
        self.assertEqual(s.asked, ["00:00", "c1", "c2"])

    def test_a_late_train_is_not_lost_behind_a_walk_past_midnight(self):
        # the 00:05 train's walk begins at 23:25, so the server lists it before the 23:50 train - on the page before
        s = Server([([train("23:00"), train("00:05", walk=40, day=1)], "c1")],
                   {"c1": ([train("23:50"), train("00:30", day=1)], "c2")})
        self.assertEqual(self.run_day(s), ["23:00", "23:50"])
        self.assertEqual(s.asked, ["00:00", "c1"])

    def test_flights_are_not_ours_and_do_not_send_the_search_back(self):
        s = Server([([train("08:00"), train("08:30", mode="AIRPLANE")], "c1"), ([train("15:00")], None), ([train("06:00", day=1)], None)],
                   {"c1": ([train("12:00", mode="AIRPLANE"), train("13:00", mode="AIRPLANE")], "c2")})
        self.assertEqual(self.run_day(s), ["08:00", "15:00"])
        self.assertEqual(s.asked, ["00:00", "c1", "13:01", "15:01"])               # after the page of flights: on from 13:00

    def test_without_cursors_the_time_steps_forward_as_before(self):
        s = Server([([], None), ([], None), ([train("06:00"), train("06:40")], None), ([train("07:10")], None),
                    ([train("07:11")], None), ([], None), ([train("05:00", day=1)], None)])
        self.assertEqual(self.run_day(s), ["06:00", "06:40", "07:10", "07:11"])
        # nothing: two hours on. Trains: a minute after the latest. A train at the very minute asked for: half an hour on
        self.assertEqual(s.asked, ["00:00", "02:00", "04:00", "06:41", "07:11", "07:42", "09:42"])

    def test_stop_ends_the_search(self):
        s = Server([([train("06:00"), train("07:00")], "c1")], {"c1": ([train("08:00"), train("09:00")], "c2")})
        got = self.run_day(s, stop=lambda it: it["legs"][-1]["routeShortName"] == "08:00")
        self.assertEqual((got, s.asked), (["06:00", "07:00", "08:00"], ["00:00", "c1"]))

    def test_never_more_requests_than_allowed(self):
        pages = {f"c{i}": ([train(f"{6 + i // 6:02d}:{i % 6 * 10:02d}")], f"c{i + 1}") for i in range(1, 80)}
        s = Server([([train("06:00")], "c1")], pages)
        self.assertEqual(len(self.run_day(s, max_requests=7)), 7)
        self.assertEqual(len(s.asked), 7)

    def test_a_day_without_anything(self):
        s = Server([])
        self.assertEqual(self.run_day(s), [])
        self.assertEqual(s.asked, [f"{h:02d}:00" for h in range(0, 24, 2)])        # every two hours, then the day is over


def http_error(code: int, retry_after: str | None = None) -> urllib.error.HTTPError:
    h = email.message.Message()
    if retry_after is not None:
        h["Retry-After"] = retry_after
    return urllib.error.HTTPError("https://api.transitous.org/x", code, "error", h, io.BytesIO(b""))


class AskAgain(unittest.TestCase):
    def ask(self, answers, **kw):
        ok = lambda v: io.BytesIO(v.encode())                                       # noqa: E731
        effects = [ok(a) if isinstance(a, str) else a for a in answers]
        with mock.patch.object(T.urllib.request, "urlopen", side_effect=effects) as u, mock.patch.object(T.time, "sleep") as sleep:
            try:
                out = T.get("/api/v5/plan", {"a": 1}, **kw)
            except Exception as e:  # noqa: BLE001 - the test looks at which error came out
                out = e
        return out, u.call_count, [c.args[0] for c in sleep.call_args_list]

    def test_a_good_answer_is_asked_once(self):
        self.assertEqual(self.ask(['{"itineraries": []}']), ({"itineraries": []}, 1, []))

    def test_a_busy_server_is_asked_again(self):
        self.assertEqual(self.ask([http_error(502), '{"ok": 1}']), ({"ok": 1}, 2, [5]))
        self.assertEqual(self.ask([http_error(503), http_error(504), '{"ok": 1}']), ({"ok": 1}, 3, [5, 10]))
        self.assertEqual(self.ask([urllib.error.URLError("timed out"), '{"ok": 1}']), ({"ok": 1}, 2, [5]))
        self.assertEqual(self.ask([TimeoutError(), '{"ok": 1}']), ({"ok": 1}, 2, [5]))
        self.assertEqual(self.ask([ConnectionResetError(), '{"ok": 1}']), ({"ok": 1}, 2, [5]))

    def test_the_wait_the_server_names(self):
        self.assertEqual(self.ask([http_error(429, "7"), '{"ok": 1}']), ({"ok": 1}, 2, [7]))
        self.assertEqual(self.ask([http_error(429, "900"), '{"ok": 1}'])[2], [60])   # never more than a minute
        self.assertEqual(self.ask([http_error(503, "Wed, 21 Oct 2026 07:28:00 GMT"), '{"ok": 1}'])[2], [5])   # a date: our own wait

    def test_three_times_at_most(self):
        out, calls, sleeps = self.ask([http_error(503), http_error(503), http_error(503), '{"ok": 1}'])
        self.assertIsInstance(out, urllib.error.HTTPError)
        self.assertEqual((out.code, calls, sleeps), (503, 3, [5, 10]))
        self.assertIsInstance(self.ask([urllib.error.URLError("down")] * 3)[0], urllib.error.URLError)

    def test_other_errors_are_errors_at_once(self):
        for code in (400, 404, 410, 422):
            out, calls, sleeps = self.ask([http_error(code), '{"ok": 1}'])
            self.assertEqual((out.code, calls, sleeps), (code, 1, []), code)

    def test_plan_still_finds_the_api_version_without_waiting(self):
        with mock.patch.object(T, "_plan_path", None), \
             mock.patch.object(T.urllib.request, "urlopen", side_effect=[http_error(404), io.BytesIO(b'{"itineraries": []}')]) as u, \
             mock.patch.object(T.time, "sleep") as sleep:
            self.assertEqual(T.plan({"a": 1}), {"itineraries": []})
            self.assertEqual((u.call_count, sleep.call_count, T._plan_path), (2, 0, "/api/v4/plan"))


if __name__ == "__main__":
    unittest.main()
