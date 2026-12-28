"""Synthetic NFL playoff files before and after matchups are listed."""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from build import season_page
from preflight import inspect, inspect_season, manifest_weeks, utc
from season import (
    check_week_inventory, matchups, schedule_coverage_lines, schedules, week_inventory, weekly_index,
)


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
        day = None
        if listed:
            # A newly listed round needs its own kickoff for these same teams.
            start = utc("2027-01-06T00:00Z") + timedelta(days=5 * (number - 18))
            day = (start.date() - timedelta(days=1)).isoformat()  # Midnight UTC is the prior Eastern day.
            games.append(dict(id=f"2026_{number:02d}_A_B", away="Alpha", home="Beta",
                              awayScore=None, homeScore=None, start=start.isoformat()))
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
        updates = {}
        events, names, unresolved = schedules(
            self.folder, "nfl", self.manifest, self.now, pending_updates=updates
        )
        self.assertEqual(unresolved, 0)
        self.assertEqual(set(names), {"A", "B"})
        board = {"slate": {"games": []}}
        games, listings, audit, _, undated = matchups(
            "nfl", board, events, names, {"Alpha", "Beta"}, self.now
        )
        audit.update(inventory=week_inventory(self.folder, self.manifest, events, set(), self.now),
                     weeklyCount=len(events), verified=0)
        if updates:
            audit["inventory"]["pendingUpdates"] = updates
        return dict(season=2026, games=games, audit=audit, weeklyV1=weekly_index(events, set()),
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
        self.assertEqual(inventory["pendingUpdates"], {
            number: "2027-01-05T10:00:00+00:00" for number in range(19, 23)
        })
        self.assertEqual([row["week"] for row in inventory["weeks"]], [18])
        self.assertEqual(inventory["gaps"], [])
        self.assertEqual(inventory["unlisted"], [])
        self.assertEqual(inventory["nextStart"], "2027-01-06T00:00:00+00:00")
        self.assertEqual(inventory["nextStart"], inventory["lastStart"])
        self.assertIn("  NFL playoff weeks awaiting listings | 19, 20, 21, 22",
                      schedule_coverage_lines("nfl", data, self.now))

    def test_pending_file_clocks_reconcile_before_render(self):
        data = self.snapshot()
        check_week_inventory("nfl", data, self.now)
        inventory = data["audit"]["inventory"]
        current = self.now.isoformat()
        future = (self.now + timedelta(microseconds=1)).isoformat()
        with self.assertRaises(ValueError):
            check_week_inventory("cfb", data, self.now)
        del inventory["pendingUpdates"]
        with self.assertRaises(ValueError):
            check_week_inventory("nfl", data, self.now)
        for rounds, updates in [
            ([19], {}), ([19], {20: current}), ([19], {19: future}), ([19], {19: "bad"}),
            ([19, 19], {19: current}), ([18], {18: current}), ([23], {23: current}),
        ]:
            with self.subTest(rounds=rounds, updates=updates), self.assertRaises(ValueError):
                inventory.update(pendingRounds=rounds, pendingUpdates=updates)
                check_week_inventory("nfl", data, self.now)
        inventory["weeks"][0]["week"] = data["weeklyV1"][0][1] = 19
        inventory.update(pendingRounds=[19], pendingUpdates={19: current})
        with self.assertRaises(ValueError):
            check_week_inventory("nfl", data, self.now)

    @unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
    def test_private_page_compares_pending_files_without_adding_games(self):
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
        const built = reviewTime(data.built);
        const weeks = reminderFiles();
        const files = (index) => coverageFiles({weeks, built}, index);
        const before = files(inventory);
        assert.equal(weeks.size, 1);
        assert.equal(before.size, 5);
        const current = new Map(before);
        current.delete(22);
        current.set(21, {...before.get(21), updated:before.get(21).updated-1,
          updatedText:"2027-01-05T09:59:59.999999+00:00"});
        current.set(19, {games:1, verified:0, updated:before.get(19).updated,
          updatedText:before.get(19).updatedText});
        const changes = [["test", "Added", null, {week:19, result:null}]];
        const compare = (a, b, diff=[]) => coverageDiff(a, b, diff, true, new Set());
        const result = compare(before, current, changes);
        assert.match(result.summary, /Weeks added · none. Weeks missing · 22. Older weekly updates · 21/);
        assert.equal(result.warnings.get("test").get(19), "Same");
        assert.deepEqual(result.filterWeeks, [19]);
        assert.deepEqual(result.rows.map(r=>r[0]), [19, 21, 22]);
        assert.match(result.rows[0][3], /First listings/);
        assert.match(result.rows[2][3], /Pending round missing/);
        const reverse = compare(current, before, [["test", "Removed", {week:19}, null]]);
        assert.match(reverse.rows[0][3], /Listings withdrawn/);
        assert.match(reverse.rows.at(-1)[3], /Pending round added/);
        const legacy = files({pendingRounds:[19,20,21,22]});
        const prior = compare(legacy, current, changes);
        assert.equal(prior.warnings.size, 0);
        assert.match(prior.rows[0][1], /Update time unavailable/);
        assert.deepEqual(prior.rows.map(r=>r[0]), [19, 22]);
        assert.throws(()=>coverageFiles({weeks:current, built}, inventory));
        assert.equal(compare(before, before).rows.length, 0);
        for (const bad of [[19,19], [18], [23], ["19"], ["<img>"], {}])
          assert.throws(()=>files({pendingRounds:bad}));
        const future = "2027-01-05T12:00:00.000001+00:00";
        for (const updates of [{}, {19:future}, {19:"bad"}, {19:inventory.pendingUpdates[19],20:future}])
          assert.throws(()=>files({pendingRounds:[19],pendingUpdates:updates}));
        league = "cfb";
        assert.throws(()=>files(inventory));
        league = "nfl";
        delete inventory.pendingUpdates;
        delete inventory.pendingRounds;
        assert.doesNotMatch(show(), /playoff weeks/);
        assert.deepEqual([...reminderFiles().keys()], [18]);
        """
        stubs = "const document = {addEventListener() {}}, window = document;\n"
        subprocess.run(["node"], input=stubs + setup + checks, text=True, check=True)

    def save_previous(self):
        old = self.folder / "previous"
        old.mkdir()
        shutil.copytree(self.weeks, old / "weeks")
        path = old / "season.json"
        path.write_text(json.dumps(self.manifest))
        return path

    def drop_round(self, number):
        self.manifest["weeks"] = [e for e in self.manifest["weeks"] if e["week"] != number]
        (self.weeks / f"{number}.json").unlink()

    def test_pending_round_changes_follow_files_even_with_no_event_changes(self):
        self.drop_round(19)
        previous = self.save_previous(), utc("2027-01-05T11:00Z")
        self.write(19, listed=False)
        self.write(20, listed=False, generated="2027-01-05T09:59:59.999999Z")
        self.write(21, listed=False, generated="2027-01-05T11:00:00.000001+01:00")
        self.drop_round(22)
        report = self.report(previous=previous)
        self.assertEqual(report["internal_gaps"], 0)
        self.assertEqual(report["new_listings"]["total"], 0)
        self.assertEqual(report["rechecks"], [])
        self.assertEqual(report["playoff_round_changes"], dict(
            review_weeks=[20, 22],
            weeks=[
                dict(week=19, previous="absent", current="pending", file_time=None),
                dict(week=20, previous="pending", current="pending", file_time="older"),
                dict(week=21, previous="pending", current="pending", file_time="newer"),
                dict(week=22, previous="pending", current="absent", file_time=None),
            ],
        ))

    def test_cli_requires_review_for_lost_or_older_empty_round(self):
        now = datetime.now(timezone.utc)
        generated = (now - timedelta(hours=2)).isoformat()
        for number in range(18, 23):
            self.write(number, listed=number == 18, generated=generated)
        # Keep this live-clock CLI fixture ahead of kickoff on any test date.
        anchor = self.weeks / "18.json"
        week = json.loads(anchor.read_text())
        week["schedule"]["games"][0]["start"] = (now + timedelta(hours=1)).isoformat()
        anchor.write_text(json.dumps(week))
        entry = next(e for e in self.manifest["weeks"] if e["week"] == 18)
        del entry["from"], entry["to"]
        prior = self.save_previous()
        path = self.folder / "season.json"

        def compare(expected):
            path.write_text(json.dumps(self.manifest))
            result = subprocess.run(
                [sys.executable, Path(__file__).resolve().parents[1] / "preflight.py",
                 "NFL", path, "--recheck", "--compare", prior,
                 (now - timedelta(hours=1)).isoformat()],
                text=True, capture_output=True,
            )
            self.assertEqual(result.returncode, int(bool(expected)), result.stderr)
            if expected:
                self.assertIn("playoff", result.stderr)
            for item in ("Alpha", "2026_18", str(path), generated):
                self.assertNotIn(item, result.stdout + result.stderr)
            changes = json.loads(result.stdout)["playoff_round_changes"]
            self.assertEqual(changes["review_weeks"], expected)

        compare([])
        self.write(22, listed=False, generated=(now - timedelta(hours=3)).isoformat())
        compare([22])
        self.drop_round(22)
        compare([22])

    def test_round_can_gain_a_listing_and_its_withdrawal_still_requires_review(self):
        path = self.save_previous()
        old = path.parent
        self.write(19, listed=True)
        report = self.report(previous=(path, utc("2027-01-05T11:00Z")))
        self.assertEqual(report["pending_playoff_rounds"], 3)
        self.assertEqual(report["playoff_round_changes"]["review_weeks"], [19])
        self.assertEqual(report["schedule_7d"]["current_only"], {"new_listing": 1})
        self.assertEqual(report["new_listings"]["weeks"][0]["file_time"], "unchanged")
        self.assertEqual(report["new_listings"]["review_weeks"], [19])
        self.write(19, listed=True, generated="2027-01-05T11:30Z")
        refreshed = self.report(previous=(path, utc("2027-01-05T11:00Z")))
        self.assertEqual(refreshed["new_listings"]["weeks"][0]["file_time"], "newer")
        self.assertEqual(refreshed["new_listings"]["review_weeks"], [])
        self.assertEqual(refreshed["playoff_round_changes"]["review_weeks"], [])
        self.assertEqual(refreshed["playoff_round_changes"]["weeks"][0], dict(
            week=19, previous="pending", current="listed", file_time="newer"))
        self.assertEqual(self.snapshot()["audit"]["inventory"]["pendingRounds"], [20, 21, 22])
        shutil.copyfile(self.weeks / "19.json", old / "weeks/19.json")
        path.write_text(json.dumps(self.manifest))
        self.write(19, listed=False)
        report = self.report(previous=(path, utc("2027-01-05T11:45Z")))
        self.assertEqual(report["schedule_7d"]["previous_only"], {"missing_listing": 1})
        self.assertEqual(report["playoff_round_changes"]["review_weeks"], [19])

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
