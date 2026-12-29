"""src/i18n.py: every language gets its own locale (the page picks plural forms by it), never English's.

    python3 -m unittest tests.test_i18n
"""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import i18n  # noqa: E402


class Locale(unittest.TestCase):
    def test_every_language_has_its_own_locale(self):
        langs = sorted(p.stem for p in (ROOT / "data" / "i18n").glob("*.yaml"))
        self.assertIn("fr", langs)
        for lang in langs:
            with self.subTest(lang=lang):
                self.assertTrue(i18n.texts(lang)["_locale"].startswith(lang + "-"), i18n.texts(lang)["_locale"])

    def test_a_language_file_without_a_locale_does_not_get_english(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "data" / "i18n").mkdir(parents=True)
            (Path(d) / "data" / "i18n" / "en.yaml").write_text(yaml.safe_dump({"_locale": "en-GB", "hello": "Hello", "bye": "Bye"}))
            for lang in ("fr", "pl"):
                (Path(d) / "data" / "i18n" / f"{lang}.yaml").write_text(yaml.safe_dump({"hello": "x"}))
            with mock.patch.object(i18n, "ROOT", Path(d)):
                self.assertEqual(i18n.texts("fr")["_locale"], "fr-FR")      # from the table
                self.assertEqual(i18n.texts("pl")["_locale"], "pl")         # not in the table: the language itself
                self.assertEqual(i18n.texts("fr")["bye"], "Bye")            # texts are still borrowed from English
                self.assertEqual(i18n.texts("xx")["_locale"], "en-GB")      # no such language: the English page
                self.assertEqual(i18n.texts("en")["_locale"], "en-GB")


if __name__ == "__main__":
    unittest.main()
