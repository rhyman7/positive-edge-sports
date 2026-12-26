"""Exercise the private schedule dialog with synthetic, score-free evidence."""

import shutil
import subprocess
import unittest

from build import season_page


@unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
class ScheduleEvidence(unittest.TestCase):
    def run_script(self, checks):
        html = season_page({}, "2026-12-15T12:00:00+00:00")
        script = html.split("<script>", 1)[1].split("</script>", 1)[0]
        setup, boundary, _ = script.partition("\nconfigure();\n")
        self.assertTrue(boundary)
        stubs = """
const assert = require("node:assert/strict");
const document = {addEventListener() {}}, window = document;
"""
        fixture = """
league = "cfb";
football = true;
const id = "01", time = "2026-12-14T12:00:00+00:00";
const start = "2026-12-14T12:00:00.000001+00:00";
const updated = "2026-12-15T10:00:00+00:00";
const archive = "Different kickoff or teams";
const row = {id, time, away:"A", home:"B", status:"Schedule changed",
  reason:"Team order or kickoff differs", weeklyAt:updated, archive:"Score recorded",
  outcome:null, overdue:false};
const gap = {id, week:0, away:"A", home:"B", time:start, updated, final:true, archive,
  reason:"Kickoff or identity conflict", archiveMatchup:{away:"A", home:"B", time}};
d = {season:2026, weeklyV1:[[id,0,"A","B",start,"unverified"]],
  evaluation:{finals:1}, notebookChecks:{[id]:{time:start, updated, overdue:false, archive}},
  audit:{weeklyCount:1, verified:0, overdue:0, gaps:[gap],
    inventory:{weeks:[{week:0, updated, games:1, missing:0, verified:0, unverified:1}]}},
  forward:{snapshotDigest:"a".repeat(64), cutoff:"2026-12-13T14:00:00+00:00",
    generated:"2026-12-13T12:00:00+00:00", size:1, graded:0,
    counts:{"Schedule changed":1}, audit:[row]}};
const listing = changedListing(row);
assert.ok(listing);
const evidence = () => scheduleArchive(row, listing.event);
"""
        run = subprocess.run(["node"], input=stubs + setup + "\n{\n" + fixture + checks + "\n}",
                             text=True, capture_output=True)
        self.assertEqual(run.returncode, 0, run.stderr[-1200:])

    def test_three_schedules_and_precise_time_without_scores(self):
        self.run_script("""
const before = JSON.stringify(d);
let modal;
document.createElement = () => ({setAttribute() {}});
document.body = {append(el) { modal = el; }};
showReview = () => {};
showSchedule({}, row, listing);
assert.match(modal.innerHTML, /Frozen matchup.*Weekly report.*Archive schedule/s);
assert.match(modal.innerHTML, /12:00:00.000001 UTC/);
assert.match(evidence(), /12:00:00 UTC/);
assert.match(evidence(), /matches the frozen matchup/);
assert.doesNotMatch(evidence(), /Score recorded|unverified|winner/);
assert.equal(JSON.stringify(d), before);
""")

    def test_overdue_listing_uses_weekly_clock_and_never_adopts_a_grade(self):
        self.run_script("""
d.evaluation.finals = 0;
d.weeklyV1[0][5] = null;
d.audit.overdue = 1;
Object.assign(d.audit.inventory.weeks[0], {missing:1, unverified:0, overdue:1});
d.notebookChecks[id].overdue = true;
Object.assign(gap, {final:false, reason:"Post-kickoff file missing score"});
row.archive = "No score";
assert.match(evidence(), /matches the frozen matchup/);
assert.equal(row.overdue, false);
assert.equal(row.outcome, null);
assert.equal(d.forward.graded, 0);
assert.equal(scheduleArchive({...row}, listing.event), "");
assert.equal(scheduleArchive(row, {...listing.event, week:1}), "");
d.notebookChecks[id].overdue = false;
assert.equal(evidence(), "");
""")

    def test_distinct_archive_escapes_codes_and_requires_consistent_labels(self):
        self.run_script("""
gap.archiveMatchup.away = "<script>";
assert.equal(evidence(), "");
row.archive = "Different kickoff or teams";
assert.match(evidence(), /differs from both/);
assert.match(evidence(), /&lt;script&gt;/);
assert.doesNotMatch(evidence(), /<script>/);
gap.archiveMatchup.away = "A";
assert.equal(evidence(), "");
""")

    def test_hide_unlinked_or_incomplete_evidence_without_losing_weekly_view(self):
        self.run_script("""
const original = JSON.stringify(d);
for (const mutate of [
  () => gap.id = "1", () => d.audit.gaps.push(gap),
  () => delete gap.archiveMatchup, () => gap.archiveMatchup.time = null,
  () => gap.archiveMatchup.home = "TBD", () => gap.archiveMatchup.time = start,
  () => gap.archiveMatchup.extra = "private", () => gap.archiveMatchup.time = "invalid",
  () => gap.updated = time, () => gap.reason = "Score conflict",
  () => d.notebookChecks[id].archive = "No entry",
  () => row.archive = "Ambiguous event identity", () => row.archive = "Reconstructed archive",
  () => row.outcome = "Home win", () => d.weeklyV1[0][5] = [3, 7],
  () => d.weeklyV1[0][2] = "OTHER",
]) {
  mutate();
  assert.equal(evidence(), "", String(mutate));
  d = JSON.parse(original);
  Object.assign(row, d.forward.audit[0]);
  Object.assign(gap, d.audit.gaps[0]);
  d.forward.audit[0] = row;
  d.audit.gaps[0] = gap;
}
assert.ok(evidence());
""")
