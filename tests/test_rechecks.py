"""Synthetic football weeks for the optional local preflight queue."""

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from preflight import inspect_season, utc


class Rechecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        (self.folder / "weeks").mkdir()
        self.manifest = dict(season=2026, weeks=[])
        self.now = utc("2026-09-01T12:00Z")

    def add(self, week, age, starts):
        games = []
        for i, delta in enumerate(starts):
            games.append(dict(
                id=str(10000 + 100 * week + i), week=week,
                start=(self.now + delta).isoformat() if delta is not None else None,
                timeTbd=delta is None, completed=False,
                away=dict(key="A", abbr="A", name="Fixture visitors"),
                home=dict(key="B", abbr="B", name="Fixture hosts"),
            ))
        self.manifest["weeks"].append(dict(
            week=week, games=len(games), ids=[game["id"] for game in games],
        ))
        source = dict(season=2026, week=week, weekGames=games,
                      generatedAt=(self.now - age).isoformat())
        (self.folder / f"weeks/{week}.json").write_text(json.dumps(source))

    def report(self):
        return inspect_season("CFB", self.manifest, self.folder, self.now, recheck=True)

    def test_week_order_and_totals(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(0, 23 * hour, [hour, hour + tick, 168 * hour, 168 * hour + tick])
        self.add(4, 25 * hour, [-2 * hour, None])
        self.add(2, 24 * hour + tick, [hour, -6 * hour])
        self.add(1, 24 * hour, [hour])
        self.add(3, hour, [-5 * hour, -5 * hour + tick, -6 * hour + tick, 25 * hour])
        report = self.report()
        rows = report.pop("rechecks")
        self.assertEqual(report, inspect_season("CFB", self.manifest, self.folder, self.now))
        self.assertEqual([r["week"] for r in rows], [2, 1, 3, 0])
        self.assertEqual([r["file_limit_minutes"] for r in rows], [None, 0, 1380, 60])
        self.assertEqual([r["next_score_check_minutes"] for r in rows], [None, None, 0, None])
        self.assertEqual(rows[2]["score_checks_next_hour"], 2)
        self.assertEqual(rows[3]["expiring_upcoming_7d"], 2)
        for key in ("overdue", "stale_upcoming_7d", "score_checks_next_hour", "expiring_upcoming_7d"):
            self.assertEqual(sum(r[key] for r in rows), report[key])

    def test_empty_and_tied_deadlines(self):
        hour = timedelta(hours=1)
        self.add(0, hour, [23 * hour])
        self.assertEqual(self.report()["rechecks"], [])
        self.add(2, 23 * hour, [2 * hour])
        self.add(1, hour, [-5 * hour])
        rows = self.report()["rechecks"]
        self.assertEqual([r["week"] for r in rows], [1, 2])
        self.assertEqual(rows[0]["next_score_check_minutes"], 60)

    def test_subminute_sort_skips_reported_finals(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(1, 24 * hour - 2 * tick, [hour])
        self.add(2, hour, [-6 * hour + tick])
        self.add(3, hour, [-6 * hour + tick])
        path = self.folder / "weeks/3.json"
        week = json.loads(path.read_text())
        game = week["weekGames"][0]
        game["completed"] = True
        game["away"]["score"] = game["home"]["score"] = 0
        path.write_text(json.dumps(week))
        rows = self.report()["rechecks"]
        self.assertEqual([r["week"] for r in rows], [2, 1])
        self.assertEqual(rows[0]["next_score_check_minutes"], 0)
        self.assertEqual(rows[1]["file_limit_minutes"], 0)

    def test_conflicting_late_week_cannot_emit_partial_rechecks(self):
        self.now = datetime.now(timezone.utc)
        self.add(0, timedelta(hours=1), [timedelta(days=2)])
        self.add(1, timedelta(hours=1), [timedelta(hours=-8)])
        path = self.folder / "season.json"
        path.write_text(json.dumps(self.manifest))
        source = self.folder / "weeks/1.json"
        week = json.loads(source.read_text())
        game = week["weekGames"][0]
        game.update(completed=True, status="STATUS_PRIVATE_FIXTURE")
        game["away"]["score"], game["home"]["score"] = 3, 10
        source.write_text(json.dumps(week))
        for option in ([], [source], ["--recheck"]):
            result = subprocess.run(
                [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
                 "CFB", path, *option], capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(result.stdout)
            self.assertEqual(result.stderr.strip(),
                             "Rejected weekly input. Conflicting college completion status.")

    def test_cli_advisory_and_failure_are_private(self):
        self.now = datetime.now(timezone.utc)
        self.add(0, timedelta(hours=1), [timedelta(days=2)])
        path = self.folder / "season.json"
        cmd = [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
               "CFB", path, "--recheck"]

        def run():
            path.write_text(json.dumps(self.manifest))
            result = subprocess.run(cmd, capture_output=True, text=True)
            for token in ("Fixture", "10000", str(path), self.now.date().isoformat()):
                self.assertNotIn(token, result.stdout + result.stderr)
            return result

        advisory = run()
        self.assertEqual(advisory.returncode, 0)
        self.assertEqual(json.loads(advisory.stdout)["rechecks"][0]["week"], 0)
        self.add(1, timedelta(hours=1), [timedelta(hours=-7)])
        overdue = run()
        self.assertNotEqual(overdue.returncode, 0)
        self.assertEqual(json.loads(overdue.stdout)["rechecks"][0]["overdue"], 1)
        (self.folder / "weeks/1.json").write_text("Fixture")
        rejected = run()
        self.assertNotEqual(rejected.returncode, 0)
        self.assertFalse(rejected.stdout)
