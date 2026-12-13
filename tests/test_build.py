import shutil
import tempfile
import unittest
from pathlib import Path

from build import ROOT, archive, render


class ArchiveTests(unittest.TestCase):
    def test_complete(self):
        data = archive()
        self.assertEqual(len(data["games"]), 24)
        self.assertEqual(len(data["teams"]), 26)
        self.assertEqual(data["games"][-1]["id"], "NFL13")

    def test_invalid_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "fixture"
            shutil.copytree(ROOT / "data", folder)
            csv = folder / "playoffs-v1.csv"
            raw = csv.read_text()
            for old, new in [
                ("round,", "week,"), ("NFL02", "NFL01"), ("NFL13", "NFL99,"),
                ("17,27", "-1,27"), ("17,27", "27,27"), ("17,27", ",27"),
                ("17,27", "37,27"), ("IND,ND", "KC,ND"), ("IND,ND", "ND,ND"),
                ("2025-02-09", "2025-01-24"), ("2025-02-09", "2025-02-30"),
                ("NFL13,2025-02-09,4,KC,PHI,22,40", "")
            ]:
                with self.subTest(old=old,new=new):
                    csv.write_text(raw.replace(old,new))
                    with self.assertRaises(ValueError):
                        archive(folder)

    def test_release(self):
        html = render()
        self.assertEqual((ROOT / "index.html").read_bytes(), html.encode())
        self.assertLess(len(html.encode()), 50000)
        for banned in ("fetch(", "eval(", "XMLHttpRequest", "api_key", "ledger.csv", "pff-data"):
            self.assertNotIn(banned,html)
