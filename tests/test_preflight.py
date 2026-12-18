from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from preflight import inspect, utc


class FeedTests(unittest.TestCase):
    def setUp(self):
        self.now = utc("2026-09-01T12:00Z")
        self.manifest = dict(season=2026,weeks=[dict(week=1,games=1,ids=["123"])])
        self.game = dict(
            id="123", week=1, start="2026-09-02T12:00Z", timeTbd=False, completed=False,
            away=dict(key="A", name="Alpha"), home=dict(key="B", name="Beta"),
        )
        self.week = dict(season=2026,week=1,generatedAt="2026-09-01T11:00Z",weekGames=[self.game])

    def check(self):
        return inspect("CFB",self.manifest,self.week,self.now)

    def test_quality(self):
        self.assertEqual(self.check()["unresolved_pairings"],0)
        self.game["home"]["key"]=None
        self.game.update(timeTbd=True,start=None)
        self.week["generatedAt"]="2026-08-30T11:00Z"
        self.assertEqual(self.check(), dict(
            unresolved_pairings=1, events=1, unconfirmed=1, older_than_24h=True,
            weekly_finals=0, first_six_hours=0, overdue=0, upcoming=0,
        ))

    def test_rejections(self):
        for key,value in [("season",2025),("week",2),("generatedAt","2026-10-01T00:00Z"),
                          ("generatedAt","2026-09-01"),("weekGames",[self.game]*2)]:
            with self.assertRaises(ValueError):
                inspect("CFB",self.manifest,{**self.week,key:value},self.now)
        self.game["id"]="124"
        with self.assertRaises(ValueError):
            self.check()

    def test_manifest_must_account_for_each_game_once(self):
        entry = self.manifest["weeks"][0]
        for patch in (dict(ids=["123", "123"]), dict(games=True), dict(games=1.0)):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                manifest = dict(self.manifest, weeks=[dict(entry, **patch)])
                inspect("CFB", manifest, self.week, self.now)

    def test_nfl(self):
        game = dict(
            id="2026_01_A_B", away="Alpha", home="Beta",
            awayScore=None, homeScore=None, start="2026-09-01T18:00-04:00",
        )
        self.week["schedule"] = dict(week=1, games=[game])
        report = inspect("NFL", self.manifest, self.week, self.now)
        self.assertEqual((report["events"], report["upcoming"]), (1, 1))

    def test_final_requires_boolean_completion(self):
        self.game.update(start="2026-09-01T04:00Z")
        self.game["away"]["score"] = 0
        self.game["home"]["score"] = 7
        for flag in ("false", "true", 1, 0, None, [], {}):
            with self.subTest(flag=flag), self.assertRaises(ValueError):
                self.game["completed"] = flag
                self.check()
        self.game.pop("completed")
        with self.assertRaises(ValueError):
            self.check()
        self.game["completed"] = False
        self.assertEqual(self.check()["overdue"], 1)
        self.assertEqual(self.check()["weekly_finals"], 0)
        self.game["completed"] = True
        self.assertEqual(self.check()["weekly_finals"], 1)
        self.assertEqual(self.check()["overdue"], 0)

    def test_kickoff_and_six_hour_boundaries(self):
        for start, bucket in [
            ("12:00:00.000001", "upcoming"),
            ("12:00:00", "first_six_hours"),
            ("06:00:00.000001", "first_six_hours"),
            ("06:00:00", "overdue"),
        ]:
            with self.subTest(start=start):
                self.game.update(start="2026-09-01T" + start + "Z")
                report = self.check()
                self.assertEqual(report[bucket], 1)
                self.assertEqual(sum(report[k] for k in (
                    "upcoming", "unconfirmed", "weekly_finals", "first_six_hours", "overdue"
                )), report["events"])
        self.game["timeTbd"] = True
        self.assertEqual(self.check()["overdue"], 0)

    def test_weekly_finals_need_a_pair_and_a_later_file(self):
        nfl = dict(id="2026_01_A_B", away="Alpha", home="Beta")
        self.week["schedule"] = dict(week=1, games=[nfl])
        for league, game in [("NFL", nfl), ("CFB", self.game)]:
            def check():
                return inspect(league, self.manifest, self.week, self.now)
            game.update(start="2026-09-01T10:59:59.999999Z", timeTbd=False)
            for value in (None, False, 1.0, "7", -1, 151, 0):
                if league == "CFB":
                    game["completed"] = True
                    game["away"]["score"] = 0
                    game["home"]["score"] = value
                else:
                    game.update(awayScore=0, homeScore=value)
                if type(value) is int and value == 0:
                    self.assertEqual(check()["weekly_finals"], 1)
                else:
                    with self.subTest(league=league, value=value), self.assertRaises(ValueError):
                        check()
            for start in ("11:00:00", "11:00:00.000001"):
                game.update(start="2026-09-01T" + start + "Z")
                with self.assertRaises(ValueError):
                    check()
            game.update(timeTbd=True, start=None)
            with self.assertRaises(ValueError):
                check()

    def test_cli_flags_fresh_overdue_week_without_printing_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest, week = Path(tmp) / "season.json", Path(tmp) / "week.json"
            manifest.write_text(json.dumps(self.manifest))
            def run():
                week.write_text(json.dumps(self.week))
                return subprocess.run(
                    [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
                     "CFB", manifest, week], capture_output=True, text=True,
                )
            now = datetime.now(timezone.utc)
            self.week["generatedAt"] = now.isoformat()
            self.game["start"] = (now - timedelta(hours=1)).isoformat()
            self.assertEqual(run().returncode, 0)
            self.game["start"] = (now - timedelta(hours=6)).isoformat()
            late = run()
            self.assertNotEqual(late.returncode, 0)
            self.assertIn("'overdue': 1", late.stdout)
            self.assertIn("Review required", late.stderr)
            self.assertNotIn("Alpha", late.stdout + late.stderr)
            self.game["completed"] = "private fixture"
            invalid = run()
            self.assertNotEqual(invalid.returncode, 0)
            self.assertFalse(invalid.stdout)
            self.assertIn("Rejected weekly input", invalid.stderr)
            self.assertNotIn("private fixture", invalid.stderr)
