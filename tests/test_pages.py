import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from pages_build import FILES, assets, package


class PagesTests(unittest.TestCase):
    def test_allowlist(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "season.html").write_text("private content")
            package(base / "site")
            results = {p.name: p.read_text() for p in (base / "site").iterdir()}
            self.assertEqual(set(results), FILES)
            self.assertNotIn("private content", str(results))
            self.assertIn("const archive=", results["index.html"])
            self.assertNotIn("const data=", results["index.html"])
            self.assertIn("frame-ancestors 'none'", results["_headers"])
            self.assertTrue(
                all(len(line) < 2000 for line in results["_headers"].splitlines())
            )

    def test_refuse_mixed_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "secret.txt"
            marker.write_text("unchanged")
            with self.assertRaises(FileExistsError):
                package(Path(tmp))
            self.assertEqual(marker.read_text(), "unchanged")

    def test_unreviewed_changes(self):
        with patch("pages_build.render", return_value="<html>edited</html>"):
            with self.assertRaises(ValueError):
                assets()
