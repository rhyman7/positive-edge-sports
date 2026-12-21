"""Synthetic NFL playoff files before and after matchups are listed."""

import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from build import season_page
from preflight import inspect, inspect_season, manifest_weeks, utc
from season import matchups, schedule_coverage_lines, schedules, week_inventory, weekly_index


class PlayoffSchedule(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.weeks = self.folder / "weeks"
        self.weeks.mkdir()
        self.now = utc("2027-01-05T12:00Z")
        self.manifest = dict(season=2026, weeks=[])
        for number in (22, 21, 20, 19, 18):
            self.write(number, listed=number == 18)

    def write(self, number, *, listed, generated="2027-01-05T10:00Z"):
        games = []
        if listed:
            games.append(dict(id=f"2026_{number:02d}_A_B", away="Alpha", home="Beta",
                              awayScore=None, homeScore=None, start="2027-01-06T00:00Z"))
        day = "2027-01-05" if listed else None  # Midnight UTC is still the previous Eastern day.
        entries = self.manifest["weeks"]
        entries[:] = [e for e in entries if e["week"] != number]
        entries.append({"week": number, "games": len(games), "from": day, "to": day})
        week = dict(season=2026, week=number, generatedAt=generated,
                    schedule=dict(week=number, games=games, byes=[]))
        (self.weeks / f"{number}.json").write_text(json.dumps(week))
        return week

    def report(self, **kwargs):
        return inspect_season("NFL", self.manifest, self.folder, self.now, recheck=True, **kwargs)

    def snapshot(self):
        events, names, unresolved = schedules(self.folder, "nfl", self.manifest, self.now)
        self.assertEqual(unresolved, 0)
        self.assertEqual(set(names), {"A", "B"})
        board = {"slate": {"games": []}}
        _, listings, audit, _, undated = matchups(
            "nfl", board, events, names, {"Alpha", "Beta"}, self.now
        )
        audit.update(inventory=week_inventory(self.folder, self.manifest, events, set(), self.now),
                     weeklyCount=len(events), verified=0)
        return dict(season=2026, audit=audit, weeklyV1=weekly_index(events, set()),
                    weeklyListings=listings, undatedBoard=undated, generated=self.now.isoformat(),
                    evaluation=dict(finals=0))

    def test_empty_rounds_are_files_without_games_or_deadlines(self):
        report = self.report()
        self.assertEqual((report["weeks"], report["pending_playoff_rounds"]), (5, 4))
        self.assertEqual((report["events"], report["upcoming_7d"]), (1, 1))
        self.assertEqual((report["overdue"], report["unconfirmed"], report["weekly_finals"]), (0, 0, 0))
        self.assertEqual(report["rechecks"], [])
        data = self.snapshot()
        self.assertEqual(len(data["weeklyV1"]), 1)
        inventory = data["audit"]["inventory"]
        self.assertEqual(inventory["pendingRounds"], [19, 20, 21, 22])
        self.assertEqual([row["week"] for row in inventory["weeks"]], [18])
        self.assertEqual(inventory["gaps"], [])
        self.assertEqual(inventory["unlisted"], [])
        self.assertEqual(inventory["nextStart"], "2027-01-06T00:00:00+00:00")
        self.assertEqual(inventory["nextStart"], inventory["lastStart"])
        self.assertIn("  NFL playoff weeks awaiting listings | 19, 20, 21, 22",
                      schedule_coverage_lines("nfl", data, self.now))

    @unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
    def test_private_page_separates_pending_rounds_from_weekly_comparisons(self):
        html = season_page({"nfl": self.snapshot()}, self.now.isoformat())
        script = html.split("<script>", 1)[1].split("</script>", 1)[0]
        # Run the real inventory renderer and comparison code without browser startup.
        setup, boundary, _ = script.partition("\nconfigure();\n")
        self.assertTrue(boundary)
        checks = """
        d = data.leagues.nfl;
        const assert = require("node:assert/strict");
        const inventory = d.audit.inventory;
        assert.deepEqual([...reminderFiles().keys()], [18]);
        const show = () => weekInventory(inventory, new Map(), []);
        assert.match(show(), /NFL playoff weeks awaiting listings · 19, 20, 21, 22/);
        assert.doesNotMatch(show(), /data-older-window="19"/);
        delete inventory.pendingRounds;
        assert.doesNotMatch(show(), /playoff weeks/);
        assert.deepEqual([...reminderFiles().keys()], [18]);
        """
        stubs = "const document = {addEventListener() {}}, window = document;\n"
        subprocess.run(["node"], input=stubs + setup + checks, text=True, check=True)

    def test_round_can_gain_a_listing_and_its_withdrawal_still_requires_review(self):
        old = self.folder / "previous"
        old.mkdir()
        shutil.copytree(self.weeks, old / "weeks")
        path = old / "season.json"
        path.write_text(json.dumps(self.manifest))
        self.write(19, listed=True)
        report = self.report(previous=(path, utc("2027-01-05T11:00Z")))
        self.assertEqual(report["pending_playoff_rounds"], 3)
        self.assertEqual(report["schedule_7d"]["current_only"], {"new_listing": 1})
        self.assertEqual(report["new_listings"]["weeks"][0]["file_time"], "unchanged")
        self.assertEqual(report["new_listings"]["review_weeks"], [19])
        self.write(19, listed=True, generated="2027-01-05T11:30Z")
        refreshed = self.report(previous=(path, utc("2027-01-05T11:00Z")))
        self.assertEqual(refreshed["new_listings"]["weeks"][0]["file_time"], "newer")
        self.assertEqual(refreshed["new_listings"]["review_weeks"], [])
        self.assertEqual(self.snapshot()["audit"]["inventory"]["pendingRounds"], [20, 21, 22])
        shutil.copyfile(self.weeks / "19.json", old / "weeks/19.json")
        path.write_text(json.dumps(self.manifest))
        self.write(19, listed=False)
        report = self.report(previous=(path, utc("2027-01-05T11:45Z")))
        self.assertEqual(report["schedule_7d"]["previous_only"], {"missing_listing": 1})

    def test_zero_count_requires_an_explicit_nfl_round_and_real_season(self):
        anchor = {"week": 18, "games": 1}
        empty = {"week": 19, "games": 0, "from": None, "to": None}
        for entry in [dict(empty, week=17), dict(empty, week=23), dict(empty, games=False),
                      dict(empty, games=0.0), dict(empty, to="2027-01-01"),
                      dict(empty, **{"from": "2027-01-01"}), dict(week=19, games=0)]:
            with self.subTest(entry=entry), self.assertRaises(ValueError):
                manifest_weeks("NFL", dict(season=2026, weeks=[anchor, entry]))
        with self.assertRaises(ValueError):
            manifest_weeks("NFL", dict(season=2026, weeks=[empty]))
        with self.assertRaises(ValueError):
            manifest_weeks("CFB", dict(season=2026, weeks=[
                dict(anchor, ids=["1"]), dict(empty, ids=[]),
            ]))

    def test_empty_files_still_require_valid_headers_and_empty_lists(self):
        week = self.write(19, listed=False)
        self.assertEqual(inspect("NFL", self.manifest, week, self.now)["pending_playoff_rounds"], 1)
        invalid = [
            dict(week=20), dict(season=2027), dict(generatedAt="2027-01-05T12:01Z"),
            dict(schedule=dict(week=19, games=[])),
        ]
        for change in (dict(week=20), dict(games={}), dict(games=[{}]),
                       dict(byes=["Alpha"]), dict(byes=None)):
            invalid.append(dict(schedule=dict(week["schedule"], **change)))
        for patch in invalid:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                inspect("NFL", self.manifest, dict(week, **patch), self.now)
        self.write(19, listed=False, generated="2027-01-04T11:59Z")
        self.assertEqual(self.report()["stale_weeks"], 1)
        (self.weeks / "19.json").unlink()
        with self.assertRaises(FileNotFoundError):
            self.report()
