from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zoneinfo import ZoneInfoNotFoundError
from preflight import SourceFormatError, inspect, inspect_season, utc, weekly_kickoff


class SourceClockTests(unittest.TestCase):
    def test_exact_instants_across_offsets_and_fraction_widths(self):
        expected = datetime(2026, 9, 1, 0, 0, 0, 123456, tzinfo=timezone.utc)
        for value in [
            "2026-08-31T20:00:00.123456-04:00",
            "2026-09-01T05:30:00.123456000+05:30",
            "2026-09-01T00:00:00.123456Z",
        ]:
            self.assertEqual(utc(value), expected)
        self.assertEqual(utc("2026-09-01T00:00Z"), expected.replace(microsecond=0))

    def test_reject_lossy_or_malformed_source_times_without_echoing_values(self):
        for value in [
            "2026-09-01T00:00:00.123456001Z",
            "2026-09-01T00:00.5Z",
            "2026-09-01T01:00+00:60",
            "2026-09-01T01:00-00:59:60",
            "2026-09-01X00:00Z",
            "2026-09-01T00:00",
            "2026-02-29T00:00Z",
            "0001-01-01T00:00+01:00",
            None,
        ]:
            with self.subTest(value=value):
                with self.assertRaisesRegex(SourceFormatError, "^Invalid source timestamp$"):
                    utc(value)


class NFLKickoffTests(unittest.TestCase):
    def setUp(self):
        self.game = dict(
            id="2026_01_A_B", away="Alpha", home="Beta", awayScore=None, homeScore=None,
            gameday="2026-09-01", gametime="20:15", start="2026-09-02T00:15Z",
        )
        self.manifest = dict(season=2026, weeks=[dict(week=1, games=1)])
        self.week = dict(season=2026, week=1, generatedAt="2026-09-02T06:00Z",
                         schedule=dict(week=1, games=[self.game]))

    def test_eastern_date_and_minute_keep_the_exact_instant(self):
        for day, clock, start in (
            ("2026-09-01", "20:15", "2026-09-02T00:15:00.000001Z"),
            ("2026-12-01", "20:15", "2026-12-02T02:15+01:00"),
            ("2026-03-08", "03:00", "2026-03-08T07:00Z"),
            ("2026-11-01", "01:15", "2026-11-01T05:15Z"),
            ("2026-11-01", "01:15", "2026-11-01T06:15Z"),
        ):
            row = dict(self.game, gameday=day, gametime=clock, start=start)
            with self.subTest(start=start):
                self.assertEqual(weekly_kickoff(row, False), utc(start))

    def test_manifest_day_matches_eastern_kickoff_even_without_local_fields(self):
        entry = self.manifest["weeks"][0]
        entry.update({"from": "2026-09-01", "to": "2026-09-01"})
        now = utc("2026-09-02T07:00Z")
        self.game.pop("gameday")
        self.game.pop("gametime")
        self.assertEqual(inspect("NFL", self.manifest, self.week, now)["overdue"], 1)
        entry.update({"from": "2026-09-02", "to": "2026-09-02"})
        self.game.update(awayScore=0, homeScore=7)
        with self.assertRaisesRegex(SourceFormatError, "Inconsistent weekly date range"):
            inspect("NFL", self.manifest, self.week, now)

    def test_conflicts_stop_schedule_and_final_checks(self):
        now = utc("2026-09-02T07:00Z")
        for fields in (
            dict(gameday="2026-09-02"), dict(gametime="20:16"),
            dict(gametime="19:15"), dict(gameday=None), dict(gametime=False),
            dict(gameday="2026-9-1"), dict(gametime="20:15 "),
            dict(gameday="2026-03-08", gametime="02:00", start="2026-03-08T07:00Z"),
        ):
            for scores in ((None, None), (0, 7)):
                row = dict(self.game, awayScore=scores[0], homeScore=scores[1], **fields)
                self.week["schedule"]["games"] = [row]
                with self.subTest(fields=fields, scores=scores), self.assertRaisesRegex(
                    SourceFormatError, "^Inconsistent NFL kickoff"
                ):
                    inspect("NFL", self.manifest, self.week, now)

    def test_each_supplied_field_is_checked_without_inventing_missing_fields(self):
        start = self.game["start"]
        for field, value in (("gameday", "2026-09-02"), ("gametime", "00:15")):
            with self.subTest(field=field):
                row = {"start": start, field: self.game[field]}
                self.assertEqual(weekly_kickoff(row, False), utc(start))
                row[field] = value
                with self.assertRaises(SourceFormatError):
                    weekly_kickoff(row, False)
                self.assertEqual(weekly_kickoff(dict(row, timeTbd=False), True), utc(start))
        self.assertEqual(weekly_kickoff(dict(start=start), False), utc(start))

    def test_eastern_date_outside_supported_range_is_rejected(self):
        row = dict(self.game, start="0001-01-01T00:00Z")
        with self.assertRaisesRegex(SourceFormatError, "^Invalid NFL kickoff date$"):
            weekly_kickoff(row, False)

    def test_pending_markers_precede_clock_and_zone_checks(self):
        with patch("preflight.ZoneInfo", side_effect=ZoneInfoNotFoundError):
            for fields in (dict(timeTbd=True), dict(gametime=" tba "), dict(gametime="TBD")):
                row = dict(self.game, gameday="placeholder", start=None, **fields)
                self.assertIsNone(weekly_kickoff(row, False))
            with self.assertRaisesRegex(SourceFormatError, "Eastern time zone"):
                weekly_kickoff(self.game, False)

    def test_conflict_rejects_whole_file_without_printing_records(self):
        self.week["generatedAt"] = "2020-01-01T00:00Z"
        self.game["gametime"] = "private fixture"
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "season.json"
            source = Path(tmp) / "weeks/1.json"
            source.parent.mkdir()
            manifest.write_text(json.dumps(self.manifest))
            source.write_text(json.dumps(self.week))
            cmd = [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
                   "NFL", manifest]
            for arg in (source, "--recheck"):
                result = subprocess.run([*cmd, arg], capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(result.stdout)
                self.assertEqual(result.stderr.strip(),
                                 "Rejected weekly input. Inconsistent NFL kickoff time.")


class FeedTests(unittest.TestCase):
    def setUp(self):
        self.now = utc("2026-09-01T12:00Z")
        self.manifest = dict(season=2026,weeks=[dict(week=1,games=1,ids=["123"])])
        self.game = dict(
            id="123", week=1, start="2026-09-02T12:00Z", timeTbd=False, completed=False,
            away=dict(key="A", name="Alpha", abbr="A"), home=dict(key="B", name="Beta", abbr="B"),
        )
        self.week = dict(season=2026,week=1,generatedAt="2026-09-01T11:00Z",weekGames=[self.game])

    def check(self):
        return inspect("CFB",self.manifest,self.week,self.now)

    def test_manifest_requires_a_complete_ordered_calendar_range_when_supplied(self):
        for fields in [
            {"from": "2026-09-02"}, {"to": "2026-09-02"}, {"from": None, "to": None},
            {"from": True, "to": "2026-09-02"}, {"from": "2026-09-03", "to": "2026-09-02"},
            {"from": "2026-02-29", "to": "2026-09-02"}, {"from": "20260902", "to": "2026-09-02"},
            {"from": "2026-09-02", "to": "private fixture"},
        ]:
            self.manifest["weeks"] = [dict(week=1, games=1, ids=["123"], **fields)]
            with self.subTest(fields=fields), self.assertRaisesRegex(
                SourceFormatError, "^Invalid weekly date range$"
            ):
                self.check()

    def test_manifest_extremes_match_all_games_in_eastern_time(self):
        entry = self.manifest["weeks"][0]
        entry.update({"from": "2026-09-01", "to": "2026-09-02"}, games=2, ids=["123", "124"])
        self.game["start"] = "2026-09-02T04:00:00Z"
        other = dict(self.game, id="124", start="2026-09-02T05:59:59.999999+02:00")
        self.week["weekGames"].append(other)
        self.assertEqual(self.check()["upcoming_7d"], 2)
        for start in ("2026-09-02T04:00Z", "2026-09-01T03:59Z", "2026-09-03T04:00Z"):
            other["start"] = start
            with self.subTest(start=start), self.assertRaisesRegex(
                SourceFormatError, "Inconsistent weekly date range"
            ):
                self.check()

    def test_pending_time_can_supply_an_unknown_endpoint_but_never_a_kickoff(self):
        entry = self.manifest["weeks"][0]
        entry.update({"from": "2026-09-01", "to": "2026-09-02"}, games=2, ids=["123", "124"])
        self.week["weekGames"].append(dict(self.game, id="124", timeTbd=True, start=None))
        report = self.check()
        self.assertEqual((report["unconfirmed"], report["upcoming_7d"]), (1, 1))
        entry["to"] = "2026-09-03"
        for start in ("2026-09-02T12:00Z", "2026-09-04T12:00Z"):
            self.game["start"] = start
            with self.assertRaisesRegex(SourceFormatError, "Inconsistent weekly date range"):
                self.check()

    def test_conflicting_previous_range_stops_comparison_without_source_details(self):
        self.week["generatedAt"] = "2020-01-01T00:00Z"
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "weeks").mkdir()
            (folder / "weeks/1.json").write_text(json.dumps(self.week))
            current, previous = folder / "season.json", folder / "previous.json"
            current.write_text(json.dumps(self.manifest))
            self.manifest["weeks"][0].update({"from": "2026-09-03", "to": "2026-09-03"})
            previous.write_text(json.dumps(self.manifest))
            result = subprocess.run(
                [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
                 "CFB", current, "--recheck", "--compare", previous, "2020-01-02T00:00Z"],
                capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(result.stdout)
            self.assertEqual(result.stderr.strip(),
                             "Rejected weekly input. Inconsistent weekly date range.")

    def test_clock_precision_cannot_move_a_start_or_hide_a_future_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "weeks").mkdir()

            def window(fraction):
                self.game["start"] = f"2026-09-08T12:00:00.{fraction}Z"
                (folder / "weeks/1.json").write_text(json.dumps(self.week))
                return inspect_season("CFB", self.manifest, folder, self.now)["upcoming_7d"]

            self.assertEqual(window("000000000"), 1)
            self.assertEqual(window("000001"), 0)
            with self.assertRaises(SourceFormatError):
                window("0000001")
        self.game["start"] = "2026-09-02T12:00Z"
        self.week["generatedAt"] = "2026-09-01T12:00:00.0000001Z"
        with self.assertRaises(SourceFormatError):
            self.check()

    def test_duplicate_fields_rejected_without_printing_weekly_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "season.json"
            week = Path(tmp) / "weeks/1.json"
            week.parent.mkdir()
            cmd = [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
                   "CFB", manifest]
            for path, key in [(manifest, "games"), (week, "completed")]:
                manifest.write_text(json.dumps(self.manifest))
                week.write_text(json.dumps(self.week))
                field = json.dumps(key) + ":"
                path.write_text(path.read_text().replace(field, field + '"private fixture", ' + field))
                for args in [cmd, [*cmd, week]]:
                    with self.subTest(key=key, single_week=len(args) > len(cmd)):
                        result = subprocess.run(args, capture_output=True, text=True)
                        self.assertNotEqual(result.returncode, 0)
                        self.assertFalse(result.stdout)
                        self.assertEqual(result.stderr.strip(), "Rejected weekly input. Duplicate JSON field.")
                        self.assertNotIn("private fixture", result.stderr)

    def test_team_code_review_keeps_each_game_in_its_time_bucket(self):
        self.game["away"]["abbr"] = "TBD"
        with self.assertRaises(ValueError):
            self.check()  # Inconsistent placeholder on a named team.
        for code in (None, "", "  ", "tBa", " b "):
            self.game["away"]["abbr"] = code
            with self.subTest(code=code):
                report = self.check()
                self.assertEqual(report["unresolved_pairings"], 0)
                self.assertEqual(report["unresolved_codes"], 1)
                self.assertEqual(report["unresolved_codes_upcoming_7d"], 1)
                self.assertEqual(report["upcoming_7d"], 1)
        self.game["away"]["abbr"] = None
        self.game["start"] = "2026-09-01T06:00Z"
        self.assertEqual(self.check()["unresolved_codes_overdue"], 1)
        self.game["completed"] = True
        self.game["away"]["score"] = self.game["home"]["score"] = 0
        report = self.check()
        self.assertEqual(report["unresolved_codes_finals"], 1)
        self.assertEqual(report["weekly_finals"], 1)
        self.assertEqual(report["unresolved_codes_overdue"], 0)

    def test_two_pending_sides_count_once_even_outside_seven_days(self):
        for side in ("away", "home"):
            self.game[side] = dict(name="TBD", key=None, abbr="TBD")
        for start, expected in (("12:00:00", 1), ("12:00:00.000001", 0)):
            self.game["start"] = f"2026-09-08T{start}Z"
            report = self.check()
            self.assertEqual(report["unresolved_pairings"], 1)
            self.assertEqual(report["unresolved_codes"], 1)
            self.assertEqual(report["unresolved_codes_upcoming_7d"], expected)
            self.assertEqual(report["upcoming"], 1)

    def test_quality(self):
        self.assertEqual(self.check()["unresolved_pairings"],0)
        self.game["home"]["key"]=None
        self.game.update(timeTbd=True,start=None)
        self.week["generatedAt"]="2026-08-30T11:00Z"
        self.assertEqual(self.check(), dict(
            unresolved_codes=0, unresolved_codes_upcoming_7d=0,
            unresolved_codes_overdue=0, unresolved_codes_finals=0,
            unresolved_pairings=1, events=1, unconfirmed=1, older_than_24h=True,
            weekly_finals=0, first_six_hours=0, overdue=0, upcoming=0,
            upcoming_7d=0, stale_upcoming_7d=0, expiring_upcoming_7d=0,
            stale_first_six_hours=0, early_file_before_kickoff=0,
            early_file_at_kickoff=0, early_file_after_kickoff=0,
            score_checks_next_hour=0, stale_overdue=0, overdue_file_before_kickoff=0,
            overdue_file_at_kickoff=0, overdue_file_first_six_hours=0,
            overdue_file_six_hours_or_later=0,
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

    def test_manifest_ownership_before_checking_one_week(self):
        for extra in [
            dict(week=2, games=1, ids=["123"]),
            dict(week=2, games=2, ids=["456", "456"]),
            dict(week=1, games=1, ids=["456"]),
            dict(week=True, games=1, ids=["456"]),
            dict(week=100, games=1, ids=["456"]),
        ]:
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                manifest = dict(self.manifest, weeks=self.manifest["weeks"] + [extra])
                inspect("CFB", manifest, self.week, self.now)

    def test_week_identity_is_not_coerced(self):
        for value in [True, 1.0]:
            for row in (self.week, self.game, self.manifest["weeks"][0]):
                row["week"] = value
                with self.subTest(value=value), self.assertRaises(ValueError):
                    self.check()
                row["week"] = 1
        for gid in ["１２３", "1" * 41]:
            self.game["id"] = gid
            self.manifest["weeks"][0]["ids"] = [gid]
            with self.subTest(gid=gid), self.assertRaises(ValueError):
                self.check()

    def test_season_coverage_and_age_use_one_clock(self):
        manifest = dict(season=2026, weeks=[])
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            weeks = folder / "weeks"
            weeks.mkdir()
            for n, age, hours in [(3, 24, [2, 169]), (0, 25, [168, 0, -6])]:
                games = [
                    dict(self.game, id=str(n * 10 + i), week=n,
                         start=(self.now + timedelta(hours=h)).isoformat())
                    for i, h in enumerate(hours)
                ]
                manifest["weeks"].append(dict(week=n, games=len(games), ids=[g["id"] for g in games]))
                week = dict(self.week, week=n, weekGames=games,
                            generatedAt=(self.now - timedelta(hours=age)).isoformat())
                (weeks / f"{n}.json").write_text(json.dumps(week))
            (weeks / "1.json").write_text("unlisted file must never be parsed")
            report = inspect_season("CFB", manifest, folder, self.now)
            self.assertEqual(report, dict(
                weeks=2, events=5, unlisted_files=1, internal_gaps=1, stale_weeks=1,
                upcoming=3, upcoming_7d=2, stale_upcoming_7d=1, first_six_hours=1,
                expiring_upcoming_7d=1, stale_first_six_hours=1,
                early_file_before_kickoff=1, early_file_at_kickoff=0,
                early_file_after_kickoff=0, score_checks_next_hour=0,
                overdue=1, stale_overdue=1, overdue_file_before_kickoff=1, weekly_finals=0, unconfirmed=0,
                overdue_file_at_kickoff=0, overdue_file_first_six_hours=0,
                overdue_file_six_hours_or_later=0,
                unresolved_pairings=0, unresolved_codes=0, unresolved_codes_upcoming_7d=0,
                unresolved_codes_overdue=0, unresolved_codes_finals=0,
            ))
            (weeks / "0.json").write_text((weeks / "3.json").read_text())
            with self.assertRaises(ValueError):
                inspect_season("CFB", manifest, folder, self.now)

    def test_early_file_timing_and_next_hour_boundaries(self):
        # The file is one hour old. A running score cannot remove a reminder.
        self.game["away"]["score"] = 7
        self.game["home"]["score"] = 3
        for elapsed, micros, timing, due in [
            (0, 0, "before", 0),
            (1, -1, "before", 0),
            (1, 0, "at", 0),
            (1, 1, "after", 0),
            (5, -1, "after", 0),
            (5, 0, "after", 1),
            (6, -1, "after", 1),
            (6, 0, None, 0),
        ]:
            with self.subTest(elapsed=elapsed, micros=micros):
                start = self.now - timedelta(hours=elapsed, microseconds=micros)
                self.game["start"] = start.isoformat()
                report = self.check()
                self.assertEqual(report["score_checks_next_hour"], due)
                self.assertEqual(report["first_six_hours"], int(timing is not None))
                for key in ("before", "at", "after"):
                    self.assertEqual(report[f"early_file_{key}_kickoff"], int(timing == key))
        self.game["completed"] = True
        self.game["start"] = (self.now - timedelta(hours=5)).isoformat()
        self.assertEqual(self.check()["score_checks_next_hour"], 0)

    def test_freshness_risk_does_not_double_count_stale_starts(self):
        for hours, micros, expiring in [(23, 0, 0), (23, 1, 1), (168, 0, 1), (168, 1, 0)]:
            self.game["start"] = (self.now + timedelta(hours=hours, microseconds=micros)).isoformat()
            with self.subTest(hours=hours, micros=micros):
                self.assertEqual(self.check()["expiring_upcoming_7d"], expiring)
        self.week["generatedAt"] = (self.now - timedelta(days=1, microseconds=1)).isoformat()
        self.game["start"] = (self.now + timedelta(hours=1)).isoformat()
        report = self.check()
        self.assertEqual((report["stale_upcoming_7d"], report["expiring_upcoming_7d"]), (1, 0))
        self.game["start"] = (self.now - timedelta(hours=5)).isoformat()
        report = self.check()
        self.assertEqual((report["stale_first_six_hours"], report["score_checks_next_hour"]), (1, 1))

    def test_recent_week_can_still_precede_an_overdue_kickoff(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "weeks").mkdir()
            start = self.now - timedelta(hours=6)
            self.game["start"] = start.isoformat()
            for offset in (-1, 0, 1):
                self.week["generatedAt"] = (start + timedelta(microseconds=offset)).isoformat()
                (folder / "weeks/1.json").write_text(json.dumps(self.week))
                report = inspect_season("CFB", self.manifest, folder, self.now)
                self.assertEqual((report["stale_overdue"], report["overdue"]), (0, 1))
                self.assertEqual(report["overdue_file_before_kickoff"], int(offset < 0))

    def test_season_cli_rejects_partial_files_without_leaking_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            manifest = folder / "season.json"
            manifest.write_text(json.dumps(self.manifest))
            weeks = folder / "weeks"
            weeks.mkdir()
            cmd = [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
                   "NFL", manifest]
            def run():
                return subprocess.run(cmd, capture_output=True, text=True)

            missing = run()
            self.assertNotEqual(missing.returncode, 0)
            self.assertFalse(missing.stdout)
            now = datetime.now(timezone.utc)
            game = dict(id="2026_01_A_B", away="Alpha", home="Beta",
                        awayScore=None, homeScore=None, start=(now + timedelta(days=1)).isoformat())
            week = dict(season=2026, week=1, generatedAt=now.isoformat(),
                        schedule=dict(week=1, games=[game]))
            path = weeks / "1.json"
            path.write_text(json.dumps(week))
            fresh = run()
            self.assertEqual(fresh.returncode, 0)
            self.assertIn("'upcoming_7d': 1", fresh.stdout)
            game["id"] = "2026_01_PRIVATE_PRIVATE"
            path.write_text(json.dumps(week))
            repeated = run()
            self.assertNotEqual(repeated.returncode, 0)
            self.assertIn("'unresolved_codes_upcoming_7d': 1", repeated.stdout)
            self.assertNotIn("PRIVATE", repeated.stdout + repeated.stderr)
            game["id"] = "2026_01_A_B"
            game["start"] = (now - timedelta(hours=5, minutes=15)).isoformat()
            week["generatedAt"] = (now - timedelta(hours=7)).isoformat()
            path.write_text(json.dumps(week))
            early = run()
            self.assertEqual(early.returncode, 0)
            self.assertIn("'early_file_before_kickoff': 1", early.stdout)
            self.assertIn("'score_checks_next_hour': 1", early.stdout)
            self.assertNotIn(game["start"], early.stdout + early.stderr)
            game["start"] = (now + timedelta(days=1)).isoformat()
            week["generatedAt"] = (now - timedelta(days=2)).isoformat()
            path.write_text(json.dumps(week))
            stale = run()
            self.assertNotEqual(stale.returncode, 0)
            self.assertIn("'stale_upcoming_7d': 1", stale.stdout)
            week["schedule"]["week"] = True
            path.write_text(json.dumps(week))
            invalid = run()
            self.assertNotEqual(invalid.returncode, 0)
            self.assertFalse(invalid.stdout)
            for result in (missing, fresh, early, stale, invalid):
                for token in (tmp, "2026_01_A_B", "Alpha"):
                    self.assertNotIn(token, result.stdout + result.stderr)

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

    def test_college_final_requires_consistent_status_when_supplied(self):
        self.game.update(start="2026-09-01T04:00Z", completed=True)
        self.game["away"]["score"] = 0
        self.game["home"]["score"] = 7
        for status in ("STATUS_SCHEDULED", "STATUS_IN_PROGRESS", "STATUS_CANCELED",
                       "STATUS_POSTPONED", "STATUS_FINAL ", "unknown", None, "", True, []):
            self.game["status"] = status
            with self.subTest(status=status), self.assertRaises(SourceFormatError):
                self.check()
        self.game["status"] = "STATUS_FINAL"
        self.assertEqual(self.check()["weekly_finals"], 1)
        self.game["completed"] = False
        with self.assertRaises(SourceFormatError):
            self.check()
        self.game["status"] = "STATUS_IN_PROGRESS"
        self.assertEqual(self.check()["weekly_finals"], 0)
        self.assertEqual(self.check()["overdue"], 1)

    def test_final_status_cannot_supply_missing_completion_or_scores(self):
        self.game.update(start="2026-09-01T04:00Z", status="STATUS_FINAL")
        del self.game["completed"]
        with self.assertRaises(ValueError):
            self.check()
        self.game["completed"] = True
        with self.assertRaises(ValueError):
            self.check()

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
            del self.game["away"]["abbr"]
            missing = run()
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn("'unresolved_codes': 1", missing.stdout)
            self.assertIn("Review required", missing.stderr)
            self.assertNotIn("Alpha", missing.stdout + missing.stderr)
            self.game["away"]["abbr"] = "A"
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
