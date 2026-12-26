#!/usr/bin/env python3
"""Lint: mistakes a program can find without running the code.

- Python: pyflakes on every .py file (unused imports and names, undefined names, f-strings with
  nothing to fill in). Skipped where pyflakes is not installed - but never on GitHub, where
  requirements-dev.txt installs it.
- JavaScript: every .js / .mjs file and every <script> in the page templates must at least read
  as JavaScript (`node --check`). Skipped without Node.

    python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")
ON_GITHUB = os.environ.get("GITHUB_ACTIONS") == "true"


def tracked(*patterns: str) -> list[str]:
    """Files git knows (so nothing from out/ or a virtual environment), or all of them without git."""
    try:
        out = subprocess.run(["git", "ls-files", *patterns], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
        return sorted(f for f in out if f and (ROOT / f).exists())
    except (OSError, subprocess.CalledProcessError):
        return sorted(str(p.relative_to(ROOT)) for pat in patterns for p in ROOT.rglob(pat) if "out" not in p.parts)


class Python(unittest.TestCase):
    def test_pyflakes_finds_nothing(self):
        if importlib.util.find_spec("pyflakes") is None:
            if ON_GITHUB:
                self.fail("pyflakes is not installed - pip install -r requirements-dev.txt")
            self.skipTest("pyflakes is not installed (pip install -r requirements-dev.txt)")
        files = tracked("*.py")
        self.assertGreater(len(files), 30)
        r = subprocess.run([sys.executable, "-m", "pyflakes", *files], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual((r.stdout + r.stderr).strip(), "", "pyflakes:\n" + r.stdout + r.stderr)


@unittest.skipUnless(NODE, "Node is not installed")
class JavaScript(unittest.TestCase):
    def check(self, path: Path, name: str):
        r = subprocess.run([NODE, "--check", str(path)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, f"{name} does not read as JavaScript:\n{r.stderr[:600]}")

    def test_files(self):
        files = tracked("*.js", "*.mjs")
        self.assertGreater(len(files), 8)
        for f in files:
            with self.subTest(f):
                self.check(ROOT / f, f)

    def test_scripts_in_the_page_templates(self):
        n = 0
        with tempfile.TemporaryDirectory() as tmp:
            for tpl in sorted((ROOT / "src").glob("*_template.html")):
                html = tpl.read_text(encoding="utf-8")
                for k, m in enumerate(re.finditer(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html, re.S)):
                    code = m.group(1)
                    if len(code.strip()) < 40:            # only a marker the build fills in (/*__ROUTER__*/)
                        continue
                    line = html.count("\n", 0, m.start(1)) + 1
                    f = Path(tmp) / f"{tpl.stem}-{k}.js"
                    f.write_text("\n" * (line - 1) + code, encoding="utf-8")     # so an error names the template's line
                    with self.subTest(f"{tpl.name} line {line}"):
                        self.check(f, f"{tpl.name}, the <script> at line {line}")
                    n += 1
        self.assertGreaterEqual(n, 2)


if __name__ == "__main__":
    unittest.main()
