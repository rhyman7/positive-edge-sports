import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from forward import review, load_review
from preflight import utc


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

    def test_paired_final(self):
        v = self.score()
        self.assertEqual(v["size"], 1)
        self.assertEqual(v["graded"], 1)
        self.assertEqual([x["brier"] for x in v["results"]], [0.5625, 0.25, 0.0625])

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

    def test_pending_and_missing(self):
        v = review("nfl", self.data, {}, set(), utc("2026-12-13T15:00Z"))
        self.assertEqual(v["counts"], {"Pending": 1})
        v = review("nfl", self.data, {}, set(), self.now)
        self.assertEqual(v["counts"], {"Unverified": 1})

    def test_private_status_rows(self):
        v = self.score()
        self.assertEqual(v["audit"][0]["status"], "Graded")
        self.assertEqual(
            set(v["audit"][0]), {"time", "away", "home", "status", "reason"}
        )
        self.assertEqual(len(v["audit"]), v["graded"] + sum(v["counts"].values()))

    def test_unresolved_reasons(self):
        for key, evt, why in [
            ("missing", {}, "No weekly listing"),
            ("waiting", {"A": {**self.event, "score": None}}, "Weekly score missing"),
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
