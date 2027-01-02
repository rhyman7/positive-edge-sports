"""Synthetic reconciliation cases for the seven-day schedule and result lag."""

from copy import deepcopy
from datetime import timedelta, timezone
from decimal import Decimal
from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch

from evaluation import ArchiveEntry, ArchiveWeeks
from preflight import SourceFormatError, inspect, utc
from season import (
    _later_refresh_lines,
    _refresh_split,
    adjacent_starts,
    check_team_results,
    check_week_inventory,
    coverage_lines,
    football_history,
    notebook_checks,
    notebook_outcomes,
    matchups,
    recent_result_lines,
    result_coverage_lines,
    result_gaps,
    schedule_audit,
    schedule_coverage_lines,
    schedules,
    week_inventory,
    weekly_index,
    weekly_key_index,
    weekly_listings,
    weekly_score_plan_lines,
)

NOW = utc("2026-12-13T12:00Z")


def event(hours, score=None):
    return dict(
        time=NOW + timedelta(hours=hours) if hours is not None else None,
        score=score,
        generated=NOW,
        codes=["A", "B"],
    )


def game(key, hours, matched=True):
    return dict(
        id=key,
        time=event(hours)["time"].isoformat(),
        matched=matched,
        codes=["A", "B"],
        weeklyAt=NOW.isoformat() if matched else None,
        away="Away",
        home="Home",
    )


def score_evidence(rows, labels, now=NOW):
    events = {gid: dict(row, resolved=True) for gid, row in rows.items()}
    archive = {gid: ArchiveEntry(label, rows[gid]["time"], "A", "B")
               for gid, label in labels.items()}
    checks = notebook_checks(events, {"A": {"Visitors"}, "B": {"Hosts"}},
                             {"Visitors", "Hosts"}, {}, set(), {}, archive, now)
    weeks = {}
    for gid, row in events.items():
        week = row["week"]
        entry = weeks.setdefault(week, dict(
            week=week, updated=row["generated"].isoformat(), overdue=0, undated=0,
        ))
        entry["undated"] += row["time"] is None
        entry["overdue"] += checks[gid]["overdue"]
    return dict(notebookChecks=checks, weeklyV1=weekly_index(events, set()),
                audit=dict(verified=0, overdue=sum(r["overdue"] for r in checks.values()),
                           gaps=result_gaps(events, set(), {}, now, archive),
                           inventory=dict(weeks=list(weeks.values()))))


class RefreshCoverage(unittest.TestCase):
    def test_weekly_visibility_age_and_missing_scores(self):
        tick = timedelta(microseconds=1)
        rows = {
            "MATCH": dict(event(1), week=0),
            "FALLBACK": dict(event(168), week=2, generated=NOW - timedelta(days=1)),
            "HIDDEN": dict(event(1), week=1, generated=NOW - timedelta(days=1) - tick),
            "CONFLICT": dict(event(2), week=1, generated=NOW - timedelta(days=1) - tick),
            "STARTED": dict(event(0), week=0),
            "EARLY": dict(event(-6), week=0, time=NOW - timedelta(hours=6) + tick),
            "OVERDUE": dict(event(-6), week=0),
            "FINAL": dict(event(-7, [17, 21]), week=0),
            "UNKNOWN": dict(event(None), week=2),
            "LATER": dict(event(169), week=3),
        }
        games = [game("MATCH", 1), game("BOARD", 2, matched=False)]
        audit = schedule_audit(rows, games, {"MATCH", "BOARD", "CONFLICT"}, NOW,
                               {"HIDDEN": "private reason", "CONFLICT": "other"})
        data = score_evidence(rows, {
            "STARTED": "No score", "EARLY": "Score recorded",
            "OVERDUE": "Ambiguous event identity",
        })
        audit.update(weeklyCount=len(rows), excludedBoard=[
            dict(id="CONFLICT", time=game("CONFLICT", 2)["time"], away="A", home="B", reason="other")
        ])
        data["audit"].update(audit)
        data.update(forward=None, games=games, conflicts=1, generated=(NOW - timedelta(days=1)).isoformat(),
                    weeklyListings=[dict(id="FALLBACK", time=rows["FALLBACK"]["time"].isoformat(),
                                         weeklyAt=rows["FALLBACK"]["generated"].isoformat(),
                                         codes=["A", "B"], scheduleOnly=True)], undatedBoard=2)
        self.assertEqual(coverage_lines("cfb", data, NOW), [
            "CFB next 7 days | 1 of 4 weekly starts matched | 1 board only | board age within 24 hours",
            "  Week 0 | 1 matched, 0 schedule only, 0 hidden | stale at build 0, expiring before kickoff 0",
            "  Shared weekly file | Week 0 | 1 overdue | 1 start in window | 0 over 24h at kickoff if unchanged",
            "  Week 1 | 0 matched, 0 schedule only, 2 hidden | stale at build 2, expiring before kickoff 0",
            "  Week 2 | 0 matched, 1 schedule only, 0 hidden | stale at build 0, expiring before kickoff 1",
            "  Matched at build | both within 24h 1 | over 24h · weekly only 0, board only 0, both 0",
            "  Matched at kickoff if unchanged | both within 24h 0 | over 24h · weekly only 0, board only 1, both 0",
            "  Next matched file limit | 2026-12-13T12:00:00+00:00 | 1 affected | weekly first 0, "
            "board first 1, both together 0 | first kickoff 2026-12-13T13:00:00+00:00",
            "  Possible ID overlap | next 7 days | groups 1, board-only IDs 1, weekly IDs 1",
            "  Excluded board games | next 7 days 1 | hidden in weekly window 1",
            "  Next excluded board kickoff | 2026-12-13T14:00:00+00:00 | 1 at that time | "
            "1 in next 24 hours | board over 24h at next kickoff if unchanged",
            "  Schedule freshness | Week 1 | already stale | 2 starts affected",
            "  Schedule freshness | Board | 24-hour limit 2026-12-13T12:00:00+00:00 | 2 starts affected",
            "  Schedule freshness | Week 2 | 24-hour limit 2026-12-13T12:00:00+00:00 | 1 start affected",
            "  Next kickoff needing refresh | 2026-12-13T13:00:00+00:00 | weekly only 1, board only 1, "
            "both 0 | 4 affected in next 24 hours",
            "  Next entry into 24h refresh plan | 2026-12-19T12:00:00+00:00 | "
            "kickoff 2026-12-20T12:00:00+00:00 | 1 start | Week 2 (1)",
            "  Refresh in next 24h | Board | 2 starts | before 2026-12-13T13:00:00+00:00 | "
            "generated at or after 2026-12-12T14:00:00+00:00",
            "  Refresh in next 24h | Week 1 | 2 starts | before 2026-12-13T13:00:00+00:00 | "
            "generated at or after 2026-12-12T14:00:00+00:00",
            "    Separate score checks in next 24h | Week 1 | 2 games | first 2026-12-13T19:00:00+00:00 (1)",
            "  Later refresh window | Week 2 | 1 start, 0 in next 24h | generated at or after "
            "2026-12-19T12:00:00+00:00 | obtain before 2026-12-20T12:00:00+00:00",
            "  Next unmatched kickoff | 2026-12-13T13:00:00+00:00 | schedule only 0, hidden 1, board only 0",
            "  Unmatched kickoffs in next 24 hours | schedule only 0, hidden 2, board only 1",
            "  Unmatched file age | schedule only · weekly | within 24h at kickoff 0, expiring before kickoff 1, stale at build 0",
            "  Unmatched file age | hidden · weekly | within 24h at kickoff 0, expiring before kickoff 0, stale at build 2",
            "  Unmatched file age | board only · board | within 24h at kickoff 0, expiring before kickoff 1, stale at build 0",
            "  7-day window entries in next 24 hours | Week 3 | first 2026-12-13T13:00:00+00:00 | "
            "0 of 1 matched now, 0 excluded | stale at entry if unchanged | weekly 0, matched board 0",
            "  Untimed across season | weekly 1, board 2",
            "  Unknown kickoff | Week 2 | 1 weekly game | within 24h | file limit 2026-12-13T12:00:00+00:00",
            "  Awaiting weekly finals | 2 under 6 hours, 1 overdue | archive score only 1",
            "    Week 0 | overdue | file 6+ hours after kickoff | need weekly only 0, both sources 1",
            "    Week 0 | under 6 hours | file after kickoff | need weekly only 1, both sources 0",
            "    Week 0 | under 6 hours | file at kickoff | need weekly only 0, both sources 1",
            "  Result freshness | Week 0 | 24-hour limit 2026-12-14T12:00:00+00:00 | 1 overdue, 2 under 6 hours",
            "  Oldest overdue kickoff | 2026-12-13T06:00:00+00:00 | need weekly only 0, both sources 1",
            "  Overdue games 24h+ since kickoff | 0 across all weeks",
            "  Next six-hour check | 2026-12-13T12:00:00.000001+00:00 | 1 due",
            "  Season weekly finals | 0 verified, 1 unverified",
            "    Missing entry, week mapping uncertain | 1 total | Week 0 (1)",
            "  Weekly score checks in next 24h | 5 games | 2 with weekly file over 24h at check if unchanged",
            "    2026-12-13T12:00:00.000001+00:00 | Week 0 | 1 due | kickoff reached | within 24h at check",
            "    2026-12-13T18:00:00+00:00 | Week 0 | 1 due | kickoff reached | within 24h at check",
            "    2026-12-13T19:00:00+00:00 | Week 0 | 1 due | upcoming kickoff | within 24h at check",
            "    2026-12-13T19:00:00+00:00 | Week 1 | 1 due | upcoming kickoff | over 24h at check",
            "    2026-12-13T20:00:00+00:00 | Week 1 | 1 due | upcoming kickoff | over 24h at check",
            "  Weekly kickoffs in past 24h | starts 4 | verified 0, unverified finals 1, awaiting weekly finals 3",
            "    2026-12-13T05:00:00+00:00 | Week 0 | Missing entry, week mapping uncertain 1",
            "    2026-12-13T06:00:00+00:00 | Week 0 | need weekly only 0, both sources 1 | "
            "overdue since 2026-12-13T12:00:00+00:00",
            "    2026-12-13T06:00:00.000001+00:00 | Week 0 | need weekly only 1, both sources 0 | "
            "check 2026-12-13T12:00:00.000001+00:00",
            "    2026-12-13T12:00:00+00:00 | Week 0 | need weekly only 0, both sources 1 | "
            "check 2026-12-13T18:00:00+00:00",
            "  Frozen cohort unavailable",
        ])
        data["weeklyListings"] = []
        with self.assertRaises(ValueError):
            coverage_lines("cfb", data, NOW)

    def test_board_only_overlap_requires_ordered_codes_and_exact_kickoff(self):
        tick = timedelta(microseconds=1)
        rows = {
            "1": dict(event(168), week=0),
            "2": dict(event(168), week=1),
            "3": dict(event(168), week=1, codes=["B", "A"]),
            "4": dict(event(168), week=1, time=event(168)["time"] + tick),
            "5": dict(event(169), week=1),
            "6": dict(event(None), week=1),
        }
        games = [game("1", 168), game("8", 168, False), game("7", 168, False),
                 game("9", 169, False)]
        games[1]["time"] = "2026-12-20T07:00:00-05:00"
        data = score_evidence(rows, {})
        audit = schedule_audit(rows, games, {"1", "7", "8", "9"}, NOW,
                               {"2": "Missing weekly team key", "3": "Other"})
        data["audit"].update(audit)
        data.update(games=games, generated=NOW.isoformat(), weeklyListings=[], undatedBoard=0)
        original = deepcopy(data)
        lines = schedule_coverage_lines("cfb", data, NOW)
        self.assertEqual([line for line in lines if "ID overlap" in line], [
            "  Possible ID overlap | next 7 days | groups 1, board-only IDs 2, weekly IDs 2",
            "  Possible ID overlap | later | groups 1, board-only IDs 1, weekly IDs 1",
        ])
        self.assertEqual((audit["matched"], audit["expected"], audit["onlyBoard"]), (1, 3, 2))
        first, second = audit["idOverlaps"]
        self.assertEqual(first, dict(time=game("1", 168)["time"], away="A", home="B",
                                     board=["7", "8"], weekly=["1", "2"]))
        self.assertEqual(second["weekly"], ["5"])
        self.assertEqual(original, data)
        for field, wrong in (("weekly", ["1", "3"]), ("board", ["8", "8"]),
                             ("time", second["time"]), ("home", "X")):
            bad = deepcopy(data)
            bad["audit"]["idOverlaps"][0][field] = wrong
            with self.subTest(field=field), self.assertRaises(ValueError):
                schedule_coverage_lines("cfb", bad, NOW)
        del data["audit"]["idOverlaps"]
        with self.assertRaises(ValueError):
            schedule_coverage_lines("cfb", data, NOW)

    def test_overdue_files_at_risk_include_hidden_weekly_starts_only(self):
        tick = timedelta(microseconds=1)
        updated = NOW - timedelta(hours=22)
        rows = {
            "past": dict(event(-6), week=0, generated=updated),
            "limit": dict(event(2), week=0, generated=updated),
            "late": dict(event(2), time=event(2)["time"] + tick, week=0, generated=updated),
            "end": dict(event(168), week=0, generated=updated),
            "later": dict(event(169), week=0, generated=updated),
            "other": dict(event(3), week=1, generated=updated),
        }
        data = score_evidence(rows, {"past": "Score recorded"})
        games = [dict(game("limit", 2), weeklyAt=updated.isoformat()), game("board", 2, False)]
        blocked = {"late": "Kickoffs differ", "end": "Unresolved teams", "other": "Unresolved teams"}
        audit = schedule_audit(rows, games, {"limit", "board"}, NOW, blocked)
        data["audit"].update(audit)
        data.update(forward=None, games=games, generated=NOW.isoformat(), weeklyListings=[], undatedBoard=0)
        lines = coverage_lines("cfb", data, NOW)
        self.assertEqual([s for s in lines if "Shared weekly file" in s], [
            "  Shared weekly file | Week 0 | 1 overdue | 3 starts in window | 2 over 24h at kickoff if unchanged",
        ])
        self.assertIn("    Schedule and overdue checks | Week 0 | 1 overdue | "
                      f"generated at or after {NOW.isoformat()}", lines)
        self.assertEqual(data["audit"]["verified"], 0)
        data["audit"]["inventory"]["weeks"][0]["overdue"] = 0
        with self.assertRaises(ValueError):
            schedule_coverage_lines("cfb", data, NOW)

    def test_unknown_kickoffs_reconcile_by_week_and_use_only_the_weekly_clock(self):
        limit = NOW - timedelta(days=1)
        rows = {
            "PRIVATE": dict(event(None), week=0, generated=limit),
            "OTHER": dict(event(None), week=4, generated=limit - timedelta(microseconds=1)),
            "THIRD": dict(event(None), week=4, generated=limit - timedelta(microseconds=1)),
        }
        data = score_evidence(rows, {})
        data["audit"].update(schedule_audit(rows, [], set(), NOW, {}))
        data.update(games=[], weeklyListings=[], generated=NOW.isoformat(), undatedBoard=5)
        self.assertEqual(schedule_coverage_lines("cfb", data, NOW), [
            "CFB next 7 days | no timed weekly starts | 0 board only | board age within 24 hours",
            "  Untimed across season | weekly 3, board 5",
            "  Unknown kickoff | Week 4 | 2 weekly games | over 24h | file limit 2026-12-13T11:59:59.999999+00:00",
            "  Unknown kickoff | Week 0 | 1 weekly game | within 24h | file limit 2026-12-13T12:00:00+00:00",
        ])
        for error in ("count", "swap", "future", "missing", "score", "bool"):
            bad = deepcopy(data)
            weeks = bad["audit"]["inventory"]["weeks"]
            if error == "count":
                bad["audit"]["undated"] += 1
            elif error == "swap":
                weeks[0]["undated"], weeks[1]["undated"] = 2, 1
            elif error == "future":
                weeks[0]["updated"] = (NOW + timedelta(microseconds=1)).isoformat()
            elif error == "missing":
                weeks.pop()
            elif error == "score":
                bad["weeklyV1"][0][-1] = "unverified"
            else:
                weeks[0]["undated"] = True
            with self.subTest(error=error), self.assertRaises(ValueError):
                schedule_coverage_lines("cfb", bad, NOW)

    def schedule_data(self):
        rows = {
            "first": dict(event(3), week=2),
            "second": dict(event(4), week=2),
            "third": dict(event(7), week=1, generated=NOW - timedelta(hours=18)),
        }
        games = [game(key, hours) for key, hours in zip(rows, (3, 4, 7))]
        games[-1]["weeklyAt"] = rows["third"]["generated"].isoformat()
        data = score_evidence(rows, {})
        data["audit"].update(schedule_audit(rows, games, set(rows), NOW, {}))
        data["games"] = games
        data.update(forward=None, generated=(NOW - timedelta(hours=21)).isoformat(),
                    weeklyListings=[], undatedBoard=0)
        return data

    def test_matched_limit_groups_by_earlier_file_before_kickoff(self):
        data = self.schedule_data()
        data["audit"]["starts"].reverse()

        def limits():
            return [s for s in coverage_lines("nfl", data, NOW) if "Next matched file limit" in s]

        # The first kickoff is exactly at the board limit. Only later games need it.
        self.assertEqual(limits(), [
            "  Next matched file limit | 2026-12-13T15:00:00+00:00 | 2 affected | weekly first 0, "
            "board first 2, both together 0 | first kickoff 2026-12-13T16:00:00+00:00"
        ])
        data["generated"] = event(-18)["time"].isoformat()
        self.assertEqual(limits(), [
            "  Next matched file limit | 2026-12-13T18:00:00+00:00 | 1 affected | weekly first 0, "
            "board first 0, both together 1 | first kickoff 2026-12-13T19:00:00+00:00"
        ])
        data["generated"] = NOW.isoformat()
        self.assertIn("weekly first 1, board first 0, both together 0", limits()[0])
        data["generated"] = (event(-24)["time"] - timedelta(microseconds=1)).isoformat()
        self.assertEqual(limits(), [])

    def test_matched_limit_skips_stale_and_unmatched_and_counts_each_tie_once(self):
        rows = {
            "pastlimit": dict(event(1), week=0, generated=event(-25)["time"]),
            "hidden": dict(event(2), week=1, generated=event(-23)["time"]),
            "together": dict(event(27), week=2, generated=event(-20)["time"]),
            "board": dict(event(5), week=3),
        }
        games = [dict(game(key, hours), weeklyAt=rows[key]["generated"].isoformat())
                 for key, hours in (("pastlimit", 1), ("together", 27), ("board", 5))]
        games.append(game("extra", 2, False))
        data = score_evidence(rows, {})
        data["audit"].update(schedule_audit(rows, games, {g["id"] for g in games}, NOW, {"hidden": "missing"}))
        data.update(games=games, generated=event(-20)["time"].isoformat(), weeklyListings=[], undatedBoard=0)
        self.assertIn(
            "  Next matched file limit | 2026-12-13T16:00:00+00:00 | 2 affected | weekly first 0, "
            "board first 1, both together 1 | first kickoff 2026-12-13T17:00:00+00:00",
            schedule_coverage_lines("cfb", data, NOW),
        )

    def test_next_refresh_uses_each_start_once_and_skips_unaffected_games(self):
        data = self.schedule_data()
        data["audit"]["starts"].reverse()

        def warnings():
            original = deepcopy(data)
            lines = schedule_coverage_lines("nfl", data, NOW)
            self.assertEqual(data, original)
            return [line for line in lines if "Next kickoff needing refresh" in line]

        # The board is exactly 24 hours old at the first kickoff.
        self.assertEqual(warnings(), [
            "  Next kickoff needing refresh | 2026-12-13T16:00:00+00:00 | weekly only 0, "
            "board only 1, both 0 | 2 affected in next 24 hours",
        ])
        data["generated"] = NOW.isoformat()
        self.assertEqual(warnings(), [
            "  Next kickoff needing refresh | 2026-12-13T19:00:00+00:00 | weekly only 1, "
            "board only 0, both 0 | 1 affected in next 24 hours",
        ])

    def test_next_refresh_counts_tied_sources_and_exact_day_boundary(self):
        older = NOW - timedelta(microseconds=1)
        rows = {
            "BOTH": dict(event(24), week=0, generated=older),
            "HIDDEN": dict(event(24), week=0, generated=older),
            "FRESH": dict(event(24), week=1),
            "LATER": dict(event(24), week=1, time=event(24)["time"] + timedelta(microseconds=1)),
        }
        games = [dict(game("BOTH", 24), weeklyAt=older.isoformat()), game("EXTRA", 24, False)]
        data = score_evidence(rows, {})
        blocked = {key: "unresolved" for key in ("HIDDEN", "FRESH", "LATER")}
        data["audit"].update(schedule_audit(rows, games, {"BOTH", "EXTRA"}, NOW, blocked))
        data.update(games=games, generated=older.isoformat(), weeklyListings=[], undatedBoard=0)
        self.assertIn(
            "  Next kickoff needing refresh | 2026-12-14T12:00:00+00:00 | weekly only 1, "
            "board only 1, both 1 | 3 affected in next 24 hours",
            schedule_coverage_lines("cfb", data, NOW),
        )

    def test_next_refresh_entry_counts_each_game_once_across_files(self):
        tick = timedelta(microseconds=1)
        first = event(24)["time"] + tick
        rows = {
            "MATCH": dict(event(24), week=0, time=first),
            "HIDDEN": dict(event(24), week=10, time=first),
            "LATER": dict(event(24), week=2, time=first + tick),
        }
        games = [dict(game("MATCH", 24), time=first.isoformat()),
                 dict(game("BOARD", 24, False), time=first.astimezone(timezone(timedelta(hours=-5))).isoformat()),
                 game("TODAY", 24, False)]
        data = score_evidence(rows, {})
        board_ids = {g["id"] for g in games} | {"HIDDEN"}
        data["audit"].update(schedule_audit(rows, games, board_ids, NOW,
                                             {"HIDDEN": "withheld", "LATER": "missing"}))
        data["audit"]["starts"].reverse()
        data["audit"].update(weeklyCount=len(rows), excludedBoard=[
            dict(id="HIDDEN", time=event(25)["time"].isoformat(), reason="withheld"),
        ])
        data.update(games=games, generated=(NOW - tick).isoformat(), weeklyListings=[], undatedBoard=0, conflicts=1)
        original = deepcopy(data)
        lines = schedule_coverage_lines("cfb", data, NOW)
        self.assertEqual([s for s in lines if "Next entry into 24h refresh plan" in s], [
            "  Next entry into 24h refresh plan | 2026-12-13T12:00:00.000001+00:00 | "
            "kickoff 2026-12-14T12:00:00.000001+00:00 | 3 starts | Board (2), Week 0 (1), Week 10 (1)"
        ])
        self.assertEqual([s for s in lines if "Refresh in next 24h" in s], [
            "  Refresh in next 24h | Board | 1 start | before 2026-12-14T12:00:00+00:00 | "
            "generated at or after 2026-12-13T12:00:00+00:00"
        ])
        self.assertEqual(data, original)
        self.assertFalse(any("Next entry into 24h refresh plan" in s
                             for s in schedule_coverage_lines("nfl", self.schedule_data(), NOW)))

    def test_refresh_windows_split_at_exact_day_and_keep_tied_kickoffs(self):
        # A file generated exactly at the first kickoff cannot cover that game pregame.
        tick = timedelta(microseconds=1)
        times = [49, 25, 1, 25, 168, 1]
        rows = {str(i): dict(event(h), week=0) for i, h in enumerate(times)}
        rows["late"] = dict(event(25), week=0, time=event(25)["time"] - tick)
        rows["other"] = dict(event(25), week=2)
        for row in rows.values():
            row["generated"] = NOW - timedelta(days=1)
        data = score_evidence(rows, {})
        games = [dict(game("other", 25), weeklyAt=rows["other"]["generated"].isoformat())]
        data["audit"].update(schedule_audit(rows, games, {"other"}, NOW,
                                             {k: "withheld" for k in rows if k != "other"}))
        data.update(games=games, weeklyListings=[], generated=NOW.isoformat(), undatedBoard=0)
        original = deepcopy(data)
        for league in ("nfl", "cfb"):
            lines = schedule_coverage_lines(league, data, NOW)
            windows = [s for s in lines if "Later refresh window" in s]
            self.assertEqual([s for s in lines if "Split schedule" in s], [
                f"    Split schedule | Week 0 | first 2 generated at or after {event(-23)['time'].isoformat()} "
                f"and obtained before {event(1)['time'].isoformat()} | remaining 1 generated at or after "
                f"{(event(1)['time'] - tick).isoformat()} and obtained before {(event(25)['time'] - tick).isoformat()}"
            ])
            self.assertEqual(windows, [
                f"  Later refresh window | {source} | {count} {noun}, {today} in next 24h | "
                f"generated at or after {minimum.isoformat()} | obtain before {event(first)['time'].isoformat()}"
                for source, count, noun, today, minimum, first in (
                    ("Week 0", 3, "starts", 2, event(1)["time"] - tick, 1),
                    ("Board", 1, "start", 0, event(1)["time"], 25),
                    ("Week 0", 2, "starts", 0, event(1)["time"], 25),
                    ("Week 2", 1, "start", 0, event(1)["time"], 25),
                    ("Week 0", 1, "start", 0, event(25)["time"], 49),
                    ("Week 0", 1, "start", 0, event(144)["time"], 168),
                )
            ])
        self.assertEqual(data, original)

    def test_refresh_window_split_balances_remaining_time_and_keeps_ties(self):
        def at(h):
            return NOW + timedelta(hours=h)

        times = [at(h) for h in (25, 28, 28, 45, 45, 48)]
        self.assertEqual(_refresh_split(times, NOW), 3)
        self.assertIsNone(_refresh_split([at(25), at(25)], NOW))
        # With two equal bottlenecks prefer the later second deadline.
        self.assertEqual(_refresh_split([at(25), at(31), at(37)], NOW), 2)
        tick = timedelta(microseconds=1)
        almost = [at(25), at(31) + tick, at(37)]
        self.assertEqual(_refresh_split(almost, NOW), 1)
        # Only two hours remain before the first game. Neither option can
        # recover the elapsed time, so keep more room for the second file.
        self.assertEqual(_refresh_split(almost, at(23)), 2)
        checks = {0: [at(25), at(25), at(31), at(45) - tick, at(45), at(46)],
                  1: [at(41)]}
        deadlines = {(NOW, 0): times[::-1], (NOW, None): times}
        before = deepcopy((deadlines, checks))
        lines = list(_later_refresh_lines(deadlines, NOW, checks))
        self.assertEqual([s for s in lines if "Split schedule" in s], [
            f"    Split schedule | {file} | first 3 generated at or after {at(4).isoformat()} "
            f"and obtained before {at(25).isoformat()} | remaining 3 generated at or after "
            f"{at(24).isoformat()} and obtained before {at(45).isoformat()}"
            for file in ("Board", "Week 0")
        ])
        self.assertEqual([s for s in lines if "Split weekly" in s], [
            f"    Split weekly checks | Week 0 | 4 from first deadline to before second | "
            f"combined generation minimum {(at(45)-tick).isoformat()}",
            f"    Split weekly deadline | Week 0 | 1 due at {at(45).isoformat()} | separate score review required",
        ])
        self.assertEqual((deadlines, checks), before)

    def test_later_refresh_warns_when_schedule_minimum_misses_same_week_score_checks(self):
        # Hour 6 covers the last kickoff at hour 30. Collect before hour 22.
        tick = timedelta(microseconds=1)
        rows = {str(i): dict(event(h), week=0) for i, h in enumerate(
            [0, 1, 14, 14, 16, 16, 22, 30, None]
        )}
        rows["before"] = dict(event(16), week=0, time=event(16)["time"] - tick)
        rows["after"] = dict(event(16), week=0, time=event(16)["time"] + tick)
        rows["other"] = dict(event(14), week=1)
        for row in rows.values():
            row["generated"] = event(-3)["time"]
        data = score_evidence(rows, {})
        games = [dict(game("7", 30), weeklyAt=rows["7"]["generated"].isoformat())]
        data["audit"].update(schedule_audit(rows, games, {"7"}, NOW,
                                             {k: "withheld" for k in rows if k != "7"}))
        data.update(games=games, weeklyListings=[], generated=NOW.isoformat(), undatedBoard=0)
        original = deepcopy(data)
        for league in ("nfl", "cfb"):
            lines = schedule_coverage_lines(league, data, NOW)
            self.assertEqual([s for s in lines if "Later weekly" in s], [
                "    Later weekly checks | Week 0 | 4 after schedule minimum | "
                "first 2026-12-13T19:00:00+00:00 | combined generation minimum "
                "2026-12-14T09:59:59.999999+00:00 | obtain before 2026-12-14T10:00:00+00:00",
                "    Later weekly deadline | Week 0 | 2 due at 2026-12-14T10:00:00+00:00 | "
                "separate score review required",
            ])
        self.assertEqual(data, original)

    def test_identical_weekly_file_tracks_schedule_minimum_without_refreshing(self):
        data = self.schedule_data()
        audit = data["audit"]
        audit["boardCommittedAt"] = audit["scheduleCommittedAt"] = NOW.isoformat()
        original = schedule_coverage_lines("nfl", data, NOW)
        comparison = dict(previous="a"*10, same=1, newer=1, added=0, conflicts=[],
                          identicalFiles=dict(previous=event(-18)["time"].isoformat(), weeks=[1]))
        audit["scheduleComparison"] = comparison
        lines = schedule_coverage_lines("nfl", data, NOW)
        extra = [s for s in lines if "Identical weekly file" in s]
        self.assertEqual(len(extra), 1)
        self.assertIn("Week 1", extra[0])
        self.assertIn(event(-18)["time"].isoformat(), extra[0])
        self.assertEqual([s for s in lines if s not in extra], original)

    def test_schedule_commit_does_not_refresh_weekly_or_board_files(self):
        data = self.schedule_data()
        audit = data["audit"]
        def notices():
            return [s for s in schedule_coverage_lines("nfl", data, NOW) if "Commit reached" in s]
        self.assertEqual(notices(), [])
        audit["scheduleCommittedAt"] = NOW.isoformat()
        minimum = event(-17)["time"]
        audit["boardCommittedAt"] = (minimum - timedelta(seconds=1)).isoformat()
        self.assertEqual(len(notices()), 1)
        self.assertIn("Week 1", notices()[0])
        self.assertIn(event(-18)["time"].isoformat(), notices()[0])
        audit["boardCommittedAt"] = minimum.isoformat()
        self.assertEqual(len(notices()), 2)
        self.assertIn("Board", notices()[0])
        self.assertIn(event(-21)["time"].isoformat(), notices()[0])
        data["generated"] = minimum.isoformat()
        self.assertEqual(len(notices()), 1)
        for invalid in ("private", event(1)["time"].isoformat(), event(-1)["time"].isoformat()):
            audit["scheduleCommittedAt"] = invalid
            with self.assertRaises(ValueError):
                notices()

    def test_refresh_by_file_uses_first_affected_start_and_covers_the_last(self):
        data = self.schedule_data()
        data["audit"]["starts"].reverse()
        original = deepcopy(data)
        # The first game is exactly at the board age limit. The second
        # needs the board, and the third needs both the board and Week 1.
        lines = coverage_lines("nfl", data, NOW)
        self.assertEqual([s for s in lines if "Refresh in next 24h" in s], [
            "  Refresh in next 24h | Board | 2 starts | before 2026-12-13T16:00:00+00:00 | "
            "generated at or after 2026-12-12T19:00:00+00:00",
            "  Refresh in next 24h | Week 1 | 1 start | before 2026-12-13T19:00:00+00:00 | "
            "generated at or after 2026-12-12T19:00:00+00:00",
        ])
        self.assertEqual(data, original)
        # A newer copy that covers the earlier kickoff can still expire
        # before the last one. Exactly at the requested time is sufficient.
        for delta, expected in ((timedelta(microseconds=1), 1), (timedelta(), 0)):
            data["generated"] = (event(-17)["time"] - delta).isoformat()
            lines = schedule_coverage_lines("nfl", data, NOW)
            self.assertEqual(sum("Refresh in next 24h | Board" in s for s in lines), expected)

    def test_refresh_score_checks_strictly_before_first_affected_start(self):
        tick = timedelta(microseconds=1)
        # The file is recent through hour 1. Earlier, still-fresh starts can
        # have a score check before the first affected kickoff at hour 7.
        updated = NOW - timedelta(hours=23) + tick
        rows = {
            "overdue": event(-6), "first": event(-5), "tie": event(-5),
            "unconfirmed": event(None),
            "before": dict(event(1), time=event(1)["time"] - tick),
            "exact": event(1), "after": dict(event(1), time=event(1)["time"] + tick),
            "deadline": event(7), "later": event(9),
            "unrelated": dict(event(-4), week=1),
        }
        for row in rows.values():
            row.setdefault("week", 0)
            row["generated"] = updated
        data = score_evidence(rows, {})
        blocked = {gid: "Unresolved teams" for gid in rows}
        data["audit"].update(schedule_audit(rows, [], set(), NOW, blocked))
        data.update(games=[], generated=updated.isoformat(), weeklyListings=[], undatedBoard=0)
        for league in ("nfl", "cfb"):
            lines = schedule_coverage_lines(league, data, NOW)
            self.assertEqual([line for line in lines if "Score checks before refresh deadline" in line], [
                "    Score checks before refresh deadline | Week 0 | 3 after build | "
                "next 2026-12-13T13:00:00+00:00 (2) | last 2026-12-13T18:59:59.999999+00:00"
            ])
            self.assertTrue(any("Schedule and overdue checks | Week 0 | 1 overdue" in line for line in lines))

            self.assertIn("    Combined file window | Week 0 | 4 checks including overdue | "
                          "generated at or after 2026-12-13T18:59:59.999999+00:00 | "
                          "obtain before 2026-12-13T19:00:00+00:00", lines)
            self.assertIn("    Separate score checks in next 24h | Week 0 | 4 games | "
                          "first 2026-12-13T19:00:00+00:00 (1) | at refresh deadline", lines)

    def test_refresh_score_follow_up_counts_ties_and_exact_day_only(self):
        tick = timedelta(microseconds=1)
        # The Week 0 schedule needs a replacement by hour 3. A file
        # collected before then cannot include any of its six-hour checks.
        rows = {
            "first": event(3), "tie": event(3),
            "boundary": event(18), "later": dict(event(18), time=event(18)["time"] + tick),
            "unknown": event(None), "other": dict(event(19), week=2),
        }
        for row in rows.values():
            row.setdefault("week", 0)
            row["generated"] = NOW - timedelta(hours=23)
        data = score_evidence(rows, {})
        blocked = {gid: "Unresolved teams" for gid in rows}
        board = [game("board", 3, False)]
        data["audit"].update(schedule_audit(rows, board, {"board"}, NOW, blocked))
        data.update(games=board, generated=event(-23)["time"].isoformat(), weeklyListings=[], undatedBoard=0)
        before = deepcopy(data)
        lines = schedule_coverage_lines("cfb", data, NOW)
        self.assertEqual([s for s in lines if "Separate score checks" in s], [
            "    Separate score checks in next 24h | Week 0 | 3 games | "
            "first 2026-12-13T21:00:00+00:00 (2)"
        ])
        self.assertFalse(any("Combined file window" in s for s in lines))
        self.assertNotIn("boundary", str(lines))
        self.assertEqual(data, before)

    def test_shared_refresh_combines_schedule_and_overdue_checks_by_week(self):
        tick = timedelta(microseconds=1)
        updated = NOW - timedelta(hours=23)
        for offset in (-tick, timedelta(), tick):
            # Week 0 needs a file by hour 2 that lasts to hour 20. The
            # latest six-hour check falls just around that schedule minimum.
            rows = {
                "old": dict(event(-18), week=0),
                "latest": dict(event(-10), week=0, time=event(-10)["time"] + offset),
                "early": dict(event(-6), week=0, time=event(-6)["time"] + tick),
                "untimed": dict(event(None), week=0),
                "first": dict(event(2), week=0),
                "last": dict(event(20), week=0),
                "later": dict(event(24), week=0, time=event(24)["time"] + tick),
                "other": dict(event(-6), week=1),
                "fresh": dict(event(1), week=1),
                "separate": dict(event(10), week=2),
            }
            for row in rows.values():
                row["generated"] = updated
            data = score_evidence(rows, {"old": "Score recorded"})
            blocked = {gid: "Unresolved teams" for gid in rows}
            data["audit"].update(schedule_audit(rows, [], set(), NOW, blocked))
            data.update(games=[], generated=updated.isoformat(), weeklyListings=[], undatedBoard=0)
            original = deepcopy(data)
            lines = schedule_coverage_lines("cfb", data, NOW)
            self.assertIn("  Refresh in next 24h | Week 0 | 2 starts | before 2026-12-13T14:00:00+00:00 | "
                          "generated at or after 2026-12-13T08:00:00+00:00", lines)
            target = event(-4)["time"] + max(offset, timedelta())
            combined = [line for line in lines if "Schedule and overdue checks" in line]
            self.assertEqual(combined, [f"    Schedule and overdue checks | Week 0 | 2 overdue | "
                                        f"generated at or after {target.isoformat()}"])
            self.assertIn("    Combined file window | Week 0 | 3 checks including overdue | "
                          "generated at or after 2026-12-13T12:00:00.000001+00:00 | "
                          "obtain before 2026-12-13T14:00:00+00:00", lines)
            self.assertEqual(data, original)

    def test_refresh_by_file_keeps_weeks_separate_and_omits_later_starts(self):
        tick = timedelta(microseconds=1)
        old = NOW - timedelta(days=2)
        rows = {
            "a": dict(event(24), week=10, generated=old),
            "b": dict(event(24), week=0, generated=old),
            "c": dict(event(24), week=0, generated=old),
            "d": dict(event(24), week=0, generated=old, time=event(24)["time"] + tick),
            "e": dict(event(24), week=1),
        }
        data = score_evidence(rows, {})
        games = [game("board", 24, False), game("later", 25, False)]
        data["audit"].update(schedule_audit(rows, games, {"board", "later"}, NOW,
                                             {gid: "Unresolved teams" for gid in rows}))
        data.update(games=games, generated=old.isoformat(), weeklyListings=[], undatedBoard=0)
        lines = schedule_coverage_lines("cfb", data, NOW)
        timing = " | before 2026-12-14T12:00:00+00:00 | generated at or after 2026-12-13T12:00:00+00:00"
        self.assertEqual([s for s in lines if "Refresh in next 24h" in s], [
            "  Refresh in next 24h | Board | 1 start" + timing,
            "  Refresh in next 24h | Week 0 | 2 starts" + timing,
            "  Refresh in next 24h | Week 10 | 1 start" + timing,
        ])

    def test_unmatched_kickoffs_group_ties_and_include_the_24_hour_boundary(self):
        self.assertFalse(any("unmatched kickoff" in line.lower()
                             for line in schedule_coverage_lines("nfl", self.schedule_data(), NOW)))
        rows = {
            "MATCH": dict(event(1), week=1),
            "LIST": dict(event(24), week=1),
            "HIDE": dict(event(24), week=1),
            "AFTER": dict(event(24), week=1, time=NOW + timedelta(days=1, microseconds=1)),
        }
        games = [game("MATCH", 1), game("BOARD", 24, matched=False)]
        games[1]["time"] = "2026-12-14T07:00:00-05:00"
        data = score_evidence(rows, {})
        data["audit"].update(schedule_audit(rows, games, {"MATCH", "BOARD"}, NOW,
                                            {"HIDE": "unresolved", "AFTER": "unresolved"}))
        data["audit"]["starts"].reverse()
        data.update(games=games, generated=NOW.isoformat(), undatedBoard=0,
                    weeklyListings=[dict(id="LIST", time=rows["LIST"]["time"].isoformat(),
                                         weeklyAt=NOW.isoformat(), codes=["A", "B"], scheduleOnly=True)])
        lines = schedule_coverage_lines("cfb", data, NOW)
        self.assertEqual([line for line in lines if "unmatched kickoff" in line.lower()], [
            "  Next unmatched kickoff | 2026-12-14T12:00:00+00:00 | schedule only 1, hidden 1, board only 1",
            "  Unmatched kickoffs in next 24 hours | schedule only 1, hidden 1, board only 1",
        ])

        def ages():
            return [line for line in schedule_coverage_lines("cfb", data, NOW)
                    if "Unmatched file age" in line]

        self.assertEqual(ages(), [
            "  Unmatched file age | schedule only · weekly | within 24h at kickoff 1, expiring before kickoff 0, stale at build 0",
            "  Unmatched file age | hidden · weekly | within 24h at kickoff 1, expiring before kickoff 1, stale at build 0",
            "  Unmatched file age | board only · board | within 24h at kickoff 1, expiring before kickoff 0, stale at build 0",
        ])
        weekly = ages()[:2]
        data["generated"] = (NOW - timedelta(days=1)).isoformat()
        self.assertTrue(ages()[-1].endswith("expiring before kickoff 1, stale at build 0"))
        data["generated"] = (NOW - timedelta(days=1, microseconds=1)).isoformat()
        self.assertTrue(ages()[-1].endswith("expiring before kickoff 0, stale at build 1"))
        self.assertEqual(ages()[:2], weekly)
        self.assertNotIn("Unmatched file age", str(schedule_coverage_lines("nfl", self.schedule_data(), NOW)))

    def test_visible_matchups_reconcile_by_identity_not_totals(self):
        for change in ("duplicate", "missing", "codes", "kickoff", "clock", "wrong source",
                       "audit codes", "audit status", "audit reason", "hidden", "window"):
            data = self.schedule_data()
            card = data["games"][0]
            audit = data["audit"]
            row = audit["starts"][0]
            if change == "duplicate":
                data["games"][1] = card
            elif change == "missing":
                data["games"].pop()
            elif change == "codes":
                card["codes"].reverse()
            elif change == "kickoff":
                card["time"] = (NOW + timedelta(hours=3, microseconds=1)).isoformat()
            elif change == "clock":
                card["weeklyAt"] = (NOW - timedelta(microseconds=1)).isoformat()
            elif change == "wrong source":
                card["matched"] = False
            elif change == "audit codes":
                row["away"], row["home"] = row["home"], row["away"]
            elif change == "audit status":
                row["status"] = "Absent"
                audit["matched"] -= 1
                data["weeklyListings"].append(dict(card, scheduleOnly=True))
            elif change == "audit reason":
                row["reason"] = "Schedule only"
            elif change == "hidden":
                row["hidden"] = True
                audit["matched"] -= 1
                audit["hidden"] += 1
            else:
                audit["end"] = (NOW + timedelta(days=7, microseconds=1)).isoformat()
            with self.subTest(change=change), self.assertRaises(ValueError):
                schedule_coverage_lines("nfl", data, NOW)

    def test_schedule_only_card_cannot_replace_another_matchup(self):
        data = self.schedule_data()
        card = data["games"].pop(0)
        card.pop("matched")
        card["scheduleOnly"] = True
        data["weeklyListings"].append(card)
        audit = data["audit"]
        audit["starts"][0].update(status="Absent", reason="Schedule only")
        audit["absent"] += 1
        audit["matched"] -= 1
        schedule_coverage_lines("nfl", data, NOW)
        for patch in (dict(id="second"), dict(id="missing"), dict(codes=["B", "A"]),
                      dict(weeklyAt=event(-1)["time"].isoformat()), dict(scheduleOnly=False)):
            data["weeklyListings"] = [dict(card, **patch)]
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                schedule_coverage_lines("nfl", data, NOW)

    def test_entry_preview_checks_matched_board_and_weekly_clocks_separately(self):
        data = self.schedule_data()
        tick = timedelta(microseconds=1)
        first = NOW + timedelta(days=7, hours=3)
        starts = [first, first + tick, NOW + timedelta(days=8), NOW + timedelta(days=8) + tick]
        for index, start in enumerate(starts):
            gid = f"synthetic-{index}"
            data["weeklyV1"].append([gid, 1, "A", "B", start.isoformat(), None])
            if index != 2:
                card = dict(game(gid, 171), time=start.isoformat(),
                            weeklyAt=(NOW - timedelta(hours=18)).isoformat())
                data["games"].append(card)
        data["games"].append(game("college-only", 172, matched=False))
        lines = schedule_coverage_lines("cfb", data, NOW)
        self.assertIn("3 of 3 weekly starts matched", lines[0])
        self.assertEqual([line for line in lines if "window entries" in line], [
            "  7-day window entries in next 24 hours | Week 1 | first 2026-12-13T15:00:00+00:00 | "
            "2 of 3 matched now, 0 excluded | stale at entry if unchanged | weekly 1, matched board 1"
        ])
        self.assertNotIn("synthetic", str(lines))
        for week, score in ((True, None), (9, None), (1, [7, 3])):
            broken = deepcopy(data)
            row = broken["weeklyV1"][-2]
            row[1], row[-1] = week, score
            with self.subTest(week=week, score=score), self.assertRaises(ValueError):
                schedule_coverage_lines("cfb", broken, NOW)

    def test_schedule_only_endpoint_and_later_board_membership(self):
        data = self.schedule_data()
        end = NOW + timedelta(days=7)
        later = end + timedelta(microseconds=1)
        data["weeklyV1"].append(["later", 2, "A", "B", later.isoformat(), None])
        card = dict(game("later", 168), time=later.isoformat())
        data["games"].append(card)
        schedule_coverage_lines("nfl", data, NOW)
        card["codes"] = ["B", "A"]
        with self.assertRaises(ValueError):
            schedule_coverage_lines("nfl", data, NOW)
        data["games"].pop()
        data["weeklyListings"].append(dict(card, codes=["A", "B"], scheduleOnly=True))
        with self.assertRaises(ValueError):
            schedule_coverage_lines("nfl", data, NOW)

    def test_college_board_only_cannot_hide_a_later_weekly_listing(self):
        card = game("one", 4, matched=False)
        audit = schedule_audit({}, [card], {"one"}, NOW, {})
        data = dict(audit=audit, games=[card], weeklyV1=[], generated=NOW.isoformat(),
                    weeklyListings=[], undatedBoard=0)
        schedule_coverage_lines("cfb", data, NOW)
        with self.assertRaises(ValueError):
            schedule_coverage_lines("nfl", data, NOW)
        card["weeklyAt"] = NOW.isoformat()
        with self.assertRaises(ValueError):
            schedule_coverage_lines("cfb", data, NOW)
        card["weeklyAt"] = None
        for kickoff in (None, event(169)["time"].isoformat()):
            data["weeklyV1"] = [["one", 2, "A", "B", kickoff, None]]
            with self.subTest(kickoff=kickoff), self.assertRaises(ValueError):
                schedule_coverage_lines("cfb", data, NOW)

    def test_matched_file_age_counts_each_game_once_across_sources(self):
        data = self.schedule_data()
        tick = timedelta(microseconds=1)

        def breakdown():
            return [s for s in schedule_coverage_lines("nfl", data, NOW) if "  Matched at " in s]

        self.assertEqual(breakdown(), [
            "  Matched at build | both within 24h 3 | over 24h · weekly only 0, board only 0, both 0",
            "  Matched at kickoff if unchanged | both within 24h 1 | over 24h · weekly only 0, board only 1, both 1",
        ])
        data["generated"] = (NOW - timedelta(hours=17)).isoformat()
        self.assertIn("both within 24h 2 | over 24h · weekly only 1, board only 0, both 0", breakdown()[1])
        updated = (NOW - timedelta(days=1) - tick).isoformat()
        data["games"][-1]["weeklyAt"] = updated
        data["audit"]["starts"][-1]["weeklyAt"] = updated
        next(w for w in data["audit"]["inventory"]["weeks"] if w["week"] == 1)["updated"] = updated
        data["generated"] = (NOW - timedelta(days=1)).isoformat()
        self.assertIn("both within 24h 2 | over 24h · weekly only 1, board only 0, both 0", breakdown()[0])
        data["generated"] = updated
        self.assertEqual(breakdown(), [
            "  Matched at build | both within 24h 0 | over 24h · weekly only 0, board only 2, both 1",
            "  Matched at kickoff if unchanged | both within 24h 0 | over 24h · weekly only 0, board only 2, both 1",
        ])

    def test_only_files_that_age_out_before_kickoff_are_due(self):
        data = self.schedule_data()

        def freshness():
            return [line for line in coverage_lines("nfl", data, NOW)
                    if "Schedule freshness" in line]

        # The first kickoff is exactly at the board limit. Week 2 stays recent.
        self.assertEqual(freshness(), [
            "  Schedule freshness | Board | 24-hour limit 2026-12-13T15:00:00+00:00 | 2 starts affected",
            "  Schedule freshness | Week 1 | 24-hour limit 2026-12-13T18:00:00+00:00 | 1 start affected",
        ])
        data["generated"] = (NOW - timedelta(hours=18) + timedelta(microseconds=1)).isoformat()
        self.assertEqual(freshness(), [
            "  Schedule freshness | Week 1 | 24-hour limit 2026-12-13T18:00:00+00:00 | 1 start affected",
            "  Schedule freshness | Board | 24-hour limit 2026-12-13T18:00:00.000001+00:00 | 1 start affected",
        ])
        data["generated"] = (NOW - timedelta(days=1, microseconds=1)).isoformat()
        self.assertEqual(freshness()[0], "  Schedule freshness | Board | already stale | 3 starts affected")

    def test_weekly_file_at_24_hours_at_kickoff_stays_current(self):
        data = self.schedule_data()
        # Week 1 has one kickoff in seven hours.
        updated = event(-17)["time"].isoformat()
        data["audit"]["starts"][-1]["weeklyAt"] = updated
        data["games"][-1]["weeklyAt"] = updated
        next(w for w in data["audit"]["inventory"]["weeks"] if w["week"] == 1)["updated"] = updated
        self.assertFalse(any("Schedule freshness | Week 1" in line
                             for line in coverage_lines("nfl", data, NOW)))

    def test_schedule_freshness_rejects_inconsistent_evidence(self):
        for field, value in [
            ("id", "second"), ("time", event(4)["time"].isoformat()),
            ("weeklyAt", (NOW - timedelta(seconds=1)).isoformat()),
            ("weeklyAt", (NOW + timedelta(seconds=1)).isoformat()),
        ]:
            data = self.schedule_data()
            data["audit"]["starts"][0][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                coverage_lines("nfl", data, NOW)
        data = self.schedule_data()
        data["generated"] = (NOW + timedelta(seconds=1)).isoformat()
        with self.assertRaises(ValueError):
            coverage_lines("nfl", data, NOW)

    def test_board_only_uses_no_weekly_clock_and_cannot_repeat(self):
        games = [game("one", 25, matched=False), game("two", 24, matched=False)]
        audit = schedule_audit({}, games, set(), NOW, {})
        audit.update(verified=0, gaps=[])
        data = dict(audit=audit, games=games, forward=None, weeklyV1=[], generated=NOW.isoformat(),
                    weeklyListings=[], undatedBoard=0)
        self.assertEqual(coverage_lines("cfb", data, NOW)[1],
                         "  Schedule freshness | Board | 24-hour limit 2026-12-14T12:00:00+00:00 | 1 start affected")
        audit["starts"][0]["id"] = audit["starts"][1]["id"]
        with self.assertRaises(ValueError):
            coverage_lines("cfb", data, NOW)

    def test_empty_window_does_not_claim_full_coverage(self):
        audit = schedule_audit({}, [], set(), NOW, {})
        audit.update(verified=0, gaps=[])
        data = dict(audit=audit, games=[], forward=None, weeklyV1=[],
                    generated=(NOW - timedelta(days=1, microseconds=1)).isoformat(),
                    weeklyListings=[], undatedBoard=0)
        self.assertFalse(any("Matched at " in s for s in coverage_lines("nfl", data, NOW)))
        self.assertEqual(coverage_lines("nfl", data, NOW)[0],
                         "NFL next 7 days | no timed weekly starts | 0 board only | board age over 24 hours")


class RecentResults(unittest.TestCase):
    def test_pending_forecast_reconciles_only_exact_unscored_recent_games(self):
        rows = {"private": event(-6), "second": event(-6), "other": event(-6),
                "early": event(-1), "future": event(1), "old": event(-24), "final": event(-6, [14, 21])}
        for row in rows.values():
            row["week"] = 1
        data = score_evidence(rows, {"private": "No score", "second": "Score recorded",
                                     "other": "Reconstructed archive", "early": "No score"})
        baseline = recent_result_lines(data, NOW)
        labels = {"private": "Earlier live match", "second": "Earlier live match", "early": "Flagged freeze"}
        data["audit"]["pendingForecasts"] = labels
        lines = recent_result_lines(data, NOW)
        self.assertEqual(lines[0], baseline[0])
        self.assertIn("Ungraded forecast checks · Earlier live match 2", lines[1])
        self.assertIn("Ungraded forecast checks · Flagged freeze 1", lines[2])
        self.assertNotIn("private", str(lines))
        for invalid in (None, {}, dict(labels, private="secret"), dict(labels, early=True),
                        *(dict(labels, **{key: "Missing freeze"}) for key in ("future", "old", "other", "final"))):
            data["audit"]["pendingForecasts"] = invalid
            with self.assertRaises(ValueError):
                recent_result_lines(data, NOW)

    def test_pending_forecast_older_groups_keep_week_and_evidence_separate(self):
        tick = timedelta(microseconds=1)
        rows = {"private": event(-24), "recorded": event(-24), "other": event(-40),
                "legacy": event(-27), "recent": dict(event(-24), time=NOW - timedelta(days=1) + tick)}
        for gid, row in rows.items():
            row["week"] = 3 if gid == "other" else 0
        data = score_evidence(rows, {"private": "No score", "recorded": "Score recorded", "other": "No score",
                                     "legacy": "Reconstructed archive", "recent": "Incomplete score"})
        baseline = recent_result_lines(data, NOW)
        labels = {"private": "Flagged freeze", "recorded": "Flagged freeze",
                  "other": "Earlier live match", "recent": "Missing freeze"}
        data["audit"]["pendingForecasts"] = labels
        lines = recent_result_lines(data, NOW)
        self.assertEqual(lines[0], baseline[0])
        self.assertIn("Ungraded forecast checks · Missing freeze 1", lines[1])
        self.assertEqual(lines[2:], [
            "  Ungraded forecasts 24h+ | Week 0 | need weekly only | Flagged freeze 1",
            "  Ungraded forecasts 24h+ | Week 0 | need both sources | Flagged freeze 1",
            "  Ungraded forecasts 24h+ | Week 3 | need both sources | Earlier live match 1",
        ])
        self.assertNotIn("private", str(lines))
        for bad in (dict(labels, private="private"), dict(labels, legacy="Flagged freeze"),
                    {k:v for k,v in labels.items() if k != "other"}):
            data["audit"]["pendingForecasts"] = bad
            with self.assertRaises(ValueError):
                recent_result_lines(data, NOW)

    def test_recent_groups_separate_weeks_and_keep_exact_instants(self):
        tick = timedelta(microseconds=1)
        rows = {
            "old": dict(event(-24), week=1),
            "edge": dict(event(-24), time=NOW - timedelta(days=1) + tick, week=1),
            "late": dict(event(-6), week=1),
            "also-late": dict(event(-6), week=1),
            "second-week": dict(event(-6), week=2),
            "early": dict(event(-6), time=NOW - timedelta(hours=6) + tick, week=1),
            "now": dict(event(0), week=1),
            "future": dict(event(0), time=NOW + tick, week=1),
            "unknown": dict(event(None), week=1),
        }
        data = score_evidence(rows, {"late": "Score recorded", "early": "Reconstructed archive"})
        expected = [
            "  Weekly kickoffs in past 24h | starts 6 | verified 0, unverified finals 0, awaiting weekly finals 6",
            "    2026-12-12T12:00:00.000001+00:00 | Week 1 | need weekly only 0, both sources 1 | "
            "overdue since 2026-12-12T18:00:00.000001+00:00",
            "    2026-12-13T06:00:00+00:00 | Week 1 | need weekly only 1, both sources 1 | "
            "overdue since 2026-12-13T12:00:00+00:00",
            "    2026-12-13T06:00:00+00:00 | Week 2 | need weekly only 0, both sources 1 | "
            "overdue since 2026-12-13T12:00:00+00:00",
            "    2026-12-13T06:00:00.000001+00:00 | Week 1 | need weekly only 0, both sources 1 | "
            "check 2026-12-13T12:00:00.000001+00:00",
            "    2026-12-13T12:00:00+00:00 | Week 1 | need weekly only 0, both sources 1 | "
            "check 2026-12-13T18:00:00+00:00",
        ]
        self.assertEqual(recent_result_lines(data, NOW), expected)
        data["weeklyV1"].reverse()
        self.assertEqual(recent_result_lines(data, NOW), expected)
        self.assertEqual(recent_result_lines(score_evidence({"old": rows["old"]}, {}), NOW), [])

    def test_aging_out_keeps_the_season_warning(self):
        rows = {"missing": dict(event(-24), week=1)}
        data = score_evidence(rows, {"missing": "Score recorded"})
        self.assertEqual(recent_result_lines(data, NOW), [])
        self.assertIn("1 overdue | archive score only 1", result_coverage_lines(data, NOW)[0])

    def test_private_labels_and_mismatched_evidence_cannot_enter_summary(self):
        rows = {"pending": dict(event(-1), week=2), "final": dict(event(-8, [0, 7]), week=2)}
        for key, value in [("archive", "private label"), ("time", NOW.isoformat()), ("overdue", True)]:
            data = score_evidence(rows, {})
            data["notebookChecks"]["pending"][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                recent_result_lines(data, NOW)
        for key, value in [("archive", "private label"), ("week", 1), ("away", "C")]:
            data = score_evidence(rows, {})
            data["audit"]["gaps"][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                recent_result_lines(data, NOW)

    def test_score_arrival_stops_deadline_only_for_affected_game(self):
        rows = {key: dict(event(-7), week=2) for key in ("private-id", "other")}
        labels = {"private-id": "Score recorded"}
        before = score_evidence(rows, labels)
        self.assertIn("need weekly only 1, both sources 1", recent_result_lines(before, NOW)[1])
        rows["private-id"]["score"] = [99, 88]
        data = score_evidence(rows, labels)
        next(gap for gap in data["audit"]["gaps"] if gap["final"])["reason"] = "Score conflict"
        self.assertEqual(recent_result_lines(data, NOW)[1],
                         "    2026-12-13T05:00:00+00:00 | Week 2 | Score conflict 1 | "
                         "need weekly only 0, both sources 1 | overdue since 2026-12-13T11:00:00+00:00")
        rows["other"]["score"] = [0, 0]
        data = score_evidence(rows, {})
        lines = recent_result_lines(data, NOW)
        self.assertIn("unverified finals 2", lines[0])
        self.assertIn("Missing entry, week mapping uncertain 2", lines[1])
        self.assertNotIn("overdue", lines[1])
        self.assertNotIn("private", str(lines))
        self.assertNotIn("99", str(lines))


class ResultCoverage(unittest.TestCase):
    def test_unverified_finals_split_by_archive_evidence(self):
        cases = [
            (3, "Score recorded", None),
            (1, "Score recorded", None),
            (3, "Score recorded", None),
            (2, "Invalid score", None),
            (4, "No score", None),
            (4, "Results unavailable", None),
            (5, "Incomplete score", None),
            (6, "Reconstructed archive", None),
            (7, "Ambiguous event identity", None),
            (8, "Different kickoff or teams", None),
            (9, "Unresolved team codes", None),
            (10, "No entry", "absent"),
            (11, "No entry", "present"),
            (12, "No entry", "reconstructed"),
            (13, "No entry", "uncertain"),
        ]
        rows = {"tie": dict(event(-7, [0, 0]), week=0)}
        gaps, checks = [], {}
        for i, (week, archive, status) in enumerate(cases):
            gid = f"private-{i}"
            rows[gid] = dict(event(-8, [17, 24]), week=week)
            reason = "Score conflict" if archive == "Score recorded" else "private reason"
            clocks = dict(time=rows[gid]["time"].isoformat(), updated=NOW.isoformat())
            gaps.append(dict(id=gid, week=week, final=True, away="A", home="B",
                             archive=archive, archiveWeek=status, reason=reason, **clocks))
            checks[gid] = dict(archive=archive, overdue=False, **clocks)
        weeks = [dict(week=week, updated=NOW.isoformat()) for week in range(14)]
        data = dict(weeklyV1=weekly_index(rows, {"tie"}), notebookChecks=checks,
                    outcomes={"tie": [rows["tie"]["time"].isoformat(), "Visitors", "Hosts", 0, 0]},
                    audit=dict(verified=1, overdue=0, gaps=gaps, inventory=dict(weeks=weeks)))
        expected = [
            "  Awaiting weekly finals | 0 under 6 hours, 0 overdue | archive score only 0",
            "  Season weekly finals | 1 verified, 15 unverified",
            "    Ambiguous event identity | 1 total | Week 7 (1)",
            "    Different kickoff or teams | 1 total | Week 8 (1)",
            "    Invalid score | 1 total | Week 2 (1)",
            "    Missing entry, week file absent | 1 total | Week 10 (1)",
            "    Missing entry, week file present | 1 total | Week 11 (1)",
            "    Missing entry, week file reconstructed | 1 total | Week 12 (1)",
            "    Missing entry, week mapping uncertain | 1 total | Week 13 (1)",
            "    Missing or incomplete archive score | 3 total | Week 4 (2), Week 5 (1)",
            "    Reconstructed archive | 1 total | Week 6 (1)",
            "    Score conflict | 3 total | Week 1 (1), Week 3 (2)",
            "    Unresolved team codes | 1 total | Week 9 (1)",
            "  Team histories and notebook | 1 of 1 verified finals mapped",
        ]
        self.assertEqual(result_coverage_lines(data, NOW), expected)
        gaps.reverse()
        self.assertEqual(result_coverage_lines(data, NOW), expected)
        checks[gaps[0]["id"]]["archive"] = gaps[0]["archive"] = "private label"
        with self.assertRaises(ValueError):
            result_coverage_lines(data, NOW)

    def test_match_gaps_by_id_and_week_even_if_totals_balance(self):
        rows = {"final": dict(event(-8, [0, 7]), week=2), "late": dict(event(-6), week=1)}
        data = score_evidence(rows, {})
        audit = data["audit"]
        self.assertIn("  Season weekly finals | 0 verified, 1 unverified",
                      result_coverage_lines(data, NOW))
        for field, value in (("id", "late"), ("week", 3), ("final", False)):
            with self.subTest(field=field), self.assertRaises(ValueError):
                late, final = audit["gaps"]
                bad = dict(audit, gaps=[late, dict(final, **{field: value})])
                result_coverage_lines(dict(data, audit=bad), NOW)

    def test_gap_identity_and_clocks_must_match_even_when_totals_balance(self):
        rows = {"final": dict(event(-8, [7, 3]), week=1), "late": dict(event(-6), week=1)}
        other = (NOW - timedelta(microseconds=1)).isoformat()
        for gid in rows:
            for field, value in (
                ("away", "B"), ("home", "A"), ("week", True), ("final", int(gid == "final")),
                ("time", other), ("updated", other), ("archive", "Incomplete score"),
            ):
                data = score_evidence(rows, {})
                gap = next(r for r in data["audit"]["gaps"] if r["id"] == gid)
                gap[field] = value
                # Even agreement between two derived records cannot replace
                # the exact kickoff in the weekly schedule.
                if field == "time":
                    shifted = (rows[gid]["time"] + timedelta(microseconds=1)).isoformat()
                    gap[field] = data["notebookChecks"][gid][field] = shifted
                with self.subTest(gid=gid, field=field), self.assertRaises(ValueError):
                    result_coverage_lines(data, NOW)

    def test_unverified_final_needs_consistent_post_kickoff_evidence(self):
        rows = {"final": dict(event(-8, [7, 3]), week=1)}
        for change in ("no evidence", "overdue", "no week", "different update", "kickoff", "future"):
            data = score_evidence(rows, {})
            gap, = data["audit"]["gaps"]
            evidence = data["notebookChecks"]["final"]
            weeks = data["audit"]["inventory"]["weeks"]
            if change == "no evidence":
                data["notebookChecks"].clear()
            elif change == "overdue":
                evidence["overdue"] = True
            elif change == "no week":
                weeks.clear()
            elif change == "different update":
                weeks[0]["updated"] = (NOW - timedelta(microseconds=1)).isoformat()
            else:
                clock = gap["time"] if change == "kickoff" else (NOW + timedelta(microseconds=1)).isoformat()
                gap["updated"] = evidence["updated"] = weeks[0]["updated"] = clock
            with self.subTest(change=change), self.assertRaises(ValueError):
                result_coverage_lines(data, NOW)

    def test_schedule_commit_counts_only_overdue_files_before_the_check(self):
        tick = timedelta(microseconds=1)
        old = NOW - timedelta(hours=4)
        rows = {key: dict(event(-7), week=0, generated=old)
                for key in ("both", "weekly", "later", "early")}
        rows["later"]["time"] += tick
        rows["early"]["time"] = NOW
        rows["current"] = dict(event(-7), week=1, generated=event(-1)["time"])
        data = score_evidence(rows, {"weekly": "Score recorded"})
        data["generated"] = old.isoformat()
        audit = data["audit"]
        audit["boardCommittedAt"] = NOW.isoformat()
        audit["boardDataGeneratedAt"] = old.isoformat()
        audit["scheduleCommittedAt"] = event(-1)["time"].isoformat()
        all_lines = result_coverage_lines(data, NOW)
        self.assertIn(f"  Board data snapshot | {old.isoformat()} | forecast data generated", all_lines)
        lines = [s for s in all_lines if "Schedule commit reached" in s]
        self.assertEqual(len(lines), 1)
        self.assertIn("Week 0", lines[0])
        self.assertIn("need weekly only 1, both sources 1", lines[0])
        self.assertIn(old.isoformat(), lines[0])

    def test_board_data_snapshot_rejects_inconsistent_clock(self):
        data = score_evidence({"game": dict(event(-7), week=0)}, {})
        data["generated"] = NOW.isoformat()
        data["audit"]["boardDataGeneratedAt"] = (NOW - timedelta(hours=1)).isoformat()
        with self.assertRaises(ValueError):
            result_coverage_lines(data, NOW)

    def test_identical_weekly_file_separates_new_checks_from_existing_lag(self):
        tick = timedelta(microseconds=1)
        earlier = NOW - timedelta(hours=1)
        old = earlier - timedelta(hours=1)
        rows = {str(i): dict(event(-7), week=0, time=earlier - timedelta(hours=6) + delta, generated=old)
                for i, delta in enumerate([timedelta(), tick, timedelta(hours=1), timedelta(hours=1)+tick])}
        rows["other"] = dict(event(-7), week=1, generated=old)
        rows["recent"] = dict(event(-7), week=2, generated=earlier)
        data = score_evidence(rows, {"0": "Score recorded", "1": "Score recorded"})
        audit = data["audit"]
        identical = dict(previous=earlier.isoformat(), weeks=[0, 2])
        summary = dict(previous="a"*10, same=3, conflicts=[], added=0, newer=0, identicalFiles=identical)
        audit.update(scheduleComparison=summary, scheduleCommittedAt=NOW.isoformat())
        def details():
            return [s for s in result_coverage_lines(data, NOW) if "Identical weekly file" in s]
        lines = details()
        self.assertEqual(len(lines), 2)
        self.assertIn("Week 0 | already due | need weekly only 1, both sources 0", str(lines))
        self.assertIn("Week 0 | newly due | need weekly only 1, both sources 1", str(lines))
        audit["boardCommittedAt"] = data["generated"] = NOW.isoformat()
        self.assertEqual(details(), lines)
        for bad in [dict(previous=NOW.isoformat()), dict(previous=(old-tick).isoformat()),
                    dict(previous=(earlier+tick).isoformat()), dict(weeks=[]), dict(weeks=[0, 0]),
                    dict(weeks=[False]), dict(weeks=[3]), dict(extra="private")]:
            with patch.dict(identical, bad), self.assertRaises(ValueError):
                details()
        with patch.dict(summary, conflicts=[2]), self.assertRaises(ValueError):
            details()
        del summary["identicalFiles"]
        self.assertEqual(details(), [])

    def test_unverified_snapshot_timing_keeps_exact_boundaries_and_disagreements(self):
        tick = timedelta(microseconds=1)
        board = event(-2)["time"]
        rows = {
            "private-at": dict(event(-2, [7, 14]), week=0),
            "private-after": dict(event(-1, [7, 14]), week=0),
            "private-before": dict(event(-2, [7, 14]), week=1, time=board-tick, generated=board+tick),
            "private-tie": dict(event(-3, [7, 14]), week=2, generated=board),
            "private-old": dict(event(-28, [7, 14]), week=3, generated=board-tick),
            "private-wait": dict(event(-9), week=0),
        }
        data = score_evidence(rows, {"private-at": "No score", "private-tie": "Score recorded",
                                     "private-old": "Invalid score"})
        for gap in data["audit"]["gaps"]:
            if gap["archive"] in ("Invalid score", "Score recorded"):
                gap["reason"] = "Score conflict"
        data["generated"] = event(-3)["time"].isoformat()
        def summary():
            return [s for s in result_coverage_lines(data, NOW) if "Unverified final timing" in s]
        self.assertEqual(summary(), [])
        data["audit"]["boardCommittedAt"] = board.isoformat()
        original = deepcopy(data)
        expected = [
            f"    Unverified final timing | board commit {board.isoformat()} | {label} | "
            f"need archive {n}, scores disagree {conflict}"
            for label, n, conflict in [
                ("at or before kickoff", 2, 0),
                ("after kickoff, before weekly update", 1, 0),
                ("at or after weekly update", 1, 1),
            ]
        ]
        self.assertEqual(summary(), expected)
        self.assertEqual(data, original)
        data["audit"]["gaps"].reverse()
        self.assertEqual(summary(), expected)
        data["audit"]["boardCommittedAt"] = data["generated"]
        with self.assertRaises(ValueError):
            summary()

    def test_overdue_snapshot_timing_counts_only_missing_weekly_scores(self):
        tick = timedelta(microseconds=1)
        board = NOW - timedelta(hours=1)
        rows = {
            "private-old": dict(event(-8), week=0, generated=board),
            "private-both": dict(event(-7), week=0, generated=board),
            "private-board": dict(event(-7), week=1, generated=board - tick),
            "private-neither": dict(event(-7), week=1, generated=board - tick, time=event(-7)["time"] + tick),
            "private-weekly": dict(event(-6), week=2),
            "private-final": dict(event(-8, [14, 21]), week=2),
            "private-early": dict(event(-6), week=2, time=event(-6)["time"] + tick),
        }
        data = score_evidence(rows, {"private-both": "Score recorded", "private-neither": "Reconstructed archive"})
        data["generated"] = event(-4)["time"].isoformat()
        def summary():
            return [line for line in result_coverage_lines(data, NOW) if "Overdue snapshot timing" in line]
        self.assertEqual(summary(), [])
        audit = data["audit"]
        audit["boardCommittedAt"] = board.isoformat()
        expected = [
            f"    Overdue snapshot timing | Week {week} | at or past 6h · {label} | "
            f"need weekly only {weekly}, both sources 1 | latest check {due.isoformat()} | "
            f"weekly file {audit['inventory']['weeks'][week]['updated']}"
            for week, label, weekly, due in (
                (0, "both", 1, board), (1, "board commit only", 0, board),
                (1, "neither", 0, board + tick), (2, "weekly file only", 0, NOW),
            )
        ]
        self.assertEqual(summary(), expected)
        data["weeklyV1"].reverse()
        self.assertEqual(summary(), expected)
        for invalid in (None, "private", (NOW + tick).isoformat(), event(-5)["time"].isoformat()):
            audit["boardCommittedAt"] = invalid
            with self.assertRaises(ValueError):
                summary()

    def test_weekly_score_follow_up_orders_oldest_first_and_preserves_missingness(self):
        start = event(-9)["time"]
        tick = timedelta(microseconds=1)
        rows = {
            "private-later": dict(event(-2), week=1),
            "private-early": dict(event(-9), week=7, generated=start - tick),
            "private-second": dict(event(-8), week=7, generated=start - tick),
            "private-missing": dict(event(-9), week=7, generated=start - tick),
            "private-other": dict(event(-9), week=0, generated=start + tick),
        }
        data = score_evidence(rows, {
            "private-early": "Score recorded", "private-second": "Score recorded",
            "private-missing": "Reconstructed archive", "private-later": "Incomplete score",
        })
        expected = [
            "  Awaiting weekly finals | 1 under 6 hours, 4 overdue | archive score only 2",
            "    Week 0 | overdue | file during first six hours | need weekly only 0, both sources 1",
            "    Week 7 | overdue | file before kickoff | need weekly only 2, both sources 1",
            "    Week 1 | under 6 hours | file after kickoff | need weekly only 0, both sources 1",
            "  Result freshness | Week 7 | 24-hour limit 2026-12-14T02:59:59.999999+00:00 | 3 overdue, 0 under 6 hours",
            "  Result freshness | Week 0 | 24-hour limit 2026-12-14T03:00:00.000001+00:00 | 1 overdue, 0 under 6 hours",
            "  Result freshness | Week 1 | 24-hour limit 2026-12-14T12:00:00+00:00 | 0 overdue, 1 under 6 hours",
            "  Oldest overdue kickoff | 2026-12-13T03:00:00+00:00 | need weekly only 1, both sources 2",
            "  Overdue games 24h+ since kickoff | 0 across all weeks",
            "  Next six-hour check | 2026-12-13T16:00:00+00:00 | 1 due",
            "  Season weekly finals | 0 verified, 0 unverified",
        ]
        self.assertEqual(result_coverage_lines(data, NOW), expected)
        data["weeklyV1"].reverse()
        data["audit"]["gaps"].reverse()
        self.assertEqual(result_coverage_lines(data, NOW), expected)

    def test_oldest_overdue_moves_on_weekly_final_and_keeps_exact_day_boundary(self):
        tick = timedelta(microseconds=1)
        rows = {
            "recent": dict(event(-24), week=0, time=NOW - timedelta(days=1) + tick),
            "earliest": dict(event(-26), week=4),
            "boundary": dict(event(-24), week=2),
            "unknown": dict(event(None), week=0),
            "older-final": dict(event(-30, [3, 7]), week=5),
        }

        def summary():
            data = score_evidence(rows, {"boundary": "Score recorded"})
            return [line for line in result_coverage_lines(data, NOW)
                    if "Oldest overdue" in line or "24h+ since kickoff" in line]

        self.assertEqual(summary(), [
            "  Oldest overdue kickoff | 2026-12-12T10:00:00+00:00 | need weekly only 0, both sources 1",
            "  Overdue games 24h+ since kickoff | 2 across all weeks",
        ])
        rows["earliest"]["score"] = [7, 0]
        self.assertEqual(summary(), [
            "  Oldest overdue kickoff | 2026-12-12T12:00:00+00:00 | need weekly only 1, both sources 0",
            "  Overdue games 24h+ since kickoff | 1 across all weeks",
        ])

    def test_result_file_limit_without_future_starts_is_inclusive(self):
        tick = timedelta(microseconds=1)
        generated = NOW - timedelta(days=1)
        rows = {
            "private-late": dict(event(-7), week=0, generated=generated),
            "private-recent": dict(event(-1), week=0, generated=generated),
            "private-untimed": dict(event(None), week=0, generated=generated),
            "private-final": dict(event(-30, [3, 0]), week=3, generated=generated),
        }
        for delta, stale in [(-tick, False), (timedelta(), False), (tick, True)]:
            now = NOW + delta
            data = score_evidence(rows, {"private-late": "Score recorded"}, now)
            lines = result_coverage_lines(data, now)
            timing = "stale since" if stale else "24-hour limit"
            self.assertEqual([line for line in lines if "Result freshness" in line], [
                f"  Result freshness | Week 0 | {timing} 2026-12-13T12:00:00+00:00 | "
                "1 overdue, 1 under 6 hours"
            ])
            self.assertNotIn("private", "\n".join(lines))

    def test_coverage_requires_one_inventory_clock_per_week(self):
        rows = {"late": dict(event(-7), week=2), "next": dict(event(2), week=2)}
        data = score_evidence(rows, {})
        data["audit"].update(schedule_audit(rows, [game("next", 2)], {"next"}, NOW, {}))
        data.update(forward=None, games=[game("next", 2)], generated=NOW.isoformat(), weeklyListings=[], undatedBoard=0)
        weeks = data["audit"]["inventory"]["weeks"]
        entry = weeks[0]
        self.assertIn("Result freshness", "\n".join(coverage_lines("nfl", data, NOW)))
        for invalid in ([], [entry, entry], [dict(entry, overdue=0)],
                        [dict(entry, updated=event(-1)["time"].isoformat())]):
            weeks[:] = invalid
            with self.assertRaises(ValueError):
                result_coverage_lines(data, NOW)
        weeks[:] = [entry]
        data["audit"]["starts"][0]["weeklyAt"] = event(-1)["time"].isoformat()
        with self.assertRaises(ValueError):
            coverage_lines("nfl", data, NOW)

    def test_weekly_score_follow_up_rejects_inconsistent_evidence(self):
        rows = {"one": dict(event(-8), week=2), "two": dict(event(-1), week=2)}
        for gid, field, value in (
            ("one", "archive", "Score recorded"), ("one", "overdue", False),
            ("two", "updated", event(-1)["time"].isoformat()),
            ("two", "time", event(-2)["time"].isoformat()),
            ("two", "updated", event(1)["time"].isoformat()),
        ):
            data = score_evidence(rows, {})
            data["notebookChecks"][gid][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                result_coverage_lines(data, NOW)

    def test_duplicate_start_or_invalid_week_cannot_enter_the_summary(self):
        rows = {"one": dict(event(-1), week=0)}
        data = score_evidence(rows, {})
        data["weeklyV1"].append(data["weeklyV1"][0])
        with self.assertRaises(ValueError):
            result_coverage_lines(data, NOW)
        for week in (True, -1, 100, "private week"):
            with self.subTest(week=week), self.assertRaises(ValueError):
                rows["one"]["week"] = week
                result_coverage_lines(score_evidence(rows, {}), NOW)

    def test_weekly_follow_up_ends_when_a_final_needs_archive_agreement(self):
        row = dict(event(-8), week=1)
        rows = {"private": row}
        before = result_coverage_lines(score_evidence(rows, {}), NOW)
        self.assertIn("need weekly only 0, both sources 1", before[1])
        row["score"] = [0, 7]
        after = result_coverage_lines(score_evidence(rows, {}), NOW)
        self.assertEqual(after, [
            "  Awaiting weekly finals | 0 under 6 hours, 0 overdue | archive score only 0",
            "  Season weekly finals | 0 verified, 1 unverified",
            "    Missing entry, week mapping uncertain | 1 total | Week 1 (1)",
        ])

    def test_weekly_score_plan_keeps_ties_by_week_and_exact_limits(self):
        tick = timedelta(microseconds=1)
        rows = {
            "private-a": dict(event(18), week=10, generated=NOW - tick),
            "private-b": dict(event(18), week=0),
            "private-c": dict(event(18), week=0),
            "after": dict(event(18), week=0, time=event(18)["time"] + tick),
            "early": dict(event(-6), week=0, time=event(-6)["time"] + tick),
            "due": dict(event(-6), week=0),
            "final": dict(event(-1, [3, 0]), week=0),
            "unknown": dict(event(None), week=0),
        }
        data = score_evidence(rows, {"early": "Score recorded"})
        before = deepcopy(data)
        self.assertEqual(weekly_score_plan_lines(data, NOW), [
            "  Weekly score checks in next 24h | 4 games | 1 with weekly file over 24h at check if unchanged",
            "    2026-12-13T12:00:00.000001+00:00 | Week 0 | 1 due | kickoff reached | within 24h at check",
            "    2026-12-14T12:00:00+00:00 | Week 0 | 2 due | upcoming kickoff | within 24h at check",
            "    2026-12-14T12:00:00+00:00 | Week 10 | 1 due | upcoming kickoff | over 24h at check",
        ])
        self.assertEqual(data, before)
        data["weeklyV1"].reverse()
        advanced = weekly_score_plan_lines(data, NOW + tick)
        self.assertIn("4 games | 2 with weekly file over 24h", advanced[0])
        self.assertIn("12:00:00.000001+00:00 | Week 0 | 1 due | upcoming kickoff | over 24h", advanced[-1])
        self.assertEqual(weekly_score_plan_lines(data, NOW + timedelta(days=1) + tick), [])
        for change in ("duplicate", "missing", "future"):
            bad = deepcopy(data)
            weeks = bad["audit"]["inventory"]["weeks"]
            if change == "duplicate":
                bad["weeklyV1"].append(bad["weeklyV1"][0])
            elif change == "missing":
                weeks.clear()
            else:
                weeks[0]["updated"] = (NOW + tick).isoformat()
            with self.subTest(change=change), self.assertRaises(ValueError):
                weekly_score_plan_lines(bad, NOW)

    def test_six_hour_check_counts_simultaneous_starts_only(self):
        rows = {k: dict(event(h), week=0) for k, h in enumerate([-6, -5, -5, 0, 1, None])}
        labels = {k: "Score recorded" for k in rows}
        data = score_evidence(rows, labels)
        self.assertEqual(result_coverage_lines(data, NOW), [
            "  Awaiting weekly finals | 3 under 6 hours, 1 overdue | archive score only 4",
            "    Week 0 | overdue | file 6+ hours after kickoff | need weekly only 1, both sources 0",
            "    Week 0 | under 6 hours | file after kickoff | need weekly only 2, both sources 0",
            "    Week 0 | under 6 hours | file at kickoff | need weekly only 1, both sources 0",
            "  Result freshness | Week 0 | 24-hour limit 2026-12-14T12:00:00+00:00 | 1 overdue, 3 under 6 hours",
            "  Oldest overdue kickoff | 2026-12-13T06:00:00+00:00 | need weekly only 1, both sources 0",
            "  Overdue games 24h+ since kickoff | 0 across all weeks",
            "  Next six-hour check | 2026-12-13T13:00:00+00:00 | 2 due",
            "  Season weekly finals | 0 verified, 0 unverified",
        ])

        # At the exact threshold the tied group moves out of the reminder.
        later = NOW + timedelta(hours=1)
        data = score_evidence(rows, labels, later)
        self.assertEqual(result_coverage_lines(data, later), [
            "  Awaiting weekly finals | 2 under 6 hours, 3 overdue | archive score only 5",
            "    Week 0 | overdue | file 6+ hours after kickoff | need weekly only 1, both sources 0",
            "    Week 0 | overdue | file during first six hours | need weekly only 2, both sources 0",
            "    Week 0 | under 6 hours | file at kickoff | need weekly only 1, both sources 0",
            "    Week 0 | under 6 hours | file before kickoff | need weekly only 1, both sources 0",
            "  Result freshness | Week 0 | 24-hour limit 2026-12-14T12:00:00+00:00 | 3 overdue, 2 under 6 hours",
            "  Oldest overdue kickoff | 2026-12-13T06:00:00+00:00 | need weekly only 1, both sources 0",
            "  Overdue games 24h+ since kickoff | 0 across all weeks",
            "  Next six-hour check | 2026-12-13T18:00:00+00:00 | 1 due",
            "  Season weekly finals | 0 verified, 0 unverified",
        ])


class PendingOpponents(unittest.TestCase):
    def setUp(self):
        self.pending = dict(key=None, name="TBD", abbr="TBD", score=None)
        self.team = dict(key="Alpha", name="Alpha", abbr="A", score=None)
        self.game = dict(
            id="101",
            week=20,
            start=event(2)["time"].isoformat(),
            timeTbd=False,
            away=self.pending.copy(),
            home=self.pending.copy(),
            completed=False,
        )
        self.manifest = dict(season=2026, weeks=[dict(week=20, games=1, ids=["101"])])

    def load(self, **patch):
        week = dict(
            season=2026,
            week=20,
            generatedAt=NOW.isoformat(),
            weekGames=[{**self.game, **patch}],
        )
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "weeks").mkdir()
            (folder / "weeks/20.json").write_text(json.dumps(week))
            return schedules(folder, "cfb", self.manifest, NOW)

    def test_omitted_code_keeps_start_but_blocks_matchup(self):
        events, names, missing_keys = self.load(
            away=dict(name="Alpha", key="Alpha"),
            home=dict(name="Beta", key="Beta", abbr="B"),
        )
        self.assertEqual(missing_keys, 0)
        self.assertEqual(events["101"]["codes"], [None, "B"])
        self.assertNotIn(None, names)
        self.assertEqual(weekly_index(events, set())[0][2:4], [None, "B"])
        self.assertEqual(
            weekly_listings(events, set(), names, {"Alpha", "Beta"}, NOW),
            ([], {"101": "Missing team code"}),
        )

    def test_null_code_preserves_schedule_without_confirming_a_score(self):
        events, names, missing_keys = self.load(
            start=event(-8)["time"].isoformat(), completed=True,
            away=dict(self.team, abbr=None, score=7),
            home=dict(name="Beta", abbr="B", key="Beta", score=10),
        )
        self.assertEqual(missing_keys, 0)
        self.assertNotIn(None, names)
        self.assertEqual(weekly_index(events, set())[0][-1], "unverified")
        archive = {"101": ArchiveEntry("Score recorded", events["101"]["time"], None, "B")}
        checks = {"101": "Unresolved team codes"}
        gap, = result_gaps(events, set(), checks, NOW, archive)
        self.assertEqual((gap["reason"], gap["archive"]), (checks["101"], checks["101"]))
        self.assertTrue(gap["final"])
        self.assertNotIn("score", gap)
        self.assertNotIn("archiveMatchup", gap)

    def test_malformed_college_codes_fail_before_mapping(self):
        for code in (7, True, ["V"], {}, "X" * 41):
            with self.subTest(code=code), self.assertRaisesRegex(
                SourceFormatError, "^Invalid college team code$"
            ):
                self.load(away=dict(self.team, abbr=code))

    def test_pending_teams_stay_in_coverage_without_becoming_matchups(self):
        for away in (self.pending, self.team):
            self.game["away"] = away
            events, names, count = self.load()
            self.assertEqual(count, 1)
            self.assertNotIn("TBD", names)
            self.assertFalse(events["101"]["resolved"])
            self.assertIsNone(events["101"]["score"])
            teams = {"Alpha", "Beta"}
            history, pairs = football_history(events, names, teams, set())
            self.assertFalse(any(history.values()) or pairs)
            self.assertFalse(adjacent_starts(events, names, teams, NOW)["byGame"])
            checks = notebook_checks(events, names, teams, {}, set(), {}, {}, NOW)
            self.assertEqual(checks["101"]["reason"], "Opponent pending")
            self.assertIsNone(checks["101"]["pair"])
            board = dict(game_id=101, kickoff=self.game["start"], away="A", home="B")
            for rows in ([], [board]):
                games, listings, audit, _, _ = matchups(
                    "cfb", {"slate": {"games": rows}}, events, names, teams, NOW
                )
                self.assertFalse(games or listings)
                self.assertEqual((audit["expected"], audit["hidden"]), (1, 1))
                self.assertEqual(audit["starts"][0]["reason"], "Opponent pending")

    def test_result_gaps_identify_missing_keys_without_assigning_teams(self):
        for away, home, side in [
            (None, "Beta", "away"), ("Alpha", "", "home"), ("", None, "both"),
            ("Alpha", " TBA ", "home"), ("tbd", "TBA", "both"), ("Alpha", "Beta", None),
        ]:
            with self.subTest(side=side):
                events, names, _ = self.load(
                    start=event(-8)["time"].isoformat(), completed=True,
                    away=dict(self.team, key=away, score=7),
                    home=dict(name="Beta", abbr="B", key=home, score=10),
                )
                # Another week's codes cannot fill a missing key for this game.
                names["A"].add("Alpha")
                names["B"].add("Beta")
                teams = {"Alpha", "Beta"}
                _, pairs = football_history(events, names, teams, set())
                gap, = result_gaps(events, set(), {"101": "Score conflict"}, NOW, pairs=pairs)
                self.assertEqual(gap.get("missingKeySide"), side)
                self.assertEqual(weekly_key_index(events), [["101", side or "present"]])
                self.assertEqual(gap["reason"], "Score conflict")
                self.assertEqual(gap["pair"], None if side else ["Alpha", "Beta"])
                self.assertFalse(result_gaps(events, {"101"}, {}, NOW))
                self.assertEqual(weekly_index(events, set())[0][-1], "unverified")

    def test_interim_college_scores_cannot_enter_the_weekly_index(self):
        game = dict(
            start=event(-6)["time"].isoformat(),
            away=dict(self.team, score=7),
            home=dict(name="Beta", abbr="B", key="Beta", score=10),
        )
        with self.assertRaises(ValueError):
            self.load(**game, completed="false")
        with self.assertRaisesRegex(SourceFormatError, "^Conflicting college completion status$"):
            self.load(**game, completed=True, status="STATUS_IN_PROGRESS")
        events, _, _ = self.load(**game, completed=False, status="STATUS_IN_PROGRESS")
        self.assertIsNone(weekly_index(events, set())[0][-1])
        gap, = result_gaps(events, set(), {}, NOW)
        self.assertFalse(gap["final"])
        self.assertNotIn("score", gap)
        events, _, _ = self.load(**game, completed=True, status="STATUS_FINAL")
        self.assertEqual(weekly_index(events, set())[0][-1], "unverified")

    def test_overdue_placeholder_is_not_a_missing_team_key(self):
        start = event(-6)["time"].isoformat()
        events, _, _ = self.load(start=start)
        gap, = result_gaps(events, set(), {}, NOW)
        self.assertNotIn("missingKeySide", gap)
        self.assertEqual(weekly_key_index(events), [["101", "pending"]])
        events, _, _ = self.load(start=start, home=dict(self.team, key=None))
        gap, = result_gaps(events, set(), {}, NOW)
        self.assertEqual(gap["missingKeySide"], "home")
        self.assertFalse(gap["final"])

    def test_start_and_opponent_can_both_be_pending(self):
        self.game.update(timeTbd=True, start=None)
        events, _, _ = self.load()
        self.assertIsNone(events["101"]["time"])
        self.assertEqual(
            weekly_index(events, set()), [["101", 20, "TBD", "TBD", None, None]]
        )

    def test_placeholder_keys_leave_other_games_with_the_same_codes_usable(self):
        # A real key from a different game cannot fill the placeholder either.
        beta = dict(name="Beta", abbr="B", key="Beta")
        self.manifest["weeks"][0].update(games=2, ids=["101", "102"])
        for key in ("TBA", " tBd ", "tba"):
            with self.subTest(key=key), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                (folder / "weeks").mkdir()
                games = [
                    dict(self.game, away=dict(self.team, key=key), home=beta),
                    dict(self.game, id="102", start=event(26)["time"].isoformat(),
                         away=self.team, home=beta),
                ]
                week = dict(season=2026, week=20, generatedAt=NOW.isoformat(), weekGames=games)
                (folder / "weeks/20.json").write_text(json.dumps(week))
                events, names, count = schedules(folder, "cfb", self.manifest, NOW)
                self.assertEqual(count, 1)
                self.assertEqual(names, {"A": {"Alpha"}, "B": {"Beta"}})
                self.assertEqual(weekly_key_index(events), [["101", "away"], ["102", "present"]])
                listings, blocked = weekly_listings(events, set(), names, {"Alpha", "Beta"}, NOW)
                self.assertEqual([row["id"] for row in listings], ["102"])
                self.assertEqual(blocked, {"101": "Missing weekly team key"})

    def test_placeholder_keys_cannot_assign_verified_scores_to_teams(self):
        events, names, count = self.load(
            start=event(-8)["time"].isoformat(), completed=True,
            away=dict(self.team, key="TBA", score=7),
            home=dict(name="Beta", abbr="B", key="TBA", score=10),
        )
        self.assertEqual(count, 1)
        self.assertFalse(names)
        self.assertEqual(weekly_key_index(events), [["101", "both"]])
        verified = {"101"}
        self.assertEqual(weekly_index(events, verified)[0][-1], [7, 10])
        names = {"A": {"Alpha"}, "B": {"Beta"}}
        teams = {"Alpha", "Beta"}
        self.assertEqual(notebook_outcomes(events, names, teams, verified), {})
        self.assertEqual(football_history(events, names, teams, verified), ({"Alpha": [], "Beta": []}, {}))
        checks = notebook_checks(events, names, teams, {}, verified, {}, {}, NOW)
        self.assertEqual(checks["101"]["reason"], "Missing weekly team key")

    def test_missing_key_does_not_hide_malformed_other_key(self):
        for bad in ("  ", 0, False, []):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.load(home=dict(self.team, key=bad))

    def test_invalid_placeholders_and_duplicate_real_names_rejected(self):
        for patch in [
            dict(completed=True),
            dict(completed=None),
            dict(away={**self.pending, "score": 0}),
            dict(home={**self.team, "score": 7}),
            dict(away={**self.pending, "key": "Alpha"}),
            dict(home={**self.pending, "abbr": "A"}),
            dict(home={**self.pending, "name": "Beta"}),
            dict(away=self.team, home={**self.team, "key": None}),
            dict(away=self.team, home={**self.team, "key": "Beta"}),
        ]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                self.load(**patch)


class AdjacentStarts(unittest.TestCase):
    def test_order_by_kickoff_with_conflicts_and_pending_games(self):
        names = {c: {c + " Team"} for c in "ABCDE"}
        teams = [c + " Team" for c in names]
        games = {}

        def add(key, codes, hours, resolved=True):
            games[key] = dict(event(hours), codes=list(codes), resolved=resolved)

        add("later", "CA", 10)
        add("early", "EA", -10)
        games["early"]["score"] = [93, 88]
        add("near", "AD", -1)
        add("target", "AB", 1)
        add("overlap", "BC", 1)
        add("tie", "AE", 10)
        add("pending", "BA", None)
        add("unresolved", "AD", 2, False)
        add("duplicate", "AA", 2)
        add("ambiguous", "XA", 2)
        names["X"] = {"C Team", "D Team"}
        original = repr(games)
        context = adjacent_starts(games, names, teams, NOW)
        self.assertEqual(context["unmapped"], 3)
        self.assertEqual(set(context["byGame"]), {"target", "later", "tie", "overlap"})
        pair = context["byGame"]["target"]
        a, b = pair["A Team"], pair["B Team"]
        self.assertEqual(a["before"], [["near", "D Team"]])
        self.assertEqual(a["after"], [["later", "C Team"], ["tie", "E Team"]])
        self.assertEqual((a["overlap"], a["undated"]), (0, 1))
        self.assertEqual((b["overlap"], b["undated"]), (1, 1))
        self.assertEqual(b["before"] + b["after"], [])
        self.assertEqual(
            context["byGame"]["later"]["A Team"]["before"], [["target", "B Team"]]
        )
        self.assertEqual(repr(games), original)
        self.assertEqual(
            adjacent_starts(dict(reversed(games.items())), names, teams, NOW), context
        )

    def test_keep_microsecond_precision_and_never_include_scores(self):
        names = {c: {c} for c in "ABC"}
        games = {
            "first": dict(event(-1, [93, 88]), resolved=True),
            "next": dict(event(1), resolved=True),
            "last": dict(event(1), resolved=True, codes=["C", "B"]),
        }
        games["last"]["time"] += timedelta(microseconds=1)
        context = adjacent_starts(games, names, names, NOW)
        pair = context["byGame"]["next"]
        self.assertEqual(pair["A"]["before"], [["first", "B"]])
        self.assertEqual(pair["B"]["after"], [["last", "C"]])
        self.assertNotIn("93", json.dumps(context))
        self.assertEqual(pair["B"]["overlap"], 0)


class TeamResults(unittest.TestCase):
    def setUp(self):
        self.names = {c: {c + " Team"} for c in "ABC"}
        self.teams = {"A Team", "B Team"}
        self.events = {
            gid: dict(event(-8, score), codes=list(codes), week=week, resolved=resolved)
            for gid, score, codes, week, resolved in [
                ("tie", [0, 0], "AB", 0, True),
                ("loss", [1, 7], "BA", 0, True),
                ("outside", [3, 7], "AC", 2, True),
                ("key", [7, 0], "AB", 2, False),
                ("conflict", [93, 88], "AB", 2, True),
            ]
        }
        self.verified = set(self.events) - {"conflict"}
        self.checks = dict.fromkeys(self.verified, "Scores agree")
        self.checks["conflict"] = "Score conflict"
        self.archive = {
            gid: ArchiveEntry("Score recorded", row["time"], *row["codes"],
                              tuple(row["score"]) if gid in self.verified else None)
            for gid, row in self.events.items()
        }
        games, names, teams, verified = self.events, self.names, self.teams, self.verified
        history, pairs = football_history(games, names, teams, verified)
        outcomes = notebook_outcomes(games, names, teams, verified)
        audit = dict(verified=4, overdue=0, inventory=dict(weeks=[
            dict(week=w, updated=NOW.isoformat()) for w in (0, 2)
        ]), gaps=result_gaps(games, verified, self.checks, NOW, self.archive, pairs=pairs))
        self.data = dict(
            history=history, teams=teams, outcomes=outcomes, audit=audit,
            weeklyV1=weekly_index(games, verified),
            notebookChecks=notebook_checks(games, names, teams, outcomes, verified,
                                           self.checks, self.archive, NOW),
        )

    def validate(self, data):
        check_team_results(data, self.events, self.names, self.verified, self.checks, self.archive, NOW)

    def test_recent_verification_includes_ties_and_unmapped_finals(self):
        self.validate(self.data)
        self.assertEqual(recent_result_lines(self.data, NOW), [
            "  Weekly kickoffs in past 24h | starts 5 | verified 4, unverified finals 1, awaiting weekly finals 0",
            "    2026-12-13T04:00:00+00:00 | Week 0 | 2 verified",
            "    2026-12-13T04:00:00+00:00 | Week 2 | 2 verified | Score conflict 1",
        ])

    def test_unmapped_confirmed_games_stay_out_of_both_views(self):
        self.data["weeklyV1"].reverse()
        self.data["history"]["A Team"].reverse()
        self.validate(self.data)
        self.assertEqual(set(self.data["outcomes"]), {"tie", "loss"})
        self.assertIn("  Team histories and notebook | 2 of 4 verified finals mapped | "
                      "unmapped by week 2 (2)", result_coverage_lines(self.data, NOW))

    def test_equal_counts_cannot_hide_changed_scores_or_teams(self):
        for change in ("winner preserved", "swapped", "time", "boolean", "duplicate",
                       "wrong opponent", "wrong side", "unmapped", "conflict", "overlap",
                       "missing check", "weekly pair", "weekly codes"):
            data = deepcopy(self.data)
            result = data["outcomes"]["loss"]
            rows = data["history"]["A Team"]
            weekly = next(r for r in data["weeklyV1"] if r[0] == "loss")
            if change == "winner preserved":
                result[-1] = 8
            elif change == "swapped":
                result[1:3] = result[2:0:-1]
            elif change == "time":
                result[0] = (self.events["loss"]["time"] + timedelta(microseconds=1)).isoformat()
            elif change == "boolean":
                result[-2] = True
            elif change == "duplicate":
                rows[1] = rows[0]
            elif change == "wrong opponent":
                rows[0][1] = "A Team"
            elif change == "wrong side":
                rows[1][2:] = [1, 7]
            elif change in ("unmapped", "conflict"):
                data["outcomes"]["key" if change == "unmapped" else change] = data["outcomes"].pop("loss")
            elif change == "overlap":
                data["notebookChecks"]["loss"] = data["notebookChecks"]["key"]
            elif change == "missing check":
                del data["notebookChecks"]["key"]
            elif change == "weekly pair":
                weekly[-1] = [1, 8]
            else:
                weekly[2:4] = ["A", "B"]
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.validate(data)

    def test_consistent_derived_records_cannot_replace_unverified_source_evidence(self):
        for change in ("archive", "clock", "kickoff", "pair", "codes", "reason", "week",
                       "result", "exposed", "note score", "overdue", "exclusion"):
            data = deepcopy(self.data)
            gap, = data["audit"]["gaps"]
            note = data["notebookChecks"]["conflict"]
            weekly = next(r for r in data["weeklyV1"] if r[0] == "conflict")
            checks = self.checks.copy()
            if change == "archive":
                gap["archive"] = note["archive"] = "Invalid score"
            elif change == "clock":
                gap["updated"] = note["updated"] = (NOW - timedelta(microseconds=1)).isoformat()
                data["audit"]["inventory"]["weeks"][1]["updated"] = gap["updated"]
            elif change == "kickoff":
                gap["time"] = note["time"] = weekly[4] = event(-9)["time"].isoformat()
            elif change == "pair":
                gap["pair"] = note["pair"] = ["B Team", "A Team"]
            elif change == "codes":
                gap["away"], gap["home"] = weekly[2:4] = ["B", "A"]
            elif change == "reason":
                gap["reason"] = note["reason"] = checks["conflict"] = "Archive score missing"
            elif change == "week":
                gap["week"] = weekly[1] = 0
            elif change == "result":
                weekly[-1] = [93, 88]
            elif change == "exposed":
                gap["score"] = [93, 88]
            elif change == "note score":
                note["score"] = [93, 88]
            elif change == "overdue":
                note["overdue"] = True
            else:
                gap["reason"] = note["reason"] = "Archive entry missing"
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "^Inconsistent input"):
                check_team_results(data, self.events, self.names, self.verified, checks, self.archive, NOW)

    def test_unusable_archive_evidence_keeps_its_exact_label_and_exclusion(self):
        gap, = self.data["audit"]["gaps"]
        note = self.data["notebookChecks"]["conflict"]
        for label, reason in (
            ("Results unavailable", "Archive score missing"),
            ("No score", "Archive score missing"),
            ("Incomplete score", "Archive score missing"),
            ("Invalid score", "Score conflict"),
            ("Score recorded", "Score conflict"),
            ("Ambiguous event identity", "Ambiguous event identity"),
            ("Reconstructed archive", "Reconstructed archive"),
        ):
            with self.subTest(label=label):
                self.archive["conflict"] = ArchiveEntry(label, event(-8)["time"], "A", "B")
                self.checks["conflict"] = gap["reason"] = note["reason"] = reason
                gap["archive"] = note["archive"] = label
                self.validate(self.data)
                self.assertNotIn("conflict", self.data["outcomes"])

    def test_missing_score_source_links_across_six_hours_and_schedule_conflicts(self):
        start = NOW - timedelta(hours=6)
        tick = timedelta(microseconds=1)
        events = {
            "late": dict(event(-6), week=0, resolved=True),
            "early": dict(event(-6), time=start + tick, week=0, resolved=True),
            "moved": dict(event(-7, [7, 3]), week=0, resolved=True),
            "missing": dict(event(-9, [0, 0]), week=0, resolved=False, missing_key_side="away"),
            "pending": dict(event(None), week=0, resolved=False, codes=["TBD", "B"]),
        }
        archive = {
            "late": ArchiveEntry("Score recorded", start, "A", "B"),
            "moved": ArchiveEntry("Score recorded", start, "A", "B", freeze_timing="Before both kickoffs"),
            "early": ArchiveEntry("Reconstructed archive"),
        }
        checks = {"moved": "Kickoff or identity conflict", "late": "No verified final",
                  "early": "Reconstructed archive"}
        history, pairs = football_history(events, self.names, self.teams, set())
        weeks = ArchiveWeeks()
        data = dict(
            teams=self.teams, history=history, outcomes={}, weeklyV1=weekly_index(events, set()),
            notebookChecks=notebook_checks(events, self.names, self.teams, {}, set(), checks, archive, NOW),
            audit=dict(gaps=result_gaps(events, set(), checks, NOW, archive, pairs=pairs,
                                        archive_weeks=weeks)),
        )

        def validate():
            check_team_results(data, events, self.names, set(), checks, archive, NOW, archive_weeks=weeks)

        validate()
        gaps = {row["id"]: row for row in data["audit"]["gaps"]}
        self.assertEqual(set(gaps), {"late", "moved", "missing"})
        self.assertEqual(data["notebookChecks"]["missing"]["reason"], "Missing weekly team key")
        self.assertEqual(gaps["missing"]["reason"], "Archive entry missing")
        for row, key, value in (
            (gaps["late"], "reason", "Weekly file predates kickoff"),
            (gaps["missing"], "missingKeySide", "home"),
            (gaps["missing"], "archiveWeek", "present"),
            (gaps["moved"]["archiveMatchup"], "time", (start + tick).isoformat()),
            (gaps["moved"], "archiveMatchupScored", 1),
            (gaps["moved"], "archiveMatchupScored", False),
            (gaps["moved"], "archiveFreezeTiming", "At or after both kickoffs"),
            (data["notebookChecks"]["early"], "archive", "Score recorded"),
            (data["notebookChecks"]["pending"], "reason", "Awaiting kickoff"),
        ):
            original = row[key]
            row[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate()
            row[key] = original
        data["audit"]["gaps"].append(gaps["late"])
        with self.assertRaises(ValueError):
            validate()

    def test_verified_scores_without_mappings_retain_matching_evidence(self):
        for field, value in (("time", NOW.isoformat()), ("updated", self.data["outcomes"]["tie"][0]),
                             ("pair", ["A Team", "B Team"]), ("overdue", True),
                             ("reason", "Score conflict"), ("archive", "No score")):
            data = deepcopy(self.data)
            data["notebookChecks"]["key"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.validate(data)

    def test_archive_confirmation_must_still_match_each_weekly_final(self):
        for gid in ("loss", "key"):
            original = self.archive[gid]
            for score in (None, (1, 8), (True, 7)):
                self.archive[gid] = ArchiveEntry("Score recorded", original.kickoff,
                                                 original.away, original.home, score)
                with self.subTest(gid=gid, score=score), self.assertRaises(ValueError):
                    self.validate(self.data)
            self.archive[gid] = original
        self.checks["loss"] = "Score conflict"
        with self.assertRaises(ValueError):
            self.validate(self.data)


class FootballHistory(unittest.TestCase):
    def test_no_unconfirmed_score_in_team_logs(self):
        names = {"A": {"Visitors"}, "B": {"Hosts"}}
        games = {
            "tie": event(-72, [0, 0]),
            "loss": event(-48, [0, 7]),
            "conflict": event(-24, [93, 88]),
            "missing": event(-12),
        }
        for game in games.values():
            game["resolved"] = True
        history, pairs = football_history(
            games, names, ["Visitors", "Hosts"], {"tie", "loss"}
        )
        self.assertEqual([row[2:] for row in history["Visitors"]], [[0, 0], [0, 7]])
        self.assertEqual([row[2:] for row in history["Hosts"]], [[0, 0], [7, 0]])
        self.assertEqual(
            pairs, {"conflict": ["Visitors", "Hosts"], "missing": ["Visitors", "Hosts"]}
        )

    def test_gap_links_follow_id_even_at_identical_kickoffs(self):
        names = {c: {c + " Team"} for c in "ABCD"}
        games = {
            key: dict(event(-6, score), week=1, codes=list(codes), resolved=resolved)
            for key, codes, score, resolved in [
                ("first", "AB", [7, 0], True),
                ("other", "CD", [0, 0], True),
                ("unmapped", "AB", [3, 7], False),
                ("late", "BA", None, True),
            ]
        }
        _, pairs = football_history(games, names, [c + " Team" for c in names], set())
        gaps = result_gaps(games, set(), {"first": "Score conflict"}, NOW, pairs=pairs)
        self.assertEqual([g["id"] for g in gaps], list(games))
        self.assertEqual(
            [g["pair"] for g in gaps],
            [["A Team", "B Team"], ["C Team", "D Team"], None, ["B Team", "A Team"]],
        )
        self.assertEqual(
            [g["reason"] for g in gaps if g["pair"] and "A Team" in g["pair"]],
            ["Score conflict", "Post-kickoff file missing score"],
        )
        self.assertFalse(any("score" in g for g in gaps))

    def test_unresolved_games_never_assigned_to_a_team(self):
        teams = ["Visitors", "Hosts"]
        for resolved, hosts in [
            (False, {"Hosts"}),
            (True, {"Hosts", "Other"}),
            (True, {"Visitors"}),
            (True, {"Other"}),
        ]:
            row = dict(event(-24, [7, 3]), resolved=resolved)
            history, pairs = football_history(
                {"one": row, "two": row},
                {"A": {"Visitors"}, "B": hosts},
                teams,
                {"one"},
            )
            self.assertEqual(history, {"Visitors": [], "Hosts": []})
            self.assertEqual(pairs, {})


class PendingKickoffs(unittest.TestCase):
    def test_pending_weekly_game_stays_out_of_timed_views(self):
        start = (NOW + timedelta(hours=1)).isoformat()
        for league, fields in [
            ("cfb", {"timeTbd": True, "start": start}),
            ("nfl", {"timeTbd": True}),
            ("nfl", {"gametime": " tbd ", "start": start}),
            ("nfl", {"gametime": "TBA", "start": event(-12)["time"].isoformat()}),
        ]:
            with self.subTest(
                league=league, fields=fields
            ), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                (folder / "weeks").mkdir()
                gid = "101" if league == "cfb" else "2026_01_A_B"
                manifest = dict(season=2026, weeks=[dict(week=1, games=1, ids=[gid])])
                week = dict(season=2026, week=1, generatedAt=NOW.isoformat())
                game = dict(id=gid, **fields)
                if league == "cfb":
                    game.update(
                        week=1,
                        completed=False,
                        away=dict(key="Alpha", name="Alpha", abbr="A"),
                        home=dict(key="Beta", name="Beta", abbr="B"),
                    )
                    week["weekGames"] = [game]
                else:
                    game.update(
                        away="Alpha", home="Beta", awayScore=None, homeScore=None
                    )
                    week["schedule"] = dict(week=1, games=[game])
                self.assertEqual(
                    inspect(league.upper(), manifest, week, NOW)["unconfirmed"], 1
                )
                path = folder / "weeks/1.json"
                path.write_text(json.dumps(week))
                events, names, _ = schedules(folder, league, manifest, NOW)
                self.assertEqual(
                    weekly_index(events, set()), [[gid, 1, "A", "B", None, None]]
                )
                self.assertFalse(result_gaps(events, set(), {}, NOW))
                board = {
                    "slate": {
                        "games": [
                            dict(id=gid, game_id=gid, kickoff=start, away="A", home="B")
                        ]
                    }
                }
                games, listings, audit, _, _ = matchups(
                    league, board, events, names, {"Alpha", "Beta"}, NOW
                )
                self.assertFalse(games or listings or audit["starts"])
                self.assertEqual(
                    (audit["undated"], audit["expected"], audit["overdue"]), (1, 0, 0)
                )
                if league == "nfl":
                    game.update(awayScore=0, homeScore=7)
                else:
                    game["completed"] = True
                    game["away"]["score"], game["home"]["score"] = 0, 7
                path.write_text(json.dumps(week))
                with self.assertRaises(ValueError):
                    schedules(folder, league, manifest, NOW)

    def test_malformed_or_missing_time_is_not_a_pending_flag(self):
        manifest = dict(season=2026, weeks=[dict(week=1, games=1)])
        for fields in [
            {"start": None},
            {"timeTbd": "false", "start": NOW.isoformat()},
            {"timeTbd": 1},
        ]:
            game = dict(id="2026_01_A_B", away="Alpha", home="Beta", **fields)
            week = dict(
                season=2026,
                week=1,
                generatedAt=NOW.isoformat(),
                schedule=dict(week=1, games=[game]),
            )
            with self.assertRaises((ValueError, TypeError, KeyError)):
                inspect("NFL", manifest, week, NOW)


class WeekInventory(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.files = Path(tmp.name) / "weeks"
        self.files.mkdir()
        self.manifest = {"weeks": [{"week": n, "games": 1} for n in (4, 1)]}
        self.events = {
            "a": dict(event(-8, [0, 0]), week=1),
            "b": dict(event(169), week=4),
        }
        for number in (1, 4):
            (self.files / f"{number}.json").touch()

    def report(self):
        return week_inventory(self.files.parent, self.manifest, self.events, {"a"}, NOW)

    def test_unlisted_files_never_supply_games(self):
        for name in [
            "01.json",
            "2.json",
            "5.json",
            "99.json",
            "100.json",
            "extra.json",
            "1.json.bak",
        ]:
            (self.files / name).write_text("invalid")
        (self.files / "8.json").mkdir()
        result = self.report()
        self.assertEqual(result["unlisted"], ["01", "2", "5", "99"])
        self.assertEqual(result["gaps"], [3])
        self.assertEqual([r["week"] for r in result["weeks"]], [1, 4])
        self.assertEqual(result["nextStart"], event(169)["time"].isoformat())
        self.assertEqual(result["lastStart"], result["nextStart"])
        self.assertEqual(sum(r["games"] for r in result["weeks"]), 2)

    def test_absent_number_is_not_an_empty_week(self):
        self.events["b"]["time"] = None
        result = self.report()
        self.assertEqual(result["unlisted"], [])
        self.assertEqual(result["gaps"], [2, 3])
        self.assertIsNone(result["nextStart"])
        self.assertEqual(result["lastStart"], event(-8)["time"].isoformat())
        self.assertEqual(result["weeks"][1]["undated"], 1)
        self.assertIsNone(result["weeks"][1]["lastStart"])

    def test_file_warnings_reject_untrusted_or_inconsistent_numbers(self):
        for names, gaps in [(["1"], [2, 3]), (["2", "2"], [3]), (["02"], [2, 3]),
                            (["private"], [2, 3]), (["２"], [3]), (["100"], [2, 3]),
                            ([], [2, 3, 5]), ([], [2.0, 3]), ([], [])]:
            data = self.review()
            data["audit"]["inventory"].update(unlisted=names, gaps=gaps)
            with self.subTest(names=names, gaps=gaps), self.assertRaises(ValueError):
                check_week_inventory("cfb", data, NOW)

    def test_weekly_counts_and_age(self):
        self.manifest["weeks"][1]["games"] = 4
        for key, hours, score in [("u", -7, [1, 0]), ("v", -6, None), ("w", -5, None)]:
            self.events[key] = dict(event(hours, score), week=1)
        row = self.report()["weeks"][0]
        self.assertEqual(row["games"], 4)
        self.assertEqual(row["verified"], 1)
        self.assertEqual(row["unverified"], 1)
        self.assertEqual(row["missing"], 2)
        self.assertEqual(row["overdue"], 1)
        self.assertEqual(row["updated"], NOW.isoformat())
        self.assertNotIn("score", row)

    def review(self):
        audit = schedule_audit(self.events, [], set(), NOW, {})
        audit.update(inventory=self.report(), weeklyCount=len(self.events), verified=1)
        return dict(audit=audit, weeklyV1=weekly_index(self.events, {"a"}),
                    evaluation=dict(finals=sum(e["score"] is not None for e in self.events.values())))

    def test_inventory_recounts_missing_finals_and_exact_kickoff_boundaries(self):
        tick = timedelta(microseconds=1)
        self.events.update({
            "final": dict(event(-7, [3, 0]), week=1),
            "due": dict(event(-6), week=1),
            "early": dict(event(-6), week=1, time=NOW - timedelta(hours=6) + tick),
            "now": dict(event(0), week=1),
            "next": dict(event(0), week=1, time=NOW + tick),
            "tbd": dict(event(None), week=1),
        })
        self.manifest["weeks"][1]["games"] = 7
        data = self.review()
        audit = data["audit"]
        inventory = audit["inventory"]
        week = inventory["weeks"][0]
        self.assertEqual(inventory["nextStart"], (NOW + tick).isoformat())
        self.assertEqual(audit["oldestPending"], event(-6)["time"].isoformat())
        self.assertEqual((week["missing"], week["overdue"], week["undated"]), (5, 1, 1))
        check_week_inventory("cfb", data, NOW)
        for record, changes in [
            (week, dict(games=6, verified=True, missing=4, overdue=2, undated=0, unverified=0,
                        lastStart=NOW.isoformat(), updated=event(-7)["time"].isoformat())),
            (audit, dict(weeklyCount=9, verified=0, undated=True, overdue=0, oldestPending=None)),
            (inventory, dict(nextStart=NOW.isoformat(), lastStart=week["lastStart"])),
            (data["evaluation"], dict(finals=1)),
        ]:
            for key, value in changes.items():
                with self.subTest(key=key), patch.dict(record, {key: value}), self.assertRaises(ValueError):
                    check_week_inventory("cfb", data, NOW)

    def test_inventory_checks_completed_weeks_and_untimed_files(self):
        self.events["b"]["time"] = None
        data = self.review()
        check_week_inventory("nfl", data, NOW)
        first, last = data["audit"]["inventory"]["weeks"]
        for weeks in ([first], [last], [first, last, last], [first, last, dict(last, week=5)],
                      [dict(first, updated=first["lastStart"]), last],
                      [first, dict(last, updated=event(1)["time"].isoformat())],
                      [first, dict(last, lastStart=first["lastStart"])]):
            with self.assertRaises(ValueError):
                data["audit"]["inventory"]["weeks"] = weeks
                check_week_inventory("nfl", data, NOW)

    def test_one_file_cannot_have_two_generation_times(self):
        self.events["other"] = dict(event(170), week=4, generated=NOW - timedelta(seconds=1))
        self.manifest["weeks"][0]["games"] = 2
        with self.assertRaises(ValueError):
            self.report()

    def test_missing_indexed_file_rejected(self):
        (self.files / "1.json").unlink()
        (self.files / "01.json").touch()
        with self.assertRaises(ValueError):
            self.report()


class CoverageTests(unittest.TestCase):
    def test_window_and_sources(self):
        events = {k: event(h) for k, h in enumerate([0, 1, 2, 3, 168, 169, None])}
        games = [
            game(1, 1),
            game(4, 168),
            game(5, 169),
            game(7, 7, False),
            game(8, 169, False),
        ]
        report = schedule_audit(
            events, games, {1, 3, 4, 5, 7, 8}, NOW, {3: "Kickoffs differ"}
        )
        self.assertEqual(report["expected"], 4)
        self.assertEqual(report["matched"], 2)
        self.assertEqual(report["absent"], 1)
        self.assertEqual(report["withheld"], 1)
        self.assertEqual(report["onlyBoard"], 1)
        self.assertEqual(report["undated"], 1)

    def test_all_weekly_sources_keep_their_own_clock(self):
        events = {i: event(i) for i in (3, 1, 2)}
        for i, row in events.items():
            row["generated"] = NOW - timedelta(hours=i * 12)
        games = [game(1, 1), game(4, 1.5, False)]
        audit = schedule_audit(
            events, games, {1, 3, 4}, NOW, {3: "Teams or order differ"}
        )
        rows = audit["starts"]
        self.assertEqual(
            [r["status"] for r in rows], ["Shown", "Board only", "Absent", "Withheld"]
        )
        self.assertEqual(
            [r["weeklyAt"] for r in rows],
            [
                events[1]["generated"].isoformat(),
                None,
                events[2]["generated"].isoformat(),
                events[3]["generated"].isoformat(),
            ],
        )
        self.assertEqual(len(rows), audit["expected"] + audit["onlyBoard"])
        self.assertEqual(rows[1]["away"], "Away")
        self.assertEqual(rows[3]["away"], "A")

    def test_no_elapsed_or_unknown_starts_in_window(self):
        events = {1: event(None), 2: event(0), 3: event(-1, [0, 0]), 4: event(169)}
        games = [game(5, 0, False), game(6, 169, False)]
        self.assertEqual(schedule_audit(events, games, {5, 6}, NOW, {})["starts"], [])

    def test_missing_comparator(self):
        report = schedule_audit({}, [game("post", 1, False)], {"post"}, NOW, {})
        self.assertEqual(report["expected"], 0)
        self.assertEqual(report["onlyBoard"], 1)
        self.assertIsNone(report["oldestPending"])

    def test_lag_threshold_and_zero(self):
        events = {1: event(-5.99), 2: event(-6), 3: event(-24), 4: event(-100, [0, 0])}
        report = schedule_audit(events, [], set(), NOW, {})
        self.assertEqual(report["overdue"], 2)
        self.assertEqual(report["oldestPending"], events[3]["time"].isoformat())


class NotebookChecks(unittest.TestCase):
    def setUp(self):
        self.names = {"A": {"Visitors"}, "B": {"Hosts"}}
        self.teams = {"Visitors", "Hosts"}

    def review(self, row, verified=False, outcomes=None, checks=None):
        return notebook_checks(
            {"X": dict(resolved=True, **row)},
            self.names,
            self.teams,
            outcomes or {},
            {"X"} if verified else set(),
            checks or {},
            {"X": ArchiveEntry("Score recorded", row["time"], "A", "B")},
            NOW,
        )

    def test_verified_notebook_outcomes_require_resolved_distinct_teams(self):
        games = {
            "missing": dict(event(-8, [7, 0]), resolved=False),
            "matched": dict(event(-8, [0, 7]), resolved=True),
            "unverified": dict(event(-8, [7, 3]), resolved=True),
        }
        verified = {"missing", "matched"}
        outcomes = notebook_outcomes(games, self.names, self.teams, verified)
        self.assertEqual(outcomes, {
            "matched": [games["matched"]["time"].isoformat(), "Visitors", "Hosts", 0, 7]
        })
        checks = notebook_checks(games, self.names, self.teams, outcomes, verified, {}, {}, NOW)
        self.assertEqual(checks["missing"]["reason"], "Missing weekly team key")
        self.assertIsNone(checks["missing"]["pair"])
        self.assertEqual(verified, {"missing", "matched"})
        for invalid in ({"Visitors"}, {"Hosts", "Other"}, {"Other"}):
            self.names["B"] = invalid
            self.assertFalse(notebook_outcomes(games, self.names, self.teams, verified))

    def test_unconfirmed_score_never_copied(self):
        final = event(-8, [24, 21])
        check = self.review(final, checks={"X": "Score conflict"})["X"]
        self.assertEqual(check["reason"], "Score conflict")
        self.assertEqual(check["archive"], "Score recorded")
        self.assertEqual(check["pair"], ["Visitors", "Hosts"])
        self.assertEqual(
            set(check), {"time", "pair", "reason", "updated", "archive", "overdue"}
        )
        self.assertFalse(check["overdue"])
        self.assertFalse(self.review(final, True, {"X": [1]}))
        self.assertEqual(self.review(final)["X"]["reason"], "Archive entry missing")

    def test_missing_score_clocks(self):
        row = event(-6)
        row["generated"] = NOW - timedelta(hours=7)
        info = self.review(row)["X"]
        self.assertEqual(info["reason"], "Weekly file predates kickoff")
        self.assertTrue(info["overdue"])
        self.assertEqual(info["updated"], row["generated"].isoformat())
        self.assertEqual(info["archive"], "Score recorded")
        self.assertEqual(
            self.review(event(-1))["X"]["reason"], "Post-kickoff file missing score"
        )
        self.assertEqual(self.review(event(0))["X"]["reason"], "Awaiting kickoff")
        self.assertEqual(self.review(event(None))["X"]["reason"], "Kickoff unknown")

    def test_verified_but_unmapped(self):
        self.names["B"].add("Other")
        info = self.review(event(-8, [24, 21]), True)["X"]
        self.assertIsNone(info["pair"])
        self.assertEqual(info["reason"], "Ambiguous team code")


class ResultGaps(unittest.TestCase):
    def weekly(self, hours, score=None, age=0):
        return {
            **event(hours, score),
            "generated": NOW - timedelta(hours=age),
            "codes": ["V", "H"],
            "week": 3,
        }

    def test_weekly_denominator_includes_finals_outside_archive(self):
        events = {
            "tie": self.weekly(-40, [0, 0]),
            "missing": self.weekly(-20, [0, 7]),
            "conflict": self.weekly(-10, [14, 7]),
        }
        checks = {"tie": "Scores agree", "conflict": "Score conflict"}
        gaps = result_gaps(events, {"tie"}, checks, NOW)
        self.assertEqual(
            [g["reason"] for g in gaps], ["Score conflict", "Archive entry missing"]
        )
        self.assertTrue(all(g["final"] and "score" not in g for g in gaps))
        self.assertEqual(gaps[0]["time"], events["conflict"]["time"].isoformat())

    def test_file_context_only_for_missing_ids(self):
        weeks = ArchiveWeeks()
        weeks.register(Path("2026_w03.json"), 2026, 3)
        weeks.observe(3, {"week": 3}, 3, unique=True)
        final = self.weekly(-9, [17, 13])
        events = {
            "final": final,
            "late": {**self.weekly(-7), "week": 4},
            "found": final,
        }
        archive = {"found": ArchiveEntry("Reconstructed archive")}
        gaps = result_gaps(events, set(), {}, NOW, archive, archive_weeks=weeks)
        self.assertEqual(
            {g["id"]: g.get("archiveWeek") for g in gaps},
            {"final": "present", "late": "absent", "found": None},
        )
        for row in gaps:
            row.pop("archiveWeek", None)
        self.assertEqual(gaps, result_gaps(events, set(), {}, NOW, archive))

    def test_archive_conflict_evidence_is_schedule_only(self):
        row = self.weekly(-9, [17, 13])
        moved = row["time"] + timedelta(microseconds=1)
        archive = {
            "time": ArchiveEntry("Score recorded", moved, "V", "H"),
            "teams": ArchiveEntry("No score", row["time"], "H", "V"),
            "both": ArchiveEntry("Score recorded", moved, "A", "B"),
            "missing": ArchiveEntry("Invalid score", None, None, "H"),
            "invalid": ArchiveEntry("No score", moved, ["V"], "X" * 41),
        }
        events = dict.fromkeys(archive, row)
        checks = dict.fromkeys(events, "Kickoff or identity conflict")
        gaps = result_gaps(events, set(), checks, NOW, archive)
        self.assertEqual(len(gaps), len(events))
        for gap in gaps:
            entry = archive[gap["id"]]
            self.assertEqual(gap["reason"], "Kickoff or identity conflict")
            self.assertEqual(gap["archive"], "Different kickoff or teams")
            self.assertNotIn("score", gap)
            self.assertEqual(
                gap["archiveMatchup"],
                dict(
                    time=entry.kickoff.isoformat() if entry.kickoff else None,
                    away=None if gap["id"] == "invalid" else entry.away,
                    home=None if gap["id"] == "invalid" else entry.home,
                ),
            )

    def test_no_matchup_for_ambiguous_reconstructed_or_same_schedule(self):
        row = self.weekly(-8, [0, 7])
        archive = {
            "same": ArchiveEntry("Score recorded", row["time"], "V", "H"),
            "duplicate": ArchiveEntry("Ambiguous event identity"),
            "replay": ArchiveEntry("Reconstructed archive"),
        }
        events = dict.fromkeys([*archive, "absent"], row)
        gaps = result_gaps(events, set(), {}, NOW, archive)
        self.assertEqual(len(gaps), 4)
        self.assertFalse(any("archiveMatchup" in gap for gap in gaps))

    def test_overdue_archive_does_not_supply_a_final(self):
        events = {"old": self.weekly(-7, age=8), "conflict": self.weekly(-6)}
        archive = dict.fromkeys(
            events, ArchiveEntry("Score recorded", events["old"]["time"], "V", "H")
        )
        gaps = result_gaps(events, set(), {}, NOW, archive)
        self.assertEqual(
            [g["archive"] for g in gaps],
            ["Different kickoff or teams", "Score recorded"],
        )
        self.assertEqual(gaps[-1]["reason"], "Weekly file predates kickoff")
        self.assertFalse(any(g["final"] or "score" in g for g in gaps))

    def test_source_clock_and_lag(self):
        events = {
            "old": self.weekly(-7, age=8),
            "recent": self.weekly(-6, age=1),
            "live": self.weekly(-5),
            "future": self.weekly(1),
            "unknown": self.weekly(None),
        }
        gaps = result_gaps(events, set(), {}, NOW)
        self.assertEqual(
            [g["reason"] for g in gaps],
            ["Post-kickoff file missing score", "Weekly file predates kickoff"],
        )
        self.assertFalse(any(g["final"] for g in gaps))
        self.assertEqual(
            len(gaps), schedule_audit(events, [], set(), NOW, {})["overdue"]
        )
        self.assertEqual(gaps[1]["updated"], events["old"]["generated"].isoformat())

    def test_ambiguous_archive_counted_once_until_verified(self):
        events = {"id": self.weekly(-9, [7, 3])}
        gaps = result_gaps(events, set(), {"id": "Ambiguous event identity"}, NOW)
        self.assertEqual(len(gaps), 1)
        self.assertEqual(gaps[0]["reason"], "Ambiguous event identity")
        self.assertFalse(result_gaps(events, {"id"}, {"id": "Scores agree"}, NOW))

    def test_comparison_index_suppresses_unverified_scores(self):
        events = {
            "3": self.weekly(None),
            "1": self.weekly(-9, [0, 0]),
            "2": self.weekly(-9, [17, 24]),
        }
        rows = weekly_index(events, {"1"})
        self.assertEqual([r[0] for r in rows], ["1", "2", "3"])
        self.assertEqual([r[-1] for r in rows], [[0, 0], "unverified", None])
        self.assertEqual(rows[2][1:5], [3, "V", "H", None])
        self.assertEqual(events["2"]["score"], [17, 24])


class WeeklyListings(unittest.TestCase):
    def listings(self, events, board_ids=(), names=None):
        return weekly_listings(
            events,
            set(board_ids),
            names or {"A": {"Visitors"}, "B": {"Hosts"}},
            {"Visitors", "Hosts"},
            NOW,
        )[0]

    def test_window_order_and_board_exclusions(self):
        events = {
            key: {**event(hours), "resolved": True}
            for key, hours in [
                ("end", 168),
                ("first", 1),
                ("late", 169),
                ("started", 0),
                ("unknown", None),
                ("visible", 2),
                ("conflict", 3),
                ("untimed", 4),
                ("final", 5),
            ]
        }
        events["final"]["score"] = [0, 0]
        rows = self.listings(events, ["visible", "conflict", "untimed"])
        self.assertEqual([r["id"] for r in rows], ["first", "end"])
        self.assertEqual(
            set(rows[0]),
            {"id", "time", "weeklyAt", "away", "home", "codes", "scheduleOnly"},
        )
        self.assertEqual(rows[0]["away"], "Visitors")
        self.assertTrue(rows[0]["scheduleOnly"])
        self.assertEqual(rows[0]["weeklyAt"], NOW.isoformat())

    def test_no_inferred_pairing(self):
        events = {"one": {**event(1), "resolved": True}}
        for missing in [set(), {"Visitors", "Hosts"}, {"Unknown"}, {"Hosts"}]:
            with self.subTest(keys=missing):
                self.assertFalse(
                    self.listings(events, names={"A": missing, "B": {"Hosts"}})
                )
        events["one"]["resolved"] = False
        self.assertFalse(self.listings(events))


class MatchupReasons(unittest.TestCase):
    def setUp(self):
        self.names = {"A": {"Visitors"}, "B": {"Hosts"}}
        self.teams = {"Visitors", "Hosts"}
        self.events = {"ONE": {**event(2), "resolved": True}}
        self.game = dict(
            id="ONE",
            kickoff=event(2)["time"].isoformat(),
            away="A",
            home="B",
            away_name="Visitors",
            home_name="Hosts",
        )

    def build(self, *rows):
        board = {"slate": {"games": rows}}
        return matchups("nfl", board, self.events, self.names, self.teams, NOW)

    def test_unresolved_team_codes_do_not_create_cards(self):
        for code in (None, " ", "TBA", " a "):
            self.names[code] = {"Hosts"}
            self.events["ONE"]["codes"] = ["A", code]
            for rows in ([], [dict(self.game, home=code)]):
                with self.subTest(code=code, board=bool(rows)):
                    games, listings, audit, _, _ = self.build(*rows)
                    self.assertFalse(games or listings)
                    self.assertEqual((audit["expected"], audit["hidden"]), (1, 1))
                    self.assertEqual(audit["withheld"], int(bool(rows)))

    def test_longer_team_label_cannot_confirm_a_shorter_mapping(self):
        self.teams.update({"Visitors State", "Visitors State Tech", "Hosts College"})
        for side, label in [
            ("away", "Visitors State"),
            ("away", "Visitors  State Wolves"),
            ("away", "Visitors State\tWolves"),
            ("away", "Visitors State Tech Owls"),
            ("home", "Hosts College Foxes"),
        ]:
            with self.subTest(side=side, label=label):
                row = dict(self.game, **{side + "_name": label})
                games, listings, audit, conflicts, _ = self.build(row)
                self.assertFalse(games or listings)
                self.assertEqual((audit["expected"], audit["withheld"], conflicts), (1, 1, 1))
                self.assertEqual(audit["starts"][0]["reason"], "Board team name differs")
                self.assertNotIn(label, json.dumps(audit))
        # Exact names, mascots and partial words do not imply a longer school.
        for label in ("Visitors", "Visitors Hawks", "Visitors Statewide Hawks"):
            games, _, audit, _, _ = self.build(dict(self.game, away_name=label))
            self.assertEqual((games[0]["away"], audit["matched"]), ("Visitors", 1))

    def test_weekly_name_outside_ratings_can_contradict_a_shorter_name(self):
        self.names["C"] = {"Visitors North"}
        games, listings, audit, conflicts, _ = self.build(
            dict(self.game, away_name="Visitors North Owls")
        )
        self.assertFalse(games or listings)
        self.assertEqual((audit["withheld"], conflicts), (1, 1))
        self.assertEqual(audit["starts"][0]["reason"], "Board team name differs")
        # A conflict must not change the mapping used without the board.
        self.assertEqual(self.build()[1][0]["away"], "Visitors")

    def test_college_name_conflict_keeps_other_cards_and_weekly_fallback(self):
        self.teams.update({"Visitors State", "Visitors State Tech"})
        self.names["C"] = {"Visitors State"}
        self.names["D"] = {"Visitors State Tech"}
        events = {
            "1": dict(event(2), codes=["C", "B"], resolved=True),
            "2": dict(event(2), codes=["D", "B"], resolved=True),
            "3": dict(event(2), resolved=True),
        }
        for order in (["1", "2", "4"], ["4", "2", "1"]):
            rows = [
                dict(self.game, game_id=gid, away="D" if gid == "2" else "C",
                     away_name="Visitors State Tech Owls") for gid in order
            ]
            games, listings, audit, conflicts, _ = matchups(
                "cfb", {"slate": {"games": rows}}, events, self.names, self.teams, NOW
            )
            self.assertEqual([(g["id"], g["away"]) for g in games], [("2", "Visitors State Tech")])
            self.assertEqual([g["id"] for g in listings], ["3"])
            self.assertEqual((audit["expected"], audit["matched"], audit["onlyBoard"]), (3, 1, 0))
            self.assertEqual((audit["withheld"], audit["absent"], conflicts), (1, 1, 2))
            self.assertEqual({g["id"] for g in audit["excludedBoard"]}, {"1", "4"})

    def test_bad_board_label_withholds_only_the_affected_game(self):
        self.events["TWO"] = dict(event(2), resolved=True)
        for fields in ({}, {"home_name": None}, {"home_name": []}, {"home_name": 1}):
            bad = self.game.copy()
            del bad["home_name"]
            bad.update(fields)
            games, listings, audit, conflicts, _ = self.build(bad, dict(self.game, id="TWO"))
            self.assertEqual([g["id"] for g in games], ["TWO"])
            self.assertFalse(listings)
            self.assertEqual((conflicts, audit["withheld"], audit["matched"]), (1, 1, 1))
            self.assertEqual(audit["excludedBoard"][0]["reason"], "Board team name differs")

    def college(self, *rows):
        return matchups(
            "cfb", {"slate": {"games": rows}}, {"1": self.events["ONE"]},
            self.names, self.teams, NOW,
        )

    def test_board_ids_must_be_valid_even_without_a_weekly_listing(self):
        for key in ("TBD", "ABC_123", "１", " 1", "1" * 41, -1, True, 1.0, Decimal("1"), [], {}):
            for kickoff in (self.game["kickoff"], NOW.isoformat(), None):
                with self.subTest(key=key, kickoff=kickoff), self.assertRaisesRegex(
                    SourceFormatError, "^Invalid board event ID$"
                ):
                    self.college(dict(self.game, game_id=key, kickoff=kickoff))
        for build in (self.build, self.college):
            with self.assertRaises(SourceFormatError):
                build(dict(self.game, id=None))
        for key in (1, False, "not valid", []):
            with self.assertRaises(SourceFormatError):
                self.build(dict(self.game, id=key, kickoff=None))

    def test_college_ids_preserve_leading_zeroes_and_reject_duplicate_upcoming(self):
        row = dict(self.game, game_id=1)
        games, listings, audit, _, _ = self.college(row, dict(row, game_id="01"))
        self.assertEqual([(g["id"], g["matched"]) for g in games], [("1", True), ("01", False)])
        self.assertFalse(listings)
        self.assertEqual((audit["matched"], audit["onlyBoard"]), (1, 1))
        with self.assertRaises(ValueError):
            self.college(row, dict(row, game_id="1"))

    def test_only_missing_or_null_kickoff_is_undated(self):
        for value in (False, 0, "", [], {}):
            with self.subTest(value=value), self.assertRaisesRegex(
                SourceFormatError, "^Invalid source timestamp$"
            ):
                self.build(dict(self.game, kickoff=value))
        games, listings, audit, _, undated = self.build({}, {"kickoff": None})
        self.assertEqual((games, len(listings), audit["absent"], undated), ([], 1, 1, 2))

    def test_elapsed_copy_takes_precedence_over_untimed_in_both_orders(self):
        old = dict(self.game, game_id=1, kickoff=NOW.isoformat())
        untimed = {"game_id": "1"}
        future = dict(self.game, game_id="1")
        for rows in ((old, untimed), (untimed, old)):
            games, listings, audit, _, undated = self.college(*rows)
            self.assertFalse(games or listings)
            self.assertEqual((audit["absent"], audit["hidden"], undated), (1, 1, 1))
            self.assertEqual(audit["starts"][0]["reason"], "Board kickoff already passed")
            for copies in ((*rows, future), (future, *rows)):
                games, _, audit, _, undated = self.college(*copies)
                self.assertEqual((len(games), audit["matched"], undated), (1, 1, 1))

    def test_recent_board_ids_without_weekly_listings_survive_kickoff(self):
        old = NOW - timedelta(days=1)
        last = old + timedelta(microseconds=1)
        due = NOW - timedelta(hours=6)
        rows = [
            dict(game_id=1, kickoff=NOW.isoformat()),  # already in the weekly file
            dict(game_id=2, kickoff=old.isoformat()),
            dict(game_id="02", kickoff=last.isoformat(), note="omit"),
            dict(game_id=3, kickoff=last.isoformat()),
            dict(game_id="3", kickoff=due.isoformat()),
            dict(game_id=3, kickoff=due.astimezone(timezone(timedelta(hours=-5))).isoformat()),
            dict(game_id=4, kickoff=NOW.isoformat()),
            dict(game_id=4, kickoff=None),
            dict(kickoff=NOW.isoformat()),
            dict(game_id=5, kickoff=last.isoformat()),
            dict(self.game, game_id=5),
        ]
        for copies in (rows, reversed(rows)):
            games, _, audit, _, _ = self.college(*copies)
            self.assertEqual([g["id"] for g in games], ["5"])
            self.assertEqual(audit["recentBoardOnly"], [
                dict(id="02", times=[last.isoformat()]),
                dict(id="3", times=[last.isoformat(), due.isoformat()]),
                dict(id="4", times=[NOW.isoformat()]),
            ])
            self.assertEqual((audit["overdue"], audit["onlyBoard"], audit["expected"]), (0, 1, 1))

    def test_recent_board_untimed_week_is_a_schedule_check_only(self):
        self.events["ONE"].update(time=None, week=0)
        first = NOW - timedelta(days=1)
        last = NOW - timedelta(hours=6)
        rows = [dict(game_id=1, kickoff=t.isoformat(), extra="omit")
                for t in (first, first + timedelta(microseconds=1), last, last)]
        rows.extend([dict(game_id="01", kickoff=NOW.isoformat()), dict(game_id=1)])
        for order in (rows, rows[::-1]):
            games, listings, audit, _, _ = self.college(*order)
            self.assertFalse(games or listings)
            self.assertEqual(audit["recentBoardUntimed"], [
                dict(id="1", week=0, times=[(first + timedelta(microseconds=1)).isoformat(), last.isoformat()])
            ])
            self.assertEqual(audit["recentBoardOnly"], [dict(id="01", times=[NOW.isoformat()])])
            self.assertEqual((audit["undated"], audit["overdue"], audit["expected"]), (1, 0, 0))
        future = dict(self.game, game_id=1)
        for copies in ((future, *rows), (*rows, future)):
            _, _, audit, conflicts, _ = self.college(*copies)
            self.assertEqual(conflicts, 1)
            self.assertNotIn("recentBoardUntimed", audit)
        for start in (last, NOW, NOW + timedelta(hours=1)):
            self.events["ONE"]["time"] = start
            self.assertNotIn("recentBoardUntimed", self.college(*rows)[2])

    def test_rejected_future_board_copy_also_supersedes_elapsed_id(self):
        old = dict(id="UNKNOWN", kickoff=NOW.isoformat())
        later = dict(self.game, id="UNKNOWN")
        for copies in ((old, later), (later, old)):
            _, _, audit, conflicts, _ = self.build(*copies)
            self.assertEqual(conflicts, 1)
            self.assertNotIn("recentBoardOnly", audit)
        self.assertEqual(self.build(old)[2]["recentBoardOnly"],
                         [dict(id="UNKNOWN", times=[NOW.isoformat()])])

    def test_board_match_requires_exact_kickoff(self):
        def at(clock):
            return self.build(dict(self.game, kickoff="2026-12-13T" + clock))

        games, _, audit, _, _ = at("09:00:00.000000000-05:00")
        self.assertEqual((len(games), audit["matched"]), (1, 1))
        games, _, audit, _, _ = at("14:00:00.000001Z")
        self.assertFalse(games)
        self.assertEqual(audit["starts"][0]["reason"], "Kickoffs differ")
        for clock in ("14:00:00.0000001Z", "15:00+00:60"):
            with self.subTest(clock=clock), self.assertRaises(SourceFormatError):
                at(clock)

    def test_timed_conflicts_do_not_become_listing(self):
        for patch, reason in [
            (dict(kickoff=event(3)["time"].isoformat()), "Kickoffs differ"),
            (dict(away="B", home="A"), "Teams or order differ"),
            (dict(home_name="Other"), "Board team name differs"),
        ]:
            with self.subTest(reason=reason):
                games, listings, audit, conflicts, _ = self.build(
                    {**self.game, **patch}
                )
                self.assertFalse(games or listings)
                self.assertEqual(
                    (conflicts, audit["withheld"], audit["hidden"]), (1, 1, 1)
                )
                self.assertEqual(audit["starts"][0]["reason"], reason)

    def test_withheld_board_evidence_is_scoped_to_the_weekly_window(self):
        # An older copy must not override the single upcoming board row.
        later = event(9 * 24)["time"].isoformat()
        timed = dict(self.game, kickoff=later, away="B", home="A",
                     wind={"source": "forecast", "mph": 14}, note="synthetic")
        old = dict(self.game, kickoff=NOW.isoformat())
        for copies in [(old, timed), (timed, old)]:
            games, listings, audit, _, _ = self.build(*copies)
            row, = audit["starts"]
            self.assertFalse(games or listings)
            self.assertEqual(row["time"], self.game["kickoff"])
            self.assertEqual(row["boardMatchup"], dict(time=later, away="B", home="A"))
            self.assertEqual((audit["expected"], audit["withheld"]), (1, 1))
        for other in (old, self.game, dict(self.game, home_name="Other")):
            self.assertNotIn("boardMatchup", self.build(other)[2]["starts"][0])
        self.events["ONE"]["time"] = event(8 * 24)["time"]
        self.assertFalse(self.build(self.game)[2]["starts"])

    def exclusion_snapshot(self):
        self.events.update({
            "LATE": dict(event(169), resolved=True),
            "PENDING": dict(event(None), resolved=True),
            "PAST": dict(event(0), resolved=True),
            "EDGE": dict(event(168), resolved=True),
        })
        for row in self.events.values():
            row["week"] = 1
        end = NOW + timedelta(days=7)
        games, listings, audit, conflicts, undated = self.build(
            self.game,
            dict(self.game, id="LATE"),
            dict(self.game, id="PENDING"),
            dict(self.game, id="PAST"),
            dict(self.game, id="MISSING", kickoff=end.isoformat()),
            dict(self.game, id="EDGE", kickoff=(end + timedelta(microseconds=1)).isoformat()),
        )
        audit["weeklyCount"] = len(self.events)
        audit["inventory"] = dict(weeks=[dict(week=1, updated=NOW.isoformat(), undated=1)])
        return dict(games=games, weeklyListings=listings, audit=audit, conflicts=conflicts,
                    weeklyV1=weekly_index(self.events, set()), generated=NOW.isoformat(),
                    undatedBoard=undated)

    def test_exclusions_use_board_window_and_show_overlap_with_hidden_starts(self):
        data = self.exclusion_snapshot()
        lines = schedule_coverage_lines("nfl", data, NOW)
        self.assertEqual(lines[:2], [
            "NFL next 7 days | 1 of 2 weekly starts matched | 0 board only | board age within 24 hours",
            "  Week 1 | 1 matched, 0 schedule only, 1 hidden | stale at build 0, expiring before kickoff 1",
        ])
        self.assertEqual([s for s in lines if "Excluded board" in s], [
            "  Excluded board games | next 7 days 4 | no weekly listing 1, weekly time pending 1, "
            "weekly kickoff reached 1, weekly kickoff beyond 7 days 1",
            "  Excluded board games | later 1 | hidden in weekly window 1",
        ])
        self.assertIn("  7-day window entries in next 24 hours | Week 1 | first 2026-12-13T13:00:00+00:00 | "
                      "0 of 1 matched now, 1 excluded | stale at entry if unchanged | weekly 0, matched board 0",
                      lines)
        for token in ("PENDING", "EDGE", "MISSING", "Visitors", "Hosts"):
            self.assertNotIn(token, "\n".join(lines))

    def test_excluded_board_deadline_keeps_board_clock_and_ignores_weekly_order(self):
        data = self.exclusion_snapshot()
        excluded = data["audit"]["excludedBoard"]
        # Board entries for a past, pending and later weekly listing.
        first = NOW + timedelta(hours=2)
        for row in excluded:
            if row["id"] == "PAST":
                row["time"] = first.astimezone(timezone(timedelta(hours=-5))).isoformat()
            elif row["id"] == "LATE":
                row["time"] = first.isoformat()
            elif row["id"] == "PENDING":
                row["time"] = (NOW + timedelta(hours=24)).isoformat()
            elif row["id"] == "MISSING":
                row["time"] = (NOW + timedelta(hours=24, microseconds=1)).isoformat()
        excluded.reverse()
        data["generated"] = (first - timedelta(hours=24)).isoformat()
        lines = schedule_coverage_lines("nfl", data, NOW)
        self.assertIn("  Next excluded board kickoff | 2026-12-13T14:00:00+00:00 | 2 at that time | "
                      "3 in next 24 hours | board within 24h at next kickoff if unchanged", lines)
        self.assertIn("  Next unmatched kickoff | 2026-12-20T12:00:00+00:00 | "
                      "schedule only 0, hidden 1, board only 0", lines)
        data["generated"] = (first - timedelta(hours=24, microseconds=1)).isoformat()
        self.assertIn("board over 24h at next kickoff if unchanged",
                      " ".join(schedule_coverage_lines("nfl", data, NOW)))

    def test_deadline_reconciles_with_board_copy_on_withheld_weekly_start(self):
        data = self.exclusion_snapshot()
        row = next(r for r in data["audit"]["excludedBoard"] if r["id"] == "EDGE")
        weekly = next(r for r in data["audit"]["starts"] if r["id"] == "EDGE")
        row["time"] = weekly["boardMatchup"]["time"] = (NOW + timedelta(minutes=30)).isoformat()
        lines = schedule_coverage_lines("nfl", data, NOW)
        self.assertTrue(any("Next excluded board kickoff | 2026-12-13T12:30:00" in s for s in lines))
        self.assertTrue(any("Next unmatched kickoff | 2026-12-20T12:00:00" in s for s in lines))
        for key, value in (("time", weekly["time"]), ("away", "X"), ("reason", "Other")):
            original = row[key]
            row[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                schedule_coverage_lines("nfl", data, NOW)
            row[key] = original
        del weekly["boardMatchup"]
        with self.assertRaises(ValueError):
            schedule_coverage_lines("nfl", data, NOW)

    def test_exclusions_surface_even_when_all_weekly_starts_match(self):
        self.events["ONE"]["week"] = 1
        games, listings, audit, conflicts, undated = self.build(
            self.game, dict(self.game, id="PRIVATE")
        )
        audit["weeklyCount"] = len(self.events)
        audit["inventory"] = dict(weeks=[dict(week=1, updated=NOW.isoformat())])
        audit["excludedBoard"][0]["reason"] = "private text"
        data = dict(audit=audit, games=games, weeklyV1=weekly_index(self.events, set()),
                    generated=NOW.isoformat(), conflicts=conflicts, weeklyListings=listings,
                    undatedBoard=undated)
        lines = schedule_coverage_lines("nfl", data, NOW)
        self.assertIn("1 of 1 weekly starts matched", lines[0])
        self.assertIn("  Excluded board games | next 7 days 1 | no weekly listing 1", lines)
        self.assertNotIn("private", "\n".join(lines).lower())

    def test_exclusion_summary_rejects_inconsistent_evidence(self):
        for change in ("count", "duplicate", "elapsed", "visible", "lost overlap",
                       "missing index", "empty exclusions"):
            data = self.exclusion_snapshot()
            excluded = data["audit"]["excludedBoard"]
            if change == "count":
                data["conflicts"] -= 1
            elif change == "duplicate":
                excluded[0] = excluded[1]
            elif change == "elapsed":
                excluded[0]["time"] = NOW.isoformat()
            elif change == "visible":
                excluded[0]["id"] = "ONE"
            elif change == "lost overlap":
                excluded[-1]["id"] = "OTHER"
            elif change == "empty exclusions":
                excluded.clear()
                data["conflicts"] = 0
            else:
                data["weeklyV1"] = [r for r in data["weeklyV1"] if r[0] != "PAST"]
            with self.subTest(change=change), self.assertRaises(ValueError):
                schedule_coverage_lines("nfl", data, NOW)

    def test_excluded_board_rows_reconcile_outside_the_weekly_window(self):
        self.events["ONE"]["time"] = event(8 * 24)["time"]
        self.events["TWO"] = dict(event(None), resolved=True)
        late = dict(self.game, id="TWO", kickoff=event(9 * 24)["time"].isoformat())
        absent = dict(self.game, id="THREE", home=[], kickoff=event(1)["time"].isoformat(),
                      wind={"source": "forecast", "mph": 12}, note="ignore")
        elapsed = dict(self.game, id="OLD", kickoff=NOW.isoformat())
        pending = dict(self.game, id="TBD", kickoff=None)
        games, listings, audit, conflicts, undated = self.build(
            late, self.game, absent, elapsed, pending
        )
        self.assertFalse(games or listings or audit["starts"])
        self.assertEqual((audit["expected"], audit["hidden"], conflicts, undated), (0, 0, 3, 1))
        self.assertEqual(audit["excludedBoard"], [
            dict(id="THREE", time=absent["kickoff"], away="A", home=None,
                 reason="No weekly NFL listing"),
            dict(id="ONE", time=self.game["kickoff"], away="A", home="B",
                 reason="Kickoffs differ"),
            dict(id="TWO", time=late["kickoff"], away="A", home="B",
                 reason="Kickoffs differ"),
        ])

    def test_excluded_board_keeps_weekly_counts_and_valid_college_cards(self):
        mismatch = dict(self.game, home_name="Other", game_id=1)
        only = dict(self.game, game_id=2)
        unknown = dict(self.game, game_id=3, away="C")
        board = {"slate": {"games": [mismatch, only, unknown]}}
        games, _, audit, conflicts, _ = matchups(
            "cfb", board, {"1": self.events["ONE"]}, self.names, self.teams, NOW
        )
        self.assertEqual([g["id"] for g in games], ["2"])
        self.assertEqual((audit["expected"], audit["withheld"], audit["onlyBoard"]), (1, 1, 1))
        self.assertEqual(conflicts, 2)
        self.assertEqual([(r["id"], r["reason"]) for r in audit["excludedBoard"]], [
            ("1", "Board team name differs"), ("3", "No team mapping"),
        ])

    def test_board_evidence_does_not_copy_malformed_codes(self):
        for invalid in (["B"], "X" * 41, " ", None):
            with self.subTest(code=invalid):
                row, = self.build(dict(self.game, home=invalid))[2]["starts"]
                self.assertEqual(row["reason"], "Teams or order differ")
                self.assertIsNone(row["boardMatchup"]["home"])

    def test_absent_timed_row_and_old_copy_precedence(self):
        for kickoff, reason in [
            (None, "Board kickoff missing"),
            (NOW.isoformat(), "Board kickoff already passed"),
        ]:
            other = {**self.game, "kickoff": kickoff}
            _, listings, audit, _, _ = self.build(other)
            self.assertFalse(listings)
            self.assertEqual(audit["absent"], 1)
            self.assertEqual(audit["starts"][0]["reason"], reason)
            for rows in [(other, self.game), (self.game, other)]:
                games, _, audit, _, _ = self.build(*rows)
                self.assertEqual(len(games), 1)
                self.assertEqual(audit["hidden"], 0)
                self.assertEqual(
                    audit["starts"][0]["reason"], "Teams and kickoff agree"
                )

    def test_missing_board_is_not_always_missing_from_matchups(self):
        _, listings, audit, _, _ = self.build()
        self.assertEqual(len(listings), 1)
        self.assertEqual(audit["hidden"], 0)
        self.assertEqual(audit["starts"][0]["reason"], "Schedule only")
        for keys, reason in [
            (set(), "No team mapping"),
            ({"Visitors", "Hosts"}, "Ambiguous team code"),
            ({"Other"}, "Team outside ratings"),
            ({"Hosts"}, "Teams resolve to the same identity"),
        ]:
            self.names["A"] = keys
            _, listings, audit, _, _ = self.build()
            self.assertFalse(listings)
            self.assertEqual(audit["hidden"], 1)
            self.assertEqual(audit["starts"][0]["reason"], reason)
        self.events["ONE"]["resolved"] = False
        self.assertEqual(
            self.build()[2]["starts"][0]["reason"], "Missing weekly team key"
        )

    def test_college_ids_and_weekly_denominator(self):
        events = {
            "42": {**event(2), "resolved": True},
            "43": {**event(3), "resolved": False},
            "44": {**event(4), "resolved": True},
        }
        board = {
            "slate": {
                "games": [
                    {**self.game, "game_id": 42, "away": "B", "home": "A"},
                    {**self.game, "game_id": 45},
                ]
            }
        }
        games, listings, audit, _, _ = matchups(
            "cfb", board, events, self.names, self.teams, NOW
        )
        self.assertEqual([g["id"] for g in games], ["45"])
        self.assertEqual(audit["idOverlaps"], [
            dict(time=self.game["kickoff"], away="A", home="B", board=["45"], weekly=["42"])
        ])
        starts = {r["id"]: r for r in audit["starts"]}
        self.assertEqual(set(starts), {"42", "43", "44", "45"})
        self.assertEqual(starts["42"]["away"], "A")
        self.assertEqual(starts["42"]["boardMatchup"]["away"], "B")
        self.assertNotIn("boardMatchup", starts["45"])
        self.assertEqual(starts["45"]["codes"], ["A", "B"])
        self.assertEqual(games[0]["codes"], ["A", "B"])
        self.assertEqual([g["id"] for g in listings], ["44"])
        self.assertEqual(
            (audit["hidden"], audit["expected"], audit["onlyBoard"]), (2, 3, 1)
        )
        self.assertEqual(
            [r["reason"] for r in audit["starts"] if r["hidden"]],
            ["Teams or order differ", "Missing weekly team key"],
        )
