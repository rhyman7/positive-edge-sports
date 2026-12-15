"""Regression tests for local aggregates and the public release boundary."""

from pathlib import Path
import re
import shutil
import subprocess
import unittest

from build import ROOT, season_page
from evaluation import stamp
from basketball import basketball
from refresh import PATTERNS


class Boundary(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
    def test_season_script_syntax(self):
        # Check the combined script, including declarations shared across files.
        page = season_page({}, "2026-01-01T00:00:00+00:00")
        script = page.split("<script>", 1)[1].split("</script>", 1)[0]
        subprocess.run(["node", "--check"], input=script, text=True, check=True)

    def test_allowlist(self):
        blocked = [
            "data/cache/raw.csv",
            "data/forecast_log/nfl_2026_inputs.csv",
            "docs/../../.env",
            "data/private.json",
            "data/ledger.csv",
            "docs/archive/2026_w01.json.bak",
        ]
        for pattern in PATTERNS.values():
            for path in blocked:
                self.assertIsNone(re.fullmatch(pattern.replace("SEASON", "2026"), path))

    def test_public_files(self):
        if not (ROOT / ".git").exists():
            self.skipTest("Requires a Git checkout")
        names = (
            subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
            .decode()
            .split("\0")
        )
        banned = re.compile(
            rb"-----BEGIN (?:RSA |EC )?PRIVATE KEY-----|gh[pousr]_[a-zA-Z0-9]{24,}|AKIA[A-Z0-9]{16}"
        )
        for name in filter(None, names):
            with self.subTest(name=name):
                file = ROOT / name
                if file.suffix.lower() in {
                    ".html",
                    ".json",
                    ".csv",
                    ".parquet",
                    ".pkl",
                    ".joblib",
                }:
                    self.assertIn(
                        name,
                        {
                            "index.html",
                            "web/page.html",
                            "web/season.html",
                            "data/playoffs-v1.csv",
                            "data/teams.csv",
                        },
                    )
                self.assertFalse(banned.search(file.read_bytes()))

    def test_basketball(self):
        def team(i):
            return dict(
                abbr=str(i),
                team=f"Team {i}",
                adjNet=i,
                pace=80,
                players=[],
                games=[],
                offense=dict(ortg=100, adjOrtg=100 + i, tovPct=10, efg=50, orbPct=20),
                defense=dict(drtg=100, adjDrtg=100, drbPct=70, efg=45),
            )

        game = dict(
            id="1",
            away="1",
            home="2",
            timeValid=True,
            start="2026-12-13T18:00Z",
            neutral=True,
        )
        source = dict(
            teams={str(i): team(i) for i in range(30)},
            generatedAt="2026-12-13T11:00Z",
            games=[game, game, {**game, "timeValid": False}],
            seasonLabel="2026-27",
            throughDate="2026-12-12",
            gamesCounted=2,
        )
        result = basketball(source, "nba", stamp("2026-12-13 12:00"))
        self.assertEqual(result["conflicts"], 2)
        self.assertEqual(result["teams"]["Team 29"][1], 1)
        self.assertEqual(len(result["games"]), 1)
        self.assertFalse(result["rotation"])
        source["teams"]["1"]["adjNet"] = 43
        with self.assertRaises(ValueError):
            basketball(source, "nba", stamp("2026-12-13 12:00"))
