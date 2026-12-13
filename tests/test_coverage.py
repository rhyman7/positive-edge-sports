"""Synthetic reconciliation cases for the seven-day schedule and result lag."""

from datetime import timedelta
import unittest

from preflight import utc
from season import schedule_audit

NOW = utc("2026-12-13T12:00Z")


def event(hours, score=None):
    return dict(
        time=NOW + timedelta(hours=hours) if hours is not None else None, score=score
    )


def game(key, hours, matched=True):
    return dict(id=key, time=event(hours)["time"].isoformat(), matched=matched)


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
        report = schedule_audit(events, games, {1, 3, 4, 5, 7, 8}, NOW)
        self.assertEqual(report["expected"], 4)
        self.assertEqual(report["matched"], 2)
        self.assertEqual(report["absent"], 1)
        self.assertEqual(report["withheld"], 1)
        self.assertEqual(report["onlyBoard"], 1)
        self.assertEqual(report["undated"], 1)

    def test_missing_comparator(self):
        report = schedule_audit({}, [game("post", 1, False)], {"post"}, NOW)
        self.assertEqual(report["expected"], 0)
        self.assertEqual(report["onlyBoard"], 1)
        self.assertIsNone(report["oldestPending"])

    def test_lag_threshold_and_zero(self):
        events = {1: event(-5.99), 2: event(-6), 3: event(-24), 4: event(-100, [0, 0])}
        report = schedule_audit(events, [], set(), NOW)
        self.assertEqual(report["overdue"], 2)
        self.assertEqual(report["oldestPending"], events[3]["time"].isoformat())
