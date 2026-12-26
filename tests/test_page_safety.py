#!/usr/bin/env python3
"""Text from the timetable data must never become HTML or script on a page (FIX-31, D-47).

Service names come from Transitous through legs.yaml. Two ways such text could turn into code:
inside the page's <script> (the data is written there as JSON) and through innerHTML.

    python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import make_map  # noqa: E402

BAD = ['</script><script>alert(1)</script>', '<!-- <script>', '<img src=x onerror=alert(1)>', 'R&B "5" <b>']


class ScriptJson(unittest.TestCase):
    def test_no_tag_can_start_inside_the_script(self):
        text = make_map.script_json({"legs": [{"service": s} for s in BAD]})
        self.assertNotIn("<", text)

    def test_the_data_is_unchanged(self):
        data = {"legs": [{"service": s} for s in BAD], "n": 1, "ä": "Malmö → København"}
        self.assertEqual(json.loads(make_map.script_json(data)), data)

    def test_both_pages_write_their_data_with_it(self):
        for f in ("make_map.py", "make_trip.py"):
            src = (ROOT / "src" / f).read_text(encoding="utf-8")
            self.assertRegex(src, r'replace\("/\*__DATA__\*/null", (make_map\.)?script_json\(', f)


class MapTemplate(unittest.TestCase):
    """The map page builds parts of itself with innerHTML: text from the data goes through esc()."""
    src = (ROOT / "src" / "map_template.html").read_text(encoding="utf-8")

    def test_esc_covers_what_html_needs(self):
        m = re.search(r"^const esc = .*$", self.src, re.M)
        self.assertIsNotNone(m, "map_template.html has no esc()")
        for ch in ("&amp;", "&lt;", "&gt;", "&quot;", "&#39;"):
            self.assertIn(ch, m.group(0))

    def test_service_note_and_issue_are_never_put_in_as_they_are(self):
        # `${s.service}` in a template string, or `+ s.note` joined to one, without esc( ... )
        html_lines = [ln for ln in self.src.splitlines()
                      if re.search(r"<(?:div|b|span|li)\b", ln) and
                      re.search(r"\$\{\s*(?:svc|\w+\.(?:service|note|issue))\s*\}|\"\s*\+\s*\w+\.(?:note|issue|service)\s*[:}]", ln)]
        self.assertEqual(html_lines, [], "text from the data goes into HTML without esc()")


if __name__ == "__main__":
    unittest.main()
