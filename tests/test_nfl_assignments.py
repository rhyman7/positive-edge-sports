"""Synthetic NFL weekly assignments, independent of board and result records."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from preflight import SourceFormatError, inspect, inspect_season, utc
from season import schedules


NOW = utc("2026-12-21T00:00Z")


def game(week, codes, away, home, start="2026-12-15T00:00Z"):
    return dict(id=f"2026_{week:02}_{codes}", away=away, home=home,
                start=start, awayScore=10, homeScore=7)


def weekly(number, games, byes):
    return dict(season=2026, week=number, generatedAt="2026-12-20T12:00Z",
                schedule=dict(week=number, games=games, byes=byes))


class Assignments(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.first = weekly(1, [game(1, "A_B", "Alpha", "Beta")], ["Gamma", "Delta"])
        self.second = weekly(2, [game(2, "C_A", "Gamma", "Alpha", "2026-12-19T00:00Z")],
                             ["Beta", "Delta"])

    def store(self, *weeks, folder=None):
        folder = folder or self.folder
        (folder / "weeks").mkdir(parents=True, exist_ok=True)
        manifest = dict(season=2026, weeks=[])
        for week in weeks:
            number = week["week"]
            manifest["weeks"].append(dict(week=number, games=len(week["schedule"]["games"])))
            (folder / "weeks" / f"{number}.json").write_text(json.dumps(week))
        (folder / "season.json").write_text(json.dumps(manifest))
        return manifest

    def test_team_cannot_play_twice_even_if_one_kickoff_is_pending(self):
        for codes, home in [("C_A", "Alpha"), ("C_D", "Alpha"), ("C_D", " ALPHA "), ("C_A", "Delta")]:
            other = dict(game(1, codes, "Gamma", home), timeTbd=True,
                         awayScore=None, homeScore=None)
            week = weekly(1, [self.first["schedule"]["games"][0], other], [])
            with self.subTest(codes=codes, home=home), self.assertRaises(SourceFormatError):
                inspect("NFL", self.store(week), week, NOW)

    def test_same_instant_across_week_files_rejected_before_grading(self):
        # Alpha changes sides. The two times denote the same instant.
        other = self.second["schedule"]["games"][0]
        other["start"] = "2026-12-14T19:00:00-05:00"
        for weeks in ((self.first, self.second), (self.second, self.first)):
            manifest = self.store(*weeks)
            with self.assertRaisesRegex(SourceFormatError, "^Overlapping NFL kickoffs$"):
                inspect_season("NFL", manifest, self.folder, NOW, recheck=True)
            with self.assertRaisesRegex(SourceFormatError, "^Overlapping NFL kickoffs$"):
                schedules(self.folder, "nfl", manifest, NOW)

    def test_distinct_clubs_can_share_an_instant_across_weeks(self):
        other = weekly(2, [game(2, "C_D", "Gamma", "Delta")], ["Alpha", "Beta"])
        manifest = self.store(self.first, other)
        self.assertEqual(inspect_season("NFL", manifest, self.folder, NOW)["weekly_finals"], 2)

    def test_collision_in_previous_snapshot_is_checked_independently(self):
        previous = self.folder / "previous"
        other = self.second["schedule"]["games"][0]
        other["start"] = self.first["schedule"]["games"][0]["start"]
        self.store(self.first, self.second, folder=previous)
        other["start"] = "2026-12-15T00:00:00.000001Z"
        current = self.store(self.first, self.second)
        self.assertEqual(inspect_season("NFL", current, self.folder, NOW)["weekly_finals"], 2)
        with self.assertRaisesRegex(SourceFormatError, "^Overlapping NFL kickoffs$"):
            inspect_season("NFL", current, self.folder, NOW,
                           previous=(previous / "season.json", utc("2026-12-20T23:00Z")))

    def test_normalized_names_detect_overlap_without_byes_or_resolved_codes(self):
        other = weekly(2, [game(2, "C_C", "Gamma", " ALPHA ")], [])
        del other["schedule"]["byes"]
        with self.assertRaisesRegex(SourceFormatError, "^Overlapping NFL kickoffs$"):
            inspect_season("NFL", self.store(self.first, other), self.folder, NOW)

    def test_opponent_placeholders_do_not_establish_club_identity(self):
        for label in ("TBD", "TBA"):
            weeks = []
            for number, club in enumerate(("Alpha", "Beta"), 19):
                row = game(number, club[0] + "_" + label, club, label, "2027-01-10T12:00Z")
                row.update(homeScore=None, awayScore=None)
                weeks.append(weekly(number, [row], []))
            report = inspect_season("NFL", self.store(*weeks), self.folder, NOW)
            self.assertEqual(report["unresolved_codes"], 2)

    def test_playoff_collision_is_private_and_pending_clock_does_not_count(self):
        playoff = weekly(19, [game(19, "B_A", "Beta", "Alpha")], [])
        first = self.first["schedule"]["games"][0]
        later = playoff["schedule"]["games"][0]
        for row in (first, later):
            row.update(start="2027-01-09T18:00Z", awayScore=None, homeScore=None)
        self.store(self.first, playoff)
        result = subprocess.run(
            [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
             "NFL", self.folder / "season.json", "--recheck"],
            capture_output=True, text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(result.stdout)
        self.assertEqual(result.stderr.strip(), "Rejected weekly input. Overlapping NFL kickoffs.")
        later["timeTbd"] = True
        report = inspect_season("NFL", self.store(self.first, playoff), self.folder, NOW)
        self.assertEqual((report["events"], report["unconfirmed"]), (2, 1))

    def test_conflicting_or_malformed_byes_are_rejected(self):
        manifest = self.store(self.first)
        for byes in (["Alpha"], ["Beta"], [" beta "], ["Gamma", "Gamma"],
                     ["New City", "NEW  city"], ["  "], [True], "Alpha", None):
            self.first["schedule"]["byes"] = byes
            with self.subTest(byes=byes), self.assertRaises(SourceFormatError):
                inspect("NFL", manifest, self.first, NOW)

    def test_complete_weeks_require_the_same_clubs_in_any_order(self):
        for byes in (["Beta"], ["Beta", "Other"], ["Beta", "Delta", "Other"]):
            self.second["schedule"]["byes"] = byes
            for weeks in ((self.first, self.second), (self.second, self.first)):
                manifest = self.store(*weeks)
                with self.subTest(byes=byes), self.assertRaisesRegex(
                    SourceFormatError, "^Inconsistent NFL weekly roster$"
                ):
                    inspect_season("NFL", manifest, self.folder, NOW)

    def test_mappings_must_agree_before_final_scores_reach_the_builder(self):
        for codes, away, home in [("C_A", "Alpha", "Gamma"), ("C_X", "Gamma", "Alpha")]:
            self.second["schedule"]["games"] = [game(2, codes, away, home, "2026-12-19T00:00Z")]
            for weeks in ((self.first, self.second), (self.second, self.first)):
                manifest = self.store(*weeks)
                with self.subTest(codes=codes), self.assertRaisesRegex(
                    SourceFormatError, "^Inconsistent NFL team identity$"
                ):
                    schedules(self.folder, "nfl", manifest, NOW)

    def test_byes_rotate_and_postseason_can_have_fewer_teams(self):
        playoff = weekly(19, [game(19, "B_A", "Beta", "Alpha", "2026-12-20T00:00Z")], [])
        manifest = self.store(playoff, self.second, self.first)
        report = inspect_season("NFL", manifest, self.folder, NOW)
        self.assertEqual((report["events"], report["weekly_finals"]), (3, 3))
        self.second["schedule"].pop("byes")
        manifest = self.store(self.first, self.second)
        events, names, _ = schedules(self.folder, "nfl", manifest, NOW)
        self.assertEqual(len(events), 2)
        self.assertEqual(names["A"], {"Alpha"})
        self.second["schedule"]["games"][0]["home"] = "Other"
        with self.assertRaises(SourceFormatError):
            inspect_season("NFL", self.store(self.first, self.second), self.folder, NOW)

    def test_unresolved_pair_does_not_supply_a_team_mapping(self):
        self.first["schedule"]["games"][0]["id"] = "2026_01_C_C"
        manifest = self.store(self.first, self.second)
        report = inspect_season("NFL", manifest, self.folder, NOW)
        self.assertEqual(report["unresolved_codes_finals"], 1)
        self.assertEqual(report["weekly_finals"], 2)

    def test_previous_snapshot_is_checked_independently(self):
        current = self.store(self.first, self.second)
        previous = self.folder / "previous"
        self.second["schedule"]["games"][0]["id"] = "2026_02_C_D"
        self.store(self.first, self.second, folder=previous)
        with self.assertRaisesRegex(SourceFormatError, "^Inconsistent NFL team identity$"):
            inspect_season("NFL", current, self.folder, NOW,
                           previous=(previous / "season.json", utc("2026-12-20T23:00Z")))
        self.assertEqual(inspect_season("NFL", current, self.folder, NOW)["events"], 2)

    def test_invalid_later_week_cannot_print_prior_counts_or_names(self):
        self.second["schedule"]["byes"].append("Alpha")
        self.store(self.first, self.second)
        result = subprocess.run(
            [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
             "NFL", self.folder / "season.json", "--recheck"],
            capture_output=True, text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(result.stdout)
        self.assertEqual(result.stderr.strip(), "Rejected weekly input. Invalid NFL bye assignment.")
