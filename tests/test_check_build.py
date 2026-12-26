#!/usr/bin/env python3
"""check_build.py: is the new map at least as good as last week's? It decides whether the weekly
update is published (exit code 1 = not published), so each of its rules has a test here.
The new summary is a file in a temporary folder; last week's (`git show HEAD:...`) is made up."""
from __future__ import annotations

import contextlib
import copy
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import check_build  # noqa: E402

DAY = "2027-01-12"


def summary(departures=1000, capitals=46, without=44, warnings=0, reached=None, origins=None, **kw) -> dict:
    return {"generated": "2027-01-04", "dates": [DAY, "2027-01-15"], "draft": False, "departures": departures, "warnings": warnings,
            "capitals": {DAY: {"with_night_trains": capitals, "without": without},
                         "2027-01-15": {"with_night_trains": capitals, "without": without}},
            "places_reached": {DAY: 150, "2027-01-15": 149},
            **({"reached": reached} if reached else {}), **({"origins": origins} if origins else {}), **kw}


def origin(capitals=46, names=None, draft=False) -> dict:
    return {"draft": draft, "capitals": {DAY: {"with_night_trains": capitals, "without": capitals - 2}},
            "reached": {"capitals": names or []}}


def run(new: dict, old: dict | None | str, *args: str) -> tuple[int, str]:
    """(exit code, the report) of check_build.py for a new summary and last week's (None: there is none)."""
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "out").mkdir()
        (Path(tmp) / "out" / "summary.json").write_text(json.dumps(new))

        def git_show(cmd, **kw):
            assert cmd[:2] == ["git", "show"] and cmd[2] == "HEAD:out/summary.json", cmd
            if old is None:
                raise subprocess.CalledProcessError(128, cmd)
            return subprocess.CompletedProcess(cmd, 0, stdout=old if isinstance(old, str) else json.dumps(old), stderr="")

        buf = io.StringIO()
        with mock.patch.object(check_build, "ROOT", Path(tmp)), mock.patch.object(check_build.subprocess, "run", git_show), \
                mock.patch.object(sys, "argv", ["check_build.py", *args]), contextlib.redirect_stdout(buf):
            try:
                check_build.main()
                code = None
            except SystemExit as e:
                code = e.code
        return code, buf.getvalue()


class Published(unittest.TestCase):
    def test_the_same_as_last_week(self):
        code, text = run(summary(), summary())
        self.assertEqual(code, 0)
        self.assertIn("**OK** – published.", text)
        self.assertIn(f"| {DAY} | 46 | 44 | 150 |", text)
        self.assertIn("Last run (2027-01-04): 1000 departures, 46 capitals reached.", text)

    def test_first_run_has_nothing_to_compare_with(self):
        for old in (None, "not json"):
            code, text = run(summary(), old)
            self.assertEqual(code, 0)
            self.assertIn("first run", text)

    def test_better_than_last_week(self):
        code, _ = run(summary(departures=1500, capitals=47, without=46), summary())
        self.assertEqual(code, 0)

    def test_a_small_drop_in_departures(self):
        code, _ = run(summary(departures=850), summary())                  # 15 % is still allowed
        self.assertEqual(code, 0)

    def test_two_capitals_fewer_without_night_trains_is_allowed(self):
        code, _ = run(summary(without=42), summary())
        self.assertEqual(code, 0)


class NotPublished(unittest.TestCase):
    def held(self, new, old, *args, why):
        code, text = run(new, old, *args)
        self.assertEqual(code, 1, text)
        self.assertIn("**Not published**", text)
        self.assertIn(why, text)
        return text

    def test_far_fewer_departures(self):
        self.held(summary(departures=849), summary(), why="departures dropped by 15% (1000 → 849)")
        self.held(summary(departures=500), summary(), why="departures dropped by 50%")

    def test_max_drop_can_be_set(self):
        self.assertEqual(run(summary(departures=800), summary(), "--max-drop", "25")[0], 0)
        self.held(summary(departures=940), summary(), "--max-drop", "5", why="departures dropped by 6%")

    def test_a_lost_capital(self):
        self.held(summary(capitals=45), summary(), why="fewer capitals reached (46 → 45)")

    def test_three_capitals_fewer_without_night_trains(self):
        self.held(summary(without=41), summary(), why="fewer capitals reached without night trains (44 → 41)")

    def test_more_data_warnings(self):
        self.held(summary(warnings=3), summary(warnings=2), why="more data warnings (2 → 3)")

    def test_only_the_first_travel_date_counts(self):
        new = summary()
        new["capitals"]["2027-01-15"]["with_night_trains"] = 40          # a later date: shown, not checked
        self.assertEqual(run(new, summary())[0], 0)
        new = summary()
        new["capitals"][DAY]["with_night_trains"] = 40
        self.held(new, summary(), why="fewer capitals reached (46 → 40)")

    def test_several_problems_are_all_listed(self):
        text = self.held(summary(departures=100, capitals=40, warnings=9), summary(), why="departures dropped")
        self.assertIn("fewer capitals reached (46 → 40)", text)
        self.assertIn("more data warnings (0 → 9)", text)


class OtherMaps(unittest.TestCase):
    def test_another_map_loses_a_capital(self):
        old = summary(origins={"Stockholm": origin(46, ["Oslo", "Rome", "Sofia"])})
        new = summary(origins={"Stockholm": origin(45, ["Oslo", "Rome"])})
        code, text = run(new, old)
        self.assertEqual(code, 1)
        self.assertIn("from Stockholm: fewer capitals reached (46 → 45): Sofia", text)
        self.assertIn("From Stockholm: 45 capitals (last run 46).", text)

    def test_a_draft_map_does_not_hold_the_update_back(self):
        old = summary(origins={"Hamburg": origin(46)})
        new = summary(origins={"Hamburg": origin(40, draft=True)})
        code, text = run(new, old)
        self.assertEqual(code, 0)
        self.assertIn("From Hamburg (draft): fewer capitals – not holding the update back.", text)

    def test_a_new_map_has_nothing_to_compare_with(self):
        code, text = run(summary(origins={"Rome": origin(30)}), summary())
        self.assertEqual(code, 0)
        self.assertIn("From Rome: first run, nothing to compare.", text)

    def test_the_same_or_better_on_another_map(self):
        old = summary(origins={"Paris": origin(45)})
        self.assertEqual(run(summary(origins={"Paris": origin(46)}), copy.deepcopy(old))[0], 0)


class Names(unittest.TestCase):
    def test_which_places_were_lost_and_gained(self):
        old = summary(reached={"capitals": ["Oslo", "Rome"], "capitals_without_night_trains": ["Oslo", "Rome"], "places": ["Oslo", "Rome", "Pisa"]})
        new = summary(reached={"capitals": ["Oslo"], "capitals_without_night_trains": ["Oslo"], "places": ["Oslo", "Siena", "Bari"]})
        _, text = run(new, old)
        self.assertIn("Capitals no longer reached: Rome", text)
        self.assertIn("Capitals no longer reached without night trains: Rome", text)
        self.assertIn("Places no longer reached: Pisa, Rome", text)
        self.assertIn("Newly reached: Bari, Siena", text)

    def test_another_network(self):
        # --summary out/us/summary.json reads that file and asks git for the same path
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "out" / "us").mkdir(parents=True)
            (Path(tmp) / "out" / "us" / "summary.json").write_text(json.dumps(summary(capitals=51, without=51)))
            asked = []

            def git_show(cmd, **kw):
                asked.append(cmd[2])
                return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps(summary(capitals=51, without=51)), stderr="")

            buf = io.StringIO()
            with mock.patch.object(check_build, "ROOT", Path(tmp)), mock.patch.object(check_build.subprocess, "run", git_show), \
                    mock.patch.object(sys, "argv", ["check_build.py", "--summary", "out/us/summary.json"]), contextlib.redirect_stdout(buf):
                with self.assertRaises(SystemExit) as e:
                    check_build.main()
            self.assertEqual(e.exception.code, 0)
            self.assertEqual(asked, ["HEAD:out/us/summary.json"])


if __name__ == "__main__":
    unittest.main()
