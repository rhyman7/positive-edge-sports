import json
import unittest
from hashlib import sha256
from unittest.mock import patch
from datetime import timedelta
from tempfile import TemporaryDirectory
from pathlib import Path
from evaluation import ArchiveEntry, archive_entry
from forward import CUTOFF, DIGEST, EXPECTED, check_frozen_panel, review, load_review
from preflight import SourceFormatError, utc
from season import cohort_coverage_lines, notebook_checks, result_gaps, weekly_index


class ForwardTests(unittest.TestCase):
    def setUp(self):
        self.now = utc("2026-12-15T00:00Z")
        self.start = "2026-12-13T18:00Z"
        self.game = dict(
            id="A",
            home="H",
            away="V",
            kickoff=self.start,
            win=dict(raw=0.25, adj=0.5, market=0.75),
        )
        self.data = dict(
            meta=dict(season=2026, generated="2026-12-13 12:00 UTC"),
            slate=dict(games=[self.game]),
        )
        self.event = dict(
            time=utc(self.start), score=[14, 21], generated=self.now, codes=["V", "H"]
        )

    def score(self):
        return review("nfl", self.data, {"A": self.event}, {"A"}, self.now)

    def coverage(self, events, verified, checks, archive):
        weeks = {}
        for event in events.values():
            week = weeks.setdefault(event["generated"], len(weeks))
            event.update(resolved=True, week=week)
        inventory = dict(weeks=[dict(week=w, updated=t.isoformat()) for t, w in weeks.items()])
        return dict(
            forward=review("nfl", self.data, events, verified, self.now, checks, archive),
            weeklyV1=weekly_index(events, verified),
            notebookChecks=notebook_checks(events, {}, {}, {}, verified, checks, archive, self.now),
            audit=dict(inventory=inventory, gaps=result_gaps(events, verified, checks, self.now, archive)),
        )

    def test_coverage_keeps_the_frozen_denominator_separate(self):
        self.assertEqual(cohort_coverage_lines({"forward": None}, self.now), ["  Frozen cohort unavailable"])
        events = {}
        verified = {"grade", "tie", "changed"}
        games = []
        for gid in ("grade", "tie", "changed", "no listing", "late", "early", "conflict", "pending"):
            start = self.now - timedelta(hours=1) if gid == "early" else utc(self.start)
            if gid == "pending":
                start = self.now
            games.append(dict(self.game, id=gid, kickoff=start.isoformat()))
            if gid == "no listing":
                continue
            row = dict(self.event, time=start, week=0)
            if gid == "tie":
                row["score"] = [7, 7]
            if gid == "changed":
                row["codes"] = ["H", "V"]
            if gid in ("late", "early", "pending"):
                row["score"] = None
            events[gid] = row
        self.data["slate"]["games"] = games
        archive = {gid: ArchiveEntry("Score recorded", utc(self.start), "V", "H",
                                     tuple(events[gid]["score"])) for gid in verified}
        archive["late"] = ArchiveEntry("Score recorded", utc(self.start), "V", "H")
        data = self.coverage(events, verified, dict.fromkeys(verified, "Scores agree"), archive)
        panel = data["forward"]
        self.assertEqual(cohort_coverage_lines(data, self.now), [
            "  Frozen cohort | 8 total, 1 graded, 1 pending, 4 unverified, 1 changed, 1 tied",
            "    Pending games by weekly file age | 0 missing, 0 stale, 0 expiring before kickoff, 1 within limit at kickoff",
            "    Next frozen kickoff | 2026-12-15T00:00:00+00:00 | 1 pending, 0 requiring a weekly recheck",
            "    Schedule changed | 0 kickoff only, 1 teams only, 0 both",
            "    Unverified | 1 missing listing, 1 under 6 hours, 1 overdue, 1 awaiting archive agreement",
            "    Frozen follow-up | need weekly only 1, archive only 1, both sources 2, scores disagree 0",
            "    Frozen file | Week 0 | within 24h at build | 1 overdue | weekly only 1, archive only 1, both sources 1, scores disagree 0",
            "    Frozen file | no weekly listing | weekly only 0, both sources 1",
            "    Frozen listing checks | 1 due",
            "    Next frozen score check | 2026-12-15T05:00:00+00:00 | 1 due, 0 with weekly file over 24h if unchanged",
            "    Later frozen score check within 24h | 2026-12-15T06:00:00+00:00 | 1 due, 0 with weekly file over 24h if unchanged",
        ])
        duplicate = dict(panel, audit=[dict(row, id="same") for row in panel["audit"]])
        with self.assertRaises(ValueError):
            cohort_coverage_lines(dict(data, forward=duplicate), self.now)
        panel["graded"] += 1
        with self.assertRaises(ValueError):
            cohort_coverage_lines(data, self.now)

    def test_pending_weekly_files_cover_all_dates_and_simultaneous_kickoffs(self):
        tick = timedelta(microseconds=1)
        day = timedelta(days=1)
        next_start = self.now + timedelta(hours=2)
        events = {}
        self.data["slate"]["games"] = []
        for key, start, generated in [
            ("private-missing", next_start, None),
            ("private-current", next_start, next_start - day),
            ("private-expiring", next_start, next_start - day - tick),
            ("private-stale", next_start + tick, self.now - day - tick),
            ("private-limit", self.now + day * 9, self.now - day),
        ]:
            self.data["slate"]["games"].append(dict(self.game, id=key, kickoff=start.isoformat()))
            if generated:
                events[key] = dict(self.event, time=start, score=None, generated=generated)
        data = self.coverage(events, set(), {}, {})
        expected = [
            "  Frozen cohort | 5 total, 0 graded, 5 pending, 0 unverified, 0 changed, 0 tied",
            "    Pending games by weekly file age | 1 missing, 1 stale, 2 expiring before kickoff, 1 within limit at kickoff",
            "    Next frozen kickoff | 2026-12-15T02:00:00+00:00 | 3 pending, 2 requiring a weekly recheck",
            "    Frozen listing checks | 0 due | next 2026-12-15T08:00:00+00:00 | 1 at that time",
            "    Next frozen score check | 2026-12-15T08:00:00+00:00 | 2 due, 2 with weekly file over 24h if unchanged",
            "    Later frozen score check within 24h | 2026-12-15T08:00:00.000001+00:00 | 1 due, 1 with weekly file over 24h if unchanged",
        ]
        self.assertEqual(cohort_coverage_lines(data, self.now), expected)
        data["forward"]["audit"].reverse()
        self.assertEqual(cohort_coverage_lines(data, self.now), expected)

    def test_next_pregame_check_uses_independent_exact_schedules(self):
        first = self.now + timedelta(hours=2)
        tick = timedelta(microseconds=1)
        limit = first - timedelta(days=1)
        self.data["slate"]["games"] = []
        events = {}
        for gid in ("at-start", "matched", "weekly", "board", "revised", "later", "changed"):
            start = self.now if gid == "at-start" else first + tick if gid == "later" else first
            self.data["slate"]["games"].append(dict(self.game, id=gid, kickoff=start.isoformat()))
            if gid not in ("board", "revised"):
                events[gid] = dict(self.event, time=start, score=None,
                                   generated=limit - tick if gid == "weekly" else limit)
        events["changed"]["codes"] = ["H", "V"]
        data = self.coverage(events, set(), {}, {})
        data["generated"] = limit.isoformat()
        data["games"] = [
            dict(id=gid, codes=["V", "H"], time=first.isoformat())
            for gid in ("matched", "board", "revised", "unrelated")
        ]
        data["games"][2]["codes"].reverse()

        def summary():
            return [s for s in cohort_coverage_lines(data, self.now) if "Next pregame" in s]

        prefix = ("    Next pregame check | 2026-12-15T02:00:00+00:00 | 4 pending | "
                  "weekly 2 missing, 1 over 24h at kickoff | board ")
        self.assertEqual(summary(), [prefix + "2 without exact card, 0 over 24h at kickoff"])
        data["generated"] = (limit - tick).isoformat()
        self.assertEqual(summary(), [prefix + "2 without exact card, 2 over 24h at kickoff"])
        data["games"][1]["time"] = (first + tick).isoformat()
        self.assertEqual(summary(), [prefix + "3 without exact card, 1 over 24h at kickoff"])
        data["games"].append(data["games"][0])
        with self.assertRaises(ValueError):
            summary()

    def test_frozen_rechecks_skip_current_games_and_include_the_whole_day(self):
        tick = timedelta(microseconds=1)
        day = timedelta(days=1)
        first = self.now + timedelta(hours=2)
        due = first + tick
        end = self.now + day
        starts = {"started": self.now, "current": first, "weekly": due,
                  "board": due, "both": due, "changed": due, "edge": end, "later": end + tick}
        self.data["slate"]["games"] = [
            dict(self.game, id=gid, kickoff=start.isoformat()) for gid, start in starts.items()
        ]
        events = {
            gid: dict(self.event, time=start, score=None,
                      generated=first - day if gid == "weekly" else self.now)
            for gid, start in starts.items() if gid not in ("both", "edge", "later")
        }
        events["changed"]["time"] = first
        data = self.coverage(events, set(), {}, {})
        data["generated"] = (due - day).isoformat()
        data["games"] = [dict(id=gid, codes=["V", "H"], time=start.isoformat())
                         for gid, start in starts.items() if gid not in ("started", "board", "both")]

        def summaries():
            return [line for line in cohort_coverage_lines(data, self.now) if "Frozen rechecks" in line]

        expected = ["    Frozen rechecks | first 2026-12-15T02:00:00.000001+00:00 | "
                    "weekly only 1, board only 1, both 1 | 4 affected in next 24h"]
        self.assertEqual(summaries(), expected)
        self.assertIn(
            "    Next pregame check | 2026-12-15T02:00:00+00:00 | 1 pending | "
            "weekly 0 missing, 0 over 24h at kickoff | board 0 without exact card, 0 over 24h at kickoff",
            cohort_coverage_lines(data, self.now),
        )
        data["forward"]["audit"].reverse()
        self.assertEqual(summaries(), expected)
        data["generated"] = (first - day).isoformat()
        self.assertEqual(summaries(), [
            "    Frozen rechecks | first 2026-12-15T02:00:00.000001+00:00 | "
            "weekly only 0, board only 1, both 2 | 4 affected in next 24h",
        ])

    def test_current_next_kickoff_does_not_hide_later_rechecks(self):
        events = {}
        self.data["slate"]["games"] = []
        for key, days in (("A", 1), ("B", 9), ("C", 9), ("D", 10)):
            start = self.now + timedelta(days=days)
            self.data["slate"]["games"].append(dict(self.game, id=key, kickoff=start.isoformat()))
            events[key] = dict(self.event, time=start, score=None)
        data = self.coverage(events, set(), {}, {})
        self.assertIn("    First frozen kickoff needing a weekly recheck | 2026-12-24T00:00:00+00:00 | 2 affected",
                      cohort_coverage_lines(data, self.now))

    def test_next_score_check_uses_only_exact_unscored_frozen_listings(self):
        tick = timedelta(microseconds=1)
        start = self.now - timedelta(hours=5)
        due = start + timedelta(hours=6)
        limit = due - timedelta(days=1)
        earlier = start - tick
        events = {
            "outside": dict(self.event, time=earlier, score=None),
            "moved": dict(self.event, time=earlier, score=None),
            "reported": dict(self.event, time=earlier),
            "equal": dict(self.event, time=start, score=None, generated=limit),
            "older": dict(self.event, time=start, score=None, generated=limit - tick),
            "later": dict(self.event, time=start + tick, score=None),
        }
        self.data["slate"]["games"] = [
            dict(self.game, id=key, kickoff=(start if key == "moved" else event["time"]).isoformat())
            for key, event in events.items() if key != "outside"
        ] + [dict(self.game, id="absent", kickoff=earlier.isoformat())]
        archive = {"older": ArchiveEntry("Score recorded", start, "V", "H")}
        for offset, expected in [
            (-tick, "2026-12-15T01:00:00+00:00 | 2 due, 1 with weekly file over 24h if unchanged"),
            (timedelta(), "2026-12-15T01:00:00.000001+00:00 | 1 due, 0 with weekly file over 24h if unchanged"),
            (tick, None),
        ]:
            self.now = due + offset
            data = self.coverage(events, set(), {}, archive)
            lines = cohort_coverage_lines(data, self.now)
            checks = [line for line in lines if "Next frozen score check" in line]
            self.assertEqual(checks, ["    Next frozen score check | " + expected] if expected else [])
            self.assertEqual(data["forward"]["graded"], 0)

    def test_frozen_score_check_window_groups_deadlines_and_keeps_distant_next(self):
        tick = timedelta(microseconds=1)
        edge = self.now + timedelta(hours=18)
        events = {}
        games = []
        for gid, start, updated in (
            ("outside", edge + tick, self.now),
            ("at-limit", edge, self.now),
            ("over-limit", edge, self.now - tick),
            ("first", self.now - timedelta(hours=6) + tick, self.now),
            ("already-due", self.now - timedelta(hours=6), self.now),
            ("changed", self.now, self.now),
        ):
            games.append(dict(self.game, id=gid, kickoff=start.isoformat()))
            events[gid] = dict(self.event, time=start, score=None, generated=updated)
        events["changed"]["codes"] = ["H", "V"]
        self.data["slate"]["games"] = games
        data = self.coverage(events, set(), {}, {})
        lines = cohort_coverage_lines(data, self.now)
        self.assertEqual([line for line in lines if "score check" in line], [
            "    Next frozen score check | 2026-12-15T00:00:00.000001+00:00 | 1 due, 0 with weekly file over 24h if unchanged",
            "    Later frozen score check within 24h | 2026-12-16T00:00:00+00:00 | 2 due, 1 with weekly file over 24h if unchanged",
        ])
        self.assertEqual(data["forward"]["graded"], 0)
        self.data["slate"]["games"] = games[:1]
        lines = cohort_coverage_lines(self.coverage(events, set(), {}, {}), self.now)
        self.assertEqual([line for line in lines if "score check" in line], [
            "    Next frozen score check | 2026-12-16T00:00:00.000001+00:00 | 1 due, 1 with weekly file over 24h if unchanged",
        ])

    def test_missing_listing_moves_from_pending_to_unverified_after_kickoff(self):
        self.game["kickoff"] = self.now.isoformat()
        data = self.coverage({}, set(), {}, {})
        lines = cohort_coverage_lines(data, self.now)
        self.assertIn("1 pending, 1 requiring a weekly recheck", lines[-2])
        self.assertIn("Frozen listing checks | 0 due | next 2026-12-15T06:00:00+00:00", lines[-1])
        self.now += timedelta(microseconds=1)
        data = self.coverage({}, set(), {}, {})
        lines = cohort_coverage_lines(data, self.now)
        self.assertIn("1 missing listing", lines[1])
        self.assertFalse(any("frozen kickoff" in line for line in lines))

    def test_frozen_listing_checks_follow_the_original_clock_until_the_id_returns(self):
        tick = timedelta(microseconds=1)
        first = self.now - timedelta(hours=6)
        later = first + tick
        starts = {"private": first, "same": first, "later": later, "future": self.now + timedelta(days=8)}
        self.data["slate"]["games"] = [
            dict(self.game, id=gid, kickoff=time.isoformat()) for gid, time in starts.items()
        ]
        archive = {"private": ArchiveEntry("Score recorded", first, "V", "H")}
        events = {}

        def listing_lines():
            data = self.coverage(events, set(), {}, archive)
            lines = cohort_coverage_lines(data, self.now)
            self.assertNotIn("private", " ".join(lines))
            self.assertEqual(data["forward"]["graded"], 0)
            return [line.strip() for line in lines if "Frozen listing checks" in line]

        self.now -= tick
        self.assertEqual(listing_lines(), [
            "Frozen listing checks | 0 due | next 2026-12-15T00:00:00+00:00 | 2 at that time"
        ])
        self.now += tick
        self.assertEqual(listing_lines(), [
            "Frozen listing checks | 2 due | next 2026-12-15T00:00:00.000001+00:00 | 1 at that time"
        ])
        self.now += tick
        self.assertEqual(listing_lines(), [
            "Frozen listing checks | 3 due | next 2026-12-23T06:00:00+00:00 | 1 at that time"
        ])
        # An exact return moves to weekly checks. Changed listings cannot
        # supply either a missing-ID reminder or a grade for the original.
        events.update({gid: dict(self.event, time=start, score=None) for gid, start in starts.items()})
        events["same"]["time"] = later
        events["later"]["codes"] = ["H", "V"]
        self.assertEqual(listing_lines(), [])

    def test_changed_frozen_schedule_partitions_and_no_replacement_grades(self):
        self.data["slate"]["games"] = [dict(self.game, id=k) for k in ("one", "two", "both")]
        events = {
            "one": dict(self.event, time=None, score=None),
            "two": dict(self.event, codes=["H", "V"]),
            "both": dict(self.event, codes=["TBD", "H"], time=self.now, score=None),
        }
        data = self.coverage(events, {"two"}, {}, {})
        self.assertEqual(cohort_coverage_lines(data, self.now), [
            "  Frozen cohort | 3 total, 0 graded, 0 pending, 0 unverified, 3 changed, 0 tied",
            "    Schedule changed | 1 kickoff only, 1 teams only, 1 both",
        ])
        for weekly in data["weeklyV1"]:
            if weekly[0] == "two":
                weekly[2:4] = ["V", "H"]
        with self.assertRaises(ValueError):
            cohort_coverage_lines(data, self.now)

    def test_pending_checks_reject_inconsistent_schedule_evidence(self):
        self.game["kickoff"] = self.now.isoformat()
        event = dict(self.event, time=self.now, score=None)
        for change in ("removed", "teams", "kickoff", "weekly clock", "score", "gap",
                       "future clock", "outcome", "elapsed", "missing reason"):
            data = self.coverage({"A": event}, set(), {}, {})
            row = data["forward"]["audit"][0]
            weekly = data["weeklyV1"][0]
            now = self.now
            if change == "removed":
                data["weeklyV1"].clear()
            elif change == "teams":
                weekly[2:4] = ["H", "V"]
            elif change == "kickoff":
                weekly[4] = None
            elif change == "weekly clock":
                row["weeklyAt"] = self.start
            elif change == "score":
                weekly[5] = "unverified"
            elif change == "gap":
                data["audit"]["gaps"].append({"id": "A"})
            elif change == "future clock":
                row["weeklyAt"] = (now + timedelta(seconds=1)).isoformat()
                data["audit"]["inventory"]["weeks"][0]["updated"] = row["weeklyAt"]
            elif change == "outcome":
                row["outcome"] = "Home win"
            elif change == "elapsed":
                now += timedelta(microseconds=1)
            else:
                row["reason"] = "No weekly listing yet"
            with self.subTest(change=change), self.assertRaises(ValueError):
                cohort_coverage_lines(data, now)

    def test_frozen_coverage_rejects_swapped_tie_and_grade_with_balanced_counts(self):
        self.data["slate"]["games"] = [dict(self.game, id=key) for key in ("A", "B")]
        events = {"A": self.event, "B": dict(self.event, score=[0, 0])}
        archive = {key: ArchiveEntry("Score recorded", utc(self.start), "V", "H",
                                     tuple(event["score"])) for key, event in events.items()}
        data = self.coverage(events, set(events), dict.fromkeys(events, "Scores agree"), archive)
        self.assertIn("1 tied", cohort_coverage_lines(data, self.now)[0])
        first, second = data["forward"]["audit"]
        for field in ("status", "reason", "outcome"):
            first[field], second[field] = second[field], first[field]
        with self.assertRaises(ValueError):
            cohort_coverage_lines(data, self.now)

    def test_frozen_coverage_rechecks_settled_evidence(self):
        for field, value in (("time", self.now.isoformat()), ("away", "H"),
                             ("archive", "No score"), ("overdue", True),
                             ("weeklyAt", self.start),
                             ("weeklyAt", (self.now - timedelta(seconds=1)).isoformat()),
                             ("weeklyAt", (self.now + timedelta(seconds=1)).isoformat()),
                             ("outcome", "Away win"), ("reason", "Score conflict"),
                             ("score", "unverified"), ("score", [True, 1]), ("gap", True)):
            archive = {"A": ArchiveEntry("Score recorded", utc(self.start), "V", "H", (14, 21))}
            data = self.coverage({"A": self.event}, {"A"}, {"A": "Scores agree"}, archive)
            if field == "score":
                data["weeklyV1"][0][-1] = value
            elif field == "gap":
                data["audit"]["gaps"].append({"id": "A"})
            else:
                data["forward"]["audit"][0][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                cohort_coverage_lines(data, self.now)

    def test_frozen_follow_up_separates_invalid_scores_from_disagreement(self):
        start = utc(self.start)
        events = {gid: dict(self.event) for gid in ("conflict", "invalid", "outside")}
        events["outside"]["score"] = None
        archive = {
            "conflict": ArchiveEntry("Score recorded", start, "V", "H"),
            "invalid": ArchiveEntry("Invalid score", start, "V", "H"),
            "missing": ArchiveEntry("Score recorded", start, "V", "H"),
        }
        self.data["slate"]["games"] = [dict(self.game, id=gid) for gid in archive]
        checks = dict.fromkeys(("conflict", "invalid"), "Score conflict")
        data = self.coverage(events, set(), checks, archive)
        self.assertEqual(cohort_coverage_lines(data, self.now)[2:], [
            "    Frozen follow-up | need weekly only 1, archive only 1, both sources 0, scores disagree 1",
            "    Frozen file | Week 0 | within 24h at build | 0 overdue | weekly only 0, archive only 1, both sources 0, scores disagree 1",
            "    Frozen file | no weekly listing | weekly only 1, both sources 0",
            "    Frozen listing checks | 1 due",
        ])
        self.assertEqual(data["forward"]["graded"], 0)
        self.assertTrue(all(row["outcome"] is None for row in data["forward"]["audit"]))
        data["audit"]["gaps"][0]["archive"] = "No entry"
        with self.assertRaises(ValueError):
            cohort_coverage_lines(data, self.now)

    def test_unverified_file_groups_use_the_current_week_and_exact_build_age(self):
        limit = self.now - timedelta(hours=24)
        older = limit - timedelta(microseconds=1)
        events = {
            "old": dict(self.event, score=None, generated=older),
            "recent": dict(self.event, score=None, generated=limit),
            "other": dict(self.event, score=None, generated=limit),
            "outside": dict(self.event, score=None, generated=older),
            "moved": dict(self.event, score=None, generated=older, codes=["H", "V"]),
        }
        self.data["slate"]["games"] = [
            dict(self.game, id=k) for k in ("recent", "missing", "other", "old", "moved")
        ]
        archive = {"old": ArchiveEntry("Score recorded", utc(self.start), "V", "H")}
        data = self.coverage(events, set(), {}, archive)
        groups = [s for s in cohort_coverage_lines(data, self.now) if "Frozen file" in s]
        self.assertEqual(groups, [
            "    Frozen file | Week 0 | over 24h at build | 1 overdue | weekly only 1, archive only 0, both sources 0, scores disagree 0",
            "    Frozen file | Week 1 | within 24h at build | 2 overdue | weekly only 0, archive only 0, both sources 2, scores disagree 0",
            "    Frozen file | no weekly listing | weekly only 0, both sources 1",
        ])
        self.assertEqual(data["forward"]["graded"], 0)
        next(r for r in data["weeklyV1"] if r[0] == "old")[1] = False
        with self.assertRaises(ValueError):
            cohort_coverage_lines(data, self.now)

    def test_archive_only_stays_ungraded_through_six_hours_until_weekly_agreement(self):
        start = utc(self.start)
        events = {"A": dict(self.event, generated=start - timedelta(hours=1), score=None)}
        archive = {"A": ArchiveEntry("Score recorded", start, "V", "H")}
        for offset, late in [(-1, 0), (0, 1)]:
            self.now = start + timedelta(hours=6, microseconds=offset)
            data = self.coverage(events, set(), {}, archive)
            lines = cohort_coverage_lines(data, self.now)
            self.assertIn(f"{late} overdue", lines[1])
            self.assertIn("need weekly only 1", lines[2])
            self.assertEqual(data["forward"]["graded"], 0)
        events["A"].update(score=[7, 0], generated=self.now)
        archive["A"] = ArchiveEntry("Score recorded", start, "V", "H", (7, 0))
        data = self.coverage(events, {"A"}, {"A": "Scores agree"}, archive)
        lines = cohort_coverage_lines(data, self.now)
        self.assertEqual(len(lines), 1)
        self.assertIn("1 graded", lines[0])

    def test_unverified_frozen_games_must_match_the_week_inventory_clock(self):
        for score, age in ((None, 5), (None, 6), ([3, 7], 8)):
            self.now = utc(self.start) + timedelta(hours=age)
            event = dict(self.event, generated=self.now, score=score)
            data = self.coverage({"A": event}, set(), {}, {})
            cohort_coverage_lines(data, self.now)
            weeks = data["audit"]["inventory"]["weeks"]
            weeks[0]["updated"] = (self.now - timedelta(microseconds=1)).isoformat()
            with self.subTest(age=age), self.assertRaises(ValueError):
                cohort_coverage_lines(data, self.now)
            weeks.clear()
            with self.subTest(missing=age), self.assertRaises(ValueError):
                cohort_coverage_lines(data, self.now)

    def test_frozen_follow_up_requires_exact_weekly_and_archive_evidence(self):
        self.event["score"] = None
        archive = {"A": ArchiveEntry("Score recorded", utc(self.start), "V", "H")}
        for change in ("teams", "time", "archive", "overdue", "duplicate", "clock", "missing"):
            data = self.coverage({"A": self.event}, set(), {}, archive)
            weekly = data["weeklyV1"]
            row = data["forward"]["audit"][0]
            if change == "teams":
                weekly[0][2:4] = ["H", "V"]
            elif change == "time":
                weekly[0][4] = "2026-12-13T18:00:00.000001Z"
            elif change == "archive":
                data["notebookChecks"]["A"]["archive"] = "No entry"
            elif change == "overdue":
                row["overdue"] = False
            elif change == "duplicate":
                weekly.append(weekly[0])
            elif change == "clock":
                row["weeklyAt"] = self.start
            else:
                weekly.clear()
            with self.subTest(change=change), self.assertRaises(ValueError):
                cohort_coverage_lines(data, self.now)

    def test_outcome_is_limited_to_confirmed_original_matchups(self):
        for score, expected in [
            ([0, 7], "Home win"),
            ([7, 0], "Away win"),
            ([0, 0], "Tie"),
        ]:
            self.event["score"] = score
            result = self.score()
            self.assertEqual(result["audit"][0]["outcome"], expected)
            self.assertEqual(result["graded"], int(expected != "Tie"))
            self.assertNotIn("score", result["audit"][0])

        for change, verified in [
            ({}, set()),
            ({"codes": ["H", "V"]}, {"A"}),
            ({"generated": self.event["time"]}, {"A"}),
            ({"score": None}, {"A"}),
        ]:
            event = {**self.event, "score": [0, 7], **change}
            result = review("nfl", self.data, {"A": event}, verified, self.now)
            self.assertIsNone(result["audit"][0]["outcome"])
            self.assertEqual(result["graded"], 0)

    def test_conflicting_evidence_cannot_verify_a_winner_or_tie(self):
        for pair in ([14, 21], [7, 7]):
            self.event["score"] = pair
            for verified, checks, archive in [
                ({"A"}, {}, None),
                ({"A"}, {"A": "Score conflict"}, None),
                (set(), {"A": "Scores agree"}, None),
                ({"A"}, {"A": "Scores agree"}, {}),
                ({"A"}, None, {"A": archive_entry(self.game, {})}),
            ]:
                with self.subTest(pair=pair, checks=checks, archive=archive), self.assertRaisesRegex(
                    SourceFormatError, "^Inconsistent forward verification$"
                ):
                    review("nfl", self.data, {"A": self.event}, verified, self.now, checks, archive)

    def test_unconfirmed_archive_label_and_invalid_finals_cannot_grade(self):
        entry = archive_entry(self.game, {"A": dict(away_score=14, home_score=21)})
        self.assertEqual(entry.label, "Score recorded")
        with self.assertRaises(SourceFormatError):
            review("nfl", self.data, {"A": self.event}, {"A"}, self.now,
                   {"A": "Scores agree"}, {"A": entry})
        for pair in ([True, 1], [0, 150.0], [-1, 2], [0, 151], [0], "00"):
            self.event["score"] = pair
            with self.subTest(pair=pair), self.assertRaises(SourceFormatError):
                self.score()
        self.event["score"] = [0, 150]
        self.assertEqual(self.score()["graded"], 1)
        self.event["codes"][0] = self.game["away"] = "TBD"
        with self.assertRaises(SourceFormatError):
            self.score()

    def test_ineligible_matchups_stay_outside_the_evidence_check(self):
        for changes, status in [
            (dict(codes=["H", "V"]), "Schedule changed"),
            (dict(score=None), "Unverified"),
            (dict(generated=self.event["time"]), "Unverified"),
        ]:
            result = review("nfl", self.data, {"A": dict(self.event, **changes)},
                            {"A"}, self.now, {}, {})
            self.assertEqual(result["counts"], {status: 1})
            self.assertIsNone(result["audit"][0]["outcome"])

    def test_paired_final(self):
        v = self.score()
        self.assertEqual(v["size"], 1)
        self.assertEqual(v["graded"], 1)
        self.assertEqual([x["brier"] for x in v["results"]], [0.5625, 0.25, 0.0625])

    def test_submicrosecond_kickoffs_cannot_hide_at_cutoff_or_match_a_final(self):
        for kickoff in ("2026-12-13T14:07:16.0000001Z", "2026-12-13T18:00:00.0000001Z"):
            self.game["kickoff"] = kickoff
            with self.subTest(kickoff=kickoff), self.assertRaises(SourceFormatError):
                self.score()

    def test_cutoff_and_delay(self):
        self.game["kickoff"] = "2026-12-13T14:07:16Z"
        self.assertEqual(self.score()["size"], 0)
        self.game["kickoff"] = self.start
        self.event["generated"] = utc("2026-12-16T00:00Z")
        self.assertEqual(self.score()["counts"], {"Unverified": 1})

    def test_new_schedule_or_tie(self):
        self.event["codes"].reverse()
        self.assertEqual(self.score()["counts"], {"Schedule changed": 1})
        self.event["codes"].reverse()
        self.event["score"] = [21, 21]
        self.assertEqual(self.score()["counts"], {"Tie": 1})

    def test_changed_weekly_matchup_cannot_inherit_a_grade(self):
        for patch in [
            dict(time=utc(self.start) + timedelta(microseconds=1)),
            dict(time=None, score=None),
            dict(codes=["V", "X"]),
            dict(codes=["H", "V"], time=utc(self.start) + timedelta(days=1)),
        ]:
            with self.subTest(patch=patch):
                event = {**self.event, **patch}
                result = review("nfl", self.data, {"A": event}, {"A"}, self.now)
                row = result["audit"][0]
                self.assertEqual(row["status"], "Schedule changed")
                self.assertEqual([row["away"], row["home"]], ["V", "H"])
                self.assertEqual(row["time"], utc(self.start).isoformat())
                self.assertIsNone(row["outcome"])
                self.assertFalse(row["overdue"])
                self.assertEqual(result["graded"], 0)
                self.assertEqual(result["results"], [])

    def test_pending_and_missing(self):
        v = review("nfl", self.data, {}, set(), utc("2026-12-13T15:00Z"))
        self.assertEqual(v["counts"], {"Pending": 1})
        v = review("nfl", self.data, {}, set(), self.now)
        self.assertEqual(v["counts"], {"Unverified": 1})

    def test_elapsed_game_leaves_pending_without_earning_a_grade(self):
        later = self.now + timedelta(days=1)
        self.data["slate"]["games"].extend([
            dict(self.game, id="B", kickoff=self.now.isoformat()),
            dict(self.game, id="C", kickoff=later.isoformat()),
            dict(self.game, id="D"),
        ])
        events = {
            "A": self.event,
            "B": dict(self.event, time=self.now, score=None),
            "D": dict(self.event, score=[7, 7]),
        }
        at = review("nfl", self.data, events, {"A", "D"}, self.now)
        after = review("nfl", self.data, events, {"A", "D"}, self.now + timedelta(microseconds=1))
        self.assertEqual(at["counts"], {"Pending": 2, "Tie": 1})
        self.assertEqual(after["counts"], {"Pending": 1, "Unverified": 1, "Tie": 1})
        self.assertEqual(after["graded"], 1)
        self.assertEqual(after["results"], at["results"])
        self.assertEqual(after["size"], 4)

    def test_private_status_rows(self):
        v = self.score()
        self.assertEqual(v["audit"][0]["status"], "Graded")
        self.assertEqual(
            set(v["audit"][0]),
            {
                "id",
                "time",
                "away",
                "home",
                "status",
                "reason",
                "weeklyAt",
                "overdue",
                "archive",
                "outcome",
            },
        )
        self.assertEqual(len(v["audit"]), v["graded"] + sum(v["counts"].values()))

    def test_archive_cannot_stand_in_for_weekly_final(self):
        archive = {
            "A": archive_entry(self.game, {"A": dict(away_score=14, home_score=21)})
        }
        for events in [{}, {"A": {**self.event, "score": None}}]:
            result = review("nfl", self.data, events, set(), self.now, archive=archive)
            self.assertEqual(result["audit"][0]["archive"], "Score recorded")
            self.assertEqual(result["counts"], {"Unverified": 1})
            self.assertEqual(result["results"], [])
        self.game["home"] = "X"
        result = review("nfl", self.data, {}, set(), self.now, archive=archive)
        self.assertEqual(result["audit"][0]["archive"], "Different kickoff or teams")

    def test_no_archive_entry_without_weekly_listing(self):
        result = review("nfl", self.data, {}, set(), self.now, archive={})
        row = result["audit"][0]
        self.assertEqual(row["archive"], "No entry")
        self.assertEqual(row["reason"], "No weekly listing")
        self.assertEqual(result["graded"], 0)

    def test_unresolved_reasons(self):
        for key, evt, why in [
            ("missing", {}, "No weekly listing"),
            (
                "waiting",
                {"A": {**self.event, "score": None}},
                "Post-kickoff file missing score",
            ),
            ("archive", {"A": self.event}, "Archive entry missing"),
        ]:
            with self.subTest(key=key):
                v = review("nfl", self.data, evt, set(), self.now)
                self.assertEqual(v["audit"][0]["reason"], why)
                self.assertFalse(v["results"])
        v = review(
            "nfl",
            self.data,
            {"A": self.event},
            set(),
            self.now,
            {"A": "Score conflict"},
        )
        self.assertEqual(v["audit"][0]["reason"], "Score conflict")

    def test_unlisted_before_start_is_pending(self):
        v = review("nfl", self.data, {}, set(), utc("2026-12-13T15:00Z"))
        self.assertEqual(v["audit"][0]["reason"], "No weekly listing yet")
        self.assertEqual(v["audit"][0]["status"], "Pending")

    def test_comparison_identity_bound_to_checked_source(self):
        raw = json.dumps(self.data).encode()
        digest = sha256(raw).hexdigest()
        with TemporaryDirectory() as tmp, patch.dict(DIGEST, nfl=digest), patch.dict(
            EXPECTED, nfl=1
        ):
            path = Path(tmp) / "fixture.json"
            path.write_bytes(raw)
            result = load_review(path, "nfl", {"A": self.event}, {"A"}, self.now, 2026)
            self.assertEqual(result["snapshotDigest"], digest)
            self.assertEqual(result["audit"][0]["id"], "A")
            path.write_bytes(raw + b" ")
            with self.assertRaises(ValueError):
                load_review(path, "nfl", {"A": self.event}, {"A"}, self.now, 2026)

    def frozen_input(self, events, verified):
        folder = self.enterContext(TemporaryDirectory())
        path = Path(folder) / "frozen.json"
        raw = json.dumps(self.data).encode()
        path.write_bytes(raw)
        self.enterContext(patch.dict(DIGEST, nfl=sha256(raw).hexdigest()))
        count = sum(utc(g["kickoff"]) > CUTOFF for g in self.data["slate"]["games"])
        self.enterContext(patch.dict(EXPECTED, nfl=count))
        panel = load_review(path, "nfl", events, verified, self.now, 2026)
        weekly = weekly_index({key: dict(event, week=1) for key, event in events.items()}, verified)
        return path, dict(season=2026, forward=panel, weeklyV1=weekly)

    def test_render_check_reconstructs_all_three_forecasts_by_original_id(self):
        # Same kickoff, reordered input, opposite winners, shared bins and endpoints.
        self.data["slate"]["games"] = [
            dict(self.game, id="pre", kickoff=CUTOFF.isoformat()),
            dict(self.game, id="B", win=dict(raw=1, adj=0.4, market=0)),
            dict(self.game, id="A", win=dict(raw=0, adj=0.5, market=0.8)),
            dict(self.game, id="tie"), dict(self.game, id="moved"),
            dict(self.game, id="missing"), dict(self.game, id="late"),
        ]
        events = {"A": self.event, "B": dict(self.event, score=[7, 0]),
                  "tie": dict(self.event, score=[0, 0]),
                  "moved": dict(self.event, time=self.event["time"] + timedelta(microseconds=1)),
                  "late": dict(self.event, score=None), "outside": self.event}
        path, data = self.frozen_input(events, set(events) - {"late"})
        panel = data["forward"]
        panel["audit"].reverse()
        self.assertEqual((panel["size"], panel["graded"]), (6, 2))
        self.assertEqual(panel["results"][0]["brier"], 1)
        saved = json.dumps(data)
        check_frozen_panel(path, "nfl", data, self.now)
        self.assertEqual(json.dumps(data), saved)
        changes = [
            (("results",), list(reversed(panel["results"]))),
            (("results",), panel["results"][:2]),
            (("results", 0, "brier"), True),
            (("results", 1, "loss"), float("nan")),
            (("results", 2, "loss"), 0),
            (("results", 1, "bins"), []),
            (("results", 0, "bins"), list(reversed(panel["results"][0]["bins"]))),
            (("results", 0, "bins", 0, 1), True),
            (("results", 1, "bins", 0, 2), 0.5),
            (("results", 1, "bins", 0, 3), 1),
            (("cutoff",), self.start),
            (("generated",), self.start),
            (("snapshotDigest",), "0" * 64),
            (("audit", 0, "time"), self.now.isoformat()),
            (("audit", 0, "away"), "other"),
            (("audit", 0, "id"), "outside"),
        ]
        for fields, value in changes:
            altered = json.loads(saved)
            target = altered["forward"]
            for key in fields[:-1]:
                target = target[key]
            target[fields[-1]] = value
            with self.subTest(fields=fields, value=value), self.assertRaises(SourceFormatError):
                check_frozen_panel(path, "nfl", altered, self.now)

    def test_render_check_rejects_stale_metrics_after_score_withdrawal(self):
        path, data = self.frozen_input({"A": self.event}, {"A"})
        previous = data["forward"]["results"]
        data["forward"] = load_review(path, "nfl", {"A": self.event}, set(), self.now, 2026)
        data["weeklyV1"][0][-1] = "unverified"
        check_frozen_panel(path, "nfl", data, self.now)
        data["forward"]["results"] = previous
        with self.assertRaises(SourceFormatError):
            check_frozen_panel(path, "nfl", data, self.now)

    def test_corruption(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "edited.json"
            path.write_text("{}")
            with self.assertRaises(ValueError):
                load_review(path, "nfl", {}, set(), self.now, 2026)

    def test_bad_snapshot(self):
        self.data["slate"]["games"].append(self.game)
        with self.assertRaises(ValueError):
            self.score()
        self.data["slate"]["games"].pop()
        self.game["win"]["adj"] = 1.1
        with self.assertRaises(ValueError):
            self.score()

    def test_missing_score_clock_and_delay_are_distinct(self):
        start = self.event["time"]
        for delta, why in [
            (-1, "Weekly file predates kickoff"),
            (0, "Kickoff-time file missing score"),
            (1, "Post-kickoff file missing score"),
        ]:
            updated = start + timedelta(seconds=delta)
            self.event.update(score=None, generated=updated)
            for seconds, late in [(21599, False), (21600, True)]:
                with self.subTest(delta=delta, seconds=seconds):
                    self.now = start + timedelta(seconds=seconds)
                    result = self.score()
                    row = result["audit"][0]
                    self.assertEqual(row["weeklyAt"], updated.isoformat())
                    self.assertEqual(row["reason"], why)
                    self.assertIs(row["overdue"], late)
                    self.assertEqual(result["counts"], {"Unverified": 1})
                    self.assertFalse(result["results"])

    def test_impossible_score_clock_never_grades(self):
        for updated in [
            self.event["time"] - timedelta(seconds=1),
            self.event["time"],
            self.now + timedelta(seconds=1),
        ]:
            self.event["generated"] = updated
            result = self.score()
            self.assertEqual(result["counts"], {"Unverified": 1})
            self.assertFalse(result["results"])
            self.assertFalse(result["audit"][0]["overdue"])

    def test_distinguish_missing_listing_change_and_archive_gap(self):
        for events, reason in [
            ({}, "No weekly listing"),
            (
                {"A": {**self.event, "score": None, "codes": ["H", "V"]}},
                "Team order or kickoff differs",
            ),
            ({"A": self.event}, "Archive entry missing"),
        ]:
            result = review("nfl", self.data, events, set(), self.now)
            row = result["audit"][0]
            self.assertEqual(row["reason"], reason)
            self.assertFalse(row["overdue"])
            self.assertEqual(row["weeklyAt"], self.now.isoformat() if events else None)

    def test_missing_score_does_not_dilute_an_adverse_result(self):
        self.data["slate"]["games"].append({**self.game, "id": "B"})
        events = {"A": self.event, "B": {**self.event, "score": None}}
        result = review("nfl", self.data, events, {"A"}, self.now)
        self.assertEqual((result["graded"], result["size"]), (1, 2))
        self.assertEqual(
            [r["brier"] for r in result["results"]], [0.5625, 0.25, 0.0625]
        )
        self.assertEqual(sum(r["overdue"] for r in result["audit"]), 1)
