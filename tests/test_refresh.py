"""Offline refresh failure cases. No provider files or network access."""

from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from datetime import datetime, timedelta
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import os
import subprocess
import shutil
import tempfile
import unittest
from unittest.mock import call, patch

from evaluation import ArchiveEntry
import forward
import refresh
import season
from preflight import inspect_week, weekly_event_changes


LOG_PATHS = {league: f"data/forecast_log/{league}_2026.csv" for league in ("nfl", "cfb")}
LOG_HEADER = (b"season,week,game_id,away,home,at,kickoff,source,model_margin,proj_margin,"
              b"market_spread,model_total,proj_total,market_total,extra\n")
ENTRY = (b"2026,9,2026_09_A_B,A,B,2026-12-13 14:07,2026-12-14T00:00:00Z,"
         b"live,1,2,3,4,5,6,private\n")


SLATES = ("docs/data.json", "docs/cfb/data.json")


def slate(minute, season=2026):
    return json.dumps(dict(meta=dict(season=season, generated="2026-12-13 " + minute),
                           slate=dict(games=[]))).encode()


class ReadFailures(unittest.TestCase):
    def setUp(self):
        self.directory = Path("objects/nfl")
        self.args = ("show", "a" * 40 + ":data/weeks/1.json")
        self.log = StringIO()

    def failure(self, message):
        return subprocess.CalledProcessError(128, ["git"], stderr=message)

    def test_same_revision_after_timeout_and_gateway_failure(self):
        responses = [
            subprocess.TimeoutExpired(["git"], 180),
            self.failure(b"fatal: The requested URL returned error: 503 private text"),
            b"synthetic",
        ]
        with patch(
            "refresh.subprocess.check_output", side_effect=responses
        ) as run, patch("refresh.time.sleep") as sleep, redirect_stderr(self.log):
            self.assertEqual(refresh.git(self.directory, *self.args), b"synthetic")
        self.assertEqual(sleep.call_args_list, [call(1), call(2)])
        self.assertEqual(run.call_count, 3)
        for attempt in run.call_args_list:
            self.assertEqual(attempt.args[0], ["git", *self.args])
            self.assertEqual(attempt.kwargs["stderr"], subprocess.PIPE)
        self.assertNotIn("private text", self.log.getvalue())

    def test_exhaustion_is_bounded_and_redacted(self):
        with patch(
            "refresh.subprocess.check_output",
            side_effect=self.failure(b"Connection reset by peer private text"),
        ) as run, patch("refresh.time.sleep") as sleep, redirect_stderr(self.log):
            with self.assertRaises(refresh.SourceError) as caught:
                refresh.git(self.directory, "fetch", "origin", "HEAD")
        self.assertEqual(run.call_count, 3)
        self.assertEqual(sleep.call_count, 2)
        self.assertIn("nfl", str(caught.exception))
        self.assertNotIn("private text", str(caught.exception) + self.log.getvalue())

    def test_no_retry_for_permanent_or_local_failures(self):
        for args, error in [
            (self.args, b"Authentication failed"),
            (self.args, b"path does not exist"),
            (("init", "-q"), b"Connection reset by peer"),
        ]:
            with self.subTest(args=args), patch(
                "refresh.subprocess.check_output", side_effect=self.failure(error)
            ) as run, patch("refresh.time.sleep") as sleep:
                with self.assertRaises(refresh.SourceError):
                    refresh.git(self.directory, *args)
                run.assert_called_once()
                sleep.assert_not_called()


class PrivateOutput(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.output = self.folder / "review.html"
        self.html = "<html>Example · complete</html>"

    def test_published_only_after_sync(self):
        with patch(
            "season.os.fsync",
            side_effect=lambda fd: self.assertFalse(self.output.exists()),
        ) as sync:
            season.write_review(self.output, self.html)
        sync.assert_called_once()
        self.assertEqual(self.output.read_bytes(), self.html.encode())
        self.assertEqual(list(self.folder.iterdir()), [self.output])
        if os.name == "posix":
            self.assertEqual(self.output.stat().st_mode & 0o077, 0)

    def test_failed_write_leaves_no_artifact(self):
        for error in (OSError("disk full"), KeyboardInterrupt()):
            with self.subTest(error=error), patch("season.os.fsync", side_effect=error):
                with self.assertRaises(type(error)):
                    season.write_review(self.output, self.html)
                self.assertEqual(list(self.folder.iterdir()), [])

    def test_another_writer_wins(self):
        with patch(
            "season.os.fsync", side_effect=lambda fd: self.output.write_bytes(b"first")
        ):
            with self.assertRaises(FileExistsError):
                season.write_review(self.output, self.html)
        self.assertEqual(self.output.read_bytes(), b"first")
        self.assertEqual(list(self.folder.iterdir()), [self.output])

    def test_invalid_targets_rejected_before_collection(self):
        self.output.write_bytes(b"earlier")
        with patch("refresh.collect") as collect:
            for output in (
                self.output,
                self.folder / "example.txt",
                season.ROOT / "review.html",
            ):
                with self.subTest(output=output), self.assertRaises(ValueError):
                    refresh.run_refresh(output, False)
            collect.assert_not_called()
        self.assertEqual(self.output.read_bytes(), b"earlier")

    def test_duplicate_source_fields_fail_before_writing_a_review(self):
        def collect(inputs, pinned, *, football_only=False, since_board=None, since_schedules=None):
            folder = inputs / "nfl/data"
            folder.mkdir(parents=True)
            (folder / "season.json").write_text(
                '{"season":2026,"private field":"private value","private field":0}'
            )

        with patch("refresh.collect", side_effect=collect):
            with self.assertRaisesRegex(refresh.SourceFormatError, "^Duplicate JSON field$"):
                refresh.run_refresh(self.output, False)
        self.assertFalse(self.output.exists())

    def test_failed_source_or_render_preserves_previous_snapshot(self):
        previous = self.folder / "earlier.html"
        previous.write_bytes(b"keep")
        for source, error in [
            (True, refresh.SourceError("failed")),
            (False, ValueError("invalid")),
        ]:
            with self.subTest(source=source), patch(
                "refresh.collect", side_effect=error if source else None
            ) as collect, patch("refresh.render_review", side_effect=error) as render:
                with self.assertRaises(type(error)):
                    refresh.run_refresh(self.output, False)
                if source:
                    render.assert_not_called()
                self.assertFalse(collect.call_args.args[0].exists())
                self.assertEqual(list(self.folder.iterdir()), [previous])
                self.assertEqual(previous.read_bytes(), b"keep")

    @unittest.skipUnless(os.name == "posix", "Requires unprivileged symlinks")
    def test_dangling_symlinks_and_repository_aliases_are_rejected(self):
        self.output.symlink_to(self.folder / "missing.html")
        alias = self.folder / "alias"
        alias.symlink_to(season.ROOT.resolve(), target_is_directory=True)
        for path in (self.output, alias / "review.html"):
            with self.subTest(path=path), self.assertRaises(season.OutputPathError):
                season.write_review(path, self.html)
        self.assertFalse((self.folder / "missing.html").exists())

    def test_empty_or_ambiguous_manifest_rejected_before_week_reads(self):
        for numbers in ([], [1, 1], [True], [1.5], ["1"], [-1]):
            manifest = {"season": 2026, "weeks": [{"week": n, "games": 1} for n in numbers]}
            with self.subTest(numbers=numbers), patch(
                "pathlib.Path.read_bytes"
            ) as read, self.assertRaises(ValueError):
                season.schedules(self.folder, "nfl", manifest, None)
            read.assert_not_called()

    def test_schedule_checkpoint_switches_require_current_full_ids(self):
        old = "b" * 40
        for flag in ("--since-nfl", "--since-cfb"):
            for args in ([flag, "HEAD"], [flag, "A" * 40], [flag, old, "--pinned"],
                         [flag + "=--upload-pack=private"]):
                with self.subTest(args=args), patch("refresh.collect") as collect, redirect_stderr(StringIO()):
                    with self.assertRaises(SystemExit) as stop:
                        refresh.main(args)
                    self.assertEqual(stop.exception.code, 2)
                    collect.assert_not_called()
        for args in (["--check-football"], ["--football-only"], []):
            with patch("refresh.collect", side_effect=refresh.SourceFormatError("stop")) as collect:
                destination = [] if "--check-football" in args else ["--output", str(self.output)]
                with self.assertRaisesRegex(SystemExit, "stop"):
                    refresh.main(args + destination + ["--since-board", old, "--since-nfl", "a" * 40, "--since-cfb", old])
                self.assertEqual(collect.call_args.kwargs["since_schedules"], {"nfl": "a" * 40, "cfb": old})
                self.assertEqual(collect.call_args.kwargs["since_board"], old)

    def test_schedule_checkpoint_collection_and_identity_comparison(self):
        old, current = "b" * 40, "a" * 40
        index = dict(season=2026, weeks=[dict(week=1, games=1, ids=["1"])])
        kickoff = "2026-12-10T13:00Z"
        stamp = "2026-12-13T12:00:00.999999Z"
        for repo in ("nfl", "cfb"):
            if repo == "nfl":
                game = dict(id="2026_01_A_B", away="Alpha", home="Beta", start=kickoff,
                            awayScore=3, homeScore=7, espnId="123")
                body = dict(schedule=dict(week=1, games=[game]))
                edits = [dict(espnId=124), dict(homeScore=10), dict(awayScore=None, homeScore=None)]
            else:
                game = dict(id="1", week=1, completed=True, timeTbd=False, start=kickoff,
                            away=dict(name="Alpha", key="alpha", abbr="A", score=3),
                            home=dict(name="Beta", key="beta", abbr="B", score=7))
                body = dict(weekGames=[game])
                edits = [dict(away=dict(game["away"], key="other")), dict(home=dict(game["home"], score=10))]
            weekly = dict(season=2026, week=1, generatedAt=stamp, **body)
            previous = json.dumps(weekly).encode()
            original = deepcopy(game)
            reads = []

            def source(cache, op, *args):
                if op == "fetch" and args[-1] == old:
                    self.assertEqual(args[-2], "origin")
                if op == "rev-parse":
                    return (old if args[0].endswith("^{commit}") else current).encode()
                if op == "ls-tree":
                    return b"data/season.json\ndata/weeks/1.json\ndata/weeks/2.json"
                if op == "show":
                    if "--format=%ct" in args:
                        return b"1797163200" if args[-1] == old else b"1797163260"
                    ref, name = args[0].split(":")
                    reads.append((ref, name))
                    if name == "data/season.json":
                        return json.dumps(index).encode()
                    self.assertEqual(name, "data/weeks/1.json")
                    return previous if ref == old else json.dumps(weekly).encode()
                return b""

            for i, edit in enumerate([{}, *edits, dict(start="2026-12-10T13:00:00.000001Z")]):
                game.clear()
                game.update(original, **edit)
                weekly["generatedAt"] = "2026-12-13T07:00:00.999999-05:00"
                folder = self.folder / (repo + str(i))
                with self.subTest(repo=repo, edit=i), patch.dict(refresh.SOURCES, {repo: current}, clear=True), patch(
                    "refresh.git", side_effect=source
                ), redirect_stdout(StringIO()) as log:
                    refresh.collect(folder, False, since_schedules={repo: old})
                    refs = json.loads((folder / "revisions.json").read_text())
                    result = refs["scheduleComparisons"][repo]
                    rows = result.pop("events", [])
                    shifted = result.pop("shiftedKickoffs", [])
                    self.assertEqual(shifted, [dict(
                        id=game["id"], previous_week=1, week=1,
                        previous_start="2026-12-10T13:00:00+00:00",
                        current_start="2026-12-10T13:00:00.000001+00:00",
                    )] if "start" in edit else [])
                    self.assertEqual(result, dict(previous=old[:10], same=1, newer=0, added=0,
                                                  conflicts=[1] if edit else []))
                    kind = "different"
                    if "awayScore" in edit:
                        kind = "withdrawn"
                    elif "homeScore" in edit or "home" in edit:
                        kind = "revised"
                    counts = {k: int(k == kind) for k in season.WEEK_CHANGE_FIELDS}
                    self.assertEqual(rows, [dict(week=1, **counts)] if edit else [])
                    self.assertIn(current, log.getvalue())
                    self.assertNotIn("Alpha", log.getvalue())
            self.assertIn((old, "data/season.json"), reads)
            game.clear()
            game.update(original, **edits[1])
            weekly["generatedAt"] = "2026-12-13T12:00:01Z"
            folder = self.folder / (repo + "newer")
            with patch.dict(refresh.SOURCES, {repo: current}, clear=True), patch(
                "refresh.git", side_effect=source
            ), redirect_stdout(StringIO()):
                refresh.collect(folder, False, since_schedules={repo: old})
                result = json.loads((folder / "revisions.json").read_text())["scheduleComparisons"][repo]
                self.assertEqual(result["newer"], 1)
                self.assertEqual(result["conflicts"], [])
                self.assertEqual(result["events"][0]["revised"], 1)
            weekly["generatedAt"] = "2026-12-13T12:00:00.999998Z"
            with patch.dict(refresh.SOURCES, {repo: current}, clear=True), patch(
                "refresh.git", side_effect=source
            ), patch("refresh.render_review") as render, self.assertRaisesRegex(
                refresh.SourceFormatError, "generation moved backward"
            ):
                refresh.run_refresh(self.output, False, since_schedules={repo: old})
            render.assert_not_called()
            self.assertFalse(self.output.exists())

    def test_schedule_checkpoint_identical_weekly_files_require_exact_bytes(self):
        old, current = "a"*40, "b"*40
        earlier = refresh.utc("2026-12-13T12:00Z")
        updated = earlier + timedelta(microseconds=1)
        folder = self.folder / "weeks"
        folder.mkdir()
        for league in ("NFL", "CFB"):
            week = int(league == "NFL")
            index = dict(season=2026, weeks=[dict(week=week, games=1, ids=["1"])])
            start = "2026-12-13T07:00Z"
            if league == "NFL":
                game = dict(id="2026_01_A_B", away="Alpha", home="Beta", start=start,
                            awayScore=None, homeScore=None)
                body = dict(schedule=dict(week=week, games=[game], byes=[]))
            else:
                game = dict(id="1", week=0, completed=False, timeTbd=False, start=start,
                            away=dict(name="Alpha", key="alpha", abbr="A"),
                            home=dict(name="Beta", key="beta", abbr="B"))
                body = dict(weekGames=[game])
            raw = json.dumps(dict(season=2026, week=week, generatedAt=updated.isoformat(), **body)).encode()
            (folder / f"{week}.json").write_bytes(raw)
            for prior, hours, same in [(raw, 1, True), (raw + b" ", 1, False), (raw, 0, False)]:
                responses = [b"", old.encode(), str(int(earlier.timestamp())).encode(), json.dumps(index).encode(), prior]
                with patch("refresh.git", side_effect=responses) as git:
                    summary = refresh.compare_schedule(None, self.folder, league, old, current,
                                                       earlier + timedelta(hours=hours), index, {week: updated})
                self.assertEqual(git.call_count, 5)
                self.assertEqual(summary.pop("identicalFiles", None),
                                 dict(previous=earlier.isoformat(), weeks=[week]) if same else None)
                self.assertEqual(summary, dict(same=1, conflicts=[], added=0, newer=0))

    def test_schedule_checkpoint_protects_index_and_pending_weeks(self):
        current, old = "a" * 40, "b" * 40
        committed = refresh.utc("2026-12-13T12:00Z")
        prior = dict(season=2026, weeks=[dict(week=1, games=1),
                                      {"week": 19, "games": 0, "from": None, "to": None}])
        game = dict(id="2026_01_A_B", start="2026-12-14T00:00Z", away="Alpha", home="Beta",
                    awayScore=None, homeScore=None)
        folder = self.folder / "weeks"
        folder.mkdir()

        def run(times, *, ref=old, when=b"1797163200", season=2026, resolved=old):
            data = [b"", resolved.encode(), when, json.dumps(prior).encode()]
            for n in [1, 19]:
                data.append(json.dumps(dict(season=2026, week=n, generatedAt=committed.isoformat(),
                                            schedule=dict(week=n, games=[game] if n == 1 else [], byes=[]))).encode())
            latest = dict(prior, season=season, weeks=list(prior["weeks"]))
            if 2 in times:
                latest["weeks"].append(dict(week=2, games=1))
            for n, clock in times.items():
                games = [] if n == 19 else [game if n == 1 else dict(
                    game, id="2026_02_A_B", start="2026-12-21T00:00Z"
                )]
                weekly = dict(season=season, week=n, generatedAt=clock.isoformat(),
                              schedule=dict(week=n, games=games, byes=[]))
                (folder / f"{n}.json").write_text(json.dumps(weekly))
            with patch("refresh.git", side_effect=data) as git:
                summary = refresh.compare_schedule(None, self.folder, "NFL", ref, current, committed,
                                                   latest, times)
                if ref == current:
                    git.assert_not_called()
                return summary

        tick = timedelta(microseconds=1)
        self.assertEqual(run({1: committed, 19: committed}, ref=current),
                         dict(added=0, newer=0, same=2, conflicts=[]))
        self.assertEqual(run({n: committed + tick for n in (1, 2, 19)}),
                         dict(added=1, newer=2, same=0, conflicts=[], events=[
                             dict(week=2, listed=1, missing=0, moved=0, schedule=0, different=0,
                                  arrived=0, withdrawn=0, revised=0)]))
        for kwargs, reason in [
            (dict(resolved=current), "Unexpected previous"),
            (dict(when=b"1797163201"), "commit is newer"),
            (dict(when=b"1797163199"), "generated after commit"),
            (dict(season=2027), "Different NFL schedule season"),
            (dict(times={1: committed}), "week 19 disappeared"),
            (dict(times={1: committed + tick, 19: committed - tick}), "week 19 generation moved backward"),
        ]:
            args = dict(times={1: committed, 19: committed})
            args.update(kwargs)
            with self.subTest(reason=reason), self.assertRaisesRegex(refresh.SourceFormatError, reason):
                run(**args)

    def test_schedule_checkpoint_move_into_new_file_and_cross_week_validation(self):
        old, current = "a" * 40, "b" * 40
        stamp = "2026-12-13T12:00Z"
        clock = refresh.utc(stamp)
        folder = self.folder / "weeks"
        folder.mkdir()
        prior = dict(season=2026, weeks=[dict(week=0, games=2, ids=["1", "2"])])
        latest = dict(season=2026, weeks=[dict(week=0, games=1, ids=["1"]),
                                         dict(week=1, games=1, ids=["2"])])
        first = dict(id="1", week=0, start="2026-12-14T00:00Z", completed=False, timeTbd=False,
                     away=dict(name="Alpha", key="alpha", abbr="A"),
                     home=dict(name="Beta", key="beta", abbr="B"))
        second = dict(first, id="2", start="2026-12-21T00:00Z")
        week = dict(season=2026, week=0, generatedAt=stamp, weekGames=[first, second])

        def compare(moved, destination=clock):
            data = [b"", old.encode(), b"1797163200", json.dumps(prior).encode(), json.dumps(week).encode()]
            for n, game in enumerate([first, moved]):
                updated = destination if n else clock
                (folder / f"{n}.json").write_text(json.dumps(dict(
                    week, week=n, weekGames=[game], generatedAt=updated.isoformat())))
            with patch("refresh.git", side_effect=data):
                return refresh.compare_schedule(None, self.folder, "CFB", old, current, clock,
                                                latest, {0: clock, 1: destination})

        result = compare(dict(second, week=1))
        self.assertNotIn("moveWarnings", result)
        self.assertNotIn("lostKickoffs", result)
        equivalent = compare(dict(second, week=1, start="2026-12-20T19:00:00-05:00"))
        self.assertNotIn("shiftedKickoffs", equivalent)
        shifted = compare(dict(second, week=1, start="2026-12-20T23:59:59.999999Z"))
        self.assertEqual(shifted["shiftedKickoffs"], [
            dict(id="2", previous_week=0, week=1, previous_start="2026-12-21T00:00:00+00:00",
                 current_start="2026-12-20T23:59:59.999999+00:00")
        ])
        untimed = compare(dict(second, week=1, timeTbd=True))
        self.assertEqual(untimed["lostKickoffs"], [
            dict(id="2", previous_week=0, week=1, previous_start="2026-12-21T00:00:00+00:00")
        ])
        older = compare(dict(second, week=1), clock - timedelta(microseconds=1))
        self.assertEqual(older["moveWarnings"], [
            dict(previous_week=0, week=1, file_time="older", games=1, matchup=0, scores=0)
        ])
        self.assertEqual(result["conflicts"], [0])
        self.assertEqual(result["events"], [
            dict(week=0, listed=0, missing=0, moved=1, schedule=0, different=0,
                 arrived=0, withdrawn=0, revised=0)
        ])
        with self.assertRaisesRegex(refresh.SourceFormatError, "Overlapping college kickoffs"):
            compare(dict(second, week=1, start=first["start"]))

    def test_missing_listings_nfl_replay_preserves_current_evidence_and_aggregate_alert(self):
        write, now = self.verified_nfl_fixture()
        baseline = season.integrate(self.folder, "nfl", now)
        row = dict(id="2026_01_C_D", week=1, away="C", home="D", time="2026-12-12T12:00:00+00:00",
                   hadScore=True)
        changes = dict(week=1, listed=1, missing=1, moved=0, schedule=0, different=0,
                       arrived=0, withdrawn=0, revised=0)
        summary = dict(previous="b"*10, added=0, newer=1, same=0, conflicts=[], events=[changes],
                       missingListings=[row])
        write("revisions.json", dict(scheduleComparisons=dict(nfl=summary)))
        review = season.integrate(self.folder, "nfl", now)
        season.check_week_inventory("nfl", review, now)
        detail = review["audit"]["scheduleComparison"]["missingListings"][0]
        with patch.dict(detail, time="2026-12-12T19:00:00+00:00"), self.assertRaises(ValueError):
            season.check_week_inventory("nfl", review, now)
        lines = season.coverage_lines("nfl", review, now)
        self.assertIn("Missing weekly IDs | week 1 | earlier score present 1", str(lines))
        self.assertNotIn(row["id"], str(lines))
        self.assertEqual(season.current_football_gaps(review, now), {"weeks needing listing or score review": 1})
        self.assertEqual(review["audit"].pop("scheduleComparison")["missingListings"],
                         [dict(row, board="absent", overlaps=[])])
        self.assertEqual(review, baseline)
        for edit in (dict(id="2026_01_A_B"), dict(id="2026_02_C_D"), dict(home="C"), dict(board="upcoming")):
            write("revisions.json", dict(scheduleComparisons=dict(nfl=dict(summary, missingListings=[dict(row, **edit)]))))
            with self.assertRaises(ValueError):
                season.integrate(self.folder, "nfl", now)

    def test_missing_listings_preserve_week_and_score_presence_without_copying_a_result(self):
        old, current = "a"*40, "b"*40
        now = refresh.utc("2026-12-13T12:00Z")
        manifest = dict(season=2026, weeks=[dict(week=0, games=1, ids=["01"])])
        prior = dict(season=2026, weeks=[dict(week=0, games=1, ids=["1"])])
        game = dict(id="1", week=0, completed=True, timeTbd=False, start="2026-12-12T15:00Z",
                    away=dict(name="Alpha", key="alpha", abbr="A", score=3),
                    home=dict(name="Beta", key="beta", abbr="B", score=7))
        week = dict(season=2026, week=0, generatedAt=now.isoformat(), weekGames=[game])
        folder = self.folder / "weeks"
        folder.mkdir()
        (folder / "0.json").write_text(json.dumps(dict(week, weekGames=[dict(game, id="01")])))
        source = [b"", old.encode(), b"1797163200", json.dumps(prior).encode(), json.dumps(week).encode()]
        with patch("refresh.git", side_effect=source):
            summary = refresh.compare_schedule(None, self.folder, "CFB", old, current, now, manifest, {0: now})
        self.assertEqual(summary["missingListings"], [
            dict(id="1", week=0, away="A", home="B", time="2026-12-12T15:00:00+00:00", hadScore=True)
        ])
        self.assertEqual(summary["events"][0]["listed"], 1)
        self.assertEqual(summary["events"][0]["missing"], 1)
        self.assertEqual(summary["events"][0]["withdrawn"], 0)

    def test_missing_listings_check_all_weeks_and_board_without_merging_ids(self):
        now = forward.CUTOFF
        start = now - timedelta(days=2)
        event = dict(week=0, listed=0, missing=4, moved=0, schedule=0, different=0,
                     arrived=0, withdrawn=0, revised=0)
        first = dict(id="1", week=0, away="A", home="B", time=start.isoformat(), hadScore=True)
        rows = [first, dict(first, id="2", time=None, hadScore=False),
                dict(first, id="3", away="TBA"), dict(first, id="4", away="B", home="A")]
        events = {"01": dict(time=start, codes=["A", "B"], week=2),
                  "5": dict(time=start+timedelta(microseconds=1), codes=["A", "B"], week=3)}
        board = dict(slate=dict(games=[dict(game_id=1, kickoff=None), dict(game_id=2, kickoff=None),
                                      dict(game_id=1, kickoff=(now+timedelta(days=1)).isoformat()),
                                      dict(game_id=3, kickoff=start.isoformat())]))
        summary = dict(previous="a"*10, added=0, newer=1, same=0, conflicts=[], events=[event],
                       missingListings=rows)
        original = deepcopy(summary)
        season._missing_listings("cfb", 2026, summary, events, board, now)
        self.assertEqual([row["id"] for row in rows], ["1", "3", "4", "2"])
        self.assertEqual([row["board"] for row in rows], ["upcoming", "elapsed", "absent", "untimed"])
        self.assertEqual([row["overlaps"] for row in rows], [[dict(id="01", week=2)], None, [], None])
        audit = dict(scheduleComparison=summary, inventory=dict(weeks=[dict(week=0)]))
        lines = season.weekly_revision_lines(audit)
        self.assertIn("Missing weekly IDs | week 0 | earlier score present 3 | same teams and kickoff under another ID 1", lines[-1])
        self.assertIn("not comparable 2 | upcoming board ID 1", lines[-1])
        self.assertNotIn("TBA", str(lines))
        for bad in ([], [first], [*original["missingListings"], first],
                    *([dict(original["missingListings"][0], **edit), *original["missingListings"][1:]]
                      for edit in (dict(id="01"), dict(id="2"), dict(id="bad"), dict(hadScore=1),
                                   dict(week=False), dict(time=None), dict(time=now.isoformat()),
                                   dict(away=[]), dict(overlaps=[]), dict(score=[1, 2])))):
            with self.assertRaises(ValueError):
                season._missing_listings("cfb", 2026, dict(original, missingListings=deepcopy(bad)), events, board, now)

    def test_schedule_checkpoint_balanced_replacements_and_score_changes(self):
        start = refresh.utc("2026-12-12T00:00Z")
        game = dict(week=0, codes=["A", "B"], time=start, mapping=("alpha", "beta"), score=None)
        final = dict(game, score=[0, 7])
        unknown = dict(game, mapping=(None, "beta"))
        previous = dict(removed=final, moves=final, arrives=game, changes=final,
                        delayed=game, swapped=final, unresolved=unknown, same=final)
        current = dict(added=final, moves=dict(game, week=2), arrives=final,
                       changes=dict(final, score=[7, 0]), delayed=dict(game, time=None),
                       swapped=dict(final, codes=["B", "A"]), unresolved=dict(unknown, score=[0, 7]),
                       same=final)
        self.assertEqual(weekly_event_changes(previous, current), [
            dict(week=0, listed=1, missing=1, moved=1, schedule=1, different=2,
                 arrived=1, withdrawn=1, revised=1)
        ])

    def test_score_rechecks_use_newer_files_and_exact_matchups(self):
        at = refresh.utc("2026-12-12T00:00Z")
        due = at + timedelta(hours=6)
        tick = timedelta(microseconds=1)
        old = dict(week=0, codes=["A", "B"], mapping=("alpha", "beta"), provider="15",
                   time=at, score=None, generated=due - tick)
        new = dict(old, generated=due)
        repeat = dict(new, generated=due + tick)
        final = dict(repeat, score=[0, 0])
        pairs = [(old, new), (new, repeat), (new, final), (old, dict(new, week=2)),
                 (old, final), (new, new), (repeat, new), (final, dict(repeat, generated=due + 2 * tick)),
                 (dict(old, generated=at), old), (old, dict(new, time=None)),
                 (old, dict(new, time=at - tick)), (old, dict(new, provider="16")),
                 (old, dict(new, mapping=("a", "beta"))), (old, dict(new, codes=["B", "A"]))]
        for edit in [dict(mapping=(None, "beta")), dict(codes=["A", "TBD"]), dict(time=None)]:
            pairs.append((dict(old, **edit), dict(new, **edit)))
        before = {str(k): pair[0] for k, pair in enumerate(pairs)}
        after = {str(k): pair[1] for k, pair in enumerate(pairs)}
        before["01"] = new
        after["001"] = final
        self.assertEqual(refresh.weekly_score_rechecks(before, after), [
            dict(week=0, crossed=1, repeated=1, arrived=1),
            dict(week=2, crossed=1, repeated=0, arrived=0),
        ])

    def test_score_rechecks_survive_refresh_without_an_event_change(self):
        old, current = "b" * 40, "a" * 40
        game = dict(id="2026_01_A_B", start="2026-12-13T06:00Z", away="Alpha", home="Beta",
                    awayScore=None, homeScore=None, espnId="123456")
        manifest = dict(season=2026, weeks=[dict(week=1, games=1)])
        now = refresh.utc("2026-12-13T12:00Z")
        week = dict(season=2026, week=1, generatedAt=now.isoformat(),
                    schedule=dict(week=1, games=[game], byes=[]))
        folder = self.folder / "weeks"
        folder.mkdir()
        (folder / "1.json").write_text(json.dumps(week))
        previous = dict(week, generatedAt="2026-12-13T05:00Z")
        source = [b"", old.encode(), b"1797163200", json.dumps(manifest).encode(), json.dumps(previous).encode()]
        with patch("refresh.git", side_effect=source):
            report = refresh.compare_schedule(None, self.folder, "NFL", old, current, now, manifest, {1: now})
        row = dict(week=1, crossed=1, repeated=0, arrived=0)
        self.assertEqual(report, dict(newer=1, same=0, added=0, conflicts=[], scoreRechecks=[row]))
        report["previous"] = old[:10]
        gap = dict(week=1, final=False, time=game["start"], updated=week["generatedAt"])
        audit = dict(scheduleComparison=report, gaps=[gap], inventory=dict(weeks=[
            dict(week=1, updated=week["generatedAt"], verified=0, unverified=0, overdue=1)]))
        lines = season.weekly_revision_lines(audit)
        self.assertIn("Weekly score recheck | week 1 | missing after crossing 6h 1, missing in both 6h+ files 0", lines[-1])
        self.assertNotRegex(str(lines), "Alpha|2026_01|123456")
        for bad in ([row, row], [dict(row, week=2)], [dict(row, crossed=True)], [dict(row, extra=0)],
                    [dict(row, repeated=1)], [dict(row, arrived=1)], [dict(row, crossed=0)], None):
            report["scoreRechecks"] = bad
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                season.weekly_revision_lines(audit)
        report["scoreRechecks"] = [row]
        gap["time"] = "2026-12-13T06:00:00.000001Z"
        with self.assertRaises(ValueError):
            season.weekly_revision_lines(audit)

    def test_week_move_warnings_reconcile_multiple_origins_and_destinations(self):
        at = forward.CUTOFF
        earlier = at - timedelta(hours=1)
        game = dict(codes=["A", "B"], mapping=("alpha", "beta"), time=at-timedelta(days=1),
                    score=[0, 7], generated=at, week=0)
        before = {"a": game, "b": game, "c": dict(game, week=1, generated=earlier),
                  "d": dict(game, week=2, mapping=(None, "beta"))}
        after = {"a": dict(game, week=1, generated=earlier), "b": dict(game, week=2, score=[7, 0]),
                 "c": dict(game, week=0, generated=earlier, score=None),
                 "d": dict(before["d"], week=0, generated=earlier, score=None)}
        rows = refresh.weekly_move_warnings(before, after)
        self.assertEqual(rows, [
            dict(previous_week=0, week=1, file_time="older", games=1, matchup=0, scores=0),
            dict(previous_week=0, week=2, file_time="unchanged", games=1, matchup=0, scores=1),
            dict(previous_week=1, week=0, file_time="unchanged", games=1, matchup=0, scores=1),
            dict(previous_week=2, week=0, file_time="older", games=1, matchup=1, scores=0),
        ])
        summary = dict(events=weekly_event_changes(before, after), moveWarnings=rows)
        weeks = [dict(week=n, games=count) for n, count in enumerate([2, 1, 1])]
        inventory = dict(weeks=weeks)
        self.assertEqual(len(season._move_warning_lines(inventory, summary)), 4)
        # Each row fits alone. Combined totals must still fit on both sides.
        weeks[0]["games"] = 1
        with self.assertRaises(ValueError):
            season._move_warning_lines(inventory, summary)
        weeks[0]["games"] = 2
        summary["events"][0]["moved"] = 1
        with self.assertRaises(ValueError):
            season._move_warning_lines(inventory, summary)

    def test_older_week_move_alone_triggers_refresh_gap_exit(self):
        now = forward.CUTOFF - timedelta(days=1)
        nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
        audit = cfb["audit"]
        weeks = audit["inventory"]["weeks"]
        weeks.append(dict(weeks[0], week=0))
        weeks[0]["updated"] = (now - timedelta(hours=1)).isoformat()
        audit.update(weeklyCount=2, verified=2)
        cfb["evaluation"]["finals"] = 2
        cfb["outcomes"]["second"] = cfb["outcomes"]["synthetic"]
        cfb["weeklyV1"].append(["second", 0, *cfb["weeklyV1"][0][2:]])
        event = dict(week=0, listed=0, missing=0, moved=1, schedule=0, different=0,
                     arrived=0, withdrawn=0, revised=0)
        warning = dict(previous_week=0, week=1, file_time="older", games=1, matchup=0, scores=0)
        audit["scheduleComparison"] = dict(previous="b"*10, same=0, newer=2, added=0,
                                           conflicts=[], events=[event], moveWarnings=[warning])
        with patch("refresh.collect", return_value=None), patch("season.integrate", side_effect=[nfl, cfb]), patch(
            "season.datetime"
        ) as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            with self.assertRaises(SystemExit) as stop:
                refresh.main(["--check-football", "--fail-on-gaps", "--since-cfb", "b" * 40])
        self.assertEqual(stop.exception.code, 3)
        self.assertIn("Check week move | week 0 to 1 | older file time | 1 affected", log.getvalue())
        self.assertEqual(log.getvalue().splitlines()[-1], "CFB attention | week moves needing timestamp review 1")
        self.assertNotIn("synthetic", log.getvalue())

    def test_shifted_kickoffs_use_current_week_clock_and_alert_without_score_changes(self):
        now = forward.CUTOFF - timedelta(days=1)
        tick = timedelta(microseconds=1)
        nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
        audit = cfb["audit"]
        inventory = audit["inventory"]
        start = now + timedelta(days=8)
        cfb["weeklyV1"].append(["12345", 0, "C", "D", start.isoformat(), None])
        audit["weeklyCount"] += 1
        inventory.update(lastStart=start.isoformat(), nextStart=start.isoformat())
        inventory["weeks"].append(dict(week=0, updated=now.isoformat(), games=1, verified=0,
                                       missing=1, unverified=0, overdue=0, undated=0, lastStart=start.isoformat()))
        event = dict(week=1, listed=0, missing=0, moved=1, schedule=1, different=0,
                     arrived=0, withdrawn=0, revised=0)
        shift = dict(id="12345", previous_week=1, week=0, previous_start=now.isoformat(),
                     current_start=start.isoformat())
        report = dict(previous="b"*10, same=0, newer=2, added=0, conflicts=[],
                      events=[event], shiftedKickoffs=[shift])
        audit["scheduleComparison"] = report
        initial = deepcopy(cfb)
        with patch("refresh.collect", return_value=None), patch("season.integrate", side_effect=[nfl, cfb]), patch(
            "season.datetime"
        ) as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            with self.assertRaises(SystemExit) as stop:
                refresh.main(["--check-football", "--fail-on-gaps", "--since-cfb", "b" * 40])
        self.assertEqual(stop.exception.code, 3)
        self.assertIn("Weekly kickoff shifted | week 1 to 0 | later | first kickoff reached | 1 affected", log.getvalue())
        self.assertEqual(log.getvalue().splitlines()[-1], "CFB attention | weekly IDs with changed kickoff times 1")
        self.assertNotIn("12345", log.getvalue())
        self.assertEqual(cfb, initial)
        shift["previous_start"] = (now + tick).isoformat()
        self.assertIn("later | before both", season.weekly_revision_lines(audit)[-1])
        shift["previous_start"] = (start + tick).isoformat()
        self.assertIn("earlier | before both", season.weekly_revision_lines(audit)[-1])
        shift["previous_start"] = now.isoformat()
        for bad in ([], [shift, shift], [dict(shift, extra=1)], [dict(shift, id="synthetic")],
                    [dict(shift, current_start=now.isoformat())], [dict(shift, current_start=None)],
                    [dict(shift, previous_start=start.isoformat())], [dict(shift, previous_week=0)],
                    [dict(shift, week=False)], [dict(shift, current_start=(start+tick).isoformat())]):
            report["shiftedKickoffs"] = bad
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                season.check_week_inventory("cfb", cfb, now)
                season.weekly_revision_lines(audit)

    def test_shifted_and_removed_kickoffs_share_week_change_limits(self):
        now = forward.CUTOFF
        audit = self.football_snapshot(now, frozen=False)["audit"]
        audit["inventory"]["weeks"][0].update(games=2, undated=1)
        event = dict(week=1, listed=0, missing=0, moved=0, schedule=1, different=1,
                     arrived=0, withdrawn=0, revised=0)
        lost = dict(id="1", previous_week=1, week=1, previous_start=now.isoformat())
        shift = dict(lost, id="2", current_start=(now - timedelta(hours=1)).isoformat())
        audit["scheduleComparison"] = dict(previous="b"*10, same=0, newer=1, added=0, conflicts=[],
                                           events=[event], shiftedKickoffs=[shift], lostKickoffs=[lost])
        lines = season.weekly_revision_lines(audit)
        self.assertIn("earlier | both kickoffs reached", lines[-1])
        event["different"] = 0
        with self.assertRaises(ValueError):
            season.weekly_revision_lines(audit)

    def test_lost_kickoff_alert_survives_newer_file_without_counting_overdue(self):
        now = forward.CUTOFF - timedelta(days=1)
        nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
        audit = cfb["audit"]
        cfb["weeklyV1"].append(["12345", 1, "C", "D", None, None])
        audit.update(weeklyCount=2, undated=1)
        audit["inventory"]["weeks"][0].update(games=2, missing=1, undated=1)
        event = dict(week=1, listed=0, missing=0, moved=0, schedule=1, different=0,
                     arrived=0, withdrawn=0, revised=0)
        loss = dict(id="12345", previous_week=1, week=1, previous_start=(now-timedelta(days=1)).isoformat())
        audit["scheduleComparison"] = dict(previous="b"*10, same=0, newer=1, added=0,
                                           conflicts=[], events=[event], lostKickoffs=[loss])
        with patch("refresh.collect", return_value=None), patch("season.integrate", side_effect=[nfl, cfb]), patch(
            "season.datetime"
        ) as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            with self.assertRaises(SystemExit) as stop:
                refresh.main(["--check-football", "--fail-on-gaps", "--since-cfb", "b" * 40])
        self.assertEqual(stop.exception.code, 3)
        self.assertIn("Weekly kickoff removed | week 1 to 1 | 1 affected", log.getvalue())
        self.assertEqual(log.getvalue().splitlines()[-1], "CFB attention | weekly IDs losing kickoff times 1")
        self.assertNotIn("12345", log.getvalue())
        self.assertEqual(audit["overdue"], 0)
        for bad in ([], [loss, loss], [dict(loss, extra=1)], [dict(loss, id="synthetic")],
                    [dict(loss, previous_start="invalid")], [dict(loss, week=True)],
                    [dict(loss, previous_week=2)], [dict(loss, week=0)]):
            audit["scheduleComparison"]["lostKickoffs"] = bad
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                season.check_week_inventory("cfb", cfb, now)
                season.weekly_revision_lines(audit)

    def test_move_warnings_check_week_totals_and_trigger_gap_alert(self):
        now = forward.CUTOFF
        cfb = self.football_snapshot(now, frozen=False)
        audit = cfb["audit"]
        audit["inventory"]["weeks"].append(dict(week=0, games=1, updated=now.isoformat()))
        event = dict(week=0, listed=0, missing=0, moved=1, schedule=0, different=0,
                     arrived=1, withdrawn=0, revised=0)
        warning = dict(previous_week=0, week=1, file_time="unchanged", games=1, matchup=0, scores=1)
        report = dict(previous="b"*10, same=0, newer=2, added=0, conflicts=[],
                      events=[event], moveWarnings=[warning])
        audit["scheduleComparison"] = report
        self.assertIn("week 0 to 1 | unchanged file time | 1 affected", season.weekly_revision_lines(audit)[-1])
        self.assertEqual(season.current_football_gaps(cfb, now), {"week moves needing timestamp review": 1})
        for bad in ([], [warning, warning], [dict(warning, private=0)], [dict(warning, week=0)],
                    [dict(warning, previous_week=2)], [dict(warning, games=True)],
                    [dict(warning, games=2, scores=2)], [dict(warning, scores=0)],
                    [dict(warning, matchup=1)], [dict(warning, file_time="newer")]):
            report["moveWarnings"] = bad
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                season.weekly_revision_lines(audit)

    def test_schedule_checkpoint_newer_file_alerts_and_summary_validation(self):
        now = forward.CUTOFF - timedelta(days=1)
        nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
        row = dict(week=1, listed=1, missing=0, moved=1, schedule=1, different=0,
                   arrived=1, withdrawn=0, revised=0)
        report = dict(previous="b" * 10, same=0, newer=1, added=0, conflicts=[], events=[row])
        nfl["audit"]["scheduleComparison"] = dict(report, events=[dict(row, missing=1, withdrawn=2)])
        cfb["audit"]["scheduleComparison"] = report
        with patch("refresh.collect", return_value=None), patch("season.integrate", side_effect=[nfl, cfb]), patch(
            "season.datetime"
        ) as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            with self.assertRaises(SystemExit) as stop:
                refresh.main(["--check-football", "--fail-on-gaps", "--since-nfl", "b" * 40])
            self.assertEqual(stop.exception.code, 3)
            self.assertIn("NFL attention | weeks needing listing or score review 1", log.getvalue())
            self.assertIn("Weekly changes | week 1 | new IDs 1, missing 1, moved 1", log.getvalue())
            self.assertIn("scores added 1, withdrawn 2, revised 0", log.getvalue())
            self.assertNotIn("CFB attention", log.getvalue())
        for bad in ([row, row], [dict(row, week=2)], [dict(row, private=1)],
                    [dict(row, listed=True)], [dict(row, revised=-1)], [{}], None):
            nfl["audit"]["scheduleComparison"] = dict(report, events=bad)
            with self.assertRaises(ValueError):
                season.weekly_revision_lines(nfl["audit"])

    def test_schedule_checkpoint_alerts_count_affected_weeks(self):
        now = forward.CUTOFF - timedelta(days=1)
        nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
        report = dict(previous="b" * 10, same=1, newer=0, added=0, conflicts=[1])
        nfl["audit"]["scheduleComparison"] = report
        cfb["audit"]["scheduleComparison"] = dict(report, conflicts=[])
        with patch("refresh.collect", return_value=None), patch(
            "season.integrate", side_effect=[nfl, cfb]
        ), patch("season.datetime") as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            with self.assertRaises(SystemExit) as stop:
                refresh.main(["--check-football", "--fail-on-gaps", "--since-nfl", "b" * 40])
            self.assertEqual(stop.exception.code, 3)
            self.assertIn("NFL attention | weekly timestamp conflicts 1", log.getvalue())
            self.assertIn("Weekly records changed without a newer timestamp | weeks 1", log.getvalue())
            self.assertNotIn("CFB attention", log.getvalue())
        for bad in (dict(newer=1), dict(conflicts=[True]), dict(conflicts=[2]), dict(previous="private")):
            nfl["audit"]["scheduleComparison"] = dict(report, **bad)
            with self.assertRaises(ValueError):
                season.weekly_revision_lines(nfl["audit"])

    def test_weekly_commit_limits_before_review(self):
        # Both timestamps are in the past at review. Only the second file
        # crosses into the second after the selected Git commit.
        revision = "c" * 40
        committed = b"1797163200"  # 2026-12-13 12:00:00 UTC
        weeks = [{"week": 1, "games": 1, "ids": ["1"]},
                 {"week": 2, "games": 1, "ids": ["2"]}]

        def source(cache, op, *args):
            if op == "rev-parse":
                return revision.encode()
            if op == "ls-tree":
                return b"data/season.json\ndata/weeks/1.json\ndata/weeks/2.json"
            if op == "show":
                if "--format=%ct" in args:
                    self.assertEqual(args[-1], revision)
                    return committed
                if args[0].endswith("season.json"):
                    return json.dumps(dict(season=2026, weeks=weeks)).encode()
                if args[0].endswith("1.json"):
                    return b'{"generatedAt":"2026-12-13T07:00:00.999999-05:00"}'
                return b'{"generatedAt":"2026-12-13T12:00:01Z","private":"hidden"}'
            return b""

        for repo in ("nfl", "cfb"):
            for args in (["--check-football"], ["--football-only"], [], ["--pinned"]):
                with self.subTest(repo=repo, args=args), patch.dict(
                    refresh.SOURCES, {repo: revision}, clear=True
                ), patch("refresh.git", side_effect=source), patch(
                    "refresh.render_review"
                ) as render, patch("refresh.football_review") as check, redirect_stdout(StringIO()) as log:
                    opts = [] if "--check-football" in args else ["--output", str(self.output)]
                    with self.assertRaises(SystemExit) as stop:
                        refresh.main([*args, *opts])
                    self.assertIn(repo.upper() + " week 2 generated after commit", str(stop.exception))
                    self.assertNotRegex(log.getvalue() + str(stop.exception), "hidden|private|12:00")
                    render.assert_not_called()
                    check.assert_not_called()
                    self.assertFalse(self.output.exists())

    def test_weekly_commit_before_kickoff_cannot_supply_a_later_final(self):
        game = dict(id="2026_01_A_B", away="Alpha", home="Beta", awayScore=7, homeScore=10,
                    start="2026-12-13T14:00Z")
        week = dict(season=2026, week=1, generatedAt="2026-12-13T18:00Z",
                    schedule=dict(week=1, games=[game]))
        manifest = dict(season=2026, weeks=[dict(week=1, games=1)])
        folder = self.folder / "weeks"
        folder.mkdir()
        (folder / "1.json").write_text(json.dumps(week))
        report, _ = inspect_week("NFL", manifest, week, refresh.utc("2026-12-14T00:00Z"))
        self.assertEqual(report["weekly_finals"], 1)
        with self.assertRaisesRegex(refresh.SourceFormatError, "NFL week 1 generated after commit"):
            refresh.check_week_clocks(self.folder, "NFL", [1], refresh.utc("2026-12-13T12:00Z"))
        refresh.check_week_clocks(self.folder, "NFL", [1], refresh.utc("2026-12-13T18:00Z"))

    def test_weekly_commit_includes_empty_rounds_and_rejects_bad_clocks(self):
        folder = self.folder / "weeks"
        folder.mkdir()
        file = folder / "19.json"
        committed = refresh.utc("2026-12-13T12:00Z")
        week = dict(season=2026, week=19, generatedAt="2026-12-13T12:00:01Z",
                    schedule=dict(week=19, games=[], byes=[]))
        file.write_text(json.dumps(week))
        with self.assertRaisesRegex(refresh.SourceFormatError, "NFL week 19 generated after commit"):
            refresh.check_week_clocks(self.folder, "NFL", [19], committed)
        for raw in ('{}', 'null', '{"generatedAt":"private"}',
                    '{"generatedAt":1,"generatedAt":"2026-12-13T12:00Z"}'):
            file.write_text(raw)
            with self.subTest(raw=raw), self.assertRaisesRegex(
                refresh.SourceFormatError, "^Invalid NFL week 19 timestamp or file$"
            ):
                refresh.check_week_clocks(self.folder, "NFL", [19], committed)
        with patch("refresh.datetime", wraps=datetime) as clock:
            clock.now.return_value = committed - timedelta(microseconds=1)
            with self.assertRaisesRegex(refresh.SourceFormatError, "Invalid NFL schedule commit time"):
                refresh.check_week_clocks(self.folder, "NFL", [19], committed)
        with patch("refresh.git", return_value=b"private"), self.assertRaisesRegex(
            refresh.SourceFormatError, "^Invalid CFB schedule commit time$"
        ):
            refresh._commit_time(None, "b" * 40, "CFB schedule")

    def test_collection_reads_only_indexed_weeks_and_preserves_names(self):
        revision = "b" * 40
        reads = []
        paths = ["data/season.json", "data/weeks/01.json", "data/weeks/2.json",
                 "data/weeks/1.json", "data/weeks/4.json", "data/weeks/private.json"]

        def source(cache, operation, *args):
            if operation == "rev-parse":
                return revision.encode()
            if operation == "ls-tree":
                return "\n".join(paths).encode()
            if operation == "show":
                if "--format=%ct" in args:
                    return b"1797163200"
                path = args[0].split(":")[1]
                reads.append(path)
                if path == "data/season.json":
                    return b'{"season":2026,"weeks":[{"week":1,"games":1},{"week":4,"games":1}]}'
                if path not in ("data/weeks/1.json", "data/weeks/4.json"):
                    self.fail("Read unlisted file")
                return b'{"generatedAt":"2026-12-13T12:00:00Z"}'
            return b""

        with patch.dict(refresh.SOURCES, {"nfl": revision}, clear=True), patch(
            "refresh.git", side_effect=source
        ), redirect_stdout(StringIO()):
            names = refresh.collect(self.folder, True)
            self.assertEqual(names["nfl"], {"1", "01", "2", "4"})
            refs = json.loads((self.folder / "revisions.json").read_bytes())
            self.assertEqual(refs["weekFiles"], {"nfl": ["01", "1", "2", "4"]})
            self.assertEqual(reads[0], "data/season.json")
            self.assertCountEqual(reads[1:], ["data/weeks/1.json", "data/weeks/4.json"])
            self.assertFalse((self.folder / "nfl/data/weeks/2.json").exists())
            paths.remove("data/weeks/1.json")
            reads.clear()
            with self.assertRaisesRegex(ValueError, "Missing weekly file"):
                refresh.collect(self.folder / "missing", True)
            self.assertEqual(reads, ["data/season.json"])
            paths.remove("data/season.json")
            reads.clear()
            with self.assertRaisesRegex(refresh.SourceFormatError, "Missing football season index"):
                refresh.collect(self.folder / "no-index", True)
            self.assertEqual(reads, [])

    def test_partial_week_fetch_never_reaches_renderer(self):
        revision = "a" * 40
        read_paths = []

        def source(args, **kwargs):
            operation = args[1]
            if operation == "rev-parse":
                return revision.encode()
            if operation == "ls-tree":
                return b"data/season.json\ndata/weeks/1.json\nother.txt\n"
            if operation == "show":
                read_paths.append(args[2])
                if args[2].endswith("/1.json"):
                    raise subprocess.CalledProcessError(128, args, stderr=b"early EOF")
                return b'{"season":2026,"weeks":[{"week":1,"games":1}]}'
            return b""

        with patch.dict(refresh.SOURCES, {"nfl": revision}, clear=True), patch(
            "refresh.subprocess.check_output", side_effect=source
        ), patch("refresh.time.sleep"), patch(
            "refresh.render_review"
        ) as render, redirect_stderr(
            StringIO()
        ):
            with self.assertRaises(refresh.SourceError):
                refresh.run_refresh(self.output, True)
            render.assert_not_called()
        self.assertCountEqual(
            read_paths,
            [revision + ":data/season.json"] + [revision + ":data/weeks/1.json"] * 3,
        )
        self.assertFalse(self.output.exists())

    def run_with_exclusions(self, original, current, *, pinned=False, before=None, after=None,
                            since=None, prior_logs=None, prior_flags=b"", current_seconds=7200, slates=None):
        logs = {path: LOG_HEADER + ENTRY for path in LOG_PATHS.values()}
        originals = {**logs, **(before or {})}
        latest = {**logs, **(after or {})}
        revision = "a" * 40
        path = "data/forecast_log/known_bad.csv"
        header = b"league,at,reason\n"
        calls = []

        def source(cache, op, *args):
            if op == "rev-parse" and args == ("FETCH_HEAD^{commit}",):
                return since.encode()
            if op == "show" and "--format=%ct" in args:
                if cache.name == "nfl":
                    return str(int(forward.CUTOFF.timestamp())).encode()
                self.assertIn(args[-1], (since, revision))
                seconds = current_seconds if args[-1] == revision else 3600
                if seconds is None:
                    return b"private"
                return str(int(forward.CUTOFF.timestamp()) + seconds).encode()
            if op == "rev-parse":
                return revision.encode()
            if op == "ls-tree":
                if cache.name == "nfl":
                    return b"data/season.json\ndata/weeks/1.json"
                files = [key for key, raw in latest.items() if raw is not None]
                return "\n".join(files + list(SLATES) + ([] if current is None else [path])).encode()
            if op == "show":
                spec, = args
                calls.append(spec)
                if spec == revision + ":data/season.json":
                    return b'{"season":2026,"weeks":[{"week":1,"games":1}]}'
                if spec == revision + ":data/weeks/1.json":
                    return b'{"generatedAt":"2026-12-13T12:00:00Z"}'
                ref, name = spec.split(":", 1)
                if name in SLATES:
                    if ref == revision:
                        label, minute = "current", "15:30" if since else "14:07"
                    elif ref == forward.REVISION:
                        label, minute = "original", "12:00"
                    else:
                        self.assertEqual(ref, since)
                        label, minute = "previous", "14:30"
                    return (slates or {}).get((label, name), slate(minute))
                if ref == since:
                    return header + prior_flags if name == path else {**logs, **(prior_logs or {})}[name]
                if ref == revision and name in latest and "/archive/" in name:
                    return latest[name]
                if name in logs:
                    self.assertIn(ref, (revision, forward.REVISION))
                    return (latest if ref == revision else originals)[name]
                if spec == revision + ":" + path:
                    return header + current
                if spec == forward.REVISION + ":" + path:
                    return header + original
                self.fail("Unexpected source read")
            return b""

        metadata = {}

        def render(folder, **kwargs):
            self.assertEqual((folder / "fb-value-board" / path).read_bytes(), header + current)
            self.assertEqual((folder / "previous-board").exists(), since not in (None, revision))
            refs = json.loads((folder / "revisions.json").read_text())
            metadata.update(refs)
            if since not in (None, revision):
                self.assertEqual(refs["archiveScoreChanges"], {"nfl": [], "cfb": []})
                self.assertEqual(refs["archiveForecastChanges"], {"nfl": [], "cfb": []})
            else:
                self.assertNotIn("archiveScoreChanges", refs)
            self.assertEqual(refs["boardCommittedAt"],
                             (forward.CUTOFF + timedelta(seconds=current_seconds)).isoformat())
            return self.html

        sources = {"nfl": revision, "fb-value-board": revision}
        with patch.dict(refresh.SOURCES, sources, clear=True), patch(
            "refresh.git", side_effect=source
        ), patch("refresh.render_review", side_effect=render) as build, patch(
            "refresh.datetime", wraps=datetime
        ) as clock:
            clock.now.return_value = forward.CUTOFF + timedelta(hours=3)
            try:
                refresh.run_refresh(self.output, pinned, coverage=True, since_board=since)
            except refresh.SourceFormatError:
                build.assert_not_called()
                raise
        self.assertEqual(self.output.read_text(), self.html)
        self.assertEqual(calls.count(forward.REVISION + ":" + path), int(not pinned))

        if since:
            for name in [path, *logs, *SLATES]:
                reads = 2 if since == revision and name not in SLATES else 1
                self.assertEqual(calls.count(since + ":" + name), reads)
        for name in logs:
            self.assertEqual(calls.count(forward.REVISION + ":" + name), int(not pinned))

        return metadata

    def test_board_clocks_reject_rollback_in_either_league_even_if_other_advances(self):
        for league, path in zip(("NFL", "CFB"), SLATES):
            for since, overrides in (
                (None, {("current", path): slate("11:59")}),
                ("b" * 40, {("previous", path): slate("11:59")}),
                ("b" * 40, {("current", path): slate("14:29")}),
            ):
                with self.subTest(path=path, since=since, overrides=overrides), redirect_stdout(StringIO()) as log:
                    with self.assertRaisesRegex(refresh.SourceFormatError, league + " board generation moved backward"):
                        self.run_with_exclusions(b"", b"", since=since, slates=overrides)
                    self.assertNotIn("fb-value-board", log.getvalue())
                    self.assertFalse(self.output.exists())

    def test_board_clocks_bound_each_snapshot_by_its_own_commit(self):
        for path in SLATES:
            for label, minute, since in (
                ("original", "14:08", None), ("previous", "15:08", "b" * 40),
                ("current", "16:08", None), ("current", "16:08", "b" * 40),
            ):
                with self.subTest(path=path, label=label, since=since), redirect_stdout(StringIO()):
                    with self.assertRaisesRegex(refresh.SourceFormatError, label + " board generated after commit"):
                        self.run_with_exclusions(b"", b"", since=since, slates={(label, path): slate(minute)})
                    self.assertFalse(self.output.exists())

    def test_board_clocks_allow_same_minute_and_independent_updates(self):
        overrides = {("original", SLATES[0]): slate("14:07 UTC"),
                     ("previous", SLATES[0]): slate("15:07 UTC"),
                     ("current", SLATES[0]): slate("15:07"),
                     ("current", SLATES[1]): slate("16:07 UTC")}
        with redirect_stdout(StringIO()):
            self.run_with_exclusions(b"", b"", since="b" * 40, slates=overrides)

    def test_board_clocks_reject_unusable_metadata_without_printing_values(self):
        for raw in (b"private", b"{}", b'{"meta":null}', b'{"meta":{},"meta":"private"}',
                    slate("private"), slate("12:00", 2025), slate("12:00", 2026.0)):
            with self.subTest(raw=raw), redirect_stdout(StringIO()) as log:
                with self.assertRaisesRegex(refresh.SourceFormatError, "^Invalid CFB previous board metadata$"):
                    self.run_with_exclusions(b"", b"", since="b" * 40, slates={("previous", SLATES[1]): raw})
                self.assertNotIn("private", log.getvalue())
                self.assertFalse(self.output.exists())

    def test_board_clocks_same_revision_reuses_current_files(self):
        with redirect_stdout(StringIO()):
            self.run_with_exclusions(b"", b"", since="a" * 40)

    def test_board_clocks_pinned_replay_skips_current_comparison(self):
        with redirect_stdout(StringIO()):
            self.run_with_exclusions(b"", b"", pinned=True, slates={("current", SLATES[0]): slate("11:59")})

    def test_current_checkpoint_accepts_commit_minute_and_future_kickoff(self):
        # Commit is exactly 16:07:00. A forecast may precede its game by days.
        latest = ENTRY.replace(b"14:07", b"16:07 UTC")
        after = {path: LOG_HEADER + ENTRY + latest for path in LOG_PATHS.values()}
        with redirect_stdout(StringIO()):
            self.run_with_exclusions(b"", b"", after=after, current_seconds=7184)

    def test_current_checkpoint_rejects_later_minutes_even_before_review_clock(self):
        # Commit is 16:07:59, review is 17:07:16. No new row may claim 16:08.
        for league, path in LOG_PATHS.items():
            for source, since in ((b"live", None), (b"backfill", "b" * 40)):
                row = ENTRY.replace(b"14:07", b"16:08").replace(b"live", source)
                flags = league.encode() + b",2026-12-13 16:08,private reason\n" if since else b""
                with self.subTest(league=league, source=source), redirect_stdout(StringIO()) as out:
                    with self.assertRaisesRegex(refresh.SourceFormatError, "^Forecast entry after board commit$"):
                        self.run_with_exclusions(b"", flags, after={path: LOG_HEADER + ENTRY + row},
                                                 current_seconds=7243, since=since)
                    self.assertFalse(self.output.exists())
                    self.assertNotRegex(out.getvalue(), "private|16:08|fb-value-board")

    def test_current_checkpoint_rejects_inconsistent_new_game_keys(self):
        for path in LOG_PATHS.values():
            row = ENTRY.replace(b"14:07", b"16:07").replace(b",9,", b",8,")
            with self.subTest(path=path), redirect_stdout(StringIO()):
                with self.assertRaisesRegex(refresh.SourceFormatError, "Invalid new forecast identity"):
                    self.run_with_exclusions(b"", b"", after={path: LOG_HEADER + ENTRY + row})
                self.assertFalse(self.output.exists())

    def test_current_checkpoint_rejects_clock_before_original_or_after_review(self):
        for seconds, since in ((-1, None), (10801, None), (10801, "b" * 40), (None, "b" * 40)):
            with self.subTest(seconds=seconds, since=since), redirect_stdout(StringIO()):
                message = "Invalid board commit time" if seconds is None else "Invalid current board time"
                with self.assertRaisesRegex(refresh.SourceFormatError, "^" + message + "$"):
                    self.run_with_exclusions(b"", b"", current_seconds=seconds, since=since)
                self.assertFalse(self.output.exists())

    def test_since_board_new_exclusions_match_prior_live_rows_by_league(self):
        retained = b"nfl,2026-12-13 14:07,private retained reason\n"
        flags = (retained + b"cfb,2026-12-13 14:07,private\ncfb,2026-12-13 14:07 UTC,duplicate\n"
                 b"nfl,2026-12-13 15:07,at checkpoint\ncfb,2026-12-13 15:07,backfill only\n"
                 b"cfb,2026-12-13 15:08,new minute\n")
        at = ENTRY.replace(b"14:07", b"15:07")
        extra = at.replace(b"A_B,A,B", b"C_D,C,D")
        previous = {
            LOG_PATHS["nfl"]: LOG_HEADER + ENTRY + at + extra,
            LOG_PATHS["cfb"]: LOG_HEADER + ENTRY + at.replace(b"live", b"backfill"),
        }
        current = {path: raw + at.replace(b"15:07", b"15:08") for path, raw in previous.items()}
        # Unchanged earlier files need no additional Git reads. The freeze
        # matches the backfill-only minute in the CFB log, not a live row.
        for prefix, code in (("docs", "A"), ("docs/cfb", "X")):
            key = f"2026_09_{code}_B"
            game = dict(id=key, game_id="72", away=code, home="B", backfilled=False,
                        kickoff="2026-12-14T00:00Z", frozen_at="2026-12-13 15:07 UTC",
                        win=dict(raw=0.5, adj=0.5, market=0.5))
            current[prefix + "/archive/2026_w09.json"] = json.dumps(
                dict(season=2026, games={key: game})).encode()
        with redirect_stdout(StringIO()) as log:
            refs = self.run_with_exclusions(retained, flags, since="b"*40, prior_flags=retained,
                                            prior_logs=previous, after=current)
        self.assertEqual(refs["newExclusions"], {
            "nfl": dict(through=1, later=0, liveMinutes=1, liveRows=2, freezeMinutes=1,
                        freezeRecords=1, sharedMinutes=1, sameMatchup=1, ambiguousRecords=0),
            "cfb": dict(through=2, later=1, liveMinutes=1, liveRows=1, freezeMinutes=1,
                        freezeRecords=1, sharedMinutes=0, sameMatchup=0, ambiguousRecords=0),
        })
        self.assertNotIn("private", str(refs) + log.getvalue())
        self.assertNotIn("2026_09", str(refs) + log.getvalue())

    def test_new_exclusions_use_previous_freezes_and_resolve_all_weeks_first(self):
        folder = self.folder / "docs/cfb/archive"
        folder.mkdir(parents=True)
        previous = refresh.utc("2026-12-13T15:07:16Z")
        first = previous.replace(second=0)
        earlier = first - timedelta(minutes=2)
        later = first + timedelta(minutes=1)
        kickoff = refresh.utc("2026-12-14T00:00Z")
        live = Counter({
            ("2026_01_A_B", kickoff - timedelta(microseconds=1), "A", "B"): 1,
            ("2026_01_C_B", kickoff, "B", "C"): 1,
            ("2026_01_D_B", kickoff, "D", "B"): 1,
            ("2026_02_A_B", kickoff, "A", "B"): 1,
        })
        flags = {"cfb": {first: live, earlier: Counter(), later: Counter()}}


        def game(letter, event, **changes):
            row = dict(id=f"2026_01_{letter}_B", game_id=event, away=letter, home="B", backfilled=False,
                       kickoff="2026-12-14T00:00Z", frozen_at="2026-12-13 15:07",
                       win=dict(raw=0.4, adj=0.5, market=0.6))
            return dict(row, **changes)

        def raw(*games):
            return json.dumps(dict(season=2026, games={row["id"]: row for row in games})).encode()

        diff = (b"M\0docs/cfb/archive/2026_w01.json\0D\0docs/cfb/archive/2026_w02.json\0"
                b"A\0docs/cfb/archive/2026_w03.json\0")
        old = raw(game("A", 1), game("C", 2), game("D", 3), game("E", 4, backfilled=True),
                  game("F", 5, frozen_at="private"), game("G", 6, win={}),
                  game("H", 7, kickoff="2026-12-13T15:07Z"), game("J", 8, away="TBD"),
                  game("K", 9, frozen_at="2026-12-13 15:06"))
        deleted = raw(game("L", 10, id="2026_02_L_B", frozen_at="2026-12-13 15:05 UTC"))
        (folder / "2026_w01.json").write_bytes(raw(game("A", 1, frozen_at="2026-12-13 15:08")))
        (folder / "2026_w03.json").write_bytes(raw(game("M", 11, id="2026_03_M_B")))
        # An unchanged reconstructed duplicate invalidates the earlier event.
        (folder / "2026_w04.json").write_bytes(raw(game("N", "3", id="2026_04_N_B", backfilled=True)))
        with patch("refresh.git", side_effect=[diff, old, deleted]) as git:
            result = refresh.changed_archive_weeks(None, self.folder, "b"*40, "a"*40,
                                                   previous, later, flagged_rows=flags)
        self.assertEqual(git.call_count, 3)
        self.assertEqual(result["newExclusions"], {"cfb": dict(
            through=2, later=1, liveMinutes=1, liveRows=4, freezeMinutes=2,
            freezeRecords=3, sharedMinutes=1, sameMatchup=0, ambiguousRecords=1)})
        self.assertNotRegex(str(result), r"private|2026_01_|15:05|0\.4")
        self.assertNotIn("15:07", str(result["newExclusions"]))

    def test_new_exclusions_validate_freeze_counts_before_display(self):
        valid = dict(through=3, later=1, liveMinutes=2, liveRows=4,
                     freezeMinutes=2, freezeRecords=3, sharedMinutes=1, sameMatchup=2, ambiguousRecords=2)
        lines = list(season.archive_revision_lines(dict(newExclusions=valid)))
        self.assertIn("previous archive 2 matching minutes, 3 records", str(lines))
        self.assertIn("1 minute in both sources", str(lines))
        self.assertIn("same matchup 2", str(lines))
        self.assertIn("2 ambiguous records", str(lines))
        for bad in (dict(valid, freezeMinutes=4), dict(valid, freezeRecords=1),
                    dict(valid, freezeMinutes=0), dict(valid, sharedMinutes=3),
                    dict(valid, sharedMinutes=0), dict(valid, sameMatchup=3), dict(valid, ambiguousRecords=True),
                    dict(valid, ambiguousRecords=-1), dict(valid, private=1),
                    {k:v for k,v in valid.items() if k != "sharedMinutes"}):
            with self.subTest(row=bad), self.assertRaises(ValueError):
                list(season.archive_revision_lines(dict(newExclusions=bad)))

    def test_since_board_new_exclusions_do_not_change_grades_or_other_league(self):
        write, now = self.verified_nfl_fixture()
        write("revisions.json", {})
        baseline = season.integrate(self.folder, "nfl", now)
        row = dict(through=1, later=2, liveMinutes=0, liveRows=0)
        write("revisions.json", dict(newExclusions=dict(cfb=row)))
        self.assertEqual(season.integrate(self.folder, "nfl", now), baseline)
        write("revisions.json", dict(newExclusions=dict(nfl=row)))
        review = season.integrate(self.folder, "nfl", now)
        self.assertEqual(season.current_football_gaps(review, now), {"new forecast exclusion minutes": 3})
        self.assertIn("  New forecast exclusions | through previous commit 1, later 2 | "
                      "previous live log 0 matching minutes, 0 rows", season.coverage_lines("nfl", review, now))
        self.assertEqual(review["audit"].pop("newExclusions"), row)
        self.assertEqual(review, baseline)
        enriched = dict(row, freezeMinutes=1, freezeRecords=2, ambiguousRecords=1, sharedMinutes=0, sameMatchup=0)
        write("revisions.json", dict(newExclusions=dict(nfl=enriched)))
        review = season.integrate(self.folder, "nfl", now)
        self.assertEqual(season.current_football_gaps(review, now), {"new forecast exclusion minutes": 3})
        self.assertIn("0 minutes in both sources", str(season.coverage_lines("nfl", review, now)))
        self.assertEqual(review["audit"].pop("newExclusions"), enriched)
        self.assertEqual(review, baseline)
        for invalid in [None, {}, dict.fromkeys(row, 0), dict(row, private=1), dict(row, through=True),
                        dict(row, later=-1), dict(row, liveMinutes=2, liveRows=2),
                        dict(row, liveMinutes=1), dict(row, liveRows=1)]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                list(season.archive_revision_lines(dict(newExclusions=invalid)))

    def test_since_board_new_exclusions_alone_raise_gap_alert(self):
        now = forward.CUTOFF - timedelta(hours=1)
        nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
        cfb["audit"]["newExclusions"] = dict(through=0, later=1, liveMinutes=0, liveRows=0)
        with patch("refresh.collect", return_value=None), patch(
            "season.integrate", side_effect=[nfl, cfb]
        ), patch("season.datetime") as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            with self.assertRaises(SystemExit) as caught:
                refresh.main(["--since-board", "b"*40, "--check-football", "--fail-on-gaps"])
            self.assertEqual(caught.exception.code, 3)
            self.assertIn("CFB attention | new forecast exclusion minutes 1", log.getvalue())
            self.assertNotIn("NFL attention", log.getvalue())

    def test_since_board_accepts_additions_and_compares_both_checkpoints(self):
        previous = "b" * 40
        old = ENTRY.replace(b"14:07", b"15:07")
        new = ENTRY.replace(b"14:07", b"15:08")
        flag = b"cfb,2026-12-13 15:07,private reason\n"
        before = {name: LOG_HEADER + ENTRY + old for name in LOG_PATHS.values()}
        after = {name: LOG_HEADER + new + old + ENTRY for name in LOG_PATHS.values()}
        with redirect_stdout(StringIO()) as out:
            refs = self.run_with_exclusions(b"", flag, after=after, since=previous,
                                            prior_logs=before, prior_flags=flag)
        self.assertNotIn("newExclusions", refs)
        self.assertIn("Forecast history checked through 2026-12-13T15:07:16+00:00", out.getvalue())
        self.assertIn("fb-value-board 5 input files " + "a" * 40, out.getvalue())
        self.assertNotIn("private", out.getvalue())

    def test_since_board_rejects_later_rewrites_and_removed_flags_before_render(self):
        old = ENTRY.replace(b"14:07", b"15:07")
        new = ENTRY.replace(b"14:07", b"15:08")
        flag = b"nfl,2026-12-13 15:07,private reason\n"
        for league, prior, current, flags in (
            ("nfl", old, b"", b""), ("cfb", old, old.replace(b",1,", b",8,"), b""),
            ("nfl", b"", old, b""), ("cfb", old, new, b""),
            ("cfb", b"", old.replace(b"15:07", b"14:58"), b""),
            ("cfb", old, old, flag), ("nfl", new, new, b""),
        ):
            path = LOG_PATHS[league]
            with self.subTest(league=league, prior=prior, current=current), redirect_stdout(StringIO()) as out:
                with self.assertRaisesRegex(refresh.SourceFormatError, "previous board"):
                    self.run_with_exclusions(b"", b"", since="b" * 40, prior_flags=flags,
                                             prior_logs={path: LOG_HEADER + ENTRY + prior},
                                             after={path: LOG_HEADER + ENTRY + current})
                self.assertFalse(self.output.exists())
                self.assertNotIn("private", out.getvalue())

    def test_since_board_cannot_replace_the_original_comparison(self):
        missing = {LOG_PATHS["nfl"]: LOG_HEADER}
        with redirect_stdout(StringIO()), self.assertRaisesRegex(
            refresh.SourceFormatError, "^Original forecast history changed$"
        ):
            self.run_with_exclusions(b"", b"", since="b" * 40, prior_logs=missing, after=missing)
        self.assertFalse(self.output.exists())

    def test_since_board_rejects_unconfirmed_revision_and_unusable_clocks(self):
        previous, current = "b" * 40, "a" * 40
        start = int(forward.CUTOFF.timestamp())
        for resolved, earlier, latest in (
            (current, start, start), (previous, start - 1, start),
            (previous, start + 1, start), (previous, "private", start),
            (previous, 9999999999, start),
        ):
            def source(cache, operation, *args):
                if operation == "fetch":
                    self.assertEqual(args[-2:], ("origin", previous))
                    return b""
                if operation == "rev-parse":
                    return resolved.encode()
                self.assertEqual((operation, *args[:-1]), ("show", "-s", "--format=%ct"))
                return str(earlier if args[-1] == previous else latest).encode()

            with self.subTest(earlier=earlier, latest=latest), patch("refresh.git", side_effect=source):
                with self.assertRaises(refresh.SourceFormatError) as error:
                    refresh.check_previous_board(None, self.folder, previous, current,
                                                 current_time=datetime.fromtimestamp(latest, forward.CUTOFF.tzinfo))
                self.assertNotIn("private", str(error.exception))

    def test_since_board_same_commit_still_checks_history_without_fetch(self):
        revision = "a" * 40
        stamp = str(int(forward.CUTOFF.timestamp())).encode()
        with patch("refresh.git", return_value=stamp) as git, patch(
            "refresh.check_original_exclusions", return_value=set()
        ) as flags, patch("refresh.check_original_logs", return_value=0) as logs, redirect_stdout(StringIO()):
            refresh.check_previous_board(None, self.folder, revision, revision, current_time=forward.CUTOFF)
        self.assertTrue(all(c.args[1] == "show" for c in git.call_args_list))
        flags.assert_called_once_with(None, self.folder, revision=revision)
        logs.assert_called_once_with(None, self.folder, revision=revision, cutoff=forward.CUTOFF,
                                     current_time=forward.CUTOFF, flagged_rows={})

    def test_since_board_requires_full_commit_and_current_mode(self):
        for args in (["--pinned", "--since-board", "a" * 40], ["--since-board", "HEAD"],
                     ["--since-board", "a" * 39], ["--since-board", "x" * 40],
                     ["--since-board=--upload-pack=private"]):
            with self.subTest(args=args), patch("refresh.collect") as collect, redirect_stderr(StringIO()):
                with self.assertRaises(SystemExit) as error:
                    refresh.main(args)
                self.assertEqual(error.exception.code, 2)
                collect.assert_not_called()

    def test_since_board_failure_stops_every_current_mode(self):
        revision = "b" * 40
        for args in ([], ["--football-only"], ["--check-football"], ["--check-football", "--fail-on-gaps"]):
            opts = [] if "--check-football" in args else ["--output", str(self.output)]
            with self.subTest(args=args), patch(
                "refresh.collect", side_effect=refresh.SourceFormatError("Invalid previous board")
            ) as collect, patch("refresh.render_review") as render, patch("refresh.football_review") as check:
                with self.assertRaisesRegex(SystemExit, "Invalid previous board"):
                    refresh.main([*args, *opts, "--since-board", revision])
                self.assertEqual(collect.call_args.kwargs["since_board"], revision)
                check.assert_not_called()
                render.assert_not_called()
                self.assertFalse(self.output.exists())

    def test_history_accepts_reordered_rows_columns_later_entries_and_college_week_move(self):
        earlier = ENTRY.replace(b"14:07", b"13:45")
        later = ENTRY.replace(b"14:07", b"14:08")
        changed = (earlier + later + ENTRY).replace(b",9,2026_09_", b",20,2026_20_")
        changed = changed.replace(b"14:07,", b"14:07 UTC,")
        rows = (LOG_HEADER + changed).splitlines()
        reordered = b"\n".join(b",".join(reversed(row.split(b","))) for row in rows)
        path = LOG_PATHS["cfb"]
        with redirect_stdout(StringIO()) as output:
            self.run_with_exclusions(b"", b"", before={path: LOG_HEADER + ENTRY + earlier},
                                     after={path: reordered})
        self.assertIn("CFB forecast history | week-only ID changes 1", output.getvalue())
        self.assertNotIn("private", output.getvalue())

    def test_history_rejects_rewrites_even_at_flagged_minutes_before_rendering(self):
        flag = b"nfl,2026-12-13 14:07,flagged\n"
        for row in (
            b"", ENTRY + ENTRY, ENTRY + ENTRY.replace(b"14:07", b"14:06"),
            ENTRY.replace(b"14:07", b"14:08"), ENTRY.replace(b"live", b"backfill"),
            ENTRY.replace(b",3,", b",7,"), ENTRY.replace(b"private", b""),
            ENTRY.replace(b"14T00", b"14T01"), ENTRY.replace(b",A,B,", b",B,A,"),
            ENTRY.replace(b",9,2026_09_", b",20,2026_20_"),
        ):
            with self.subTest(row=row), redirect_stdout(StringIO()) as output:
                with self.assertRaisesRegex(refresh.SourceFormatError, "^Original forecast history changed$"):
                    self.run_with_exclusions(flag, flag, after={LOG_PATHS["nfl"]: LOG_HEADER + row})
                self.assertFalse(self.output.exists())
                self.assertNotIn("private", output.getvalue())

    def test_college_week_move_cannot_split_merge_or_ambiguously_remap_history(self):
        second = ENTRY.replace(b"14:07", b"13:45")
        moved = ENTRY.replace(b",9,2026_09_", b",20,2026_20_")
        other = moved.replace(b"20,2026_20_", b"21,2026_21_")
        path = LOG_PATHS["cfb"]
        for before, after in (
            (ENTRY + second, moved + second), (moved + second, ENTRY + second),
            (ENTRY + moved, other + other.replace(b"21,2026_21_", b"22,2026_22_")),
            (ENTRY, moved.replace(b",20,", b",9,")), (ENTRY, moved.replace(b",1,", b",0,")),
            (ENTRY.replace(b"live", b"backfill"), ENTRY),
        ):
            with self.subTest(after=after), redirect_stdout(StringIO()):
                with self.assertRaisesRegex(refresh.SourceFormatError, "^Original forecast history changed$"):
                    self.run_with_exclusions(b"", b"", before={path: LOG_HEADER + before},
                                             after={path: LOG_HEADER + after})
                self.assertFalse(self.output.exists())

    def test_missing_or_unreadable_forecast_history_stops_refresh(self):
        for raw in (None, b"private", LOG_HEADER + b"\xff", LOG_HEADER + b"private"):
            with self.subTest(raw=raw), redirect_stdout(StringIO()):
                with self.assertRaises(refresh.SourceFormatError) as error:
                    self.run_with_exclusions(b"", b"", after={LOG_PATHS["cfb"]: raw})
                self.assertNotIn("private", str(error.exception))
                self.assertFalse(self.output.exists())

    def test_current_refresh_preserves_all_original_exclusions_before_rendering(self):
        nfl = b"nfl,2026-10-10 12:30,private reason\n"
        cfb = b"cfb,2026-10-10 12:30,private reason\n"
        other = b"nfl,2026-10-10 12:31,private reason\n"
        for current in (b"", nfl + nfl, cfb + other, cfb + cfb, nfl + other):
            log = StringIO()
            with self.subTest(current=current), redirect_stdout(log), redirect_stderr(log):
                with self.assertRaisesRegex(refresh.SourceFormatError, "^Missing original forecast exclusion$"):
                    self.run_with_exclusions(nfl + cfb, current)
                self.assertFalse(self.output.exists())
                self.assertNotIn("private", log.getvalue())
                self.assertNotIn("12:30", log.getvalue())

    def test_current_refresh_rejects_absent_or_unreadable_exclusion_evidence(self):
        good = b"nfl,2026-10-10 12:30,flagged\n"
        for original, current, message in [
            (good, None, "Missing forecast exclusion file"),
            (good, good + b"\xff", "Invalid forecast exclusion encoding"),
            (b"cfb,private,reason\n", good, "Invalid forecast timestamp"),
            (good, good + b"other,2026-10-10 12:30,reason\n", "Invalid exclusion league"),
        ]:
            with self.subTest(message=message), redirect_stdout(StringIO()):
                with self.assertRaisesRegex(refresh.SourceFormatError, "^" + message + "$"):
                    self.run_with_exclusions(original, current)
                self.assertFalse(self.output.exists())

    def test_current_refresh_allows_added_flags_and_equivalent_utc_minutes(self):
        original = b"nfl,2026-10-10 12:30,first\ncfb,2026-10-11 13:45 UTC,second\n"
        current = (b"cfb,2026-10-11 13:45,updated\nnfl,2026-10-10 12:30 UTC,kept\n"
                   b"cfb,2026-10-12 01:10,extra\n")
        with redirect_stdout(StringIO()):
            self.run_with_exclusions(original, current)

    def test_pinned_replay_does_not_read_later_exclusions(self):
        with redirect_stdout(StringIO()):
            self.run_with_exclusions(b"nfl,2026-10-10 12:30,flagged\n", b"", pinned=True)

    def test_current_refresh_never_saves_a_partial_or_missing_cohort(self):
        for missing in ({"nfl"}, {"cfb"}, {"nfl", "cfb"}):
            def integrate(folder, league, now):
                panel = None if league in missing else {"size": forward.EXPECTED[league]}
                return dict(season=2026, forward=panel)

            log = StringIO()
            with self.subTest(missing=missing), patch("refresh.collect", return_value=None), patch(
                "season.datetime"
            ) as clock, patch("season.integrate", side_effect=integrate), patch(
                "season.season_page", return_value=self.html
            ) as page, patch("season.coverage_lines", return_value=["partial"]), redirect_stdout(log):
                clock.now.return_value = forward.CUTOFF
                for coverage in (False, True):
                    with self.assertRaisesRegex(refresh.SourceFormatError, "^Incomplete frozen cohort$"):
                        refresh.run_refresh(self.output, False, coverage=coverage)
                page.assert_not_called()
                self.assertFalse(self.output.exists())
                self.assertEqual(log.getvalue(), "")

    def football_snapshot(self, now, *, frozen=True):
        start = (now - timedelta(hours=8)).isoformat()
        updated = now.isoformat()
        game = dict(id="synthetic", away="A", home="B", time=start, weeklyAt=updated,
                    archive="Score recorded", overdue=False, outcome="Away win",
                    status="Graded", reason="Scores agree")
        panel = dict(size=1, graded=1, counts={}, audit=[game]) if frozen else None
        audit = dict(starts=[], withheld=0, onlyBoard=0, matched=0, hidden=0, expected=0, undated=0,
                     absent=0, end=(now + timedelta(days=7)).isoformat(),
                     verified=1, overdue=0, gaps=[], weeklyCount=1, oldestPending=None,
                     inventory=dict(unlisted=[], gaps=[], weeks=[dict(week=1, updated=updated, games=1, verified=1,
                                                missing=0, overdue=0, undated=0, unverified=0,
                                                lastStart=start)], nextStart=None, lastStart=start))
        return dict(season=2026, generated=updated, forward=panel, audit=audit,
                    games=[], weeklyListings=[], undatedBoard=0, evaluation=dict(finals=1),
                    outcomes={"synthetic": [start, "Visitors", "Hosts", 7, 3]},
                    weeklyV1=[["synthetic", 1, "A", "B", start, [7, 3]]])

    def test_remote_week_gaps_survive_check_and_saved_review(self):
        now = forward.CUTOFF
        nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
        inventory = cfb["audit"]["inventory"]
        inventory["weeks"].append(dict(inventory["weeks"][0], week=4))
        inventory["gaps"] = [2, 3]
        cfb["audit"].update(weeklyCount=2, verified=2)
        cfb["evaluation"]["finals"] = 2
        cfb["outcomes"]["second"] = cfb["outcomes"]["synthetic"]
        cfb["weeklyV1"].append(["second", 4, *cfb["weeklyV1"][0][2:]])
        names = {"cfb": {"1", "01", "02", "4", "9"}, "nfl": {"1"}}
        lines = []
        refs = {"nfl": "a"*40, "cfb": "b"*40, "fb-value-board": "c"*40,
                "weekFiles": {k: sorted(v) for k, v in names.items()}}
        with patch("season.datetime") as clock, patch(
            "season.integrate", side_effect=lambda _, league, now: deepcopy({"nfl": nfl, "cfb": cfb}[league])
        ), patch("season.season_page", return_value=self.html) as page:
            clock.now.return_value = now
            with patch("refresh.collect", return_value=names), redirect_stdout(StringIO()) as log:
                refresh.main(["--check-football", "--pinned"])
            page.assert_not_called()
            season.render_review(self.folder, coverage=lines, week_names=names)
            self.assertEqual(log.getvalue().splitlines()[1:], lines)
            (self.folder / "revisions.json").write_text(json.dumps(refs))
            replay = []
            season.render_review(self.folder, coverage=replay)
            self.assertEqual(replay, lines)
        rendered = page.call_args.args[0]["cfb"]["audit"]["inventory"]
        self.assertEqual(rendered["unlisted"], ["01", "02", "9"])
        self.assertEqual(rendered["gaps"], [3])
        self.assertIn("  Outside season index | 01.json, 02.json, 9.json | excluded", lines)
        self.assertEqual(lines.count("  No index entry or file | week 3 | games unknown"), 1)

    def test_replay_week_files_reject_incomplete_or_conflicting_lists_before_render(self):
        now = forward.CUTOFF
        names = {"nfl": {"1"}, "cfb": {"1", "02"}}
        cases = [(None, None), ({"nfl": ["1"]}, None), ({"nfl": ["1"], "cfb": ["1", "03"]}, names)]
        for value in ([], ["02"], ["1", "1"], ["1", "private"], [1], "1"):
            cases.append(({"nfl": ["1"], "cfb": value}, None))
        for saved, supplied in cases:
            with self.subTest(saved=saved), patch("season.datetime") as clock, patch(
                "season.integrate", side_effect=lambda *_: self.football_snapshot(now, frozen=False)
            ), patch("season.season_page") as page:
                clock.now.return_value = now
                (self.folder / "revisions.json").write_text(json.dumps(dict(weekFiles=saved)))
                coverage = ["prior"]
                with self.assertRaisesRegex(refresh.SourceFormatError, "^Inconsistent football review$"):
                    season.render_review(self.folder, coverage=coverage, week_names=supplied)
                self.assertEqual(coverage, ["prior"])
                page.assert_not_called()

    def test_replay_week_files_reject_extra_local_week_even_if_git_excluded_it(self):
        now = forward.CUTOFF
        nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
        nfl["audit"]["inventory"]["unlisted"] = ["02"]
        saved = {"nfl": ["1", "02"], "cfb": ["1"]}
        (self.folder / "revisions.json").write_text(json.dumps(dict(weekFiles=saved)))
        with patch("season.datetime") as clock, patch("season.integrate", side_effect=[nfl, cfb]):
            clock.now.return_value = now
            with self.assertRaisesRegex(refresh.SourceFormatError, "^Inconsistent football review$"):
                season.football_review(self.folder)

    def test_swapped_week_totals_stop_both_refresh_modes_before_render(self):
        now = forward.CUTOFF + timedelta(days=1)
        first, second = (self.football_snapshot(now, frozen=False) for _ in range(2))
        start = second["weeklyV1"][0][4]
        second["weeklyV1"].extend([["other", 2, "C", "D", start, [6, 6]],
                                   ["third", 2, "E", "F", start, [2, 3]]])
        second["audit"].update(weeklyCount=3, verified=3)
        second["evaluation"]["finals"] = 3
        weeks = second["audit"]["inventory"]["weeks"]
        weeks.append(dict(weeks[0], week=2, games=2, verified=2))
        with patch("season.datetime") as clock, patch("season.integrate", side_effect=[first, second]), patch(
            "season.season_page", return_value=self.html
        ):
            clock.now.return_value = now
            self.assertEqual(season.render_review(self.folder), self.html)
        weeks[0]["week"], weeks[1]["week"] = 2, 1
        for verbose in (False, True):
            target = self.folder / f"swapped-{verbose}.html"
            log = StringIO()
            with self.subTest(verbose=verbose), patch("refresh.collect", return_value=None), patch(
                "season.datetime"
            ) as clock, patch("season.integrate", side_effect=[first, second]), patch(
                "season.season_page", return_value=self.html
            ) as page, redirect_stdout(log):
                clock.now.return_value = now
                with self.assertRaisesRegex(refresh.SourceFormatError, "^Inconsistent football review$"):
                    refresh.run_refresh(target, True, coverage=verbose)
                page.assert_not_called()
                self.assertFalse(target.exists())
                self.assertEqual(log.getvalue(), "")

    def test_inconsistent_second_league_stops_both_refresh_modes_before_render(self):
        now = forward.CUTOFF + timedelta(days=1)
        for change in ("schedule", "results", "winner", "tie", "duplicate"):
            first, second = self.football_snapshot(now), self.football_snapshot(now)
            if change == "schedule":
                second["audit"]["expected"] = 1
            elif change == "results":
                second["audit"]["verified"] = 0
            elif change == "winner":
                second["weeklyV1"][0][-1] = [3, 7]
            elif change == "tie":
                second["weeklyV1"][0][-1] = [7, 7]
            else:
                second["forward"]["audit"].append(second["forward"]["audit"][0])
            for verbose in (False, True):
                log = StringIO()
                target = self.folder / f"{change}-{verbose}.html"
                with self.subTest(change=change, verbose=verbose), patch("refresh.collect", return_value=None), patch(
                    "season.datetime"
                ) as clock, patch("season.integrate", side_effect=[first, second]), patch(
                    "season.season_page", return_value=self.html
                ) as page, redirect_stdout(log):
                    clock.now.return_value = now
                    with self.assertRaisesRegex(refresh.SourceFormatError, "^Inconsistent football review$"):
                        refresh.run_refresh(target, False, coverage=verbose)
                    page.assert_not_called()
                    self.assertFalse(target.exists())
                    self.assertEqual(log.getvalue(), "")

    def test_failed_review_does_not_append_a_partial_summary(self):
        now = forward.CUTOFF + timedelta(days=1)
        first, second = self.football_snapshot(now), self.football_snapshot(now)
        second["forward"]["audit"][0]["outcome"] = "Home win"
        lines = ["previous"]
        with patch("season.datetime") as clock, patch(
            "season.integrate", side_effect=[first, second]
        ), self.assertRaises(ValueError):
            clock.now.return_value = now
            season.render_review(self.folder, coverage=lines)
        self.assertEqual(lines, ["previous"])

    def test_current_refresh_does_not_require_a_cohort_outside_its_scope(self):
        fixture = self.football_snapshot(forward.CUTOFF - timedelta(microseconds=1), frozen=False)
        with patch("season.datetime") as clock, patch(
            "season.integrate", return_value=fixture
        ), patch("season.season_page", return_value=self.html):
            clock.now.return_value = forward.CUTOFF - timedelta(microseconds=1)
            self.assertEqual(season.render_review(self.folder, require_forward=True), self.html)
            clock.now.return_value = forward.CUTOFF + timedelta(days=365)
            fixture.update(self.football_snapshot(clock.now.return_value, frozen=False), season=2027)
            self.assertEqual(season.render_review(self.folder, require_forward=True), self.html)

    def frozen_pair(self, folder, now):
        """Use two tiny pinned sources for the full pre-render checks."""
        inputs = folder / "forward"
        inputs.mkdir(exist_ok=True)
        snapshots = {}
        for league in ("nfl", "cfb"):
            data = self.football_snapshot(now)
            panel = data["forward"]
            game = dict(away="A", home="B", kickoff=panel["audit"][0]["time"],
                        win=dict(raw=0, adj=0.5, market=1))
            game["id" if league == "nfl" else "game_id"] = "synthetic"
            raw = json.dumps(dict(meta=dict(season=2026, generated="2026-12-13 12:00 UTC"),
                                  slate=dict(games=[game]))).encode()
            digest = sha256(raw).hexdigest()
            (inputs / (league + ".json")).write_bytes(raw)
            self.enterContext(patch.dict(forward.DIGEST, {league: digest}))
            self.enterContext(patch.dict(forward.EXPECTED, {league: 1}))
            panel.update(snapshotDigest=digest, generated="2026-12-13T12:00:00+00:00",
                         cutoff=forward.CUTOFF.isoformat(), results=forward.summarize([(0, 0, 0.5, 1)]))
            snapshots[league] = data
        return snapshots

    def test_football_collection_skips_only_basketball(self):
        repos = []

        def source(cache, op, *args):
            if op == "init":
                repos.append(cache.name)
                if cache.name in ("nba", "cbb"):
                    raise refresh.SourceError("Basketball unavailable")
            if op == "rev-parse":
                return refresh.SOURCES[cache.name].encode()
            if op == "ls-tree":
                if cache.name == "fb-value-board":
                    return "\n".join(["data/forecast_log/known_bad.csv", *LOG_PATHS.values(), *SLATES]).encode()
                return b"data/season.json\ndata/weeks/1.json"
            if op == "show":
                if "--format=%ct" in args:
                    return str(int(forward.CUTOFF.timestamp())).encode()
                if args[0].endswith("weeks/1.json"):
                    return b'{"generatedAt":"2026-12-13T12:00:00Z"}'
                if args[0].endswith(SLATES):
                    return slate("12:00")
                if args[0].endswith("_2026.csv"):
                    return LOG_HEADER + ENTRY
                if args[0].endswith(".csv"):
                    return b"league,at,reason\nnfl,2026-10-10 12:30,flagged\n"
                return b'{"season":2026,"weeks":[{"week":1,"games":1,"ids":["100"]}]}'
            return b""

        with patch("refresh.git", side_effect=source), redirect_stdout(StringIO()):
            for pinned in (True, False):
                repos.clear()
                folder = self.folder / str(pinned)
                with patch("refresh.check_original_exclusions", wraps=refresh.check_original_exclusions) as check:
                    refresh.collect(folder, pinned, football_only=True)
                self.assertEqual(repos, ["nfl", "cfb", "fb-value-board"])
                refs = json.loads((folder / "revisions.json").read_text())
                self.assertEqual(refs.pop("boardCommittedAt"), forward.CUTOFF.isoformat())
                self.assertEqual(refs.pop("scheduleCommittedAt"),
                                 {league: forward.CUTOFF.isoformat() for league in ("nfl", "cfb")})
                self.assertEqual(refs.pop("weekFiles"), {"nfl": ["1"], "cfb": ["1"]})
                files = refs.pop("footballFiles")
                for name in ["nfl/data/season.json", "cfb/data/weeks/1.json",
                             "fb-value-board/data/forecast_log/known_bad.csv",
                             "fb-value-board/data/forecast_log/cfb_2026.csv",
                             "fb-value-board/docs/data.json", "fb-value-board/docs/cfb/data.json"]:
                    self.assertEqual(files[name], sha256((folder / name).read_bytes()).hexdigest())
                self.assertEqual(set(refs), set(repos))
                self.assertEqual(check.call_count, int(not pinned))
                for league in ("nfl", "cfb"):
                    self.assertEqual((folder / "forward" / (league + ".json")).exists(), not pinned)
            with self.assertRaises(refresh.SourceError):
                refresh.run_refresh(self.output, False)
            self.assertFalse(self.output.exists())

    def test_gap_check_requires_current_no_save_mode(self):
        for options in ([], ["--football-only"], ["--check-football", "--pinned"],
                        ["--check-football", "--output", str(self.output)]):
            with self.subTest(options=options), patch("refresh.collect") as collect, redirect_stderr(StringIO()):
                with self.assertRaises(SystemExit) as caught:
                    refresh.main(["--fail-on-gaps", *options])
                self.assertEqual(caught.exception.code, 2)
                collect.assert_not_called()

    def test_gap_check_uses_earlier_source_and_counts_each_match_once(self):
        now = forward.CUTOFF
        data = self.football_snapshot(now)
        hour = timedelta(hours=1)
        tick = timedelta(microseconds=1)
        row = dict(id="synthetic", status="Shown")
        data["audit"]["starts"] = [row]
        for weekly, board, until, expected in (
            (25 * hour, 26 * hour, 48 * hour, "matches with stale files"),
            (hour, 24 * hour + tick, hour, "matches with stale files"),
            (24 * hour + tick, hour, hour, "matches with stale files"),
            (24 * hour, hour, tick, "refresh before kickoff in next 24h"),
            (tick, tick, 24 * hour, "refresh before kickoff in next 24h"),
            (tick, tick, 24 * hour + tick, None),
            (hour, hour, 23 * hour, None),
        ):
            with self.subTest(weekly=weekly, board=board, until=until):
                data["generated"] = (now - board).isoformat()
                row.update(time=(now + until).isoformat(), weeklyAt=(now - weekly).isoformat())
                self.assertEqual(season.current_football_gaps(data, now), {expected: 1} if expected else {})

    def test_gap_check_counts_rejected_board_times_once_within_window(self):
        now = forward.CUTOFF
        data = self.football_snapshot(now)
        audit = data["audit"]
        audit["starts"] = [dict(id=status, status=status, time=audit["end"])
                           for status in ("Absent", "Board only", "Withheld")]
        later = (now + timedelta(days=7, microseconds=1)).isoformat()
        audit["excludedBoard"] = [dict(id="Withheld", time=audit["end"]),
                                  dict(id="outside", time=later), dict(id="other", time=audit["end"])]
        self.assertEqual(season.current_football_gaps(data, now), {"unmatched schedule IDs": 4})

    def test_gap_check_keeps_missing_frozen_games_and_older_conflicts_visible(self):
        now = forward.CUTOFF
        data = self.football_snapshot(now)
        due = now - timedelta(hours=6)
        old = now - timedelta(days=1)
        tick = timedelta(microseconds=1)
        end = now + timedelta(days=7)
        data["audit"]["starts"] = [dict(id="pending", status="Board only", time=end.isoformat())]
        data["forward"]["audit"] = [
            dict(id=gid, status="Pending", time=start.isoformat(), weeklyAt=None)
            for gid, start in (("pending", end), ("missing", end), ("later", end + tick))
        ] + [
            dict(id=gid, status="Unverified", time=start.isoformat(), weeklyAt=updated, overdue=late)
            for gid, start, updated, late in (
                ("missing-due", due, None, False), ("early", due + tick, None, False),
                ("old-conflict", old, now.isoformat(), False), ("recent", old + tick, now.isoformat(), False),
                ("overdue", old, now.isoformat(), True),
            )
        ]
        data["audit"]["gaps"] = [
            dict(id="recent", time=(old + tick).isoformat(), final=True, archive="No entry"),
            dict(id="old-conflict", time=old.isoformat(), final=True, archive="Invalid score"),
            dict(id="overdue", time=old.isoformat(), final=False, archive="Score recorded"),
        ]
        self.assertEqual(season.current_football_gaps(data, now), {
            "unmatched schedule IDs": 2, "overdue needing weekly only": 1,
            "unverified finals in past 24h": 1, "other unresolved frozen results": 2,
        })

    def test_recorded_conflicts_do_not_age_out_or_double_count_frozen_games(self):
        now = forward.CUTOFF
        data = self.football_snapshot(now)
        old = now - timedelta(days=1)
        tick = timedelta(microseconds=1)
        conflicts = [
            dict(id=str(i), time=start.isoformat(), final=True, archive="Score recorded",
                 reason="Score conflict")
            for i, start in enumerate((old - tick, old, old + tick))
        ]
        data["forward"]["audit"] = [
            dict(row, status="Unverified", weeklyAt=now.isoformat()) for row in conflicts
        ]
        data["audit"]["gaps"] = conflicts + [
            dict(conflicts[0], id="invalid", archive="Invalid score"),
            dict(conflicts[2], id="incomplete", archive="Incomplete score"),
            dict(conflicts[0], id="missing", final=False, reason="Weekly file predates kickoff"),
        ]
        self.assertEqual(season.current_football_gaps(data, now), {
            "conflicting scores": 3, "unverified finals in past 24h": 1,
            "overdue needing weekly only": 1,
        })

    def test_old_score_conflict_keeps_alert_until_reconciled(self):
        now = forward.CUTOFF - timedelta(days=1)
        nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
        start = (now - timedelta(days=2)).isoformat()
        note = dict(time=start, updated=now.isoformat(), archive="Score recorded", overdue=False)
        nfl["notebookChecks"] = {"private": note}
        nfl["weeklyV1"].append(["private", 1, "C", "D", start, "unverified"])
        nfl["evaluation"]["finals"] = 2
        audit = nfl["audit"]
        audit["weeklyCount"] = 2
        week = audit["inventory"]["weeks"][0]
        week.update(games=2, unverified=1)
        audit["gaps"].append(dict(note, id="private", away="C", home="D", week=1,
                                  final=True, reason="Score conflict"))
        with patch("refresh.collect", return_value=None), patch(
            "season.integrate", side_effect=[nfl, cfb, nfl, cfb]
        ), patch("season.datetime") as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            args = ["--check-football", "--fail-on-gaps"]
            with self.assertRaises(SystemExit) as caught:
                refresh.main(args)
            self.assertEqual(caught.exception.code, 3)
            self.assertEqual(log.getvalue().splitlines()[-1], "NFL attention | conflicting scores 1")
            self.assertNotIn("private", log.getvalue())
            audit.update(gaps=[], verified=2)
            week.update(verified=2, unverified=0)
            nfl["weeklyV1"][-1][-1] = [3, 7]
            nfl["outcomes"]["private"] = [start, "C", "D", 3, 7]
            nfl["notebookChecks"].clear()
            with redirect_stdout(StringIO()) as clean:
                refresh.main(args)
            self.assertNotIn("attention", clean.getvalue())

    def test_same_minute_compares_schedule_rows_without_pairing_replacements(self):
        def board(*games, minute="12:30"):
            return dict(meta=dict(generated="2026-12-13 " + minute), slate=dict(games=games))

        start = "2026-12-14T00:00:00Z"
        game = dict(game_id=7, away="A", home="B", kickoff=start, note="private")
        earlier = dict(game, game_id="07", kickoff=None)
        equivalent = dict(game, game_id="7", kickoff="2026-12-13T19:00:00-05:00", note="other")
        old = board(game, earlier, game)
        self.assertIsNone(season.same_minute_changes(
            "cfb", old, board(earlier, game, equivalent, minute="12:30 UTC")
        ))
        self.assertIsNone(season.same_minute_changes("cfb", old, board(minute="12:31")))
        new = board(equivalent, dict(earlier, game_id="7"), minute="12:30 UTC")
        before = deepcopy((old, new))
        diff = season.same_minute_changes("cfb", old, new)
        self.assertEqual(diff, dict(
            previous=[dict(id="07", away="A", home="B", time=None),
                      dict(id="7", away="A", home="B", time="2026-12-14T00:00:00+00:00")],
            current=[dict(id="7", away="A", home="B", time=None)],
        ))
        self.assertEqual((old, new), before)
        self.assertEqual(season.same_minute_changes("cfb", board(game, game, earlier), new), diff)

    def test_same_minute_detects_team_order_time_identity_and_multiplicity(self):
        def board(*games):
            return dict(meta=dict(generated="2026-12-13 10:30"), slate=dict(games=games))

        game = dict(id="ONE", away="A", home="B", kickoff="2026-12-13T11:00:00Z")
        for change in (dict(id="TWO"), dict(away="B", home="A"), dict(kickoff=None),
                       dict(kickoff="2026-12-13T11:00:00.000001Z")):
            with self.subTest(change=change):
                diff = season.same_minute_changes("nfl", board(game), board(dict(game, **change)))
                self.assertEqual((len(diff["previous"]), len(diff["current"])), (1, 1))
        unknown = dict(id=None, away=[], home=" " * 50)
        diff = season.same_minute_changes("nfl", board(), board(unknown, unknown))
        self.assertEqual(diff, dict(previous=[], current=[dict(id=None, away=None, home=None, time=None)] * 2))
        for bad in (dict(game, id="private"), dict(game, kickoff="private")):
            with self.assertRaises(ValueError):
                season.same_minute_changes("nfl", board(bad), board())

    def test_archive_score_changes_use_only_approved_changed_files(self):
        previous, current = "b" * 40, "a" * 40
        old = "docs/archive/2026_w01.json"
        new = "docs/archive/2026_w02.json"
        changed = "docs/cfb/archive/2026_w20.json"
        ignored = ["docs/archive/2025_w01.json", "docs/archive/2026_w01.json.bak",
                   "docs/cfb/archive/2026_w20.json\nprivate", "docs/archive/../data.json"]
        paths = [("D", old), ("A", new), ("M", changed), *(("M", path) for path in ignored)]
        diff = "".join(f"{status}\0{path}\0" for status, path in paths).encode()

        def archive(home):
            gid = "2026_01_A_B"
            game = dict(id=gid, away="A", home="B", game_id=37, backfilled=False,
                        kickoff="2026-12-12T01:00Z", unused="private")
            return json.dumps(dict(season=2026, games={gid: game},
                                   results={gid: dict(away_score=14, home_score=home)})).encode()

        for path in (new, changed):
            (self.folder / path).parent.mkdir(parents=True, exist_ok=True)
            (self.folder / path).write_bytes(archive(21))
        with patch("refresh.git", side_effect=[diff, archive(21), archive(20)]) as git:
            result = refresh.changed_archive_weeks(None, self.folder, previous, current, forward.CUTOFF)
        self.assertEqual(git.call_args_list[0].args[-5:], (previous, current, "--", "docs/archive", "docs/cfb/archive"))
        self.assertIn("--no-renames", git.call_args_list[0].args)
        self.assertEqual(git.call_args_list[1:], [call(None, "show", previous + ":" + p) for p in (old, changed)])
        empty = dict(added=0, lost=0, revised=0, differentMatchup=0)
        self.assertEqual(result["archiveScoreChanges"], dict(
            nfl=[dict(empty, week=1, lost=1), dict(empty, week=2, added=1)],
            cfb=[dict(empty, week=20, revised=1)]))
        self.assertEqual(result["archiveForecastChanges"], dict(nfl=[], cfb=[]))
        with patch("refresh.git", side_effect=[diff, b'{"private":42}']):
            with self.assertRaisesRegex(refresh.SourceFormatError, "^Cannot compare NFL archive week 1$"):
                refresh.changed_archive_weeks(None, self.folder, previous, current, forward.CUTOFF)

    def test_previous_archive_clock_checks_deleted_changed_and_unchanged_files(self):
        old, current = "b" * 40, "a" * 40
        clock = refresh.utc("2026-12-13T20:59:59Z")
        for league, prefix in (("nfl", "docs"), ("cfb", "docs/cfb")):
            path = prefix + "/archive/2026_w00.json"
            target = self.folder / path
            target.parent.mkdir(parents=True)
            gid = "2026_00_A_B"
            game = dict(id=gid, game_id="02", away="A", home="B", backfilled=False,
                        kickoff="2026-12-13T22:00Z", frozen_at="2026-12-13 21:00 UTC",
                        win=dict(raw=0.4, adj=0.3, market=0.5), note="private")
            for reason, results in (("freeze after board commit", {}),
                                    ("score at or before kickoff", {gid: dict(away_score=0, home_score=0)})):
                raw = json.dumps(dict(season=2026, games={gid: game}, results=results)).encode()
                for status in ("D", "M", ""):
                    diff = f"{status}\0{path}\0".encode() if status else b""
                    if status != "D":
                        target.write_bytes(b'{"season":2026,"games":{}}' if status else raw)
                    with self.subTest(league=league, reason=reason, status=status), patch(
                        "refresh.git", side_effect=[diff, raw]
                    ) as git, self.assertRaisesRegex(
                        refresh.SourceFormatError, f"^Previous {league.upper()} archive {reason}$"
                    ):
                        refresh.changed_archive_weeks(None, self.folder, old, current, clock)
                    self.assertEqual(git.call_count, 2 if status else 1)
                    target.unlink(missing_ok=True)
                # A file added since the checkpoint belongs only to the newer clock.
                target.write_bytes(raw)
                with patch("refresh.git", side_effect=[f"A\0{path}\0".encode()]):
                    refresh.changed_archive_weeks(None, self.folder, old, current, clock)
                target.unlink()

    def test_previous_archive_clock_resolves_ambiguity_across_files(self):
        folder = self.folder / "docs/cfb/archive"
        folder.mkdir(parents=True)
        old, current = "b" * 40, "a" * 40
        clock = refresh.utc("2026-12-13T21:00Z")
        path = "docs/cfb/archive/2026_w01.json"
        diff = f"D\0{path}\0".encode()

        def raw(week, event, rebuilt):
            gid = f"2026_{week:02d}_A_B"
            game = dict(id=gid, game_id=event, backfilled=rebuilt, kickoff=clock.isoformat(),
                        away="A", home="B", frozen_at="2026-12-13 21:00")
            return json.dumps(dict(season=2026, games={gid: game},
                                   results={gid: dict(away_score=0, home_score=0)})).encode()

        unchanged = folder / "2026_w02.json"
        (folder / "2025_w01.json").write_bytes(b"invalid")
        (folder / "2026_w02.json.bak").write_bytes(b"invalid")
        for rebuilt in (False, True):
            unchanged.write_bytes(raw(2, "2", rebuilt))
            with patch("refresh.git", side_effect=[diff, raw(1, 2, not rebuilt)]):
                refresh.changed_archive_weeks(None, self.folder, old, current, clock)
        unchanged.write_bytes(raw(2, "02", True))
        with patch("refresh.git", side_effect=[diff, raw(1, 2, False)]), self.assertRaisesRegex(
            refresh.SourceFormatError, "^Previous CFB archive score at or before kickoff$"
        ):
            refresh.changed_archive_weeks(None, self.folder, old, current, clock)
        # A duplicate board key is a source error even if one copy is backfilled.
        unchanged.write_bytes(raw(1, "2", True))
        with patch("refresh.git", side_effect=[diff, raw(1, 2, False)]), self.assertRaisesRegex(
            refresh.SourceFormatError, "^Cannot compare CFB archive week 2$"
        ):
            refresh.changed_archive_weeks(None, self.folder, old, current, clock)

    def test_archive_origin_changes_detect_both_directions_without_scores_or_forecasts(self):
        start = "2026-12-14T01:00Z"
        template = dict(kickoff=start, away="A", home="B", note="private")

        def snapshot(**rows):
            games = {}
            for team, fields in rows.items():
                key = f"2026_00_{team}_B"
                games[key] = dict(template, id=key, **fields)
                games[key].setdefault("game_id", "02" if team == "F" else ord(team))
            return json.dumps(dict(season=2026, games=games)).encode()

        original = dict(backfilled=False)
        rebuilt = dict(backfilled=True)
        before = snapshot(A=rebuilt, C=original, D=rebuilt, E=original, F=rebuilt, G=original,
                          H=dict(rebuilt, away="TBD"), I=original, J=rebuilt)
        after = snapshot(A=dict(original, kickoff="2026-12-13T20:00-05:00"), C=rebuilt,
                         D=dict(original, kickoff="2026-12-14T01:00:00.000001Z"),
                         E=dict(rebuilt, away="B", home="A"), F=dict(original, game_id=2),
                         G=dict(rebuilt, kickoff=None), H=dict(original, away="TBD"),
                         I=original, K=original)
        for league in ("cfb", "nfl"):
            changes = refresh.archive_changes(before, after, league, 2026, forward.CUTOFF)
            self.assertFalse(any(changes["archiveForecastChanges"].values()))
            self.assertFalse(any(changes["archiveScoreChanges"].values()))
            self.assertEqual(changes["archiveOriginChanges"], dict(
                toOriginal=1 if league == "cfb" else 2, toReconstructed=1,
                unmatchedToOriginal=3 if league == "cfb" else 2, unmatchedToReconstructed=2))
            self.assertNotRegex(str(changes), "private|2026_00")
            for left, right in ((before, before), (None, after), (before, None)):
                self.assertNotIn("archiveOriginChanges", refresh.archive_changes(
                    left, right, league, 2026, forward.CUTOFF))
        self.assertNotIn("archiveOriginChanges", refresh.archive_changes(
            snapshot(A={}), snapshot(A=original), "nfl", 2026, forward.CUTOFF))
        with self.assertRaises(refresh.SourceFormatError):
            refresh.archive_changes(snapshot(A=rebuilt), snapshot(A={}), "cfb", 2026, forward.CUTOFF)

    def test_archive_origin_changes_reach_review_without_grading_reconstructed_data(self):
        write, now = self.verified_nfl_fixture()
        folder = self.folder / "fb-value-board"
        path = "docs/archive/2026_w01.json"
        original = (folder / path).read_bytes()
        rebuilt = json.loads(original)
        rebuilt["games"]["2026_01_A_B"]["backfilled"] = True
        for to_original in (False, True):
            old, new = (json.dumps(rebuilt).encode(), original) if to_original else (original, json.dumps(rebuilt).encode())
            write("fb-value-board/" + path, new)
            write("revisions.json", {})
            baseline = season.integrate(self.folder, "nfl", now)
            self.assertEqual(baseline["audit"]["verified"], int(to_original))
            with patch("refresh.git", side_effect=[f"M\0{path}\0".encode(), old]) as git:
                refs = refresh.changed_archive_weeks(None, folder, "a"*40, "b"*40, forward.CUTOFF, now)
            self.assertEqual(git.call_count, 2)
            self.assertNotIn("2026_01", str(refs))
            write("revisions.json", refs)
            review = season.integrate(self.folder, "nfl", now)
            gap_counts = season.current_football_gaps(review, now)
            self.assertEqual(gap_counts["archive weeks with origin changes"], 1)
            scores, = review["audit"].pop("archiveScoreChanges")
            self.assertEqual(scores["added" if to_original else "lost"], 1)
            row, = review["audit"].pop("archiveOriginChanges")
            self.assertEqual(row, dict(week=1, toOriginal=int(to_original), toReconstructed=int(not to_original),
                                       unmatchedToOriginal=0, unmatchedToReconstructed=0))
            self.assertEqual(review, baseline)

    def test_archive_origin_changes_alone_raise_one_alert_per_file(self):
        now = forward.CUTOFF - timedelta(hours=1)
        nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
        row = dict(week=0, toOriginal=1, toReconstructed=1, unmatchedToOriginal=0, unmatchedToReconstructed=2)
        nfl["audit"]["archiveOriginChanges"] = [row]
        with patch("refresh.collect", return_value=None), patch(
            "season.integrate", side_effect=[nfl, cfb]
        ), patch("season.datetime") as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            with self.assertRaises(SystemExit) as caught:
                refresh.main(["--since-board", "b"*40, "--check-football", "--fail-on-gaps"])
            self.assertEqual(caught.exception.code, 3)
            self.assertIn("Archive origin changes | file week 0", log.getvalue())
            self.assertIn("NFL attention | archive weeks with origin changes 1", log.getvalue())
            self.assertNotIn("CFB attention", log.getvalue())
        for bad in ([row, row], [dict(row, week=100)], [dict(row, toOriginal=True)],
                    [dict(row, private=1)], [dict(row, unmatchedToOriginal=-1)], [dict.fromkeys(row, 0)],
                    [{k: v for k, v in row.items() if k != "toOriginal"}], None):
            with self.assertRaises(ValueError):
                list(season.archive_revision_lines(dict(archiveOriginChanges=bad)))

    def test_archive_score_changes_never_hide_offsetting_losses(self):
        games = {f"2026_01_{team}_B": dict(away=team, home="B", kickoff="2026-12-10T12:00Z")
                 for team in "ACD"}
        for key, game in games.items():
            game["id"] = key

        def archive(a, b, c):
            results = {key: dict(away_score=0, home_score=value)
                       for key, value in zip(games, (a, b, c)) if value is not None}
            return json.dumps(dict(season=2026, games=games, results=results))

        before = archive(0, None, 10)
        after = archive(None, 7, 14)
        self.assertEqual(refresh.archive_changes(before, after, "nfl", 2026, forward.CUTOFF)["archiveScoreChanges"],
                         dict(added=1, lost=1, revised=1, differentMatchup=0))
        unchanged = refresh.archive_changes(before, before, "nfl", 2026, forward.CUTOFF)
        self.assertFalse(any(unchanged["archiveScoreChanges"].values()))

    def test_archive_score_changes_distinguish_identity_and_keep_exact_scores(self):
        gid = "2026_01_A_B"
        original = dict(id=gid, game_id="03", kickoff="2026-12-10T12:00Z",
                        away="A", home="B", backfilled=False)

        def raw(score="21", **updates):
            game = dict(original, **updates)
            fields = dict(away_score=14, home_score="SCORE")
            return json.dumps(dict(season=2026, games={gid: game}, results={gid: fields})).replace('"SCORE"', score)

        for league in ("cfb", "nfl"):
            for after, field in (
                (raw("21.0", kickoff="2026-12-10T07:00-05:00"), None),
                (raw("20"), "revised"), (raw("14"), "revised"),
                (raw("0", away="B", home="A"), "differentMatchup"),
                (raw(game_id=3), "differentMatchup" if league == "cfb" else None),
                (raw(kickoff="2026-12-10T12:00:00.000001Z"), "differentMatchup"),
                (raw("20.9999999999999999999"), "lost"), (raw("null"), "lost"),
                (raw("false"), "lost"), (raw(backfilled=True), "lost"), (raw(away="TBD"), "lost"),
            ):
                with self.subTest(league=league, expected=field):
                    counts = refresh.archive_changes(raw(), after, league, 2026, forward.CUTOFF)["archiveScoreChanges"]
                    self.assertEqual({k: n for k, n in counts.items() if n}, {field: 1} if field else {})

    def test_archive_forecast_changes_use_exact_values_and_freeze_minutes(self):
        gid = "2026_01_A_B"
        game = dict(id=gid, game_id="02", backfilled=False, kickoff="2026-12-14T00:00Z",
                    away="A", home="B", frozen_at="2026-12-13 22:00")
        win = dict(raw=0, adj=0.5, market=1)

        def raw(**edits):
            record = dict(game, win=win)
            record.update(edits)
            return json.dumps(dict(season=2026, games={gid: record}))

        original = raw()
        later = "2026-12-13 23:59 UTC"
        for league in ("nfl", "cfb"):
            for current, field in [
                (raw(frozen_at="2026-12-13 22:00 UTC", kickoff="2026-12-13T19:00-05:00"), None),
                (raw(win=dict(win, unused=1), extra="private"), None),
                (raw(win=dict(win, raw=0.5)), "revised"),
                (raw(win=dict(win, market=0)), "revised"),
                (original.replace("0.5", "0.50000000000000000001"), "revised"),
                (raw(frozen_at=later), "retimed"),
                (raw(frozen_at=later, win=dict(win, adj=0.4)), "retimedAndRevised"),
                (raw(away="B", home="A", frozen_at=later), "differentMatchup"),
                (raw(kickoff="2026-12-14T00:00:00.000001Z"), "differentMatchup"),
                (raw(game_id=2), "differentMatchup" if league == "cfb" else None),
                (raw(frozen_at="2026-12-14 00:00"), "lost"),
                (raw(frozen_at="private"), "lost"),
                (raw(backfilled=True), "lost"),
                (raw(win=dict(win, raw=False)), "lost"),
                (raw(win=dict(win, market=None)), "lost"),
                (original.replace("0.5", "1.00000000000000000001"), "lost"),
                (None, "lost"),
            ]:
                with self.subTest(league=league, expected=field):
                    changes = refresh.archive_changes(original, current, league, 2026, forward.CUTOFF)
                    self.assertFalse(any(changes["archiveScoreChanges"].values()))
                    counts = changes["archiveForecastChanges"]
                    self.assertEqual({k: n for k, n in counts.items() if n}, {field: 1} if field else {})

    def test_archive_forecast_changes_distinguish_checkpoint_at_kickoff(self):
        old, current = "a" * 40, "b" * 40
        path = "docs/cfb/archive/2026_w00.json"
        target = self.folder / path
        target.parent.mkdir(parents=True)
        diff = f"M\0{path}\0".encode()
        start = refresh.utc("2026-12-13T23:00Z")
        tick = timedelta(microseconds=1)

        def archive(*records):
            games = {}
            for code, when, value in records:
                gid = f"2026_00_{code}_B"
                games[gid] = dict(id=gid, game_id=ord(code), backfilled=False, kickoff=when.isoformat(),
                                  away=code, home="B", frozen_at="2026-12-13 20:00",
                                  win=dict(raw=0.4, adj=value, market=0.6), note="private")
            return json.dumps(dict(season=2026, games=games)).encode()

        previous = archive(("A", start, 0.2), ("C", start, 0.3))
        target.write_bytes(archive(("C", start, 0.7), ("D", start, 0.3),
                                   ("E", start + tick, 0.4), ("F", start - tick, 0.5)))
        with patch("refresh.git", side_effect=[diff, previous]) as git:
            result = refresh.changed_archive_weeks(None, self.folder, old, current, start)
        self.assertEqual(git.call_count, 2)
        self.assertEqual(result, dict(archiveScoreChanges=dict(nfl=[], cfb=[]),
                                     archiveForecastChanges=dict(nfl=[], cfb=[
                                         dict(week=0, added=1, addedAfterStart=2, lost=1, revised=1,
                                              retimed=0, retimedAndRevised=0, differentMatchup=0)
                                     ])))
        for clock in (None, start.replace(tzinfo=None)):
            with self.assertRaises(refresh.SourceFormatError):
                refresh.archive_changes(previous, None, "cfb", 2026, clock)

    def test_archive_kickoffs_compare_only_shared_original_matchups(self):
        before = refresh.utc("2026-12-13T20:00Z")
        after = before + timedelta(hours=1)
        tick = timedelta(microseconds=1)

        def snapshot(current):
            games = {}
            for n, code in enumerate("ABCDEFGHIJKLM"):
                gid = f"2026_00_{code}_H"
                start = {"A": before + tick, "B": after, "F": before, "G": after + tick}.get(code, after - tick)
                row = dict(id=gid, game_id=n+1, away=code, home="H", backfilled=False,
                           kickoff=start.isoformat(), frozen_at="2026-12-13 19:00",
                           win=dict(raw=0.1, adj=0.25, market=1))
                if code == "C" and current or code == "D" and not current:
                    row["win"]["adj"] = None
                if code == "E":
                    row["frozen_at"] = "2026-12-13 21:00"
                if code == "H" or code == "I" and current:
                    row["backfilled"] = True
                if current:
                    if code == "A":
                        row["frozen_at"] += " UTC"
                    if code == "J":
                        row["away"] = "X"
                    if code == "K":
                        row["kickoff"] = after.isoformat()
                    if code == "L":
                        continue
                if code == "M":
                    row["home"] = "TBD"
                games[gid] = row
            raw = json.dumps(dict(season=2026, games=games))
            if current:
                raw = raw.replace('"raw": 0.1', '"raw": 0.100000000000000001', 2)
                raw = raw.replace('0.100000000000000001', '0.10', 1)
            return raw.encode()

        for league in ("cfb", "nfl"):
            changes = refresh.archive_changes(snapshot(False), snapshot(True), league, 2026, before, current_time=after)
            row = changes["archiveKickoffs"]
            self.assertEqual(row, dict(records=5, unchanged=1, edited=1, earlierOnly=1, laterOnly=1, neither=1))
            audit = dict(archiveKickoffs=[dict(week=0, **row)],
                         archiveForecastChanges=[dict(week=0, **changes["archiveForecastChanges"])])
            lines = list(season.archive_revision_lines(audit))
            self.assertIn("Forecasts across kickoff | file week 0 | records 5 | unchanged 1, edited 1", str(lines))
            self.assertNotRegex(str(lines), "2026_00|0.100000")
            self.assertNotIn("archiveKickoffs", refresh.archive_changes(snapshot(False), snapshot(True), league, 2026, before))
            for bad in (dict(row, edited=0, unchanged=2), dict(row, neither=True), dict(row, records=4),
                        dict(row, laterOnly=-1, neither=3), dict(row, private=4)):
                with self.assertRaises(ValueError):
                    list(season.archive_revision_lines(dict(audit, archiveKickoffs=[dict(week=0, **bad)])))
            with self.assertRaises(ValueError):
                list(season.archive_revision_lines(dict(audit, archiveForecastChanges=[])))

    def test_archive_kickoffs_reconcile_mixed_file_weeks_in_order(self):
        def archive(week, minute):
            gid = f"2026_{week:02}_A_B"
            row = dict(id=gid, game_id=week, away="A", home="B", backfilled=False,
                       kickoff="2026-12-13T20:00Z", frozen_at=f"2026-12-13 19:{minute:02}",
                       win=dict(raw=0.1, adj=0.25, market=1))
            return json.dumps(dict(season=2026, games={gid: row})).encode()

        folder = self.folder / "docs/cfb/archive"
        folder.mkdir(parents=True)
        for week in (1, 2):
            (folder / f"2026_w{week:02}.json").write_bytes(archive(week, 30))
        diff = b"M\0docs/cfb/archive/2026_w02.json\0"
        start = refresh.utc("2026-12-13T20:00Z")
        with patch("refresh.git", side_effect=[diff, archive(2, 15)]) as git:
            refs = refresh.changed_archive_weeks(None, self.folder, "a"*40, "b"*40,
                                                 start - timedelta(minutes=5), start)
        self.assertEqual(git.call_count, 2)
        self.assertEqual(refs["archiveKickoffs"]["nfl"], [])
        audit = {k: v["cfb"] for k, v in refs.items()}
        rows = audit["archiveKickoffs"]
        self.assertEqual([(r["week"], r["unchanged"], r["edited"]) for r in rows], [(1, 1, 0), (2, 0, 1)])
        self.assertEqual(audit["archiveForecastChanges"][0]["retimedCrossed"], 1)
        self.assertEqual(sum("Forecasts across kickoff" in line for line in season.archive_revision_lines(audit)), 2)
        for invalid in (rows[:1], rows * 2, []):
            with self.assertRaises(ValueError):
                list(season.archive_revision_lines(dict(audit, archiveKickoffs=invalid)))

    def test_archive_kickoffs_include_unchanged_files_without_extra_reads_or_alerts(self):
        write, now = self.verified_nfl_fixture()
        path = "fb-value-board/docs/archive/2026_w01.json"
        raw = json.loads((self.folder / path).read_text())
        game = raw["games"]["2026_01_A_B"]
        start = refresh.utc(game["kickoff"])
        before = start - timedelta(minutes=1)
        after = start + timedelta(hours=1)
        raw["results"] = {}
        for complete in (True, False):
            game.update(frozen_at="2026-12-12 11:59", win=dict(raw=0.5, adj=0.4, market=1 if complete else None))
            write(path, raw)
            write("revisions.json", {})
            baseline = season.integrate(self.folder, "nfl", now)
            with patch("refresh.git", return_value=b"") as git:
                refs = refresh.changed_archive_weeks(None, self.folder/"fb-value-board", "a"*40, "b"*40, before, after)
            self.assertEqual(git.call_count, 1)
            self.assertEqual(refs["archiveForecastChanges"]["nfl"], [])
            row, = refs["archiveKickoffs"]["nfl"]
            self.assertEqual(row, dict(week=1, records=1, unchanged=int(complete), neither=int(not complete),
                                       earlierOnly=0, laterOnly=0, edited=0))
            write("revisions.json", refs)
            review = season.integrate(self.folder, "nfl", now)
            self.assertEqual(season.current_football_gaps(review, now), season.current_football_gaps(baseline, now))
            self.assertIn("Forecasts across kickoff", str(season.coverage_lines("nfl", review, now)))
            self.assertEqual(review["audit"].pop("archiveKickoffs"), [row])
            self.assertEqual(review, baseline)

    def test_archive_forecast_changes_group_same_matchup_edits_by_commit_times(self):
        earlier = refresh.utc("2026-12-13T20:00Z")
        later = earlier + timedelta(hours=1)
        tick = timedelta(microseconds=1)
        starts = [earlier - tick, earlier, earlier + tick, later, later + tick, later, earlier]
        path = "docs/archive/2026_w01.json"
        target = self.folder / path
        target.parent.mkdir(parents=True)

        def archive(current):
            games = {}
            for code, when in zip("ABCDEFG", starts):
                gid = f"2026_01_{code}_H"
                freeze = "19:01" if current and code in "BCD" else "19:00"
                value = 0.6 if current and code in "ACEF" else 0.5
                games[gid] = dict(id=gid, away=code, home="H", kickoff=when.isoformat(),
                                  frozen_at="2026-12-13 " + freeze, win=dict(raw=0, adj=value, market=1))
                if current and code == "F":
                    games[gid]["away"] = "X"
            return json.dumps(dict(season=2026, games=games)).encode()

        target.write_bytes(archive(True))
        with patch("refresh.git", side_effect=[f"M\0{path}\0".encode(), archive(False)]):
            changes = refresh.changed_archive_weeks(None, self.folder, "a" * 40, "b" * 40, earlier, later)
        row, = changes["archiveForecastChanges"]["nfl"]
        self.assertEqual((row["revised"], row["retimed"], row["retimedAndRevised"], row["differentMatchup"]),
                         (2, 2, 1, 1))
        self.assertEqual((row["bothBefore"], row["crossedKickoff"], row["bothAtOrAfter"]), (1, 2, 2))
        audit = dict(archiveForecastChanges=[row])
        self.assertIn("both before 1, crossed kickoff 2, both at or after 2",
                      next(season.archive_revision_lines(audit)))
        for bad in (dict(row, bothBefore=2), dict(row, crossedKickoff=False),
                    {k: v for k, v in row.items() if k != "bothAtOrAfter"}):
            with self.assertRaises(ValueError):
                list(season.archive_revision_lines(dict(archiveForecastChanges=[bad])))
        with self.assertRaises(refresh.SourceFormatError):
            refresh.archive_changes(archive(False), archive(True), "nfl", 2026, later, current_time=earlier)

    def test_archive_forecast_edit_timing_reconciles_both_axes_and_legacy_rows(self):
        earlier = refresh.utc("2026-12-13T20:00Z")
        later = earlier + timedelta(hours=1)
        tick = timedelta(microseconds=1)

        def snapshot(current):
            games = {}
            # All change types occur. One pregame freeze advances past the checkpoint.
            starts = [earlier, earlier + tick, later, later + tick, earlier - tick, later, later + tick]
            for code, start in zip("ABCDEFG", starts):
                gid = f"2026_00_{code}_H"
                freeze = "19:00"
                if current and code in "BCDEG":
                    freeze = "20:01" if code == "D" else "19:01"
                value = 0.7 if current and code in "ACEFG" else 0.5
                games[gid] = dict(id=gid, game_id=ord(code), backfilled=False, away=code, home="H",
                                  kickoff=start.isoformat(), frozen_at="2026-12-13 " + freeze,
                                  win=dict(raw=0, adj=value, market=1), private="hidden")
            return json.dumps(dict(season=2026, games=games))

        for league in ("nfl", "cfb"):
            changes = refresh.archive_changes(snapshot(False), snapshot(True), league, 2026,
                                              earlier, current_time=later)
            row = dict(week=0, **changes["archiveForecastChanges"])
            self.assertFalse(any(changes["archiveScoreChanges"].values()))
            self.assertEqual((row["revisedBefore"], row["retimedBefore"], row["bothEditedBefore"]), (0, 1, 1))
            self.assertEqual((row["revisedCrossed"], row["retimedCrossed"], row["bothEditedCrossed"]), (1, 1, 1))
            self.assertEqual((row["revisedAtOrAfter"], row["retimedAtOrAfter"], row["bothEditedAtOrAfter"]),
                             (1, 0, 1))

            def report(record):
                return list(season.archive_revision_lines(dict(archiveForecastChanges=[record])))[0]

            line = report(row)
            self.assertIn("edits (crossed kickoff) · probabilities only 1, freeze only 1, both 1", line)
            self.assertIn("edits (both at or after kickoff) · probabilities only 1, freeze only 0, both 1", line)
            self.assertNotRegex(line, "2026_00|hidden|0[.]7")
            for bad in (dict(row, revisedBefore=False), dict(row, retimedBefore=-1),
                        dict(row, revisedCrossed=0, retimedCrossed=2),
                        dict(row, bothEditedBefore=0, bothEditedCrossed=2),
                        {k: v for k, v in row.items() if k != "revisedBefore"}):
                with self.assertRaises(ValueError):
                    report(bad)
            # Keep both totals unchanged but move every freeze-only edit
            # after kickoff. One new freeze is later than the first commit.
            invalid = dict(row, retimedBefore=0, retimedCrossed=0, retimedAtOrAfter=2,
                           revisedBefore=1, revisedAtOrAfter=0, bothEditedCrossed=2, bothEditedAtOrAfter=0)
            with self.assertRaises(ValueError):
                report(invalid)
            legacy = {k: v for k, v in row.items() if not k.startswith(
                ("revisedBefore", "revisedCrossed", "revisedAtOrAfter", "retimedBefore",
                 "retimedCrossed", "retimedAtOrAfter", "bothEdited"))}
            self.assertNotIn("edits (", report(legacy))
            self.assertIn("crossed kickoff 3", report(legacy))

    def test_archive_forecast_freeze_direction_keeps_probability_edits_separate(self):
        checkpoint = refresh.utc("2026-12-13T20:00:49Z")
        latest = checkpoint + timedelta(hours=1)

        def snapshot(changed):
            games = {}
            for code, minute in zip("ACEGIK", ("19:00", "20:00", "20:01") * 2):
                gid = f"2026_00_{code}_B"
                games[gid] = dict(id=gid, game_id=ord(code), away=code, home="B", backfilled=False,
                                  kickoff="2026-12-13T21:00Z", note="private",
                                  frozen_at="2026-12-13 " + (minute if changed else "19:30"),
                                  win=dict(raw=0.5, adj=0.6, market=0.7))
                if changed and code in "GIK":
                    games[gid]["win"]["market"] = "edit"
            # Only the last three rows change, below binary float precision.
            return json.dumps(dict(season=2026, games=games)).replace('"edit"', '0.70000000000000000001')

        for league in ("cfb", "nfl"):
            changes = refresh.archive_changes(snapshot(False), snapshot(True), league, 2026,
                                              checkpoint, current_time=latest)
            self.assertFalse(any(changes["archiveScoreChanges"].values()))
            row = dict(week=0, **changes["archiveForecastChanges"])
            self.assertEqual((row["retimed"], row["retimedAndRevised"], row["crossedKickoff"]), (3, 3, 6))
            for field in ("freezeEarlier", "freezeLaterThrough", "freezeLaterAfter",
                          "revisedEarlier", "revisedLaterThrough", "revisedLaterAfter"):
                self.assertEqual(row[field], 1)
            data = self.football_snapshot(latest, frozen=False)
            data["audit"]["archiveForecastChanges"] = [row]
            line, = season.archive_revision_lines(data["audit"])
            self.assertIn("freeze only · earlier 1, later through checkpoint 1, later after checkpoint 1", line)
            self.assertIn("freeze and probabilities · earlier 1, later through checkpoint 1, later after checkpoint 1", line)
            self.assertNotIn("2026_00", line)
            self.assertNotIn("private", line)
            self.assertEqual(season.current_football_gaps(data, latest), {"archive weeks needing forecast review": 1})
            for bad in (dict(row, freezeEarlier=True), dict(row, revisedEarlier=-1),
                        dict(row, freezeEarlier=0, revisedEarlier=2),
                        dict(row, bothAtOrAfter=5, crossedKickoff=1),
                        {k: v for k, v in row.items() if k != "freezeLaterThrough"}):
                with self.assertRaises(ValueError):
                    list(season.archive_revision_lines(dict(archiveForecastChanges=[bad])))

    def test_archive_forecast_freeze_direction_at_checkpoint_and_legacy_output(self):
        minute = refresh.utc("2026-12-13T20:00Z")
        gid = "2026_01_A_B"

        def snapshot(freeze):
            game = dict(id=gid, away="A", home="B", kickoff="2026-12-14T00:00Z",
                        frozen_at="2026-12-13 " + freeze, win=dict(raw=0, adj=0.5, market=1))
            return json.dumps(dict(season=2026, games={gid: game}))

        for delta, through in ((-1, 0), (0, 1), (1, 1)):
            previous = minute + timedelta(microseconds=delta)
            changes = refresh.archive_changes(snapshot("19:59"), snapshot("20:00 UTC"), "nfl", 2026,
                                              previous, current_time=minute + timedelta(hours=1))
            row = changes["archiveForecastChanges"]
            self.assertEqual((row["freezeEarlier"], row["freezeLaterThrough"], row["freezeLaterAfter"]),
                             (0, through, 1 - through))
            line, = season.archive_revision_lines(dict(archiveForecastChanges=[dict(week=1, **row)]))
            self.assertNotIn("freeze and probabilities · earlier", line)
        old = refresh.archive_changes(snapshot("19:59"), snapshot("20:00"), "nfl", 2026, minute)
        line, = season.archive_revision_lines(dict(archiveForecastChanges=[dict(week=1, **old["archiveForecastChanges"])]))
        self.assertNotIn("through checkpoint", line)

    def test_archive_forecast_freezes_against_both_kickoffs(self):
        boundary = refresh.utc("2026-12-13T20:00Z")
        later = boundary + timedelta(hours=1)
        tick = timedelta(microseconds=1)

        def archive(start, freeze, **updates):
            gid = "2026_00_A_B"
            game = dict(id=gid, game_id="02", away="A", home="B", backfilled=False,
                        kickoff=start.isoformat(), frozen_at="2026-12-13 " + freeze,
                        win=dict(raw=0.3, adj=0.4, market=0.5), note="private")
            game.update(updates)
            return json.dumps(dict(season=2026, games={gid: game}))

        def compare(a, b, league):
            return refresh.archive_changes(a, b, league, 2026, later, current_time=later)["archiveForecastChanges"]

        for league in ("nfl", "cfb"):
            for short, conflict in [(boundary - tick, 1), (boundary, 1), (boundary + tick, 0)]:
                early = archive(short, "19:00")
                late = archive(later, "20:00")
                for a, b, direction in [(early, late, "Later"), (late, early, "Earlier")]:
                    with self.subTest(league=league, direction=direction, short=short):
                        counts = compare(a, b, league)
                        self.assertEqual(counts["differentMatchup"], 1)
                        self.assertEqual(counts["kickoff" + direction], 1)
                        self.assertEqual(counts["newFreezeAtOrAfterOldStart"], conflict if direction == "Later" else 0)
                        self.assertEqual(counts["oldFreezeAtOrAfterNewStart"], conflict if direction == "Earlier" else 0)
                        self.assertEqual(sum(counts.values()), 2 + conflict)
                        data = self.football_snapshot(later)
                        baseline = deepcopy(data)
                        data["audit"]["archiveForecastChanges"] = [dict(week=0, **counts)]
                        line, = season.archive_revision_lines(data["audit"])
                        self.assertIn("kickoff changes", line)
                        self.assertNotIn("2026_00", line)
                        self.assertNotIn("private", line)
                        self.assertEqual(season.current_football_gaps(data, later),
                                         {"archive weeks needing forecast review": 1})
                        del data["audit"]["archiveForecastChanges"]
                        self.assertEqual(data, baseline)
            for changed in [dict(away="B", home="A"), dict(home="C")]:
                counts = compare(early, archive(later, "20:00", **changed), league)
                self.assertEqual(counts["changedIdentity"], 1)
                self.assertEqual(sum(counts.values()), 2)
            loss = compare(early, archive(later, "20:00", backfilled=True), league)
            self.assertEqual((loss["lost"], loss["differentMatchup"]), (1, 0))
        replaced = compare(early, archive(later, "20:00", game_id=2), "cfb")
        self.assertEqual(replaced["changedIdentity"], 1)
        self.assertEqual(sum(replaced.values()), 2)
        row = dict(week=0, **compare(early, late, "cfb"))
        for bad in [dict(row, changedIdentity=1), dict(row, kickoffLater=0),
                    dict(row, newFreezeAtOrAfterOldStart=2), dict(row, oldFreezeAtOrAfterNewStart=1),
                    dict(row, kickoffEarlier=False), {k: v for k, v in row.items() if k != "changedIdentity"}]:
            with self.assertRaises(ValueError):
                list(season.archive_revision_lines(dict(archiveForecastChanges=[bad])))

    def test_archive_forecast_mixed_moves_keep_score_changes_separate(self):
        def archive(current):
            games, results = {}, {}
            for code, previous, updated in [("A", "20:00", "21:00"), ("B", "21:00", "20:00"),
                                             ("C", "20:00", "21:00"), ("D", "21:00", "21:00")]:
                gid = f"2026_00_{code}_H"
                kickoff = updated if current else previous
                freeze = "19:00" if kickoff == "20:00" else "20:00"
                games[gid] = dict(id=gid, game_id=ord(code), backfilled=False,
                                  away="X" if current and code == "C" else code, home="H",
                                  kickoff="2026-12-13T" + kickoff + "Z", frozen_at="2026-12-13 " + freeze,
                                  win=dict(raw=0.7 if current else 0.6, adj=0.6, market=0.5))
                results[gid] = dict(away_score=14 if current else 7, home_score=3)
            return json.dumps(dict(season=2026, games=games, results=results))

        now = refresh.utc("2026-12-14T06:00Z")
        changes = refresh.archive_changes(archive(False), archive(True), "cfb", 2026,
                                          now - timedelta(hours=1), current_time=now)
        self.assertEqual(changes["archiveScoreChanges"], dict(added=0, lost=0, revised=1, differentMatchup=3))
        forecasts = changes["archiveForecastChanges"]
        self.assertEqual((forecasts["differentMatchup"], forecasts["revised"], forecasts["bothAtOrAfter"]),
                         (3, 1, 1))
        data = self.football_snapshot(now, frozen=False)
        data["audit"].update({name: [dict(week=0, **counts)] for name, counts in changes.items()})
        score, forecast = season.archive_revision_lines(data["audit"])
        self.assertNotIn("kickoff changes", score)
        self.assertIn("changed event ID or teams 1", forecast)
        self.assertIn("earlier 1, previous freeze at or after new kickoff 1", forecast)
        self.assertIn("later 1, new freeze at or after previous kickoff 1", forecast)
        self.assertEqual(season.current_football_gaps(data, now),
                         {"archive weeks needing score review": 1, "archive weeks needing forecast review": 1})

    def test_archive_forecast_additions_and_losses_use_the_recorded_kickoff(self):
        earlier = refresh.utc("2026-12-13T20:00Z")
        later = earlier + timedelta(hours=1)
        tick = timedelta(microseconds=1)

        def archive(when, complete=True):
            gid = "2026_01_A_B"
            game = dict(id=gid, game_id=1, backfilled=False, away="A", home="B",
                        kickoff=when.isoformat(), frozen_at="2026-12-13 19:00",
                        win=dict(raw=0.5, adj=0.5, market=1 if complete else None))
            return json.dumps(dict(season=2026, games={gid: game})).encode()

        for league in ("nfl", "cfb"):
            for start, added, lost in [
                (earlier - tick, "addedAfterStart", "lostAtOrAfter"),
                (earlier, "addedAfterStart", "lostAtOrAfter"),
                (earlier + tick, "addedCrossedKickoff", "lostCrossedKickoff"),
                (later - tick, "addedCrossedKickoff", "lostCrossedKickoff"),
                (later, "addedCrossedKickoff", "lostCrossedKickoff"),
                (later + tick, "addedBefore", "lostBefore"),
            ]:
                for other in (None, archive(later + timedelta(days=1), complete=False)):
                    for before, after, expected in [
                        (other, archive(start), added), (archive(start), other, lost)
                    ]:
                        with self.subTest(league=league, start=start, expected=expected):
                            changes = refresh.archive_changes(before, after, league, 2026, earlier, current_time=later)
                            self.assertFalse(any(changes["archiveScoreChanges"].values()))
                            counts = changes["archiveForecastChanges"]
                            total = "lost" if expected == lost else "added"
                            fields = {expected} if expected == "addedAfterStart" else {expected, total}
                            self.assertEqual({k: v for k, v in counts.items() if v}, dict.fromkeys(fields, 1))
                            data = self.football_snapshot(later, frozen=False)
                            data["audit"]["archiveForecastChanges"] = [dict(week=1, **counts)]
                            line, = season.archive_revision_lines(data["audit"])
                            self.assertIn("additions by commit time", line)
                            self.assertIn("losses by commit time", line)
                            self.assertNotIn("2026_01", line)
                            self.assertEqual(season.current_football_gaps(data, later), {} if expected == "addedBefore"
                                             else {"archive weeks needing forecast review": 1})

    def test_archive_forecast_crossing_alone_needs_review_and_counts_once(self):
        now = forward.CUTOFF - timedelta(days=1)
        nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
        row = dict(week=0, added=1, lost=0, revised=0, differentMatchup=0, retimed=0,
                   retimedAndRevised=0, addedAfterStart=0, bothBefore=0, crossedKickoff=0,
                   bothAtOrAfter=0, addedBefore=0, addedCrossedKickoff=1, lostBefore=0,
                   lostCrossedKickoff=0, lostAtOrAfter=0)
        nfl["audit"]["archiveForecastChanges"] = [row]
        cfb["audit"]["archiveForecastChanges"] = [dict(row, addedBefore=1, addedCrossedKickoff=0)]
        with patch("refresh.collect", return_value=None), patch(
            "season.integrate", side_effect=[nfl, cfb]
        ), patch("season.datetime") as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            with self.assertRaises(SystemExit) as caught:
                refresh.main(["--since-board", "b" * 40, "--check-football", "--fail-on-gaps"])
            self.assertEqual(caught.exception.code, 3)
            self.assertIn("additions by commit time · both before 0, crossed kickoff 1", log.getvalue())
            self.assertIn("NFL attention | archive weeks needing forecast review 1", log.getvalue())
            self.assertNotIn("CFB attention", log.getvalue())
        row.update(lost=3, lostBefore=1, lostCrossedKickoff=1, lostAtOrAfter=1)
        self.assertEqual(season.current_football_gaps(nfl, now), {"archive weeks needing forecast review": 1})
        for bad in (dict(row, addedBefore=1), dict(row, lostBefore=0), dict(row, lostAtOrAfter=True),
                    dict(row, addedCrossedKickoff=-1), {k: v for k, v in row.items() if k != "lostBefore"},
                    {k: v for k, v in row.items() if k not in {"bothBefore", "crossedKickoff", "bothAtOrAfter"}}):
            with self.assertRaises(ValueError):
                list(season.archive_revision_lines(dict(archiveForecastChanges=[bad])))

    def test_archive_forecast_changes_warn_by_file_without_changing_grades(self):
        write, now = self.verified_nfl_fixture()
        baseline = season.integrate(self.folder, "nfl", now)
        added = dict(week=1, added=1, lost=0, revised=0, differentMatchup=0,
                     addedAfterStart=0, retimed=0, retimedAndRevised=0)
        rows = [dict(added, revised=2, retimed=1), dict(added, week=2, addedAfterStart=1)]
        write("revisions.json", dict(archiveForecastChanges=dict(nfl=rows)))
        review = season.integrate(self.folder, "nfl", now)
        self.assertEqual(review["audit"].pop("archiveForecastChanges"), rows)
        self.assertEqual(review, baseline)

        now = forward.CUTOFF - timedelta(days=1)
        nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
        nfl["audit"]["archiveForecastChanges"] = rows
        cfb["audit"]["archiveForecastChanges"] = [added]
        with patch("refresh.collect", return_value=None), patch(
            "season.integrate", side_effect=[nfl, cfb]
        ), patch("season.datetime") as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            with self.assertRaises(SystemExit) as caught:
                refresh.main(["--since-board", "b" * 40, "--check-football", "--fail-on-gaps"])
            self.assertEqual(caught.exception.code, 3)
            self.assertIn("Archive forecast changes | file week 1 | added 1, lost 0, revised 2", log.getvalue())
            self.assertIn("added since checkpoint at or after kickoff 1", log.getvalue())
            self.assertIn("NFL attention | archive weeks needing forecast review 2", log.getvalue())
            self.assertNotIn("CFB attention", log.getvalue())
        for bad in ([added, added], [dict(added, week=100)], [dict(added, retimed=True)],
                    [dict(added, private=1)], [dict(added, lost=-1)], [dict(added, added=0)], None):
            nfl["audit"]["archiveForecastChanges"] = bad
            with self.assertRaises(ValueError):
                season.coverage_lines("nfl", nfl, now)

    def verified_nfl_fixture(self):
        def write(name, value):
            path = self.folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(value if isinstance(value, bytes) else json.dumps(value).encode())

        now = forward.CUTOFF + timedelta(hours=1)
        kickoff, updated = "2026-12-12T12:00Z", "2026-12-12T19:00Z"
        gid = "2026_01_A_B"
        game = dict(id=gid, away="Alpha", home="Beta", awayScore=14, homeScore=21, start=kickoff)
        write("nfl/data/season.json", dict(season=2026, weeks=[dict(week=1, games=1)]))
        write("nfl/data/weeks/1.json", dict(season=2026, week=1, generatedAt=updated,
                                           schedule=dict(week=1, games=[game], byes=[])))
        side = dict(raw=0, adj=0, rush=0, sr=50)
        side["pass"] = 0
        team = {"net": 0, "rk": {"net": 1}, "off": side, "def": side}
        write("nfl/data/epa.json", dict(season=2026, generatedAt=updated, teamCount=2,
                                        teams={"Alpha": team, "Beta": team}, playsUsed=1, throughWeek=1))
        write("fb-value-board/docs/data.json", slate("13:00"))
        write("previous-board/nfl.json", slate("12:00"))
        write("fb-value-board/data/forecast_log/nfl_2026.csv", LOG_HEADER)
        write("fb-value-board/data/forecast_log/known_bad.csv", b"league,at,reason\n")
        record = dict(id=gid, away="A", home="B", week=1, kickoff=kickoff)
        week = dict(season=2026, week=1, games={gid: record},
                    results={gid: dict(away_score=14, home_score=21)})
        write("fb-value-board/docs/archive/2026_w01.json", week)
        return write, now

    def test_pending_forecast_disappears_on_weekly_confirmation(self):
        write, now = self.verified_nfl_fixture()
        path = "nfl/data/weeks/1.json"
        file = "fb-value-board/docs/archive/2026_w01.json"
        week = json.loads((self.folder / path).read_bytes())
        archive = json.loads((self.folder / file).read_bytes())
        gid = "2026_01_A_B"
        kickoff = "2026-12-12T18:00Z"
        archive["games"][gid]["kickoff"] = kickoff
        write(file, archive)
        game = week["schedule"]["games"][0]
        game.update(awayScore=None, homeScore=None, start=kickoff)
        write(path, week)
        review = season.integrate(self.folder, "nfl", now)
        self.assertEqual(review["audit"]["pendingForecasts"], {gid: "Missing freeze"})
        self.assertEqual(review["audit"]["verified"], 0)
        self.assertIn("Ungraded forecast checks · Missing freeze 1", str(season.coverage_lines("nfl", review, now)))
        later = refresh.utc(kickoff) + timedelta(days=1)
        older = season.integrate(self.folder, "nfl", later)
        self.assertEqual(older["audit"]["pendingForecasts"], {gid: "Missing freeze"})
        self.assertEqual(older["evaluation"], review["evaluation"])
        lines = season.coverage_lines("nfl", older, later)
        self.assertIn("  Ungraded forecasts 24h+ | Week 1 | need weekly only | Missing freeze 1", lines)
        self.assertNotIn("Weekly kickoffs in past 24h", str(lines))
        game.update(awayScore=14, homeScore=21)
        write(path, week)
        for clock in (now, later):
            complete = season.integrate(self.folder, "nfl", clock)
            self.assertNotIn("pendingForecasts", complete["audit"])
            self.assertEqual(complete["audit"]["verified"], 1)
            self.assertEqual(complete["evaluation"]["probabilityExclusions"], {"Missing freeze": 1})

    def test_unverified_forecast_keeps_score_checks_separate_and_private(self):
        write, now = self.verified_nfl_fixture()
        path = "fb-value-board/docs/archive/2026_w01.json"
        archive = json.loads((self.folder / path).read_bytes())
        gid = "2026_01_A_B"
        for score, expected in [(None, "Missing or incomplete archive score"), (0, "Score conflict"),
                                (-1, "Invalid score")]:
            archive["results"][gid]["away_score"] = score
            write(path, archive)
            for clock in (now, now + timedelta(days=1)):
                review = season.integrate(self.folder, "nfl", clock)
                audit = review["audit"]
                self.assertEqual(audit["unverifiedForecasts"], {gid: "Missing freeze"})
                self.assertNotIn("pendingForecasts", audit)
                self.assertFalse(audit["verified"] or audit["overdue"] or review["outcomes"])
                lines = str(season.coverage_lines("nfl", review, clock))
                self.assertIn(f"Unverified final forecasts | Week 1 | {expected} | Missing freeze 1", lines)
                self.assertNotIn(gid, lines)
                for bad in ({}, {gid: "private"}, {"other": "Missing freeze"}, None):
                    with patch.dict(audit, unverifiedForecasts=bad), self.assertRaises(ValueError):
                        season.coverage_lines("nfl", review, clock)
        archive["results"][gid]["away_score"] = 14
        write(path, archive)
        confirmed = season.integrate(self.folder, "nfl", now)
        self.assertNotIn("unverifiedForecasts", confirmed["audit"])
        self.assertEqual(confirmed["audit"]["verified"], 1)

    def test_replay_files_reject_same_clock_edits_and_missing_evidence(self):
        write, now = self.verified_nfl_fixture()
        write("fb-value-board/data/forecast_log/known_bad.csv",
              b"league,at,reason\nnfl,2026-12-12 10:00,synthetic\n")
        write("fb-value-board/data/forecast_log/nfl_2026.csv", LOG_HEADER + ENTRY)
        write("nfl/data/injuries.json", dict(injuries=[], generatedAt=now.isoformat()))
        archive = "fb-value-board/docs/archive/2026_w01.json"
        extra = "fb-value-board/docs/archive/2026_w02.json"
        empty = dict(season=2026, week=2, games={}, results={})
        write(extra, empty)
        baseline = season.integrate(self.folder, "nfl", now)
        files = {p.relative_to(self.folder).as_posix(): sha256(p.read_bytes()).hexdigest()
                 for p in self.folder.rglob("*") if p.is_file()}
        write("revisions.json", dict(footballFiles=files))
        self.assertEqual(season.integrate(self.folder, "nfl", now), baseline)
        for name, before, after in [
            ("nfl/data/weeks/1.json", b'"awayScore": 14', b'"awayScore": 15'),
            (archive, b'"away_score": 14', b'"away_score": 15'),
            ("fb-value-board/data/forecast_log/known_bad.csv", b"nfl,", b"cfb,"),
            ("fb-value-board/data/forecast_log/nfl_2026.csv", b",1,2,3,", b",1,7,3,"),
            ("fb-value-board/docs/data.json", b"13:00", b"12:59"),
            ("previous-board/nfl.json", b"12:00", b"11:59"),
            ("nfl/data/season.json", b"{", b"{ "),
            ("nfl/data/epa.json", b"{", b"{ "),
            ("nfl/data/injuries.json", b"{", b"{ "),
            ("nfl/data/injuries.json", None, None),
            (extra, None, None),
        ]:
            with self.subTest(name=name, removed=before is None):
                path = self.folder / name
                original = path.read_bytes()
                if before is None:
                    path.unlink()
                else:
                    self.assertIn(before, original)
                    path.write_bytes(original.replace(before, after))
                try:
                    with self.assertRaisesRegex(refresh.SourceFormatError, "^Football inputs changed after collection$"):
                        season.integrate(self.folder, "nfl", now)
                finally:
                    path.write_bytes(original)
        self.assertEqual(season.integrate(self.folder, "nfl", now), baseline)
        write("fb-value-board/docs/archive/2026_w03.json", dict(empty, week=3))
        with self.assertRaisesRegex(refresh.SourceFormatError, "^Football inputs changed after collection$"):
            season.integrate(self.folder, "nfl", now)

    def test_replay_files_stop_before_rendering_partial_coverage(self):
        write, now = self.verified_nfl_fixture()
        files = {p.relative_to(self.folder).as_posix(): sha256(p.read_bytes()).hexdigest()
                 for p in self.folder.rglob("*") if p.is_file()}
        for invalid in (None, {}, dict(files, **{"../private": "a" * 64}),
                        dict(files, **{"nfl/data/season.json": "invalid"})):
            write("revisions.json", dict(footballFiles=invalid))
            with self.assertRaisesRegex(refresh.SourceFormatError, "^Football inputs changed after collection$"):
                season.integrate(self.folder, "nfl", now)
        write("revisions.json", dict(footballFiles=files))
        (self.folder / "previous-board/nfl.json").unlink()
        coverage = []
        with patch("season.season_page") as page, self.assertRaisesRegex(
            refresh.SourceFormatError, "^Football inputs changed after collection$"
        ):
            season.render_review(self.folder, coverage=coverage)
        page.assert_not_called()
        self.assertEqual(coverage, [])

    def test_replay_commit_bounds_board_generation_even_without_gaps(self):
        write, now = self.verified_nfl_fixture()
        baseline = season.integrate(self.folder, "nfl", now)
        self.assertEqual(baseline["audit"]["verified"], 1)
        self.assertFalse(baseline["audit"]["gaps"])
        for committed in ("2026-12-13T08:00:00-05:00", "2026-12-13T13:00:59Z"):
            write("revisions.json", dict(boardCommittedAt=committed))
            self.assertEqual(season.integrate(self.folder, "nfl", now), baseline)
        write("revisions.json", dict(boardCommittedAt="2026-12-13T12:59:59Z"))
        with self.assertRaisesRegex(refresh.SourceFormatError, "^NFL current board generated after commit$"):
            season.integrate(self.folder, "nfl", now)

    def test_replay_commit_rechecks_log_on_each_local_build(self):
        write, now = self.verified_nfl_fixture()
        path = "fb-value-board/data/forecast_log/nfl_2026.csv"
        write(path, LOG_HEADER + ENTRY)
        legacy = season.integrate(self.folder, "nfl", now)
        write("revisions.json", dict(boardCommittedAt="2026-12-13T14:07:00Z"))
        self.assertEqual(season.integrate(self.folder, "nfl", now), legacy)
        for minute in (b"14:08", b"private"):
            row = ENTRY.replace(b"14:07", minute).replace(b"live", b"backfill")
            write(path, LOG_HEADER + ENTRY + row)
            with self.subTest(minute=minute), self.assertRaises(refresh.SourceFormatError) as error:
                season.integrate(self.folder, "nfl", now)
            self.assertNotRegex(str(error.exception), "private|14:08|2026_09")
        write(path, LOG_HEADER + ENTRY)
        self.assertEqual(season.integrate(self.folder, "nfl", now), legacy)

    def test_schedule_commit_keeps_generation_time_and_leagues_separate(self):
        write, now = self.verified_nfl_fixture()
        baseline = season.integrate(self.folder, "nfl", now)
        path = "nfl/data/weeks/1.json"
        week = json.loads((self.folder / path).read_bytes())
        week["generatedAt"] = "2026-12-12T19:00:00.999999Z"
        write(path, week)
        clocks = dict(cfb="2026-12-12T14:00Z", nfl="2026-12-12T14:00-05:00")
        write("revisions.json", dict(scheduleCommittedAt=clocks, boardCommittedAt=now.isoformat()))
        review = season.integrate(self.folder, "nfl", now)
        self.assertEqual(review["audit"]["scheduleCommittedAt"], "2026-12-12T19:00:00+00:00")
        self.assertEqual(review["audit"]["boardCommittedAt"], now.isoformat())
        self.assertIn("19:00:00.999999", review["audit"]["inventory"]["weeks"][0]["updated"])
        self.assertEqual(review["evaluation"], baseline["evaluation"])
        for invalid in ("private", "2026-12-12T18:59:59Z", (now + timedelta(seconds=1)).isoformat()):
            write("revisions.json", dict(scheduleCommittedAt=dict(clocks, nfl=invalid)))
            with self.assertRaises(ValueError):
                season.integrate(self.folder, "nfl", now)

    def test_replay_schedule_commit_bounds_ratings_and_injury_report(self):
        write, now = self.verified_nfl_fixture()
        clocks = dict(nfl="2026-12-12T19:00Z", cfb=now.isoformat())
        ratings = "nfl/data/epa.json"
        report = "nfl/data/injuries.json"
        inputs = {ratings: json.loads((self.folder / ratings).read_bytes()), report: dict(injuries=[])}
        for path, data in inputs.items():
            write(path, dict(data, generatedAt="2026-12-12T14:00:00.999999-05:00"))
        baseline = season.integrate(self.folder, "nfl", now)
        write("revisions.json", dict(scheduleCommittedAt=clocks))
        review = season.integrate(self.folder, "nfl", now)
        for key in ("reportTime", "ratedAt"):
            self.assertEqual(review[key], "2026-12-12T19:00:00.999999+00:00")
        self.assertEqual(review["evaluation"], baseline["evaluation"])
        for path, label in ((ratings, "ratings"), (report, "injury report")):
            with self.subTest(path=path):
                write(path, dict(inputs[path], generatedAt="2026-12-12T14:00:01-05:00"))
                with self.assertRaisesRegex(refresh.SourceFormatError, f"^NFL {label} generated after commit$"):
                    season.integrate(self.folder, "nfl", now)
                write(path, dict(inputs[path], generatedAt="2026-12-12T19:00Z"))

    def test_changed_archive_gaps_retain_exact_unscored_games_only(self):
        write, now = self.verified_nfl_fixture()
        path = "nfl/data/weeks/1.json"
        weekly = json.loads((self.folder / path).read_bytes())
        root = self.folder / "fb-value-board"
        file = "docs/archive/2026_w01.json"
        gid = "2026_01_A_B"
        archive = json.loads((root / file).read_bytes())
        archive["results"] = {}
        write("fb-value-board/" + file, archive)
        write("fb-value-board/docs/data.json", slate("13:00").replace(b"12-13", b"12-12"))
        due = refresh.utc("2026-12-12T18:00Z")
        tick = timedelta(microseconds=1)

        def compare(prior, before=due-tick, after=due):
            pending = {}
            with patch("refresh.git", side_effect=[f"M\0{file}\0".encode(), json.dumps(prior).encode()]) as git:
                refs = refresh.changed_archive_weeks(None, root, "a"*40, "b"*40, before, after,
                                                     archive_pending=pending)
            self.assertEqual(git.call_count, 2)
            self.assertNotIn(gid, json.dumps(refs))
            write("revisions.json", dict(refs, boardCommittedAt=after.isoformat(),
                                         scheduleCommittedAt={"nfl": now.isoformat()}))
            baseline = season.integrate(self.folder, "nfl", now)
            review = season.integrate(self.folder, "nfl", now, archive_pending=pending.get("nfl"))
            lines = season.coverage_lines("nfl", review, now)
            self.assertNotIn(gid, str(lines))
            self.assertEqual(season.current_football_gaps(review, now), season.current_football_gaps(baseline, now))
            links = review["audit"].pop("changedArchiveGaps", None)
            self.assertEqual(review, baseline)
            return links, str(lines)

        prior = dict(archive, earlier=True)
        links, lines = compare(prior)
        self.assertEqual(links, dict(previous=(due-tick).isoformat(), files={gid: 1}))
        self.assertIn("newly due | need archive only 1, both sources 0", lines)
        weekly["schedule"]["games"][0].update(awayScore=None, homeScore=None)
        write(path, weekly)
        self.assertIn("already due | need archive only 0, both sources 1", compare(prior, due, now)[1])
        self.assertIsNone(compare(prior, due-2*tick, due-tick)[0])
        self.assertIsNone(compare(prior, due, due)[0])
        self.assertIsNone(compare(archive)[0])
        for result in (None, {}, dict(away_score=0), dict(away_score=0, home_score=7)):
            # Absent result containers and partial scores are separate evidence states.
            old = dict(prior, results=None if result is None else {gid: result})
            self.assertEqual(compare(old)[0] is not None, result == {})
        for change in (dict(backfilled=True), dict(kickoff="2026-12-12T12:01Z"), dict(away="C")):
            self.assertIsNone(compare(dict(prior, games={gid: dict(archive["games"][gid], **change)}))[0])
        weekly["schedule"]["games"][0]["start"] = "2026-12-12T12:01Z"
        write(path, weekly)
        self.assertIsNone(compare(prior, due, now)[0])

    def test_changed_archive_gaps_reach_coverage_and_saved_review(self):
        write, _ = self.verified_nfl_fixture()
        now = forward.CUTOFF - timedelta(hours=1)
        gid = "2026_01_A_B"
        path = "fb-value-board/docs/archive/2026_w01.json"
        archive = json.loads((self.folder / path).read_bytes())
        archive["results"] = {}
        write(path, archive)
        write("revisions.json", dict(boardCommittedAt=now.isoformat()))
        kickoff = refresh.utc(archive["games"][gid]["kickoff"])
        matches = {gid: (1, kickoff, "A", "B")}
        pending = (now - timedelta(hours=1), now, matches)
        real = season.integrate

        def collected(folder, pinned, *, archive_pending, **kwargs):
            archive_pending["nfl"] = pending

        def integrate(folder, league, clock, **kwargs):
            if league == "nfl":
                return real(self.folder, league, clock, **kwargs)
            self.assertNotIn("archive_pending", kwargs)
            return self.football_snapshot(clock, frozen=False)

        with patch("refresh.collect", side_effect=collected), patch("season.integrate", side_effect=integrate), patch(
            "season.datetime"
        ) as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            refresh.check_football(False, since_board="a"*40)
            refresh.run_refresh(self.output, False, coverage=True, since_board="a"*40)
        self.assertEqual(log.getvalue().count("No score in both archive revisions"), 2)
        self.assertNotIn(gid, log.getvalue())
        self.assertIn('"changedArchiveGaps":{"previous":', self.output.read_text())
        audit = real(self.folder, "nfl", now, archive_pending=pending)["audit"]
        for bad in (dict(previous=now.isoformat()), dict(files={"missing": 1}), dict(files={gid: True})):
            with patch.dict(audit["changedArchiveGaps"], bad), self.assertRaises(ValueError):
                list(season._changed_archive_gap_lines(audit))
        with patch.dict(audit, sameScoreFiles=dict(files={gid: 1})), self.assertRaises(ValueError):
            list(season._changed_archive_gap_lines(audit))
        for label in ("Ambiguous event identity", "Reconstructed archive", "No entry", "Incomplete score"):
            copy = dict(audit, gaps=[dict(audit["gaps"][0], archive=label)])
            del copy["changedArchiveGaps"]
            weeks = season.ArchiveWeeks()
            weeks.original_files[gid] = 1
            season._changed_archive_gaps(copy, weeks, pending)
            self.assertNotIn("changedArchiveGaps", copy)

    def test_changed_archive_gaps_exclude_prior_duplicates_even_in_unchanged_weeks(self):
        earlier = forward.CUTOFF
        later = earlier + timedelta(hours=1)
        folder = self.folder / "docs/cfb/archive"
        folder.mkdir(parents=True)
        def raw(week, *, backfilled=False, **extra):
            gid = f"2026_{week:02d}_A_B"
            game = dict(id=gid, game_id="17", backfilled=backfilled, away="A", home="B",
                        kickoff="2026-12-12T01:00Z")
            return json.dumps(dict(season=2026, week=week, games={gid: game}, results={}, **extra)).encode()
        (folder / "2026_w00.json").write_bytes(raw(0))
        def compare(previous):
            pending = {}
            with patch("refresh.git", side_effect=[b"M\0docs/cfb/archive/2026_w00.json\0", previous]):
                refresh.changed_archive_weeks(None, self.folder, "a"*40, "b"*40, earlier, later,
                                              archive_pending=pending)
            return pending
        self.assertEqual(compare(raw(0, older=True))["cfb"][2]["17"][0], 0)
        self.assertFalse(compare(raw(1)))
        (folder / "2026_w01.json").write_bytes(raw(1, backfilled=True))
        self.assertFalse(compare(raw(0, older=True)))

    def test_overdue_snapshot_identical_archive_across_check(self):
        write, now = self.verified_nfl_fixture()
        path = "nfl/data/weeks/1.json"
        week = json.loads((self.folder / path).read_bytes())
        week["schedule"]["games"][0].update(awayScore=None, homeScore=None)
        write(path, week)
        root = self.folder / "fb-value-board"
        file = "docs/archive/2026_w01.json"
        raw = json.loads((root / file).read_bytes())
        raw["results"] = {}
        write("fb-value-board/" + file, raw)
        due = refresh.utc("2026-12-12T18:00Z")
        tick = timedelta(microseconds=1)
        write("fb-value-board/docs/data.json", slate("13:00").replace(b"12-13", b"12-12"))

        def compare(before, after, changed=False):
            diff = f"M\0{file}\0".encode() if changed else b""
            with patch("refresh.git", side_effect=[diff, (root / file).read_bytes()]) as git:
                refs = refresh.changed_archive_weeks(None, root, "a"*40, "b"*40, before, after)
            self.assertEqual(git.call_count, 1 + changed)
            write("revisions.json", dict(refs, boardCommittedAt=after.isoformat()))
            return season.integrate(self.folder, "nfl", now)

        review = compare(due - tick, due)
        links = review["audit"]["sameScoreFiles"]
        self.assertEqual(links, dict(previous=(due - tick).isoformat(), files={"2026_01_A_B": 1}))
        lines = season.result_coverage_lines(review, now)
        self.assertIn("Unchanged score file across 6h | archive week 1 | schedule week 1 | overdue 1", str(lines))
        self.assertNotIn("2026_01_A_B", str(lines))
        for bad in (dict(links, previous=due.isoformat()), dict(links, files={"unknown": 1}),
                    dict(links, files={"2026_01_A_B": True}), dict(links, extra="private")):
            review["audit"]["sameScoreFiles"] = bad
            with self.assertRaises(ValueError):
                season.result_coverage_lines(review, now)
        for other in (compare(due, now), compare(due - tick, due - tick), compare(due - tick, due, True)):
            self.assertNotIn("sameScoreFiles", other["audit"])
        for field, value in (("backfilled", True), ("away", "X")):
            row = raw["games"]["2026_01_A_B"]
            row[field] = value
            write("fb-value-board/" + file, raw)
            self.assertNotIn("sameScoreFiles", compare(due - tick, due)["audit"])
            del row[field]

    def test_overdue_snapshot_uses_selected_board_commit_without_changing_alerts(self):
        write, now = self.verified_nfl_fixture()
        path = "nfl/data/weeks/1.json"
        week = json.loads((self.folder / path).read_bytes())
        week["schedule"]["games"][0].update(awayScore=None, homeScore=None)
        week["generatedAt"] = "2026-12-12T17:59:59.999999Z"
        write(path, week)
        baseline = season.integrate(self.folder, "nfl", now)
        write("revisions.json", dict(boardCommittedAt="2026-12-13T08:00:00-05:00"))
        review = season.integrate(self.folder, "nfl", now)
        lines = str(season.coverage_lines("nfl", review, now))
        self.assertIn("board commit 2026-12-13T13:00:00+00:00", lines)
        self.assertIn("board commit only | need weekly only 1, both sources 0", lines)
        self.assertEqual(season.current_football_gaps(review, now), season.current_football_gaps(baseline, now))
        self.assertEqual(review["audit"].pop("boardCommittedAt"), "2026-12-13T13:00:00+00:00")
        self.assertEqual(review, baseline)
        week["schedule"]["games"][0].update(awayScore=14, homeScore=21)
        write(path, week)
        complete = season.integrate(self.folder, "nfl", now)
        self.assertEqual(complete["audit"]["verified"], 1)
        self.assertNotIn("boardCommittedAt", complete["audit"])

    def test_score_rechecks_preserve_verification_and_single_gap_alert(self):
        write, now = self.verified_nfl_fixture()
        path = "nfl/data/weeks/1.json"
        week = json.loads((self.folder / path).read_bytes())
        game = week["schedule"]["games"][0]
        for arrived in (0, 1):
            game.update(awayScore=14 if arrived else None, homeScore=21 if arrived else None)
            write(path, week)
            write("revisions.json", {})
            baseline = season.integrate(self.folder, "nfl", now)
            counts = dict(week=1, crossed=0, repeated=1-arrived, arrived=arrived)
            summary = dict(previous="a" * 10, added=0, newer=1, same=0, conflicts=[], scoreRechecks=[counts])
            if arrived:
                summary["events"] = [dict(week=1, **{k: int(k == "arrived") for k in season.WEEK_CHANGE_FIELDS})]
            write("revisions.json", dict(scheduleComparisons=dict(nfl=summary)))
            review = season.integrate(self.folder, "nfl", now)
            season.check_week_inventory("nfl", review, now)
            lines = season.coverage_lines("nfl", review, now)
            self.assertTrue(any(f"scores added after a 6h+ gap {arrived}" in line for line in lines))
            self.assertEqual(season.current_football_gaps(review, now),
                             {} if arrived else {"overdue needing weekly only": 1})
            self.assertEqual(review["audit"]["verified"], arrived)
            self.assertEqual(review["audit"].pop("scheduleComparison"), summary)
            self.assertEqual(review, baseline)

    def collect_weekly_changes(self, prior, old, current, now, *, earlier=None):
        def source(cache, op, *args):
            if op == "rev-parse":
                return (old if args[0].endswith("^{commit}") else current).encode()
            if op == "ls-tree":
                return b"data/season.json\ndata/weeks/1.json"
            if op == "show":
                if "--format=%ct" in args:
                    commit = earlier if earlier and args[-1] == old else now
                    return str(int(commit.timestamp())).encode()
                ref, name = args[0].split(":")
                if ref == old and name.endswith("1.json"):
                    return json.dumps(prior).encode()
                return (self.folder / "nfl" / name).read_bytes()
            return b""

        arrivals, edits = {}, {}
        target = self.folder / "collected"
        with patch.dict(refresh.SOURCES, {"nfl": current}, clear=True), patch(
            "refresh.git", side_effect=source
        ), redirect_stdout(StringIO()):
            refresh.collect(target, False, since_schedules={"nfl": old}, arrivals=arrivals, score_revisions=edits)
        refs = (target / "revisions.json").read_bytes()
        return refs, arrivals, edits

    def test_identical_weekly_file_preserves_gap_counts_and_grading(self):
        write, now = self.verified_nfl_fixture()
        path = "nfl/data/weeks/1.json"
        week = json.loads((self.folder / path).read_bytes())
        week["schedule"]["games"][0].update(awayScore=None, homeScore=None)
        week["generatedAt"] = "2026-12-12T17:59:59.999999Z"
        write(path, week)
        ratings = "nfl/data/epa.json"
        write(ratings, dict(json.loads((self.folder / ratings).read_bytes()), generatedAt=week["generatedAt"]))
        baseline = season.integrate(self.folder, "nfl", now)
        due = refresh.utc("2026-12-12T18:00Z")
        refs, arrivals, edits = self.collect_weekly_changes(
            week, "a"*40, "b"*40, due, earlier=due - timedelta(seconds=1)
        )
        self.assertNotIn(b"2026_01_A_B", refs)
        write("revisions.json", refs)
        review = season.integrate(self.folder, "nfl", now, score_revisions=edits["nfl"])
        season.reconcile_arrivals(review, arrivals["nfl"], now)
        lines = season.coverage_lines("nfl", review, now)
        self.assertIn("Identical weekly file | Week 1 | newly due | need weekly only 1, both sources 0", str(lines))
        self.assertNotIn("2026_01_A_B", str(lines))
        self.assertEqual(season.current_football_gaps(review, now), season.current_football_gaps(baseline, now))
        self.assertEqual(review["audit"].pop("scheduleCommittedAt"), due.isoformat())
        self.assertEqual(review["audit"].pop("scheduleComparison")["identicalFiles"]["weeks"], [1])
        self.assertEqual(review, baseline)

    def test_score_revisions_reconcile_with_current_archive_without_regrading(self):
        write, _ = self.verified_nfl_fixture()
        now = forward.CUTOFF - timedelta(hours=1)
        prior = json.loads((self.folder / "nfl/data/weeks/1.json").read_text())
        game = prior["schedule"]["games"][0]
        game.update(awayScore=35, homeScore=7)
        prior["generatedAt"] = "2026-12-12T18:00Z"
        refs, arrivals, edits = self.collect_weekly_changes(prior, "a" * 40, "b" * 40, now)
        self.assertEqual(arrivals, {"nfl": {}})
        self.assertNotIn(game["id"].encode(), refs)
        self.assertNotIn(b"scoreRevisions", refs)
        self.assertEqual(edits["nfl"][game["id"]][2]["score"], [14, 21])
        archive = "fb-value-board/docs/archive/2026_w01.json"
        record = json.loads((self.folder / archive).read_text())
        for result, kind in [(dict(away_score=14, home_score=21), "verified"),
                             (dict(away_score=35, home_score=7), "conflict"), (None, "unconfirmed")]:
            record["results"] = {} if result is None else {game["id"]: result}
            write(archive, record)
            write("revisions.json", refs)
            baseline = season.integrate(self.folder, "nfl", now)
            review = season.integrate(self.folder, "nfl", now, score_revisions=edits["nfl"])
            lines = season.coverage_lines("nfl", review, now)
            self.assertIn("Revised weekly scores | earlier week 1, current week 1 | Winner reversed", str(lines))
            self.assertNotRegex(str(lines), "Alpha|2026_01_A_B")
            self.assertEqual(season.current_football_gaps(review, now), season.current_football_gaps(baseline, now))
            summary = review["audit"]["scheduleComparison"]
            counts = dict(previous_week=1, week=1, change="winner_reversed", verified=0, unconfirmed=0, conflict=0)
            counts[kind] = 1
            self.assertEqual(summary.pop("scoreRevisions"), [counts])
            self.assertEqual(review, baseline)
        # Check the same comparison through the CLI and the saved review.
        integrate = season.integrate

        def fixture_review(folder, league, at, **kwargs):
            if league == "nfl":
                return integrate(self.folder, league, at, **kwargs)
            return self.football_snapshot(at, frozen=False)

        def collected(folder, pinned, *, arrivals, score_revisions, **kwargs):
            arrivals["nfl"] = {}
            score_revisions.update(edits)

        with patch("refresh.collect", side_effect=collected), patch("season.integrate", side_effect=fixture_review), patch(
            "season.datetime"
        ) as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            with self.assertRaises(SystemExit) as stop:
                refresh.main(["--check-football", "--fail-on-gaps", "--since-nfl", "a" * 40])
            self.assertEqual(stop.exception.code, 3)
            self.assertIn("Winner reversed | verified 0, archive confirmation needed 1", log.getvalue())
            self.assertIn("weeks needing listing or score review 1", log.getvalue())
            self.assertNotIn(game["id"], log.getvalue())
            refresh.run_refresh(self.output, False, since_schedules={"nfl": "a" * 40})
            self.assertIn('"scoreRevisions":[{"previous_week":1', self.output.read_text())

        origin, label, new = edits["nfl"][game["id"]]
        for bad in ({}, {game["id"]: (0, label, new)}, {game["id"]: (origin, label, dict(new, score=[35, 7]))},
                    {game["id"]: (origin, "became_tie", new)}):
            with self.assertRaises(refresh.SourceFormatError):
                season.integrate(self.folder, "nfl", now, score_revisions=bad)

    def test_score_withdrawals_track_missing_evidence_without_restoring_scores(self):
        write, _ = self.verified_nfl_fixture()
        path = "nfl/data/weeks/1.json"
        file = "fb-value-board/docs/archive/2026_w01.json"
        week = json.loads((self.folder / path).read_bytes())
        archive = json.loads((self.folder / file).read_bytes())
        gid = "2026_01_A_B"
        kickoff = "2026-12-13T07:00Z"
        due = refresh.utc(kickoff) + timedelta(hours=6)
        write("fb-value-board/docs/data.json", slate("12:00"))
        game = week["schedule"]["games"][0]
        game["start"] = kickoff
        week["generatedAt"] = "2026-12-13T10:00Z"
        prior = deepcopy(week)
        game.update(awayScore=None, homeScore=None)
        week["generatedAt"] = "2026-12-13T11:00Z"
        write(path, week)
        refs, arrivals, edits = self.collect_weekly_changes(prior, "a" * 40, "b" * 40, due - timedelta(seconds=1))
        write("revisions.json", refs)
        self.assertEqual(arrivals["nfl"], {})
        self.assertNotIn(gid.encode(), refs)
        self.assertEqual(edits["nfl"][gid][1], "withdrawn")
        self.assertIsNone(edits["nfl"][gid][2]["score"])
        for start, need in [(kickoff, "weekly only"), ("2026-12-13T07:01Z", "both sources")]:
            archive["games"][gid]["kickoff"] = start
            write(file, archive)
            for now, status in [(due - timedelta(microseconds=1), "first six hours"),
                                (due, "overdue"), (due + timedelta(days=1), "overdue")]:
                baseline = season.integrate(self.folder, "nfl", now)
                review = season.integrate(self.folder, "nfl", now, score_revisions=edits["nfl"])
                lines = season.coverage_lines("nfl", review, now)
                self.assertIn(f"Withdrawn weekly scores | earlier week 1, current week 1 | {status} | need {need} 1",
                              str(lines))
                self.assertNotRegex(str(lines), "Alpha|2026_01_A_B")
                self.assertEqual(review["evaluation"]["finals"], 0)
                self.assertNotIn(gid, review["outcomes"])
                self.assertEqual(season.current_football_gaps(review, now), season.current_football_gaps(baseline, now))
                for bad in ({}, {gid: False}, {gid: 0}, {"wrong": 1}):
                    with patch.dict(review["audit"], weeklyWithdrawals=bad), self.assertRaises(ValueError):
                        season.coverage_lines("nfl", review, now)
                self.assertEqual(review["audit"].pop("weeklyWithdrawals"), {gid: 1})
                self.assertEqual(review, baseline)
        for bad in ({}, {gid: (1, "withdrawn", dict(edits["nfl"][gid][2], score=[14, 21]))}):
            with self.assertRaises(refresh.SourceFormatError):
                season.integrate(self.folder, "nfl", now, score_revisions=bad)

    def test_score_revisions_moved_games_ties_and_invalid_partitions(self):
        now = forward.CUTOFF
        old = dict(week=0, time=now - timedelta(days=1), generated=now - timedelta(hours=1),
                   codes=["A", "B"], mapping=("Alpha", "Beta"), resolved=True, score=[0, 7])
        pairs = [([0, 7], [0, 10]), ([0, 7], [7, 0]), ([7, 7], [10, 10]), ([0, 7], [7, 7]), ([7, 7], [0, 7])]
        before = {str(i): dict(old, score=a) for i, (a, b) in enumerate(pairs)}
        after = {str(i): dict(old, week=1, generated=now, score=b) for i, (a, b) in enumerate(pairs)}
        for i, edit in enumerate([dict(codes=["B", "A"]), dict(provider="1"), dict(mapping=("Other", "Beta")),
                                  dict(time=now - timedelta(hours=2))]):
            gid = "excluded" + str(i)
            before[gid] = old
            after[gid] = dict(old, score=[7, 0]) | edit
        before["lost"] = old
        after["lost"] = dict(old, week=1, generated=now, score=None)
        revisions = {}
        changes = weekly_event_changes(before, after, score_revisions=revisions)
        self.assertEqual(len(revisions), 6)
        summary = dict(previous="a" * 10, added=0, newer=2, same=0, conflicts=[], events=changes)
        audit = dict(scheduleComparison=summary, gaps=[], inventory=dict(weeks=[
            dict(week=w, updated=now.isoformat(), verified=5) for w in (0, 1)]))
        season._reconcile_score_revisions(audit, revisions, after, set(revisions) - {"lost"})
        self.assertEqual(audit["weeklyWithdrawals"], {"lost": 0})
        with patch.dict(changes[0], moved=5), self.assertRaises(ValueError):
            season._reconcile_score_revisions(dict(scheduleComparison=dict(summary), gaps=[]),
                                              revisions, after, set(revisions) - {"lost"})
        lines = season.weekly_revision_lines(audit)
        self.assertEqual(sum("earlier week 0, current week 1" in line for line in lines), 5)
        rows = summary["scoreRevisions"]
        self.assertEqual({r["change"] for r in rows}, set(season.REVISION_LABELS))
        invalid = [[], rows[:-1], rows[1:] + rows[1:2]]
        for edit in (dict(change="private"), dict(verified=True), dict(week=3), dict(verified=0, conflict=1)):
            invalid.append([dict(rows[0], **edit), *rows[1:]])
        for bad in invalid:
            with self.assertRaises(ValueError):
                season.weekly_revision_lines(dict(audit, scheduleComparison=dict(summary, scoreRevisions=bad)))
        with patch.dict(changes[0], arrived=1), patch.dict(summary, scoreArrivals=[
            dict(week=1, verified=1, unconfirmed=0, conflict=0, additional=0)
        ]), self.assertRaises(ValueError):
            season.weekly_revision_lines(audit)
        with patch.dict(changes[0], moved=4), self.assertRaises(ValueError):
            season.weekly_revision_lines(audit)

    def test_score_arrivals_reconcile_without_changing_grades(self):
        write, _ = self.verified_nfl_fixture()
        now = forward.CUTOFF - timedelta(hours=1)
        old, current = "a" * 40, "b" * 40
        folder = self.folder / "nfl/data"
        path = folder / "weeks/1.json"
        prior = json.loads(path.read_text())
        game = prior["schedule"]["games"][0]
        game.update(awayScore=None, homeScore=None)
        prior["generatedAt"] = "2026-12-12T18:00Z"
        archive = "fb-value-board/docs/archive/2026_w01.json"
        record = json.loads((self.folder / archive).read_text())

        refs, arrivals, edits = self.collect_weekly_changes(prior, old, current, now)
        self.assertEqual(edits, {"nfl": {}})
        self.assertNotIn(game["id"].encode(), refs)
        self.assertEqual(list(arrivals["nfl"]), [game["id"]])
        # The second league below uses a synthetic one-week snapshot.
        refs = json.loads(refs)
        refs["weekFiles"]["cfb"] = ["1"]
        for result, key, alert in [
            (dict(away_score=14, home_score=21), "verified", None),
            (dict(away_score=14, home_score=22), "conflict", "conflicting scores"),
            (None, "unconfirmed", "other added weekly scores needing archive confirmation"),
        ]:
            record["results"] = {} if result is None else {game["id"]: result}
            write(archive, record)
            write("revisions.json", {})
            baseline = season.integrate(self.folder, "nfl", now)
            write("revisions.json", refs)
            review = season.integrate(self.folder, "nfl", now)
            other = self.football_snapshot(now, frozen=False)
            with patch("season.integrate", side_effect=[review, other]), patch("season.datetime") as clock:
                clock.now.return_value = now
                _, _, lines = season.football_review(self.folder, arrivals=arrivals)
            counts = dict(week=1, verified=0, unconfirmed=0, conflict=0, additional=int(result is None))
            counts[key] = 1
            comparison = review["audit"]["scheduleComparison"]
            self.assertEqual(comparison["scoreArrivals"], [counts])
            expected = [dict(id=game["id"], previous_week=1, previous_updated="2026-12-12T18:00:00+00:00")]
            self.assertEqual(comparison.get("verifiedArrivals"), expected if key == "verified" else None)
            counts.pop("additional")
            self.assertEqual(comparison["scoreArrivalTiming"], [dict(counts, timing="six_hours_or_later")])
            self.assertEqual(season.current_football_gaps(review, now), {alert: 1} if alert else {})
            self.assertIn("Added weekly scores | current week 1", str(lines))
            self.assertNotRegex(str(lines), "Alpha|2026_01_A_B")
            links = review["audit"].pop("weeklyArrivalGaps", None)
            self.assertEqual(links, None if key == "verified" else {game["id"]: "six_hours_or_later"})
            self.assertEqual(review["audit"].pop("scheduleComparison"), comparison)
            self.assertEqual(review["audit"].pop("scheduleCommittedAt"), now.isoformat())
            self.assertEqual(review, baseline)

        # The saved source metadata cannot supply verification or timing outcomes.
        for key in ("scoreArrivals", "scoreArrivalTiming", "scoreRevisions", "verifiedArrivals"):
            forged = deepcopy(refs)
            forged["scheduleComparisons"]["nfl"][key] = []
            write("revisions.json", forged)
            with self.assertRaises(ValueError):
                season.integrate(self.folder, "nfl", now)
        write("revisions.json", refs)

        # Pass the same comparison through both user-facing refresh paths.
        def collected(folder, pinned, *, arrivals, **options):
            self.assertEqual(options["since_schedules"], {"nfl": old})
            arrivals["nfl"] = candidates

        candidates = arrivals["nfl"]
        for save in (False, True):
            review = season.integrate(self.folder, "nfl", now)
            with patch("refresh.collect", side_effect=collected), patch(
                "season.integrate", side_effect=[review, other]
            ), patch("season.datetime") as clock, redirect_stdout(StringIO()) as log:
                clock.now.return_value = now
                if save:
                    refresh.run_refresh(self.output, False, coverage=True, since_schedules={"nfl": old})
                    self.assertIn('"scoreArrivals":[{"week":1', self.output.read_text())
                else:
                    with self.assertRaises(SystemExit) as stop:
                        refresh.main(["--check-football", "--fail-on-gaps", "--since-nfl", old])
                    self.assertEqual(stop.exception.code, 3)
                    self.assertIn("NFL attention | other added weekly scores needing archive confirmation 1",
                                  log.getvalue())
                self.assertIn("archive confirmation needed 1", log.getvalue())
                self.assertNotIn(game["id"], log.getvalue())

    def test_score_arrival_timing_matches_rechecks_across_week_moves(self):
        now = forward.CUTOFF
        tick = timedelta(microseconds=1)
        due = timedelta(hours=6)
        updated = now - timedelta(hours=2)
        start = updated - timedelta(hours=7)
        # Each old week has a distinct clock. All candidates move to Week 0.
        prior = [start-tick, start, start+due-tick, start+due, updated, updated+tick]
        before = {f"synthetic{i}": dict(week=i, codes=["A", "B"], mapping=("a", "b"),
                                      time=start, generated=t, score=None)
                  for i, t in enumerate(prior, 1)}
        after = {k: dict(v, week=0, score=[0, 0], generated=updated) for k, v in before.items()}
        arrivals = {}
        summary = dict(previous="a"*10, added=1, newer=6, same=0, conflicts=[],
                       events=weekly_event_changes(before, after, arrivals=arrivals),
                       scoreRechecks=refresh.weekly_score_rechecks(before, after))
        data = self.football_snapshot(now, frozen=False)
        audit = data["audit"]
        audit["scheduleComparison"] = summary
        audit["inventory"]["weeks"] = [
            dict(week=w, updated=updated.isoformat(), verified=3, unverified=3) for w in range(7)]
        data["weeklyV1"] = []
        for i, gid in enumerate(before, 1):
            final = i in (1, 3, 5)
            data["weeklyV1"].append([gid, 0, "A", "B", start.isoformat(), [0, 0] if final else "unverified"])
            if not final:
                audit["gaps"].append(dict(id=gid, week=0, final=True, archive="Score recorded" if i == 4 else "No score",
                                          reason="Score conflict" if i == 4 else "Archive score missing"))
        season.reconcile_arrivals(data, arrivals, now)
        self.assertEqual(summary["verifiedArrivals"], [
            dict(id=f"synthetic{i}", previous_week=i, previous_updated=prior[i-1].isoformat())
            for i in (1, 3, 5)
        ])
        first, *others = summary["verifiedArrivals"]
        for bad in ([], others, [others[0], *others], *(
            [dict(first, **change), *others] for change in (
                dict(id="synthetic2"), dict(previous_week=True), dict(previous_week=0),
                dict(previous_updated="bad"), dict(score=[0, 0])
            )
        )):
            with patch.dict(summary, verifiedArrivals=bad), self.assertRaises(ValueError):
                season.weekly_revision_lines(audit)
        links = audit["weeklyArrivalGaps"]
        self.assertEqual(links, {"synthetic2": "at_kickoff", "synthetic4": "six_hours_or_later",
                                 "synthetic6": "current_not_newer"})
        for bad in (None, {}, dict(links, synthetic1="before_kickoff"), dict(links, synthetic6="private"),
                    dict(links, synthetic2="six_hours_or_later", synthetic4="at_kickoff"),
                    dict(links, synthetic4=True), dict(links, unknown="current_not_newer")):
            with self.assertRaises(ValueError):
                season.weekly_revision_lines(dict(audit, weeklyArrivalGaps=bad))
        for invalid in (dict(final=False), dict(week=1), dict(id="synthetic4"), dict(reason="Score conflict")):
            with patch.dict(audit["gaps"][0], invalid), self.assertRaises(ValueError):
                season._check_weekly_arrival_gaps(audit)
        rows = summary["scoreArrivalTiming"]
        self.assertEqual(rows, [
            dict(week=0, timing=t, verified=v, unconfirmed=u, conflict=c)
            for t, v, u, c in [
                ("before_kickoff", 1, 0, 0), ("at_kickoff", 0, 1, 0), ("first_six_hours", 1, 0, 0),
                ("six_hours_or_later", 0, 0, 1), ("current_not_newer", 1, 1, 0)
            ]])
        lines = str(season.weekly_revision_lines(audit))
        self.assertIn("earlier file 6h+ after kickoff", lines)
        self.assertNotIn("synthetic", lines)
        self.assertEqual(summary["scoreRechecks"][0]["arrived"], 1)
        for bad in ([], rows[1:], rows+rows[:1], [dict(rows[0], verified=True), *rows[1:]],
                    [dict(rows[0], timing="secret"), *rows[1:]], [dict(rows[0], extra=0), *rows[1:]],
                    [dict(rows[0], verified=0, conflict=1), *rows[1:]]):
            with self.assertRaises(ValueError):
                season.weekly_revision_lines(dict(audit, scheduleComparison=dict(summary, scoreArrivalTiming=bad)))
        summary["scoreRechecks"][0]["arrived"] = 2
        with self.assertRaises(ValueError):
            season.weekly_revision_lines(audit)
        del summary["scoreRechecks"]
        with self.assertRaises(ValueError):
            season.weekly_revision_lines(audit)
        del summary["scoreArrivalTiming"]
        with self.assertRaises(ValueError):
            season.weekly_revision_lines(audit)
        del audit["weeklyArrivalGaps"]
        del summary["verifiedArrivals"]
        self.assertNotIn("earlier file", str(season.weekly_revision_lines(audit)))

    def test_score_arrivals_week_moves_alert_boundaries_and_invalid_evidence(self):
        now = forward.CUTOFF
        tick = timedelta(microseconds=1)
        start = now - timedelta(days=1)
        before = dict(week=1, codes=["A", "B"], mapping=("alpha", "beta"),
                      generated=start-tick, time=start, score=None)
        after = dict(before, generated=now-tick, week=0, score=[0, 0])
        arrivals = {}
        events = weekly_event_changes({"1": before}, {"1": after}, arrivals=arrivals)
        self.assertEqual((events[0]["week"], events[0]["arrived"], events[0]["moved"]), (1, 1, 1))
        row = dict(week=0, verified=0, unconfirmed=1, conflict=0, additional=1)
        for clock, frozen, label in [
            (now, False, "other added weekly scores needing archive confirmation"),
            (now-tick, False, "unverified finals in past 24h"),
            (now, True, "other unresolved frozen results"),
        ]:
            data = self.football_snapshot(clock, frozen=frozen)
            if frozen:
                data["forward"]["audit"] = [dict(id="1", status="Unverified", time=start.isoformat())]
            data["weeklyV1"] = [["1", 0, "A", "B", start.isoformat(), "unverified"]]
            audit = data["audit"]
            audit["gaps"] = [dict(id="1", week=0, final=True, archive="Invalid score", time=start.isoformat())]
            audit["inventory"]["weeks"].append(dict(week=0, verified=0, unverified=1,
                                                    updated=after["generated"].isoformat()))
            summary = dict(previous="a"*10, added=1, newer=1, same=0, conflicts=[], events=events)
            audit["scheduleComparison"] = summary
            season.reconcile_arrivals(data, arrivals, clock)
            self.assertEqual(summary["scoreArrivals"], [dict(row, additional=int(not frozen and clock == now))])
            self.assertIn("current week 0", season.weekly_revision_lines(audit)[-1])
            self.assertEqual(season.current_football_gaps(data, clock), {label: 1})
        for bad in ([], [row, row], [dict(row, week=1)], [dict(row, additional=2)], [dict(row, verified=True)],
                    [dict(row, conflict=1)], [dict(row, private=0)], [dict(row, unconfirmed=2)]):
            summary["scoreArrivals"] = bad
            with self.assertRaises(ValueError):
                season.weekly_revision_lines(audit)
        for changes in [dict(time=start+tick), dict(codes=["B", "A"]), dict(generated=now)]:
            event = dict(after, **changes)
            with self.assertRaises(ValueError):
                arrival = (1, 0, event["codes"], event["time"], event["generated"], before["generated"])
                season.reconcile_arrivals(data, {"1": arrival}, now)

    def test_scored_kickoff_conflict_summary_rejects_untrusted_timing(self):
        write, _ = self.verified_nfl_fixture()
        now = forward.CUTOFF - timedelta(minutes=1)
        path = "fb-value-board/docs/archive/2026_w01.json"
        archive = json.loads((self.folder / path).read_bytes())
        record, = archive["games"].values()
        record.update(kickoff="2026-12-12T11:55Z", frozen_at="2026-12-12 11:56 UTC")
        write(path, archive)
        review = season.integrate(self.folder, "nfl", now)
        gap, = review["audit"]["gaps"]
        label = "At or after archive kickoff only"
        self.assertEqual(gap["archiveFreezeTiming"], label)
        lines = season.coverage_lines("nfl", review, now)
        self.assertIn("Archive freeze | " + label + " (1)", str(lines))
        self.assertNotIn("11:56", str([gap, lines]))
        for invalid in ("private", "At or after weekly kickoff only", True, None):
            gap["archiveFreezeTiming"] = invalid
            with self.assertRaises(ValueError):
                season.coverage_lines("nfl", review, now)
        gap["archiveFreezeTiming"] = label
        gap["archiveMatchup"]["away"] = "X"
        with self.assertRaises(ValueError):
            season.coverage_lines("nfl", review, now)

    def test_scored_archive_mismatch_stays_actionable_without_an_earlier_board(self):
        write, _ = self.verified_nfl_fixture()
        # Exercise a full two-league check before the frozen cohort applies.
        now = forward.CUTOFF - timedelta(minutes=1)
        shutil.rmtree(self.folder / "previous-board")
        path = "fb-value-board/docs/archive/2026_w01.json"
        archive = json.loads((self.folder / path).read_bytes())
        gid, = archive["games"]
        record = archive["games"][gid]
        kickoff = refresh.utc(record["kickoff"])
        record["kickoff"] = (kickoff - timedelta(minutes=10)).isoformat()
        write(path, archive)
        review = season.integrate(self.folder, "nfl", now)
        gap, = review["audit"]["gaps"]
        self.assertIs(gap["archiveMatchupScored"], True)
        self.assertEqual(gap["archive"], "Different kickoff or teams")
        self.assertFalse(review["outcomes"])
        self.assertEqual(review["audit"]["verified"], 0)
        lines = season.coverage_lines("nfl", review, now)
        self.assertIn("Archive scores on different matchups | Week 1 | unverified finals 1, overdue 0", str(lines))
        self.assertNotIn(gid, str(lines))
        warning = {"older finals with archive matchup conflicts": 1}
        day = kickoff + timedelta(days=1)
        self.assertEqual(season.current_football_gaps(review, day-timedelta(microseconds=1)),
                         {"unverified finals in past 24h": 1})
        self.assertEqual(season.current_football_gaps(review, day), warning)
        self.assertEqual(season.current_football_gaps(review, now), warning)

        other = self.football_snapshot(now, frozen=False)
        with patch("refresh.collect", return_value=None), patch(
            "season.integrate", side_effect=[review, other]
        ), patch("season.datetime") as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            with self.assertRaises(SystemExit) as stop:
                refresh.main(["--check-football", "--fail-on-gaps"])
            self.assertEqual(stop.exception.code, 3)
            self.assertIn("NFL attention | older finals with archive matchup conflicts 1", log.getvalue())
            self.assertNotIn(gid, log.getvalue())

        # A new weekly score still needs confirmation. Report this ID only once.
        summary = dict(previous="b"*10, added=0, newer=1, same=0, conflicts=[],
                       events=[dict(week=1, **{k: int(k == "arrived") for k in season.WEEK_CHANGE_FIELDS})])
        review["audit"]["scheduleComparison"] = summary
        season.reconcile_arrivals(review, {gid: (1, 1, ["A", "B"], kickoff, refresh.utc(gap["updated"]), kickoff)}, now)
        self.assertEqual(summary["scoreArrivals"][0]["additional"], 0)
        self.assertEqual(summary["scoreArrivals"][0]["unconfirmed"], 1)
        season.coverage_lines("nfl", review, now)
        self.assertEqual(season.current_football_gaps(review, now), warning)
        review["forward"] = dict(audit=[dict(id=gid, status="Unverified", time=gap["time"])])
        self.assertEqual(season.current_football_gaps(review, now), {"other unresolved frozen results": 1})

        for updates in (dict(backfilled=True), dict(away="TBD"), dict(kickoff=now.isoformat())):
            write(path, dict(archive, games={gid: dict(record, **updates)}))
            other = season.integrate(self.folder, "nfl", now)
            self.assertNotIn("archiveMatchupScored", other["audit"]["gaps"][0])
            self.assertFalse(season.current_football_gaps(other, now))
        write(path, dict(archive, results={}))
        missing = season.integrate(self.folder, "nfl", now)
        self.assertNotIn("archiveMatchupScored", missing["audit"]["gaps"][0])
        self.assertFalse(season.current_football_gaps(missing, now))

        record["kickoff"] = kickoff.isoformat()
        write(path, archive)
        restored = season.integrate(self.folder, "nfl", now)
        self.assertEqual(restored["audit"]["verified"], 1)
        self.assertFalse(restored["audit"]["gaps"])
        self.assertFalse(season.current_football_gaps(restored, now))

    def test_archive_start_conflict_on_matching_board_and_weekly_kickoff(self):
        write, now = self.verified_nfl_fixture()
        shutil.rmtree(self.folder / "previous-board")
        path = "nfl/data/weeks/1.json"
        week = json.loads((self.folder / path).read_bytes())
        game = week["schedule"]["games"][0]
        gid = game["id"]
        start = now + timedelta(hours=1)
        game.update(start=start.isoformat(), awayScore=None, homeScore=None)
        week["generatedAt"] = now.isoformat()
        write(path, week)
        board = json.loads(slate("13:00"))
        board["slate"]["games"] = [dict(id=gid, away="A", home="B", away_name="Alpha",
                                        home_name="Beta", kickoff=game["start"])]
        write("fb-value-board/docs/data.json", board)
        row = dict(id=gid, week=1, archiveWeek=1, time=game["start"],
                   archiveTime="2026-12-12T12:00:00+00:00", codesDiffer=False)
        due = start + timedelta(hours=6)
        for clock in (now, start, due - timedelta(microseconds=1)):
            data = season.integrate(self.folder, "nfl", clock)
            audit = data["audit"]
            if clock == now:
                self.assertEqual(audit["starts"][0]["status"], "Shown")
            self.assertEqual(audit["archiveStartConflicts"], [row])
            self.assertNotIn("archiveScheduleGaps", audit)
            self.assertFalse(audit["gaps"])
            self.assertFalse(data["outcomes"])
            self.assertEqual(data["evaluation"]["finals"], 0)
            self.assertEqual(season.current_football_gaps(data, clock),
                             {"archive scores conflicting with weekly starts": 1})
            lines = season.coverage_lines("nfl", data, clock)
            self.assertIn(f"Archive score identity conflicts | upcoming {int(clock < start)}, "
                          f"within six hours {int(clock >= start)} | kickoff only 1, team codes/order 0", str(lines))
            self.assertNotIn(gid, str(lines))
        for bad in ([row, row], [dict(row, week=True)], [dict(row, score=1)],
                    [dict(row, codesDiffer=0)], [dict(row, archiveTime=row["time"])],
                    [dict(row, archiveTime=clock.isoformat())], [dict(row, time=clock.isoformat())]):
            audit["archiveStartConflicts"] = bad
            with self.assertRaises(ValueError):
                season.coverage_lines("nfl", data, clock)
        data = season.integrate(self.folder, "nfl", due)
        self.assertNotIn("archiveStartConflicts", data["audit"])
        self.assertEqual(data["audit"]["gaps"][0]["archive"], "Different kickoff or teams")
        self.assertIs(data["audit"]["gaps"][0]["archiveMatchupScored"], True)
        self.assertIn("Archive scores on different matchups | Week 1 | unverified finals 0, overdue 1",
                      str(season.coverage_lines("nfl", data, due)))
        self.assertEqual(season.current_football_gaps(data, due), {"overdue needing both sources": 1})
        data = season.integrate(self.folder, "nfl", now)
        data["audit"]["starts"][0]["status"] = "Absent"
        self.assertEqual(season.current_football_gaps(data, now), {"unmatched schedule IDs": 1})

    def test_archive_start_conflict_requires_an_original_score_on_a_different_matchup(self):
        write, now = self.verified_nfl_fixture()
        path = "nfl/data/weeks/1.json"
        week = json.loads((self.folder / path).read_bytes())
        start = (now - timedelta(hours=1)).isoformat()
        game = week["schedule"]["games"][0]
        game.update(start=start, awayScore=None, homeScore=None)
        write(path, week)
        archive = "fb-value-board/docs/archive/2026_w01.json"
        record = json.loads((self.folder / archive).read_bytes())
        entry = record["games"][game["id"]]
        entry["kickoff"] = start
        for updates, expected in (({}, False), (dict(away="B", home="A"), True),
                                  (dict(away="TBD"), False), (dict(away="C", backfilled=True), False)):
            write(archive, dict(record, games={game["id"]: dict(entry, **updates)}))
            data = season.integrate(self.folder, "nfl", now)
            self.assertEqual("archiveStartConflicts" in data["audit"], expected)
            if expected:
                self.assertTrue(data["audit"]["archiveStartConflicts"][0]["codesDiffer"])
            season.coverage_lines("nfl", data, now)
        entry.update(away="B", home="A")
        write(archive, record)
        game.update(awayScore=14, homeScore=21)
        week["generatedAt"] = now.isoformat()
        write(path, week)
        data = season.integrate(self.folder, "nfl", now)
        self.assertNotIn("archiveStartConflicts", data["audit"])
        self.assertEqual(data["audit"]["gaps"][0]["archive"], "Different kickoff or teams")
        self.assertFalse(data["outcomes"])
        game.update(awayScore=None, homeScore=None)
        write(path, week)
        entry["away"] = "C"
        write(archive, dict(record, results={}))
        self.assertNotIn("archiveStartConflicts", season.integrate(self.folder, "nfl", now)["audit"])

    def test_archive_schedule_gaps_survive_a_new_checkpoint_without_altering_grades(self):
        write, now = self.verified_nfl_fixture()
        path = "fb-value-board/docs/archive/2026_w02.json"
        start = now - timedelta(days=4)
        key = "2026_02_X_Y"
        game = dict(id=key, away="X", home="Y", week=2, kickoff=start.isoformat())
        score = dict(away_score=13, home_score=17)
        record = dict(season=2026, week=2, games={key: game}, results={key: score})
        write(path, record)
        row = dict(id=key, time=start.isoformat(), week=None, archiveWeek=2)
        for comparison in (True, False):
            if not comparison:
                shutil.rmtree(self.folder / "previous-board")
            review = season.integrate(self.folder, "nfl", now)
            self.assertEqual(review["audit"]["archiveScheduleGaps"], [row])
            lines = season.coverage_lines("nfl", review, now)
            self.assertIn("Archive scores without weekly starts | missing listings 1, untimed 0, check due 1", str(lines))
            self.assertNotIn(key, str(lines))
            self.assertEqual(season.current_football_gaps(review, now),
                             {"archive scores missing weekly listings": 1})
            self.assertEqual(review["audit"]["verified"], 1)
            self.assertEqual(review["evaluation"]["finals"], 1)
            self.assertNotIn(key, review["outcomes"])
            self.assertFalse(review["audit"]["gaps"])
        write(path, dict(record, week=3))
        uncertain = season.integrate(self.folder, "nfl", now)
        self.assertEqual(uncertain["audit"]["archiveScheduleGaps"], [dict(row, archiveWeek=None)])
        for replacement in (dict(record, results={}), dict(record, results={key: dict(away_score=13)}),
                            dict(record, games={key: dict(game, backfilled=True)}),
                            dict(record, games={key: dict(game, away="TBD")}),
                            dict(record, games={key: dict(game, kickoff=None)})):
            write(path, replacement)
            self.assertNotIn("archiveScheduleGaps", season.integrate(self.folder, "nfl", now)["audit"])

    def test_archive_schedule_gap_deadlines_validation_and_alert_priority(self):
        now = forward.CUTOFF
        tick = timedelta(microseconds=1)
        start = now - timedelta(hours=6)
        first = dict(id="02", week=0, archiveWeek=2, time=start.isoformat())
        second = dict(id="2", week=None, archiveWeek=None, time=(start+tick).isoformat())
        data = self.football_snapshot(now, frozen=False)
        data["weeklyV1"] = [["02", 0, "A", "B", None, None]]
        audit = data["audit"]
        audit["archiveScheduleGaps"] = [first, second]
        lines = season.archive_schedule_lines("cfb", data, now)
        self.assertIn("missing listings 1, untimed 1, check due 1", lines[0])
        self.assertIn("Archive file week 2 | missing listings 0, untimed 1, check due 1", lines[1])
        self.assertIn("Archive file week uncertain | missing listings 1, untimed 0, check due 0", lines[2])
        self.assertIn((now+tick).isoformat(), lines[-1])
        self.assertEqual(season.current_football_gaps(data, now),
                         {"archive scores missing weekly kickoff times": 1})
        data["forward"] = dict(audit=[dict(id="02", time=start.isoformat(), status="Unverified")])
        self.assertEqual(season.current_football_gaps(data, now), {"other unresolved frozen results": 1})
        data["forward"] = None
        audit["recentBoardUntimed"] = [dict(id="02", times=[start.isoformat()], week=0)]
        self.assertEqual(season.current_football_gaps(data, now),
                         {"recent board IDs without weekly kickoff times": 1})
        audit["missingPreviousStarts"] = [dict(id="2", times=[start.isoformat()])]
        self.assertEqual(season.current_football_gaps(data, now+tick),
                         {"recent board IDs without weekly kickoff times": 1,
                          "previous board IDs absent from both schedules": 1})
        for bad in ([first, first], [second, first], [dict(first, score=1)], [dict(first, week=None)],
                    [dict(first, week=False)], [dict(second, week=0)], [dict(second, archiveWeek=100)],
                    [dict(second, id="bad")], [dict(second, time=now.isoformat())]):
            audit["archiveScheduleGaps"] = bad
            with self.assertRaises(ValueError):
                season.archive_schedule_lines("cfb", data, now)

    def test_recent_board_untimed_week_cannot_verify_an_archive_score(self):
        write, now = self.verified_nfl_fixture()
        path = "nfl/data/weeks/1.json"
        week = json.loads((self.folder / path).read_bytes())
        game = week["schedule"]["games"][0]
        start = (now - timedelta(hours=6)).isoformat()
        archive = "fb-value-board/docs/archive/2026_w01.json"
        original = json.loads((self.folder / archive).read_bytes())
        original["games"][game["id"]]["kickoff"] = start
        write(archive, original)
        game.update(start=start, gametime="TBD", awayScore=None, homeScore=None)
        write(path, week)
        baseline = season.integrate(self.folder, "nfl", now)
        current = json.loads(slate("13:00"))
        current["slate"]["games"] = [dict(id=game["id"], kickoff=start, extra="omit")]
        write("fb-value-board/docs/data.json", current)
        review = season.integrate(self.folder, "nfl", now)
        season.check_week_inventory("nfl", review, now)
        season.coverage_lines("nfl", review, now)
        self.assertEqual(season.current_football_gaps(review, now),
                         {"recent board IDs without weekly kickoff times": 1})
        self.assertEqual(review["audit"].pop("recentBoardUntimed"), [
            dict(id=game["id"], times=[start], week=1)
        ])
        self.assertFalse(review["outcomes"] or review["audit"]["gaps"] or review["audit"]["verified"])
        self.assertEqual(review, baseline)

    def test_lost_kickoffs_in_private_review_leave_current_results_intact(self):
        write, now = self.verified_nfl_fixture()
        current = json.loads(slate("13:00"))
        current["slate"]["games"] = [dict(id="2026_02_C_D", kickoff=None)]
        write("fb-value-board/docs/data.json", current)
        baseline = season.integrate(self.folder, "nfl", now)
        earlier = json.loads(slate("12:00"))
        start = (now + timedelta(hours=3)).isoformat()
        earlier["slate"]["games"] = [dict(id="2026_02_C_D", kickoff=start, note="private")]
        write("previous-board/nfl.json", earlier)
        review = season.integrate(self.folder, "nfl", now)
        self.assertTrue(any("now without kickoff times" in line for line in season.coverage_lines("nfl", review, now)))
        self.assertEqual(review["audit"].pop("untimedPreviousStarts"), [
            dict(id="2026_02_C_D", times=[start], board=True, week=None)
        ])
        self.assertEqual(review, baseline)

    def test_added_archive_scores_follow_current_weekly_evidence_only(self):
        write, now = self.verified_nfl_fixture()
        folder = self.folder / "fb-value-board"
        name = "docs/archive/2026_w01.json"
        before = json.loads((folder / name).read_text())
        before["results"] = {}
        additions = {}
        with patch("refresh.git", side_effect=[b"M\0" + name.encode() + b"\0", json.dumps(before).encode()]):
            refs = refresh.changed_archive_weeks(None, folder, "a"*40, "b"*40, forward.CUTOFF,
                                                 now, archive_additions=additions)
        self.assertNotIn("2026_01_A_B", json.dumps(refs))
        self.assertEqual(additions["nfl"][1], [("2026_01_A_B", refresh.utc("2026-12-12T12:00Z"), "A", "B")])
        write("revisions.json", refs)
        path = "nfl/data/weeks/1.json"
        week = json.loads((self.folder / path).read_text())
        for away, home, key, alert in [
            (14, 21, "verified", None), (21, 14, "conflict", "conflicting scores"),
            (None, None, "overdue", "overdue needing weekly only"),
        ]:
            week["schedule"]["games"][0].update(awayScore=away, homeScore=home)
            write(path, week)
            baseline = season.integrate(self.folder, "nfl", now)
            review = season.integrate(self.folder, "nfl", now, archive_additions=additions["nfl"])
            lines = season.coverage_lines("nfl", review, now)
            self.assertIn("Added archive scores | file week 1", str(lines))
            self.assertNotRegex(str(lines), "Alpha|2026_01_A_B|away_score")
            self.assertEqual(season.current_football_gaps(review, now), {alert: 1} if alert else {})
            if key != "verified":
                self.assertEqual(review["audit"].pop("archiveArrivalGaps"), {"2026_01_A_B": 1})
                self.assertIn("Archive file week 1 | schedule week 1 |", str(lines))
            row, = review["audit"].pop("archiveArrivals")
            self.assertEqual(row[key], 1)
            self.assertEqual(review, baseline)
        for bad in ({}, {1: []}, {1: additions["nfl"][1]*2}, {2: additions["nfl"][1]}):
            with self.assertRaises(refresh.SourceFormatError):
                season.integrate(self.folder, "nfl", now, archive_additions=bad)

    def test_archive_waiting_links_stop_at_six_hours_and_preserve_evidence(self):
        write, now = self.verified_nfl_fixture()
        weekly = "nfl/data/weeks/1.json"
        archive = "fb-value-board/docs/archive/2026_w01.json"
        week = json.loads((self.folder / weekly).read_text())
        board = json.loads((self.folder / archive).read_text())
        gid = "2026_01_A_B"
        start = now - timedelta(hours=6)
        week["schedule"]["games"][0].update(start=start.isoformat(), awayScore=None, homeScore=None)
        board["games"][gid]["kickoff"] = start.isoformat()
        write(weekly, week)
        write(archive, board)
        change = dict(week=1, added=1, lost=0, revised=0, differentMatchup=0)
        write("revisions.json", dict(archiveScoreChanges=dict(nfl=[change])))
        additions = {1: [(gid, start, "A", "B")]}
        early = now - timedelta(microseconds=1)
        baseline = season.integrate(self.folder, "nfl", early)
        review = season.integrate(self.folder, "nfl", early, archive_additions=additions)
        lines = season.coverage_lines("nfl", review, early)
        self.assertIn(f"    Archive file week 1 | schedule week 1 | weekly check {now.isoformat()} | 1 due", lines)
        self.assertNotIn(gid, str(lines))
        self.assertEqual(season.current_football_gaps(review, early), {})
        for bad in ({gid: 2}, {gid: True}, {"other": 1}, {}, None):
            review["audit"]["archiveWaiting"] = bad
            with self.assertRaises(ValueError):
                season.coverage_lines("nfl", review, early)
        review["audit"].pop("archiveWaiting")
        review["audit"].pop("archiveArrivals")
        self.assertEqual(review, baseline)
        due = season.integrate(self.folder, "nfl", now, archive_additions=additions)
        self.assertNotIn("archiveWaiting", due["audit"])
        self.assertEqual(due["audit"]["archiveArrivalGaps"], {gid: 1})

    def test_archive_arrival_gaps_follow_file_week_and_reject_mixed_evidence(self):
        now = forward.CUTOFF
        start = now - timedelta(hours=6)
        ids = ["02", "2", "old", "other"]
        keys = [(gid, start, "A", "B") for gid in ids]
        events = {gid: dict(time=start, codes=["A", "B"], score=None, week=2) for gid in ids}
        events["2"].update(week=3, score=[10, 7])
        archive = {gid: ArchiveEntry("Score recorded", start, "A", "B") for gid in ids}
        links = {}
        rows = season.archive_arrival_counts({0: keys[:2], 1: keys[3:]}, events, archive, set(),
                                             {"2": "Score conflict"}, now, gap_weeks=links)
        self.assertEqual(links, {"02": 0, "2": 0, "other": 1})
        changes = [dict(week=w, added=n, revised=0, lost=0, differentMatchup=0)
                   for w, n in [(0, 2), (1, 1)]]
        gaps = [dict(id=gid, week=e["week"], final=e["score"] is not None,
                     reason="Score conflict" if gid == "2" else "Missing", archive="Score recorded")
                for gid, e in events.items()]
        audit = dict(archiveScoreChanges=changes, archiveArrivals=rows, gaps=gaps, archiveArrivalGaps=links)
        lines = list(season.archive_revision_lines(audit))
        self.assertIn("    Archive file week 0 | schedule week 2 | overdue 1, scores disagree 0", lines)
        self.assertIn("    Archive file week 0 | schedule week 3 | overdue 0, scores disagree 1", lines)
        self.assertNotIn("other", str(lines))
        for invalid in ({"2": 0}, dict(links, other=True), dict(links, other=0),
                        dict(links, old=1), dict(links, unknown=0)):
            with self.assertRaises(ValueError):
                list(season.archive_revision_lines(dict(audit, archiveArrivalGaps=invalid)))
        for invalid in (gaps + gaps[:1], [dict(gaps[0], archive="No score"), *gaps[1:]],
                        [gaps[0], dict(gaps[1], reason="Missing"), *gaps[2:]]):
            with self.assertRaises(ValueError):
                list(season.archive_revision_lines(dict(audit, gaps=invalid)))

    def test_archive_additions_preserve_ambiguity_timing_and_missing_listings(self):
        now = forward.CUTOFF
        start = now - timedelta(hours=6)
        later = start + timedelta(microseconds=1)
        keys = [("1", start, "A", "B"), ("2", later, "A", "B"), ("3", start, "A", "B"),
                ("4", start, "A", "B"), ("5", start, "A", "B"), ("5", start, "B", "A")]
        events = {gid: dict(time=time, codes=[a, b], score=None, week=2) for gid, time, a, b in keys}
        archive = {gid: ArchiveEntry("Score recorded", time, a, b) for gid, time, a, b in keys}
        archive["5"] = ArchiveEntry("Ambiguous event identity")
        del events["3"]
        events["4"]["codes"].reverse()
        links = {}
        waiting = {}
        rows = season.archive_arrival_counts({0: keys}, events, archive, set(), {}, now, gap_weeks=links,
                                             waiting_weeks=waiting)
        self.assertEqual(waiting, {"2": 0})
        self.assertEqual(links, {"1": 0})
        row = dict(week=0, verified=0, conflict=0, waiting=1, overdue=1, missing=1, different=1, ambiguous=2)
        self.assertEqual(rows, [row])
        data = self.football_snapshot(now, frozen=False)
        audit = data["audit"]
        change = dict(week=0, added=6, revised=0, lost=0, differentMatchup=0)
        audit.update(archiveScoreChanges=[change], archiveArrivals=rows)
        self.assertIn("ambiguous IDs 2", list(season.archive_revision_lines(audit))[-1])
        for lost in (0, 1):
            change["lost"] = lost
            self.assertEqual(season.current_football_gaps(data, now), {"archive weeks needing score review": 1})
        for bad in ([], [row, row], [dict(row, week=1)], [dict(row, waiting=True)],
                    [dict(row, extra=0)], [dict(row, ambiguous=1)], [dict(row, conflict=-1, verified=1)]):
            with self.assertRaises(ValueError):
                list(season.archive_revision_lines(dict(audit, archiveArrivals=bad)))
        with self.assertRaises(ValueError):
            season.archive_arrival_counts({0: [keys[0], keys[0]]}, events, archive, set(), {}, now)

    def test_added_archive_matchups_keep_duplicate_keys_and_exclude_reconstructed_scores(self):
        games, results = {}, {}
        for week in range(1, 5):
            gid = f"2026_{week:02d}_A_B"
            games[gid] = dict(id=gid, game_id=17, away="A", home="B", backfilled=week == 3,
                              kickoff="2026-12-12T01:00Z")
            results[gid] = dict(away_score=0, home_score=7 if week != 4 else None)
        added = []
        after = json.dumps(dict(season=2026, games=games, results=results)).encode()
        changes = refresh.archive_changes(None, after, "cfb", 2026, forward.CUTOFF, added_matchups=added)
        self.assertEqual(changes["archiveScoreChanges"]["added"], 2)
        self.assertEqual(added, [("17", refresh.utc("2026-12-12T01:00Z"), "A", "B")]*2)
        with self.assertRaisesRegex(refresh.SourceFormatError, "Incomplete archive comparison"):
            season.football_review(self.folder, archive_additions={"cfb": {0: added}})

    def test_archive_additions_reach_coverage_and_saved_review(self):
        write, _ = self.verified_nfl_fixture()
        now = forward.CUTOFF - timedelta(hours=1)
        gid = "2026_01_A_B"
        row = dict(week=1, added=1, revised=0, lost=0, differentMatchup=0)
        write("revisions.json", dict(archiveScoreChanges=dict(nfl=[row])))
        real = season.integrate

        def collected(folder, pinned, *, archive_additions, **options):
            archive_additions.update(nfl={1: [(gid, refresh.utc("2026-12-12T12:00Z"), "A", "B")]}, cfb={})

        def integrate(folder, league, clock, *, archive_additions):
            if league == "nfl":
                return real(self.folder, league, clock, archive_additions=archive_additions)
            return self.football_snapshot(clock, frozen=False)

        with patch("refresh.collect", side_effect=collected), patch(
            "season.integrate", side_effect=integrate
        ), patch("season.datetime") as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            refresh.check_football(False, fail_on_gaps=True, since_board="a"*40)
            refresh.run_refresh(self.output, False, coverage=True, since_board="a"*40)
        self.assertEqual(log.getvalue().count("Added archive scores | file week 1 | verified 1"), 2)
        self.assertNotIn(gid, log.getvalue())
        self.assertIn('"archiveArrivals":[{"week":1,"verified":1', self.output.read_text())

    def test_archive_score_changes_reach_review_without_replacing_current_evidence(self):
        write, now = self.verified_nfl_fixture()
        baseline = season.integrate(self.folder, "nfl", now)
        self.assertEqual(baseline["audit"]["verified"], 1)
        row = dict(week=1, added=0, lost=0, revised=1, differentMatchup=0)
        write("revisions.json", dict(archiveScoreChanges=dict(nfl=[row], cfb=[])))
        review = season.integrate(self.folder, "nfl", now)
        self.assertTrue(any("revised 1" in line for line in season.coverage_lines("nfl", review, now)))
        self.assertEqual(review["audit"].pop("archiveScoreChanges"), [row])
        self.assertEqual(review, baseline)

        # Weekly checkpoints work independently of board comparisons.
        shutil.rmtree(self.folder / "previous-board")
        summary = dict(previous="c" * 10, added=0, newer=0, same=1, conflicts=[1])
        write("revisions.json", dict(scheduleComparisons=dict(nfl=summary)))
        review = season.integrate(self.folder, "nfl", now)
        self.assertEqual(review["audit"].pop("scheduleComparison"), summary)
        self.assertEqual(review, baseline)

    def test_archive_score_changes_alert_by_week_without_grading(self):
        now = forward.CUTOFF - timedelta(days=1)
        nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
        before = deepcopy(nfl)
        row = dict(week=1, added=1, lost=0, revised=0, differentMatchup=0)
        nfl["audit"]["archiveScoreChanges"] = [
            row, dict(row, week=2, lost=1, revised=2), dict(row, week=3, differentMatchup=1)
        ]
        cfb["audit"]["archiveScoreChanges"] = [row]
        with patch("refresh.collect", return_value=None), patch(
            "season.integrate", side_effect=[nfl, cfb]
        ), patch("season.datetime") as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            with self.assertRaises(SystemExit) as caught:
                refresh.main(["--since-board", "b" * 40, "--check-football", "--fail-on-gaps"])
            self.assertEqual(caught.exception.code, 3)
            self.assertIn("file week 2 | added 1, lost 1, revised 2, different matchup 0", log.getvalue())
            self.assertIn("NFL attention | archive weeks needing score review 2", log.getvalue())
            self.assertNotIn("CFB attention", log.getvalue())
        for bad in ([row, row], [dict(row, week=100)], [dict(row, lost=True)], [dict(row, private=1)]):
            nfl["audit"]["archiveScoreChanges"] = bad
            with self.assertRaises(ValueError):
                season.coverage_lines("nfl", nfl, now)
        del nfl["audit"]["archiveScoreChanges"]
        self.assertEqual(nfl, before)

    def test_same_minute_board_alert_is_separate_from_game_counts(self):
        now = forward.CUTOFF - timedelta(days=1)
        nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
        before = deepcopy(nfl)
        nfl["audit"]["sameMinuteChanges"] = dict(
            previous=[dict(id="PRIVATE", time=None, away="X", home="Y")], current=[]
        )
        with patch("refresh.collect", return_value=None), patch(
            "season.integrate", side_effect=[nfl, cfb]
        ), patch("season.datetime") as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            with self.assertRaises(SystemExit) as caught:
                refresh.main(["--since-board", "b" * 40, "--check-football", "--fail-on-gaps"])
            self.assertEqual(caught.exception.code, 3)
            self.assertIn("Different schedules at the same timestamp | previous rows 1, current rows 0", log.getvalue())
            self.assertIn("NFL attention | board timestamp conflicts 1", log.getvalue())
            self.assertNotIn("PRIVATE", log.getvalue())
        del nfl["audit"]["sameMinuteChanges"]
        self.assertEqual(nfl, before)

    def test_previous_board_checks_only_ids_absent_from_both_current_sources(self):
        now = forward.CUTOFF
        tick = timedelta(microseconds=1)
        old = now - timedelta(days=1)
        end = now + timedelta(days=7)

        def entry(gid, when):
            return dict(game_id=gid, kickoff=when.isoformat() if when else None, note="private")

        rows = [
            entry(1, old), entry("02", old + tick), entry(3, now),
            entry("3", now), entry(3, now + tick), entry(4, end), entry(5, end + tick),
            entry(6, now), entry(6, end + tick), entry(7, None), entry(None, old),
            entry(8, now), entry(9, now), entry(10, now), entry(11, end),
        ]
        board = dict(slate=dict(games=[entry("8", None), entry(9, old), entry(10, end + tick)]))
        previous = dict(meta=dict(season=2026, generated="2026-12-13 10:00"), slate=dict(games=rows))
        for order in (rows, rows[::-1]):
            previous["slate"]["games"] = order
            result = season.previous_start_gaps("cfb", previous, board, {"11": {"time": now}}, now, 2026)
            self.assertEqual(result["untimedPreviousStarts"], [
                dict(id="8", times=[now.isoformat()], board=True, week=None)
            ])
            self.assertEqual(result["missingPreviousStarts"], [
                dict(id="02", times=[(old + tick).isoformat()]),
                dict(id="3", times=[now.isoformat(), (now + tick).isoformat()]),
                dict(id="4", times=[end.isoformat()]),
            ])
        for field, value in (("season", 2025), ("season", 2026.0), ("generated", "2026-12-14 00:00")):
            bad = dict(previous, meta=dict(previous["meta"], **{field: value}))
            with self.assertRaises(ValueError):
                season.previous_start_gaps("cfb", bad, board, {}, now, 2026)
        for game in (entry(1.5, now), entry(None, end), dict(game_id=2, kickoff="private")):
            with self.assertRaises(ValueError):
                season.previous_start_gaps("cfb", dict(previous, slate=dict(games=[game])), board, {}, now, 2026)

    def test_lost_kickoffs_separate_untimed_ids_from_missing_and_rescheduled_games(self):
        now = forward.CUTOFF
        first = now - timedelta(days=1)
        last = now + timedelta(days=7)
        tick = timedelta(microseconds=1)

        def game(gid, start=None):
            return dict(game_id=gid, kickoff=start.isoformat() if start else None, extra="private")

        old = [game(1, first), game("02", first + tick), game(2, now), game(2, now + tick),
               game(2, now), game(3, last), game(4, last + tick), game(4, now),
               game(5, now), game(6, now), game(7, now), game(8)]
        previous = dict(meta=dict(season=2026, generated="2026-12-13 10:00"), slate=dict(games=old))
        current = [game(1), game("02"), game(3), game(3), game(4), game(5), game(6), game(6, last + tick)]
        events = {"2": dict(time=None, week=0), "3": dict(time=None, week=1), "5": dict(time=first)}
        for order in (current, current[::-1]):
            result = season.previous_start_gaps("cfb", previous, dict(slate=dict(games=order)), events, now, 2026)
            self.assertEqual(result, dict(
                missingPreviousStarts=[dict(id="7", times=[now.isoformat()])],
                untimedPreviousStarts=[
                    dict(id="02", times=[(first + tick).isoformat()], board=True, week=None),
                    dict(id="2", times=[now.isoformat(), (now + tick).isoformat()], board=False, week=0),
                    dict(id="3", times=[last.isoformat()], board=True, week=1),
                ],
            ))

    def test_lost_kickoffs_flag_once_and_preserve_frozen_alerts(self):
        now = forward.CUTOFF - timedelta(days=1)
        nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
        earlier, later = now - timedelta(hours=7), now + timedelta(hours=1)
        old = [dict(id=gid, kickoff=start.isoformat()) for gid, start in (("OLD", earlier), ("NEXT", later))]
        previous = dict(meta=dict(season=2026, generated="2026-12-11 10:00"), slate=dict(games=old))
        board = dict(slate=dict(games=[dict(id="OLD"), dict(id="NEXT")]))
        nfl["undatedBoard"] = 2
        nfl["audit"].update(season.previous_start_gaps("nfl", previous, board, {}, now, 2026))
        before = deepcopy(nfl)
        with patch("refresh.collect", return_value=None), patch(
            "season.integrate", side_effect=[nfl, cfb]
        ), patch("season.datetime") as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            with self.assertRaises(SystemExit) as caught:
                refresh.main(["--since-board", "b" * 40, "--check-football", "--fail-on-gaps"])
            self.assertEqual(caught.exception.code, 3)
            self.assertIn("1 elapsed, 1 upcoming by earlier time | board only 2, weekly only 0, both 0", log.getvalue())
            self.assertIn("NFL attention | previous board IDs now without kickoff times 2", log.getvalue())
            self.assertNotRegex(log.getvalue(), "OLD|NEXT")
        self.assertEqual(nfl, before)
        nfl["forward"] = dict(audit=[dict(id="OLD", time=earlier.isoformat(), status="Unverified"),
                                     dict(id="NEXT", time=later.isoformat(), status="Pending", weeklyAt=None)])
        self.assertEqual(season.current_football_gaps(nfl, now), {
            "other unresolved frozen results": 1, "unmatched schedule IDs": 1,
        })

    def test_lost_kickoffs_require_matching_untimed_week_and_unique_ids(self):
        now = forward.CUTOFF
        data = self.football_snapshot(now, frozen=False)
        row = dict(id="1", times=[now.isoformat()], board=False, week=0)
        data["weeklyV1"].append(["1", 0, "A", "B", None, None])
        data["audit"]["untimedPreviousStarts"] = [row]
        self.assertIn("board only 0, weekly only 1, both 0", season.recent_board_lines("cfb", data, now)[0])
        for bad in ([row, row], [dict(row, week=1)], [dict(row, board=True)], [dict(row, week=False)],
                    [dict(row, id="2", week=None)], [dict(row, times=[])]):
            data["audit"]["untimedPreviousStarts"] = bad
            with self.assertRaises(ValueError):
                season.recent_board_lines("cfb", data, now)
        data["audit"]["untimedPreviousStarts"] = [row]
        data["weeklyV1"][-1][4] = now.isoformat()
        with self.assertRaises(ValueError):
            season.recent_board_lines("cfb", data, now)

    def test_previous_board_alert_cannot_overlap_other_evidence(self):
        now = forward.CUTOFF
        row = dict(id="ONE", times=[now.isoformat()])
        for group in ("recentBoardOnly", "excludedBoard", "games", "weeklyV1"):
            data = self.football_snapshot(now, frozen=False)
            data["audit"]["missingPreviousStarts"] = [row]
            if group == "games":
                data[group].append(dict(id="ONE"))
            elif group == "weeklyV1":
                data[group][0][0] = "ONE"
            else:
                data["audit"][group] = [row]
            with self.subTest(group=group), self.assertRaises(ValueError):
                season.recent_board_lines("nfl", data, now)

    def test_missing_previous_ids_trigger_one_schedule_alert_and_never_a_grade(self):
        now = forward.CUTOFF - timedelta(days=1)
        nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
        before = deepcopy(nfl)
        past = now - timedelta(hours=7)
        future = now + timedelta(hours=1)
        rows = [dict(id="PRIVATE", times=[past.isoformat()]), dict(id="OTHER", times=[now.isoformat()]),
                dict(id="FUTURE", times=[past.isoformat(), future.isoformat()])]
        nfl["audit"]["missingPreviousStarts"] = rows
        with patch("refresh.collect", return_value=None), patch(
            "season.integrate", side_effect=[nfl, cfb]
        ), patch("season.datetime") as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            with self.assertRaises(SystemExit) as caught:
                refresh.main(["--since-board", "b" * 40, "--check-football", "--fail-on-gaps"])
            self.assertEqual(caught.exception.code, 3)
            self.assertIn("Previous board IDs absent from both schedules | 2 elapsed, 1 upcoming", log.getvalue())
            self.assertIn("NFL attention | previous board IDs absent from both schedules 3", log.getvalue())
            self.assertNotRegex(log.getvalue(), "PRIVATE|OTHER|FUTURE")
        del nfl["audit"]["missingPreviousStarts"]
        self.assertEqual(nfl, before)
        nfl["audit"]["missingPreviousStarts"] = rows
        nfl["forward"] = dict(audit=[dict(id="PRIVATE", time=past.isoformat(), status="Unverified"),
                                     dict(id="FUTURE", time=future.isoformat(), status="Pending", weeklyAt=None)])
        self.assertEqual(season.current_football_gaps(nfl, now), {
            "other unresolved frozen results": 1, "unmatched schedule IDs": 1,
            "previous board IDs absent from both schedules": 1,
        })

    def test_recent_board_gaps_have_separate_six_hour_alert_without_ids(self):
        now = forward.CUTOFF - timedelta(days=1)
        due = now - timedelta(hours=6)
        later = due + timedelta(microseconds=1)
        nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
        rows = [dict(id="PRIVATE", times=[due.isoformat(), later.isoformat()]),
                dict(id="OTHER", times=[later.isoformat()])]
        nfl["audit"]["recentBoardOnly"] = rows
        args = ["--check-football", "--fail-on-gaps"]
        with patch("refresh.collect", return_value=None), patch(
            "season.integrate", side_effect=[nfl, cfb, nfl, cfb]
        ), patch("season.datetime") as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            refresh.main(args)
            self.assertIn("under 6 hours 2, check due 0", log.getvalue())
            next_check = (now + timedelta(microseconds=1)).isoformat()
            self.assertIn(f"Next weekly listing check | {next_check} | IDs 2", log.getvalue())
            rows.append(dict(id="SECOND", times=[due.isoformat()]))
            with self.assertRaises(SystemExit) as caught:
                refresh.main(args)
            self.assertEqual(caught.exception.code, 3)
            self.assertIn("under 6 hours 2, check due 1", log.getvalue())
            self.assertIn("multiple kickoff times 1", log.getvalue())
            self.assertEqual(log.getvalue().splitlines()[-1],
                             "NFL attention | recent board IDs still missing weekly listings 1")
            self.assertNotRegex(log.getvalue(), "PRIVATE|SECOND|OTHER")
        nfl["forward"] = dict(audit=[dict(id="SECOND", time=due.isoformat(), status="Unverified")])
        self.assertEqual(season.current_football_gaps(nfl, now), {"other unresolved frozen results": 1})

    def test_recent_board_untimed_week_gets_its_own_six_hour_check(self):
        now = forward.CUTOFF - timedelta(days=1)
        due = now - timedelta(hours=6)
        tick = timedelta(microseconds=1)
        nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
        nfl["weeklyV1"].extend([[gid, 1, "C", "D", None, None] for gid in ("PRIVATE", "SECOND")])
        audit = nfl["audit"]
        audit.update(weeklyCount=3, undated=2)
        audit["inventory"]["weeks"][0].update(games=3, missing=2, undated=2)
        rows = [dict(id=gid, week=1, times=[due.isoformat(), (due + tick).isoformat()])
                for gid in ("PRIVATE", "SECOND")]
        audit["recentBoardUntimed"] = rows
        args = ["--check-football", "--fail-on-gaps"]
        with patch("refresh.collect", return_value=None), patch(
            "season.integrate", side_effect=[nfl, cfb, nfl, cfb]
        ), patch("season.datetime") as clock, redirect_stdout(StringIO()) as log:
            clock.now.return_value = now
            refresh.main(args)
            self.assertIn(f"Next weekly kickoff check | {(now + tick).isoformat()} | IDs 2", log.getvalue())
            rows[0]["times"].pop()
            before = deepcopy(nfl)
            with self.assertRaises(SystemExit) as caught:
                refresh.main(args)
            self.assertEqual(caught.exception.code, 3)
            self.assertEqual(nfl, before)
            self.assertIn("without weekly kickoff times in past 24h | under 6 hours 1, check due 1", log.getvalue())
            self.assertEqual(log.getvalue().splitlines()[-1],
                             "NFL attention | recent board IDs without weekly kickoff times 1")
            self.assertNotRegex(log.getvalue(), "PRIVATE|SECOND|overdue needing")
        nfl["forward"] = dict(audit=[dict(id="PRIVATE", time=due.isoformat(), status="Unverified")])
        self.assertEqual(season.current_football_gaps(nfl, now), {"other unresolved frozen results": 1})

    def test_recent_board_untimed_week_requires_distinct_pending_id(self):
        now = forward.CUTOFF
        data = self.football_snapshot(now, frozen=False)
        row = dict(id="1", week=0, times=[now.isoformat()])
        data["weeklyV1"].append(["1", 0, "A", "B", None, None])
        audit = data["audit"]
        for rows in ([row, row], [dict(row, week=False)], [dict(row, week=1)], [dict(row, id="01")],
                     [dict(row, extra=True)], [dict(row, times=[(now + timedelta(microseconds=1)).isoformat()])]):
            audit["recentBoardUntimed"] = rows
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                season.recent_board_lines("cfb", data, now)
        audit["recentBoardUntimed"] = [row]
        audit["untimedPreviousStarts"] = [dict(row, board=False)]
        with self.assertRaises(ValueError):
            season.recent_board_lines("cfb", data, now)
        del audit["untimedPreviousStarts"]
        data["weeklyV1"][-1][4] = now.isoformat()
        with self.assertRaises(ValueError):
            season.recent_board_lines("cfb", data, now)

    def test_invalid_recent_board_evidence_stops_coverage(self):
        now = forward.CUTOFF
        row = dict(id="TEST", times=[now.isoformat()])
        old = (now - timedelta(days=1)).isoformat()
        future = (now + timedelta(microseconds=1)).isoformat()
        for rows in ([row, row], [dict(row, times=[])], [dict(row, times=[old])],
                     [dict(row, times=[future])], [dict(row, times=row["times"] * 2)],
                     [dict(row, id="KNOWN")], [dict(row, id="!!!")]):
            data = self.football_snapshot(now, frozen=False)
            data["weeklyV1"][0][0] = "KNOWN"
            data["outcomes"]["KNOWN"] = data["outcomes"].pop("synthetic")
            season.coverage_lines("nfl", data, now)
            data["audit"]["recentBoardOnly"] = rows
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                season.coverage_lines("nfl", data, now)

    def test_gap_check_waits_six_hours_for_weekly_confirmation(self):
        now = forward.CUTOFF - timedelta(days=1)
        for delay in (timedelta(microseconds=1), timedelta(0)):
            nfl, cfb = (self.football_snapshot(now, frozen=False) for _ in range(2))
            start = (now - timedelta(hours=6) + delay).isoformat()
            due = not delay
            note = dict(time=start, updated=now.isoformat(), archive="Score recorded", overdue=due)
            nfl["notebookChecks"] = {"waiting": note}
            nfl["weeklyV1"].append(["waiting", 1, "C", "D", start, None])
            audit = nfl["audit"]
            audit.update(weeklyCount=2, overdue=int(due), oldestPending=start if due else None)
            audit["inventory"]["lastStart"] = start
            audit["inventory"]["weeks"][0].update(games=2, missing=1, overdue=int(due), lastStart=start)
            if due:
                audit["gaps"].append(dict(note, id="waiting", away="C", home="D", week=1, final=False))
            with self.subTest(due=due), patch("refresh.collect", return_value=None), patch(
                "season.integrate", side_effect=[nfl, cfb]
            ), patch("season.datetime") as clock, redirect_stdout(StringIO()) as log:
                clock.now.return_value = now
                args = ["--check-football", "--fail-on-gaps"]
                if due:
                    with self.assertRaises(SystemExit) as caught:
                        refresh.main(args)
                    self.assertEqual(caught.exception.code, 3)
                    self.assertEqual(log.getvalue().splitlines()[-1], "NFL attention | overdue needing weekly only 1")
                else:
                    refresh.main(args)
                    self.assertNotIn("attention", log.getvalue())
                self.assertIn("archive score only 1", log.getvalue())

    def test_gap_check_distinguishes_overdue_from_recent_unverified_after_cleanup(self):
        now = forward.CUTOFF
        nfl, cfb = self.football_snapshot(now), self.football_snapshot(now)
        old = now - timedelta(days=1)
        nfl["audit"]["gaps"] = [
            dict(id="one", final=False, archive="Score recorded", time=old.isoformat()),
            dict(id="two", final=False, archive="No entry", time=(now - timedelta(hours=6)).isoformat()),
            dict(id="three", final=True, time=old.isoformat(), archive="No entry"),
        ]
        cfb["audit"]["gaps"] = [dict(id="four", final=True, archive="No entry",
                                     time=(old + timedelta(microseconds=1)).isoformat())]
        snapshot = dict(nfl=nfl, cfb=cfb)
        with patch("refresh.collect") as collect, patch(
            "refresh.football_review", return_value=(snapshot, now, ["coverage"])
        ) as review, redirect_stdout(StringIO()) as log, patch("refresh.write_review") as save:
            with self.assertRaises(SystemExit) as caught:
                refresh.main(["--check-football", "--fail-on-gaps"])
            self.assertEqual(caught.exception.code, 3)
            self.assertFalse(collect.call_args.args[0].exists())
            self.assertTrue(review.call_args.kwargs["require_forward"])
            save.assert_not_called()
            self.assertEqual(log.getvalue().splitlines()[1:], [
                "coverage",
                "NFL attention | overdue needing weekly only 1 | overdue needing both sources 1",
                "CFB attention | unverified finals in past 24h 1",
            ])
            log.seek(0)
            log.truncate()
            refresh.main(["--check-football"])
            self.assertEqual(log.getvalue().splitlines()[1:], ["coverage"])

    def test_football_check_matches_saved_coverage_without_rendering(self):
        now = forward.CUTOFF + timedelta(days=1)
        snapshots = {}
        folders = []

        def collect(folder, pinned, *, football_only, since_board=None, since_schedules=None):
            self.assertTrue(football_only)
            self.assertFalse(pinned)
            folders.append(folder)
            snapshots.update(self.frozen_pair(folder, now))

        with patch("refresh.collect", side_effect=collect), patch("season.datetime") as clock, patch(
            "season.integrate", side_effect=lambda folder, league, t: snapshots[league]
        ), patch("season.season_page", return_value=self.html) as page:
            clock.now.return_value = now
            check, saved = StringIO(), StringIO()
            with redirect_stdout(check), patch("refresh.review_path") as destination, patch(
                "refresh.write_review"
            ) as write:
                refresh.main(["--check-football"])
                with redirect_stdout(StringIO()) as clean:
                    refresh.main(["--check-football", "--fail-on-gaps"])
                self.assertEqual(clean.getvalue(), check.getvalue())
            destination.assert_not_called()
            write.assert_not_called()
            page.assert_not_called()
            self.assertFalse(folders[0].exists())
            lines = check.getvalue().splitlines()
            self.assertIn(now.isoformat(), lines[0])
            self.assertNotIn("synthetic", check.getvalue())
            for league in ("NFL", "CFB"):
                self.assertTrue(any(line.startswith(league) for line in lines))
            with redirect_stdout(saved):
                refresh.main(["--football-only", "--coverage", "--output", str(self.output)])
            self.assertEqual(saved.getvalue().splitlines()[:-1], lines[1:])
            self.assertEqual(self.output.read_text(), self.html)

    def test_only_pinned_check_accepts_missing_2026_pair(self):
        fixture = self.football_snapshot(forward.CUTOFF, frozen=False)
        names = {"nfl": {"1"}, "cfb": {"1"}}
        with patch("refresh.collect", return_value=names) as collect, patch("season.datetime") as clock, patch(
            "season.integrate", return_value=fixture
        ), redirect_stdout(StringIO()) as log:
            clock.now.return_value = forward.CUTOFF
            with self.assertRaisesRegex(SystemExit, "Incomplete frozen cohort"):
                refresh.main(["--check-football"])
            self.assertEqual(log.getvalue(), "")
            refresh.main(["--check-football", "--pinned"])
            self.assertTrue(collect.call_args.args[1])
            self.assertTrue(collect.call_args.kwargs["football_only"])
            self.assertTrue(log.getvalue().startswith("Pinned football coverage"))

    def test_check_rejects_malformed_revision_before_printing_it(self):
        with patch("refresh.git", return_value=b"private fixture"), redirect_stdout(StringIO()) as log:
            with self.assertRaisesRegex(SystemExit, "Refresh rejected"):
                refresh.main(["--check-football"])
            self.assertEqual(log.getvalue(), "")

    def test_check_rejects_save_options_before_collection(self):
        for args in (["--output", str(self.output)], ["--football-only"]):
            with patch("refresh.collect") as collect, redirect_stderr(StringIO()):
                with self.assertRaises(SystemExit) as caught:
                    refresh.main(["--check-football", *args])
                self.assertEqual(caught.exception.code, 2)
                collect.assert_not_called()

    def test_frozen_summary_or_source_change_stops_all_refresh_modes(self):
        now = forward.CUTOFF + timedelta(days=1)
        snapshots = {}

        def collect(folder, pinned, *, football_only=False, since_board=None, since_schedules=None):
            snapshots.update(self.frozen_pair(folder, now))

        def integrate(folder, league, clock):
            data = snapshots[league]
            if league == "cfb":
                if change == "loss":
                    data["forward"]["results"][2]["loss"] = 0
                elif change == "replacement":
                    # All derived views agree, but the ID was never frozen.
                    data["forward"]["audit"][0]["id"] = "replacement"
                    data["weeklyV1"][0][0] = "replacement"
                    data["outcomes"]["replacement"] = data["outcomes"].pop("synthetic")
                elif change == "removed":
                    (folder / "forward/cfb.json").unlink()
                else:
                    (folder / "forward/cfb.json").write_bytes(b"private fixture")
            return data

        for change in ("loss", "replacement", "removed", "changed"):
            for mode in ("save", "coverage", "check", "gap-check", "football-only"):
                log = StringIO()
                with self.subTest(change=change, mode=mode), patch(
                    "refresh.collect", side_effect=collect
                ), patch("season.datetime") as clock, patch(
                    "season.integrate", side_effect=integrate
                ), patch("season.season_page") as page, redirect_stdout(log):
                    clock.now.return_value = now
                    with self.assertRaisesRegex(refresh.SourceFormatError, "^Inconsistent football review$"):
                        if mode in ("check", "gap-check"):
                            refresh.check_football(False, fail_on_gaps=mode == "gap-check")
                        else:
                            refresh.run_refresh(
                                self.output, False, coverage=mode == "coverage",
                                football_only=mode == "football-only",
                            )
                    page.assert_not_called()
                    self.assertFalse(self.output.exists())
                    self.assertEqual(log.getvalue(), "")

    def test_local_cohort_is_optional_only_as_a_complete_pair(self):
        panels = {}

        def integrate(folder, league, now):
            return panels.get(league) or self.football_snapshot(now, frozen=False)

        with patch("season.datetime") as clock, patch(
            "season.integrate", side_effect=integrate
        ), patch("season.season_page", return_value=self.html):
            clock.now.return_value = forward.CUTOFF + timedelta(days=1)
            self.assertEqual(season.render_review(self.folder), self.html)
            with patch("refresh.collect", return_value=None):
                refresh.run_refresh(self.output, True)
            self.assertEqual(self.output.read_text(), self.html)
            (self.folder / "forward").mkdir()
            with self.assertRaisesRegex(refresh.SourceFormatError, "^Incomplete frozen cohort$"):
                season.render_review(self.folder)
            pair = self.frozen_pair(self.folder, clock.now.return_value)
            panels["cfb"] = pair["cfb"]
            with self.assertRaisesRegex(refresh.SourceFormatError, "^Incomplete frozen cohort$"):
                season.render_review(self.folder)
            panels["nfl"] = pair["nfl"]
            self.assertEqual(season.render_review(self.folder), self.html)

    def test_coverage_prints_only_after_successful_save(self):
        def render(folder, *, coverage, require_forward, week_names):
            self.assertTrue(require_forward)
            coverage.extend(["NFL summary", "CFB summary"])
            return self.html

        log = StringIO()
        with patch("refresh.collect"), patch("refresh.render_review", side_effect=render), redirect_stdout(log):
            with patch("refresh.write_review", side_effect=OSError("disk full")):
                with self.assertRaises(OSError):
                    refresh.run_refresh(self.output, False, coverage=True)
            self.assertEqual(log.getvalue(), "")
            refresh.run_refresh(self.output, False, coverage=True)
        self.assertEqual(log.getvalue(), "NFL summary\nCFB summary\n")
        self.assertEqual(self.output.read_text(), self.html)

    def test_summary_is_opt_in_and_uses_the_original_build_clock(self):
        summary = []
        fixture = self.football_snapshot(forward.CUTOFF, frozen=False)
        clock_mock = self.enterContext(patch("season.datetime"))
        clock_mock.now.return_value = forward.CUTOFF
        with patch("season.integrate", return_value=fixture) as integrate, patch(
            "season.season_page", return_value=self.html
        ) as page, patch("season.coverage_lines", side_effect=[["first"], ["second"]] * 2) as lines:
            self.assertEqual(season.render_review(self.folder), self.html)
            self.assertEqual(lines.call_count, 2)
            lines.reset_mock()
            self.assertEqual(season.render_review(self.folder, coverage=summary), self.html)
        clock = integrate.call_args.args[-1]
        self.assertEqual(page.call_args.args[1], clock.isoformat())
        self.assertEqual(summary, ["first", "second"])
        self.assertEqual(lines.call_args_list, [
            call("nfl", fixture, clock), call("cfb", fixture, clock),
        ])

    def test_clean_up_inputs_before_final_write(self):
        def render(folder, *, coverage, require_forward, week_names):
            self.assertFalse(require_forward)
            self.assertIsNone(coverage)
            self.assertFalse(self.output.exists())
            return self.html

        def write_after_cleanup(output, html):
            self.assertFalse(collect.call_args.args[0].exists())
            season.write_review(output, html)

        with patch("refresh.collect") as collect, patch(
            "refresh.render_review", side_effect=render
        ), patch("refresh.write_review", side_effect=write_after_cleanup) as write:
            result = refresh.run_refresh(self.output, True)
            self.assertEqual(result, self.output)
            self.assertTrue(collect.call_args.args[1])
            self.assertFalse(collect.call_args.args[0].exists())
            write.assert_called_once_with(self.output, self.html)
            self.assertEqual(result.read_text(encoding="utf8"), self.html)
