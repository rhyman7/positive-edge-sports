"""Offline refresh failure cases. No provider files or network access."""

from contextlib import redirect_stderr, redirect_stdout
from datetime import timedelta
from io import StringIO
from pathlib import Path
import os
import subprocess
import tempfile
import unittest
from unittest.mock import call, patch

import forward
import refresh
import season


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
        def collect(inputs, pinned):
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
                return b"{}"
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

    def run_with_exclusions(self, original, current, *, pinned=False):
        revision = "a" * 40
        path = "data/forecast_log/known_bad.csv"
        header = b"league,at,reason\n"
        calls = []

        def source(cache, op, *args):
            if op == "rev-parse":
                return revision.encode()
            if op == "ls-tree":
                if cache.name == "nfl":
                    return b"data/season.json"
                return b"docs/data.json" if current is None else path.encode()
            if op == "show":
                spec, = args
                calls.append(spec)
                if spec == revision + ":data/season.json":
                    return b'{"season":2026}'
                if spec == revision + ":docs/data.json":
                    return b"{}"
                if spec == revision + ":" + path:
                    return header + current
                if spec == forward.REVISION + ":" + path:
                    return header + original
                if spec in (forward.REVISION + ":docs/data.json", forward.REVISION + ":docs/cfb/data.json"):
                    return b"{}"
                self.fail("Unexpected source read")
            return b""

        def render(folder, **kwargs):
            self.assertEqual((folder / "fb-value-board" / path).read_bytes(), header + current)
            return self.html

        sources = {"nfl": revision, "fb-value-board": revision}
        with patch.dict(refresh.SOURCES, sources, clear=True), patch(
            "refresh.git", side_effect=source
        ), patch("refresh.render_review", side_effect=render) as build:
            try:
                refresh.run_refresh(self.output, pinned, coverage=True)
            except refresh.SourceFormatError:
                build.assert_not_called()
                raise
        self.assertEqual(self.output.read_text(), self.html)
        self.assertEqual(calls.count(forward.REVISION + ":" + path), int(not pinned))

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
            with self.subTest(missing=missing), patch("refresh.collect"), patch(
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

    def test_current_refresh_does_not_require_a_cohort_outside_its_scope(self):
        fixture = dict(season=2026, forward=None)
        with patch("season.datetime") as clock, patch(
            "season.integrate", return_value=fixture
        ), patch("season.season_page", return_value=self.html):
            clock.now.return_value = forward.CUTOFF - timedelta(microseconds=1)
            self.assertEqual(season.render_review(self.folder, require_forward=True), self.html)
            clock.now.return_value = forward.CUTOFF + timedelta(days=365)
            fixture["season"] = 2027
            self.assertEqual(season.render_review(self.folder, require_forward=True), self.html)

    def test_local_cohort_is_optional_only_as_a_complete_pair(self):
        panels = {"nfl": None, "cfb": None}

        def integrate(folder, league, now):
            return dict(season=2026, forward=panels[league])

        with patch("season.datetime") as clock, patch(
            "season.integrate", side_effect=integrate
        ), patch("season.season_page", return_value=self.html):
            clock.now.return_value = forward.CUTOFF
            self.assertEqual(season.render_review(self.folder), self.html)
            with patch("refresh.collect"):
                refresh.run_refresh(self.output, True)
            self.assertEqual(self.output.read_text(), self.html)
            (self.folder / "forward").mkdir()
            with self.assertRaisesRegex(refresh.SourceFormatError, "^Incomplete frozen cohort$"):
                season.render_review(self.folder)
            panels["cfb"] = {"size": 37}
            with self.assertRaisesRegex(refresh.SourceFormatError, "^Incomplete frozen cohort$"):
                season.render_review(self.folder)
            panels["nfl"] = {"size": 30}
            self.assertEqual(season.render_review(self.folder), self.html)

    def test_coverage_prints_only_after_successful_save(self):
        def render(folder, *, coverage, require_forward):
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
        fixture = dict(season=2026, forward=None)
        with patch("season.integrate", return_value=fixture) as integrate, patch(
            "season.season_page", return_value=self.html
        ) as page, patch("season.coverage_lines", side_effect=[["first"], ["second"]]) as lines:
            self.assertEqual(season.render_review(self.folder), self.html)
            lines.assert_not_called()
            self.assertEqual(season.render_review(self.folder, coverage=summary), self.html)
        clock = integrate.call_args.args[-1]
        self.assertEqual(page.call_args.args[1], clock.isoformat())
        self.assertEqual(summary, ["first", "second"])
        self.assertEqual(lines.call_args_list, [
            call("nfl", fixture, clock), call("cfb", fixture, clock),
        ])

    def test_clean_up_inputs_before_final_write(self):
        def render(folder, *, coverage, require_forward):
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
