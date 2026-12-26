"""Exercise verified football comparisons in the generated private page."""

import shutil
import subprocess
import unittest

from build import season_page


@unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
class CommonOpponents(unittest.TestCase):
    def run_script(self, checks):
        html = season_page({}, "2026-10-31T12:00:00Z")
        script = html.split("<script>", 1)[1].split("</script>", 1)[0]
        setup, boundary, _ = script.partition("\nconfigure();\n")
        self.assertTrue(boundary)
        stubs = """
const assert = require("node:assert/strict");
const panel = {open:false};
const fields = {labMessage:{}, log:{
  querySelector(selector) {
    return selector.endsWith("[open]") ? (panel.open ? panel : null) : panel;
  },
  set innerHTML(text) { this.html = text; panel.open = false; },
  get innerHTML() { return this.html; }
}};
const document = {addEventListener(){}, getElementById(id){return fields[id]}};
const window = document;
"""
        fixture = """
football = true;
const cut = "2026-10-30";
const last = "2026-10-31T03:59:59Z", next = "2026-10-31T04:00:00Z";
const old = "2026-09-01T17:00:00Z";
const third = "<Third & Co>";
d = {history:{
  Alpha:[[old, third, 0, 14], [last, third, 17, 3], [old, "Beta", 3, 7],
         [old, "Delta", 6, 6], [old, "Only", 14, 0]],
  Beta:[[old, third, 0, 0], [old, "Alpha", 7, 3], [next, "Delta", 7, 6],
        [last, third, 7, 21], [old, "ONLY", 14, 0]]
}};
"""
        subprocess.run(["node"], input=stubs + setup + fixture + checks,
                       text=True, check=True)

    def test_eastern_cutoff_exact_names_and_repeated_games(self):
        self.run_script("""
const a = d.history.Alpha, b = d.history.Beta;
a.push([...a[0]]);
const before = JSON.stringify(d);
assert.deepEqual(commonOpponentRows("Alpha", "Beta", cut), [
  [third, [a[1], a[0], a[5]], [b[3], b[0]]]
]);
assert.deepEqual(commonOpponentRows("Beta", "Alpha", day(data.built)), [
  [third, [b[3], b[0]], [a[1], a[0], a[5]]], ["Delta", [b[2]], [a[3]]]
]);
assert.equal(JSON.stringify(d), before);
assert.match(commonOpponentHistory("Alpha", "Beta", "2026-08-31"),
             /No verified common opponents.*incomplete/);
""")

    def test_score_filter_keeps_adverse_results_and_empty_samples(self):
        self.run_script("""
const view = commonOpponentHistory("Alpha", "Beta", cut, 20);
assert.match(view, /Verified common opponents · 1/);
assert.match(view, /role="region" aria-label="Verified common opponents/);
assert.ok(view.includes('<th scope="row">&lt;Third &amp; Co&gt;</th>'));
assert.doesNotMatch(view, /<Third|Delta/);
assert.match(view, /1 of 2 · Mean margin 14.0.*W 17–3.*L 0–14 · Below minimum/s);
assert.match(view, /1 of 2 · Mean margin -14.0.*L 7–21.*T 0–0 · Below minimum/s);
const none = commonOpponentHistory("Alpha", "Beta", cut, 100);
assert.equal(none.split("0 of 2 · No qualifying games").length, 3);
assert.equal(none.split("Below minimum").length, 5);
assert.doesNotMatch(none, /Mean margin 0|NaN|Infinity/);
""")

    def test_lab_sample_limit_only_applies_to_logs(self):
        self.run_script("""
for (const [id,value] of Object.entries({
  first:"Alpha", second:"Beta", cut, limit:"5", minimum:"0"
})) fields[id] = {value, checkValidity:()=>true};
for (let i=0;i<6;i++) d.history.Alpha.push([last,"Only",10,3]);
updateLab();
const comparison = () => fields.log.innerHTML.split('class="commonOpponents"')[1].split("</details>")[0];
assert.match(comparison(), /2 of 2 · Mean margin 0.0/);
const initial = comparison();
panel.open = true;
fields.limit.value = "999";
updateLab();
assert.equal(comparison(), initial);
assert.ok(panel.open);
fields.minimum.value = "20";
updateLab();
assert.match(comparison(), /1 of 2 · Mean margin 14.0/);
fields.cut.value = day(data.built);
updateLab();
assert.match(comparison(), /Verified common opponents · 2/);
for (const second of ["Alpha", ""]) {
  fields.second.value = second;
  updateLab();
  assert.doesNotMatch(fields.log.innerHTML, /commonOpponents/);
}
football = false;
fields.second.value = "Beta";
updateLab();
assert.doesNotMatch(fields.log.innerHTML, /commonOpponents/);
""")

    def test_matchup_and_later_listing_use_the_same_build_cutoff(self):
        self.run_script("""
metrics = Array(12).fill("Metric");
d.teams = {Alpha: Array(12).fill(1), Beta: Array(12).fill(2)};
d.generated = d.ratedAt = data.built;
d.plays = 0;
const start = "2026-11-14T18:00:00+00:00";
const card = {id:"one", time:start, away:"Alpha", home:"Beta", matched:true,
              weeklyAt:data.built};
const expected = commonOpponentHistory("Alpha", "Beta", day(data.built));
assert.match(expected, /Verified common opponents · 2/);
assert.ok(details(card).includes(expected));
d.audit = {end:"2026-11-07T12:00:00+00:00",inventory:{weeks:[{week:10,updated:data.built}]}};
d.weeklyV1 = [["one",10,"A","B",start,null]];
d.notebookChecks = {one:{pair:["Alpha","Beta"], time:start}};
const dialog = {setAttribute(){}};
document.createElement = () => dialog;
document.body = {append(){}};
fields.historySample = {value:"5",addEventListener(){}};
fields.historyLogs = {};
showReview = () => {};
compareListing({dataset:{historyEvent:"one"}});
assert.ok(dialog.innerHTML.includes(expected));
""")
