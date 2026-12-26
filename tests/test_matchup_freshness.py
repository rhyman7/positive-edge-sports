"""Exercise the private page's schedule clock with synthetic football cards."""

import shutil
import subprocess
import unittest

from build import season_page


@unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
class MatchupFreshness(unittest.TestCase):
    def run_script(self, checks):
        html = season_page({}, "2026-10-31T12:00:00.000001Z")
        script = html.split("<script>", 1)[1].split("</script>", 1)[0]
        setup, boundary, _ = script.partition("\nconfigure();\n")
        self.assertTrue(boundary)
        stubs = """
const assert = require("node:assert/strict");
const handlers = {};
const document = {addEventListener(type, fn) { handlers[type] = fn; }}, window = document;
"""
        fixture = """
football = true;
d = {generated: "2026-10-31T11:00:00.000001Z", season: 2026};
const game = {id: "ONE", away: "Alpha", home: "Beta", matched: true,
  weeklyAt: "2026-10-31T10:00:00.000001Z", time: "2026-11-01T12:00:00Z"};
const built = preciseInstant(data.built);
"""
        subprocess.run(["node"], input=stubs + setup + fixture + checks,
                       text=True, check=True)

    def test_source_selection_and_precise_deadlines(self):
        self.run_script("""
const text = (changes = {}) => matchupTiming({...game, ...changes}, built);
const both = text();
assert.match(both, /Recheck before kickoff/);
assert.match(both, /Weekly file.*5:00 AM ET.*10:00:00.000001 UTC.*Board.*6:00 AM ET/s);
assert.doesNotMatch(text({scheduleOnly:true}), /Board/);
assert.match(text({scheduleOnly:true}), /Schedule only.*Weekly file/s);
assert.doesNotMatch(text({matched:false}), /Weekly file/);
assert.match(text({matched:false}), /Board only.*Board reaches/s);
assert.doesNotMatch(text({time:"2026-11-01T05:00:00.000001-05:00"}), /Recheck/);
assert.match(text({time:"2026-11-01T05:00:00.000002-05:00"}), /Weekly file/);
assert.doesNotMatch(text({time:"2026-11-01T05:00:00.000002-05:00"}), /Board/);
assert.doesNotMatch(text({weeklyAt:"<img>"}), /<img>|Weekly file reaches/);
assert.equal(scheduleLabel(game, built), "");
football = false;
assert.equal(text(), "");
""")

    def test_detail_warning_is_a_single_status_outside_the_card_list(self):
        self.run_script("""
metrics = Array(12).fill("Metric");
d.teams = {Alpha: Array(12).fill(1), Beta: Array(12).fill(2)};
d.history = {Alpha: [], Beta: []};
d.plays = 0;
d.ratedAt = d.generated;
const weekly = {...game, scheduleOnly:true, matched:false};
for (const markup of [details(game), weeklyDetails(weekly)]) {
  assert.equal(markup.split('id="matchTiming"').length, 2);
  assert.match(markup, /id="matchTiming" role="status"[^>]*data-timing="ONE"/);
}
for (const row of [game, weekly]) {
  assert.doesNotMatch(matchupButton(row), /matchTiming|role="status"/);
}
""")

    def test_tick_preserves_card_labels_and_stops_reminders_at_kickoff(self):
        self.run_script("""
d.games = [game];
selected = game.id;
const detail = {dataset:{timing:game.id}, id:"matchTiming"};
let writes = 0, value = "";
Object.defineProperty(detail, "textContent", {
  get: () => value, set: text => { writes++; value = text; }
});
const card = {dataset:{timing:game.id}}, age = {};
document.getElementById = id => id === "scheduleAge" ? age : null;
document.querySelectorAll = selector => selector === "[data-timing]" ? [card, detail] : [];
function tick(instant) { Date.now = () => Date.parse(instant); updateTimes(); }
tick(data.built);
assert.match(value, /Recheck before kickoff/);
assert.equal(card.textContent, "");
tick("2026-11-01T10:00:00.000Z");
assert.equal(writes, 1);
tick("2026-11-01T10:00:00.001Z");
assert.match(value, /Weekly file over 24 hours old.*Board reaches/s);
assert.doesNotMatch(value, /Weekly file reaches/);
tick("2026-11-01T11:00:00.001Z");
assert.equal(value, card.textContent);
assert.match(value, /Board over 24 hours old.*Weekly file over 24 hours old/);
tick(game.time);
assert.equal(value, "Start time passed · result unknown");
""")

    def test_kickoff_age_counts_use_only_applicable_sources(self):
        self.run_script(r"""
const atLimit = {...game, time: "2026-11-01T10:00:00.000001Z"};
const after = {...atLimit, time: "2026-11-01T10:00:00.000002Z"};
const weekly = {...after, scheduleOnly: true, matched: false};
const single = {...after, matched: false, weeklyAt: null};
const invalid = {...game, weeklyAt: "missing"};
assert.deepEqual(kickoffAges(atLimit), ["recent"]);
assert.deepEqual(kickoffAges(after), ["old", "weekly"]);
assert.deepEqual(kickoffAges(game), ["old", "board", "weekly"]);
assert.deepEqual(kickoffAges(weekly), ["old", "weekly"]);
assert.deepEqual(kickoffAges(single), ["recent"]);
assert.deepEqual(kickoffAges(invalid), ["unknown"]);
const cards = [atLimit, after, game, weekly, single, invalid];
const before = kickoffAgeOptions(cards);
assert.match(before, /Any over 24h \(3\)/);
assert.match(before, /Weekly file over 24h \(3\)/);
assert.match(before, /Board over 24h \(1\)/);
assert.match(before, /All within 24h \(2\)/);
assert.match(before, /Age unknown \(1\)/);
Date.now = () => Date.parse("2026-11-03T12:00Z");
assert.equal(kickoffAgeOptions(cards), before);
""")

    def test_kickoff_age_intersects_search_date_and_source(self):
        self.run_script("""
const fields = {search:{value:""}, date:{value:""}, scheduleSource:{value:""},
  kickoffAge:{value:"weekly"}};
document.getElementById = id => fields[id];
metrics = Array(12).fill("Metric");
d.teams = {Alpha: Array(12).fill(1), Beta: Array(12).fill(2)};
d.history = {Alpha: [], Beta: []};
d.ratedAt = d.generated;
d.plays = 0;
d.games = [game, {...game, id:"TWO", matched:false, weeklyAt:null}];
d.weeklyListings = [{...game, id:"THREE", scheduleOnly:true, matched:false}];
assert.match(board(), /2 GAMES/);
fields.scheduleSource.value = "weekly";
assert.match(board(), /1 GAME/);
assert.equal(selected, "THREE");
fields.search.value = "Event TWO";
assert.match(board(), /id="clearCardFilters"/);
fields.scheduleSource.value = "board";
assert.match(board(), /id="clearKickoffAge"/);
fields.date.value = "2026-11-03";
assert.match(board(), /id="clearEventFilters"/);
fields.kickoffAge.value = "board";
assert.match(board(), /id="clearEventDate"/);
fields.date.value = "";
assert.match(board(), /data-game="TWO"/);
assert.equal(selected, "TWO");
""")

    def test_age_recovery_keeps_matching_filters_and_invalid_drafts(self):
        self.run_script("""
let focused, rendered = 0;
function field(id, value) {
  return {id, value, dataset:{applied:value}, focus(){focused = id;}};
}
const age = field("kickoffAge", "board");
const source = field("scheduleSource", "weekly");
const fields = {search:field("search","Event ONE"), date:field("date","2026-11-03"),
                scheduleSource:source, kickoffAge:age, chance:{validity:{badInput:true},
                reportValidity:()=>false}, note:{value:"Unfinished"}};
document.getElementById = id => fields[id];
render = () => { rendered++; };
function clear(id, dataset = {}) {
  handlers.click({target:{closest:()=>({id, dataset})}});
}
clear("clearEventFilters", {age:"false", source:"true"});
assert.equal(fields.date.value, "");
assert.equal(source.value, "");
assert.equal(fields.search.value, "Event ONE");
assert.equal(age.value, "board");
assert.equal(focused, "search");
dirty = true;
selected = game.id;
d.games = [game];
age.value = "weekly";
handlers.change({target:age});
assert.equal(rendered, 1);
assert.equal(age.value, "board");
assert.equal(fields.note.value, "Unfinished");
assert.equal(dirty, true);
dirty = false;
clear("clearKickoffAge");
assert.equal(focused, "kickoffAge");
assert.equal(age.dataset.applied, "");
assert.equal(age.value, "");
""")

    def test_next_score_check_groups_exact_deadlines_and_advances(self):
        self.run_script("""
const fields = {nextScoreCheck:{}, scoreReminder:{}, clearScoreQuery:{}, clearEarlyScoreQuery:{}};
document.getElementById = id => fields[id];
document.createElement = () => ({dataset:{}, append() {}});
function Option(textContent, value) { Object.assign(this, {textContent, value}); }
for (const prefix of ["score", "earlyScore"]) {
  const list = {rows:[], get childElementCount() { return this.rows.length; },
    replaceChildren(...rows) { this.rows = rows; }};
  const summary = {};
  fields[prefix+"Checks"] = {dataset:{}, contains:()=>false,
    querySelector:q=>q==="ol" ? list : summary, querySelectorAll:()=>list.rows};
  for (const suffix of ["Timing", "Archive", "TimeHelp", "TimeMissing", "Query", "CheckCount"])
    fields[prefix+suffix] = {value:"", options:[], closest:()=>({}), replaceChildren() {}};
}
const picker = fields.earlyScoreWindow = {value:"next",
  options:checkWindows.map(([key])=>({value:key}))};
const rows = () => fields.earlyScoreChecks.querySelectorAll("li");
const visible = () => rows().filter(item=>!item.hidden).map(item=>reminderRows.get(item).reminder.id);
const tick = time => updateScoreChecks(preciseInstant("2026-10-31T"+time+"Z"));
const entry = (id, time, result=null) => [id, 1, "Alpha", "Beta", "2026-10-31T"+time, result];
d.audit = {};
d.weeklyV1 = [
  entry("later", "07:00:00.000002Z"), entry("first", "07:00:00.000001Z"),
  entry("tie", "03:00:00.000001-04:00"), entry("past", "06:00:00.000001Z"),
  entry("scored", "06:30Z", "verified"), entry("future", "14:00Z"),
];
const before = JSON.stringify(d);
assert.match(scoreFilters("earlyScore"), /aria-describedby="nextScoreCheck".*value="next">Next check/);
assert.doesNotMatch(scoreFilters("score"), /earlyScoreWindow/);
tick("12:00:00.000001");
assert.deepEqual(visible(), ["first", "tie"]);
assert.match(fields.nextScoreCheck.textContent, /13:00:00.000001 UTC · 2 games/);
assert.deepEqual(picker.options.map(o=>o.textContent), [
  "All check times (3)", "Within one hour (2)", "More than one hour (1)", "Next check (2)"]);
const firstItem = rows()[0];
fields.earlyScoreQuery.value = "event later";
filterScoreChecks("earlyScore");
assert.deepEqual(visible(), []);
assert.match(fields.earlyScoreCheckCount.textContent, /hidden by the selected filters/);
tick("12:00:00.000002");
assert.equal(rows()[0], firstItem);
assert.equal(picker.options[1].textContent, "Within one hour (3)");
assert.equal(picker.options[3].textContent, "Next check (2)");
picker.value = "soon";
filterScoreChecks("earlyScore");
assert.deepEqual(visible(), ["later"]);
picker.value = "next";
tick("13:00:00.000001");
assert.deepEqual(visible(), ["later"]);
assert.equal(picker.value, "next");
assert.match(fields.nextScoreCheck.textContent, /13:00:00.000002 UTC · 1 game$/);
assert.equal(fields.scoreChecks.querySelectorAll("li").length, 2);
fields.earlyScoreQuery.value = "event tie";
filterScoreChecks("earlyScore");
assert.match(fields.earlyScoreCheckCount.textContent, /reached six hours/);
tick("13:00:00.000002");
assert.equal(fields.earlyScoreChecks.hidden, true);
assert.equal(picker.value, "");
assert.match(fields.nextScoreCheck.textContent, /20:00:00 UTC · 1 game$/);
tick("20:00");
assert.equal(fields.nextScoreCheck.textContent, "");
assert.equal(JSON.stringify(d), before);
""")
