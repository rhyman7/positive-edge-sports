import csv
import json
import math
import shutil
import subprocess
import tempfile
import unittest
from datetime import timedelta, timezone
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from evaluation import (
    ArchiveWeeks, _point_selection, archive_entry, archive_status, evaluate, sensitivity, summarize,
)
from forward import review
from preflight import SourceFormatError, utc
from build import season_page
from season import archive_schedule_gaps, duplicate_schedules, integrate, ratings


class WeekCoverage(unittest.TestCase):
    def setUp(self):
        self.index = ArchiveWeeks()
        self.record(0, 0)

    def record(self, week, linked, **patch):
        self.index.register(Path(f"2026_w{week:02}.json"), 2026, week)
        self.index.observe(
            week, dict(week=week, **patch), linked, unique=True,
        )

    def test_numbering_including_zero_and_cross_week_ids(self):
        self.assertEqual(self.index.status(0), "present")
        self.assertEqual(self.index.status(1), "absent")
        self.record(2, 2)
        self.record(2, 3)
        self.record(3, 3)
        for week in (2, 3):
            self.assertEqual(self.index.status(week), "uncertain")
        self.assertEqual(self.index.status(0), "present")

    def test_require_reliable_overlap(self):
        self.index = ArchiveWeeks()
        self.record(1, None)
        self.record(2, 2, backfilled=True)
        self.index.register(Path("2026_w03.json"), 2026, 3)
        self.index.observe(3, {"week": 3}, 3, unique=False)
        self.assertEqual(self.index.status(2), "reconstructed")
        self.record(2, None)
        for week in (1, 2, 3, 4):
            self.assertEqual(self.index.status(week), "uncertain")

    def test_inconsistent_metadata(self):
        for header, game in [(2, 1), (True, 1), (1, True), (1, 2), (1, None)]:
            index = ArchiveWeeks()
            index.register(Path("2026_w01.json"), 2026, header)
            index.observe(header, {"week": game}, 1, unique=True)
            self.assertEqual(index.status(1), "uncertain")


class Scores(unittest.TestCase):
    def test_pairing(self):
        raw, adj, market = summarize([(1, 0.75, 1, 0.5), (0, 0.25, 0, 0.5)])
        self.assertEqual(raw["brier"], 1 / 16)
        self.assertAlmostEqual(raw["loss"], -math.log(0.75))
        self.assertEqual(market["brier"], 0.25)
        self.assertAlmostEqual(market["loss"], math.log(2))
        self.assertEqual(adj["loss"], 0)
        self.assertEqual(adj["bins"], [[0, 1, 0, 0], [4, 1, 1, 1]])

    def test_invalid(self):
        for v in [1.01, -0.1, math.nan, math.inf, None, True]:
            with self.assertRaises(ValueError):
                summarize([(0, 0.5, v, 0.5)])
        self.assertEqual(summarize([]), [])

    def test_sensitivity_cannot_silently_drop_unpaired_days(self):
        for rows, days in [([(1, 1, 0, 0)], []), ([], ["2026-11-01"])]:
            with self.assertRaises(SourceFormatError):
                sensitivity(rows, days)

    def test_week_groups(self):
        self.assertEqual(
            sensitivity([(1, 1, 1, 0), (0, 0, 1, 0)], ["2026-11-01", "2026-11-08"]),
            [2, 0, -1, 1],
        )

    def test_script_data(self):
        html = season_page({"label": "</script><script>bad()"}, "2026-12-01")
        self.assertNotIn("</script><script>bad()", html)

    def test_ratings(self):
        side = dict(raw=0.1, adj=0.1, sr=50, rush=0.08)
        side["pass"] = 0.11
        team = {"net": 0, "rk": {"net": 1}, "off": side, "def": side}
        data = dict(
            teams={"A": team, "B": team},
            teamCount=2,
            season=2026,
            generatedAt="2026-11-10T00:00Z",
        )
        self.assertEqual(ratings(data, 2026, utc("2026-11-11T00:00Z"))["A"][0], 0)
        for field, v in [("sr", 101), ("adj", float("nan"))]:
            with self.assertRaises(ValueError):
                ratings(
                    {
                        **data,
                        "teams": {"A": {**team, "off": {**side, field: v}}, "B": team},
                    },
                    2026,
                    utc("2026-11-11T00:00Z"),
                )


FIRST_ID = "2026_01_V_H"
SECOND_ID = "2026_02_V_H"
THIRD_ID = "2026_03_V_H"


class Archive(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.log = self.root / "data/forecast_log"
        self.log.mkdir(parents=True)
        self.docs = self.root / "docs"
        (self.docs / "archive").mkdir(parents=True)
        self.now = utc("2026-11-13T00:00Z")
        self.ko = "2026-11-12T18:00Z"
        self.row = dict(
            season=2026,
            source="live",
            at="2026-11-12 17:00",
            kickoff=self.ko,
            game_id=FIRST_ID,
            home="H",
            away="V",
            model_margin=2,
            proj_margin=3,
            market_spread=4,
            model_total=40,
            proj_total=41,
            market_total=42,
        )
        self.game = dict(
            id=FIRST_ID,
            away="V",
            home="H",
            kickoff=self.ko,
            frozen_at="2026-11-12 17:55 UTC",
            win=dict(raw=0.6, adj=0.7, market=0.8),
            game_id=123,
            backfilled=False,
        )
        self.outcome = {
            "123": dict(time=utc(self.ko), generated=self.now, codes=["V", "H"], score=[17, 21])
        }
        self.bad = "league,at,reason\n"
        self.rows = [self.row]

    def run_eval(self, scores=(21, 17), *, extra=None, extra_results=None, league="cfb",
                 archive_commit=None):
        self.checks = {}
        self.archive = {}
        self.weeks = ArchiveWeeks()
        self.verified = set()
        (self.log / "known_bad.csv").write_text(self.bad)
        with (self.log / f"{league}_2026.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.row)
            writer.writeheader()
            writer.writerows(self.rows)
        w = dict(
            season=2026,
            week=1,
            games={FIRST_ID: self.game, **(extra or {})},
            results={FIRST_ID: dict(home_score=scores[0], away_score=scores[1]), **(extra_results or {})},
        )
        (self.docs / "archive/2026_w01.json").write_text(json.dumps(w))
        return evaluate(
            league,
            self.root,
            self.docs,
            2026,
            self.outcome,
            self.now,
            self.verified,
            self.checks,
            self.archive,
            archive_weeks=self.weeks, archive_commit=archive_commit,
        )

    def assert_rejected(self, path, text, message):
        path.write_text(text)
        verified = set()
        with self.assertRaisesRegex(SourceFormatError, message):
            evaluate("cfb", self.root, self.docs, 2026, self.outcome,
                     utc("2026-11-13T00:00Z"), verified)
        self.assertFalse(verified)

    def test_duplicate_archive_fields_cannot_replace_scores_or_games(self):
        self.run_eval()
        self.assertEqual(self.verified, {"123"})
        path = self.docs / "archive/2026_w01.json"
        raw = path.read_text()
        for field, prefix in [
            ('"home_score":', '"home_score": 0, '),
            ('"game_id":', '"game_id": 123, '),
            ('"2026_01_V_H":', r'"2026_01_V_\u0048": {}, '),
        ]:
            with self.subTest(field=field):
                self.assert_rejected(path, raw.replace(field, prefix + field, 1),
                                     "Duplicate JSON field")

    def test_ambiguous_forecast_and_exclusion_files_stop_grading(self):
        self.run_eval()
        path = self.log / "cfb_2026.csv"
        header, row = path.read_text().splitlines()
        for columns, values in [
            ("source," + header, "rebuilt," + row),
            (" ," + header, "unused," + row),
            (header, row + ",extra"),
            (header, row.rsplit(",", 1)[0]),
            (header, '"' + row),
            (header.replace("proj_margin", "other"), row),
        ]:
            with self.subTest(columns=columns, values=values):
                self.assert_rejected(path, columns + "\n" + values + "\n", "forecast CSV")
        self.run_eval()
        for bad in ["", "league,reason\n", "league,league,at\ncfb,nfl,2026-11-12 17:00\n"]:
            with self.subTest(bad=bad):
                self.assert_rejected(self.log / "known_bad.csv", bad, "forecast CSV")

    def test_quoted_multiline_exclusion_keeps_matching_timestamp(self):
        self.bad += 'cfb,2026-11-12 17:00,"flagged,\ncheck"\n'
        self.assertEqual(self.run_eval()["n"], 0)

    def test_exclusion_league_cannot_silently_miss_a_flagged_build(self):
        for league in ("", "CFB", "cfb ", " nfl", "unknown"):
            self.bad = f"league,at,reason\n{league},2026-11-12 17:00,flagged\n"
            with self.subTest(league=league):
                with self.assertRaisesRegex(SourceFormatError, "^Invalid exclusion league$"):
                    self.run_eval()
                self.assertFalse(self.verified)
        self.bad = "league,at,reason\nnfl,2026-11-12 17:00,other league\n"
        self.assertEqual(self.run_eval()["n"], 1)

    def test_lookalike_headers_cannot_hide_exclusions_or_reconstruction(self):
        self.run_eval()
        log = self.log / "cfb_2026.csv"
        header, row = log.read_text().splitlines()
        for name in ("League", "league "):
            text = f"league,{name},at\nnfl,cfb,2026-11-12 17:00\n"
            self.assert_rejected(self.log / "known_bad.csv", text, "forecast CSV header")
        self.run_eval()
        for name in ("SOURCE", " source"):
            text = f"{header},{name}\n{row},backfill\n"
            self.assert_rejected(log, text, "forecast CSV header")

    def test_unknown_log_source_cannot_fall_back_to_an_older_live_row(self):
        earlier = dict(self.row, at="2026-11-11 17:00")
        for source in ("", "LIVE", "live ", "unknown"):
            self.rows = [earlier, dict(self.row, source=source)]
            with self.subTest(source=source):
                with self.assertRaisesRegex(SourceFormatError, "^Invalid forecast source$"):
                    self.run_eval()
                self.assertFalse(self.verified)
        self.rows = [earlier, dict(self.row, source="backfill")]
        result = self.run_eval()
        self.assertEqual(result["logChecks"], {"Reconstructed log rows": 1})
        self.assertEqual(result["nPoint"], 1)

    def test_invalid_live_key_cannot_select_an_older_forecast(self):
        earlier = dict(self.row, at="2026-11-10 12:00", proj_margin=10)
        for league in ("nfl", "cfb"):
            for at in ("2026-11-11 18:00", "2026-11-12 17:00"):
                for key in ("", FIRST_ID + " ", " " + FIRST_ID, FIRST_ID + "\n",
                            "2026_01_v_H", "2026_1_V_H", "2026_01__H", "2026_01_V_Ｈ",
                            "2025_01_V_H", "2026_01_V_Secret", "2026_01_V_" + "H" * 41):
                    self.rows = [earlier, dict(self.row, at=at, game_id=key)]
                    with self.subTest(league=league, at=at, key=key):
                        with self.assertRaisesRegex(SourceFormatError, "^Invalid forecast game ID$"):
                            self.run_eval(league=league)
                        self.assertFalse(self.verified or self.archive or self.checks)

    def test_live_season_is_exact_and_excluded_rows_stay_excluded(self):
        for season in ("2_026", "２０２６", "02026", "2026 ", "+2026", "2025", ""):
            self.rows = [dict(self.row, season=season)]
            with self.subTest(season=season):
                with self.assertRaisesRegex(SourceFormatError, "^Invalid forecast season$"):
                    self.run_eval()
                self.assertFalse(self.verified)
        self.bad += "cfb,2026-11-12 16:00,excluded\n"
        self.rows = [self.row, dict(self.row, source="backfill", game_id=""),
                     dict(self.row, at="2026-11-12 16:00", game_id="")]
        self.assertEqual(self.run_eval()["logChecks"], {
            "Reconstructed log rows": 1, "Invalid or flagged log rows": 1,
        })

    def test_college_punctuation_and_week_zero_remain_valid(self):
        self.game.update(away="A&M", home="H-X")
        self.row.update(away="A&M", home="H-X")
        self.outcome["123"]["codes"] = ["A&M", "H-X"]
        self.run_eval()
        path = self.docs / "archive/2026_w01.json"
        log = self.log / "cfb_2026.csv"
        key = "2026_00_A&M_H-X"
        for file in (path, log):
            file.write_text(file.read_text().replace(FIRST_ID, key))
        report = evaluate("cfb", self.root, self.docs, 2026, self.outcome,
                          utc("2026-11-13T00:00Z"))
        self.assertEqual((report["n"], report["nPoint"]), (1, 1))
        self.rows = [dict(self.row, game_id=key)]
        with self.assertRaisesRegex(SourceFormatError, "^Invalid forecast game ID$"):
            self.run_eval(league="nfl")

    def test_archive_replay_rejects_a_changed_score_or_key(self):
        self.run_eval()
        original = (self.docs / "archive/2026_w01.json").read_bytes()
        for changed in (original.replace(b'"home_score": 21', b'"home_score": 20'),
                        original.replace(FIRST_ID.encode(), SECOND_ID.encode())):
            self.assertNotEqual(changed, original)
            with patch.object(Path, "read_bytes", side_effect=[original, changed]):
                with self.assertRaisesRegex(SourceFormatError, "^Archive changed during evaluation$"):
                    self.run_eval()
            self.assertFalse(self.verified or self.checks or self.archive or self.weeks.files)

    def replay(self):
        """Re-evaluate the current files into the same caller-owned outputs."""
        return evaluate(
            "cfb", self.root, self.docs, 2026, self.outcome, self.now,
            self.verified, self.checks, self.archive, archive_weeks=self.weeks,
        )

    def test_replay_files_keep_college_exclusions_and_prior_evidence(self):
        self.bad += "cfb,2026-11-12 17:55,synthetic\n"
        baseline = self.run_eval()
        self.assertEqual(baseline["probabilityExclusions"], {"Flagged freeze": 1})
        files = {p: sha256(p.read_bytes()).hexdigest() for p in self.root.rglob("*") if p.is_file()}

        def replay():
            return evaluate("cfb", self.root, self.docs, 2026, self.outcome, self.now,
                            self.verified, self.checks, self.archive, archive_weeks=self.weeks,
                            file_hashes=files)

        self.assertEqual(replay(), baseline)
        before = (self.verified.copy(), self.checks.copy(), self.archive.copy(), self.weeks.files.copy())
        flags = self.log / "known_bad.csv"
        flags.write_text("league,at,reason\n")
        with self.assertRaisesRegex(SourceFormatError, "^Football inputs changed after collection$"):
            replay()
        self.assertEqual((self.verified, self.checks, self.archive, self.weeks.files), before)
        flags.write_text(self.bad)
        self.assertEqual(replay(), baseline)

    def test_shared_check_and_archive_destination_is_rejected(self):
        self.run_eval()
        before = self.checks.copy()
        with self.assertRaisesRegex(ValueError, "separate outputs"):
            evaluate("cfb", self.root, self.docs, 2026, self.outcome, self.now,
                     checks=self.checks, archive=self.checks)
        self.assertEqual(self.checks, before)

    def test_bad_retrospective_metrics_cannot_replace_prior_evidence(self):
        self.run_eval(scores=(18, 17))
        before = (self.checks.copy(), self.archive.copy(), self.weeks.files.copy())
        self.outcome["123"]["score"] = [17, 18]
        correct = summarize([(1, 0.6, 0.7, 0.8)])
        changes = [
            ((0, "brier"), True),
            ((1, "brier"), math.nextafter(correct[1]["brier"], 1)),
            ((2, "loss"), math.nan),
            ((1, "bins"), []),
            ((0, "bins", 0, 0), 2),
            ((1, "bins", 0, 1), True),
            ((2, "bins", 0, 2), 0.1),
            ((2, "bins", 0, 3), 0),
        ]
        invalid = [[], correct[:2], correct[::-1]]
        for path, value in changes:
            altered = json.loads(json.dumps(correct))
            target = altered
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value
            invalid.append(altered)
        for i, reports in enumerate(invalid):
            with self.subTest(case=i), patch("evaluation.summarize", return_value=reports):
                with self.assertRaisesRegex(SourceFormatError, "^Inconsistent probability report$"):
                    self.replay()
                self.assertFalse(self.verified)
                self.assertEqual((self.checks, self.archive, self.weeks.files), before)
        self.assertEqual(self.replay()["evaluations"], correct)
        self.assertEqual(self.verified, {"123"})

    def test_withdrawn_probability_and_single_week_cannot_keep_old_metrics(self):
        result = self.run_eval()
        with patch("evaluation.sensitivity", return_value=[2, 0, 0, 0]):
            with self.assertRaises(SourceFormatError):
                self.replay()
        self.outcome["123"]["score"] = None
        with patch("evaluation.summarize", return_value=result["evaluations"]):
            with self.assertRaises(SourceFormatError):
                self.replay()
        self.assertEqual(self.replay()["evaluations"], [])
        self.assertFalse(self.verified)

    def test_week_sensitivity_reconciles_uneven_groups_across_new_year(self):
        # Dec 31 and Jan 3 share an ISO week. Monday starts the next one.
        self.now = utc("2027-01-07T00:00Z")
        self.rows = []
        self.outcome = {}
        games, results = {}, {}
        for i, day in enumerate(("2026-12-31", "2027-01-03", "2027-01-04")):
            key, gid = f"2026_{i + 1:02d}_V_H", str(123 + i)
            kickoff = day + "T18:00Z"
            self.rows.append(dict(self.row, game_id=key, at=day + " 17:00", kickoff=kickoff))
            games[key] = dict(self.game, id=key, game_id=int(gid), kickoff=kickoff,
                              frozen_at=day + " 17:55", win=dict(raw=0.5, adj=1, market=0))
            scores = [0, 7] if i < 2 else [7, 0]
            results[key] = dict(away_score=scores[0], home_score=scores[1])
            self.outcome[gid] = dict(time=utc(kickoff), generated=self.now, codes=["V", "H"], score=scores)
        self.game = games.pop(FIRST_ID)
        results.pop(FIRST_ID)
        baseline = self.run_eval((7, 0), extra=games, extra_results=results)
        expected = [2, -1 / 3, -1, 1]
        self.assertEqual(baseline["sensitivity"], expected)
        self.assertEqual((baseline["start"], baseline["end"]), ("2026-12-31", "2027-01-04"))
        # These same instants now land on different local dates, including
        # Sunday UTC presented as Monday. Replay must keep the UTC grouping.
        for event in self.outcome.values():
            event["time"] = event["time"].astimezone(timezone(timedelta(hours=9)))
        self.assertEqual(self.replay(), baseline)
        for invalid in (None, expected[:3], [3, -1 / 3, -1, 1], [2, 0, -1, 1],
                        [2, -1 / 3, 1, -1], [2, -1 / 3, -1, True], [2, -1 / 3, -1, 0]):
            with self.subTest(invalid=invalid), patch("evaluation.sensitivity", return_value=invalid):
                with self.assertRaises(SourceFormatError):
                    self.replay()

    def test_summary_failure_cannot_publish_verification(self):
        with patch("evaluation.summarize", side_effect=ValueError("synthetic failure")):
            with self.assertRaisesRegex(ValueError, "synthetic failure"):
                self.run_eval()
        self.assertFalse(self.verified or self.checks or self.archive or self.weeks.files)
        self.assertEqual(self.replay()["pointCoverage"]["verified"], 1)
        self.assertEqual(self.verified, {"123"})

    def test_changed_second_archive_does_not_leave_first_week_verified(self):
        self.run_eval()
        first = (self.docs / "archive/2026_w01.json").read_bytes()
        other = dict(self.game, id=SECOND_ID, game_id=124)
        second = json.dumps(dict(season=2026, week=2, games={SECOND_ID: other})).encode()
        (self.docs / "archive/2026_w02.json").write_bytes(second)
        with patch.object(Path, "read_bytes", side_effect=[first, second, first, second + b" "]):
            with self.assertRaisesRegex(SourceFormatError, "^Archive changed during evaluation$"):
                self.run_eval()
        self.assertFalse(self.verified or self.checks or self.archive or self.weeks.files)

    def test_failed_replay_preserves_only_the_prior_completed_review(self):
        self.game["week"] = self.outcome["123"]["week"] = 1
        self.run_eval(scores=(18, 17))
        self.assertEqual(self.checks, {"123": "Score conflict"})
        prior = self.archive.copy()
        path = self.docs / "archive/2026_w01.json"
        week = json.loads(path.read_bytes())
        week["results"][FIRST_ID]["home_score"] = 21
        path.write_text(json.dumps(week))
        other = dict(self.game, id=SECOND_ID, game_id=124, week=2, frozen_at="malformed")
        self.outcome["124"] = dict(self.outcome["123"], week=2)
        second = dict(season=2026, week=2, games={SECOND_ID: other},
                      results={SECOND_ID: dict(home_score=21, away_score=17)})
        (self.docs / "archive/2026_w02.json").write_text(json.dumps(second))
        with self.assertRaisesRegex(SourceFormatError, "^Invalid forecast timestamp$"):
            self.replay()
        self.assertFalse(self.verified)
        self.assertEqual(self.checks, {"123": "Score conflict"})
        self.assertEqual(self.archive, prior)
        self.assertEqual(self.weeks.files, {1})
        self.assertEqual(self.weeks.status(2), "absent")

    def prospective_panel(self):
        self.ko = "2026-12-20T18:00Z"
        self.game.update(kickoff=self.ko, frozen_at="2026-12-20 17:55 UTC", week=1)
        self.row.update(kickoff=self.ko, at="2026-12-20 17:00")
        self.now = utc("2026-12-21T00:00Z")
        self.outcome["123"].update(time=utc(self.ko), generated=self.now, week=1)
        return dict(meta=dict(season=2026, generated="2026-12-13 12:00 UTC"),
                    slate=dict(games=[self.game]))

    def test_verified_weekly_pair_cannot_change_between_evaluation_and_review(self):
        panel = self.prospective_panel()
        event = self.outcome["123"]

        def frozen():
            return review("cfb", panel, self.outcome, self.verified, self.now,
                          self.checks, self.archive)

        self.run_eval()
        original = frozen()
        for pair in ([21, 17], [17, 22], [21, 21], [17.0, 21]):
            event["score"][:] = pair
            with self.subTest(pair=pair), self.assertRaisesRegex(
                SourceFormatError, "^Inconsistent forward verification$"
            ):
                frozen()
        event["score"][:] = [21, 17]
        self.replay()
        self.assertEqual(frozen()["counts"], {"Unverified": 1})
        self.assertIsNone(self.archive["123"].confirmed)
        event["score"][:] = [17, 21]
        self.replay()
        self.assertEqual(frozen(), original)
        event["score"][:] = [21, 21]
        self.run_eval((21, 21))
        self.assertEqual(frozen()["counts"], {"Tie": 1})
        event["score"][:] = [17, 21]
        with self.assertRaises(SourceFormatError):
            frozen()

    def test_replay_commit_bounds_all_log_rows_before_selection(self):
        # A later review clock cannot authorize the next minute in this revision.
        minute = utc("2026-11-12T17:00Z")
        event = dict(self.outcome["123"], score=None)
        self.game["frozen_at"] = "2026-11-12 17:00"
        for league, key in (("nfl", FIRST_ID), ("cfb", "123")):
            self.outcome = {key: event}
            self.bad = "league,at,reason\n" + league + ",2026-11-12 17:02,private\n"
            self.rows = [self.row]
            baseline = self.run_eval((None, None), league=league)
            for clock in (minute, minute.astimezone(timezone(timedelta(hours=-5))),
                          minute + timedelta(seconds=59)):
                self.assertEqual(self.run_eval((None, None), league=league, archive_commit=clock), baseline)
                self.assertEqual(self.archive[key].pending_forecast, "Same-minute live match")
            for extra in (
                dict(self.row, at="2026-11-12 17:01 UTC"),
                dict(self.row, at="2026-11-12 17:02"),
                dict(self.row, at="2026-11-12 17:03", source="backfill"),
                dict(self.row, at="2026-11-12 18:00"),
                dict(self.row, at="2026-11-13 00:00", game_id=SECOND_ID),
            ):
                self.rows = [self.row, extra]
                with self.subTest(league=league, source=extra["source"], minute=extra["at"]):
                    with self.assertRaisesRegex(SourceFormatError, "^Forecast entry after board commit$"):
                        self.run_eval((None, None), league=league, archive_commit=minute + timedelta(seconds=59))
                    self.assertFalse(self.verified or self.checks or self.archive or self.weeks.files)

    def test_replay_commit_failure_preserves_previous_verified_evidence(self):
        self.run_eval(archive_commit=self.now)
        before = (self.verified.copy(), self.checks.copy(), self.archive.copy(), self.weeks.files.copy())
        self.assertEqual(self.verified, {"123"})
        # Even a row that cannot be scored must belong to the selected revision.
        with (self.log / "cfb_2026.csv").open("a", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=self.row)
            writer.writerow(dict(self.row, at="2026-11-12 23:00", source="backfill"))
        self.outcome["123"]["score"] = None
        with self.assertRaisesRegex(SourceFormatError, "^Forecast entry after board commit$"):
            evaluate("cfb", self.root, self.docs, 2026, self.outcome, self.now,
                     self.verified, self.checks, self.archive, archive_weeks=self.weeks,
                     archive_commit=utc("2026-11-12T22:59:59.999999Z"))
        self.assertEqual((self.verified, self.checks, self.archive, self.weeks.files), before)

    def test_archive_commit_must_follow_kickoff_for_either_league(self):
        start = utc(self.ko)
        event = self.outcome["123"]
        for league, gid in (("nfl", FIRST_ID), ("cfb", "123")):
            self.outcome = {gid: event}
            self.run_eval(league=league)
            self.assertEqual(self.verified, {gid})
            for clock in (start - timedelta(seconds=1), start, start.astimezone(timezone(timedelta(hours=-5)))):
                with self.subTest(league=league, clock=clock), self.assertRaisesRegex(
                    SourceFormatError, "^" + league.upper() + " archive score at or before kickoff$"
                ):
                    self.run_eval(league=league, archive_commit=clock)
                self.assertFalse(self.verified or self.archive or self.checks or self.weeks.files)
            self.run_eval(league=league, archive_commit=start + timedelta(seconds=1))
            self.assertEqual(self.verified, {gid})

    def test_archive_commit_bounds_pregame_freeze_without_a_final(self):
        minute = utc("2026-11-12T17:55Z")
        self.outcome.clear()
        for league in ("nfl", "cfb"):
            for clock in (minute, minute.astimezone(timezone(timedelta(hours=-5))), minute + timedelta(seconds=59)):
                self.run_eval((None, None), league=league, archive_commit=clock)
                self.assertEqual(list(self.checks.values()), ["No verified final"])
            with self.subTest(league=league), self.assertRaisesRegex(
                SourceFormatError, "^" + league.upper() + " archive freeze after board commit$"
            ):
                self.run_eval((None, None), league=league, archive_commit=minute - timedelta(microseconds=1))
            self.assertFalse(self.verified or self.archive or self.checks or self.weeks.files)

    def test_archive_commit_freeze_check_preserves_exclusions(self):
        clock = utc("2026-11-12T17:50Z")
        self.outcome["123"]["score"] = None
        self.game["backfilled"] = True
        self.run_eval((None, None), archive_commit=clock)
        self.assertEqual(self.checks["123"], "Reconstructed archive")
        self.game["backfilled"] = False
        self.run_eval((None, None), extra={SECOND_ID: dict(self.game, id=SECOND_ID)}, archive_commit=clock)
        self.assertEqual(self.checks["123"], "Ambiguous event identity")
        for invalid in (None, "invalid", "2026-11-12 18:00", "2026-11-12 18:01"):
            self.game["frozen_at"] = invalid
            self.run_eval((None, None), archive_commit=clock)
            self.assertEqual(self.checks["123"], "No verified final")

    def test_archive_commit_from_revision_metadata_reaches_both_leagues(self):
        for league, gid in (("nfl", FIRST_ID), ("cfb", "123")):
            with self.subTest(league=league):
                self.outcome = {gid: next(iter(self.outcome.values()))}
                self.run_eval(league=league)
                base = self.root / league
                folder = base / league / "data"
                folder.mkdir(parents=True)
                (folder / "season.json").write_text('{"season":2026}')
                (folder / "epa.json").write_text('{}')
                board = base / "fb-value-board"
                shutil.copytree(self.log, board / "data/forecast_log")
                docs = board / "docs" / ("cfb" if league == "cfb" else "")
                shutil.copytree(self.docs, docs)
                (docs / "data.json").write_text('{"meta":{"season":2026,"generated":"2026-11-12 17:55"}}')
                refs = base / "revisions.json"
                with patch("season.schedules", return_value=(self.outcome, {}, 0)), patch(
                    "season.ratings", return_value={}
                ), patch("season.football_history") as history:
                    refs.write_text(json.dumps({"fb-value-board": "a" * 40, "boardCommittedAt": self.ko}))
                    with self.assertRaisesRegex(SourceFormatError, "archive score at or before kickoff"):
                        integrate(base, league, self.now)
                    refs.write_text('{"boardCommittedAt":null}')
                    with self.assertRaisesRegex(SourceFormatError, "Invalid source timestamp"):
                        integrate(base, league, self.now)
                    history.assert_not_called()

    def test_archive_commit_checks_before_weekly_final_and_keeps_exclusions(self):
        start = utc(self.ko)
        self.outcome["123"]["score"] = None
        with self.assertRaisesRegex(SourceFormatError, "archive score at or before kickoff"):
            self.run_eval(archive_commit=start)
        for pair, expected in (((None, None), "No score"), ((0, None), "Incomplete score"),
                               ((False, 1), "Invalid score")):
            self.run_eval(pair, archive_commit=start)
            self.assertEqual(self.archive["123"].label, expected)
        self.game["backfilled"] = True
        self.run_eval(archive_commit=start)
        self.assertEqual(self.checks["123"], "Reconstructed archive")
        self.game["backfilled"] = False
        self.run_eval(extra={SECOND_ID: dict(self.game, id=SECOND_ID)}, archive_commit=start)
        self.assertEqual(self.checks["123"], "Ambiguous event identity")
        self.assertFalse(self.verified)

    def test_archive_commit_failure_in_later_week_cannot_replace_prior_evidence(self):
        self.run_eval((18, 17))
        prior = (self.checks.copy(), self.archive.copy(), self.weeks.files.copy())
        first = self.docs / "archive/2026_w01.json"
        corrected = json.loads(first.read_text())
        corrected["results"][FIRST_ID]["home_score"] = 21
        first.write_text(json.dumps(corrected))
        second = dict(self.game, id=SECOND_ID, game_id=124, kickoff="2026-11-12T19:00:00.000001Z")
        (self.docs / "archive/2026_w02.json").write_text(json.dumps(dict(
            season=2026, week=2, games={SECOND_ID: second},
            results={SECOND_ID: dict(away_score=0, home_score=0)},
        )))
        with self.assertRaisesRegex(SourceFormatError, "archive score at or before kickoff"):
            evaluate("cfb", self.root, self.docs, 2026, self.outcome, self.now,
                     self.verified, self.checks, self.archive, archive_weeks=self.weeks,
                     archive_commit=utc("2026-11-12T19:00Z"))
        self.assertFalse(self.verified)
        self.assertEqual((self.checks, self.archive, self.weeks.files), prior)

    def test_archive_commit_rejects_bad_clocks_and_preserves_prior_review(self):
        self.run_eval()
        before = (self.verified.copy(), self.archive.copy(), self.checks.copy(), self.weeks.files.copy())
        for clock in (self.now + timedelta(seconds=1), self.now.replace(tzinfo=None), "private", False):
            with self.subTest(clock=clock), self.assertRaisesRegex(SourceFormatError, "^Invalid archive commit time$"):
                evaluate("cfb", self.root, self.docs, 2026, self.outcome, self.now,
                         self.verified, self.checks, self.archive, archive_weeks=self.weeks,
                         archive_commit=clock)
            self.assertEqual((self.verified, self.archive, self.checks, self.weeks.files), before)

    def test_retrospective_scores_require_a_valid_weekly_clock(self):
        tick = timedelta(microseconds=1)
        start = utc(self.ko)
        event = self.outcome["123"]
        for league, gid in (("nfl", FIRST_ID), ("cfb", "123")):
            self.outcome = {gid: event}
            for updated in [None, "private value", start.replace(tzinfo=None),
                            start - tick, start, self.now + tick]:
                event["generated"] = updated
                with self.subTest(league=league, updated=updated), self.assertRaisesRegex(
                    SourceFormatError, "^Invalid weekly final timestamp$"
                ):
                    self.run_eval(league=league)
                self.assertFalse(self.verified or self.archive or self.checks or self.weeks.files)
            for updated in (start + tick, self.now):
                event["generated"] = updated.astimezone(timezone(timedelta(hours=-5)))
                result = self.run_eval(league=league)
                self.assertEqual(self.verified, {gid})
                self.assertEqual((result["n"], result["nPoint"]), (1, 1))

    def test_replay_at_an_earlier_clock_cannot_use_a_later_final(self):
        self.run_eval((18, 17))
        self.assertEqual(self.checks, {"123": "Score conflict"})
        self.outcome["123"]["score"] = [17, 18]
        clock = self.now
        self.now -= timedelta(microseconds=1)
        with self.assertRaisesRegex(SourceFormatError, "^Invalid weekly final timestamp$"):
            self.replay()
        self.assertFalse(self.verified)
        self.assertEqual(self.checks, {"123": "Score conflict"})
        self.assertIsNone(self.archive["123"].confirmed)
        self.now = clock
        self.assertEqual(self.replay()["pointCoverage"]["verified"], 1)

    def test_all_weekly_candidates_need_clocks_even_without_archive_entries(self):
        event = self.outcome["123"].copy()
        self.outcome["124"] = event
        for field in ("time", "generated"):
            with self.subTest(field=field):
                old = event.pop(field)
                with self.assertRaisesRegex(SourceFormatError, "^Invalid weekly final timestamp$"):
                    self.run_eval()
                self.assertFalse(self.verified or self.archive or self.checks)
                event[field] = old
        event.update(score=None, time=None)
        result = self.run_eval()
        self.assertEqual((result["finals"], result["nPoint"]), (1, 1))

    def test_weekly_values_cannot_coerce_to_archive_integers(self):
        for pair in ([True, 21], [1, 21.0], [1], [1, 21, 0], [None, 21], "12"):
            self.outcome["123"]["score"] = pair
            with self.subTest(pair=pair), self.assertRaises(SourceFormatError):
                self.run_eval((21, 1))
            self.assertFalse(self.verified or self.checks or self.archive)

    def test_replay_withdraws_conflicting_grade_and_can_restore_it(self):
        panel = self.prospective_panel()
        self.run_eval()
        path = self.docs / "archive/2026_w01.json"
        week = json.loads(path.read_bytes())
        for score, graded, reason in (
            (21, 1, "Scores agree"), (18, 0, "Score conflict"),
            (None, 0, "Archive score missing"), (21, 1, "Scores agree"),
        ):
            with self.subTest(score=score):
                week["results"][FIRST_ID]["home_score"] = score
                path.write_text(json.dumps(week))
                result = self.replay()
                self.assertEqual(result["pointCoverage"]["verified"], graded)
                self.assertEqual(self.verified, {"123"} if graded else set())
                frozen = review("cfb", panel, self.outcome, self.verified, self.now,
                                self.checks, self.archive)
                self.assertEqual((frozen["size"], frozen["graded"]), (1, graded))
                self.assertEqual(frozen["audit"][0]["reason"], reason)
                if not graded:
                    self.assertIsNone(frozen["audit"][0]["outcome"])
                    self.assertEqual(frozen["results"], [])

    def test_archive_schedule_gap_requires_unique_original_and_clears_when_timed(self):
        self.outcome = {}
        self.game["week"] = 1
        path = self.docs / "archive/2026_w02.json"
        # Even a reconstructed copy must keep a repeated event out of the queue.
        other = dict(self.game, id=SECOND_ID, backfilled=True, week=2)
        path.write_text(json.dumps(dict(season=2026, week=2, games={SECOND_ID: other})))
        self.run_eval()

        def gaps():
            return archive_schedule_gaps(self.archive, self.weeks, self.outcome, self.now)

        self.assertEqual(gaps(), [])
        self.assertEqual(self.weeks.original_files, {})
        path.unlink()
        self.replay()
        row = dict(id="123", time=utc(self.ko).isoformat(), archiveWeek=1, week=None)
        self.assertEqual(gaps(), [row])
        self.outcome["123"] = dict(time=None, codes=["V", "H"], week=0, score=None)
        self.replay()
        self.assertEqual(gaps(), [dict(row, week=0)])
        self.outcome["123"]["time"] = utc(self.ko)
        self.replay()
        self.assertEqual(gaps(), [])
        self.assertFalse(self.verified)
        self.assertIsNone(self.archive["123"].confirmed)

    def test_removed_archive_week_clears_ambiguity_and_missing_ids(self):
        self.game["week"] = self.outcome["123"]["week"] = 1
        path = self.docs / "archive/2026_w02.json"
        games = {SECOND_ID: dict(self.game, id=SECOND_ID, week=2),
                 THIRD_ID: dict(self.game, id=THIRD_ID, game_id=125, week=2)}
        path.write_text(json.dumps(dict(season=2026, week=2, games=games)))
        self.run_eval()
        self.assertTrue(self.weeks.duplicates and self.weeks.differences())
        self.assertFalse(self.verified)
        path.unlink()
        self.replay()
        self.assertEqual(self.verified, {"123"})
        self.assertEqual(self.checks, {"123": "Scores agree"})
        self.assertEqual(set(self.archive), {"123"})
        self.assertEqual(self.weeks.files, {1})
        self.assertFalse(self.weeks.duplicates or self.weeks.differences())
        self.assertEqual(self.weeks.status(2), "absent")

    def test_later_archive_identity_error_prevents_partial_verification(self):
        path = self.docs / "archive/2026_w02.json"
        for season, key, embedded, message in (
            (2026.0, SECOND_ID, SECOND_ID, "Invalid archive season"),
            (2025, SECOND_ID, SECOND_ID, "Invalid archive season"),
            (2026, SECOND_ID + " ", SECOND_ID + " ", "Invalid forecast game ID"),
            (2026, SECOND_ID, FIRST_ID, "Inconsistent archive game ID"),
            (2026, FIRST_ID, FIRST_ID, "Duplicate archive game ID"),
        ):
            with self.subTest(season=season, key=key, embedded=embedded):
                game = dict(self.game, id=embedded, game_id=124)
                path.write_text(json.dumps(dict(season=season, week=2, games={key: game})))
                with self.assertRaisesRegex(SourceFormatError, "^" + message + "$"):
                    self.run_eval()
                self.assertFalse(self.verified or self.checks or self.archive or self.weeks.files)

    def test_college_archive_requires_explicit_boolean_origin(self):
        del self.game["backfilled"]
        with self.assertRaisesRegex(SourceFormatError, "^Invalid archive backfill flag$"):
            self.run_eval()
        self.assertFalse(self.verified)
        for flag in (None, 0, 1, "", "false", [], {}):
            self.game["backfilled"] = flag
            with self.subTest(flag=flag):
                with self.assertRaisesRegex(SourceFormatError, "^Invalid archive backfill flag$"):
                    self.run_eval()
                self.assertFalse(self.verified)
        self.game["backfilled"] = True
        self.assertEqual(self.run_eval()["omitted"], {"Reconstructed archive": 1})
        self.assertFalse(self.verified)

    def test_invalid_origin_in_later_week_rejects_before_any_grading(self):
        game = dict(self.game, id=SECOND_ID, game_id=124, backfilled=None)
        path = self.docs / "archive/2026_w02.json"
        path.write_text(json.dumps(dict(season=2026, week=2, games={SECOND_ID: game})))
        with self.assertRaisesRegex(SourceFormatError, "^Invalid archive backfill flag$"):
            self.run_eval()
        self.assertFalse(self.verified or self.checks or self.archive or self.weeks.files)

    def test_nfl_archive_can_omit_backfill_flag_but_cannot_coerce_it(self):
        del self.game["game_id"], self.game["backfilled"]
        self.outcome = {FIRST_ID: self.outcome["123"]}
        self.assertEqual(self.run_eval(league="nfl")["n"], 1)
        self.game["backfilled"] = True
        self.assertEqual(self.run_eval(league="nfl")["n"], 0)
        self.game["backfilled"] = 0
        with self.assertRaisesRegex(SourceFormatError, "^Invalid archive backfill flag$"):
            self.run_eval(league="nfl")
        self.assertFalse(self.verified)

    def status(self):
        return archive_status(self.archive, "123", utc(self.ko), ["V", "H"])

    def test_week_disagreement_does_not_change_event_matching(self):
        self.game["week"] = 1
        self.outcome["123"]["week"] = 1
        before = self.run_eval()
        self.assertEqual(self.weeks.status(1), "present")
        self.assertEqual(self.weeks.status(2), "absent")
        self.assertEqual(self.weeks.differences(), [])
        self.outcome["123"]["week"] = 2
        self.assertEqual(self.run_eval(), before)
        self.assertEqual(self.verified, {"123"})
        self.assertEqual(self.weeks.differences(), [
            dict(id="123", week=2, files=[dict(week=1, gameWeek=1, reconstructed=False)])
        ])
        for week in (1, 2):
            self.assertEqual(self.weeks.status(week), "uncertain")

    def test_same_week_duplicate_schedules_are_score_free(self):
        self.game["week"] = 1
        self.outcome["123"]["week"] = 1
        self.outcome["1230"] = dict(self.outcome["123"], week=2)
        other = dict(self.game, id=SECOND_ID, kickoff="2026-11-12T13:00:00.000001-05:00",
                     away="H", home="V", backfilled=True)
        broken = dict(self.game, id=THIRD_ID, kickoff="bad", away=[], home="X" * 41)
        self.run_eval(extra={SECOND_ID: other, THIRD_ID: broken})
        self.assertEqual(self.weeks.differences(), [])
        self.assertFalse(self.verified)
        self.assertEqual(self.status(), "Ambiguous event identity")
        base = dict(week=1, away="V", home="H", time=utc(self.ko).isoformat())
        self.assertEqual(duplicate_schedules(self.weeks, self.outcome), [
            dict(id="123", weekly=base, entries=[
                dict(base, reconstructed=False),
                dict(base, away="H", home="V", reconstructed=True,
                     time="2026-11-12T18:00:00.000001+00:00"),
                dict(week=1, away=None, home=None, time=None, reconstructed=False),
            ])
        ])

    def test_duplicate_week_evidence_keeps_all_occurrences_without_grading(self):
        self.outcome["123"]["week"] = 1
        self.game["week"] = 1
        other = dict(self.game, id=SECOND_ID, week=2, backfilled=True)
        path = self.docs / "archive/2026_w02.json"
        path.write_text(json.dumps(dict(season=2026, week=2, games={SECOND_ID: other})))
        self.run_eval()
        self.assertFalse(self.verified)
        self.assertEqual(self.status(), "Ambiguous event identity")
        self.assertEqual(self.weeks.differences(), [
            dict(id="123", week=1, files=[
                dict(week=1, gameWeek=1, reconstructed=False),
                dict(week=2, gameWeek=2, reconstructed=True),
            ])
        ])
        row, = duplicate_schedules(self.weeks, self.outcome)
        self.assertEqual([entry["week"] for entry in row["entries"]], [1, 2])
        path.write_text(json.dumps(dict(season=2026, week=7, games={SECOND_ID: other})))
        self.run_eval()
        self.assertIsNone(self.weeks.differences())
        self.assertIsNone(duplicate_schedules(self.weeks, self.outcome))

    def test_week_evidence_requires_exact_id_and_separates_game_metadata(self):
        self.outcome["123"]["week"] = 0
        self.game.update(week=True, backfilled=True, game_id=1230)
        self.run_eval()
        self.assertEqual(self.weeks.differences(), [])
        self.game["game_id"] = 123
        self.run_eval()
        self.assertEqual(self.weeks.differences(), [
            dict(id="123", week=0, files=[dict(week=1, gameWeek=None, reconstructed=True)])
        ])
        self.assertFalse(self.verified)

    def test_archive_score_must_be_whole_before_rounding(self):
        # Write raw JSON numbers so the fixture itself cannot round them.
        path = self.docs / "archive/2026_w02.json"
        for league, first, second in (("cfb", "123", "124"), ("nfl", FIRST_ID, SECOND_ID)):
            base = dict(time=utc(self.ko), generated=self.now, codes=["V", "H"], score=[17, 21])
            self.outcome = {first: base, second: dict(base)}
            game = dict(self.game, id=SECOND_ID, game_id=124, week=2)
            for token, score, valid in (
                ("17.00000000000000001", 17, False),
                ("16.99999999999999999", 17, False),
                ("150.000000000000001", 150, False),
                ("-1e-400", 0, False),
                ("1e-400", 0, False),
                ("1e-999999999999999999999999", 0, False),
                ("17.000", 17, True),
                ("1.5e2", 150, True),
                ("0e-400", 0, True),
            ):
                with self.subTest(league=league, token=token):
                    self.outcome[second]["score"] = [score, 21]
                    week = dict(season=2026, week=2, games={SECOND_ID: game},
                                results={SECOND_ID: dict(away_score="TOKEN", home_score=21.0)})
                    path.write_text(json.dumps(week).replace('"TOKEN"', token))
                    result = self.run_eval(league=league)
                    self.assertEqual(self.verified, {first, second} if valid else {first})
                    self.assertEqual(self.archive[second].label,
                                     "Score recorded" if valid else "Invalid score")
                    self.assertEqual(self.checks[second], "Scores agree" if valid else "Score conflict")
                    self.assertEqual((result["finals"], result["n"], result["nPoint"]), (2, 1, 1))

    def test_archive_probability_range_checked_before_conversion(self):
        self.run_eval()
        path = self.docs / "archive/2026_w01.json"
        raw = path.read_text()
        for token in ("1.00000000000000001", "-1e-400", "9" * 400, "1e9999"):
            with self.subTest(token=token):
                path.write_text(raw.replace('"raw": 0.6', '"raw": ' + token))
                verified = set()
                report = evaluate("cfb", self.root, self.docs, 2026, self.outcome,
                                  utc("2026-11-13T00:00Z"), verified)
                self.assertEqual(verified, {"123"})
                self.assertEqual(report["probabilityExclusions"], {"Invalid probability": 1})
                self.assertEqual((report["n"], report["nPoint"]), (0, 1))

    def test_unusable_probability_container_keeps_verified_result(self):
        for win in (None, [], "unknown", False, {"raw": 0.2, "adj": True, "market": 0.5}):
            with self.subTest(win=win):
                self.game["win"] = win
                report = self.run_eval()
                self.assertEqual(self.verified, {"123"})
                self.assertEqual(report["probabilityExclusions"], {"Invalid probability": 1})
                self.assertEqual((report["n"], report["nPoint"]), (0, 1))
        self.game["win"] = dict(raw=0.0, adj=1.0, market=0.5)
        self.assertEqual(self.run_eval()["n"], 1)

    def test_college_archive_identity_cannot_be_a_decimal_or_boolean(self):
        for value in (123.0, True, None, " 123", "12.3", ""):
            self.game["game_id"] = value
            with self.subTest(value=value):
                with self.assertRaisesRegex(SourceFormatError, "^Invalid archive event ID$"):
                    self.run_eval()
                self.assertFalse(self.verified or self.checks or self.archive)
        self.game["game_id"] = "123"
        self.assertEqual(self.run_eval()["n"], 1)
        # Decimal("1.23e2") stringifies as the otherwise valid ID "123".
        path = self.docs / "archive/2026_w01.json"
        self.assert_rejected(path, path.read_text().replace('"123"', '1.23e2'),
                             "^Invalid archive event ID$")

    def test_archive_missing_or_malformed_results(self):
        for results, label in [
            (None, "Results unavailable"),
            ([], "Results unavailable"),
            ({}, "No score"),
            ({FIRST_ID: None}, "Invalid score"),
            ({FIRST_ID: {"home_score": 10**500, "away_score": 0}}, "Invalid score"),
        ]:
            self.assertEqual(archive_entry(self.game, results).label, label)

    def test_unusable_archive_results_do_not_block_other_games(self):
        # The second game has a weekly final and a unique original entry, but no usable result.
        self.outcome["124"] = dict(self.outcome["123"])
        game = dict(self.game, id=SECOND_ID, game_id=124)
        path = self.docs / "archive/2026_w02.json"
        for fields, label, reason in [
            ({}, "Results unavailable", "Archive score missing"),
            ({"results": None}, "Results unavailable", "Archive score missing"),
            ({"results": []}, "Results unavailable", "Archive score missing"),
            ({"results": {SECOND_ID: None}}, "Invalid score", "Score conflict"),
            ({"results": {SECOND_ID: [17, 21]}}, "Invalid score", "Score conflict"),
            ({"results": {SECOND_ID: {"away_score": 17, "home_score": 10**500}}},
             "Invalid score", "Score conflict"),
        ]:
            with self.subTest(label=label, fields=fields):
                path.write_text(json.dumps(dict(season=2026, week=2, games={SECOND_ID: game}, **fields)))
                result = self.run_eval()
                self.assertEqual(self.archive["124"].label, label)
                self.assertEqual(self.checks["124"], reason)
                self.assertEqual(self.verified, {"123"})
                self.assertEqual((result["finals"], result["n"], result["nPoint"]), (2, 1, 1))
                self.assertEqual(result["omitted"], {"Score disagreement or absent grade": 1})

    def test_matching_unresolved_codes_cannot_verify_a_final(self):
        for away in (None, "", " ", "tBd", " TBA ", "H", " h ", "A" * 41, 7):
            with self.subTest(away=away):
                self.game["away"] = away
                self.outcome["123"]["codes"] = [away, "H"]
                result = self.run_eval()
                self.assertFalse(self.verified)
                self.assertEqual(self.checks["123"], "Unresolved team codes")
                self.assertEqual(
                    archive_status(self.archive, "123", utc(self.ko), [away, "H"]),
                    "Unresolved team codes",
                )
                self.assertEqual((result["finals"], result["n"], result["nPoint"]), (1, 0, 0))
                self.assertEqual(result["omitted"], {"Unresolved team codes": 1})

    def test_unresolved_codes_preserve_other_results_and_origin_checks(self):
        self.outcome["124"] = dict(time=utc(self.ko), generated=self.now, codes=["V", None], score=[17, 21])
        game = dict(self.game, id=SECOND_ID, game_id=124, home=None)
        path = self.docs / "archive/2026_w02.json"
        for rebuilt, label in [(False, "Unresolved team codes"), (True, "Reconstructed archive")]:
            game["backfilled"] = rebuilt
            path.write_text(json.dumps(dict(
                season=2026, week=2, games={SECOND_ID: game},
                results={SECOND_ID: dict(away_score=17, home_score=21)},
            )))
            result = self.run_eval()
            self.assertEqual(self.verified, {"123"})
            self.assertEqual((result["finals"], result["n"], result["nPoint"]), (2, 1, 1))
            self.assertEqual(self.checks["124"], label)
            self.assertEqual(archive_status(self.archive, "124", utc(self.ko), ["V", None]), label)

    def test_malformed_archive_schedule_cannot_verify_a_weekly_final(self):
        for patch in (
            {"kickoff": "unknown"},
            {"kickoff": "2026-11-12T18:00:00.0000001Z"},
            {"kickoff": "2026-11-12T19:00+00:60"},
            {"home": None},
        ):
            original = self.game
            self.game = {**original, **patch}
            self.assertEqual(self.run_eval()["n"], 0)
            self.assertEqual(self.checks["123"], "Kickoff or identity conflict")
            self.assertFalse(self.verified)
            self.game = original

    def test_unrepresentable_live_kickoff_cannot_match_an_archive(self):
        self.row["kickoff"] = "2026-11-12T18:00:00.0000001Z"
        with self.assertRaises(SourceFormatError):
            self.run_eval()
        self.assertFalse(self.verified)

    def test_unrepresentable_archive_time_only_excludes_affected_game(self):
        self.outcome["124"] = dict(self.outcome["123"])
        game = dict(self.game, id=SECOND_ID, game_id=124, kickoff="2026-11-12T18:00:00.0000001Z")
        week = dict(
            season=2026, week=2, games={SECOND_ID: game},
            results={SECOND_ID: dict(away_score=17, home_score=21)},
        )
        (self.docs / "archive/2026_w02.json").write_text(json.dumps(week))
        result = self.run_eval()
        self.assertEqual(self.verified, {"123"})
        self.assertEqual(self.checks["124"], "Kickoff or identity conflict")
        self.assertEqual((result["finals"], result["n"], result["nPoint"]), (2, 1, 1))
        self.assertEqual(result["omitted"], {"Kickoff or identity conflict": 1})

    def test_minute_clocks_must_be_unambiguous(self):
        for value in ["2026-11-12 17:0", "2026-11-12  17:00", "2026-11-31 17:00"]:
            with self.subTest(value=value):
                self.bad = "league,at,reason\ncfb," + value + ",flagged\n"
                with self.assertRaisesRegex(SourceFormatError, "^Invalid forecast timestamp$"):
                    self.run_eval()
                self.assertFalse(self.verified)
        self.bad = "league,at,reason\n"
        self.game["frozen_at"] = "2026-11-12 17:5 UTC"
        with self.assertRaises(SourceFormatError):
            self.run_eval()

    def test_optional_utc_suffix_cannot_bypass_exclusions(self):
        self.bad += "cfb,2026-11-12 17:00 UTC,flagged\n"
        result = self.run_eval()
        self.assertEqual(result["logChecks"], {"Invalid or flagged log rows": 1})
        self.assertEqual((result["nPoint"], result["n"]), (0, 0))
        self.assertEqual(self.verified, {"123"})

    def test_archive_without_weekly_final(self):
        self.outcome = {}
        for score, label in [
            ((0, 0), "Score recorded"),
            ((None, None), "No score"),
            ((1, None), "Incomplete score"),
            ((True, 0), "Invalid score"),
            ((0, -1), "Invalid score"),
            ((1.5, 0), "Invalid score"),
            ((0, 151), "Invalid score"),
        ]:
            with self.subTest(score=score):
                self.assertEqual(self.run_eval(score)["n"], 0)
                self.assertEqual(self.status(), label)
                self.assertEqual(self.checks["123"], "No verified final")
                self.assertFalse(self.verified)

    def test_archive_matches_reference_independently(self):
        self.outcome["123"]["score"] = None
        original = self.game
        for patch, label in [
            (dict(kickoff="2026-11-12T13:00-05:00"), "Score recorded"),
            (dict(kickoff="2026-11-12T18:01Z"), "Different kickoff or teams"),
            (dict(kickoff=None), "Different kickoff or teams"),
            (dict(kickoff="unknown"), "Different kickoff or teams"),
            (dict(home="V", away="H"), "Different kickoff or teams"),
            (dict(backfilled=True), "Reconstructed archive"),
        ]:
            self.game = {**original, **patch}
            self.assertEqual(self.run_eval()["n"], 0)
            self.assertEqual(self.status(), label)
            self.assertFalse(self.verified)

    def test_missing_and_conflicting_grades(self):
        for score, reason in [(None, "Archive score missing"), (20, "Score conflict")]:
            self.assertEqual(self.run_eval((score, 17))["n"], 0)
            self.assertEqual(self.checks["123"], reason)
            self.assertFalse(self.verified)
        self.assertEqual(self.run_eval()["n"], 1)
        self.assertEqual(self.verified, {"123"})

    def test_boolean_is_not_a_score(self):
        self.outcome["123"]["score"] = [17, 1]
        self.assertEqual(self.run_eval((True, 17))["n"], 0)
        self.assertEqual(self.checks["123"], "Score conflict")

    def test_recorded_lead_times_use_exact_instants_and_included_rows(self):
        for hours, bucket, paired in [
            (1, "under6", False), (5, "under6", False),
            (6, "under24", False), (23, "under24", False),
            (24, "under48", True), (47, "under48", True), (48, "atLeast48", True),
        ]:
            with self.subTest(hours=hours):
                at = utc(self.ko) - timedelta(hours=hours)
                self.rows = [dict(self.row, at=at.strftime("%Y-%m-%d %H:%M"),
                                  kickoff="2026-11-12T13:00-05:00")]
                result = self.run_eval()
                self.assertEqual(result["pointTiming"], {
                    "oneHour": {"lead": {bucket: 1}, "mismatch": {}},
                    "day": {"lead": {bucket: 1} if paired else {}, "mismatch": {}},
                })
                self.assertEqual(result["pointCoverage"]["pairs"], {"reused": 1} if paired else {})

    def test_schedule_evidence_separates_exclusions_without_falling_back(self):
        early = dict(self.row, at="2026-11-10 17:00")
        for changes, reason in [
            (dict(away="H", home="V"), "teams"),
            (dict(kickoff="2026-11-12T18:00:00.000001Z"), "kickoff"),
            (dict(away="X", kickoff="2026-11-12T18:01Z"), "both"),
        ]:
            for stage in ("oneHour", "day"):
                with self.subTest(stage=stage, reason=reason):
                    bad = dict(self.row, **changes)
                    if stage == "day":
                        bad["at"] = "2026-11-11 18:00"
                    self.rows = [bad, early] + ([self.row] if stage == "day" else [])
                    result = self.run_eval()
                    self.assertEqual(result["pointTiming"][stage],
                                     {"lead": {}, "mismatch": {reason: 1}})
                    self.assertEqual(result["pointCoverage"][stage], {"matchup": 1})
                    self.assertEqual(result["nPoint"], int(stage == "day"))
                    self.assertEqual(result["n"], 1)
                    self.assertEqual(self.verified, {"123"})
                    self.assertEqual(result["revisions"], [0])

    def test_lead_times_keep_ties_and_respect_source_exclusions(self):
        early = dict(self.row, at="2026-11-10 18:00")
        flagged = dict(self.row, at="2026-11-11 18:00")
        self.rows = [self.row, early, flagged, dict(flagged, source="backfill", at="2026-11-11 17:00")]
        self.bad += "cfb,2026-11-11 18:00,invalid\n"
        self.outcome["123"]["score"] = [17, 17]
        result = self.run_eval((17, 17))
        self.assertEqual(result["pointTiming"]["oneHour"]["lead"], {"under6": 1})
        self.assertEqual(result["pointTiming"]["day"]["lead"], {"atLeast48": 1})
        self.assertEqual(result["n"], 0)
        self.assertEqual(self.run_eval()["pointTiming"], {
            stage: {"lead": {}, "mismatch": {}} for stage in ("oneHour", "day")
        })

    @unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
    def test_point_timing_in_generated_review(self):
        early = dict(self.row, at="2026-11-10 18:00")
        self.rows.append(early)
        paired = self.run_eval()
        self.rows = [early, dict(self.row, home="Other", kickoff="2026-11-12T18:01Z")]
        excluded = self.run_eval()
        self.rows = [self.row, dict(early, kickoff="2026-11-12T18:01Z")]
        day_conflict = self.run_eval()
        page = season_page({"tests": [paired, excluded, day_conflict]}, self.now.isoformat())
        script = page.split("<script>", 1)[1].split("</script>", 1)[0]
        setup, boundary, _ = script.partition("\nconfigure();\n")
        self.assertTrue(boundary)
        stubs = """
const assert = require("node:assert/strict");
const document = {addEventListener(){}}, window = document;
"""
        checks = """
const [paired, excluded, conflict] = data.leagues.tests;
const before = JSON.stringify(data);
const view = pointCoverage(paired);
assert.ok(view.includes('tabindex="0" role="region" aria-label="Recorded time before kickoff"'));
assert.ok(view.includes('1 to under 6 hours</th><td>1</td><td>—</td>'));
assert.ok(view.includes('48 hours or more</th><td>0</td><td>1</td>'));
assert.ok(!view.includes("Schedule mismatches by cutoff"));
const missing = pointCoverage(excluded);
assert.ok(missing.includes('aria-label="Schedule mismatches by cutoff"'));
assert.ok(missing.includes('Both differ</th><td>1</td><td>0</td>'));
assert.ok(!missing.includes("Recorded time before kickoff"));
assert.ok(pointCoverage(conflict).includes('Kickoff only</th><td>0</td><td>1</td>'));
assert.ok(!pointCoverage({...paired, pointTiming:undefined}).includes("Recorded time before kickoff"));
assert.equal(JSON.stringify(data),before);
"""
        subprocess.run(["node"], input=stubs + setup + checks, text=True, check=True)

    def test_fixed_cutoff(self):
        self.rows.append({**self.row, "at": "2026-11-12 17:01", "model_margin": 60})
        v = self.run_eval()
        self.assertEqual(v["n"], 1)
        self.assertEqual(v["point"], [[2, 2], [1, 1], [0, 0], [2, 2], [3, 3], [4, 4]])

    def test_point_errors_cannot_replace_evidence_with_correct_counts(self):
        self.run_eval(scores=(18, 17))
        before = self.checks.copy(), self.archive.copy(), self.weeks.files.copy()
        self.outcome["123"]["score"] = [17, 18]
        for bad in (0, True, math.inf, math.nan, 1.25):
            with self.subTest(rmse=bad), patch("evaluation._rmse", return_value=bad):
                with self.assertRaisesRegex(SourceFormatError, "^Inconsistent point report$"):
                    self.replay()
                self.assertFalse(self.verified)
                self.assertEqual((self.checks, self.archive, self.weeks.files), before)
        self.assertEqual(self.replay()["nPoint"], 1)
        self.assertEqual(self.verified, {"123"})

    def test_point_check_rejects_reordered_sources_and_stale_day_values(self):
        self.rows.append(dict(self.row, at="2026-11-11 18:00", proj_margin=8))
        self.assertEqual(self.run_eval()["revisions"], [1, 4, 1, 5])
        for hourly, earlier in (([3, 2, 4, 40, 41, 42], [8]),
                                ([2, 3, 4, 40, 41, 42], [3])):
            with self.subTest(hourly=hourly), patch("evaluation.point_values", side_effect=[hourly, earlier]):
                with self.assertRaisesRegex(SourceFormatError, "^Inconsistent point report$"):
                    self.replay()

    def test_point_check_rejects_older_fallback_after_mismatch(self):
        self.rows = [dict(self.row, at="2026-11-11 16:59"), dict(self.row, away="X")]
        self.assertEqual(self.run_eval()["nPoint"], 0)
        with patch("evaluation.point_values", side_effect=[[2, 3, 4, 40, 41, 42], [3]]):
            with self.assertRaisesRegex(SourceFormatError, "^Inconsistent point report$"):
                self.replay()

    def test_point_revision_uses_only_paired_games_after_weekly_withdrawal(self):
        # Only the first game has a 24-hour entry. The other game's larger
        # error must never contribute to either side of the revision table.
        self.rows.extend([dict(self.row, at="2026-11-11 18:00", proj_margin=8),
                          dict(self.row, game_id=SECOND_ID, proj_margin=10)])
        self.outcome["124"] = dict(self.outcome["123"], score=[17, 17])
        second = dict(self.game, id=SECOND_ID, game_id=124)
        report = self.run_eval(extra={SECOND_ID: second},
                               extra_results={SECOND_ID: dict(home_score=17, away_score=17)})
        self.assertEqual((report["nPoint"], report["n"]), (2, 1))
        self.assertEqual(report["point"][1], [5.5, math.sqrt(50.5)])
        self.assertEqual(report["revisions"], [1, 4, 1, 5])
        self.outcome["123"]["score"] = None
        revised = self.replay()
        self.assertEqual(self.verified, {"124"})
        self.assertEqual((revised["nPoint"], revised["n"]), (1, 0))
        self.assertEqual(revised["point"][1], [10, 10])
        self.assertEqual(revised["revisions"], [0])

    def test_point_selection_rechecks_the_last_eligible_log_time(self):
        older = utc("2026-11-12T16:59Z")
        latest = utc("2026-11-12T17:00Z")
        entries = {(utc(self.ko), at, "V", "H") for at in (older, latest, latest + timedelta(minutes=1))}
        row = dict(self.row, at="2026-11-12 16:59", proj_margin="3")
        wrong_id = dict(row, at=self.row["at"], game_id=SECOND_ID)
        for selected in (None, (older, row), (latest, row), (latest, wrong_id)):
            with self.subTest(selected=selected), self.assertRaisesRegex(SourceFormatError, "Inconsistent point report"):
                _point_selection(FIRST_ID, entries, selected, 1, self.outcome["123"], ("proj_margin",))

    def test_revision_pair(self):
        self.rows.append({**self.row, "at": "2026-11-11 17:00", "proj_margin": 8})
        self.assertEqual(self.run_eval()["revisions"], [1, 4, 1, 5])

    def test_distinguish_carried_entry_from_repeated_value(self):
        first = {**self.row, "at": "2026-11-11 18:00"}
        self.rows = [first]
        result = self.run_eval()
        self.assertEqual(result["revisions"], [1, 1, 1, 0])
        self.assertEqual(result["pointCoverage"], {
            "verified": 1, "oneHour": {}, "day": {}, "pairs": {"reused": 1},
        })
        self.rows.append(self.row)
        self.assertEqual(self.run_eval()["pointCoverage"]["pairs"], {"unchanged": 1})
        self.rows.append({**self.row, "at": "2026-11-12 17:01", "proj_margin": 10})
        self.assertEqual(self.run_eval()["pointCoverage"]["pairs"], {"unchanged": 1})
        self.bad += "cfb,2026-11-12 17:00,invalid\n"
        self.assertEqual(self.run_eval()["pointCoverage"]["pairs"], {"reused": 1})

    def test_point_coverage_exclusions_do_not_replace_selected_rows(self):
        first = {**self.row, "at": "2026-11-11 17:00"}
        for field, value, reason in [
            ("away", "X", "matchup"), ("kickoff", "2026-11-12T18:01Z", "matchup"),
            ("proj_margin", "", "invalid"), ("proj_margin", "n/a", "invalid"),
            ("proj_margin", "NaN", "invalid"), ("proj_margin", "inf", "invalid"),
            ("proj_margin", "1_0", "invalid"), ("proj_margin", "１２", "invalid"),
            ("proj_margin", "-1e-500", "invalid"), ("proj_margin", "1e500", "invalid"),
        ]:
            with self.subTest(field=field, value=value):
                self.rows = [first, {**self.row, field: value}]
                result = self.run_eval()
                self.assertEqual(result["pointCoverage"], {
                    "verified": 1, "oneHour": {reason: 1}, "day": {}, "pairs": {},
                })
                self.assertEqual((result["n"], result["nPoint"], result["revisions"]), (1, 0, [0]))
                self.assertEqual(self.verified, {"123"})
                self.rows = [first, {**first, "at": "2026-11-11 17:30", field: value}, self.row]
                result = self.run_eval()
                self.assertEqual(result["pointCoverage"], {
                    "verified": 1, "oneHour": {}, "day": {reason: 1}, "pairs": {},
                })
                self.assertEqual((result["nPoint"], result["revisions"]), (1, [0]))

    def test_decimal_point_values_keep_sign_exponent_and_zero(self):
        self.row.update(model_margin="-2.5", proj_margin="+.5", market_spread="4.",
                        model_total="4e1", proj_total=" 41 ", market_total="-0.0")
        result = self.run_eval()
        self.assertEqual(result["point"], [[x, x] for x in (6.5, 3.5, 0, 2, 3, 38)])

    def test_large_finite_errors_stay_in_the_paired_sample(self):
        self.row["proj_margin"] = "1e200"
        self.rows.append(dict(self.row, game_id=SECOND_ID, proj_margin=4))
        self.outcome["124"] = dict(self.outcome["123"])
        second = dict(self.game, id=SECOND_ID, game_id=124, week=2)
        week = dict(season=2026, week=2, games={SECOND_ID: second},
                    results={SECOND_ID: dict(home_score=21, away_score=17)})
        (self.docs / "archive/2026_w02.json").write_text(json.dumps(week))
        result = self.run_eval()
        self.assertEqual((result["nPoint"], result["n"]), (2, 2))
        self.assertEqual(result["point"][1][0], 5e199)
        self.assertAlmostEqual(result["point"][1][1] / 1e200, math.sqrt(0.5))
        self.assertEqual(result["point"][0], [2, 2])
        json.dumps(result, allow_nan=False)

    def test_tiny_nonzero_error_does_not_square_to_zero(self):
        self.outcome["123"]["score"] = [0, 0]
        for token in ("1e-200", "3e-162"):
            with self.subTest(token=token):
                self.row["model_total"] = token
                result = self.run_eval((0, 0))
                self.assertEqual(result["point"][3], [float(token)] * 2)
                self.assertEqual(result["omitted"], {"Tie": 1})

    def test_unrepresentable_movement_only_excludes_day_pair(self):
        self.row["proj_margin"] = "1e308"
        self.rows.append(dict(self.row, at="2026-11-11 17:00", proj_margin="-1e308"))
        result = self.run_eval()
        self.assertEqual(result["pointCoverage"], {
            "verified": 1, "oneHour": {}, "day": {"invalid": 1}, "pairs": {},
        })
        self.assertEqual((result["n"], result["nPoint"], result["revisions"]), (1, 1, [0]))
        self.assertEqual(result["pointTiming"]["day"]["lead"], {})
        self.assertEqual(self.verified, {"123"})
        json.dumps(result, allow_nan=False)

    def test_point_coverage_starts_with_verified_finals_including_ties(self):
        self.assertEqual(self.run_eval((20, 17))["pointCoverage"]["verified"], 0)
        self.rows = []
        self.assertEqual(self.run_eval()["pointCoverage"]["oneHour"], {"missing": 1})
        self.rows = [self.row]
        self.outcome["123"]["score"] = [17, 17]
        result = self.run_eval((17, 17))
        self.assertEqual(result["pointCoverage"]["day"], {"missing": 1})
        self.assertEqual((result["nPoint"], result["omitted"]), (1, {"Tie": 1}))
        self.rows.append({**self.row, "at": "2026-11-11 18:00", "proj_margin": 0})
        result = self.run_eval((17, 17))
        self.assertEqual(result["pointCoverage"]["pairs"], {"changed": 1})
        self.assertEqual(result["revisions"], [1, 0, 3, 3])

    def test_probability_selection_rejects_consistent_metrics_from_wrong_sources(self):
        # First retain evidence for a disputed result. A later correction must
        # not replace it if selection changed before the metrics were computed.
        self.run_eval(scores=(18, 17))
        before = (self.checks.copy(), self.archive.copy(), self.weeks.files.copy())
        self.outcome["123"]["score"] = [17, 18]
        for helper, value in (
            ("_archive_probabilities", (0.8, 0.7, 0.6)),
            ("_archive_probabilities", None),
            ("probability_exclusion", ("No prior live log", "No eligible live entry")),
            ("_probability_timing", ("under6", "earlier")),
            ("_probability_timing", ("under1", "sameMinute")),
        ):
            with self.subTest(helper=helper, value=value), patch("evaluation." + helper, return_value=value):
                with self.assertRaisesRegex(SourceFormatError, "^Inconsistent probability report$"):
                    self.replay()
                self.assertFalse(self.verified)
                self.assertEqual((self.checks, self.archive, self.weeks.files), before)
        self.assertEqual(self.replay()["n"], 1)
        self.assertEqual(self.verified, {"123"})

    def test_flagged_freeze_cannot_be_admitted_or_relabelled(self):
        self.bad += "cfb,2026-11-12 17:55,flagged\n"
        report = self.run_eval()
        self.assertEqual(report["probabilityExclusions"], {"Flagged freeze": 1})
        for wrong in (None, ("Invalid freeze", "Missing freeze"), ("No prior live log", "Flagged freeze")):
            with self.subTest(wrong=wrong), patch("evaluation.probability_exclusion", return_value=wrong):
                with self.assertRaisesRegex(SourceFormatError, "^Inconsistent probability report$"):
                    self.replay()
        self.assertEqual(self.replay(), report)

    def test_two_games_cannot_swap_freeze_timing_with_balanced_totals(self):
        self.outcome["124"] = dict(self.outcome["123"])
        self.rows.append(dict(self.row, game_id=SECOND_ID, at="2026-11-12 17:55"))
        game = dict(self.game, id=SECOND_ID, game_id=124)
        report = self.run_eval(extra={SECOND_ID: game},
                               extra_results={SECOND_ID: dict(away_score=17, home_score=21)})
        self.assertEqual(report["probabilityTiming"], {"under1": {"earlier": 1, "sameMinute": 1}})
        with patch("evaluation._probability_timing",
                   side_effect=[("under1", "sameMinute"), ("under1", "earlier")]):
            with self.assertRaisesRegex(SourceFormatError, "^Inconsistent probability report$"):
                self.replay()

    def test_pending_forecast_requires_matching_live_history_without_grading(self):
        event = self.outcome["123"]
        event["score"] = None
        self.bad += "cfb,2026-11-12 17:54,flagged\n"
        for change, rows, expected in [
            ({}, [self.row], "Earlier live match"),
            ({}, [dict(self.row, at="2026-11-12 17:55")], "Same-minute live match"),
            ({}, [self.row, dict(self.row, at="2026-11-12 17:53", away="X")],
             "Latest live matchup differs"),
            ({}, [dict(self.row, source="backfill"), dict(self.row, at="2026-11-12 17:54")],
             "No eligible live entry"),
            ({}, [dict(self.row, game_id=SECOND_ID)], "No eligible live entry"),
            ({}, [dict(self.row, home="X")], "Live teams or kickoff differ"),
            ({}, [dict(self.row, at="2026-11-12 17:56")], "First matching live entry after freeze"),
            (dict(frozen_at="2026-11-12 17:54"), [self.row], "Flagged freeze"),
            (dict(frozen_at="2026-11-12 18:00"), [self.row], "Freeze at or after kickoff"),
            (dict(frozen_at=None), [self.row], "Missing freeze"),
            (dict(frozen_at="private"), [self.row], "Invalid freeze time"),
            (dict(win=dict(self.game["win"], raw=True)), [self.row], "Invalid probability"),
            (dict(away="X"), [self.row], None),
            (dict(backfilled=True), [self.row], None),
        ]:
            with self.subTest(expected=expected, fields=list(change)), patch.dict(self.game, change):
                self.rows = rows
                report = self.run_eval()
                self.assertEqual(self.archive["123"].pending_forecast, expected)
                self.assertFalse(self.verified or report["n"] or report["nPoint"] or report["probabilityExclusions"])
                self.assertIsNone(self.archive["123"].confirmed)
        self.rows = [self.row]
        self.run_eval(extra={SECOND_ID: dict(self.game, id=SECOND_ID)})
        self.assertIsNone(self.archive["123"].pending_forecast)
        event["score"] = [17, 21]
        self.assertEqual(self.run_eval()["n"], 1)
        self.assertIsNone(self.archive["123"].pending_forecast)

    def test_scored_kickoff_conflict_checks_freeze_without_grading(self):
        self.bad += "cfb,2026-11-12 17:54,flagged\n"
        for kickoff, freeze, label in (
            ("18:10", "17:55 UTC", "Before both kickoffs"),
            ("18:10", "18:00", "At or after weekly kickoff only"),
            ("18:00:00.000001", "18:00", "At or after weekly kickoff only"),
            ("17:55", "17:55", "At or after archive kickoff only"),
            ("17:55", "18:00", "At or after both kickoffs"),
            ("18:10", "18:10", "At or after both kickoffs"),
            ("18:10", "17:54", "Flagged freeze"),
            ("18:10", "private", "Freeze time unavailable"),
            ("18:10", None, "Freeze time unavailable"),
        ):
            self.game.update(kickoff="2026-11-12T" + kickoff + "Z",
                             frozen_at=freeze and "2026-11-12 " + freeze)
            with self.subTest(label=label):
                report = self.run_eval()
                entry = self.archive["123"]
                self.assertEqual(entry.freeze_timing, label)
                self.assertFalse(entry.pending_forecast or entry.confirmed or self.verified)
                self.assertFalse(report["n"] or report["nPoint"] or report["probabilityExclusions"])
                self.assertEqual(self.checks["123"], "Kickoff or identity conflict")

        self.outcome["123"]["score"] = None
        self.run_eval()
        self.assertEqual(self.archive["123"].freeze_timing, "Freeze time unavailable")
        for changes in (dict(away="H", home="V"), dict(backfilled=True),
                        dict(kickoff=self.ko), dict(kickoff="2026-11-13T00:00Z")):
            with patch.dict(self.game, changes):
                self.run_eval()
                self.assertIsNone(self.archive["123"].freeze_timing)
        self.run_eval((17, None))
        self.assertIsNone(self.archive["123"].freeze_timing)
        self.run_eval(extra={SECOND_ID: dict(self.game, id=SECOND_ID)})
        self.assertIsNone(self.archive["123"].freeze_timing)

    def test_unverified_forecast_survives_a_final_without_archive_agreement(self):
        self.bad += "cfb,2026-11-12 17:55,flagged\n"
        for scores in ((None, None), (None, 17), (21, -1), (21, 18)):
            with self.subTest(scores=scores):
                report = self.run_eval(scores)
                self.assertEqual(self.archive["123"].pending_forecast, "Flagged freeze")
                self.assertIsNone(self.archive["123"].confirmed)
                self.assertFalse(self.verified or report["n"] or report["nPoint"] or report["probabilityExclusions"])
        for change, expected in [
            (dict(frozen_at="bad"), "Invalid freeze time"), (dict(away="X"), None),
            (dict(backfilled=True), None), (dict(kickoff="2026-11-12T18:00:00.000001Z"), None),
        ]:
            with patch.dict(self.game, change):
                self.run_eval((21, 18))
                self.assertEqual(self.archive["123"].pending_forecast, expected)
        self.run_eval((21, 18), extra={SECOND_ID: dict(self.game, id=SECOND_ID)})
        self.assertIsNone(self.archive["123"].pending_forecast)
        report = self.run_eval()
        self.assertEqual(self.verified, {"123"})
        self.assertIsNone(self.archive["123"].pending_forecast)
        self.assertEqual(report["probabilityExclusions"], {"Flagged freeze": 1})

    def test_pending_forecast_survives_a_full_day_without_grading(self):
        event = dict(self.outcome["123"], score=None)
        tick = timedelta(microseconds=1)
        for league, gid in (("cfb", "123"), ("nfl", FIRST_ID)):
            self.outcome = {gid: event}
            for age in (-tick, timedelta(), timedelta(days=1) - tick, timedelta(days=1), timedelta(days=30)):
                self.now = event["time"] + age
                report = self.run_eval((None, None), league=league)
                expected = "Earlier live match" if age >= timedelta() else None
                self.assertEqual(self.archive[gid].pending_forecast, expected)
                self.assertFalse(report["n"] or report["nPoint"] or self.verified)
            with patch.dict(self.game, frozen_at=None):
                self.run_eval(league=league)
                self.assertEqual(self.archive[gid].pending_forecast, "Missing freeze")
                self.assertIsNone(self.archive[gid].confirmed)

    def test_probability_freeze_timing_uses_verified_kickoff_and_preserves_scores(self):
        reference = self.run_eval()["evaluations"]
        for minute, band in [
            ("12 17:59", "under1"), ("12 17:00", "under6"),
            ("12 12:01", "under6"), ("12 12:00", "under24"),
            ("11 18:01", "under24"), ("11 18:00", "atLeast24"),
        ]:
            with self.subTest(minute=minute):
                at = "2026-11-" + minute
                self.game["frozen_at"] = at + " UTC"
                self.rows = [dict(self.row, at=at, kickoff="2026-11-12T13:00:00-05:00")]
                result = self.run_eval()
                self.assertEqual(result["probabilityTiming"], {band: {"sameMinute": 1}})
                self.assertEqual(result["evaluations"], reference)
                self.assertEqual(result["n"], 1)

    def test_probability_timing_uses_latest_eligible_row_without_changing_inclusion(self):
        earlier = self.run_eval()
        self.assertEqual(earlier["probabilityTiming"], {"under1": {"earlier": 1}})
        self.bad += "cfb,2026-11-12 17:53,flagged\n"
        self.rows = [
            dict(self.row, at="2026-11-12 17:56"),
            dict(self.row, at="2026-11-12 17:54", source="backfill"),
            dict(self.row, at="2026-11-12 17:53"),
            self.row,
        ]
        for change in (dict(away="X"), dict(kickoff="2026-11-12T18:00:00.000001Z")):
            with self.subTest(change=change):
                self.rows.insert(0, dict(self.row, at="2026-11-12 17:52", **change))
                result = self.run_eval()
                self.assertEqual(result.pop("probabilityTiming"), {"under1": {"latestDiffers": 1}})
                self.assertEqual(result["evaluations"], earlier["evaluations"])
                self.assertEqual(result["probabilityExclusions"], {})
                self.rows.pop(0)
        self.rows.extend([dict(self.row, at="2026-11-12 17:51", home="X"),
                          dict(self.row, at="2026-11-12 17:52")])
        self.assertEqual(self.run_eval()["probabilityTiming"], earlier["probabilityTiming"])
        self.outcome = {FIRST_ID: self.outcome["123"]}
        self.assertEqual(self.run_eval(league="nfl")["probabilityTiming"], earlier["probabilityTiming"])

    def test_probability_timing_counts_each_scored_game_once_and_keeps_ties_out(self):
        games, results = {}, {}
        for gid, key, away in ((SECOND_ID, 124, 21), (THIRD_ID, 125, 17)):
            self.outcome[str(key)] = dict(self.outcome["123"], week=2, score=[away, 17])
            games[gid] = dict(self.game, id=gid, game_id=key, week=2)
            results[gid] = dict(away_score=away, home_score=17)
            self.rows.append(dict(self.row, game_id=gid))
        archive = dict(season=2026, week=2, games=games, results=results)
        (self.docs / "archive/2026_w02.json").write_text(json.dumps(archive))
        report = self.run_eval()
        self.assertEqual(report["n"], 2)
        self.assertEqual(report["probabilityTiming"], {"under1": {"earlier": 2}})
        self.assertEqual(report["probabilityExclusions"], {"Tie": 1})
        self.rows.append(dict(self.row, game_id=SECOND_ID, home="X", at="2026-11-12 17:55"))
        revised = self.run_eval()
        self.assertEqual(revised["probabilityTiming"], {"under1": {"earlier": 1, "latestDiffers": 1}})
        self.assertEqual(revised["evaluations"], report["evaluations"])

    @unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
    def test_probability_timing_in_private_review_requires_consistent_counts(self):
        page = season_page({"fixture": self.run_eval()}, self.now.isoformat())
        script = page.split("<script>", 1)[1].split("</script>", 1)[0]
        setup, boundary, _ = script.partition("\nconfigure();\n")
        self.assertTrue(boundary)
        stubs = """
const assert = require("node:assert/strict");
const document = {addEventListener(){}}, window = document;
"""
        checks = """
const v = data.leagues.fixture;
d = {audit:{verified:1,gaps:[]}};
const before = JSON.stringify(v);
const show = probabilityTiming => probabilityCoverage({...v,probabilityTiming});
const html = probabilityCoverage(v);
assert.ok(html.includes('tabindex="0" role="region" aria-label="Retrospective probability freeze timing"'));
assert.ok(html.includes("Under 1 hour</th><td>0</td><td>1</td><td>0</td>"));
assert.ok(show({under6:{latestDiffers:1}}).includes("1 to under 6 hours</th><td>0</td><td>0</td><td>1</td>"));
for (const bad of [{},null,{under1:{earlier:2}}, {unknown:{earlier:1}},
                   {under1:{other:1}}, {under1:{earlier:true}}, {under1:{earlier:"<img>"}}]) {
  const output = show(bad);
  assert.ok(output.includes("Freeze timing unavailable"));
  assert.ok(!output.includes("<img>"));
}
assert.ok(!show(undefined).includes("Freeze timing"));
assert.equal(JSON.stringify(v),before);
"""
        subprocess.run(["node"], input=stubs + setup + checks, text=True, check=True)

    def test_probability_exclusions_require_verified_finals(self):
        self.outcome["124"] = dict(self.outcome["123"])
        result = self.run_eval()
        self.assertEqual((result["finals"], result["n"]), (2, 1))
        self.assertEqual(result["probabilityExclusions"], {})
        self.assertEqual(self.run_eval((20, 17))["probabilityExclusions"], {})
        self.outcome["123"]["score"] = [17, 17]
        self.assertEqual(self.run_eval((17, 17))["probabilityExclusions"], {"Tie": 1})

    def test_probability_exclusions_preserve_archive_counts(self):
        original = self.game
        self.bad += "cfb,2026-11-12 17:54,invalid\n"
        late = dict(self.row, at="2026-11-12 17:56")
        wrong = dict(self.row, away="X")
        for patch, rows, detail, aggregate in [
            (dict(frozen_at=None), [self.row], "Missing freeze", "Invalid freeze"),
            (dict(frozen_at="2026-11-12 18:00"), [self.row], "Freeze at or after kickoff", "Invalid freeze"),
            (dict(frozen_at="2026-11-12 17:54"), [self.row], "Flagged freeze", "Invalid freeze"),
            ({}, [dict(self.row, source="backfill")], "No eligible live entry", "No prior live log"),
            ({}, [wrong], "Live teams or kickoff differ", "No prior live log"),
            ({}, [late, wrong], "First matching live entry after freeze", "No prior live log"),
            (dict(win={"adj": 2}), [self.row], "Invalid probability", "Invalid probability"),
        ]:
            with self.subTest(reason=detail):
                self.game = dict(original, **patch)
                self.rows = rows
                result = self.run_eval()
                self.assertEqual(self.verified, {"123"})
                self.assertEqual(result["n"], 0)
                self.assertEqual(result["omitted"], {aggregate: 1})
                self.assertEqual(result["probabilityExclusions"], {detail: 1})
                self.assertEqual(result["probabilityTiming"], {})
        self.game = original
        self.rows = [late, wrong, dict(self.row, at="2026-11-12 17:55")]
        result = self.run_eval()
        self.assertEqual(result["n"], 1)
        self.assertEqual(result["probabilityExclusions"], {})

    def test_known_bad(self):
        self.bad += "cfb,2026-11-12 17:00,invalid\n"
        self.assertEqual(self.run_eval()["n"], 0)

    def test_rebuilt_or_late(self):
        for row in [
            dict(source="backfill"),
            dict(at="2026-11-12 18:00"),
            dict(away="X"),
        ]:
            self.rows = [{**self.row, **row}]
            self.assertEqual(self.run_eval()["n"], 0)

    def test_archives(self):
        original = self.game
        for patch in [
            dict(backfilled=True),
            dict(frozen_at="2026-11-12 18:00 UTC"),
            dict(kickoff="2026-11-12T18:01Z"),
            dict(home="A"),
        ]:
            self.game = {**original, **patch}
            self.assertEqual(self.run_eval()["n"], 0)

    def test_repeat(self):
        self.rows.append(self.row)
        with self.assertRaises(ValueError):
            self.run_eval()

    def test_duplicate_identity(self):
        w = dict(season=2026, games={SECOND_ID: {**self.game, "id": SECOND_ID}}, results={})
        (self.docs / "archive/2026_w02.json").write_text(json.dumps(w))
        self.assertEqual(self.run_eval()["omitted"], {"Ambiguous event identity": 2})
        self.assertEqual(self.status(), "Ambiguous event identity")
