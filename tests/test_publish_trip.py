#!/usr/bin/env python3
"""publish_trip.py: a new trip.html into the published site, without building the maps (D-89).
It decides what goes on the web, so each of its refusals has a test: a made-up GitHub API,
and a made-up published site (placeholder map pages; the real router-data.js and trip page)."""
from __future__ import annotations

import io
import shutil
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
import publish_trip as P  # noqa: E402


def art(run, created, branch="main", expired=False, name="github-pages"):
    return {"id": run * 10, "name": name, "expired": expired, "created_at": created,
            "workflow_run": {"id": run, "head_branch": branch}}


def jobs(deploy="success"):
    return [{"name": "trip", "conclusion": "success"}] + ([{"name": "deploy", "conclusion": deploy}] if deploy else [])


class Api:
    """get(path) answering from made-up runs, artifacts and jobs."""

    def __init__(self, runs, artifacts, jobs_by_run):
        self.runs, self.artifacts, self.jobs, self.asked = runs, artifacts, jobs_by_run, []

    def __call__(self, path):
        self.asked.append(path)
        if "/workflows/update-map.yml/runs" in path:
            return {"workflow_runs": self.runs}
        if "/actions/artifacts" in path:
            return {"artifacts": self.artifacts}
        run = int(path.split("/actions/runs/")[1].split("/")[0])
        return {"jobs": self.jobs.get(run, [])}


DONE = [{"id": 5, "status": "completed"}, {"id": 4, "status": "completed"}]


class Find(unittest.TestCase):
    def test_the_newest_published_bundle(self):
        api = Api(DONE, [art(1, "2027-01-04T02:00:00Z"), art(3, "2027-01-11T02:00:00Z"), art(2, "2027-01-08T10:00:00Z")],
                  {1: jobs(), 2: jobs(), 3: jobs()})
        r = P.find(api, "o/r", "main")
        self.assertEqual((r["go"], r["run_id"]), (True, 3))

    def test_a_bundle_that_was_never_published_is_passed_over(self):
        # run 3 made a bundle but its deploy failed; run 2's deploy was skipped (no such job)
        api = Api(DONE, [art(1, "2027-01-04T02:00:00Z"), art(2, "2027-01-08T10:00:00Z"), art(3, "2027-01-11T02:00:00Z")],
                  {1: jobs(), 2: jobs(deploy=None), 3: jobs(deploy="failure")})
        self.assertEqual(P.find(api, "o/r", "main")["run_id"], 1)

    def test_expired_other_branches_and_other_artifacts_do_not_count(self):
        api = Api(DONE, [art(1, "2027-01-04T02:00:00Z"), art(2, "2027-01-05T02:00:00Z", expired=True),
                         art(3, "2027-01-06T02:00:00Z", branch="feature/x"), art(4, "2027-01-07T02:00:00Z", name="data")],
                  {n: jobs() for n in (1, 2, 3, 4)})
        self.assertEqual(P.find(api, "o/r", "main")["run_id"], 1)

    def test_nothing_left_to_start_from(self):
        for arts in ([], [art(2, "2027-01-05T02:00:00Z", expired=True)]):
            r = P.find(Api(DONE, arts, {2: jobs()}), "o/r", "main")
            self.assertFalse(r["go"])
            self.assertIn("Run *Update map* once", r["why"])

    def test_not_while_a_map_update_is_running_or_waiting(self):
        for status in ("in_progress", "queued", "pending", "waiting", "requested"):
            api = Api([{"id": 9, "status": status}, {"id": 5, "status": "completed"}], [art(1, "2027-01-04T02:00:00Z")], {1: jobs()})
            r = P.find(api, "o/r", "main")
            self.assertFalse(r["go"], status)
            self.assertIn("run 9", r["why"])
            self.assertEqual(len(api.asked), 1)            # it does not even look for a bundle

    def test_an_api_answer_of_another_shape_is_an_error_not_a_guess(self):
        with self.assertRaises(KeyError):
            P.find(lambda path: {"message": "Not Found"}, "o/r", "main")


def published_site(d: Path, leave_out=(), small=()) -> Path:
    """A site as the map workflow publishes it: every page (placeholders of a realistic size), the
    real router-data.js of this commit, and an older trip page."""
    site = d / "published"
    for f in P.expected_files(ROOT):
        if f in leave_out:
            continue
        (site / f).parent.mkdir(parents=True, exist_ok=True)
        (site / f).write_text("<!doctype html>" + "x" * (10 if f in small else P.MIN_PAGE))
    if "router-data.js" not in leave_out and "router-data.js" not in small:
        (site / "router-data.js").write_text(P.network_js(ROOT))
    (site / "trip.html").write_text("<!doctype html>an older trip page")
    (site / "preview-berlin.png").write_bytes(b"\x89PNG" + b"0" * 50)
    return site


def bundle(site: Path, d: Path) -> Path:
    """artifact.tar, as actions/upload-pages-artifact packs a site ('.' and './name' entries)."""
    tar = d / "artifact.tar"
    with tarfile.open(tar, "w") as t:
        t.add(site, arcname=".")
    return tar


class Assemble(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_the_trip_page_is_replaced_and_nothing_else(self):
        site = published_site(self.d)
        before = P.hashes(site)
        r = P.assemble(bundle(site, self.d), self.d / "site")
        self.assertEqual(r["problems"], [])
        self.assertIn("trip.html", r["changed"])
        self.assertIn("trip-sw.js", r["changed"])
        after = P.hashes(self.d / "site")
        for f in P.expected_files(ROOT) + ["preview-berlin.png"]:            # the maps as they were, byte for byte
            self.assertEqual(after[f], before[f], f)
        self.assertGreater((self.d / "site" / "trip.html").stat().st_size, P.MIN_TRIP)
        # a second update from the result: nothing to publish
        again = P.assemble(bundle(self.d / "site", self.d), self.d / "site2")
        self.assertEqual((again["problems"], again["changed"]), ([], []))

    def test_a_missing_page_stops_it(self):
        site = published_site(self.d, leave_out=("stockholm.html", "us/index.html"))
        r = P.assemble(bundle(site, self.d), self.d / "site")
        self.assertEqual(r["problems"], ["`stockholm.html` is missing", "`us/index.html` is missing"])
        self.assertEqual(r["changed"], [])
        self.assertEqual((self.d / "site" / "trip.html").read_text(), "<!doctype html>an older trip page")   # untouched

    def test_a_page_cut_short_stops_it(self):
        site = published_site(self.d, small=("index.html",))
        r = P.assemble(bundle(site, self.d), self.d / "site")
        self.assertEqual(len(r["problems"]), 1)
        self.assertIn("`index.html` is only", r["problems"][0])

    def test_other_timetable_data_than_the_published_stops_it(self):
        site = published_site(self.d)
        with open(site / "router-data.js", "a") as f:
            f.write("// last week's\n")
        r = P.assemble(bundle(site, self.d), self.d / "site")
        self.assertEqual(len(r["problems"]), 1)
        self.assertIn("not the published one", r["problems"][0])
        self.assertIn("run *Update map*", r["problems"][0])

    def test_a_change_outside_the_trip_planner_stops_it(self):
        site = published_site(self.d)
        import make_trip
        real = make_trip.build

        def build_and_touch_a_map(root, out, *a, **kw):
            (out / "index.html").write_text("changed")
            return real(root, out, *a, **kw)

        make_trip.build = build_and_touch_a_map
        try:
            r = P.assemble(bundle(site, self.d), self.d / "site")
        finally:
            make_trip.build = real
        self.assertTrue(any("not its own: `index.html`" in p for p in r["problems"]), r["problems"])


class Unpack(unittest.TestCase):
    def tar_with(self, d: Path, member: tarfile.TarInfo, data: bytes = b"") -> Path:
        tar = d / "bad.tar"
        with tarfile.open(tar, "w") as t:
            t.addfile(member, io.BytesIO(data))
        return tar

    def test_nothing_is_written_outside_the_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            m = tarfile.TarInfo("../outside.html")
            m.size = 3
            with self.assertRaises(tarfile.TarError):
                P.unpack(self.tar_with(d, m, b"bad"), d / "site")
            self.assertFalse((d / "outside.html").exists())

    def test_links_out_of_the_folder_are_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            m = tarfile.TarInfo("index.html")
            m.type, m.linkname = tarfile.SYMTYPE, "/etc/passwd"
            with self.assertRaises(tarfile.TarError):
                P.unpack(self.tar_with(d, m), d / "site")

    def test_only_into_an_empty_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            site = published_site(d)
            (d / "site").mkdir()
            (d / "site" / "left-over.html").write_text("x")
            with self.assertRaises(ValueError):
                P.unpack(bundle(site, d), d / "site")
            shutil.rmtree(d / "site")
            P.unpack(bundle(site, d), d / "site")
            self.assertEqual(P.hashes(d / "site"), P.hashes(site))


class UnpackOldPython(Unpack):
    """The same three rules on a Python without tarfile's 'data' filter (macOS's own 3.9)."""
    def setUp(self):
        self.had, P.HAS_DATA_FILTER = P.HAS_DATA_FILTER, False

    def tearDown(self):
        P.HAS_DATA_FILTER = self.had


class Expected(unittest.TestCase):
    def test_pages_as_build_py_names_them(self):
        files = P.expected_files(ROOT)
        for f in ("index.html", "stockholm.html", "hamburg.html", "router-data.js", "us/index.html", "us/new-york.html", "us/router-data.js"):
            self.assertIn(f, files)
        self.assertNotIn("trip.html", files)               # the trip page is what gets built


if __name__ == "__main__":
    unittest.main()
