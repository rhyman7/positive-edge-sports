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

    def test_board_losses_keep_file_clocks_and_frozen_identity_separate(self):
        self.run_script(r"""
const kickoff = "2026-12-16T12:00:00+00:00";
const next = "2026-12-21T12:00:00.000001+00:00";
const shown = {status:"Shown", hidden:false, reason:"Teams and kickoff agree"};
const absent = {status:"Absent", hidden:false, reason:"Schedule only"};
const withheld = {status:"Withheld", hidden:true, reason:"<img src=x>"};
const hidden = {status:"Absent", hidden:true, reason:"No team mapping"};
const games = new Map(["1","10","2","3","4","5","6"].map(key =>
  [key, {week:key==="2"?2:1, away:"A", home:"B", start:key==="6"?next:kickoff}]));
const week = updatedText => ({updatedText, updated:reviewTime(updatedText)});
const prior = {built:reviewTime(time), games:new Map(games),
  weeks:new Map([[1,week(time)], [2,week(time)]]),
  board:{end:reviewTime(next)-1, rows:new Map([
    ["1",shown],["10",shown],["2",absent],["3",shown],["4",shown],["5",shown]])}};
const current = {built:reviewTime("2026-12-15T12:00:00.000001+00:00"), games,
  weeks:new Map([[1,week(time)], [2,week(updated)]]),
  board:{end:reviewTime("2026-12-22T12:00:00.000001+00:00"), rows:new Map([
    ["1",absent],["10",withheld],["2",shown],["3",hidden],["4",shown],
    ["5",absent],["6",absent]])}};
prior.games.set("5", {...games.get("5"), start:"2026-12-16T12:00:00.000001+00:00"});
const original = {time:kickoff,away:"A",home:"B"};
const roster = new Map([["1",{row:original}],["10",{row:{...original,time:prior.games.get("5").start}}],
  ["6",{row:{...original,time:next}}]]);
const diff = boardDiff(prior,current,roster);
assert.match(diff.summary,/Board matches lost · 3. Gained · 1/);
assert.match(diff.summary,/1 schedule only, 2 unavailable/);
assert.deepEqual(diff.rows.map(r=>r[0]),["1","10","2","3"]);
assert.deepEqual(diff.entered.map(r=>r[0]),["6"]);
assert.match(diff.entryFiles.summary(),/Exact frozen matchups · 1/);
assert.match(diff.rows[0][2],/12:00:00Z.*Within 24 hours/);
assert.match(diff.rows[0][3],/12:00:00Z.*Over 24 hours/);
assert.match(diff.rows[1].at(-1),/Revised matchup.*Kickoff changed.*000001 UTC/s);
assert.match(diff.rows[1][3],/&lt;img/);
assert.match(diff.rows[2].at(-1),/Outside sample/);
let markup, focused, jump;
const controls = {};
function element(key) {
  return {id:key,value:"",addEventListener(event,handler){this[event]=handler;},
    replaceChildren(){jump=null;this.childElementCount=0;},
    append(button){jump=button;this.childElementCount=1;},
    closest(){return null;},querySelector(){return element("table");},
    focus(){focused=key;}};
}
document.getElementById = key => controls[key] ??= element(key);
document.createElement = element;
const lookup = scheduleLookup({insertAdjacentHTML(_,html){markup=html;}});
showBoardChanges(lookup,diff,"Newer board timestamp");
assert.match(markup,/Newer board timestamp · Exact frozen matchups · 1 \(1 over 24 hours\)/);
assert.match(markup,/Schedule only · 1/);
assert.match(markup,/Absent and hidden · 1/);
assert.equal(controls.boardCount.textContent,"4 of 4 games");
assert.doesNotMatch(controls.boardRows.innerHTML,/<img/);
controls.boardFilter.value="Board match lost";
controls.boardAge.value="Now over 24 hours";
controls.boardDirection.value="Same";
controls.boardDirection.change();
assert.equal(controls.boardCount.textContent,"3 of 4 games");
controls.boardCoverage.value="Schedule only";
controls.boardCoverage.change();
assert.equal(controls.boardCount.textContent,"1 of 4 games");
controls.eventLookup.value="Event 10";
controls.eventLookup.input();
assert.equal(jump.textContent,"Board coverage (filtered)");
jump.click();
assert.equal(focused,"boardCoverage");
controls.boardCoverage.value="Withheld";
controls.boardCoverage.change();
controls.boardFrozen.value="Exact matchup";
controls.boardFrozen.change();
jump.click();
assert.equal(focused,"boardFrozen");
controls.boardFrozen.value="Revised matchup";
controls.boardFrozen.change();
assert.equal(jump.textContent,"Board coverage");
jump.click();
assert.equal(focused,"table");
assert.match(controls.boardRows.innerHTML,/Kickoff changed/);
showBoardChanges(lookup,boardDiff(prior,current,null),"Board times unavailable");
assert.doesNotMatch(markup,/boardFrozen|Exact frozen/);
assert.match(markup,/Board times unavailable/);
""")

    def test_withheld_board_changes_require_two_consistent_exclusions(self):
        self.run_script("""
const weekly = "2026-12-16T11:00:00+00:00";
const boardTime = "2026-12-23T10:00:00+00:00";
const later = "2026-12-23T10:00:00.000001+00:00";
function snapshot(current, boardStart, away="A") {
  const reason = boardStart===weekly ? "Teams or order differ" : "Kickoffs differ";
  const boardMatchup = {time:boardStart,away,home:"B"};
  const starts = [{id,away:"A",home:"B",time:weekly,weeklyAt:time,
    status:"Withheld",hidden:true,reason,boardMatchup}];
  const end = current ? "2026-12-22T12:00:00+00:00" : "2026-12-21T12:00:00+00:00";
  const weeks = [{week:1,updated:time,games:1,missing:1,verified:0,unverified:0}];
  return {season:2026,weeklyV1:[[id,1,"A","B",weekly,null]],evaluation:{finals:0},
    games:[],weeklyListings:[],conflicts:1,generated:time,
    audit:{starts,end,weeklyCount:1,verified:0,expected:1,matched:0,absent:0,withheld:1,
      onlyBoard:0,hidden:1,inventory:{weeks},excludedBoard:[{id,reason,...boardMatchup}]}};
}
const earlier = snapshot(false,boardTime);
function compare(before,after) {
  return boardDiff(scheduleSnapshot(before,reviewTime(time)),
    scheduleSnapshot(after,reviewTime("2026-12-15T12:00:00+00:00")), null);
}
const diff = compare(earlier,snapshot(true,later));
assert.equal(diff.rows.length,1);
assert.equal(diff.rows[0][1],"Withheld matchup changed");
assert.match(diff.rows[0][2],/2026-12-23 10:00:00 UTC/);
assert.match(diff.rows[0][3],/10:00:00.000001 UTC/);
assert.equal(diff.coverage.get(id),"Withheld");
assert.match(diff.summary,/Board matches lost · 0. Gained · 0/);
assert.equal(compare(earlier,snapshot(true,boardTime)).rows.length,0);
const teams = compare(snapshot(false,weekly,"C"),snapshot(true,weekly,"<img>"));
assert.equal(teams.rows[0][1],"Withheld matchup changed");
assert.match(teams.rows[0][3],/&lt;img&gt;/);
for (const corrupt of [
  s => delete s.audit.excludedBoard,
  s => s.audit.excludedBoard[0].time = "bad",
  s => s.audit.excludedBoard[0].id = "2",
  s => s.audit.excludedBoard[0].reason = "Other reason",
  s => s.audit.starts[0].boardMatchup.time = weekly,
  s => {s.conflicts++;s.audit.excludedBoard.push(s.audit.excludedBoard[0]);},
  s => s.audit.starts[0].boardMatchup.away = s.audit.excludedBoard[0].away = "TBD",
]) {
  const after = snapshot(true,later);
  corrupt(after);
  assert.equal(compare(earlier,after).rows.length,0,String(corrupt));
}
""")

    def test_earlier_withheld_board_entry_stays_out_of_shared_losses(self):
        self.run_script("""
const kickoff = "2026-12-21T12:00:00.000001+00:00";
const conflict = {id,away:"A",home:"B",reason:"Kickoffs differ",
  time:"2026-12-20T12:00:00+00:00"};
const game = {id,time:kickoff,away:"A",home:"B",weeklyAt:time};
const weeks = [{week:1,updated:time,games:1,missing:1,verified:0,unverified:0}];
const previous = {season:2026,weeklyV1:[[id,1,"A","B",kickoff,null]],
  evaluation:{finals:0},games:[],weeklyListings:[],conflicts:1,generated:time,
  audit:{starts:[],end:"2026-12-21T12:00:00+00:00",weeklyCount:1,verified:0,
    expected:0,matched:0,absent:0,withheld:0,onlyBoard:0,hidden:0,
    inventory:{weeks},excludedBoard:[conflict]}};
const current = {...previous,conflicts:0,
  weeklyListings:[{...game,codes:["A","B"],scheduleOnly:true}],
  audit:{...previous.audit,expected:1,absent:1,excludedBoard:[],
    end:"2026-12-22T12:00:00+00:00",
    starts:[{...game,status:"Absent",hidden:false,reason:"Schedule only"}]}};
function compare() {
  return boardDiff(scheduleSnapshot(previous,reviewTime(time)),
    scheduleSnapshot(current,reviewTime("2026-12-15T12:00:00+00:00")),null);
}
const diff = compare();
assert.equal(diff.rows.length,0);
assert.equal(diff.entered.length,1);
assert.match(diff.entered[0][2],/Earlier board · Withheld · Kickoffs differ.*2026-12-20/);
assert.equal(diff.entryFiles.filters()[0].values.get(id),"Still within 24 hours");
assert.equal(diff.changeFiles.filters()[0].values.size,0);
previous.audit.excludedBoard.push(conflict);
assert.doesNotMatch(compare().entered[0][2],/Earlier board/);
""")

    def test_delayed_finals_follow_current_evidence_without_carrying_a_grade(self):
        self.run_script("""
const built = "2026-12-15T12:00:00+00:00";
const earlierBuild = "2026-12-15T09:00:00+00:00";
function review(at, events) {
  const weeklyV1 = [], gaps = [], notebookChecks = {};
  let verified = 0, unverified = 0, overdue = 0;
  for (const [key, score, label, kickoff=time, reason] of events) {
    weeklyV1.push([key,1,"A","B",kickoff,score]);
    if (Array.isArray(score)) {
      verified++;
      continue;
    }
    const final = score === "unverified";
    if (final) unverified++;
    else overdue++;
    notebookChecks[key] = {time:kickoff,updated:at,archive:label,overdue:!final};
    gaps.push({id:key,week:1,away:"A",home:"B",time:kickoff,updated:at,archive:label,
      final,reason:reason ?? unverifiedReasons.get(label)});
  }
  const games = weeklyV1.length;
  const weeks = [{week:1,updated:at,games,missing:overdue,overdue,verified,unverified}];
  return {weeklyV1,notebookChecks,evaluation:{finals:verified+unverified},
    audit:{weeklyCount:games,verified,overdue,gaps:gaps.reverse(),inventory:{weeks}}};
}
const old = review(earlierBuild,[
  ["1",null,"No score"],["10",null,"Score recorded"],["2",null,"No score"],
  ["3",null,"No entry"],["4",null,"Score recorded"],["5",null,"No entry"],
  ["6",null,"Score recorded"],["7",null,"No score"],["8",[7,0]],["9",null,"No score"]
]);
const current = review(built,[
  ["1",null,"Score recorded"],["10",null,"Invalid score"],
  ["2","unverified","Score recorded"],["3","unverified","Invalid score"],
  ["4",[0,0]],["5","unverified","No entry",time,"<img src=x>"],
  ["6",null,"No score",start],["8",null,"No score"],["9","unverified","No score"],
  ["11",null,"Score recorded"]
]);
const saved = JSON.stringify([old,current]);
const prior = scheduleSnapshot(old,reviewTime(earlierBuild));
const latest = scheduleSnapshot(current,reviewTime(built));
const original = {time,away:"A",home:"B"};
const roster = new Map([["1",{row:original}],["2",{row:{...original,time:start}}],
  ["4",{row:{...original,status:"Tie"}}],["6",{row:original}]]);
const controls = {};
document.getElementById = key => controls[key] ??= {value:"",id:key};
let markup, render, blocker;
const lookup = {output:{insertAdjacentHTML(_,html){markup=html;}},
  register(prefix,rows,filters,show,hiddenBy){
    assert.equal(prefix,"delay");
    render=(key)=>show(key?rows.filter(r=>r[0]===key):rows);
    blocker=hiddenBy;
  }};
showDelays(lookup,prior,latest,roster,new Map());
assert.equal(render(),11);
assert.match(markup,/New archive scores awaiting weekly finals · 1/);
assert.match(markup,/Archive scores no longer shown while overdue · 1/);
assert.match(markup,/Archive confirmation needed · 2/);
assert.match(markup,/Review listing · 3/);
assert.match(markup,/Exact matchup · 2/);
assert.doesNotMatch(controls.delayRows.innerHTML,/<img|data-grade-event/);
for (const [key, expected] of Object.entries({
  1:"Weekly final needed",10:"Both sources needed",2:"Scores disagree",
  3:"Archive confirmation needed",4:"Result verified",5:"Evidence unavailable",
  6:"Review listing",7:"Review listing",8:"Both sources needed",
  9:"Archive confirmation needed",11:"Review listing"
})) {
  controls.delayEvidence.value=expected;
  assert.equal(render(key),1,key);
  if (key==="10") assert.match(controls.delayRows.innerHTML,/archive no longer shows/);
  if (key==="4") assert.match(controls.delayRows.innerHTML,/Excluded tie/);
  if (key==="6") {
    assert.match(controls.delayRows.innerHTML,/000001 UTC/);
    assert.doesNotMatch(controls.delayRows.innerHTML,/archive no longer shows|Revised matchup/);
  }
}
controls.delayEvidence.value="Scores disagree";
controls.delayFrozen.value="Exact matchup";
assert.equal(render("1"),0);
assert.equal(blocker().id,"delayEvidence");
assert.equal(render("2"),0);
assert.equal(blocker().id,"delayFrozen");
controls.delayFrozen.value="Revised matchup";
assert.equal(render(),1);
assert.match(controls.delayRows.innerHTML,/recorded scores disagree/);
assert.equal(JSON.stringify([old,current]),saved);
delete current.audit.gaps;
delete current.notebookChecks;
showDelays(lookup,prior,scheduleSnapshot(current,reviewTime(built)),new Map(),new Map());
assert.doesNotMatch(markup,/delayFrozen|Archive scores no longer shown|New archive scores/);
assert.match(markup,/Evidence unavailable · 7/);
""")
