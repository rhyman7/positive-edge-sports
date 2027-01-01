"""Synthetic football weeks for the optional local preflight queue."""

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from preflight import SourceFormatError, WeeklyEvidence, inspect, inspect_season, utc, weekly_event_changes
from season import schedules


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
                away=dict(key=f"A-{week}-{i}", abbr="A", name="Fixture visitors"),
                home=dict(key=f"B-{week}-{i}", abbr="B", name="Fixture hosts"),
            ))
        self.manifest["weeks"].append(dict(
            week=week, games=len(games), ids=[game["id"] for game in games],
        ))
        source = dict(season=2026, week=week, weekGames=games,
                      generatedAt=(self.now - age).isoformat())
        (self.folder / f"weeks/{week}.json").write_text(json.dumps(source))

    def report(self):
        return inspect_season("CFB", self.manifest, self.folder, self.now, recheck=True)

    def save_previous(self):
        target = self.folder / "previous"
        shutil.copytree(self.folder / "weeks", target / "weeks")
        path = target / "season.json"
        path.write_text(json.dumps(self.manifest))
        return path, self.now - timedelta(hours=1)

    def test_repeated_team_key_at_same_instant_in_one_week_rejects_both_finals(self):
        hour = timedelta(hours=1)
        self.add(0, hour, [-8 * hour, -8 * hour])
        path = self.folder / "weeks/0.json"
        week = json.loads(path.read_text())
        first, other = week["weekGames"]
        for game in (first, other):
            game["completed"] = True
            game["away"]["score"], game["home"]["score"] = 3, 10
        # Same abbreviations and labels alone cannot identify a school.
        self.assertEqual(inspect("CFB", self.manifest, week, self.now)["weekly_finals"], 2)
        other["home"].update(key=first["away"]["key"], name="New label", abbr="C")
        with self.assertRaisesRegex(SourceFormatError, "^Overlapping college kickoffs$"):
            inspect("CFB", self.manifest, week, self.now)
        path.write_text(json.dumps(week))
        with self.assertRaisesRegex(SourceFormatError, "^Overlapping college kickoffs$"):
            schedules(self.folder, "cfb", self.manifest, self.now)

    def test_cross_week_collision_checks_each_snapshot_before_comparing(self):
        hour = timedelta(hours=1)
        for number in (0, 1):
            self.add(number, 2 * hour, [hour])
        path = self.folder / "weeks/1.json"
        week = json.loads(path.read_text())
        other, = week["weekGames"]
        other["start"] = "2026-09-01T09:00:00-04:00"
        first, = json.loads((self.folder / "weeks/0.json").read_text())["weekGames"]
        other["home"].update(key=first["away"]["key"], abbr=None)
        other["away"] = dict(key=None, name="TBD", abbr="TBD")
        path.write_text(json.dumps(week))
        for _ in range(2):
            self.manifest["weeks"].reverse()
            with self.assertRaisesRegex(SourceFormatError, "^Overlapping college kickoffs$"):
                self.report()
        previous = self.save_previous()
        other["start"] = "2026-09-01T13:00:00.000001Z"
        path.write_text(json.dumps(week))
        self.assertEqual(self.report()["upcoming_7d"], 2)
        with self.assertRaisesRegex(SourceFormatError, "^Overlapping college kickoffs$"):
            inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)

    def test_missing_keys_and_pending_times_do_not_assign_teams(self):
        hour = timedelta(hours=1)
        self.add(1, hour, [hour, hour, None])
        path = self.folder / "weeks/1.json"
        week = json.loads(path.read_text())
        first, other, untimed = week["weekGames"]
        for game in (first, other):
            game["away"] = dict(key=None, name="TBD", abbr="TBD")
        untimed["home"] = first["home"].copy()
        untimed["start"] = first["start"]
        report = inspect("CFB", self.manifest, week, self.now)
        self.assertEqual((report["upcoming_7d"], report["unconfirmed"]), (2, 1))
        for missing in (None, "", " TBA ", "tbd"):
            first["home"]["key"] = other["home"]["key"] = missing
            with self.subTest(key=missing):
                self.assertEqual(inspect("CFB", self.manifest, week, self.now)["upcoming_7d"], 2)

    def test_college_collision_cli_has_no_partial_summary_or_source_values(self):
        self.now = datetime.now(timezone.utc)
        hour = timedelta(hours=1)
        self.add(1, hour, [hour, hour])
        path = self.folder / "weeks/1.json"
        week = json.loads(path.read_text())
        first, other = week["weekGames"]
        first["home"]["key"] = other["home"]["key"] = "Private fixture"
        path.write_text(json.dumps(week))
        manifest = self.folder / "season.json"
        manifest.write_text(json.dumps(self.manifest))
        for option in (path, "--recheck"):
            result = subprocess.run(
                [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
                 "CFB", manifest, option], capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(result.stdout)
            self.assertEqual(result.stderr.strip(), "Rejected weekly input. Overlapping college kickoffs.")

    def test_moved_final_needs_both_week_files_to_advance(self):
        self.now = datetime.now(timezone.utc)
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(0, 9 * hour, [-8 * hour, hour])
        self.add(1, 2 * hour, [hour])
        previous, then = self.save_previous()
        current = self.folder / "season.json"
        paths = [self.folder / f"weeks/{w}.json" for w in (0, 1)]
        origin, destination = [json.loads(path.read_text()) for path in paths]
        game = origin["weekGames"].pop(0)
        game.update(week=1, completed=True)
        game["away"]["score"], game["home"]["score"] = 0, 7
        destination["weekGames"].append(game)
        for entry, week in zip(self.manifest["weeks"], (origin, destination)):
            entry.update(games=len(week["weekGames"]), ids=[g["id"] for g in week["weekGames"]])
        current.write_text(json.dumps(self.manifest))
        for left, right, before, after, flagged in [
            (hour, 2 * hour, "newer", "unchanged", [1]),
            (hour, 2 * hour + tick, "newer", "older", [1]),
            (9 * hour, hour, "unchanged", "newer", [0]),
            (9 * hour + tick, 2 * hour, "older", "unchanged", [0, 1]),
            (9 * hour - tick, 2 * hour - tick, "newer", "newer", []),
        ]:
            for path, week, age in zip(paths, (origin, destination), (left, right)):
                week["generatedAt"] = (self.now - age).astimezone(timezone(-5 * hour)).isoformat()
                path.write_text(json.dumps(week))
            result = subprocess.run(
                [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
                 "CFB", current, "--recheck", "--compare", previous, then.isoformat()],
                capture_output=True, text=True,
            )
            with self.subTest(origin=before, destination=after):
                self.assertEqual(result.returncode, int(bool(flagged)))
                if flagged:
                    self.assertIn("week moves", result.stderr)
                for token in ("Fixture", "10000", str(previous), then.isoformat(), game["start"]):
                    self.assertNotIn(token, result.stdout + result.stderr)
                report = json.loads(result.stdout)
                self.assertEqual(report["previous_overdue"]["changes"], {"new_weekly_score": 1})
                self.assertEqual(report["final_changes"]["arrivals"], [dict(
                    previous_week=0, week=1, previous_state="overdue",
                    file_time="newer", destination_file_time=after,
                    first_six_hours=int(right > 2 * hour), six_hours_or_later=int(right <= 2 * hour),
                )])
                self.assertEqual(report["new_listings"]["total"], 0)
                self.assertEqual(report["week_moves"], dict(
                    total=1, review_weeks=flagged, moves=[dict(
                        previous_week=0, week=1, origin_file_time=before,
                        destination_file_time=after, counts={"weekly_finals": 1},
                    )],
                ))

    def test_new_destination_has_no_prior_clock_but_departure_still_needs_review(self):
        hour = timedelta(hours=1)
        self.add(0, 2 * hour, [hour, 200 * hour])
        previous = self.save_previous()
        origin = self.folder / "weeks/0.json"
        week = json.loads(origin.read_text())
        moved = week["weekGames"].pop()
        moved["week"] = 1
        self.manifest["weeks"][0].update(games=1, ids=[week["weekGames"][0]["id"]])
        self.manifest["weeks"].append(dict(week=1, games=1, ids=[moved["id"]]))
        destination = dict(week, week=1, weekGames=[moved], generatedAt=self.now.isoformat())
        (self.folder / "weeks/1.json").write_text(json.dumps(destination))
        for age, flagged in ((2 * hour, [0]), (hour, [])):
            week["generatedAt"] = (self.now - age).isoformat()
            origin.write_text(json.dumps(week))
            report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
            moves = report["week_moves"]
            self.assertEqual(moves["review_weeks"], flagged)
            self.assertEqual(moves["moves"][0]["destination_file_time"], "new_week")
            self.assertEqual(moves["moves"][0]["counts"], {"later": 1})
            self.assertEqual(report["new_listings"]["total"], 0)
        self.assertNotIn("week_moves", self.report())

    def test_moved_listings_can_get_older_even_when_both_weeks_advance(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(0, 2 * hour, [hour, None, -8 * hour, 200 * hour])
        self.add(1, 5 * hour, [hour])
        previous = self.save_previous()
        paths = [self.folder / f"weeks/{w}.json" for w in (0, 1)]
        a, b = [json.loads(path.read_text()) for path in paths]
        a["generatedAt"] = self.now.isoformat()
        moved = a["weekGames"][1:]
        del a["weekGames"][1:]
        for game in moved:
            game["week"] = 1
        moved[1].update(completed=True)
        moved[1]["away"]["score"], moved[1]["home"]["score"] = 0, 7
        moved[2]["start"] = (self.now + 201 * hour).isoformat()
        b["weekGames"].extend(moved)
        for entry, week in zip(self.manifest["weeks"], [a, b]):
            entry.update(games=len(week["weekGames"]), ids=[g["id"] for g in week["weekGames"]])
        paths[0].write_text(json.dumps(a))
        for delta, direction, n in [(-tick, "older", 3), (timedelta(), "unchanged", 2), (tick, None, 0)]:
            b["generatedAt"] = (self.now - 2 * hour + delta).astimezone(timezone(-5 * hour)).isoformat()
            paths[1].write_text(json.dumps(b))
            report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
            moves = report["week_moves"]
            self.assertEqual(moves["total"], 3)
            self.assertEqual(moves["review_weeks"], [0, 1] if n else [])
            self.assertEqual(moves.get("warnings", []), [dict(
                previous_week=0, week=1, file_time=direction, games=n, matchup=1, scores=1,
            )] if n else [])
            self.assertNotIn("Fixture", str(moves))

    def test_swapped_week_ids_cannot_cancel_when_totals_are_unchanged(self):
        hour = timedelta(hours=1)
        self.add(0, 3 * hour, [hour, 200 * hour, None])
        self.add(1, 3 * hour, [-hour, -7 * hour, 2 * hour])
        previous = self.save_previous()
        paths = [self.folder / f"weeks/{w}.json" for w in (0, 1)]
        a, b = [json.loads(path.read_text()) for path in paths]
        a["weekGames"], b["weekGames"] = b["weekGames"], a["weekGames"]
        for entry, week, path in zip(self.manifest["weeks"], (a, b), paths):
            for game in week["weekGames"]:
                game["week"] = week["week"]
            entry["ids"] = [g["id"] for g in week["weekGames"]]
            path.write_text(json.dumps(week))
        report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
        self.assertEqual(report["week_moves"], dict(total=6, review_weeks=[0, 1], moves=[
            dict(previous_week=0, week=1, origin_file_time="unchanged", destination_file_time="unchanged",
                 counts=dict(upcoming_7d=1, later=1, untimed=1)),
            dict(previous_week=1, week=0, origin_file_time="unchanged", destination_file_time="unchanged",
                 counts=dict(first_six_hours=1, overdue=1, upcoming_7d=1)),
        ]))

    def test_new_ids_partition_all_current_states_without_counting_returning_ids(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(0, 2 * hour, [hour])
        previous = self.save_previous()
        self.add(2, 25 * hour, [168 * hour, 168 * hour + tick, None])
        self.add(1, timedelta(0), [-8 * hour, -6 * hour, -6 * hour + tick, timedelta(0), tick])
        path = self.folder / "weeks/1.json"
        week = json.loads(path.read_text())
        final = week["weekGames"][0]
        final.update(completed=True)
        final["away"]["score"], final["home"]["score"] = 0, 7
        path.write_text(json.dumps(week))
        report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
        early = dict(weekly_finals=1, overdue=1, first_six_hours=2, upcoming_7d=1)
        late = dict(upcoming_7d=1, later=1, untimed=1)
        self.assertEqual(report["new_listings"], dict(
            total=8, counts={**early, **late, "upcoming_7d": 2},
            review_weeks=[1], weeks=[
                dict(week=1, counts=early, file_time="new_week", stale=False),
                dict(week=2, counts=late, file_time="new_week", stale=True),
            ],
        ))
        self.assertEqual(report["schedule_7d"]["current_only"], {"new_listing": 2})
        self.assertEqual(report["final_changes"]["current_only"], {"new_listing": 1})

    def test_new_listing_summary_must_reconcile_before_output(self):
        hour = timedelta(hours=1)
        self.add(0, 2 * hour, [hour])
        previous = self.save_previous()
        self.add(1, hour, [hour])
        for total, counts in [(0, {"upcoming_7d": 1}), (1, {}), (1, {"upcoming_7d": 1, "weekly_finals": 1})]:
            with patch("preflight._new_listings", return_value=dict(total=total, counts=counts)):
                with self.assertRaisesRegex(ValueError, "Incomplete new listing comparison"):
                    inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)

    def test_compare_flags_first_observation_after_kickoff_and_unchanged_file_time(self):
        self.now = datetime.now(timezone.utc)
        hour = timedelta(hours=1)
        self.add(1, 2 * hour, [hour])
        previous, then = self.save_previous()
        current = self.folder / "season.json"
        for delay, age, direction, code in [
            (-hour, hour, "newer", 1), (170 * hour, 3 * hour, "older", 1),
            (hour, 2 * hour, "unchanged", 1), (hour, hour, "newer", 0),
        ]:
            self.manifest["weeks"].clear()
            self.add(1, age, [hour, delay])
            current.write_text(json.dumps(self.manifest))
            result = subprocess.run(
                [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
                 "CFB", current, "--recheck", "--compare", previous, then.isoformat()],
                capture_output=True, text=True,
            )
            with self.subTest(direction=direction, delay=delay):
                self.assertEqual(result.returncode, code)
                if code:
                    self.assertIn("new listings", result.stderr)
                for token in ("Fixture", "10101", str(previous), then.isoformat()):
                    self.assertNotIn(token, result.stdout + result.stderr)
                additions = json.loads(result.stdout)["new_listings"]
                self.assertEqual(additions["weeks"][0]["file_time"], direction)
                self.assertEqual(additions["review_weeks"], [1] if code else [])

    def test_schedule_age_and_file_direction_are_independent(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        # Earlier check is one hour before self.now.
        for week, age in enumerate([25 * hour, 25 * hour + tick, 26 * hour,
                                    24 * hour, 2 * hour, 25 * hour]):
            self.add(week, age, [hour])
        previous = self.save_previous()
        for week, age in [(1, 24 * hour), (4, 3 * hour), (5, 24 * hour + tick)]:
            path = self.folder / f"weeks/{week}.json"
            data = json.loads(path.read_text())
            data["generatedAt"] = (self.now - age).isoformat()
            path.write_text(json.dumps(data))
        report = inspect_season("CFB", self.manifest, self.folder, self.now,
                                recheck=True, previous=previous)
        self.assertEqual(report.pop("schedule_7d"), dict(
            previous=6, current=6, previous_only={}, current_only={}, stale_current_only={},
            boundary_file_times={}, older_file_weeks=[4],
            shared=dict(became_stale=2, still_stale=1, became_recent=1, still_recent=2),
            file_times=dict(
                became_stale=dict(unchanged=1, newer=1), still_stale=dict(unchanged=1),
                became_recent=dict(newer=1), still_recent=dict(unchanged=1, older=1),
            ),
        ))
        self.assertEqual(report.pop("current_overdue"), dict(overdue=0, counts={}, weeks=[]))
        self.assertEqual(report.pop("previous_overdue"), dict(overdue=0, changes={}, weeks=[]))
        self.assertEqual(report.pop("previous_early"), dict(
            first_six_hours=0, changes={}, file_times={}, weeks=[],
        ))
        self.assertEqual(report.pop("final_changes")["previous"], 0)
        self.assertEqual(report.pop("previous_outside_7d"), dict(
            later={}, untimed={}, assigned_times=[], missing_by_week=[], older_file_weeks=[], review_weeks=[],
        ))
        self.assertEqual(report.pop("week_moves"), dict(total=0, moves=[], review_weeks=[]))
        self.assertEqual(report.pop("new_listings"), dict(total=0, counts={}, weeks=[], review_weeks=[]))
        self.assertEqual(report.pop("team_mapping_changes"), dict(games=0, sides={}, review_weeks=[]))
        self.assertEqual(report, self.report())

    def test_previous_season_partitions_every_listing_before_reporting(self):
        hour = timedelta(hours=1)
        self.add(0, 2 * hour, [-9 * hour, -7 * hour, -hour, 167 * hour, 168 * hour, None])
        path = self.folder / "weeks/0.json"
        week = json.loads(path.read_text())
        final = week["weekGames"][0]
        final.update(completed=True, status="STATUS_FINAL")
        final["away"]["score"], final["home"]["score"] = 7, 0
        path.write_text(json.dumps(week))
        previous = self.save_previous()

        def compare():
            return inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)

        report = compare()
        outside = report["previous_outside_7d"]
        self.assertEqual([
            report["previous_overdue"]["overdue"], report["previous_early"]["first_six_hours"],
            report["final_changes"]["previous"], report["schedule_7d"]["previous"],
            outside["later"]["entered_window"], outside["untimed"]["still_untimed"],
        ], [1] * 6)
        with patch("preflight._compare_outside_window", return_value=dict(outside, later={})):
            with self.assertRaisesRegex(ValueError, "Incomplete previous season comparison"):
                compare()

    def test_compare_catches_missing_last_week_even_with_a_clean_current_season(self):
        self.now = datetime.now(timezone.utc)
        hour = timedelta(hours=1)
        self.add(0, 2 * hour, [hour])
        self.add(1, 2 * hour, [169 * hour, None])
        previous, then = self.save_previous()
        self.manifest["weeks"].pop()
        (self.folder / "weeks/1.json").unlink()
        current = self.folder / "season.json"
        current.write_text(json.dumps(self.manifest))
        args = [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
                "CFB", current, "--recheck"]
        plain = subprocess.run(args, capture_output=True, text=True, check=True)
        self.assertNotIn("previous_outside_7d", json.loads(plain.stdout))
        result = subprocess.run([*args, "--compare", previous, then.isoformat()],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("later or untimed", result.stderr)
        for token in ("Fixture", "10100", str(previous), then.isoformat()):
            self.assertNotIn(token, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["internal_gaps"], 0)
        self.assertEqual(report["schedule_7d"]["shared"], {"still_recent": 1})
        self.assertEqual(report["previous_outside_7d"], dict(
            later={"missing_listing": 1}, untimed={"missing_listing": 1},
            assigned_times=[], missing_by_week=[dict(week=1, games=2)], older_file_weeks=[], review_weeks=[1],
        ))

    def test_later_starts_reconcile_by_identity_across_window_and_week_changes(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(0, 2 * hour, [167 * hour, 167 * hour + tick, 168 * hour,
                              168 * hour + tick, *([200 * hour] * 5), None, None])
        previous = self.save_previous()
        path = self.folder / "weeks/0.json"
        source = json.loads(path.read_text())
        games = source["weekGames"]
        games[3]["start"] = (self.now + 168 * hour + tick).astimezone(timezone(hour)).isoformat()
        games[4]["start"] = (self.now + 200 * hour + tick).isoformat()
        games[5]["away"], games[5]["home"] = games[5]["home"], games[5]["away"]
        games[6]["timeTbd"] = True
        games[7]["id"] = "88888"
        games[8]["away"].pop("abbr")
        games[9].update(timeTbd=False, start=(self.now + 200 * hour).isoformat())
        for game in games:
            game["week"] = 2
        source["week"] = 2
        self.manifest["weeks"][0].update(week=2, ids=[g["id"] for g in games])
        path.rename(self.folder / "weeks/2.json").write_text(json.dumps(source))
        report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
        self.assertEqual(report["schedule_7d"]["previous"], 1)
        self.assertEqual(report["previous_outside_7d"], dict(
            later=dict(entered_window=2, still_later=1, changed_matchup=2, time_removed=1,
                       missing_listing=1, unresolved_codes=1),
            untimed=dict(time_assigned=1, still_untimed=1),
            assigned_times=[dict(previous_week=0, week=2, file_time="unchanged",
                                 destination_file_time="new_week", counts={"later": 1})],
            missing_by_week=[dict(week=0, games=1)], older_file_weeks=[], review_weeks=[0, 2],
        ))

    def test_cli_flags_late_kickoffs_and_assignments_without_a_newer_file(self):
        self.now = datetime.now(timezone.utc)
        hour = timedelta(hours=1)
        self.add(1, 2 * hour, [None])
        previous, then = self.save_previous()
        current = self.folder / "season.json"
        current.write_text(json.dumps(self.manifest))
        path = self.folder / "weeks/1.json"
        week = json.loads(path.read_text())
        for start, age, direction, state, code in [
            (200, 1, "newer", "later", 0),
            (200, 2, "unchanged", "later", 1),
            (200, 3, "older", "later", 1),
            (-1, 1, "newer", "first_six_hours", 1),
        ]:
            week["generatedAt"] = (self.now - age * hour).astimezone(timezone(-5 * hour)).isoformat()
            week["weekGames"][0].update(timeTbd=False, start=(self.now + start * hour).isoformat())
            path.write_text(json.dumps(week))
            args = [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
                    "CFB", current, "--recheck"]
            plain = subprocess.run(args, capture_output=True, text=True, check=True)
            result = subprocess.run([*args, "--compare", previous, then.isoformat()],
                                    capture_output=True, text=True)
            with self.subTest(direction=direction, start=start):
                self.assertEqual(result.returncode, code)
                self.assertNotIn("previous_outside_7d", json.loads(plain.stdout))
                if code:
                    self.assertIn("assigned kickoffs", result.stderr)
                for token in ("Fixture", "10100", str(previous), then.isoformat()):
                    self.assertNotIn(token, result.stdout + result.stderr)
                outside = json.loads(result.stdout)["previous_outside_7d"]
                self.assertEqual(outside["review_weeks"], [1] if code else [])
                self.assertEqual(outside["assigned_times"], [
                    dict(previous_week=1, week=1, file_time=direction,
                         destination_file_time=direction, counts={state: 1})
                ])

    def test_assigned_times_partition_starts_without_linking_revised_teams(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(0, 2 * hour, [None] * 12)
        previous = self.save_previous()
        path = self.folder / "weeks/0.json"
        week = json.loads(path.read_text())
        week["generatedAt"] = self.now.isoformat()
        games = week["weekGames"]
        starts = [-8 * hour, -6 * hour, -6 * hour + tick, timedelta(0),
                  tick, 168 * hour, 168 * hour + tick, hour, hour, hour, hour]
        for game, start in zip(games, starts):
            game.update(timeTbd=False, start=(self.now + start).isoformat())
        games[0].update(completed=True)
        games[0]["away"]["score"], games[0]["home"]["score"] = 0, 7
        games[7]["away"]["key"] = "changed"
        games[8]["home"].pop("abbr")
        games[9]["away"], games[9]["home"] = games[9]["home"], games[9]["away"]
        games[10]["id"] = "88888"
        self.manifest["weeks"][0]["ids"] = [g["id"] for g in games]
        path.write_text(json.dumps(week))
        report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
        outside = report["previous_outside_7d"]
        self.assertEqual(outside["untimed"], dict(
            time_assigned=7, still_untimed=1, missing_listing=1, changed_mapping=1,
            changed_matchup=1, unresolved_codes=1,
        ))
        self.assertEqual(outside["assigned_times"], [
            dict(previous_week=0, week=0, file_time="newer", destination_file_time="newer",
                 counts=dict(weekly_finals=1, overdue=1, first_six_hours=2, upcoming_7d=2, later=1))
        ])
        self.assertEqual(report["new_listings"]["total"], 1)
        self.assertEqual(report["final_changes"]["current_only"], {"changed_matchup": 1})
        with patch("preflight._compare_outside_window", return_value=dict(outside, assigned_times=[])):
            with self.assertRaisesRegex(ValueError, "Incomplete assigned kickoff"):
                inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)

    def test_assignment_moving_weeks_checks_both_file_clocks(self):
        hour = timedelta(hours=1)
        self.add(0, 4 * hour, [None, 200 * hour])
        self.add(1, 2 * hour, [200 * hour])
        previous = self.save_previous()
        a, b = [self.folder / f"weeks/{w}.json" for w in (0, 1)]
        old, new = json.loads(a.read_text()), json.loads(b.read_text())
        game = old["weekGames"].pop(0)
        game.update(week=1, timeTbd=False, start=(self.now + 201 * hour).isoformat())
        new["weekGames"].append(game)
        for entry, source in zip(self.manifest["weeks"], (old, new)):
            entry.update(games=len(source["weekGames"]), ids=[g["id"] for g in source["weekGames"]])
        a.write_text(json.dumps(old))
        for age, direction in ((1, "newer"), (2, "unchanged"), (3, "older")):
            new["generatedAt"] = (self.now - age * hour).isoformat()
            b.write_text(json.dumps(new))
            report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
            outside = report["previous_outside_7d"]
            self.assertEqual(outside["assigned_times"], [
                dict(previous_week=0, week=1, file_time="newer",
                     destination_file_time=direction, counts={"later": 1})
            ])
            self.assertEqual(outside["review_weeks"], [] if age == 1 else [0, 1])

    def test_nfl_pending_wall_time_cannot_hide_a_late_assignment(self):
        hour = timedelta(hours=1)
        self.manifest["weeks"].append(dict(week=18, games=1))
        game = dict(id="2026_18_AA_BB", away="Fixture A", home="Fixture B",
                    awayScore=None, homeScore=None, gametime="TBD", start=self.now.isoformat())
        week = dict(season=2026, week=18, schedule=dict(week=18, games=[game]),
                    generatedAt=(self.now - 2 * hour).isoformat())
        path = self.folder / "weeks/18.json"
        path.write_text(json.dumps(week))
        previous = self.save_previous()
        game.pop("gametime")
        week["generatedAt"] = self.now.isoformat()
        path.write_text(json.dumps(week))
        report = inspect_season("NFL", self.manifest, self.folder, self.now, previous=previous)
        outside = report["previous_outside_7d"]
        self.assertEqual(outside["review_weeks"], [18])
        self.assertEqual(outside["assigned_times"][0]["counts"], {"first_six_hours": 1})

    def test_older_file_cannot_silently_supply_a_previously_missing_time(self):
        hour = timedelta(hours=1)
        self.add(0, 2 * hour, [None])
        previous = self.save_previous()
        path = self.folder / "weeks/0.json"
        source = json.loads(path.read_text())
        source["weekGames"][0].update(timeTbd=False, week=2, start=(self.now + 200 * hour).isoformat())
        self.manifest["weeks"][0]["week"] = source["week"] = 2
        target = path.rename(self.folder / "weeks/2.json")
        for age, weeks in [(1, []), (3, [0, 2])]:
            source["generatedAt"] = (self.now - age * hour).isoformat()
            target.write_text(json.dumps(source))
            report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
            outside = report["previous_outside_7d"]
            self.assertEqual(outside["untimed"], {"time_assigned": 1})
            self.assertEqual(outside["older_file_weeks"], weeks)
            self.assertEqual(outside["review_weeks"], weeks)

    def test_later_game_can_pass_through_the_entire_window_between_reviews(self):
        hour = timedelta(hours=1)
        self.add(1, 201 * hour, [timedelta(0), -hour, -hour])
        path, _ = self.save_previous()
        source = self.folder / "weeks/1.json"
        week = json.loads(source.read_text())
        week["generatedAt"] = self.now.isoformat()
        final = week["weekGames"][2]
        final.update(completed=True, status="STATUS_FINAL")
        final["away"]["score"], final["home"]["score"] = 7, 0
        source.write_text(json.dumps(week))
        report = inspect_season("CFB", self.manifest, self.folder, self.now,
                                previous=(path, self.now - 200 * hour))
        self.assertEqual(report["previous_outside_7d"]["later"], {"kickoff_reached": 3})
        self.assertEqual(report["previous_outside_7d"]["review_weeks"], [])
        self.assertEqual(report["first_six_hours"], 2)
        self.assertEqual(report["final_changes"]["current_only"], {"new_weekly_score": 1})

    def test_nfl_later_replacement_and_older_file_need_review(self):
        self.now = datetime.now(timezone.utc)
        hour = timedelta(hours=1)
        self.manifest["weeks"].append(dict(week=18, games=1))
        game = dict(id="2026_18_AA_BB", away="Fixture A", home="Fixture B",
                    awayScore=None, homeScore=None, start=(self.now + 200 * hour).isoformat())
        week = dict(season=2026, week=18, schedule=dict(week=18, games=[game]),
                    generatedAt=(self.now - 2 * hour).isoformat())
        path = self.folder / "weeks/18.json"
        path.write_text(json.dumps(week))
        previous, then = self.save_previous()
        current = self.folder / "season.json"
        current.write_text(json.dumps(self.manifest))
        for suffix, age, code in [("AA_BB", 2, 0), ("AA_BB", 3, 1), ("CC_DD", 1, 1)]:
            game["id"] = "2026_18_" + suffix
            week["generatedAt"] = (self.now - age * hour).isoformat()
            path.write_text(json.dumps(week))
            result = subprocess.run(
                [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
                 "NFL", current, "--recheck", "--compare", previous, then.isoformat()],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, code)
            self.assertNotIn("2026_18", result.stdout + result.stderr)
            outside = json.loads(result.stdout)["previous_outside_7d"]
            self.assertEqual(outside["older_file_weeks"], [18] if age == 3 else [])
            self.assertEqual(outside["review_weeks"], [18] if code else [])
            self.assertEqual(outside["later"], {"missing_listing" if age == 1 else "still_later": 1})

    def test_reconcile_both_schedule_windows_across_week_changes(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(0, 25 * hour, [timedelta(0), tick, 167 * hour, 167 * hour + tick,
                                168 * hour, 168 * hour + tick, hour, hour, hour, hour, None])
        previous = self.save_previous()
        path = self.folder / "weeks/0.json"
        week = json.loads(path.read_text())
        games = week["weekGames"]
        week["week"] = 2
        for game in games:
            game["week"] = 2
        games[2]["start"] = (self.now + 167 * hour).astimezone(timezone(hour)).isoformat()
        games[6]["id"] = "98765"
        games[7]["away"], games[7]["home"] = games[7]["home"], games[7]["away"]
        games[8]["start"] = (self.now + hour + tick).isoformat()
        games[9]["home"].pop("abbr")
        games[10].update(timeTbd=False, start=(self.now + hour).isoformat())
        self.manifest["weeks"][0].update(week=2, ids=[g["id"] for g in games])
        path.rename(self.folder / "weeks/2.json").write_text(json.dumps(week))
        report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
        schedule = report["schedule_7d"]
        self.assertEqual(schedule["previous"], 7)
        self.assertEqual(schedule["current"], report["upcoming_7d"])
        self.assertEqual(schedule["shared"], {"became_stale": 2})
        self.assertEqual(schedule["previous_only"], dict(
            kickoff_reached=1, missing_listing=1, changed_matchup=2, unresolved_codes=1,
        ))
        self.assertEqual(schedule["current_only"], dict(
            entered_window=2, new_listing=1, changed_matchup=3, unresolved_codes=1,
        ))
        self.assertEqual(schedule["stale_current_only"], schedule["current_only"])
        self.assertEqual(report["stale_upcoming_7d"], 9)
        self.assertEqual(schedule["boundary_file_times"], dict(
            first_six_hours={"unchanged": 1}, entered_window={"unchanged": 2},
        ))
        self.assertEqual(schedule["older_file_weeks"], [])

    def test_boundary_files_track_kickoff_and_window_entry_across_weeks(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        # An eight-hour interval includes two starts on either side of six hours.
        self.add(0, 9 * hour, [-8 * hour, -6 * hour, -6 * hour + tick,
                               timedelta(0), 160 * hour, 160 * hour + tick,
                               168 * hour, 168 * hour + tick])
        self.add(1, 9 * hour, [-7 * hour, -hour, 167 * hour])
        previous, _ = self.save_previous()
        source = self.folder / "weeks/0.json"
        week = json.loads(source.read_text())
        week.update(week=2, generatedAt=(self.now - 9 * hour - tick).isoformat())
        self.manifest["weeks"][0]["week"] = 2
        for game in week["weekGames"]:
            game["week"] = 2
        source.rename(self.folder / "weeks/2.json").write_text(json.dumps(week))
        source = self.folder / "weeks/1.json"
        week = json.loads(source.read_text())
        week["generatedAt"] = self.now.isoformat()
        final, running, _ = week["weekGames"]
        final.update(completed=True, status="STATUS_FINAL")
        running.update(status="STATUS_IN_PROGRESS")
        for game in (final, running):
            game["away"]["score"], game["home"]["score"] = 7, 7
        source.write_text(json.dumps(week))

        report = inspect_season("CFB", self.manifest, self.folder, self.now,
                                previous=(previous, self.now - 8 * hour))
        schedule = report["schedule_7d"]
        self.assertEqual(schedule["older_file_weeks"], [0, 2])
        self.assertEqual(schedule["previous_only"], {"kickoff_reached": 5})
        self.assertEqual(schedule["current_only"], {"entered_window": 3})
        self.assertEqual(schedule["boundary_file_times"], dict(
            overdue={"older": 1}, first_six_hours={"older": 2, "newer": 1},
            new_weekly_score={"newer": 1}, entered_window={"older": 2, "newer": 1},
        ))
        self.assertEqual(schedule["file_times"], {"still_recent": {"older": 1}})
        self.assertEqual(report["previous_early"]["first_six_hours"], 1)
        self.assertEqual(report["final_changes"]["current_only"], {"new_weekly_score": 1})

    def test_revised_games_do_not_inherit_boundary_file_times(self):
        hour = timedelta(hours=1)
        self.add(1, 2 * hour, [-hour / 2, 167.5 * hour, 167.5 * hour])
        previous = self.save_previous()
        source = self.folder / "weeks/1.json"
        week = json.loads(source.read_text())
        week["generatedAt"] = (self.now - 3 * hour).isoformat()
        moved, reversed_sides, unresolved = week["weekGames"]
        moved["start"] = (self.now - hour / 2 + timedelta(microseconds=1)).isoformat()
        reversed_sides["home"], reversed_sides["away"] = reversed_sides["away"], reversed_sides["home"]
        unresolved["away"].pop("abbr")
        source.write_text(json.dumps(week))
        result = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
        schedule = result["schedule_7d"]
        self.assertEqual(schedule["previous_only"], {"changed_matchup": 1})
        self.assertEqual(schedule["current_only"], {"changed_matchup": 1, "unresolved_codes": 1})
        self.assertEqual(schedule["boundary_file_times"], {})
        self.assertEqual(schedule["older_file_weeks"], [])

    def test_cli_catches_recent_file_regression_at_either_window_edge(self):
        hour = timedelta(hours=1)
        for shift, group in [(-0.5, "first_six_hours"), (167.5, "entered_window")]:
            with self.subTest(group=group), tempfile.TemporaryDirectory() as root:
                self.now = datetime.now(timezone.utc)
                self.folder = Path(root)
                (self.folder / "weeks").mkdir()
                self.manifest["weeks"] = []
                self.add(0, 2 * hour, [shift * hour])
                previous, then = self.save_previous()
                current = self.folder / "season.json"
                current.write_text(json.dumps(self.manifest))
                source = self.folder / "weeks/0.json"
                week = json.loads(source.read_text())
                for age, direction, code in [(3, "older", 1), (2, "unchanged", 0), (1, "newer", 0)]:
                    week["generatedAt"] = (self.now - age * hour).isoformat()
                    source.write_text(json.dumps(week))
                    result = subprocess.run(
                        [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
                         "CFB", current, "--recheck", "--compare", previous, then.isoformat()],
                        capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, code)
                    for token in ("Fixture", "10000", str(previous), week["generatedAt"]):
                        self.assertNotIn(token, result.stdout + result.stderr)
                    schedule = json.loads(result.stdout)["schedule_7d"]
                    self.assertEqual(schedule["boundary_file_times"], {group: {direction: 1}})
                    self.assertEqual(schedule["older_file_weeks"], [0] if code else [])

    def nfl_comparison(self):
        self.now = datetime.now(timezone.utc)
        hour = timedelta(hours=1)
        self.manifest["weeks"].append(dict(week=1, games=1))
        game = dict(id="2026_01_AA_BB", away="Fixture A", home="Fixture B",
                    awayScore=None, homeScore=None, start=(self.now + hour).isoformat())
        week = dict(season=2026, week=1, schedule=dict(week=1, games=[game]),
                    generatedAt=(self.now - 2 * hour).isoformat())
        source = self.folder / "weeks/1.json"
        source.write_text(json.dumps(week))
        previous, then = self.save_previous()
        current = self.folder / "season.json"
        current.write_text(json.dumps(self.manifest))

        def compare(expected):
            source.write_text(json.dumps(week))
            result = subprocess.run(
                [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
                 "NFL", current, "--recheck", "--compare", previous, then.isoformat()],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, expected)
            for token in ("Fixture", "2026_01", "AA", str(previous), then.isoformat()):
                self.assertNotIn(token, result.stdout + result.stderr)
            return json.loads(result.stdout), result.stderr

        return week, game, compare

    def test_nfl_schedule_compare_cli_warns_on_lost_listing_and_older_file(self):
        week, game, run = self.nfl_comparison()

        def compare(expected):
            return run(expected)[0]["schedule_7d"]

        hour = timedelta(hours=1)
        self.assertEqual(compare(0)["shared"], {"still_recent": 1})
        week["generatedAt"] = (self.now - 3 * hour).isoformat()
        self.assertEqual(compare(1)["file_times"], {"still_recent": {"older": 1}})
        game["id"] = "2026_01_CC_DD"
        replaced = compare(1)
        self.assertEqual(replaced["previous_only"], {"missing_listing": 1})
        self.assertEqual(replaced["current_only"], {"new_listing": 1})
        self.assertEqual(replaced["boundary_file_times"], {})
        self.assertEqual(replaced["older_file_weeks"], [])

    def test_placeholder_edits_at_same_timestamp_still_change_refresh_evidence(self):
        hour = timedelta(hours=1)
        self.add(0, hour, [hour])
        week = json.loads((self.folder / "weeks/0.json").read_text())
        school = week["weekGames"][0]["away"]
        school["key"] = None
        before = WeeklyEvidence("CFB", self.manifest, self.now).add(0, week)
        school["key"] = " TBA "
        after = WeeklyEvidence("CFB", self.manifest, self.now).add(0, week)
        self.assertNotEqual(before, after)
        changes, = weekly_event_changes(before, after)
        self.assertEqual(changes["schedule"], 1)

    def test_placeholder_key_recovery_does_not_invent_a_team_change(self):
        hour = timedelta(hours=1)
        self.add(0, 2 * hour, [hour, 2 * hour, 3 * hour])
        path = self.folder / "weeks/0.json"
        week = json.loads(path.read_text())
        restored, lost, changed = week["weekGames"]
        restored["away"]["key"] = " TBA "
        path.write_text(json.dumps(week))
        previous = self.save_previous()
        restored["away"]["key"] = "Alpha"
        lost["home"]["key"] = "tBd"
        changed["home"]["key"] = "Other school"
        path.write_text(json.dumps(week))
        report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
        self.assertEqual(report["upcoming_7d"], 3)
        self.assertEqual(report["unresolved_pairings"], 1)
        self.assertEqual(report["team_mapping_changes"], dict(
            games=1, sides={"home": 1}, review_weeks=[0]))
        self.assertEqual(report["schedule_7d"]["shared"], {"still_recent": 2})

    def test_changed_college_keys_cannot_resolve_gaps_or_confirm_unchanged_finals(self):
        hour = timedelta(hours=1)
        self.add(0, 2 * hour, [h * hour for h in (-10, -8, -4, 1, 200, 2, 3, 4)])
        path = self.folder / "weeks/0.json"
        week = json.loads(path.read_text())
        games = week["weekGames"]

        def finish(game):
            game["completed"] = True
            game["away"]["score"], game["home"]["score"] = 0, 3

        finish(games[0])
        # These starts are distinct. Use short keys to exercise an exact
        # swap, a case change, added space and a restored mapping below.
        for game in games[2:6]:
            game["away"]["key"], game["home"]["key"] = "A", "B"
        games[5]["away"]["key"] = None
        path.write_text(json.dumps(week))
        previous = self.save_previous()
        for game in games[1:3]:
            finish(game)
        games[0]["away"]["key"] = "Private replacement"
        games[1]["home"]["key"] = "Private replacement"
        games[2]["away"]["key"], games[2]["home"]["key"] = "B", "A"
        games[3]["away"]["key"] = "a"
        games[4]["home"]["key"] = "B "
        games[5]["away"]["key"] = "A"  # Restored, no conflicting value.
        games[6]["home"]["name"] = "Different display label"
        games[7]["away"].update(abbr="C", key="C")  # Already a code change.
        week.update(week=1, generatedAt=self.now.isoformat())
        for game in games:
            game["week"] = 1
        self.manifest["weeks"][0]["week"] = 1
        path.rename(self.folder / "weeks/1.json").write_text(json.dumps(week))
        report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
        self.assertEqual(report["team_mapping_changes"], dict(
            games=5, sides=dict(away=2, home=2, both=1), review_weeks=[0, 1]))
        for group in ("previous_overdue", "previous_early"):
            self.assertEqual(report[group]["changes"], {"changed_mapping": 1})
        finals = report["final_changes"]
        self.assertEqual(finals["shared"], {})
        self.assertEqual(finals["previous_only"], {"changed_mapping": 1})
        self.assertEqual(finals["current_only"], {"changed_mapping": 3})
        self.assertEqual(finals["review_weeks"], [0, 1])
        schedule = report["schedule_7d"]
        self.assertEqual(schedule["shared"], {"still_recent": 2})
        for side in ("previous_only", "current_only"):
            self.assertEqual(schedule[side], {"changed_mapping": 1, "changed_matchup": 1})
        self.assertEqual(report["previous_outside_7d"]["later"], {"changed_mapping": 1})
        self.assertEqual(report["previous_outside_7d"]["review_weeks"], [0, 1])
        self.assertNotIn("Private replacement", json.dumps(report))

    def test_cli_flags_changed_nfl_name_despite_stable_id_codes_and_kickoff(self):
        _, game, compare = self.nfl_comparison()
        game["home"] = "Fixture Replacement"
        report, error = compare(1)
        self.assertIn("team mapping", error)
        self.assertEqual(report["team_mapping_changes"], dict(
            games=1, sides={"home": 1}, review_weeks=[1]))
        self.assertEqual(report["schedule_7d"]["shared"], {})

    def test_arrivals_separate_prior_wait_from_file_timing_and_reject_lost_groups(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        # Earlier review was one hour ago. Both clocks straddle the six-hour threshold.
        self.add(0, 9 * hour, [-7 * hour, -7 * hour + tick, -6 * hour, -6 * hour + tick,
                               -hour, -hour + tick, -8 * hour, -8 * hour, None])
        previous = self.save_previous()
        path = self.folder / "weeks/0.json"
        week = json.loads(path.read_text())
        games = week["weekGames"]
        week["generatedAt"] = self.now.isoformat()
        games[6]["home"]["key"] = "Revised"
        games[7]["start"] = games[8]["start"] = (self.now - 5 * hour).isoformat()
        games[8]["timeTbd"] = False
        for game in games:
            game["completed"] = True
            game["away"]["score"], game["home"]["score"] = 10, 3
        path.write_text(json.dumps(week))

        def compare():
            return inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)

        finals = compare()["final_changes"]
        self.assertEqual(finals["current_only"], dict(new_weekly_score=6, changed_mapping=1,
                                                     changed_matchup=2))
        self.assertEqual(finals["arrivals"], [
            dict(previous_week=0, week=0, previous_state=state, file_time="newer",
                 destination_file_time="newer", first_six_hours=early, six_hours_or_later=late)
            for state, early, late in [("first_six_hours", 2, 2), ("overdue", 0, 1), ("upcoming_7d", 1, 0)]
        ])
        for field in ("file_time", "destination_file_time"):
            rows = [dict(r, **{field: "unchanged"}) for r in finals["arrivals"]]
            with patch("preflight._compare_finals", return_value=dict(finals, arrivals=rows)):
                with self.assertRaisesRegex(ValueError, "Inconsistent weekly score file times"):
                    compare()
        # Combining groups preserves total finals but misstates the overdue queue.
        for rows in ([], [dict(r, previous_state="overdue") for r in finals["arrivals"]]):
            with patch("preflight._compare_finals", return_value=dict(finals, arrivals=rows)):
                with self.assertRaisesRegex(ValueError, "Incomplete weekly score arrivals"):
                    compare()

        # Keep all prior queue counts while swapping which files were late.
        first, second, third = finals["arrivals"]
        rows = [first, dict(second, first_six_hours=1, six_hours_or_later=0),
                dict(third, first_six_hours=0, six_hours_or_later=1)]
        with patch("preflight._compare_finals", return_value=dict(finals, arrivals=rows)):
            with self.assertRaisesRegex(ValueError, "weekly score arrivals"):
                compare()

    def test_arrival_from_beyond_earlier_window_in_a_new_week(self):
        hour = timedelta(hours=1)
        self.add(1, 190 * hour, [-hour])
        path, _ = self.save_previous()
        source = self.folder / "weeks/1.json"
        week = json.loads(source.read_text())
        week.update(week=2, generatedAt=self.now.isoformat())
        self.manifest["weeks"][0]["week"] = 2
        game = week["weekGames"][0]
        game.update(week=2, completed=True)
        game["away"]["score"], game["home"]["score"] = 0, 0
        source.rename(self.folder / "weeks/2.json").write_text(json.dumps(week))
        report = inspect_season("CFB", self.manifest, self.folder, self.now,
                                previous=(path, self.now - 180 * hour))
        self.assertEqual(report["final_changes"]["arrivals"], [dict(
            previous_week=1, week=2, previous_state="later", file_time="newer",
            destination_file_time="new_week", first_six_hours=1, six_hours_or_later=0,
        )])

    def test_score_changes_and_withdrawal_offset_by_new_final(self):
        hour = timedelta(hours=1)
        self.add(0, 2 * hour, [-8 * hour] * 8)
        path = self.folder / "weeks/0.json"
        week = json.loads(path.read_text())

        def write_scores(scores):
            for game, pair in zip(week["weekGames"], scores, strict=True):
                game["completed"] = pair is not None
                game["away"]["score"], game["home"]["score"] = pair or (None, None)
            path.write_text(json.dumps(week))

        write_scores([(0, 0), (3, 7), (7, 3), (3, 7), (7, 7), (0, 0), (3, 7), None])
        previous = self.save_previous()
        week["generatedAt"] = self.now.isoformat()
        write_scores([(0, 0), (10, 7), (10, 3), (7, 7), (7, 3), (3, 3), None, (7, 3)])
        report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
        self.assertEqual(report["final_changes"], dict(
            previous=7, current=7, older_shared_file=0, review_weeks=[0],
            shared=dict(unchanged=1, winner_reversed=1, same_winner=1, became_tie=1,
                        tie_removed=1, tie_score_changed=1),
            previous_only=dict(withdrawn=1), current_only=dict(new_weekly_score=1),
            revisions=[dict(previous_week=0, week=0, file_time="newer", destination_file_time="newer",
                            counts=dict(winner_reversed=1, same_winner=1, became_tie=1,
                                        tie_removed=1, tie_score_changed=1))],
            arrivals=[dict(previous_week=0, week=0, previous_state="overdue", file_time="newer",
                           destination_file_time="newer", first_six_hours=0, six_hours_or_later=1)],
            withdrawals=[dict(previous_week=0, week=0, file_time="newer", destination_file_time="newer",
                              first_six_hours=0, overdue=1, file_timing={"six_hours_or_later": 1})],
        ))
        self.assertEqual(report["weekly_finals"], 7)
        self.assertEqual(report["overdue"], 1)
        self.assertEqual(report["previous_overdue"]["changes"], {"new_weekly_score": 1})

    def test_final_identity_changes_do_not_count_as_score_changes(self):
        hour = timedelta(hours=1)
        self.add(4, 2 * hour, [-8 * hour] * 5)
        path = self.folder / "weeks/4.json"
        week = json.loads(path.read_text())
        games = week["weekGames"]
        for game in games:
            game.update(completed=True)
            game["away"]["score"], game["home"]["score"] = 10, 3
        path.write_text(json.dumps(week))
        previous = self.save_previous()
        week.update(week=2, generatedAt=(self.now - 3 * hour).isoformat())
        for game in games:
            game.update(week=2)
        games[0]["id"] = "98765"
        games[1]["away"], games[1]["home"] = games[1]["home"], games[1]["away"]
        games[2]["start"] = (self.now - 8 * hour + timedelta(microseconds=1)).isoformat()
        games[3]["away"].pop("abbr")
        games[4]["start"] = (self.now - 8 * hour).astimezone(timezone(hour)).isoformat()
        self.manifest["weeks"][0].update(week=2, ids=[g["id"] for g in games])
        path.rename(self.folder / "weeks/2.json").write_text(json.dumps(week))
        report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
        self.assertEqual(report["final_changes"], dict(
            previous=5, current=5, older_shared_file=1, review_weeks=[2, 4], withdrawals=[], arrivals=[], revisions=[],
            shared=dict(unchanged=1),
            previous_only=dict(missing_listing=1, changed_matchup=2, unresolved_codes=1),
            current_only=dict(new_listing=1, changed_matchup=2, unresolved_codes=1),
        ))

    def test_moved_score_revisions_keep_both_file_clocks_and_exclude_new_identities(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(4, 5 * hour, [-10 * hour] * 5)
        self.add(2, 2 * hour, [hour])
        origin, destination = [self.folder / f"weeks/{n}.json" for n in (4, 2)]
        week = json.loads(origin.read_text())
        for game in week["weekGames"]:
            game.update(completed=True)
            game["away"]["score"], game["home"]["score"] = 3, 7
        origin.write_text(json.dumps(week))
        previous = self.save_previous()
        moved = week["weekGames"]
        for game in moved:
            game.update(week=2)
            game["away"]["score"] = 10
        moved[2]["away"]["score"] = 7
        moved[3]["away"]["key"] = "Other"
        moved[4]["start"] = (self.now - 10 * hour + tick).isoformat()
        new = json.loads(destination.read_text())
        new["weekGames"].extend(moved)
        self.manifest["weeks"] = [dict(week=2, games=6, ids=[g["id"] for g in new["weekGames"]])]
        origin.unlink()

        def compare():
            return inspect_season("CFB", self.manifest, self.folder, self.now,
                                  previous=previous)["final_changes"]

        for delta, direction in ((tick, "newer"), (-tick, "older"), (timedelta(), "unchanged")):
            new["generatedAt"] = (self.now - 2 * hour + delta).astimezone(timezone(-hour)).isoformat()
            destination.write_text(json.dumps(new))
            finals = compare()
            self.assertEqual(finals["review_weeks"], [2, 4])
            self.assertEqual(finals["previous_only"], dict(changed_mapping=1, changed_matchup=1))
            self.assertEqual(finals["revisions"], [dict(
                previous_week=4, week=2, file_time="newer", destination_file_time=direction,
                counts=dict(winner_reversed=2, became_tie=1),
            )])
        row, = finals["revisions"]
        for changes in (dict(revisions=[]), dict(review_weeks=[2]), dict(revisions=[row, row]),
                        dict(revisions=[dict(row, file_time="older")]),
                        dict(revisions=[dict(row, destination_file_time="newer")]),
                        dict(revisions=[dict(row, counts=dict(same_winner=2, became_tie=1))])):
            with patch("preflight._compare_finals", return_value=dict(finals, **changes)):
                with self.assertRaisesRegex(ValueError, "weekly score revisions"):
                    compare()

        # A newly indexed week has no earlier destination timestamp.
        new["week"] = 3
        for game in new["weekGames"]:
            game["week"] = 3
        self.manifest["weeks"][0]["week"] = 3
        destination.rename(self.folder / "weeks/3.json").write_text(json.dumps(new))
        self.assertEqual(compare()["revisions"], [dict(row, week=3, destination_file_time="new_week")])

    def test_nfl_score_revisions_distinguish_older_and_unchanged_files(self):
        hour = timedelta(hours=1)
        for number in (2, 1):
            self.manifest["weeks"].append(dict(week=number, games=1))
            kickoff = self.now - 10 * hour - timedelta(weeks=2 - number)
            game = dict(id=f"2026_{number:02d}_AA_BB", away="Visitors", home="Hosts",
                        awayScore=0, homeScore=3, start=kickoff.isoformat())
            week = dict(season=2026, week=number, schedule=dict(week=number, games=[game]),
                        generatedAt=(self.now - 2 * hour).isoformat())
            (self.folder / f"weeks/{number}.json").write_text(json.dumps(week))
        previous = self.save_previous()
        for number in (2, 1):
            path = self.folder / f"weeks/{number}.json"
            week = json.loads(path.read_text())
            week["schedule"]["games"][0]["awayScore"] = number * 2
            if number == 1:
                week["generatedAt"] = (self.now - 2 * hour - timedelta(microseconds=1)).isoformat()
            path.write_text(json.dumps(week))
        finals = inspect_season("NFL", self.manifest, self.folder, self.now,
                                previous=previous)["final_changes"]
        self.assertEqual(finals["older_shared_file"], 1)
        self.assertEqual(finals["revisions"], [
            dict(previous_week=n, week=n, file_time=clock, destination_file_time=clock,
                 counts={change: 1})
            for n, clock, change in [(1, "older", "same_winner"), (2, "unchanged", "winner_reversed")]
        ])
        # A week swap preserves both season totals and every timestamp.
        first, second = finals["revisions"]
        first["counts"], second["counts"] = second["counts"], first["counts"]
        with patch("preflight._compare_finals", return_value=finals):
            with self.assertRaisesRegex(ValueError, "weekly score revisions"):
                inspect_season("NFL", self.manifest, self.folder, self.now, previous=previous)

    def test_withdrawal_file_timing_is_independent_of_current_delay(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(2, hour, [-3 * hour + tick, -3 * hour, -9 * hour + tick, -9 * hour])
        path = self.folder / "weeks/2.json"
        week = json.loads(path.read_text())
        for game in week["weekGames"]:
            game["completed"] = True
            game["away"]["score"], game["home"]["score"] = 0, 7
        path.write_text(json.dumps(week))
        previous = self.save_previous()
        week["generatedAt"] = (self.now - 3 * hour).isoformat()
        for game in week["weekGames"]:
            game["completed"] = False
            game["away"]["score"] = game["home"]["score"] = None
        path.write_text(json.dumps(week))
        report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
        self.assertEqual(report["final_changes"]["withdrawals"], [dict(
            previous_week=2, week=2, file_time="older", destination_file_time="older",
            first_six_hours=2, overdue=2,
            file_timing=dict(before_kickoff=1, at_kickoff=1, first_six_hours=1, six_hours_or_later=1),
        )])
        self.assertEqual(report["current_overdue"]["counts"], {"withdrawn": 2})

        # A balanced summary must also match the independently read files.
        for change in (dict(current=1, current_only={"changed_matchup": 1}),
                       dict(previous=3), dict(current_only={"changed_mapping": 1})):
            finals = dict(report["final_changes"], **change)
            with patch("preflight._compare_finals", return_value=finals):
                with self.assertRaisesRegex(ValueError, "weekly final totals"):
                    inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)

    def test_moved_withdrawal_tracks_destination_clock_and_preserves_wait_groups(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(0, 4 * hour, [-6 * hour, -6 * hour + tick])
        self.add(1, 2 * hour, [hour])
        origin, destination = [self.folder / f"weeks/{n}.json" for n in (0, 1)]
        old = json.loads(origin.read_text())
        for game in old["weekGames"]:
            game["completed"] = True
            game["away"]["score"], game["home"]["score"] = 7, 3
        origin.write_text(json.dumps(old))
        previous = self.save_previous()
        new = json.loads(destination.read_text())
        for game in old["weekGames"]:
            game.update(week=1, completed=False, status="STATUS_IN_PROGRESS")
            new["weekGames"].append(game)
        self.manifest["weeks"] = [dict(week=1, games=3, ids=[g["id"] for g in new["weekGames"]])]
        origin.unlink()

        def compare():
            return inspect_season("CFB", self.manifest, self.folder, self.now,
                                  previous=previous)["final_changes"]

        for delta, direction in ((tick, "newer"), (-tick, "older"), (timedelta(), "unchanged")):
            new["generatedAt"] = (self.now - 2 * hour + delta).astimezone(timezone(-hour)).isoformat()
            destination.write_text(json.dumps(new))
            finals = compare()
            self.assertEqual(finals["withdrawals"], [dict(
                previous_week=0, week=1, file_time="newer", destination_file_time=direction,
                first_six_hours=1, overdue=1, file_timing={"first_six_hours": 2},
            )])

        row, = finals["withdrawals"]
        for change in (
            dict(withdrawals=[]), dict(withdrawals=[row, row]), dict(review_weeks=[1]),
            dict(previous_only={"withdrawn": 1}),
            dict(withdrawals=[dict(row, file_time="unchanged")]),
            dict(withdrawals=[dict(row, destination_file_time="newer")]),
            dict(withdrawals=[dict(row, first_six_hours=True)]),
            dict(withdrawals=[dict(row, file_timing={"before_kickoff": 2})]),
            dict(withdrawals=[dict(row, previous_week=False)]),
            dict(withdrawals=[dict(row, first_six_hours=0, overdue=2)]),
        ):
            with patch("preflight._compare_finals", return_value=dict(finals, **change)):
                with self.assertRaisesRegex(ValueError, "weekly score withdrawals"):
                    compare()

    def test_withdrawals_follow_current_week_and_exact_six_hour_boundary(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(3, 2 * hour, [-6 * hour, -6 * hour + tick, -7 * hour, -8 * hour])
        path = self.folder / "weeks/3.json"
        week = json.loads(path.read_text())
        games = week["weekGames"]
        for game in games:
            game.update(completed=True)
            game["away"]["score"], game["home"]["score"] = 7, 7
        path.write_text(json.dumps(week))
        previous = self.save_previous()

        # Running scores remain present. A new kickoff or team breaks the link.
        for game in games:
            game.update(week=1, completed=False, status="STATUS_IN_PROGRESS")
        games[2]["start"] = (self.now - 7 * hour + tick).isoformat()
        games[3]["home"]["key"] = "C"
        self.manifest["weeks"][0]["week"] = week["week"] = 1
        path = path.rename(self.folder / "weeks/1.json")
        for delta, direction in [(-tick, "older"), (timedelta(), "unchanged"), (tick, "newer")]:
            with self.subTest(direction=direction):
                updated = self.now - 2 * hour + delta
                week["generatedAt"] = updated.astimezone(timezone(hour)).isoformat()
                path.write_text(json.dumps(week))
                report = inspect_season("CFB", self.manifest, self.folder, self.now,
                                        previous=previous)
                finals = report["final_changes"]
                self.assertEqual(finals["previous_only"], dict(
                    withdrawn=2, changed_matchup=1, changed_mapping=1))
                self.assertEqual(finals["withdrawals"], [
                    dict(previous_week=3, week=1, file_time=direction, destination_file_time="new_week",
                         first_six_hours=1, overdue=1, file_timing={"first_six_hours": 2}),
                ])
                self.assertEqual(finals["review_weeks"], [1, 3])
                self.assertEqual(report["overdue"], 3)
                self.assertEqual(report["previous_overdue"]["overdue"], 0)

    def test_nfl_withdrawal_from_older_week_excludes_replaced_id(self):
        hour = timedelta(hours=1)
        self.manifest["weeks"].append(dict(week=1, games=2))
        games = [
            dict(id=f"2026_01_{away}_{home}", away=f"Fixture {away}", home=f"Fixture {home}",
                 awayScore=0, homeScore=3, start=(self.now - 7 * hour).isoformat())
            for away, home in [("AA", "BB"), ("CC", "DD")]
        ]
        week = dict(season=2026, week=1, schedule=dict(week=1, games=games),
                    generatedAt=(self.now - 2 * hour).isoformat())
        path = self.folder / "weeks/1.json"
        path.write_text(json.dumps(week))
        previous = self.save_previous()
        for game in games:
            game.update(awayScore=None, homeScore=None)
        games[1]["id"] = "2026_01_EE_FF"
        week["generatedAt"] = (self.now - 8 * hour).isoformat()
        path.write_text(json.dumps(week))
        report = inspect_season("NFL", self.manifest, self.folder, self.now, previous=previous)
        finals = report["final_changes"]
        self.assertEqual(finals["previous_only"], dict(withdrawn=1, missing_listing=1))
        self.assertEqual(finals["withdrawals"], [
            dict(previous_week=1, week=1, file_time="older", destination_file_time="older",
                 first_six_hours=0, overdue=1, file_timing={"before_kickoff": 1}),
        ])
        self.assertEqual(report["overdue"], 2)

    def test_cli_catches_reversed_result_and_silent_withdrawal_before_six_hours(self):
        self.now = datetime.now(timezone.utc)
        hour = timedelta(hours=1)
        self.add(1, 2 * hour, [-4 * hour])
        source = self.folder / "weeks/1.json"
        week = json.loads(source.read_text())
        game = week["weekGames"][0]
        game.update(completed=True)
        game["away"]["score"], game["home"]["score"] = 13, 27
        source.write_text(json.dumps(week))
        previous, then = self.save_previous()
        manifest = self.folder / "season.json"
        manifest.write_text(json.dumps(self.manifest))

        def compare(expected):
            source.write_text(json.dumps(week))
            result = subprocess.run(
                [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
                 "CFB", manifest, "--recheck", "--compare", previous, then.isoformat()],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, expected)
            for token in ("Fixture", "10100", str(previous), then.isoformat(), "27"):
                self.assertNotIn(token, result.stdout + result.stderr)
            data = json.loads(result.stdout)
            if game["completed"]:
                self.assertEqual(data["rechecks"], [])
            else:
                row, = data["rechecks"]
                self.assertEqual(row["first_six_hours"], 1)
                self.assertEqual(row["early_file_after_kickoff"], 1)
                self.assertEqual(row["next_score_check_games"], 1)
                self.assertEqual(row["score_checks_next_hour"], 0)
            return data["final_changes"]

        self.assertEqual(compare(0)["review_weeks"], [])
        game["away"]["score"] = 30
        changed = compare(1)
        self.assertEqual(changed["shared"], {"winner_reversed": 1})
        self.assertEqual(changed["revisions"], [dict(
            previous_week=1, week=1, file_time="unchanged", destination_file_time="unchanged",
            counts={"winner_reversed": 1},
        )])
        game["away"]["score"] = 13
        week["generatedAt"] = (self.now - 3 * hour).isoformat()
        self.assertEqual(compare(1)["older_shared_file"], 1)
        game.update(completed=False, status="STATUS_IN_PROGRESS")
        week["generatedAt"] = self.now.isoformat()
        changes = compare(1)
        self.assertEqual(changes["previous_only"], {"withdrawn": 1})
        self.assertEqual(changes["withdrawals"], [
            dict(previous_week=1, week=1, file_time="newer", destination_file_time="newer",
                 first_six_hours=1, overdue=0, file_timing={"first_six_hours": 1}),
        ])

    def test_prior_early_window_excludes_new_starts_and_keeps_original_week(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(3, 8 * hour, [-hour, -hour + tick, -6 * hour, -6 * hour + tick,
                               -7 * hour, -7 * hour + tick, None])
        self.add(0, 3 * hour, [-2 * hour])
        previous = self.save_previous()
        path = self.folder / "weeks/3.json"
        week = json.loads(path.read_text())
        week.update(week=2, generatedAt=self.now.isoformat())
        for game in week["weekGames"]:
            game["week"] = 2
        first = week["weekGames"][0]
        first.update(start=(self.now - hour).astimezone(timezone(hour)).isoformat(),
                     status="STATUS_IN_PROGRESS")
        first["away"]["score"], first["home"]["score"] = 3, 10
        self.manifest["weeks"][0]["week"] = 2
        path.rename(self.folder / "weeks/2.json").write_text(json.dumps(week))
        report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
        early = report["previous_early"]
        self.assertEqual(early["first_six_hours"], 5)
        self.assertEqual(early["changes"], dict(still_waiting=3, became_overdue=2))
        self.assertEqual(early["file_times"], dict(
            still_waiting=dict(unchanged=1, newer=2), became_overdue=dict(newer=2),
        ))
        self.assertEqual([r["week"] for r in early["weeks"]], [0, 3])
        for row in early["weeks"]:
            self.assertEqual(sum(row["changes"].values()), row["first_six_hours"])
        self.assertEqual(report["previous_overdue"]["overdue"], 1)
        self.assertEqual((report["first_six_hours"], report["overdue"]), (4, 3))

    def test_prior_early_score_requires_exact_match_and_newer_file(self):
        hour = timedelta(hours=1)
        for number in (1, 2):
            self.add(number, 2 * hour, [-3 * hour] * 4)
        previous = self.save_previous()
        for number in (1, 2):
            path = self.folder / f"weeks/{number}.json"
            week = json.loads(path.read_text())
            games = week["weekGames"]
            if number == 1:
                week["generatedAt"] = self.now.isoformat()
                games[1]["away"], games[1]["home"] = games[1]["home"], games[1]["away"]
                games[2]["start"] = (self.now - 3 * hour + timedelta(microseconds=1)).isoformat()
                games[3]["home"].pop("abbr")
            for game in games:
                game.update(completed=True)
                game["away"]["score"] = game["home"]["score"] = 0
            path.write_text(json.dumps(week))
        report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
        early = report["previous_early"]
        self.assertEqual(early["changes"], dict(
            new_weekly_score=1, changed_matchup=2, unresolved_codes=1, score_without_newer_file=4,
        ))
        self.assertEqual(early["file_times"], {})
        self.assertEqual(report["previous_overdue"]["overdue"], 0)

    def test_early_cli_flags_replaced_listing_and_regressing_file(self):
        self.now = datetime.now(timezone.utc)
        hour = timedelta(hours=1)
        self.add(0, 3 * hour, [-2 * hour])
        previous, then = self.save_previous()
        source = self.folder / "weeks/0.json"
        manifest = self.folder / "season.json"
        week = json.loads(source.read_text())
        game = week["weekGames"][0]

        def compare(expected):
            self.manifest["weeks"][0]["ids"] = [game["id"]]
            manifest.write_text(json.dumps(self.manifest))
            source.write_text(json.dumps(week))
            result = subprocess.run(
                [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
                 "CFB", manifest, "--recheck", "--compare", previous, then.isoformat()],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, expected)
            for token in ("Fixture", "10000", "98765", str(previous), then.isoformat()):
                self.assertNotIn(token, result.stdout + result.stderr)
            return json.loads(result.stdout)["previous_early"]

        self.assertEqual(compare(0)["changes"], {"still_waiting": 1})
        week["generatedAt"] = (self.now - 4 * hour).isoformat()
        self.assertEqual(compare(1)["file_times"], {"still_waiting": {"older": 1}})
        week["generatedAt"] = self.now.isoformat()
        game["id"] = "98765"
        self.assertEqual(compare(1)["changes"], {"missing_listing": 1})
        game["id"] = "10000"
        game.update(completed=True)
        game["away"]["score"] = game["home"]["score"] = 0
        self.assertEqual(compare(0)["changes"], {"new_weekly_score": 1})

    def test_current_overdue_explains_every_origin_without_exporting_matchups(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(0, 2 * hour, [-7 * hour, -7 * hour + tick, -6 * hour, -6 * hour + tick,
                              None, -8 * hour, -8 * hour, -8 * hour, -8 * hour, -8 * hour])
        path = self.folder / "weeks/0.json"
        week = json.loads(path.read_text())
        games = week["weekGames"]
        games[5].update(completed=True)
        games[5]["away"]["score"], games[5]["home"]["score"] = 0, 3
        path.write_text(json.dumps(week))
        previous = self.save_previous()
        games[4].update(timeTbd=False, start=(self.now - 6 * hour).isoformat())
        games[5]["completed"] = False
        games[5]["away"]["score"] = games[5]["home"]["score"] = None
        games[6]["start"] = (self.now - 8 * hour + tick).isoformat()
        games[7]["home"]["key"] = "Private key"
        games[8]["away"].pop("abbr")
        games[9]["id"] = "987654321"
        self.manifest["weeks"][0]["ids"] = [g["id"] for g in games]
        counts = dict(still_overdue=1, first_six_hours=2, time_assigned=1, withdrawn=1,
                      changed_matchup=1, changed_mapping=1, unresolved_codes=1, new_listing=1)
        for age, direction, stale in [(2 * hour, "unchanged", False), (hour, "newer", False),
                                      (24 * hour, "older", False), (24 * hour + tick, "older", True)]:
            week["generatedAt"] = (self.now - age).isoformat()
            path.write_text(json.dumps(week))
            report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
            with self.subTest(age=age):
                self.assertEqual(report["current_overdue"], dict(overdue=9, counts=counts, weeks=[
                    dict(week=0, overdue=9, counts=counts, file_time=direction, stale=stale),
                ]))
                self.assertEqual(report["overdue"], 9)
                self.assertEqual(report["first_six_hours"], 1)
                for token in ("Fixture", "Private key", "987654321", "generatedAt", "2026-09-01"):
                    self.assertNotIn(token, json.dumps(report["current_overdue"]))

    def test_current_overdue_separates_old_window_from_later_starts(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(2, 180 * hour, [-12 * hour, -12 * hour + tick, -6 * hour])
        prior, _ = self.save_previous()
        previous = prior, self.now - 180 * hour
        self.add(0, hour, [-10 * hour])
        report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
        self.assertEqual(report["current_overdue"], dict(
            overdue=4, counts=dict(upcoming_7d=1, later=2, new_listing=1), weeks=[
                dict(week=0, overdue=1, counts=dict(new_listing=1), file_time="new_week", stale=False),
                dict(week=2, overdue=3, counts=dict(upcoming_7d=1, later=2), file_time="unchanged", stale=True),
            ]))

    def test_current_overdue_rejects_swapped_origins_even_when_week_totals_match(self):
        hour = timedelta(hours=1)
        self.add(0, 2 * hour, [-8 * hour])
        previous = self.save_previous()
        self.add(1, hour, [-8 * hour])

        def compare():
            return inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)

        queue = compare()["current_overdue"]
        self.assertEqual(queue["counts"], dict(still_overdue=1, new_listing=1))
        left, right = queue["weeks"]
        left["counts"], right["counts"] = right["counts"], left["counts"]
        with patch("preflight._current_overdue", return_value=queue):
            with self.assertRaisesRegex(ValueError, "^Incomplete current overdue comparison$"):
                compare()

    def test_current_overdue_cli_reports_replacement_without_disclosing_game(self):
        self.now = datetime.now(timezone.utc)
        hour = timedelta(hours=1)
        self.add(1, 9 * hour, [-8 * hour, -6 * hour])
        previous, then = self.save_previous()
        path = self.folder / "weeks/1.json"
        week = json.loads(path.read_text())
        game = week["weekGames"][0]
        game["completed"] = True
        game["away"]["score"], game["home"]["score"] = 3, 0
        week["generatedAt"] = self.now.isoformat()
        path.write_text(json.dumps(week))
        manifest = self.folder / "season.json"
        manifest.write_text(json.dumps(self.manifest))
        result = subprocess.run(
            [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
             "CFB", manifest, "--recheck", "--compare", previous, then.isoformat()],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("Review required", result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["previous_overdue"]["changes"], {"new_weekly_score": 1})
        self.assertEqual(report["current_overdue"]["counts"], {"first_six_hours": 1})
        for token in ("Fixture", "10100", "10101", str(previous), then.isoformat(), game["start"]):
            self.assertNotIn(token, result.stdout + result.stderr)

    def test_previous_overdue_keeps_original_week_and_exact_matchup(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(3, 9 * hour, [-7 * hour] * 6 + [-7 * hour + tick, None])
        self.add(0, 9 * hour, [-8 * hour])
        previous = self.save_previous()
        path = self.folder / "weeks/3.json"
        week = json.loads(path.read_text())
        games = week["weekGames"]
        # Move the entire group to another week and replace one ID.
        week.update(week=1, generatedAt=self.now.isoformat())
        for game in games:
            game["week"] = 1
        for game in games[:5]:
            game["completed"] = True
            game["away"]["score"] = game["home"]["score"] = 0
        games[0]["start"] = "2026-09-01T06:00:00+01:00"
        games[1]["start"] = (self.now - 7 * hour + tick).isoformat()
        games[2]["away"], games[2]["home"] = games[2]["home"], games[2]["away"]
        games[3]["away"].pop("abbr")
        games[4]["id"] = "98765"
        self.manifest["weeks"][0].update(week=1, ids=[g["id"] for g in games])
        path.rename(self.folder / "weeks/1.json").write_text(json.dumps(week))
        report = inspect_season("CFB", self.manifest, self.folder, self.now,
                                recheck=True, previous=previous)
        self.assertEqual(report.pop("current_overdue"), dict(
            overdue=3, counts=dict(still_overdue=2, first_six_hours=1), weeks=[
                dict(week=0, overdue=1, counts=dict(still_overdue=1), file_time="unchanged", stale=False),
                dict(week=1, overdue=2, counts=dict(still_overdue=1, first_six_hours=1),
                     file_time="new_week", stale=False),
            ]))
        prior = report.pop("previous_overdue")
        self.assertEqual(report.pop("previous_early")["changes"], {"became_overdue": 1})
        self.assertEqual(report.pop("schedule_7d")["current"], 0)
        self.assertEqual(report.pop("final_changes")["previous"], 0)
        self.assertEqual(report.pop("previous_outside_7d")["untimed"], {"still_untimed": 1})
        self.assertEqual(report.pop("week_moves"), dict(total=7, review_weeks=[3], moves=[
            dict(previous_week=3, week=1, origin_file_time="removed_week", destination_file_time="new_week",
                 counts=dict(weekly_finals=4, overdue=2, untimed=1)),
        ]))
        self.assertEqual(report.pop("new_listings")["counts"], {"weekly_finals": 1})
        self.assertEqual(report.pop("team_mapping_changes"), dict(games=0, sides={}, review_weeks=[]))
        self.assertEqual(report, self.report())
        self.assertEqual(prior["overdue"], 7)
        self.assertEqual(prior["changes"], dict(
            new_weekly_score=1, changed_matchup=2, unresolved_codes=1,
            missing_listing=1, missing_score_newer_file=1, missing_score_same_file_time=1,
        ))
        self.assertEqual([row["week"] for row in prior["weeks"]], [0, 3])
        for row in prior["weeks"]:
            self.assertEqual(sum(row["changes"].values()), row["overdue"])

    def test_older_or_equal_timestamp_cannot_signal_a_new_score(self):
        hour = timedelta(hours=1)
        for number in (1, 2):
            self.add(number, 2 * hour, [-8 * hour, -8 * hour])
        previous = self.save_previous()
        for number in (1, 2):
            path = self.folder / f"weeks/{number}.json"
            week = json.loads(path.read_text())
            week["generatedAt"] = (self.now - (number + 1) * hour).isoformat()
            game = week["weekGames"][0]
            game["completed"] = True
            game["away"]["score"], game["home"]["score"] = 3, 7
            path.write_text(json.dumps(week))
        report = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
        self.assertEqual(report["final_changes"]["current_only"], {"score_without_newer_file": 2})
        self.assertEqual(report["final_changes"]["review_weeks"], [1, 2])
        self.assertEqual(report["final_changes"]["arrivals"], [
            dict(previous_week=1, week=1, previous_state="overdue", file_time="unchanged",
                 destination_file_time="unchanged", first_six_hours=0, six_hours_or_later=1),
            dict(previous_week=2, week=2, previous_state="overdue", file_time="older",
                 destination_file_time="older", first_six_hours=1, six_hours_or_later=0),
        ])
        self.assertEqual(report["previous_overdue"]["changes"], dict(
            score_without_newer_file=2, missing_score_same_file_time=1, missing_score_older_file=1,
        ))
        unchanged, older = report["previous_overdue"]["weeks"]
        self.assertEqual(unchanged["still_overdue"], [
            dict(week=1, previous="six_hours_or_later", current="six_hours_or_later",
                 file_time="unchanged", games=1)
        ])
        self.assertEqual(older["still_overdue"], [
            dict(week=2, previous="six_hours_or_later", current="first_six_hours",
                 file_time="older", games=1)
        ])

    def test_nfl_newly_overdue_game_stays_out_of_previous_count(self):
        hour = timedelta(hours=1)
        self.manifest["weeks"].append(dict(week=1, games=2))
        games = [
            dict(id=f"2026_01_{away}_{home}", away=f"Fixture {away}", home=f"Fixture {home}",
                 awayScore=None, homeScore=None, start=(self.now - delay).isoformat())
            for away, home, delay in (("AA", "BB", 7 * hour), ("CC", "DD", 6 * hour))
        ]
        week = dict(season=2026, week=1, schedule=dict(week=1, games=games),
                    generatedAt=(self.now - 8 * hour).isoformat())
        path = self.folder / "weeks/1.json"
        path.write_text(json.dumps(week))
        previous = self.save_previous()
        games[0].update(awayScore=10, homeScore=3)
        week["generatedAt"] = self.now.isoformat()
        path.write_text(json.dumps(week))
        report = inspect_season("NFL", self.manifest, self.folder, self.now,
                                recheck=True, previous=previous)
        self.assertEqual(report["previous_overdue"]["changes"], {"new_weekly_score": 1})
        self.assertEqual(report["previous_early"]["changes"], {"became_overdue": 1})
        self.assertEqual(report["final_changes"]["current_only"], {"new_weekly_score": 1})
        self.assertEqual(report["final_changes"]["review_weeks"], [])
        self.assertEqual(report["rechecks"][0]["overdue"], 1)
        self.assertEqual(report["current_overdue"], dict(
            overdue=1, counts=dict(first_six_hours=1), weeks=[
                dict(week=1, overdue=1, counts=dict(first_six_hours=1), file_time="newer", stale=False),
            ]))
        empty = inspect_season("NFL", self.manifest, self.folder, self.now,
                               previous=(previous[0], self.now - 2 * hour))
        self.assertEqual(empty["previous_overdue"], dict(overdue=0, changes={}, weeks=[]))
        self.assertEqual(report["final_changes"]["arrivals"][0]["previous_state"], "overdue")
        self.assertEqual(empty["final_changes"]["arrivals"][0]["previous_state"], "first_six_hours")

    def test_compare_cli_validates_both_snapshots_before_output(self):
        self.now = datetime.now(timezone.utc)
        hour = timedelta(hours=1)
        self.add(1, 9 * hour, [-7 * hour])
        self.add(2, 2 * hour, [hour])
        previous, then = self.save_previous()
        current = self.folder / "season.json"
        current.write_text(json.dumps(self.manifest))

        def run(clock=then):
            result = subprocess.run(
                [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
                 "CFB", current, "--recheck", "--compare", previous, clock.isoformat()],
                capture_output=True, text=True,
            )
            for token in ("Fixture", "10100", str(previous), clock.isoformat()):
                self.assertNotIn(token, result.stdout + result.stderr)
            return result

        source = self.folder / "weeks/1.json"
        week = json.loads(source.read_text())
        game = week["weekGames"][0]
        game["completed"] = True
        game["away"]["score"] = game["home"]["score"] = 0
        week["generatedAt"] = self.now.isoformat()
        source.write_text(json.dumps(week))
        result = run()
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["previous_overdue"]["changes"],
                         {"new_weekly_score": 1})
        game["start"] = (self.now - 8 * hour).isoformat()
        source.write_text(json.dumps(week))
        changed = run()
        self.assertNotEqual(changed.returncode, 0)
        self.assertEqual(json.loads(changed.stdout)["previous_overdue"]["changes"],
                         {"changed_matchup": 1})
        failures = [run(self.now + hour), run(self.now - 3 * hour)]
        previous.write_text(json.dumps(dict(self.manifest, season=2025)))
        failures.append(run())
        previous.write_text(current.read_text())
        (previous.parent / "weeks/2.json").write_text("Fixture")
        failures.append(run())
        for rejected in failures:
            self.assertNotEqual(rejected.returncode, 0)
            self.assertFalse(rejected.stdout)

    def test_overdue_updates_use_the_file_clock_at_both_boundaries(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(0, 8 * hour, [
            -8 * hour + tick, -8 * hour, -8 * hour - tick,
            -14 * hour + tick, -14 * hour, -14 * hour - tick,
            -6 * hour + tick, None, hour,
        ])
        self.add(1, 30 * hour, [-36 * hour, -7 * hour])
        report = self.report()
        for row, expected in zip([report, *report["rechecks"]],
                                 [(2, 1, 2, 3), (1, 1, 2, 2), (1, 0, 0, 1)], strict=True):
            counts = tuple(row["overdue_file_" + key] for key in (
                "before_kickoff", "at_kickoff", "first_six_hours", "six_hours_or_later"
            ))
            self.assertEqual(counts, expected)
            self.assertEqual(sum(counts), row["overdue"])
        self.assertEqual(report["stale_overdue"], 2)
        self.assertEqual(report["first_six_hours"], 1)

    def test_overdue_transitions_only_link_matching_unscored_games(self):
        hour = timedelta(hours=1)
        self.add(3, 9 * hour, [-8 * hour] * 6)
        previous = self.save_previous()
        path = self.folder / "weeks/3.json"
        week = json.loads(path.read_text())
        games = week["weekGames"]
        self.manifest["weeks"][0]["week"] = week["week"] = 1
        for game in games:
            game["week"] = 1
        games[2]["away"]["key"] = "changed"
        games[3]["start"] = (self.now - 7 * hour).isoformat()
        games[4]["completed"] = True
        games[4]["away"]["score"], games[4]["home"]["score"] = 0, 7
        games[5]["id"] = "98765"
        self.manifest["weeks"][0]["ids"] = [g["id"] for g in games]
        path = path.rename(self.folder / "weeks/1.json")
        for age, timing in [(2 * hour, "six_hours_or_later"),
                            (2 * hour + timedelta(microseconds=1), "first_six_hours")]:
            week["generatedAt"] = (self.now - age).astimezone(timezone(-5 * hour)).isoformat()
            path.write_text(json.dumps(week))
            result = inspect_season("CFB", self.manifest, self.folder, self.now, previous=previous)
            row, = result["previous_overdue"]["weeks"]
            self.assertEqual(row["week"], 3)
            self.assertEqual(row["still_overdue"], [
                dict(week=1, previous="before_kickoff", current=timing, file_time="newer", games=2)
            ])
            self.assertEqual(row["changes"], dict(
                changed_mapping=1, changed_matchup=1, new_weekly_score=1,
                missing_listing=1, missing_score_newer_file=2,
            ))

    def test_preview_separates_current_starts_from_the_next_day_of_entries(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(3, 23 * hour, [168 * hour, 169 * hour, 169 * hour, 169 * hour + tick,
                               192 * hour, 192 * hour + tick, None])
        self.add(1, 25 * hour, [169 * hour + tick])
        self.add(2, 24 * hour, [168 * hour + tick])
        self.add(0, timedelta(0), [192 * hour])
        report = self.report()
        self.assertEqual(report["upcoming_7d"], 1)
        self.assertEqual([r["week"] for r in report["rechecks"]], [3])
        self.assertEqual(report["window_entries_24h"], [
            dict(week=2, games=1, first_entry_minutes=0, first_entry_games=1,
                 stale_now=0, stale_at_entry=1),
            dict(week=3, games=4, first_entry_minutes=60, first_entry_games=2,
                 stale_now=0, stale_at_entry=2),
            dict(week=1, games=1, first_entry_minutes=60, first_entry_games=1,
                 stale_now=1, stale_at_entry=1),
            dict(week=0, games=1, first_entry_minutes=1440, first_entry_games=1,
                 stale_now=0, stale_at_entry=0),
        ])
        self.now += hour
        report = self.report()
        self.assertEqual(report["upcoming_7d"], 4)
        self.assertEqual([r["week"] for r in report["window_entries_24h"]], [1, 3, 0])
        self.assertEqual(report["window_entries_24h"][1]["games"], 3)

    def test_preview_cli_is_aggregate_and_advisory(self):
        self.now = datetime.now(timezone.utc)
        self.add(0, timedelta(hours=23), [timedelta(hours=172)])
        path = self.folder / "season.json"
        path.write_text(json.dumps(self.manifest))
        result = subprocess.run(
            [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
             "CFB", path, "--recheck"], capture_output=True, text=True, check=True,
        )
        report = json.loads(result.stdout)
        self.assertEqual(report["rechecks"], [])
        row, = report["window_entries_24h"]
        self.assertEqual((row["games"], row["stale_now"], row["stale_at_entry"]), (1, 0, 1))
        for token in ("Fixture", "10000", str(path), self.now.date().isoformat()):
            self.assertNotIn(token, result.stdout + result.stderr)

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
        self.assertEqual(report.pop("window_entries_24h"), [
            dict(week=0, games=1, first_entry_minutes=0, first_entry_games=1,
                 stale_now=0, stale_at_entry=0)
        ])
        self.assertEqual(report, inspect_season("CFB", self.manifest, self.folder, self.now))
        self.assertEqual([r["week"] for r in rows], [2, 4, 1, 3, 0])
        self.assertEqual([r["file_limit_minutes"] for r in rows], [None, None, 0, 1380, 60])
        self.assertEqual([r["next_score_check_minutes"] for r in rows], [None, 240, None, 0, None])
        self.assertEqual([r["next_score_check_games"] for r in rows], [0, 1, 0, 1, 0])
        self.assertEqual(rows[3]["score_checks_next_hour"], 2)
        self.assertEqual(rows[4]["expiring_upcoming_7d"], 2)
        for key in ("overdue", "stale_upcoming_7d", "score_checks_next_hour", "expiring_upcoming_7d",
                    "first_six_hours", "early_file_before_kickoff", "early_file_at_kickoff",
                    "early_file_after_kickoff"):
            self.assertEqual(sum(r[key] for r in rows), report[key])

    def test_result_files_keep_priority_after_the_last_kickoff(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(0, 24 * hour, [hour])
        self.add(1, 24 * hour - tick, [-hour])
        self.add(2, 24 * hour, [-hour])
        self.add(3, 24 * hour + tick, [-hour, -hour])
        self.add(4, 24 * hour + tick, [-6 * hour, -hour])
        self.add(5, 23 * hour, [-6 * hour])
        report = self.report()
        rows = report["rechecks"]
        self.assertEqual([r["week"] for r in rows], [3, 4, 5, 0, 2, 1])
        self.assertEqual([r["result_file_limit_minutes"] for r in rows],
                         [None, None, 60, None, 0, 0])
        self.assertEqual([r["stale_first_six_hours"] for r in rows], [2, 1, 0, 0, 0, 0])
        self.assertEqual([r["stale_overdue"] for r in rows], [0, 1, 0, 0, 0, 0])
        for key in ("stale_first_six_hours", "stale_overdue"):
            self.assertEqual(sum(r[key] for r in rows), report[key])

    def test_result_file_age_and_six_hour_deadlines_are_independent(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(0, 21 * hour, [-3 * hour, -3 * hour + tick, -3 * hour - tick])
        self.add(1, 22 * hour, [-hour, -hour, None])
        self.add(2, 23 * hour - tick, [-5 * hour])
        self.add(3, 23 * hour + tick, [-hour])
        rows = self.report()["rechecks"]
        self.assertEqual([r["week"] for r in rows], [3, 2, 1, 0])
        self.assertEqual([r["result_file_limit_minutes"] for r in rows], [59, 60, 120, 180])
        self.assertEqual([r["expiring_first_six_hours"] for r in rows], [1, 0, 2, 1])
        self.assertEqual([r["next_score_check_minutes"] for r in rows], [300, 60, 300, 179])
        self.assertTrue(all(r["file_limit_minutes"] is None for r in rows))

    def test_early_score_deadline_precedes_file_expiry_with_no_checks_due_this_hour(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.add(1, 20 * hour, [5 * hour])
        self.add(2, 2 * hour, [-3 * hour, -3 * hour, -3 * hour + tick,
                               -2 * hour, -hour, 23 * hour])
        self.add(3, 21 * hour + tick, [5 * hour])
        rows = self.report()["rechecks"]
        self.assertEqual([row["week"] for row in rows], [3, 2, 1])
        row = rows[1]
        self.assertEqual(row["file_limit_minutes"], 1320)
        self.assertEqual(row["next_score_check_minutes"], 180)
        self.assertEqual(row["next_score_check_games"], 2)
        self.assertEqual(row["score_checks_next_hour"], 0)
        self.assertEqual(row["first_six_hours"], 5)
        self.assertEqual(row["early_file_before_kickoff"], 1)
        self.assertEqual(row["early_file_at_kickoff"], 1)
        self.assertEqual(row["early_file_after_kickoff"], 3)

    def test_nfl_kickoff_through_six_hours_without_a_schedule_warning(self):
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        self.manifest["weeks"].append(dict(week=1, games=1))
        game = dict(id="2026_01_AA_BB", away="Fixture A", home="Fixture B",
                    awayScore=None, homeScore=None, start=self.now.isoformat())
        week = dict(season=2026, week=1, schedule=dict(week=1, games=[game]),
                    generatedAt=(self.now - hour).isoformat())
        path = self.folder / "weeks/1.json"
        path.write_text(json.dumps(week))

        def queue(elapsed):
            return inspect_season("NFL", self.manifest, self.folder, self.now + elapsed,
                                  recheck=True)["rechecks"]

        self.assertEqual(queue(-tick), [])
        for elapsed, minutes, due in ((timedelta(0), 360, 0), (5 * hour - tick, 60, 0),
                                      (5 * hour, 60, 1), (6 * hour - tick, 0, 1)):
            with self.subTest(elapsed=elapsed):
                row, = queue(elapsed)
                self.assertEqual(row["first_six_hours"], 1)
                self.assertEqual(row["early_file_before_kickoff"], 1)
                self.assertEqual(row["score_checks_next_hour"], due)
                self.assertEqual(row["next_score_check_minutes"], minutes)
                self.assertEqual(row["result_file_limit_minutes"], (23 * hour - elapsed) // timedelta(minutes=1))
                self.assertEqual(row["expiring_first_six_hours"], 0)
                self.assertEqual(row["next_score_check_games"], 1)
                self.assertEqual(row["overdue"], 0)
        row, = queue(6 * hour)
        self.assertEqual(row["overdue"], 1)
        self.assertEqual(row["first_six_hours"], 0)
        self.assertEqual(row["overdue_file_before_kickoff"], 1)
        week["generatedAt"] = (self.now + 6 * hour).isoformat()
        path.write_text(json.dumps(week))
        self.assertEqual(queue(6 * hour)[0]["overdue_file_six_hours_or_later"], 1)
        self.assertIsNone(row["next_score_check_minutes"])
        self.assertEqual(row["next_score_check_games"], 0)
        week["generatedAt"] = (self.now + 4 * hour).isoformat()
        game.update(awayScore=0, homeScore=0)
        path.write_text(json.dumps(week))
        self.assertEqual(queue(4 * hour), [])

    def test_stale_file_does_not_make_an_early_game_overdue(self):
        self.now = datetime.now(timezone.utc)
        hour = timedelta(hours=1)
        self.add(0, 25 * hour, [-hour])
        self.add(1, 23 * hour, [-hour])
        path = self.folder / "season.json"
        path.write_text(json.dumps(self.manifest))
        result = subprocess.run(
            [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
             "CFB", path, "--recheck"], capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 1)
        report = json.loads(result.stdout)
        self.assertEqual(report["overdue"], 0)
        stale, recent = report["rechecks"]
        self.assertEqual(stale["stale_first_six_hours"], 1)
        self.assertEqual(stale["expiring_first_six_hours"], 0)
        self.assertIsNone(stale["result_file_limit_minutes"])
        self.assertEqual(recent["expiring_first_six_hours"], 1)
        for token in ("Fixture", "10000", str(path), self.now.date().isoformat()):
            self.assertNotIn(token, result.stdout + result.stderr)

    def test_early_only_week_cli_is_advisory(self):
        self.now = datetime.now(timezone.utc)
        self.add(0, timedelta(hours=2), [-timedelta(hours=1)] * 3)
        path = self.folder / "season.json"
        path.write_text(json.dumps(self.manifest))
        result = subprocess.run(
            [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
             "CFB", path, "--recheck"], capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0)
        self.assertFalse(result.stderr)
        row, = json.loads(result.stdout)["rechecks"]
        self.assertEqual(row["next_score_check_games"], 3)
        self.assertEqual(row["early_file_before_kickoff"], 3)
        self.assertEqual(row["score_checks_next_hour"], 0)
        for token in ("Fixture", "10000", str(path), self.now.date().isoformat()):
            self.assertNotIn(token, result.stdout)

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
