#!/usr/bin/env python3
"""The study's pages in static/ (night-trains.html, standing-still.html; D-96): complete, self-contained, and
made from the sources in the repository.

    python3 -m unittest discover -s tests -v

They are built by statistics_study/pages/build.cjs and committed, because the weekly update copies static/ to the
site and has no d3 to build them with. Whether they work in a browser: statistics_study/pages/check.cjs.
"""
from __future__ import annotations

import json
import re
import struct
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "statistics_study" / "pages"
CONF = json.loads((PAGES / "pages.json").read_text(encoding="utf-8"))
SETTINGS = yaml.safe_load((ROOT / "data" / "places.yaml").read_text(encoding="utf-8"))["settings"]
REBUILD = "built from other sources than those in the repository: node statistics_study/pages/build.cjs"


class StudyPages(unittest.TestCase):
    def setUp(self):
        self.html = {name: (ROOT / "static" / name).read_text(encoding="utf-8") for name in CONF}

    def test_made_from_the_sources_as_they_are(self):
        for name, cfg in CONF.items():
            for f in ("app.js", "style.css"):
                text = (PAGES / cfg["source"] / f).read_text(encoding="utf-8")
                self.assertIn(text, self.html[name], f"{name}: {REBUILD}")
            body = re.sub(r"<(meta|link)[^>]*>\s*", "", (PAGES / cfg["source"] / "index.html").read_text(encoding="utf-8"))
            body = body.replace('<script src="app.js"></script>', "").replace(" dash-skeleton", "").strip()
            self.assertIn(body, self.html[name], f"{name}: {REBUILD}")

    def test_loads_nothing_from_elsewhere(self):
        for name, h in self.html.items():
            self.assertNotRegex(h, r"<(script|img|iframe)[^>]*\ssrc=", name)
            self.assertNotRegex(h, r'<link(?! rel="canonical")', name)
            self.assertNotRegex(h, r"@import|url\(\s*['\"]?https?:", name)
            csp = re.search(r'Content-Security-Policy" content="([^"]*)"', h).group(1)
            self.assertIn("default-src 'none'", csp, name)
            self.assertEqual(set(re.findall(r"https://\S+?(?=[; ]|$)", csp)), {re.match(r"https://[^/]+", SETTINGS["goatcounter"]).group(0)}, name)

    def test_the_data_cannot_end_its_script(self):
        for name, h in self.html.items():
            data = re.search(r'<script type="application/json" id="tables">(.*?)</script>', h, re.S).group(1)
            self.assertNotIn("<", data, name)
            self.assertEqual(sorted(json.loads(data)), sorted(CONF[name]["tables"]), name)

    def test_link_preview(self):
        for name, cfg in CONF.items():
            h = self.html[name]
            self.assertIn(f'<meta property="og:url" content="{SETTINGS["site_url"]}{name}">', h)
            self.assertIn(f'<meta property="og:image" content="{SETTINGS["site_url"]}{cfg["picture"]}">', h)
            png = (ROOT / "static" / cfg["picture"]).read_bytes()
            self.assertEqual(struct.unpack(">II", png[16:24]), (1200, 630), cfg["picture"])

    def test_the_page_check_leaves_them_alone(self):
        # tests/check_pages.py opens every page with "const NET" as a map; these have none
        for name, h in self.html.items():
            self.assertNotIn("const NET", h, name)
            self.assertIn(CONF[name]["also"][0], CONF)


if __name__ == "__main__":
    unittest.main()
