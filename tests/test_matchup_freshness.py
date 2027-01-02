"""Exercise the private page's schedule clock with synthetic football cards."""

import json
import shutil
import subprocess
import unittest

from build import season_page
from evaluation import PENDING_FORECAST_LABELS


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

    def run_rating_starts(self, checks):
        self.run_script(r"""
league="cfb";
const when=s=>"2026-10-31T"+s+"+00:00", boundary=when("05:00:00.000001");
const updated=data.built=when("12:00:00.000001");
const other="<Beta>", pair=["Alpha",other];
const outcomes={},notebookChecks={},gaps=[];
const rows=[
  ["1",when("05:00:00"),[3,7]],["2",boundary,[0,7]],["3",boundary,[7,7]],
  ["4",when("06:00:00.000001"),null],["5",when("06:00:00.000002"),null],
  ["6",when("09:00:00"),"unverified"],["7",updated,null],["8",null,null],
  ["9",when("10:00:00"),null],["10",when("13:00:00"),null]
];
for(const [id,time,result] of rows){
  if(Array.isArray(result)){outcomes[id]=[time,...pair,...result];continue;}
  const final=result==="unverified", overdue=id==="4";
  const reason=final?"Score conflict":"Post-kickoff file missing score";
  const archive=final?"Score recorded":"No score";
  notebookChecks[id]={time,updated,pair:id==="9"?null:pair,reason,overdue,archive};
  if(overdue||final) gaps.push({id,week:7,away:"A",home:"B",time,updated,pair,reason,archive,final});
}
const file={week:7,updated,games:10,verified:3,unverified:1,missing:6,overdue:1,undated:1};
Object.assign(d,{ratedAt:boundary,week:6,plays:42,teams:{Alpha:[],[other]:[],Else:[]},
  weeklyV1:rows.map(([id,time,result])=>[id,7,"A","B",time,result]),
  audit:{weeklyCount:10,verified:3,overdue:1,undated:1,inventory:{weeks:[file]},gaps},
  evaluation:{finals:4},notebookChecks,outcomes});
const original=JSON.stringify([d,notes]);
const view=()=>ratingCoverage(pair);
""" + checks)

    def test_rating_starts_compare_exact_times_and_keep_distinct_verified_games(self):
        self.run_rating_starts(r"""
const html=view();
assert.match(html,/Weekly starts since ratings update · 5/);
assert.match(html,/2 verified · 3 unresolved/);
assert.match(html,/Event 2<.*Verified final · 0–7.*Event 3<.*Verified tie · 7–7/s);
assert.match(html,/Event 4<.*Overdue score.*Event 5<.*First six hours.*Event 6<.*Unverified final/s);
assert.doesNotMatch(html,/Event (1|7|8|9|10)<|<Beta>/);
assert.match(html,/&lt;Beta&gt;/);
assert.equal((html.match(/data-rating-event=/g)||[]).length,3);
assert.equal(JSON.stringify([d,notes]),original);
d.ratedAt="2026-10-31T01:00:00.000001-04:00";
assert.match(view(),/Weekly starts since ratings update · 5/);
d.ratedAt=when("05:00:00.000002");
assert.match(view(),/0 verified · 3 unresolved/);
d.ratedAt=when("12:00:00.000002");
assert.match(view(),/Ratings time unavailable/);
football=false;
assert.equal(view(),"");
""")

    def test_rating_starts_scope_rankings_and_matchups_to_visible_teams(self):
        self.run_rating_starts(r"""
const fields={sort:{value:"8"},search:{value:"alp"}};
document.getElementById=id=>fields[id];
metrics=Array(12).fill("Metric");
d.teams.Alpha=Array(12).fill(1);
d.teams[other]=Array(12).fill(2);
d.teams.Else=Array(12).fill(3);
d.history={Alpha:[],[other]:[]};
assert.match(rankings(),/Weekly starts since ratings update · 5/);
fields.search.value="else";
assert.doesNotMatch(rankings(),/Event 4<|data-rating-event/);
assert.match(details({...game,home:other}),/Weekly starts since ratings update · 5/);
outcomes["2"][3]=17;
assert.doesNotMatch(view(),/Verified final · 17–7|Verified final · 0–7/);
assert.match(view(),/Rating comparison unavailable/);
""")

    def test_rating_starts_recheck_evidence_before_opening_and_keep_drafts(self):
        self.run_rating_starts(r"""
dirty=true;
let opened;
showGapReview=(b,link,source)=>{opened=[link.gap.id,source]};
const dataset={ratingEvent:"4",ratingAway:"Alpha",ratingHome:other,ratingStart:rows[3][1]};
const click=()=>handlers.click({target:{closest:()=>({dataset})}});
click();
assert.deepEqual(opened,["4","nearby"]);
assert.equal(JSON.stringify([d,notes]),original);
assert.equal(dirty,true);
opened=null;
dataset.ratingAway="Else"; click(); assert.equal(opened,null);
dataset.ratingAway="Alpha";
d.ratedAt=when("06:00:00.000002"); click(); assert.equal(opened,null);
d.ratedAt=boundary;
gaps[0].time=when("06:00:00"); click(); assert.equal(opened,null);
assert.doesNotMatch(view(),/data-rating-event="4"/);
""")

    def run_ungraded_forecasts(self, checks):
        self.run_script(r"""
league="cfb";
const oldTime="2026-10-31T11:00:00.000001+00:00";
data.built="2026-10-31T12:00:00.000001+00:00";
const updated="2026-10-31T10:00:00+00:00";
function review(at,rows){
  const gaps=[], notebookChecks={}, pendingForecasts={}, unverifiedForecasts={};
  const weeklyV1=rows.map(([id,label,time=oldTime,archive="No score",away="A",home="B",score=null])=>{
    const overdue=score===null && reviewTime(at)-reviewTime(time)>=21600000000;
    const final=score==="unverified";
    if(overdue||final) gaps.push({id,time,archive,away,home,updated,week:0,final,
      reason:final?"Archive score missing":"Missing score"});
    notebookChecks[id]={time,updated,archive,overdue};
    if(label) (final?unverifiedForecasts:pendingForecasts)[id]=label;
    return [id,0,away,home,time,score];
  });
  const games=rows.length, verified=weeklyV1.filter(r=>Array.isArray(r[5])).length;
  const unverified=gaps.filter(g=>g.final).length, overdue=gaps.length-unverified;
  const audit={weeklyCount:games,verified,overdue,gaps,inventory:{weeks:[
    {week:0,games,verified,unverified,missing:games-verified-unverified,overdue,updated}]}};
  if(Object.keys(pendingForecasts).length) audit.pendingForecasts=pendingForecasts;
  if(Object.keys(unverifiedForecasts).length) audit.unverifiedForecasts=unverifiedForecasts;
  return {season:2026,weeklyV1,audit,notebookChecks,evaluation:{finals:verified+unverified}};
}
const live="Earlier live match", flag="Flagged freeze", differs="Latest live matchup differs";
const diff=(before,after)=>ungradedForecastDiff(
  scheduleSnapshot(before,reviewTime(oldTime)),scheduleSnapshot(after,reviewTime(data.built)));
""" + checks)

    def test_unverified_forecast_comparison_tracks_arrival_and_withdrawal(self):
        self.run_ungraded_forecasts(r"""
const early="2026-10-31T06:00:00.000001+00:00";
const missing=[["1",live,early]], final=[["1",flag,early,"No score","A","B","unverified"]];
const verified=[["1",null,early,"Score recorded","A","B",[0,7]]];
const prior=review(oldTime,missing);
d=review(data.built,final);
const row=diff(prior,d).rows[0];
assert.deepEqual(row.slice(0,4),["1","Changed check",live,flag]);
assert.match(row[4],/Unverified/);
assert.match(recentResults(),/Ungraded forecast · Flagged freeze/);
assert.match(resultSummary(d.audit),/id="gapForecastControls"/);
assert.equal(diff(review(oldTime,final),d).rows[0][1],"Unchanged check");
assert.equal(diff(review(oldTime,final),review(data.built,missing)).rows[0][3],live);
assert.deepEqual(diff(review(oldTime,verified),d).rows,[]);
assert.deepEqual(diff(review(oldTime,final),review(data.built,verified)).rows,[]);
delete d.audit.unverifiedForecasts;
assert.equal(diff(prior,d).rows[0][1],"Earlier check only");
for(const bad of [null,{},{"1":"<bad>"},{"1":flag,"2":flag}]){
  d.audit.unverifiedForecasts=bad;
  assert.match(diff(prior,d).summary,/unavailable/);
}
""")

    def test_ungraded_forecast_changes_without_weekly_changes(self):
        self.run_ungraded_forecasts(r"""
const prior=review(oldTime,[["1",live],["2",flag],["3",differs]]);
d=review(data.built,[["1",flag],["2",flag],["3",live]]);
const initial=JSON.stringify([prior,d,notes]);
const fields={};
const field=()=>({value:"",addEventListener(k,fn){this[k]=fn},childElementCount:0,
  replaceChildren(){this.childElementCount=0},append(el){this.childElementCount++;this.last=el}});
document.getElementById=id=>fields[id]??=field();
document.createElement=field;
const status={},output={insertAdjacentHTML(where,html){this.innerHTML+=html}};
const compare=()=>compareSchedule(prior,oldTime,status,output);
compare();
assert.match(status.textContent,/0 changed events/);
assert.match(status.textContent,/Ungraded forecast checks · 2 changed · 1 unchanged/);
assert.match(output.innerHTML,/id="ungradedChanges"/);
assert.match(fields.ungradedRows.innerHTML,/Earlier live match<\/td><td>Flagged freeze/);
assert.match(fields.ungradedRows.innerHTML,/Latest live matchup differs<\/td><td>Earlier live match/);
fields.ungradedFilter.value=flag;
fields.ungradedFilter.change();
assert.equal(fields.ungradedCount.textContent,"2 of 3 games");
fields.eventLookup.value="Event 3";
fields.eventLookup.input();
assert.equal(fields.eventLinks.last.textContent,"Ungraded forecasts (filtered)");
fields.ungradedFilter.value="Changed check";
fields.ungradedFilter.change();
assert.equal(fields.ungradedCount.textContent,"1 of 3 games");
assert.equal(fields.eventLinks.last.textContent,"Ungraded forecasts");
assert.equal(JSON.stringify([prior,d,notes]),initial);
prior.audit.pendingForecasts["2"]="<img src=x>";
compare();
assert.match(status.textContent,/0 changed events/);
assert.match(status.textContent,/Ungraded forecast comparison unavailable/);
assert.doesNotMatch(output.innerHTML,/ungradedChanges|<img/);
""")

    def test_ungraded_forecast_requires_same_elapsed_unscored_matchup(self):
        self.run_ungraded_forecasts(r"""
const later="2026-10-31T11:00:00.000002+00:00", early="2026-10-31T06:00:00.000001+00:00";
const older="2026-10-28T18:00:00+00:00";
const prior=review(oldTime,[["1",live,early],["2",live],["3",live],["4",null,later],
  ["5",live,early],["6",flag,older],["7",null,oldTime,"No entry"],["8",live],
  ["9",null,early,"Score recorded","A","B",[0,7]]]);
const current=review(data.built,[["1",differs,early],["2",flag,later],["3",flag,oldTime,"No score","B","A"],
  ["4",live,later],["5",null,early,"Score recorded","A","B",[3,7]],["6",flag,older],
  ["7",flag],["8",null,oldTime,"Reconstructed archive"],["9",live,early]]);
const result=diff(prior,current);
assert.deepEqual(result.rows.map(r=>r.slice(0,4)),[
  ["1","Changed check",live,differs],["6","Unchanged check",flag,flag],
  ["7","Current check only","Not recorded",flag],["8","Earlier check only",live,"Not recorded"]]);
assert.match(result.rows[0][4],/Score overdue/);
assert.match(result.summary,/1 changed · 1 unchanged · 2 recorded in one review/);
const legacy=review(oldTime,[["1",null,early]]);
assert.equal(diff(legacy,current).rows[0][1],"Current check only");
assert.equal(diff(legacy,review(data.built,[["1",null,early]])).summary,"");
""")

    def test_ungraded_forecast_rejects_partial_or_contradictory_checks(self):
        self.run_ungraded_forecasts(r"""
const rows=[["1",live],["2",flag]];
const current=review(data.built,rows);
for(const mutate of [
  r=>delete r.audit.pendingForecasts["2"],
  r=>r.audit.pendingForecasts["3"]=live,
  r=>r.audit.pendingForecasts["1"]="Unknown",
  r=>r.audit.pendingForecasts=null,
  r=>r.notebookChecks["1"].archive="Reconstructed archive",
  r=>r.notebookChecks["1"].time=updated,
  r=>r.weeklyV1[0][2]="TBD",
  r=>r.weeklyV1[0][2]=" b ",
  r=>r.weeklyV1[0][4]=data.built,
]){
  const prior=review(oldTime,rows);
  mutate(prior);
  const result=diff(prior,current);
  assert.deepEqual(result.rows,[]);
  assert.match(result.summary,/unavailable/);
}
const nfl=review(oldTime,[["2026_00_A_B",live]]);
league="nfl";
assert.equal(diff(nfl,review(data.built,[["2026_00_A_B",flag]])).rows[0][1],"Changed check");
""")

    def test_week_file_warnings_survive_zero_event_changes(self):
        self.run_script(r"""
league="cfb";
data.built="2026-10-31T12:00:00.000001+00:00";
const updated="2026-10-29T12:00:00+00:00";
const snapshot=(unlisted,gaps)=>({
  weeklyV1:[["1",0,"A","B",null,null],["2",4,"C","D",null,null]],
  audit:{weeklyCount:2,verified:0,inventory:{unlisted,gaps,weeks:[0,4].map(week=>
    ({week,updated,games:1,missing:1,verified:0,unverified:0}))}},
  evaluation:{finals:0}
});
const prior=snapshot(["00","02","9"],[1,3]);
d=snapshot(["1","01","04"],[2,3]);
const initial=JSON.stringify([prior,d,notes]);
document.getElementById=()=>({addEventListener(){}});
const status={}, output={insertAdjacentHTML(where,html){this.innerHTML+=html}};
const compare=()=>compareSchedule(prior,updated,status,output);
compare();
assert.match(status.textContent,/0 changed events/);
assert.match(status.textContent,/Weekly file warnings · 5 changed · 1 unchanged/);
assert.match(output.innerHTML,/aria-label="Weekly file warnings"/);
assert.match(output.innerHTML,/Indexed · 0.json<br>Excluded · 00.json/);
assert.match(output.innerHTML,/Index gap<\/td><td>Excluded · 01.json, 1.json/);
assert.match(output.innerHTML,/Excluded · 02.json<\/td><td>Index gap/);
assert.match(output.innerHTML,/Index gap<\/td><td>Index gap/);
assert.match(output.innerHTML,/Indexed · 4.json<br>Excluded · 04.json/);
assert.match(output.innerHTML,/Excluded · 9.json<\/td><td>Outside indexed range/);
assert.doesNotMatch(output.innerHTML,/id="weekChanges"|id="changeWeek"/);
assert.equal(JSON.stringify([prior,d,notes]),initial);
delete prior.audit.inventory.unlisted;
delete prior.audit.inventory.gaps;
compare();
assert.match(status.textContent,/Weekly file warning comparison unavailable/);
assert.doesNotMatch(output.innerHTML,/Excluded ·/);
""")

    def test_week_file_warnings_validate_aliases_ranges_and_pending_rounds(self):
        self.run_script(r"""
league="nfl";
const inventory={pendingRounds:[19,21],gaps:[20],unlisted:["09","22"]};
const files=coverageFiles({weeks:new Map([[18,{}]]),built:0},inventory);
const warnings=index=>weeklyFileWarnings(files,index);
const before=warnings(inventory);
const after=weeklyFileWarnings(new Map([[18,{}],[20,{}],[22,{}]]),{gaps:[19,21],unlisted:[]});
const diff=compareFileWarnings(before,after);
assert.match(diff.html,/Awaiting playoff listings<\/td><td>Index gap/);
assert.match(diff.html,/Index gap<\/td><td>Indexed · 20.json/);
assert.match(diff.html,/Excluded · 22.json<\/td><td>Indexed · 22.json/);
assert.equal(files.size,3);
assert.equal(warnings({}),null);
assert.equal(warnings(undefined),null);
const clean=warnings({gaps:[20],unlisted:[]});
assert.match(compareFileWarnings(clean,clean).summary,/0 changed · 1 unchanged/);
const empty=weeklyFileWarnings(new Map([[18,{}]]),{gaps:[],unlisted:[]});
assert.equal(compareFileWarnings(empty,empty).html,"");
for(const unlisted of [["18"],["19"],["20"],["09","09"],["<img>"],["1.json"],["000"],[9],null,"2"])
  assert.throws(()=>warnings({...inventory,unlisted}));
for(const gaps of [[],[20,20],[19],[20,22],["20"],null])
  assert.throws(()=>warnings({...inventory,gaps}));
assert.throws(()=>warnings({unlisted:[]}));
assert.throws(()=>warnings({gaps:[20]}));
""")

    def test_week_file_warnings_reject_invalid_import_and_clear_stale_comparison(self):
        self.run_script(r"""
data.built="2026-10-31T12:00:00.000001+00:00";
const updated="2026-10-29T12:00:00+00:00";
const file={week:1,updated,games:1,missing:0,verified:1,unverified:0};
d={season:2026,weeklyV1:[["2026_01_A_B",1,"A","B","2026-10-28T12:00:00+00:00",[3,7]]],
   evaluation:{finals:1},audit:{weeklyCount:1,verified:1,inventory:{weeks:[file],unlisted:[],gaps:[]}}};
const status={}, output={insertAdjacentHTML(where,html){this.innerHTML+=html},
  replaceChildren(){this.innerHTML=""}};
document.getElementById=id=>id==="changeStatus"?status:id==="scheduleComparison"?output:{addEventListener(){}};
const initial=JSON.stringify([d,notes]);
async function upload(stem){
  const old=JSON.parse(JSON.stringify(d));
  old.audit.inventory.unlisted=[stem];
  const json=JSON.stringify({built:updated,leagues:{nfl:old}});
  const input={isConnected:true,files:[{size:json.length,text:async()=>"<script>const data="+json+";\n"}]};
  await compareReview(input);
  assert.equal(input.disabled,false);
  assert.equal(input.value,"");
  assert.equal(JSON.stringify([d,notes]),initial);
}
(async()=>{
  await upload("01");
  assert.match(status.textContent,/Verified weekly results · 1 earlier, 1 now/);
  assert.match(output.innerHTML,/<details open><summary>Weekly file warnings · 1 changed/);
  await upload("<img>");
  assert.match(status.textContent,/Cannot compare/);
  assert.equal(output.innerHTML,"");
})().catch(err=>{console.error(err);process.exitCode=1});
""")

    def test_ranking_schedule_checks_exact_teams_clocks_and_result_evidence(self):
        self.run_script(r"""
league="cfb"; page="Teams";
const when=s=>"2026-10-"+s+"+00:00";
const updated=data.built=when("24T12:00:00");
const end=when("31T12:00:00"), later=when("31T12:00:00.000001");
const first=when("25T12:00:00"), late=when("25T12:00:00.000001");
const previous=when("24T06:00:00"), early=when("24T06:00:00.000001");
const teams=["Alpha","<Other>","Alpha State","Beta"];
const rows=[["10",late],["01",previous],["1",first],["3",later],["4",null],
  ["5",early],["6",previous,"unverified"],["7",end],["8",previous,[0,0]],["9",null]];
const checks={}, starts=[], gaps=[], games=[], weeklyListings=[];
for(const [id,time,result] of rows){
  const pair=id==="9"?teams.slice(2):id==="8"?null:teams.slice(0,2);
  const reason=result==="unverified"?"Score conflict":!time?"Kickoff unknown":
    time<updated?"Post-kickoff file missing score":"Awaiting kickoff";
  const archive=time && time<updated?"Score recorded":"No score";
  if(!Array.isArray(result)) checks[id]={time,pair,reason,updated,archive,overdue:id==="01"};
  if(id==="01"||id==="6") gaps.push({id,week:0,time,pair,reason,archive,updated,
    away:"A",home:"B",final:id==="6"});
  if(time>updated && time<=end){
    const card={id,time,weeklyAt:updated,codes:["A","B"],away:"Alpha",home:"<Other>"};
    const hidden=id==="7", only=id==="10";
    if(only) weeklyListings.push({...card,scheduleOnly:true});
    else if(!hidden) games.push({...card,matched:true});
    starts.push({id,time,weeklyAt:updated,away:"A",home:"B",hidden,
      status:hidden?"Withheld":only?"Absent":"Shown",
      reason:hidden?"<Revised>":only?"Schedule only":"Teams and kickoff agree"});
  }
}
const file={week:0,updated,games:10,verified:1,unverified:1,missing:8,undated:2,overdue:1};
Object.assign(d,{games,weeklyListings,notebookChecks:checks,evaluation:{finals:2},
  weeklyV1:rows.map(([id,t,r])=>[id,0,"A","B",t,r??null]),
  teams:Object.fromEntries(teams.map(t=>[t,[]])),
  audit:{weeklyCount:10,verified:1,overdue:1,undated:2,inventory:{weeks:[file],gaps:[],unlisted:[]},
    gaps,starts,end,expected:3,matched:1,hidden:1,withheld:1,absent:1,onlyBoard:0}});
const original=JSON.stringify([d,notes]);
const view=()=>teamScheduleContent("Alpha");
const html=view();
assert.match(html,/Scheduled · 4/);
assert.match(html,/Kickoff pending · 1/);
assert.match(html,/Unresolved results · 3/);
assert.match(html,/Event 1<.*Within 24 hours at kickoff.*Event 10<.*Over 24 hours at kickoff/s);
assert.match(html,/Board and weekly/);
assert.match(html,/Schedule only/);
assert.match(html,/Withheld · &lt;Revised&gt;/);
assert.match(html,/Beyond seven days/);
assert.match(html,/&lt;Other&gt;/);
assert.doesNotMatch(html,/<Other>|<Revised>|Event [89]</);
assert.match(html,/Overdue/);
assert.match(html,/First six hours at build/);
assert.match(html,/Event 5<.*Six-hour check · 2026-10-24 12:00:00.000001 UTC/s);
assert.equal((html.split("Unresolved results · 3")[1].match(/data-weekly-check=/g)||[]).length,1);
assert.match(html,/Unverified final/);
assert.match(html,/Scores disagree/);
assert.equal((html.match(/data-team-result=/g)||[]).length,3);
assert.equal((html.match(/data-team-match=/g)||[]).length,2);
assert.match(html,/data-team-match="10"/);
assert.doesNotMatch(html,/data-team-match="7"/);
assert.equal((html.match(/data-file-age="0"/g)||[]).length,8);
assert.equal(JSON.stringify([d,notes]),original);
let opened;
showGapReview=(button,link,source)=>{opened=[link.gap.id,source]};
const click=()=>handlers.click({target:{closest:()=>({dataset:{teamResult:"01",scheduleTeam:"Alpha"}})}});
click();
assert.deepEqual(opened,["01","nearby"]);
opened=null;
gaps[0].home="X";
click();
assert.equal(opened,null);
assert.doesNotMatch(view(),/data-team-result="01"/);
gaps[0].home="B";
let closed=false;
document.getElementById=id=>id==="teamSchedule"?{close(){closed=true}}:null;
openMatchupCard=card=>{opened=card};
const match=()=>handlers.click({target:{closest:()=>({dataset:{teamMatch:"10",scheduleTeam:"Alpha"}})}});
weeklyListings[0].home="Beta";
match();
assert.equal(opened,null);
assert.ok(!closed);
weeklyListings[0].home="<Other>";
match();
assert.ok(closed);
assert.equal(opened,weeklyListings[0]);
starts[0].home="X";
assert.match(view(),/Board comparison unavailable/);
assert.doesNotMatch(view(),/Board and weekly/);
checks["10"].updated=previous;
assert.match(view(),/Weekly schedule unavailable/);
checks["10"].updated=updated;
d.weeklyV1.push(d.weeklyV1[0]);
assert.match(view(),/Weekly schedule unavailable/);
""")

    def test_ranking_schedule_board_only_and_later_cards_keep_separate_clocks(self):
        self.run_script(r"""
league="cfb"; page="Teams";
const updated=data.built="2026-10-24T12:00:00+00:00";
const first="2026-10-25T12:00:00+00:00";
const end="2026-10-31T12:00:00+00:00";
const later="2026-10-31T12:00:00.000001+00:00";
const pair=["Alpha","Beta"];
const card=(id,time,matched)=>({id,time,away:"Alpha",home:"Beta",codes:["A","B"],
  matched,weeklyAt:matched?updated:null});
const rows=[["1",first],["2",later],["3",later],["4",later]];
const games=[card("1",first,true),card("2",later,true),card("01",first,false),card("02",later,false)];
const starts=games.filter(g=>g.time===first).map(g=>({id:g.id,time:first,hidden:false,weeklyAt:g.weeklyAt,
  ...(g.matched?{status:"Shown",away:"A",home:"B",reason:"Teams and kickoff agree"}:
    {status:"Board only",away:g.away,home:g.home,codes:g.codes,reason:"No weekly listing"})}));
Object.assign(d,{generated:"2026-10-24T11:59:59.999999+00:00",games,weeklyListings:[],conflicts:1,
  teams:{Alpha:[],Beta:[],Other:[]},evaluation:{finals:0},weeklyV1:rows.map(([k,t])=>[k,0,"A","B",t,null]),
  notebookChecks:Object.fromEntries(rows.map(([id,time])=>[id,{time,updated,pair,overdue:false,reason:"Awaiting kickoff"}])),
  audit:{starts,end,expected:1,matched:1,hidden:0,absent:0,withheld:0,onlyBoard:1,weeklyCount:4,verified:0,
    inventory:{weeks:[{week:0,updated,games:4,missing:4,verified:0,unverified:0}]},
    excludedBoard:[{id:"3",away:"A",home:"B",time:first,reason:"<Revised>"}],
    idOverlaps:[{weekly:["1"],board:["01"]}]}});
const original=JSON.stringify(d);
const view=()=>teamScheduleContent("Alpha");
const html=view();
assert.match(html,/Scheduled · 4/);
assert.match(html,/Board only · 2/);
assert.match(html,/Same team codes and kickoff under different event IDs/);
assert.match(html,/Event 1<.*Weekly file · Within 24 hours at kickoff.*Board · .*Over 24 hours at kickoff/s);
assert.match(html,/Beyond seven days · Matched/);
assert.match(html,/Withheld · &lt;Revised&gt;/);
assert.match(html,/No upcoming entry/);
assert.doesNotMatch(html,/<Revised>|data-team-match="[34]"/);
for(const id of ["1","2","01","02"]) assert.ok(html.includes('data-team-match="'+id+'"'));
const only=html.split("Board only · 2")[1];
assert.doesNotMatch(only,/data-file-age|data-team-result|Weekly update|data-weekly-check/);
assert.equal((html.match(/data-file-age/g)||[]).length,4);
assert.equal(JSON.stringify(d),original);
let opened;
document.getElementById=()=>({close(){}});
openMatchupCard=g=>{opened=g};
const click=teamMatch=>handlers.click({target:{closest:()=>({dataset:{teamMatch,scheduleTeam:"Alpha"}})}});
click("02");
assert.equal(opened,games[3]);
opened=null;
games[3].weeklyAt=updated;
click("02");
assert.equal(opened,null);
games[3].weeklyAt=null;
games[1].home="Other";
click("2");
assert.equal(opened,null);
assert.doesNotMatch(view(),/data-team-match="2"/);
games[1].home="Beta";
games[1].time=end;
assert.doesNotMatch(view(),/data-team-match="2"/);
games[1].time=later;
d.audit.excludedBoard.push({...d.audit.excludedBoard[0]});
assert.match(view(),/Beyond seven days · Board comparison unavailable/);
assert.match(view(),/data-team-match="1"/);
assert.doesNotMatch(view(),/data-team-match="2"/);
""")

    def test_ranking_schedule_nfl_later_board_match_and_independent_ages(self):
        self.run_script(r"""
league="nfl";
const updated=data.built="2026-10-24T12:00:00+00:00";
const first="2026-10-25T12:00:00+00:00";
const end="2026-10-31T12:00:00+00:00";
const later="2026-10-31T12:00:00.000001+00:00";
const older="2026-10-24T11:59:59.999999+00:00";
const games=[first,later].map((time,i)=>({time,id:"2026_0"+i+"_A_B",
  away:"Alpha",home:"Beta",codes:["A","B"],weeklyAt:older,matched:true}));
Object.assign(d,{generated:updated,games,weeklyListings:[],conflicts:0,teams:{Alpha:[],Beta:[]},
  evaluation:{finals:0},weeklyV1:games.map((g,i)=>[g.id,i,"A","B",g.time,null]),
  notebookChecks:Object.fromEntries(games.map(g=>[g.id,{time:g.time,updated:older,
    pair:["Alpha","Beta"],reason:"Awaiting kickoff",overdue:false}])),
  audit:{excludedBoard:[],end,expected:1,matched:1,absent:0,hidden:0,withheld:0,onlyBoard:0,
    starts:[{id:games[0].id,time:first,away:"A",home:"B",weeklyAt:older,
      hidden:false,status:"Shown",reason:"Teams and kickoff agree"}],
    weeklyCount:2,verified:0,inventory:{weeks:[0,1].map(week=>({week,updated:older,
      games:1,missing:1,verified:0,unverified:0}))}}});
const view=()=>teamScheduleContent("Beta");
Date.now=()=>Date.parse(first);
assert.match(view(),/Weekly file · .*Over 24 hours at kickoff.*Board · Within 24 hours at kickoff/s);
assert.match(view(),/data-team-match="2026_01_A_B"/);
const label={dataset:{gapAge:updated},classList:{toggle(_,old){label.old=old}}};
const tick=now=>updateGapLabels({querySelectorAll:()=>[label]},gapFileAgeAt(preciseInstant(now)));
tick(first);
assert.equal(label.old,false);
tick("2026-10-25T12:00:00.000001+00:00");
assert.equal(label.old,true);
tick(updated);
assert.equal(label.old,false);
d.generated=later;
assert.match(view(),/Board age unavailable/);
assert.doesNotMatch(view(),/Board · Within/);
d.generated=updated;
games[1].codes.reverse();
assert.doesNotMatch(view(),/data-team-match="2026_01_A_B"/);
assert.match(view(),/data-team-match="2026_00_A_B"/);
games[1].matched=false;
games[1].weeklyAt=null;
assert.doesNotMatch(view(),/Board only · 1|data-team-match=/);
""")

    def test_ranking_schedule_nfl_week_zero_and_incomplete_coverage(self):
        self.run_script(r"""
league="nfl"; page="Teams";
const updated=data.built="2026-10-31T12:00:00+00:00";
const id="2026_00_A_B";
Object.assign(d,{teams:{Alpha:[],Beta:[],Other:[]},weeklyV1:[[id,0,"A","B",updated,null]],
  notebookChecks:{[id]:{pair:["Alpha","Beta"],time:updated,updated,overdue:false,
    archive:"No score",reason:"Awaiting kickoff"}},evaluation:{finals:0},
  audit:{weeklyCount:1,verified:0,gaps:[],inventory:{gaps:[1],unlisted:[],
    weeks:[{week:0,games:1,missing:1,verified:0,unverified:0,updated}]}}});
assert.match(teamScheduleContent("Beta"),/First six hours at build/);
assert.match(teamScheduleContent("Beta"),/Six-hour check · 2026-10-31 18:00:00 UTC/);
assert.match(teamScheduleContent("Beta"),/Week 0/);
assert.match(teamScheduleContent("Other"),/No matching weekly listings/);
assert.match(teamScheduleContent("Other"),/weekly file gaps/i);
assert.doesNotMatch(teamScheduleContent("Beta"),/data-team-result=/);
d.notebookChecks[id].pair=null;
assert.doesNotMatch(teamScheduleContent("Alpha"),/Event 2026/);
""")

    def test_nearby_starts_use_elapsed_time_and_keep_simultaneous_games(self):
        self.run_script(r"""
const earlier="2026-10-31T16:00:00+00:00", selectedAt="2026-11-01T17:00:00+00:00";
const later="2026-11-01T17:00:00.000001+00:00";
const empty={before:[],after:[],overlap:0,undated:0};
d.adjacent={byGame:{ONE:{Alpha:{...empty,before:[["A","Beta"],["B","<Other>"]],
  after:[["C","Beta"]]},Beta:empty}}};
d.audit={inventory:{weeks:[{week:0,updated:built}],gaps:[],unlisted:[]}};
d.weeklyV1=[["ONE",0,"A","B",selectedAt,null],["A",0,"A","B",earlier,null],
  ["B",0,"A","O",earlier,null],["C",0,"B","A",later,null]];
const view=()=>adjacentStarts("ONE","Alpha","Beta");
const html=view();
assert.equal((html.match(/25 hr before/g)||[]).length,2);
assert.match(html,/Less than 1 min after/);
assert.match(html,/Multiple listings/);
assert.match(html,/&lt;Other&gt;/);
assert.doesNotMatch(html,/data-nearby-event|<Other>/);
assert.equal(kickoffSpacing(90*60000000),"1 hr 30 min");
assert.equal(kickoffSpacing(60*60000000-1),"59 min");
assert.equal(kickoffSpacing(60000000),"1 min");
assert.equal(adjacentStarts("OTHER","Alpha","Beta").includes("25 hr"),false);
""")

    def test_nearby_result_review_requires_exact_evidence_and_leaves_drafts_alone(self):
        self.run_script(r"""
data.built="2026-10-31T12:00:00+00:00";
const start="2026-10-31T06:00:00+00:00", target="2026-11-02T10:00:00+00:00";
const updated="2026-10-31T07:00:00+00:00";
const empty={before:[],after:[],overlap:0,undated:0};
const team={...empty,before:[["001","Rivals"],["1","Other"]]};
const check={time:start,updated,pair:["Rivals","Alpha"],reason:"Post-kickoff file missing score",
  overdue:true,archive:"Score recorded"};
const gap={...check,id:"001",week:0,away:"R",home:"A",final:false};
delete gap.overdue;
d.adjacent={byGame:{ONE:{Alpha:team,Beta:empty}}};
d.notebookChecks={"001":check};
d.weeklyV1=[["001",0,"R","A",start,null],["1",0,"A","O",start,[0,0]],["ONE",1,"A","B",target,null]];
d.audit={gaps:[gap],inventory:{weeks:[{week:0,updated},{week:1,updated}],gaps:[],unlisted:[]}};
const view=()=>adjacentStarts("ONE","Alpha","Beta");
const original=JSON.stringify(d);
const html=view();
assert.equal((html.match(/data-nearby-event/g)||[]).length,1);
assert.match(html,/data-nearby-event="001"/);
assert.match(html,/Overdue/);
assert.match(html,/Verified final/);
assert.match(html,/Archive · Score recorded/);
const button={dataset:{nearbyEvent:"001",nearbyTeam:"Alpha",nearbyMatch:"ONE"}};
let dialog;
document.createElement=()=>({setAttribute(){}});
document.body={append(el){dialog=el}};
showReview=(el,trigger)=>{assert.equal(el,dialog);assert.equal(trigger,button)};
const click=()=>handlers.click({target:{closest(){return button}}});
dirty=true;
click();
assert.match(dialog.innerHTML,/Weekly evidence/);
assert.match(dialog.innerHTML,/archive alone cannot verify/);
assert.doesNotMatch(dialog.innerHTML,/saved estimate|frozen sample/);
assert.ok(dirty);
assert.equal(JSON.stringify(d),original);
dialog=null;
for (const [object,key,value] of [[gap,"away","A"],[gap,"week",1],[gap,"archive","No entry"],
    [gap,"time","2026-10-31T06:00:00.000001+00:00"],[check,"pair",["Alpha","Rivals"]],
    [team,"before",[["001","Other"]]],[check,"updated",data.built],[check,"overdue",false]]){
  const before=object[key]; object[key]=value;
  assert.doesNotMatch(view(),/data-nearby-event/);
  click();
  assert.equal(dialog,null);
  object[key]=before;
}
for (const invalid of [undefined,[0],[0,151],[0,0.1],"verified"]){
  d.weeklyV1[1][5]=invalid;
  assert.doesNotMatch(view(),/Verified final/);
}
d.weeklyV1[1][5]=[0,0];
d.weeklyV1.push(d.weeklyV1[0]);
assert.doesNotMatch(view(),/data-nearby-event/);
d.weeklyV1.pop();
d.audit.gaps.push(gap);
assert.doesNotMatch(view(),/data-nearby-event/);
d.audit.gaps=[];
data.built="2026-10-31T11:59:59.999999+00:00";
check.overdue=false;
assert.match(view(),/First six hours/);
click();
assert.match(dialog.innerHTML,/Six-hour check/);
assert.match(dialog.innerHTML,/archive alone cannot verify/);
assert.match(dialog.innerHTML,/data-weekly-check="2026-10-31T12:00:00.000000000Z"/);
assert.match(dialog.innerHTML,/Weekly file within 24 hours at check/);
d.audit.gaps=[gap];
d.weeklyV1[0][5]="unverified";
gap.final=true;
gap.reason=check.reason="Score conflict";
assert.match(view(),/Unverified final/);
click();
assert.match(dialog.innerHTML,/recorded scores disagree/);
""")

    def test_note_only_autosave_preserves_schedule_until_explicit_move(self):
        self.run_script(r"""
selected=game.id;
const prefix="nfl/2026/", id=key(game);
const old={...identity(game),start:"2026-11-01T12:00:00.000001Z",note:"Initial",chance:"",edited:built};
notes[id]={...old};
const check={pair:["Alpha","Beta"],time:game.time,updated:built,reason:"Awaiting kickoff",overdue:false};
Object.assign(d,{games:[game],outcomes:{},notebookChecks:{ONE:check},
  weeklyV1:[["ONE",1,"A","B",game.time,null]],audit:{gaps:[],inventory:{}}});
reminderFiles=()=>new Map([[1,{updatedText:built}]]);
const fields={note:{value:"Edited",removeAttribute(){}},chance:{value:"",validity:{badInput:false},
  reportValidity(){return !this.validity.badInput},removeAttribute(){}},moveNote:{checked:false},
  originalEstimate:{remove(){delete fields.originalEstimate; delete fields.moveNote}},
  save:{setAttribute(){}},message:{},sessionWarning:{}};
document.getElementById=k=>fields[k];
document.querySelector=()=>null;
const planned=()=>notebookRefreshPlans(prefix).has(game.id);
assert.equal(planned(),false);
handlers.input({target:{id:"note"}});
assert.ok(dirty && canMove());
assert.equal(notes[id].note,"Edited");
assert.equal(notes[id].start,old.start);
assert.equal(notes[id].forecastAt,undefined);
assert.ok(fields.originalEstimate);
assert.equal(planned(),false);
fields.moveNote.checked=true;
handlers.input({target:{id:"moveNote"}});
assert.ok(dirty && canMove());
assert.equal(notes[id].start,game.time);
assert.equal(notes[id].chance,"");
assert.equal(planned(),true);
assert.equal(fields.originalEstimate,undefined);
assert.equal(grade(notes[id],null).label,"Note only");
""")

    def test_note_only_legacy_and_reversed_teams_do_not_follow_edits(self):
        self.run_script(r"""
selected=game.id;
d.games=[game];
const fields={note:{value:"Text",removeAttribute(){}},chance:{value:"",validity:{badInput:false},
  reportValidity(){return !this.validity.badInput},removeAttribute(){}},
  save:{setAttribute(){}},message:{},sessionWarning:{}};
document.getElementById=k=>fields[k];
document.querySelector=()=>null;
for (const prior of [{},{away:"Beta",home:"Alpha",start:game.time}]){
  notes[key(game)]={...prior,chance:"",edited:built,note:"Before"};
  assert.ok(save());
  const current=notes[key(game)];
  assert.equal(current.start,prior.start);
  assert.equal(current.away,prior.away);
  assert.equal(current.home,prior.home);
}
fields.chance.validity.badInput=true;
assert.equal(save(),false);
assert.equal(notes[key(game)].away,"Beta");
Object.assign(fields.chance,{value:"0",valueAsNumber:0,validity:{badInput:false}});
assert.ok(save());
assert.equal(notes[key(game)].away,"Alpha");
assert.equal(notes[key(game)].chance,"0");
assert.ok(preciseInstant(notes[key(game)].forecastAt));
""")

    def test_note_only_schedule_warning_is_escaped_and_estimates_cannot_be_moved(self):
        self.run_script(r"""
const note={...identity(game),chance:"",away:"<Visitors>"};
const warning=entryScheduleWarning(note,game);
assert.match(warning,/&lt;Visitors&gt; vs Beta/);
assert.doesNotMatch(warning,/<Visitors>/);
assert.match(warning,/id="moveNote"/);
assert.doesNotMatch(entryScheduleWarning({...note,chance:"0"},game),/id="moveNote"/);
assert.match(entryScheduleWarning({chance:""},game),/unconfirmed/);
assert.equal(entryScheduleWarning({...identity(game),start:"2026-11-01T07:00:00-05:00",chance:""},game),"");
assert.equal(entryScheduleWarning(undefined,game),"");
""")

    def test_note_only_schedule_comparison_never_exposes_a_grade_or_estimate(self):
        self.run_script(r"""
const old={...identity(game),chance:"",note:"private",forecastAt:built};
notes[key(game)]=old;
const earlier="2026-11-01T11:59:59.999999Z";
d.outcomes={};
d.notebookChecks={ONE:{time:earlier,pair:["Beta","Alpha"]}};
const check=()=>notebookVerdict(game.id,old);
assert.equal(check().label,"Note only");
assert.equal(check().revision.source,"Weekly matchup");
assert.equal(check().score,undefined);
let dialog;
document.createElement=()=>({setAttribute(){}});
document.body={append(){}};
showReview=value=>{dialog=value.innerHTML};
const button={dataset:{bookSchedule:game.id}};
reviewBookSchedule(button);
assert.match(dialog,/Earlier start/);
assert.match(dialog,/Team order reversed/);
assert.doesNotMatch(dialog,/private|Estimate saved|Saved before|Saved after|Saved at|%/);
d.outcomes.ONE=[game.time,"Beta","Alpha",31,28];
assert.equal(check().revision.source,"Result matchup");
reviewBookSchedule(button);
assert.doesNotMatch(dialog,/31–28|Estimate saved|Brier/);
d.outcomes.ONE=[game.time,"Alpha","Beta",31,28];
dialog=null;
reviewBookSchedule(button);
assert.equal(dialog,null);
delete d.outcomes.ONE;
assert.equal(notebookVerdict(game.id,{chance:""}).revision,undefined);
d.notebookChecks.ONE={time:game.time,pair:["Alpha","Beta"]};
assert.deepEqual(check(),{label:"Note only"});
""")

    def test_note_only_move_option_never_transfers_an_existing_zero_estimate(self):
        self.run_script(r"""
selected=game.id;
d.games=[game];
const old={...identity(game),start:"2026-11-01T13:00:00Z",note:"original",chance:"0",forecastAt:built};
notes[key(game)]={...old};
const fields={note:{value:"Edited",removeAttribute(){}},moveNote:{checked:true},
  originalEstimate:{remove(){delete fields.originalEstimate}},
  chance:{value:"",validity:{badInput:false},reportValidity(){return true},removeAttribute(){}},
  save:{setAttribute(){}},message:{},sessionWarning:{}};
document.getElementById=k=>fields[k];
document.querySelector=()=>null;
assert.ok(save());
const record=notes[key(game)];
assert.equal(record.start,old.start);
assert.equal(record.forecastAt,old.forecastAt);
assert.equal(record.chance,"0");
assert.equal(record.note,"Edited");
assert.ok(fields.originalEstimate);
Object.assign(fields.chance,{value:"0",valueAsNumber:0});
assert.ok(save());
assert.equal(notes[key(game)].start,game.time);
assert.notEqual(notes[key(game)].forecastAt,built);
assert.equal(notes[key(game)].chance,"0");
assert.equal(fields.originalEstimate,undefined);
""")

    def test_notebook_board_warnings_use_exact_saved_ids_without_changing_scores(self):
        self.run_script(r"""
board = () => "";
league = "cfb";
const saved = {away:"Alpha",home:"Beta",note:"personal",chance:"80",forecastAt:built,start:game.time};
const note = {...saved,chance:""};
notes = {"cfb/2026/02":saved, "cfb/2026/2":note, "cfb/2026/20":note,
         "nfl/2026/3":note, "cfb/2025/4":note};
const row = {id:"02",away:"<A>",home:"B",time:game.time};
d.games = [];
d.outcomes = {"02":[game.time,"Alpha","Beta",3,7]};
d.audit = {sameMinuteChanges:{
  previous:[row,row,{...row,id:"3"},{...row,id:null}],
  current:[{...row,id:"2",time:null},{...row,id:"4"}]},
  missingPreviousStarts:[{id:"02",times:[built,game.time]}],
  untimedPreviousStarts:[{id:"2",times:[built],board:true,week:null}]};
const before = JSON.stringify([notes,d]);
const entries = bookBoardWarnings("cfb/2026/");
assert.deepEqual([...entries.keys()].sort(),["02","2"]);
const html = notebook();
assert.match(html,/3 saved · 1 graded/);
assert.match(html,/Mean Brier score 0.0400/);
assert.match(html,/Any board warning \(2\)/);
assert.match(html,/data-board-flags="missing conflict"[^>]*data-event-id="02"/);
assert.match(html,/data-board-flags="untimed conflict"[^>]*data-event-id="2"/);
assert.match(html,/Kickoff no longer listed \(1\)/);
assert.match(html,/Timestamp conflict \(2\)/);
assert.match(html,/Missing from both schedules \(1\)/);
assert.match(html,/Previous · &lt;A&gt; vs B/);
assert.equal(html.match(/Previous · &lt;A&gt; vs B/g).length,2);
assert.match(html,/Current · &lt;A&gt; vs B · Kickoff unavailable/);
assert.match(html,/Earlier kickoffs · 2026-10-31 12:00:00.000001 UTC/);
assert.doesNotMatch(html,/<A>/);
assert.equal(JSON.stringify([notes,d]),before);
football=false;
assert.doesNotMatch(notebook(),/bookBoardFilter|Earlier kickoffs/);
football=true;
delete d.audit;
assert.doesNotMatch(notebook(),/bookBoardFilter/);
""")

    def test_notebook_board_warning_filter_combines_with_result_search_and_recheck(self):
        self.run_script(r"""
const fields = {bookQuery:{value:""},bookFilter:{value:""},bookRefresh:{value:""},
  bookBoardFilter:{value:"any"},bookCount:{},clearBookResult:{},clearBookSearch:{}};
document.getElementById=id=>fields[id];
const make=(id,flags,verdict,refresh)=>({
  querySelector:q=>q==="details"?{dataset:{eventId:id,teams:"Alpha",verdict,boardFlags:flags}}:
    {dataset:{refresh}},contains:()=>false
});
const rows=[make("02","missing conflict","Note only","due"),
            make("2","conflict","Graded",""),make("20",undefined,"Note only","due")];
document.querySelectorAll=()=>rows;
const shown=()=>{handlers.change({target:{id:"bookBoardFilter"}});return rows.map(r=>!r.hidden)};
assert.deepEqual(shown(),[true,true,false]);
fields.bookBoardFilter.value="missing";
assert.deepEqual(shown(),[true,false,false]);
fields.bookQuery.value="Event 2";
assert.deepEqual(shown(),[false,false,false]);
assert.match(fields.bookCount.textContent,/hidden by the selected filters/);
fields.bookBoardFilter.value="conflict";
assert.deepEqual(shown(),[false,true,false]);
fields.bookQuery.value="";
fields.bookFilter.value="Note only";
assert.deepEqual(shown(),[true,false,false]);
fields.bookRefresh.value="old";
assert.deepEqual(shown(),[false,false,false]);
fields.bookRefresh.value="due";
assert.deepEqual(shown(),[true,false,false]);
delete fields.bookBoardFilter;
assert.deepEqual(shown(),[true,false,true]);
""")

    def test_schedule_checkpoint_timestamp_warnings_use_file_weeks(self):
        self.run_script(r"""
assert.equal(weeklyRevisionPanel(undefined),"");
const info={previous:"abcdef1234",added:1,newer:4,same:3,conflicts:[]};
const plain=weeklyRevisionPanel(info);
assert.match(plain,/abcdef1234.*Newly indexed weeks · 1.*Newer file times · 4.*Same file times · 3/s);
assert.doesNotMatch(plain,/details open|class="warning"/);
const changed={...info,conflicts:[0,19]};
const before=JSON.stringify(changed);
assert.match(weeklyRevisionPanel(changed),/details open.*class="warning".*weeks 0, 19\./s);
assert.equal(JSON.stringify(changed),before);
assert.doesNotMatch(weeklyRevisionPanel({...info,previous:"<bad>",conflicts:["<bad>"]}),/<bad>/);
""")

    def test_score_rechecks_open_current_week_and_restore_focus(self):
        self.run_script(r"""
const info={previous:"abcdef1234",added:0,newer:1,same:0,conflicts:[],
  scoreRechecks:[{week:0,crossed:1,repeated:0,arrived:0}]};
const base={week:0,updated:"2026-10-31T12:00:00.000001+00:00",final:false,away:"A",home:"B",
  time:"2026-10-31T06:00:00.000001+00:00",archive:"No score",reason:"Missing"};
const gaps=[{...base,id:"one"},{...base,id:"other"},{...base,id:"early",time:"2026-10-31T06:00:00.000002+00:00"},
  {...base,id:"later",week:1},{...base,id:"candidate",final:true}];
d.audit={gaps,overdue:4,scheduleComparison:info};
const before=JSON.stringify(d);
const html=weeklyRevisionPanel(info,gaps);
assert.match(html,/details open.*Weekly score rechecks.*data-score-recheck="0".*Review all 2/s);
const arrived=weeklyRevisionPanel({...info,scoreRechecks:[{week:0,crossed:0,repeated:0,arrived:1}]},gaps);
assert.doesNotMatch(arrived,/details open|data-score-recheck/);
assert.doesNotMatch(weeklyRevisionPanel({...info,scoreRechecks:[{week:"<bad>",crossed:"<bad>"}]},[]),/<bad>/);
const button={dataset:{scoreRecheck:"0"}};
const fields={gapRows:{querySelectorAll:()=>[]},resultGaps:{open:false},returnScoreRecheck:{},weeklyRevision:{},
  "score-recheck-0":button,gapAge:{value:"old",options:[]},gapPage:{value:"",selectedIndex:0},gapPages:{},
  gapLookup:{},gapActive:{},gapCount:{},gapRange:{},revealGap:{}};
for(const id of ["gapEvidence","gapWeek","gapTeam","gapReason","gapArchive","gapTiming","gapKeys"])
  fields[id]={value:"prior"};
for(const field of Object.values(fields)) field.focus=()=>document.activeElement=field;
document.getElementById=id=>fields[id];
const click=b=>handlers.click({target:{closest:()=>b}});
click(button);
assert.ok(fields.resultGaps.open);
assert.equal(fields.gapWeek.value,"0");
assert.equal(fields.gapTiming.value,"6+ hours after kickoff");
assert.deepEqual(displayedGaps.get(fields.gapRows).map(r=>r.id),["one","other"]);
assert.equal(document.activeElement,fields.gapTiming);
assert.equal(fields.returnScoreRecheck.hidden,false);
click({id:"returnScoreRecheck",dataset:{}});
assert.ok(fields.weeklyRevision.open);
assert.equal(document.activeElement,button);
fields.gapTiming.value="";
filterGaps();
assert.equal(fields.returnScoreRecheck.hidden,true);
assert.equal(JSON.stringify(d),before);
""")

    def test_verified_arrivals_match_exact_weekly_finals_and_file_clocks(self):
        self.run_rating_starts(r"""
const counts={week:7,verified:2,conflict:0,unconfirmed:0,additional:0};
const info=d.audit.scheduleComparison={previous:"abcdef1234",added:0,newer:1,same:1,conflicts:[],
  scoreArrivals:[counts],scoreArrivalTiming:[
    {week:7,verified:1,timing:"six_hours_or_later"},{week:7,verified:1,timing:"current_not_newer"}]};
const panel=()=>weeklyRevisionPanel(info,gaps);
assert.doesNotMatch(panel(),/Verified additions/);
const additions=info.verifiedArrivals=[
  {id:"3",previous_week:7,previous_updated:updated},
  {id:"2",previous_week:0,previous_updated:when("11:00:00.000001")}];
const before=JSON.stringify([d,notes]);
const html=panel();
assert.match(html,/Verified additions · 2.*Event 2<.*0–7.*Week 0.*11:00:00.000001 UTC.*Week 7.*Event 3<.*7–7.*Current file time did not advance/s);
assert.doesNotMatch(html,/Event 1<|<Beta>|unavailable/);
assert.equal(JSON.stringify([d,notes]),before);
for(const bad of [[],[additions[0]], [additions[0],additions[0]],
  ...[{id:"6"},{id:"missing"},{previous_updated:when("11:00:00")},{previous_week:false},
    {previous_updated:"invalid"},{previous_updated:when("12:00:00.000002")}].map(v=>[additions[0],{...additions[1],...v}])]){
  info.verifiedArrivals=bad;
  assert.match(panel(),/Verified additions unavailable/);
  assert.doesNotMatch(panel(),/Event [23]</);
}
info.verifiedArrivals=additions;
counts.verified=1;
assert.match(panel(),/Verified additions unavailable/);
counts.verified=2;
d.weeklyV1[1][5]=[7,0];
assert.match(panel(),/Verified additions unavailable/);
""")

    def test_verified_arrivals_without_notebook_mapping_stay_in_weekly_order(self):
        self.run_rating_starts(r"""
delete d.outcomes["2"];
d.notebookChecks["2"]={pair:null,time:boundary,updated,archive:"Score recorded",overdue:false};
d.weeklyV1[1][2]="<Away>";
const info=d.audit.scheduleComparison={
  scoreArrivals:[{week:7,verified:1}],
  scoreArrivalTiming:[{week:7,verified:1,timing:"at_kickoff"}],
  verifiedArrivals:[{id:"2",previous_week:7,previous_updated:boundary}]};
const viewAdded=()=>verifiedArrivalTable(info);
assert.match(viewAdded(),/scope="row">&lt;Away&gt; vs B.*Event 2<.*0–7.*At kickoff/s);
assert.doesNotMatch(viewAdded(),/<Away>|Alpha|Beta/);
d.notebookChecks["2"].archive="No score";
assert.match(viewAdded(),/Verified additions unavailable/);
""")

    def test_score_arrival_timing_explains_six_hour_subset_without_extra_grades(self):
        self.run_script(r"""
const summary={previous:"abcd123456",added:0,newer:1,same:0,conflicts:[],
  scoreArrivals:[{week:0,verified:4,unconfirmed:1,conflict:1,additional:0}]};
assert.doesNotMatch(weeklyRevisionPanel(summary),/File timing for added weekly scores/);
const timing=[
  {week:0,timing:"before_kickoff",verified:3,unconfirmed:0,conflict:0},
  {week:0,timing:"six_hours_or_later",verified:1,unconfirmed:1,conflict:0},
  {week:0,timing:"current_not_newer",verified:0,unconfirmed:0,conflict:1}];
const original=JSON.stringify(timing);
const html=weeklyRevisionPanel({...summary,scoreArrivalTiming:timing});
assert.match(html,/File timing for added weekly scores.*aria-label="Added weekly scores by file timing"/s);
assert.match(html,/Before kickoff.*>3<.*6\+ hours after kickoff.*>1<.*Current file time did not advance/s);
assert.match(html,/same additions/);
assert.doesNotMatch(html,/data-score-arrival/);
assert.equal(JSON.stringify(timing),original);
assert.doesNotMatch(scoreArrivalTimingTable([{week:"<bad>",timing:"<bad>",verified:"<bad>"}]),/<bad>/);
""")

    def test_score_arrivals_filter_current_week_and_restore_focus_without_overdue(self):
        self.run_script(r"""
const counts={week:0,verified:1,unconfirmed:1,conflict:1,additional:1};
const info={previous:"abcdef1234",added:0,newer:1,same:0,conflicts:[],scoreArrivals:[counts]};
const base={week:0,updated:"2026-10-31T11:00:00Z",final:true,away:"A",home:"B",
  time:"2026-10-30T06:00:00Z",archive:"No score",reason:"Missing"};
const gaps=[{...base,id:"new"},{...base,id:"existing",archive:"Invalid score"},
  {...base,id:"other",week:1},{...base,id:"disagree",archive:"Score recorded",reason:"Score conflict"}];
d.audit={gaps,overdue:0,scheduleComparison:info};
const before=JSON.stringify(d);
const html=weeklyRevisionPanel(info,gaps);
assert.match(html,/details open.*Added weekly scores.*data-arrival-source="archive".*Review all 2/s);
assert.match(html,/data-arrival-source="conflict".*Review all 1/s);
assert.doesNotMatch(weeklyRevisionPanel({...info,scoreArrivals:[{...counts,unconfirmed:0,conflict:0}]},gaps),
  /details open|data-score-arrival/);
assert.doesNotMatch(scoreArrivalTable([{...counts,week:"<bad>",verified:"<bad>"}],gaps),/<bad>/);
const fields={gapRows:{querySelectorAll:()=>[]},resultGaps:{open:false},returnScoreArrival:{},weeklyRevision:{},
  gapAge:{value:"old",options:[]},gapPage:{value:"",selectedIndex:0},gapPages:{},
  gapLookup:{},gapActive:{},gapCount:{},gapRange:{},revealGap:{}};
for(const id of ["gapEvidence","gapWeek","gapTeam","gapReason","gapArchive","gapKeys"])
  fields[id]={value:"prior"};
for(const field of Object.values(fields)) field.focus=()=>document.activeElement=field;
document.getElementById=id=>fields[id];
const click=b=>handlers.click({target:{closest:()=>b}});
for(const [kind,ids] of [["archive",["new","existing"]],["conflict",["disagree"]]]){
  const button={dataset:{scoreArrival:"0",arrivalSource:kind},focus:()=>document.activeElement=button};
  fields["arrival-0-"+kind]=button;
  click(button);
  assert.ok(fields.resultGaps.open);
  assert.equal(fields.gapWeek.value,"0");
  assert.equal(fields.gapEvidence.value,kind);
  assert.deepEqual(displayedGaps.get(fields.gapRows).map(r=>r.id),ids);
  assert.equal(document.activeElement,fields.gapEvidence);
  assert.equal(fields.returnScoreArrival.hidden,false);
  click({id:"returnScoreArrival",dataset:{}});
  assert.ok(fields.weeklyRevision.open);
  assert.equal(document.activeElement,button);
  fields.gapWeek.value="1";
  filterGaps();
  assert.equal(fields.returnScoreArrival.hidden,true);
}
assert.equal(JSON.stringify(d),before);
""")

    def test_weekly_additions_open_only_new_gaps_with_timing_and_return_focus(self):
        self.run_script(r"""
const counts = {week:0,verified:1,unconfirmed:2,conflict:1,additional:0};
const info = {previous:"abcdef1234",added:0,newer:1,same:0,conflicts:[],scoreArrivals:[counts],
  scoreArrivalTiming:[
    {week:0,timing:"before_kickoff",verified:1,unconfirmed:1,conflict:0},
    {week:0,timing:"six_hours_or_later",verified:0,unconfirmed:1,conflict:1},
  ]};
const base = {week:0,updated:"2026-10-31T11:00:00Z",time:"2026-10-30T06:00:00Z",
  final:true,away:"A",home:"B",archive:"No score",reason:"Archive score missing"};
const conflict = {...base,archive:"Score recorded",reason:"Score conflict"};
const gaps = [...Array.from({length:55},(_,i)=>({...base,id:"old"+i})), {...conflict,id:"prior"},
  {...base,id:"new"}, {...base,id:"second"}, {...conflict,id:"disagree"}];
const links = {new:"before_kickoff",second:"six_hours_or_later",disagree:"six_hours_or_later"};
d.audit = {gaps,overdue:0,scheduleComparison:info,weeklyArrivalGaps:links};
const before = JSON.stringify(d);
const html = weeklyRevisionPanel(info,gaps);
assert.match(html,/data-arrival-source="archive".*Review added 2/);
assert.match(html,/data-arrival-source="conflict".*Review added 1/);
assert.doesNotMatch(html,/Review all 57|Review all 2/);
assert.match(weeklyAdditionFilter(d.audit),/Added weekly scores.*3.*Before kickoff.*1.*6\+ hours.*2/s);
const fields={gapRows:{querySelectorAll:()=>[]},resultGaps:{open:false},returnScoreArrival:{},weeklyRevision:{},
  gapAge:{value:"old",options:[]},gapPage:{value:"50",selectedIndex:1,set innerHTML(html){this.value="";this.selectedIndex=0;}},gapPages:{},
  gapLookup:{},gapActive:{},gapCount:{},gapRange:{},revealGap:{}};
for(const id of ["gapEvidence","gapWeek","gapTeam","gapReason","gapArchive","gapKeys","gapAdded"])
  fields[id]={value:"prior"};
for(const field of Object.values(fields)) field.focus=()=>document.activeElement=field;
document.getElementById=id=>fields[id];
const click=b=>handlers.click({target:{closest:()=>b}});
const shown=()=>displayedGaps.get(fields.gapRows).map(r=>r.id);
for (const [kind,ids] of [["archive",["new","second"]],["conflict",["disagree"]]]) {
  const button={dataset:{scoreArrival:"0",arrivalSource:kind,addedOnly:""},focus:()=>document.activeElement=button};
  fields["arrival-0-"+kind]=button;
  click(button);
  assert.deepEqual(shown(),ids);
  assert.equal(fields.gapAdded.value,"added");
  assert.equal(document.activeElement,fields.gapAdded);
  assert.match(fields.gapRows.innerHTML,/Added weekly score/);
  fields.gapAdded.value="six_hours_or_later";
  handlers.change({target:{id:"gapAdded"}});
  assert.deepEqual(shown(),ids.slice(-1));
  click({id:"returnScoreArrival",dataset:{}});
  assert.equal(document.activeElement,button);
  fields.gapAdded.value="";
  filterGaps();
  assert.equal(shown().length,kind==="archive"?57:2);
}
click(fields["arrival-0-archive"]);
fields.gapTeam.value="Event old0";
filterGaps();
assert.deepEqual(shown(),[]);
assert.equal(fields.revealGap.hidden,false);
filterGaps({reveal:true});
assert.deepEqual(shown(),["old0"]);
assert.equal(fields.gapAdded.value,"");
assert.equal(fields.gapWeek.value,"0");
assert.equal(fields.gapEvidence.value,"archive");
click(fields["arrival-0-conflict"]);
showGaps();
assert.equal(fields.gapAdded.value,"");
assert.equal(shown().length,gaps.length);
assert.equal(JSON.stringify(d),before);
for (const bad of [null,{}, {...links,new:"<bad>"}, {...links,extra:"before_kickoff"},
                   {...links,new:"six_hours_or_later",disagree:"before_kickoff"}]) {
  d.audit.weeklyArrivalGaps=bad;
  assert.equal(weeklyAdditionFilter(d.audit),"");
  assert.doesNotMatch(weeklyRevisionPanel(info,gaps),/Review added|<bad>/);
  click(fields["arrival-0-archive"]);
  assert.equal(shown().length,gaps.length);
}
""")

    def test_missing_listings_show_prior_score_presence_and_other_ids_without_grades(self):
        self.run_script(r"""
const first={id:"1",week:0,away:"<A>",home:"B",time:"2026-10-31T11:00:00.000001+00:00",
  hadScore:true,board:"elapsed",overlaps:[{id:"01",week:2},{id:"123",week:3}]};
const summary={previous:"abcdef1234",added:0,newer:1,same:0,conflicts:[],
  events:[{week:0,listed:1,missing:3,moved:0,schedule:0,different:0,arrived:0,withdrawn:0,revised:0}]};
assert.doesNotMatch(weeklyRevisionPanel(summary),/Missing weekly IDs/);
summary.missingListings=[first,{...first,id:"2",time:null,board:"untimed",hadScore:false,overlaps:null},
  {...first,id:"3",board:"absent",overlaps:[]}];
const html=weeklyRevisionPanel(summary);
assert.match(html,/details open.*Missing weekly IDs · 3.*aria-label="Missing weekly IDs"/s);
assert.match(html,/scope="row">Week 0 · Event 1.*&lt;A&gt; vs B.*11:00:00.000001 UTC.*Score present.*Kickoff reached.*Week 2 · Event 01.*Week 3 · Event 123/s);
assert.match(html,/Event 2.*Time pending.*No score.*Cannot compare.*Event 3.*ID absent.*None found/s);
assert.doesNotMatch(html,/<A>|Verified final|Review result gap|data-recent-event/);
""")

    def test_shifted_kickoffs_highlight_current_file_position_without_grading(self):
        self.run_script(r"""
const a="2026-10-31T10:00:00.000001+00:00", b="2026-10-31T10:00:00.000002+00:00";
const info={previous:"abcdef1234",added:0,newer:2,same:0,conflicts:[]};
const shift={id:"01",previous_week:1,week:0,previous_start:b,current_start:a};
const file={week:0,updated:a};
d.audit={inventory:{weeks:[{week:1,updated:b},file]}};
const html=()=>weeklyRevisionPanel({...info,shiftedKickoffs:[shift]});
assert.match(html(),/details open.*class="warning".*aria-label="Changed weekly kickoff times"/s);
assert.match(html(),/Earlier.*Week 1.*10:00:00.000002 UTC.*Week 0.*10:00:00.000001 UTC.*First kickoff reached/s);
file.updated=b;
assert.match(html(),/Both kickoffs reached/);
file.updated="2026-10-31T10:00:00\u002b00:00";
Object.assign(shift,{previous_start:a,current_start:b,id:"<bad>"});
assert.match(html(),/Later.*Before both/s);
assert.doesNotMatch(html(),/<bad>|Verified final|Overdue/);
assert.doesNotMatch(weeklyRevisionPanel(info),/Changed weekly kickoff times/);
""")

    def test_lost_kickoffs_open_weekly_review_and_identify_the_previous_time(self):
        self.run_script(r"""
const info={previous:"abcdef1234",added:0,newer:2,same:0,conflicts:[]};
const loss={id:"01",previous_week:0,week:2,previous_start:"2026-10-31T10:00:00.000001+00:00"};
const html=weeklyRevisionPanel({...info,lostKickoffs:[loss]});
assert.match(html,/details open.*class="warning".*aria-label="Removed weekly kickoff times"/s);
assert.match(html,/Week 0.*10:00:00.000001 UTC.*data-pending-week="2" data-pending-event="01"/s);
assert.doesNotMatch(weeklyRevisionPanel(info),/Removed weekly kickoff times/);
assert.doesNotMatch(weeklyRevisionPanel({...info,lostKickoffs:[{...loss,id:"<bad>"}]}),/<bad>/);
""")

    def test_week_move_warnings_open_the_comparison_without_score_details(self):
        self.run_script(r"""
const info={previous:"abcdef1234",added:1,newer:1,same:0,conflicts:[]};
const first={previous_week:0,week:1,file_time:"older",games:3,matchup:1,scores:1,private:"secret"};
const second={...first,week:2,file_time:"unchanged",games:1,matchup:0};
const before=JSON.stringify([first,second]);
const html=weeklyRevisionPanel({...info,moveWarnings:[first,second]});
assert.match(html,/details open.*class="warning".*aria-label="Week moves needing timestamp review"/s);
assert.match(html,/<th scope="row">Week 0 to 1.*Older.*3.*Week 0 to 2.*Unchanged/s);
assert.doesNotMatch(html,/secret/);
assert.doesNotMatch(weeklyRevisionPanel(info),/details open|Week moves needing/);
assert.doesNotMatch(weekMoveWarnings([{...first,week:"<bad>",scores:"<bad>"}]),/<bad>/);
assert.equal(JSON.stringify([first,second]),before);
""")

    def test_score_withdrawals_require_exact_weekly_and_archive_evidence(self):
        self.run_script(r"""
league="cfb";
data.built="2026-10-31T12:00:00.000001+00:00";
const updated="2026-10-31T10:00:00+00:00", start="2026-10-31T06:00:00.000001+00:00";
const early="2026-10-31T06:00:00.000002+00:00";
const row={week:0,listed:0,missing:0,moved:2,schedule:0,different:0,arrived:0,withdrawn:2,revised:0};
const info={previous:"aabbccddee",added:0,newer:2,same:0,conflicts:[],events:[row]};
const gap={id:"02",week:2,time:start,away:"A",home:"B",updated,archive:"Score recorded",final:false};
d.audit={weeklyCount:2,verified:0,overdue:1,gaps:[gap],scheduleComparison:info,
  inventory:{weeks:[{week:2,updated,games:2,missing:2,verified:0,unverified:0}]}};
d.evaluation={finals:0};
d.weeklyV1=[["02",2,"A","B",start,null],["2",2,"C","D",early,null]];
d.notebookChecks={"02":{time:start,updated,overdue:true,archive:"Score recorded"},
  "2":{time:early,updated,overdue:false,archive:"Different kickoff or teams"}};
const html=()=>weeklyRevisionPanel(info,d.audit.gaps);
assert.doesNotMatch(html(),/Withdrawn weekly scores/);
d.audit.weeklyWithdrawals={"02":0,"2":0};
const original=JSON.stringify(d);
assert.match(html(),/aria-label="Withdrawn weekly scores by game"/);
assert.match(html(),/0 → 2.*A vs B.*Overdue.*Weekly final needed.*data-recent-event="02" data-recent-target="gap"/s);
assert.match(html(),/C vs D.*First six hours.*Both sources needed.*data-recent-event="2" data-recent-target="check"/s);
assert.equal(JSON.stringify(d),original);
for(const bad of [{},{"2":0},{"2":0,"02":false},{"02":0,"20":0},{"2":0,"02":1}]){
  d.audit.weeklyWithdrawals=bad;
  assert.doesNotMatch(html(),/data-recent-event/);
}
d.audit.weeklyWithdrawals={"02":0,"2":0};
row.moved=1;
assert.doesNotMatch(html(),/data-recent-event/);
row.moved=2;
gap.id="2";
assert.doesNotMatch(html(),/data-recent-event/);
gap.id="02";
d.notebookChecks["2"].archive="<bad>";
assert.doesNotMatch(html(),/data-recent-event|<bad>/);
""")

    def test_score_revisions_show_current_evidence_and_preserve_old_reviews(self):
        self.run_script(r"""
const row={week:0,listed:0,missing:0,moved:3,schedule:0,different:0,arrived:0,withdrawn:0,revised:3};
const info={previous:"abcdef1234",added:1,newer:1,same:0,conflicts:[],events:[row]};
assert.doesNotMatch(weeklyRevisionPanel(info),/Revised weekly scores/);
const result={previous_week:0,week:2,change:"winner_reversed",verified:1,unconfirmed:0,conflict:2};
info.scoreRevisions=[result];
const before=JSON.stringify(info);
const html=weeklyRevisionPanel(info);
assert.match(html,/details open.*weeks · 0.*Revised weekly scores/s);
assert.match(html,/aria-label="Revised weekly scores by week and current evidence"/);
assert.match(html,/scope="row">0 → 2.*Winner reversed.*>1<.*>0<.*>2</s);
assert.equal(JSON.stringify(info),before);
for(const [change,label] of [["tie_removed","Tie removed"],["became_tie","Became a tie"],
  ["same_winner","Same winner"],["tie_score_changed","Still tied"]])
  assert.ok(scoreRevisionTable([{...result,change}]).includes(label));
assert.doesNotMatch(scoreRevisionTable([{...result,change:"<bad>",conflict:"<bad>"}]),/<bad>/);
""")

    def test_schedule_checkpoint_weekly_change_table(self):
        self.run_script(r"""
const info={previous:"abcdef1234",added:1,newer:4,same:0,conflicts:[]};
const row={week:0,listed:1,missing:0,moved:1,schedule:1,different:0,arrived:2,withdrawn:0,revised:0};
const panel=(events)=>weeklyRevisionPanel({...info,events});
const plain=panel([row]);
assert.doesNotMatch(plain,/details open|class="warning"/);
assert.match(plain,/aria-label="Weekly changes since the earlier schedule"/);
assert.match(plain,/<th scope="col">Weekly scores.*<th scope="row">0.*Moved · 1.*Added · 2/s);
for(const key of ["missing","different","withdrawn","revised"]){
  const changed=panel([{...row,[key]:1},{...row,week:2}]);
  assert.match(changed,/details open.*class="warning".*weeks · 0\./s);
  assert.doesNotMatch(changed,/weeks · 0, 2/);
}
assert.doesNotMatch(panel([{...row,missing:"<bad>",week:"<bad>"}]),/<bad>/);
""")

    def test_archive_forecast_changes_separate_late_additions_and_freeze_edits(self):
        self.run_script(r"""
assert.equal(archiveForecastPanel(undefined),"");
assert.equal(archiveForecastPanel([]),"");
const row={week:0,added:1,lost:0,revised:0,differentMatchup:0,addedAfterStart:0,retimed:0,retimedAndRevised:0};
assert.doesNotMatch(archiveForecastPanel([row]),/details open|class="warning"/);
for(const key of ["lost","revised","differentMatchup","addedAfterStart","retimed","retimedAndRevised"]){
  const changes=[{...row,[key]:2,private:"secret"}];
  const before=JSON.stringify(changes);
  const html=archiveForecastPanel(changes);
  assert.match(html,/details open.*class="warning".*aria-label="Changes to original archive forecasts"/s);
  assert.match(html,/<th scope="row">0.*Added · 1.*Late additions.*Freeze time only/s);
  assert.doesNotMatch(html,/secret/);
  assert.equal(JSON.stringify(changes),before);
}
assert.doesNotMatch(archiveForecastPanel([{...row,retimed:"<bad>",week:"<bad>"}]),/<bad>/);
assert.doesNotMatch(archiveForecastPanel([row]),/Both before/);
const timed={...row,revised:6,bothBefore:3,crossedKickoff:1,bothAtOrAfter:2};
const html=archiveForecastPanel([timed]);
assert.match(html,/Both before · 3.*Crossed kickoff · 1.*Both at or after · 2/s);
assert.match(html,/commit times.*cannot establish when/s);
assert.doesNotMatch(archiveForecastPanel([{...timed,bothBefore:"<bad>"}]),/<bad>/);
""")

    def test_archive_forecast_edit_timing_distinguishes_probability_and_freeze_changes(self):
        self.run_script(r"""
const old={week:0,added:0,lost:0,revised:2,retimed:2,retimedAndRevised:3,differentMatchup:0,
  addedAfterStart:0,bothBefore:2,crossedKickoff:3,bothAtOrAfter:2};
const row={...old,revisedBefore:0,retimedBefore:1,bothEditedBefore:1,
  revisedCrossed:1,retimedCrossed:1,bothEditedCrossed:1,
  revisedAtOrAfter:1,retimedAtOrAfter:0,bothEditedAtOrAfter:1,note:"private"};
const before=JSON.stringify(row);
assert.doesNotMatch(archiveForecastPanel([old]),/Forecast edits by commit timing/);
const html=archiveForecastPanel([row]);
assert.match(html,/aria-label="Forecast edits by commit timing".*Probabilities only.*Freeze time only.*Both/s);
assert.match(html,/scope="row">0<.*Crossed kickoff<.*>1<.*>1<.*>1</s);
assert.match(html,/Both at or after kickoff<.*>1<.*>0<.*>1</s);
assert.match(html,/last pregame commit/);
assert.doesNotMatch(html,/private/);
assert.equal(JSON.stringify(row),before);
assert.doesNotMatch(forecastEditTiming([{...row,week:"<bad>",revisedAtOrAfter:"<bad>"}]),/<bad>/);
assert.equal(forecastEditTiming([{...row,crossedKickoff:0,bothAtOrAfter:0}]),"");
""")

    def test_archive_forecast_additions_and_losses_show_uncertain_timing(self):
        self.run_script(r"""
const old={week:0,added:1,lost:0,revised:0,differentMatchup:0,addedAfterStart:0,
  retimed:0,retimedAndRevised:0,bothBefore:0,crossedKickoff:0,bothAtOrAfter:0};
const row={...old,week:1,addedBefore:1,addedCrossedKickoff:0,lostBefore:0,lostCrossedKickoff:0,lostAtOrAfter:0};
assert.doesNotMatch(archiveForecastPanel([old]),/Additions and losses by commit time/);
assert.doesNotMatch(archiveForecastPanel([row]),/details open|class="warning"/);
const crossing={...row,addedBefore:0,addedCrossedKickoff:1};
const html=archiveForecastPanel([crossing]);
assert.match(html,/details open.*class="warning".*Additions and losses by commit time/s);
assert.match(html,/Added.*Both before · 0.*Crossed kickoff · 1.*Both at or after · 0/s);
assert.match(html,/cannot establish when/);
const lost={...row,lost:6,lostBefore:1,lostCrossedKickoff:2,lostAtOrAfter:3};
assert.match(archiveForecastPanel([lost]),/Lost.*Both before · 1.*Crossed kickoff · 2.*Both at or after · 3/s);
assert.doesNotMatch(archiveForecastPanel([{...row,lostBefore:"<bad>",addedCrossedKickoff:"<bad>"}]),/<bad>/);
""")

    def test_archive_kickoffs_distinguish_unchanged_from_unavailable(self):
        self.run_script(r"""
assert.equal(archiveKickoffPanel(undefined),"");
assert.equal(archiveKickoffPanel([]),"");
const row={week:0,records:7,unchanged:2,edited:1,earlierOnly:1,laterOnly:0,neither:3,
           id:"private",win:{raw:0.987}};
const html=archiveKickoffPanel([row]);
assert.match(html,/role="region".*aria-label="Forecasts across kickoff by file week"/s);
assert.match(html,/Unchanged.*Edited.*Earlier only.*Later only.*Neither/s);
assert.match(html,/scope="row">0<.*>7<.*>2<.*>1<.*>1<.*>0<.*>3</s);
assert.match(html,/publication/i);
assert.doesNotMatch(html,/private|0\.987|<button/);
assert.doesNotMatch(archiveKickoffPanel([{...row,week:"<bad>",unchanged:"<bad>"}]),/<bad>/);
""")

    def test_new_exclusions_show_counts_without_claiming_grade_changes(self):
        self.run_script(r"""
assert.equal(exclusionPanel(undefined),"");
const row={through:2,later:1,liveMinutes:1,liveRows:4,reason:"private",at:"hidden"};
const html=exclusionPanel(row);
assert.match(html,/details open.*New forecast exclusions.*class="warning"/s);
assert.match(html,/Through previous commit.*2.*Later.*1.*Matching live minutes.*1.*Live rows.*4/s);
assert.match(html,/grade/i);
assert.doesNotMatch(html,/private|hidden/);
assert.doesNotMatch(exclusionPanel({...row,through:"<bad>"}),/<bad>/);
assert.doesNotMatch(html,/previous archive/i);
const enriched={...row,freezeMinutes:2,freezeRecords:3,sharedMinutes:1,sameMatchup:2,ambiguousRecords:2};
const panel=exclusionPanel(enriched);
assert.match(panel,/Matching freeze minutes in previous archive.*2.*Original forecast records.*3/s);
assert.match(panel,/Minutes in both.*1.*Ambiguous.*2/s);
assert.match(panel,/Same matchup at the freeze minute.*2/s);
assert.match(panel,/ordered teams/);
assert.doesNotMatch(exclusionPanel({...enriched,sameMatchup:3}),/Original forecast records/);
assert.doesNotMatch(panel,/private|hidden/);
assert.doesNotMatch(exclusionPanel({...enriched,freezeRecords:"<bad>"}),/<bad>|Original forecast records/);
assert.doesNotMatch(exclusionPanel({...enriched,sharedMinutes:0}),/Original forecast records/);
""")

    def test_archive_origin_changes_render_counts_only_and_distinguish_matchups(self):
        self.run_script(r"""
assert.equal(archiveOriginPanel(undefined),"");
assert.equal(archiveOriginPanel([]),"");
const rows=[{week:0,toOriginal:2,toReconstructed:1,unmatchedToOriginal:3,unmatchedToReconstructed:4,
  note:"private",win:{raw:0.987}}];
const before=JSON.stringify(rows);
const html=archiveOriginPanel(rows);
assert.match(html,/details open.*class="warning".*role="region".*aria-label="Archive origin changes by file week"/s);
assert.match(html,/scope="row">0<.*Now original · 2.*Now reconstructed · 1.*Now original · 3.*Now reconstructed · 4/s);
assert.match(html,/Different or incomplete matchup/);
assert.match(html,/live log/);
assert.doesNotMatch(html,/private|0\.987/);
assert.equal(JSON.stringify(rows),before);
assert.doesNotMatch(archiveOriginPanel([{week:"<bad>",toOriginal:"<bad>",unmatchedToReconstructed:"<bad>"}]),/<bad>/);
""")

    def test_archive_forecast_freeze_direction_is_escaped_and_optional(self):
        self.run_script(r"""
const old = {week:0,added:0,lost:0,revised:0,retimed:6,retimedAndRevised:15,
  differentMatchup:0,addedAfterStart:0,bothBefore:21,crossedKickoff:0,bothAtOrAfter:0};
const row = {...old,freezeEarlier:1,freezeLaterThrough:2,freezeLaterAfter:3,
  revisedEarlier:4,revisedLaterThrough:5,revisedLaterAfter:6,note:"secret"};
const before = JSON.stringify(row);
assert.doesNotMatch(archiveForecastPanel([old]),/Freeze movement/);
const html = archiveForecastPanel([row]);
assert.match(html,/details open.*Freeze movement.*previous board commit.*aria-label="Freeze movement for the same matchup"/s);
assert.match(html,/Freeze time only<.*>1<.*>2<.*>3<.*Freeze and probabilities<.*>4<.*>5<.*>6</s);
assert.doesNotMatch(html,/secret/);
const single = forecastFreezeMoves([{...row,retimed:0,week:"<bad>",revisedEarlier:"<bad>"}]);
assert.doesNotMatch(single,/<bad>|Freeze time only/);
assert.match(single,/&lt;bad&gt;/);
assert.equal(forecastFreezeMoves([{...row,retimed:0,retimedAndRevised:0}]),"");
assert.equal(JSON.stringify(row),before);
""")

    def test_archive_forecast_kickoff_changes_show_both_freeze_checks(self):
        self.run_script(r"""
const legacy={week:0,added:0,lost:0,revised:0,differentMatchup:5,addedAfterStart:0,retimed:0,retimedAndRevised:0};
assert.doesNotMatch(archiveForecastPanel([legacy]), /Review changed kickoffs/);
const row={...legacy,changedIdentity:1,kickoffEarlier:2,kickoffLater:2,
  oldFreezeAtOrAfterNewStart:1,newFreezeAtOrAfterOldStart:2,private:"secret"};
const before=JSON.stringify(row);
const html=archiveForecastPanel([row]);
assert.match(html,/details open.*Review changed kickoffs.*aria-label="Forecast freezes across changed kickoffs"/s);
assert.match(html,/Earlier · 2.*Previous freeze at or after new kickoff · 1/s);
assert.match(html,/Later · 2.*New freeze at or after previous kickoff · 2/s);
assert.match(html,/Changed event ID or teams · 1/);
assert.doesNotMatch(html,/secret/);
assert.doesNotMatch(archiveForecastPanel([{...row,kickoffLater:"<bad>",changedIdentity:"<bad>"}]), /<bad>/);
assert.equal(JSON.stringify(row),before);
""")

    def test_changed_archive_gaps_use_exact_ids_and_commit_times(self):
        self.run_script(r"""
const previous="2026-10-31T10:00:00+00:00", current="2026-10-31T11:00:00+00:00";
const base={week:2,updated:current,away:"A",home:"B",archive:"No score",final:false,
  time:"2026-10-31T04:00:00+00:00",reason:"Missing"};
const gaps=[{...base,id:"02"},{...base,id:"2",time:"2026-10-31T04:00:00.000001+00:00"},
  {...base,id:"3",final:true,reason:"Archive score missing",time:"2026-10-31T05:00:00+00:00"},
  {...base,id:"4",time:"2026-10-31T05:00:00.000001+00:00"}];
d.audit={boardCommittedAt:current,gaps,overdue:3};
d.generated=previous;
const optionsHtml=()=>archiveFilter("gapArchive",gaps);
assert.match(optionsHtml(),/id="gapArchive" aria-describedby="gapArchiveHelp"/);
assert.match(optionsHtml(),/id="gapArchiveHelp">Archive status compares/);
assert.match(archiveFilter("auditArchive",gaps),/id="auditArchive" aria-describedby="auditArchiveHelp"/);
assert.match(archiveFilter("auditArchive",gaps),/id="auditArchiveHelp">Archive status compares/);
assert.doesNotMatch(optionsHtml(),/No score at either commit/);
const links={"02":0,"2":0,"3":1};
d.audit.changedArchiveGaps={previous,files:links};
const original=JSON.stringify(d);
const old="No score at either commit · already due", fresh="No score at either commit · newly due";
assert.ok(optionsHtml().includes(old+" (1)") && optionsHtml().includes(fresh+" (2)"));
assert.doesNotMatch(archiveFilter("other",gaps),/No score at either commit/);
assert.match(gapTable(gaps,"Gaps"),/Archive week 0.*10:00:00 UTC.*11:00:00 UTC/s);
const fields={gapRows:{querySelectorAll:()=>[]},gapAge:{value:"",options:[]},gapPage:{value:"",selectedIndex:0},
  gapPages:{},gapLookup:{},gapActive:{},gapCount:{},gapRange:{},revealGap:{}};
for(const key of ["gapEvidence","gapTeam","gapWeek","gapArchive","gapReason","gapTiming"])
  fields[key]={value:""};
document.getElementById=id=>fields[id];
const ids=()=>{filterGaps();return displayedGaps.get(fields.gapRows).map(r=>r.id);};
fields.gapArchive.value=old;
assert.deepEqual(ids(),["02"]);
fields.gapArchive.value=fresh;
assert.deepEqual(ids(),["2","3"]);
fields.gapEvidence.value="archive";
assert.deepEqual(ids(),["3"]);
assert.equal(JSON.stringify(d),original);
for (const bad of [{previous:current,files:links},{previous:"<bad>",files:links},
  ...[{"02":false},{"unknown":2},{"4":1}].map(files=>({previous,files}))]){
  d.audit.changedArchiveGaps=bad;
  assert.doesNotMatch(optionsHtml(),/No score at either commit|<bad>/);
}
d.audit.changedArchiveGaps={previous,files:links};
gaps[0].archive="Incomplete score";
assert.doesNotMatch(optionsHtml(),/No score at either commit/);
gaps[0].archive="No score";
d.audit.sameScoreFiles={previous,files:{"2":0}};
assert.doesNotMatch(optionsHtml(),/No score at either commit/);
""")

    def test_archive_arrival_gaps_filter_exact_ids_across_weeks_and_restore_focus(self):
        self.run_script(r"""
const base={week:3,updated:"2026-10-31T11:00:00+00:00",final:false,away:"A",home:"B",
  time:"2026-10-30T06:00:00+00:00",archive:"Score recorded",reason:"Missing"};
const gaps=[{...base,id:"02"},{...base,id:"2",final:true,reason:"Score conflict",week:4},
  {...base,id:"older"},{...base,id:"also",week:0}];
const changes=[{week:0,added:2,lost:0,revised:0,differentMatchup:0}];
const rows=[{week:0,verified:0,conflict:1,waiting:0,overdue:1,missing:0,different:0,ambiguous:0}];
const links={"02":0,"2":0};
d.audit={gaps,overdue:3,archiveScoreChanges:changes,archiveArrivals:rows,archiveArrivalGaps:links};
const before=JSON.stringify(d);
const html=()=>archiveScorePanel(changes,rows);
assert.match(html(),/data-archive-arrival="0".*data-arrival-source="conflict".*Review 1/s);
assert.match(html(),/data-archive-arrival="0".*data-arrival-source="weekly".*Review 1/s);
assert.match(archiveFilter("gapArchive",gaps),/Added in archive week 0 [(]2[)]/);
assert.doesNotMatch(archiveFilter("other",gaps),/Added in archive/);
for(const bad of [undefined,{"2":0},{"2":0,"02":false},{...links,older:0},{...links,missing:1}]){
  d.audit.archiveArrivalGaps=bad;
  assert.doesNotMatch(html(),/data-archive-arrival/);
  assert.doesNotMatch(archiveFilter("gapArchive",gaps),/Added in archive/);
}
d.audit.archiveArrivalGaps=links;
gaps.push({...gaps[0]});
assert.doesNotMatch(html(),/data-archive-arrival/);
gaps.pop();
gaps[0].archive="No score";
assert.doesNotMatch(html(),/data-archive-arrival/);
gaps[0].archive=base.archive;
const fields={gapRows:{querySelectorAll:()=>[]},resultGaps:{open:false},returnArchiveArrival:{},archiveRevision:{},
  gapAge:{value:"old",options:[]},gapPage:{value:"",selectedIndex:0},gapPages:{},
  gapLookup:{},gapActive:{},gapCount:{},gapRange:{},revealGap:{}};
for(const id of ["gapEvidence","gapWeek","gapTeam","gapReason","gapArchive","gapKeys","gapTiming"])
  fields[id]={value:"prior"};
for(const field of Object.values(fields)) field.focus=()=>document.activeElement=field;
document.getElementById=id=>fields[id];
const click=b=>handlers.click({target:{closest:()=>b}});
const shown=()=>displayedGaps.get(fields.gapRows).map(r=>r.id);
click({dataset:{archiveArrival:"3",arrivalSource:"weekly"}});
assert.equal(fields.resultGaps.open,false);
for(const [kind,id] of [["weekly","02"],["conflict","2"]]){
  const button={dataset:{archiveArrival:"0",arrivalSource:kind},focus:()=>document.activeElement=button};
  fields["archive-arrival-0-"+kind]=button;
  click(button);
  assert.ok(fields.resultGaps.open);
  assert.equal(fields.gapWeek.value,"");
  assert.equal(fields.gapEvidence.value,kind);
  assert.deepEqual(shown(),[id]);
  assert.equal(document.activeElement,fields.gapArchive);
  assert.equal(fields.returnArchiveArrival.hidden,false);
  click({id:"returnArchiveArrival",dataset:{}});
  assert.ok(fields.archiveRevision.open);
  assert.equal(document.activeElement,button);
}
fields.gapEvidence.value="";
filterGaps();
assert.deepEqual(shown(),["02","2"]);
assert.equal(fields.returnArchiveArrival.hidden,true);
fields.gapWeek.value="3";
filterGaps();
assert.deepEqual(shown(),["02"]);
assert.equal(JSON.stringify(d),before);
""")

    def test_archive_waiting_opens_exact_check_across_deadline(self):
        self.run_score_script(r"""
league="cfb";
data.built="2026-10-31T12:00:00.000001+00:00";
const start="2026-10-31T07:00:00.000001+00:00", updated="2026-10-31T09:00:00+00:00";
const additions=[{week:0,waiting:1,verified:0,overdue:0,conflict:0,missing:0,different:0,ambiguous:0}];
d.audit={weeklyCount:2,verified:0,overdue:0,archiveArrivals:additions,archiveWaiting:{"02":0},
  inventory:{weeks:[{week:2,updated,games:2,missing:2,verified:0,unverified:0}]}};
d.evaluation={finals:0};
d.weeklyV1=["02","2"].map(id=>[id,2,"A","B",start,null]);
d.notebookChecks=Object.fromEntries(d.weeklyV1.map(([id])=>[id,
  {time:start,updated,overdue:false,archive:"Score recorded"}]));
const html=()=>archiveArrivalTable(additions);
assert.match(html(),/data-archive-check="02".*Week 2.*A vs B.*13:00:00.000001 UTC/s);
assert.doesNotMatch(html(),/data-archive-check="2"/);
for(const bad of [undefined,{},{"02":1},{"02":0,"2":0},{"02":false},{"unknown":0}]){
  d.audit.archiveWaiting=bad;
  assert.doesNotMatch(html(),/data-archive-check/);
}
d.audit.archiveWaiting={"02":0};
d.notebookChecks["02"].archive="No score";
assert.doesNotMatch(html(),/data-archive-check/);
d.notebookChecks["02"].archive="Score recorded";
const original=JSON.stringify(d);
const click=b=>handlers.click({target:{closest:()=>b}});
const link=fields["archive-check-02"]={dataset:{archiveCheck:"02"},focus(){document.activeElement=this;}};
fields.archiveRevision={open:false};
d.audit.archiveWaiting={"2":0};
click(link);
assert.equal(rows().length,0);
d.audit.archiveWaiting={"02":0};
for(const prefix of ["earlyScore","score"]){
  const input=fields[prefix+"Query"],back=fields[prefix+"ArchiveBack"]={dataset:{},hidden:true};
  input.focus=()=>document.activeElement=input;
  reviewClock=()=>preciseInstant(prefix==="earlyScore"?"2026-10-31T13:00:00Z":"2026-10-31T13:00:00.000001Z");
  fields[prefix+"Archive"].value="No score";
  click(link);
  assert.equal(document.activeElement,input);
  assert.deepEqual(prefix==="earlyScore"?visible():shownDue(),["02"]);
  assert.equal(back.hidden,false);
  if (prefix==="earlyScore") {
    document.activeElement=back;
    fields.earlyScoreChecks.contains=el=>el===back;
    tick("13:00:00.000001");
    assert.equal(document.activeElement,link);
    tick("13:00:00");
  }
  fields.archiveRevision.open=false;
  click(back);
  assert.ok(fields.archiveRevision.open);
  assert.equal(document.activeElement,link);
  input.value="Event 2";
  filterScoreChecks(prefix);
  assert.equal(back.hidden,true);
}
assert.equal(JSON.stringify(d),original);
""")

    def test_added_archive_scores_explain_current_weekly_evidence(self):
        self.run_script(r"""
const changes=[{week:0,added:2,lost:0,revised:0,differentMatchup:0}];
const row={week:0,verified:1,conflict:0,waiting:1,overdue:0,missing:0,different:0,ambiguous:0};
const html=archiveScorePanel(changes,[row]);
assert.match(html,/Added archive scores against current weekly evidence.*Verified · 1.*First six hours · 1/s);
assert.doesNotMatch(html,/details open|class="warning"/);
for (const key of ["conflict","overdue","missing","different","ambiguous"]) {
  const arrivals=[{...row,waiting:0,[key]:1,private:"secret"}];
  const before=JSON.stringify(arrivals);
  const shown=archiveScorePanel(changes,arrivals);
  assert.match(shown,/details open.*class="warning".*Weekly final needed/s);
  assert.doesNotMatch(shown,/secret/);
  assert.equal(JSON.stringify(arrivals),before);
}
assert.doesNotMatch(archiveScorePanel(changes,[{...row,week:"<bad>",verified:"<bad>"}]),/<bad>/);
assert.doesNotMatch(archiveScorePanel(changes),/Added archive scores/);
""")

    def test_archive_score_changes_warn_only_on_prior_evidence_changes(self):
        self.run_script(r"""
assert.equal(archiveScorePanel(undefined),"");
assert.equal(archiveScorePanel([]),"");
const added={week:1,added:4,lost:0,revised:0,differentMatchup:0};
assert.doesNotMatch(archiveScorePanel([added]),/details open|class="warning"/);
for (const key of ["lost","revised","differentMatchup"]) {
  const rows=[added,{...added,week:2,[key]:1}];
  const before=JSON.stringify(rows);
  const html=archiveScorePanel(rows);
  assert.match(html,/details open.*Archive score changes/s);
  assert.match(html,/class="warning".*role="region".*scope="row">2<\/th>/s);
  assert.match(html,/cannot verify a result or change a grade/);
  assert.equal(JSON.stringify(rows),before);
}
assert.doesNotMatch(archiveScorePanel([{...added,week:"<unsafe>"}]),/<unsafe>/);
""")

    def test_same_minute_board_rows_show_both_sources_without_inferring_replacements(self):
        self.run_script(r"""
assert.equal(sameMinutePanel(undefined),"");
const changes={previous:[{id:"<id>",away:"<A>",home:"B",time:built}],
  current:[{id:null,time:null,away:null,home:null}]};
const before=JSON.stringify(changes);
const html=sameMinutePanel(changes);
assert.match(html,/Different schedules at the same timestamp/);
assert.match(html,/Previous.*Event &lt;id&gt;.*&lt;A&gt;.*12:00:00.000001 UTC.*Current.*ID unavailable.*Kickoff unavailable/s);
assert.doesNotMatch(html,/<id>|<A>|Verified final/);
assert.equal(JSON.stringify(changes),before);
""")

    def test_lost_kickoffs_label_sources_and_filter_only_exact_saved_ids(self):
        self.run_script(r"""
assert.equal(untimedPreviousPanel([]),"");
const rows=[{id:"<old>",times:[built],board:true,week:null},
  {id:"2",times:[built,"2026-10-31T12:00:00.000002Z"],board:false,week:0},
  {id:"3",times:[built],board:true,week:2}];
const before=JSON.stringify(rows);
const html=untimedPreviousPanel(rows);
assert.match(html,/details open.*Previous board IDs now without kickoff times · 3/s);
assert.match(html,/aria-label="Earlier starts with no current kickoff"/);
assert.match(html,/Event &lt;old&gt;.*Board.*Elapsed.*Event 2.*Week 0.*12:00:00.000002 UTC.*Upcoming/s);
assert.match(html,/Event 3.*Board and Week 2/s);
assert.doesNotMatch(html,/<old>|Verified final|Weekly final needed/);
d.audit={untimedPreviousStarts:rows};
notes={"cfb/2026/2":{},"cfb/2026/02":{},"nfl/2026/3":{}};
const warnings=bookBoardWarnings("cfb/2026/");
assert.deepEqual([...warnings.keys()],["2"]);
assert.match(boardComparisonControl(warnings),/Kickoff no longer listed \(1\)/);
assert.equal(JSON.stringify(rows),before);
""")

    def test_missing_previous_starts_are_separate_from_the_current_slate(self):
        self.run_script(r"""
assert.equal(missingPreviousPanel(undefined),"");
const rows=[{id:"<old>",times:[built]},{id:"02",times:[built,"2026-10-31T12:00:00.000002Z"]}];
const before=JSON.stringify(rows);
const html=missingPreviousPanel(rows);
assert.match(html,/Previous board IDs absent from both schedules · 2/);
assert.match(html,/Event &lt;old&gt;.*Elapsed.*Event 02.*12:00:00.000002 UTC.*Upcoming/s);
assert.doesNotMatch(html,/<old>|Verified final|Weekly final needed/);
assert.equal(JSON.stringify(rows),before);
""")

    def test_recent_board_only_checks_use_last_time_without_creating_weekly_results(self):
        self.run_script(r"""
assert.equal(recentBoardPanel([]),"");
const times=["2026-10-30T15:00:00Z","2026-10-31T06:00:00.000002Z"];
const rows=[{id:"02",times},{id:"<test>",times:[preciseInstant(built,-6)]}];
const before=JSON.stringify(rows);
const html=recentBoardPanel(rows);
assert.match(html,/2 IDs · 1 due/);
assert.match(html,/Event 02.*15:00:00 UTC.*06:00:00.000002 UTC.*Check from.*12:00:00.000002 UTC/s);
assert.match(html,/Event &lt;test&gt;.*Due since.*12:00:00.000001 UTC/s);
assert.doesNotMatch(html,/<test>|Verified final|Weekly final needed/);
assert.equal(JSON.stringify(rows),before);
""")

    def test_scored_archive_mismatch_filter_distinguishes_schedule_from_score_conflicts(self):
        self.run_script(r"""
league="cfb";
const row={id:"02",week:0,away:"A",home:"B",time:"2026-10-29T10:00:00+00:00",
  updated:"2026-10-31T09:00:00+00:00",archive:"Different kickoff or teams",final:true,
  reason:"Kickoff or identity conflict",archiveMatchupScored:true,
  archiveMatchup:{time:"2026-10-29T09:50:00+00:00",away:"A",home:"B"}};
const legacy={...row,id:"2"};
delete legacy.archiveMatchupScored;
const overdue={...row,id:"3",final:false,reason:"Post-kickoff file missing score",
  archiveMatchup:{time:row.time,away:"B",home:"A"}};
const conflict={...legacy,id:"4",archive:"Score recorded",reason:"Score conflict"};
d.audit={overdue:1,gaps:[row,legacy,overdue,conflict]};
const before=JSON.stringify(d);
const label="Score on a different matchup";
assert.match(archiveFilter("gapArchive",d.audit.gaps),/Score on a different matchup [(]2[)]/);
assert.doesNotMatch(archiveFilter("gapArchive",[legacy,conflict]),/Score on a different matchup/);
assert.match(archiveDetails(row),/Score on a different matchup.*Kickoff only/s);
assert.match(archiveDetails(overdue),/Score on a different matchup.*Team codes only/s);
assert.match(gapFollowUp(row),/Verify the kickoff and team order/);
assert.match(gapFollowUp(overdue),/weekly final/);
assert.equal(gapEvidence(row),"archive");
assert.equal(gapEvidence(overdue),"both");
for(const invalid of [{archiveMatchupScored:1},{archiveMatchup:null},
  {archiveMatchup:{...row.archiveMatchup,time:row.time}},
  {archiveMatchup:{...row.archiveMatchup,time:"2026-10-31T12:00:00.000001+00:00"}}])
  assert.doesNotMatch(archiveFilter("gapArchive",[{...row,...invalid}]),/Score on a different matchup/);
const fields={gapRows:{querySelectorAll:()=>[]},resultGaps:{open:false},gapAge:{value:"",options:[]},
  gapPage:{value:"",selectedIndex:0},gapPages:{},gapLookup:{},gapActive:{},gapCount:{},gapRange:{},revealGap:{},
  gapTeam:{value:""},gapWeek:{value:"0"},gapEvidence:{value:""},gapReason:{value:""},gapArchive:{value:label}};
document.getElementById=id=>fields[id];
const shown=()=>{filterGaps();return displayedGaps.get(fields.gapRows).map(r=>r.id);};
assert.deepEqual(shown(),["02","3"]);
fields.gapEvidence.value="both";
assert.deepEqual(shown(),["3"]);
fields.gapArchive.value="Kickoff only";
fields.gapEvidence.value="";
assert.deepEqual(shown(),["02","2"]);
assert.equal(JSON.stringify(d),before);
""")

    def test_scored_kickoff_conflict_freeze_labels_require_matching_teams_and_direction(self):
        self.run_script(r"""
league="cfb";
const row={id:"02",week:0,away:"A",home:"B",time:"2026-10-29T10:00:00+00:00",
  updated:"2026-10-31T09:00:00+00:00",archive:"Different kickoff or teams",final:true,
  reason:"Kickoff or identity conflict",archiveMatchupScored:true,
  archiveMatchup:{time:"2026-10-29T10:00:00.000001+00:00",away:"A",home:"B"}};
const earlier="At or after weekly kickoff only", later="At or after archive kickoff only";
const timed={...row,archiveFreezeTiming:earlier};
const overdue={...timed,id:"03",final:false,reason:"Post-kickoff file missing score",
  archiveMatchup:{...row.archiveMatchup,time:"2026-10-29T09:55:00+00:00"},archiveFreezeTiming:later};
d.audit={overdue:1,gaps:[timed,overdue,{...row,id:"04"}]};
const before=JSON.stringify(d);
for(const label of [earlier,"Before both kickoffs","At or after both kickoffs","Flagged freeze","Freeze time unavailable"]) {
  const entry={...row,archiveFreezeTiming:label};
  assert.ok(archiveDetails(entry).includes("Archive freeze · "+label));
  assert.ok(archiveFilter("gapArchive",[entry]).includes(label+" (1)"));
}
for(const invalid of [row,{...timed,archiveFreezeTiming:later},{...timed,archiveFreezeTiming:"<private>"},
  {...timed,archiveMatchupScored:1},{...timed,away:"B",home:"A"},{...timed,archiveMatchup:null},
  {...timed,archiveMatchup:{...row.archiveMatchup,time:row.time}}])
  assert.doesNotMatch(archiveFilter("gapArchive",[invalid]),/Archive freeze|private/);
assert.doesNotMatch(archiveFilter("other",[timed]),/Archive freeze/);
const fields={gapRows:{querySelectorAll:()=>[]},resultGaps:{open:false},gapAge:{value:"",options:[]},
  gapPage:{value:"",selectedIndex:0},gapPages:{},gapLookup:{},gapActive:{},gapCount:{},gapRange:{},revealGap:{},
  gapTeam:{value:""},gapWeek:{value:"0"},gapEvidence:{value:""},gapReason:{value:""},gapArchive:{value:earlier}};
document.getElementById=id=>fields[id];
const shown=()=>{filterGaps();return displayedGaps.get(fields.gapRows).map(r=>r.id);};
assert.deepEqual(shown(),["02"]);
fields.gapArchive.value=later;
assert.deepEqual(shown(),["03"]);
fields.gapArchive.value="Score on a different matchup";
assert.deepEqual(shown(),["02","03","04"]);
assert.equal(JSON.stringify(d),before);
""")

    def test_archive_start_conflicts_link_only_exact_football_ids(self):
        self.run_script(r"""
metrics = Array(12).fill("Metric");
d.teams = {Alpha: Array(12).fill(1), Beta: Array(12).fill(2)};
d.history = {Alpha: [], Beta: []};
d.plays = 0;
d.ratedAt = d.generated;
d.evaluation = {finals:0};
recentResults = () => "";
const row = {id:"ONE", week:0, archiveWeek:null, time:game.time,
             archiveTime:preciseInstant(built,-1), codesDiffer:false, score:"secret"};
const weekly = {...game, scheduleOnly:true, matched:false};
d.audit = {gaps:[], overdue:0, starts:[], archiveStartConflicts:[row, {...row,id:"<bad>",archiveWeek:3}]};
const html = resultSummary(d.audit);
assert.match(html,/details open.*Archive score identity conflicts · 2.*Event ONE.*File week uncertain.*11:00:00.000001 UTC.*Week 0.*Event &lt;bad&gt;.*File week 3/s);
assert.doesNotMatch(html,/<bad>|secret/);
assert.match(html,/Kickoff differs/);
assert.match(archiveStartDifference({...row,codesDiffer:true}),/Kickoff and ordered team codes differ/);
assert.match(archiveStartDifference({...row,codesDiffer:true,time:row.archiveTime}),/Team codes or order differ/);
for (const markup of [details(game),weeklyDetails(weekly)]) {
  assert.match(markup,/Archive score under this ID.*11:00:00.000001 UTC.*Verify/s);
  assert.doesNotMatch(markup,/secret/);
}
for (const card of [game,weekly]) {
  assert.match(matchupButton(card),/Check archive score/);
  assert.doesNotMatch(matchupButton({...card,id:"ONE0"}),/Check archive score/);
}
football = false;
assert.equal(archiveStartWarning(game),"");
football = true;
delete d.audit.archiveStartConflicts;
assert.equal(archiveStartWarning(game),"");
d.audit.archiveScheduleGaps=[{id:"ONE",time:row.archiveTime,week:null}];
assert.match(details({...game,matched:false}),/Archive score under this ID.*no timed weekly listing/s);
""")

    def test_archive_schedule_gaps_distinguish_unlisted_and_untimed(self):
        self.run_script(r"""
assert.equal(archiveSchedulePanel(undefined),"");
assert.equal(archiveSchedulePanel([]),"");
d.evaluation={finals:0};
recentResults=()=>"";
const early={id:"02",time:"2026-10-31T06:00:00.000002Z",week:0,archiveWeek:null};
const due={id:"<bad>",time:preciseInstant(built,-6),week:null,archiveWeek:2,score:"secret"};
const audit={gaps:[],overdue:0,archiveScheduleGaps:[due,early]};
const before=JSON.stringify(audit);
const html=resultSummary(audit).split('<p id="nextScoreCheck"')[0];
assert.match(html,/details open.*Archive scores without weekly starts · 1 missing listings · 1 untimed · 1 due/s);
assert.match(html,/Event &lt;bad&gt;.*File week 2.*No listing.*Due since.*12:00:00.000001 UTC/s);
assert.match(html,/Event 02.*File week uncertain.*Week 0 · Kickoff missing.*Check from.*12:00:00.000002 UTC/s);
assert.doesNotMatch(html,/<bad>|secret|Verified final/);
assert.doesNotMatch(archiveSchedulePanel([early]),/details open/);
assert.equal(JSON.stringify(audit),before);
""")

    def test_recent_board_untimed_week_remains_separate_from_missing_listing(self):
        self.run_script(r"""
d.evaluation={finals:0};
recentResults=()=>"";
const rows=[{id:"02",week:0,times:[preciseInstant(built,-6)]},
            {id:"<test>",week:4,times:[preciseInstant(built,-7),"2026-10-31T06:00:00.000002Z"]}];
const audit={gaps:[],overdue:0,recentBoardUntimed:rows,recentBoardOnly:[{id:"2",times:[built]}]};
const before=JSON.stringify(audit);
const html=resultSummary(audit).split('<p id="nextScoreCheck"')[0];
assert.match(html,/Board starts without weekly listings in past 24h · 1 ID · 0 due/);
assert.match(html,/Board starts without weekly kickoff times in past 24h · 2 IDs · 1 due/);
assert.match(html,/Event 02.*Week 0.*Due since.*12:00:00.000001 UTC/s);
assert.match(html,/Event &lt;test&gt;.*Week 4.*05:00:00.000001 UTC.*Check from.*12:00:00.000002 UTC/s);
assert.doesNotMatch(html,/<test>|Verified final|Weekly final needed/);
assert.equal(JSON.stringify(audit),before);
""")

    def test_unknown_kickoffs_keep_search_and_focus_as_weekly_files_age(self):
        self.run_script("""
const weeks = [
  {week:0, undated:2, updated:"2026-10-30T12:00:00.000001Z"},
  {week:4, undated:1, updated:"2026-10-30T12:00:00Z"},
];
d.audit = {inventory:{weeks}};
d.weeklyV1 = [["A",0,"AA","BB",null,null],["B",0,"CC","DD",null,null],
              ["C",4,"AA","BB",null,null],["D",4,"AA","BB",game.time,null]];
d.notebookChecks = {A:{pair:["Alpha","Beta"]},B:{pair:["Gamma","Delta"]},C:{pair:["Alpha","Beta"]}};
const before = JSON.stringify(d);
const panel = listingPanel("pending",listingRows("pending"),new Map([[0,2],[4,1]]));
assert.match(panel, /id="pendingFreshness"/);
assert.match(panel, /id="clearPending"/);
assert.doesNotMatch(panel, /laterTiming/);
const scroll = {};
const age = {value:"recent",options:["","recent","old"].map(value=>({value}))};
const fields = {
  pendingFreshness:age, pendingOld:{}, pendingEmpty:{}, pendingStarts:{open:false},
  pendingCount:{dataset:{total:"3"}}, pendingWeek:{value:"0"}, pendingQuery:{value:"alpha"},
  pendingRows:{querySelector:()=>scroll, set innerHTML(html) {
    this.rows = [...html.matchAll(/data-file-age="([0-9]+)"/g)].map(m=>({
      dataset:{fileAge:m[1]},closest(){return this;}
    }));
  },querySelectorAll(){return this.rows;}},
};
document.getElementById = id=>fields[id];
for (const field of Object.values(fields)) field.focus = ()=>document.activeElement=field;
let device = Date.parse(data.built)-1000;
updateTimes = ()=>updatePendingAges(new Map(weeks.map(w=>[
  w.week,stale(w.updated,24,reviewClock(device))?"old":"recent"
])));
updateTimes();
assert.match(fields.pendingOld.textContent,/1 from files over 24 hours old/);
assert.deepEqual(age.options.map(o=>o.textContent),[
  "All ages (3)","Within 24 hours (2)","Over 24 hours (1)"]);
fields.pendingStarts.open = true;
filterListings("pending");
const rows = fields.pendingRows.rows;
assert.equal(rows.length,1);
assert.equal(fields.pendingCount.textContent,"1 of 3 games");
document.activeElement = scroll;
device = Date.parse(data.built)+1;
updateTimes();
assert.equal(fields.pendingRows.rows,rows);
assert.equal(rows[0].hidden,true);
assert.equal(scroll.hidden,true);
assert.equal(fields.pendingEmpty.hidden,false);
assert.equal(document.activeElement,age);
assert.equal(fields.pendingCount.textContent,"0 of 3 games");
assert.equal(age.options[2].textContent,"Over 24 hours (3)");
age.value = "old";
handlers.change({target:{id:"pendingFreshness"}});
assert.equal(rows[0].hidden,false);
assert.equal(scroll.hidden,false);
assert.equal(fields.pendingEmpty.hidden,true);
assert.equal(fields.pendingQuery.value,"alpha");
handlers.click({target:{closest:()=>({dataset:{pendingWeek:"0",pendingEvent:"B"}})}});
assert.equal(fields.pendingQuery.value,"Event B");
assert.equal(fields.pendingCount.textContent,"1 of 3 games");
assert.equal(age.value,"");
assert.equal(document.activeElement,fields.pendingWeek);
openListings("pending","4");
assert.equal(fields.pendingQuery.value,"");
assert.equal(age.value,"");
assert.equal(document.activeElement,fields.pendingWeek);
age.value = "old";
handlers.click({target:{closest:()=>({id:"clearPending",dataset:{}})}});
assert.equal(age.value,"");
assert.equal(fields.pendingWeek.value,"");
assert.equal(document.activeElement,fields.pendingQuery);
assert.equal(fields.pendingCount.textContent,"3 of 3 games");
assert.equal(JSON.stringify(d),before);
""")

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

    def test_excluded_board_uses_its_own_clock_before_search_and_keeps_elapsed_rows(self):
        self.run_script(r"""
const first = "2026-11-01T11:00:00.000001Z";
const end = "2026-11-01T12:00:00.000001Z";
const times = ["2026-11-01T12:00:00.000002Z",first,end,"2026-11-01T06:00:00.000001-05:00"];
const excludedBoard = times.map((time,i)=>({time,id:String(i+1),away:"A",home:"B",
  reason:i===2?"Opponent pending":"Kickoffs differ"}));
d.conflicts = 4;
d.audit = {excludedBoard};
d.weeklyV1 = [["2",1,"A","B","2026-11-09T12:00:00Z",null]];
const before = JSON.stringify(d);
assert.match(excludedBoardPanel(),/id="excludedTiming" aria-describedby="excludedNext"/);
const timing = {id:"excludedTiming",value:"next",
  options:["","upcoming","next","day","passed"].map(value=>({value}))};
const searchBox = {value:"",focus(){document.activeElement=this;}};
const fields = {excludedTiming:timing,excludedNext:{},excludedBoard:{},excludedCount:{},excludedQuery:searchBox};
const rows = times.map(()=>({hidden:false}));
document.getElementById = id=>fields[id];
document.querySelectorAll = selector=>selector==="#excludedBoard tbody tr"?rows:[];
page="Health";
let clock=built;
reviewClock=()=>clock;
const shown = () => {
  handlers.change({target:timing});
  return rows.flatMap((row,i)=>row.hidden?[]:[i]);
};
assert.deepEqual(shown(),[1,3]);
assert.match(fields.excludedNext.textContent,/6:00 AM ET.*11:00:00.000001 UTC.*2 at that time.*3 in the next 24 hours/);
assert.match(fields.excludedNext.textContent,/at most 24 hours/);
searchBox.value="Event 3";
assert.deepEqual(shown(),[]);
timing.value="day";
assert.deepEqual(shown(),[2]);
searchBox.value="kickoffs differ";
assert.deepEqual(shown(),[1,3]);
clock=preciseInstant("2026-10-31T12:00:00.000002Z");
assert.deepEqual(shown(),[0,1,3]);
searchBox.value="";
timing.value="next";
clock=preciseInstant(first);
assert.deepEqual(shown(),[2]);
assert.match(fields.excludedNext.textContent,/over 24 hours/);
clock=preciseInstant(times[0]);
assert.deepEqual(shown(),[]);
assert.match(fields.excludedNext.textContent,/No upcoming excluded/);
timing.value="passed";
assert.deepEqual(shown(),[0,1,2,3]);
assert.match(timing.options[4].textContent,/[(]4[)]/);
showExcluded("Event 1");
assert.equal(timing.value,"");
assert.equal(document.activeElement,searchBox);
assert.equal(fields.excludedCount.textContent,"1 of 4 exclusions shown");
assert.equal(JSON.stringify(d),before);
""")

    def test_next_refresh_groups_include_matches_and_advance_before_search(self):
        self.run_script(r"""
const row = {away:"A",home:"B",hidden:false,status:"Shown",reason:"Example",
  weeklyAt:game.weeklyAt,time:"2026-11-01T12:00:00.000001Z"};
const starts = [
  {...row,time:"2026-11-01T12:00:00.000002Z"},
  {...row,time:"2026-11-01T10:00:00.000001Z"},
  row,
  {...row,hidden:true,status:"Withheld"},
  {...row,status:"Board only",weeklyAt:null,time:"2026-11-01T07:00:00.000001-05:00"},
  {...row,status:"Absent",weeklyAt:data.built},
  {...row,weeklyAt:data.built},
].map((r,i)=>({...r,id:String(i+1)}));
d.games = [];
d.audit = {starts,matched:4,hidden:1};
const before = JSON.stringify(d);
const single = startTable({starts:[starts[2]],matched:1});
assert.match(single,/value="refreshNext"/);
assert.doesNotMatch(single,/Next unmatched kickoff/);
assert.doesNotMatch(startTable({starts:[starts[1]],matched:1}), /startPriority/);
assert.match(startTable(d.audit), /value="refreshDay"/);
const rows = starts.map(()=>({hidden:false,contains(el){return el===this;}}));
const priority = {value:"refreshNext",options:["","refreshNext","refreshDay"].map(value=>({value})),
  focus(){document.activeElement=this;}};
const fields = {startPriority:priority,startPriorityHelp:{},startQuery:{value:""},startDate:{value:""},
  startStatus:{value:""},startFreshness:{value:""},startCount:{}};
document.getElementById = id=>fields[id];
document.querySelectorAll = () => rows;
function shown(now=built) {
  filterStarts([],now);
  return rows.flatMap((tr,i)=>tr.hidden ? [] : [i]);
}
assert.deepEqual(shown(),[2,3,4,6]);
assert.match(fields.startPriorityHelp.textContent,/Next kickoff needing refresh.*12:00:00.000001 UTC.*Weekly file alone [(]1[)], board alone [(]2[)], both files [(]1[)]/);
fields.startQuery.value="Event 1";
assert.deepEqual(shown(),[]);
assert.match(priority.options[1].textContent,/[(]4[)]/);
fields.startQuery.value="";
priority.value="refreshDay";
assert.deepEqual(shown(),[2,3,4,6]);
assert.deepEqual(shown(preciseInstant("2026-10-31T12:00:00.000002Z")),[0,2,3,4,6]);
priority.value="refreshNext";
document.activeElement=rows[3];
assert.deepEqual(shown(preciseInstant(row.time)),[0]);
assert.equal(document.activeElement,priority);
assert.deepEqual(shown(preciseInstant(starts[0].time)),[]);
assert.match(fields.startPriorityHelp.textContent,/No upcoming starts need a file refresh/);
assert.equal(JSON.stringify(d),before);
""")

    def test_matched_alerts_split_current_age_from_rolling_day_before_search(self):
        self.run_script(r"""
const row = {away:"A",home:"B",hidden:false,status:"Shown",reason:"Example",
  weeklyAt:game.weeklyAt,time:"2026-11-01T07:00:00.000001-05:00"};
const starts = [
  row,
  {...row,time:"2026-11-01T12:00:00.000002Z"},
  {...row,weeklyAt:"2026-10-30T12:00:00Z",time:"2026-11-02T12:00:00Z"},
  {...row,weeklyAt:data.built},
  {...row,time:preciseInstant(game.weeklyAt,24)},
  {...row,hidden:true,status:"Withheld"},
  {...row,status:"Absent"},
  {...row,status:"Board only",weeklyAt:null},
].map((r,i)=>({...r,id:String(i+1)}));
d.games=[];
d.audit={starts,matched:5,hidden:1};
const before=JSON.stringify(d);
for (const audit of [{starts:starts.slice(5),matched:0},{starts,matched:4}])
  assert.doesNotMatch(startTable(audit),/matchStale|matchExpiring/);
const html=startTable(d.audit);
assert.match(html,/value="matchStale"/);
assert.match(html,/value="matchExpiring"/);
const rows=starts.map(()=>({hidden:false,contains(){return false;}}));
const priority={options:["matchStale","matchExpiring"].map(value=>({value}))};
const fields={startPriority:priority,startPriorityHelp:{},startQuery:{value:""},startDate:{value:""},
  startStatus:{value:""},startFreshness:{value:""},startCount:{}};
document.getElementById=id=>fields[id];
document.querySelectorAll=()=>rows;
function shown(key,now=built) {
  priority.value=key;
  filterStarts([],preciseInstant(now));
  return rows.flatMap((tr,i)=>tr.hidden ? [] : [i]);
}
assert.deepEqual(shown("matchStale"),[2]);
assert.deepEqual(shown("matchExpiring"),[0,3]);
assert.deepEqual(shown("refreshDay"),[0,3,5,6,7]);
fields.startQuery.value="Event 2";
assert.deepEqual(shown("matchExpiring","2026-10-31T12:00:00.000002Z"),[1]);
assert.match(priority.options[1].textContent,/[(]3[)]$/);
fields.startQuery.value="";
assert.deepEqual(shown("matchStale",preciseInstant(game.weeklyAt,24)),[2]);
const later="2026-11-01T10:00:00.000002Z";
assert.deepEqual(shown("matchStale",later),[0,1,2]);
assert.deepEqual(shown("matchExpiring",later),[3]);
assert.match(fields.startPriorityHelp.textContent,/Stale now.*weekly file alone \(3\), board alone \(0\), both files \(0\)/);
const boardOld="2026-11-01T11:00:00.000002Z";
assert.deepEqual(shown("matchStale",boardOld),[0,1,2,3]);
assert.deepEqual(shown("matchExpiring",boardOld),[]);
assert.match(fields.startPriorityHelp.textContent,/Stale now.*weekly file alone \(0\), board alone \(1\), both files \(3\)/);
assert.deepEqual(shown("matchStale",row.time),[1,2]);
assert.deepEqual(shown("matchStale",starts[2].time),[]);
assert.equal(JSON.stringify(d),before);
""")

    def test_matched_limit_tracks_the_next_file_across_dst_and_ties(self):
        self.run_script(r"""
const row={status:"Shown",hidden:false,weeklyAt:game.weeklyAt,time:game.time,away:"A",home:"B"};
const starts=[
  {...row,weeklyAt:built}, // Board reaches 24 hours first.
  {...row,time:"2026-11-02T15:00Z"},
  {...row,weeklyAt:"2026-10-31T06:00:00.000001-04:00"},
  {...row,time:preciseInstant(row.weeklyAt,24)}, // At limit at kickoff.
  {...row,weeklyAt:d.generated}, // Both together.
  {...row,weeklyAt:preciseInstant(built,-25)},
  {...row,status:"Withheld",hidden:true,weeklyAt:preciseInstant(built,-23)},
  {...row,status:"Board only",weeklyAt:null},
].map((r,i)=>({...r,id:String(i+1)}));
d.audit={starts,matched:6,hidden:1};
d.games=[];
const before=JSON.stringify(d);
assert.match(startTable(d.audit),/value="matchLimit"/);
const rows=starts.map(()=>({hidden:false,contains(){return false;}}));
const priority={value:"matchLimit",options:[{value:"matchLimit"},{value:"matchStale"}]};
const fields={startPriority:priority,startPriorityHelp:{},startQuery:{value:""},startDate:{value:""},
  startStatus:{value:""},startFreshness:{value:""},startCount:{}};
document.getElementById=id=>fields[id];
document.querySelectorAll=()=>rows;
function shown(now){
  filterStarts([],preciseInstant(now));
  return rows.flatMap((r,i)=>r.hidden?[]:[i]);
}
assert.deepEqual(shown(built),[1,2]);
assert.match(fields.startPriorityHelp.textContent,/Next 24-hour limit for matches · weekly file .*5:00 AM ET.*10:00:00.000001 UTC.*2 affected.*First affected kickoff.*12:00:00 UTC/);
fields.startQuery.value="Event 2";
assert.deepEqual(shown(preciseInstant(row.weeklyAt,24)),[1]);
assert.match(priority.options[0].textContent,/[(]2[)]$/);
fields.startQuery.value="";
assert.deepEqual(shown("2026-11-01T10:00:00.000002Z"),[0,4]);
assert.match(fields.startPriorityHelp.textContent,/board and weekly file.*11:00:00.000001 UTC/);
assert.match(priority.options[1].textContent,/[(]3[)]$/);
assert.deepEqual(shown(preciseInstant(d.generated,24)),[0,4]);
assert.deepEqual(shown("2026-11-01T11:00:00.000002Z"),[]);
priority.value="matchStale";
assert.deepEqual(shown(game.time),[1]);
assert.deepEqual(shown(starts[1].time),[]);
assert.equal(JSON.stringify(d),before);
""")

    def test_matched_limit_shortcuts_handle_edits_focus_and_clock_changes(self):
        self.run_script(r"""
const row={...game,status:"Shown",hidden:false,away:"A",home:"B"};
d.audit={starts:[row,{...row,id:"TWO",weeklyAt:built}],expected:2,matched:2,hidden:0};
d.games=[];
let now=built;
reviewClock=()=>now;
const button=id=>({id,hidden:true,dataset:{},focus(){document.activeElement=this;}});
const next=button("browseMatchLimit"), old=button("browseStaleMatches"), all=button("browseStarts");
const fields={browseMatchLimit:next,browseStaleMatches:old,browseStarts:all,
  weeklyAge:{classList:{toggle(){}}},scheduleStarts:{},startPriorityHelp:{},startCount:{},
  startPriority:{value:"",options:[{value:"matchLimit"},{value:"matchStale"}]},
  startQuery:{value:"old search"},startDate:{value:"old date"},onlyMissing:{checked:true},
  startStatus:{value:"Absent"},startFreshness:{value:"old",options:[]}};
fields.startPriority.focus=()=>document.activeElement=fields.startPriority;
const rows=[0,1].map(()=>({hidden:false,contains(){return false;}}));
document.getElementById=id=>fields[id];
document.querySelectorAll=q=>q==="#scheduleStarts tbody tr"?rows:[];
configure=()=>startTable(d.audit);
const click=b=>handlers.click({target:{closest:()=>b}});
updateMatchShortcuts(now);
assert.equal(old.hidden,true);
assert.equal(next.hidden,false);
assert.match(next.textContent,/weekly file.*Review matches [(]1[)]/);
dirty=true;
save=()=>false;
click(next);
assert.equal(page,"Board");
assert.equal(fields.startQuery.value,"old search");
dirty=false;
click(next);
assert.equal(page,"Health");
assert.equal(fields.scheduleStarts.open,true);
assert.equal(fields.startPriority.value,"matchLimit");
assert.equal(document.activeElement,fields.startPriority);
assert.deepEqual(rows.map(r=>r.hidden),[false,true]);
assert.equal(fields.onlyMissing.checked,false);
assert.equal(fields.startDate.value+fields.startQuery.value+fields.startStatus.value+fields.startFreshness.value,"");
page="Board";
// The button still shows the earlier group as its limit passes between ticks.
now="2026-11-01T10:00:00.000002000Z";
click(next);
assert.equal(fields.startPriority.value,"matchStale");
assert.deepEqual(rows.map(r=>r.hidden),[false,true]);
page="Board";
updateMatchShortcuts(now);
assert.match(next.textContent,/board.*Review matches [(]1[)]/);
assert.match(old.textContent,/Review stale matches [(]1[)]/);
next.focus();
now="2026-11-01T11:00:00.000002000Z";
updateMatchShortcuts(now);
assert.equal(document.activeElement,old);
assert.equal(next.hidden,true);
click(old);
assert.deepEqual(rows.map(r=>r.hidden),[false,false]);
assert.equal(document.activeElement,fields.startPriority);
page="Board";
old.focus();
now=preciseInstant(game.time);
updateMatchShortcuts(now);
assert.equal(old.hidden,true);
assert.equal(document.activeElement,all);
""")

    def test_next_refresh_entry_moves_into_day_at_exact_instant(self):
        self.run_script(r"""
const row={away:"A",home:"B",hidden:false,status:"Shown",reason:"Example",
  weeklyAt:game.weeklyAt,time:"2026-11-01T12:00:00.000002Z"};
const starts=[
  {...row,status:"Absent",time:"2026-11-01T12:00:00.000003Z"},
  {...row,status:"Board only",weeklyAt:null,time:"2026-11-01T07:00:00.000002-05:00"},
  {...row,status:"Withheld",hidden:true},
  row,
  {...row,time:"2026-11-01T12:00:00.000001Z"},
].map((r,i)=>({...r,id:String(i+1)}));
d.games=[];
d.audit={starts,matched:2,hidden:1,inventory:{weeks:[0,2,10].map(week=>({week,updated:game.weeklyAt}))}};
d.weeklyV1=starts.filter(r=>r.weeklyAt).map(r=>[r.id,r.id==="3"?10:r.id==="1"?2:0,"A","B",r.time,null]);
const original=JSON.stringify(d);
const html=startTable(d.audit);
assert.match(html, /value="refreshEntry"/);
assert.match(html, /A file generated before the entry time/);
assert.doesNotMatch(startTable({starts:[starts[4]],matched:1}), /value="refreshEntry"/);
const priority={value:"refreshEntry",options:["refreshEntry","refreshDay"].map(value=>({value})),
  focus(){document.activeElement=this;}};
const fields={startPriority:priority,startPriorityHelp:{},startQuery:{value:""},startDate:{value:""},
  startRefreshWindows:{set innerHTML(markup){this.textContent=markup.replace(/<\/?li>/g,"");}},
  startRefreshFiles:{parentElement:{}},startStatus:{value:""},startFreshness:{value:""},startCount:{}};
const rows=starts.map(()=>({hidden:false,contains(el){return el===this;}}));
document.getElementById=id=>fields[id];
document.querySelectorAll=q=>q==="#scheduleStarts tbody tr"?rows:[];
function shown(now=built){
  filterStarts([],preciseInstant(now));
  return rows.flatMap((tr,i)=>tr.hidden?[]:[i]);
}
assert.deepEqual(shown(),[1,2,3]);
assert.match(fields.startPriorityHelp.textContent,/Next entry into 24h refresh plan.*8:00 AM ET.*12:00:00.000002 UTC.*7:00 AM ET.*Board \(2\), Week 0 \(1\), Week 10 \(1\)/);
assert.doesNotMatch(fields.startRefreshFiles.textContent,/Week 10/);
fields.startQuery.value="Event 3";
assert.deepEqual(shown(),[2]);
assert.match(html,/<ul id="startRefreshWindows"/);
assert.match(fields.startRefreshWindows.textContent,/Board · 3 starts.*1 in next 24h.*12:00:00.000002 UTC.*12:00:00.000001 UTC/);
assert.match(fields.startRefreshWindows.textContent,/Week 0 · 2 starts.*1 in next 24h/);
assert.match(fields.startRefreshWindows.textContent,/Week 10 · 1 start.*0 in next 24h/);
assert.match(priority.options[0].textContent,/\(3\)/);
document.activeElement=rows[2];
const entered="2026-10-31T12:00:00.000002Z";
assert.deepEqual(shown(entered),[]);
assert.equal(document.activeElement,priority);
fields.startQuery.value="";
assert.deepEqual(shown(entered),[0]);
assert.match(fields.startPriorityHelp.textContent,/Next entry into 24h refresh plan.*12:00:00.000003 UTC.*Week 2 \(1\)/);
assert.match(fields.startRefreshFiles.textContent,/Week 10/);
assert.doesNotMatch(fields.startRefreshWindows.textContent,/Board|Week 0|Week 10/);
assert.match(fields.startRefreshWindows.textContent,/Week 2 · 1 start/);
priority.value="refreshDay";
assert.deepEqual(shown(entered),[1,2,3,4]);
priority.value="refreshEntry";
assert.deepEqual(shown("2026-10-31T12:00:00.000003Z"),[]);
assert.match(fields.startRefreshWindows.textContent,/No later/);
assert.doesNotMatch(fields.startPriorityHelp.textContent,/Next entry into 24h refresh plan/);
assert.deepEqual(shown(),[1,2,3]);
assert.equal(JSON.stringify(d),original);
d.weeklyV1.push(d.weeklyV1[1]);
startTable(d.audit);
assert.deepEqual(shown(),[1,2,3]);
assert.match(fields.startPriorityHelp.textContent,/Check weekly file assignments/);
assert.doesNotMatch(fields.startPriorityHelp.textContent,/Week 10/);
assert.match(fields.startRefreshWindows.textContent,/Check weekly file assignments/);
""")

    def test_later_refresh_score_checks_move_to_daily_plan_and_preserve_deadline(self):
        self.run_script(r"""
league="cfb";
data.built="2026-10-31T12:00:00.000001+00:00";
const updated="2026-10-31T09:00:00+00:00";
const times=["2026-10-31T12:00:00+00:00","2026-10-31T13:00:00+00:00","2026-11-01T02:00:00+00:00",
  "2026-11-01T02:00:00+00:00","2026-11-01T03:59:59.999999+00:00","2026-11-01T04:00:00+00:00",
  "2026-11-01T04:00:00+00:00","2026-11-01T04:00:00.000001+00:00",
  "2026-11-01T10:00:00+00:00","2026-11-01T18:00:00+00:00"];
d.weeklyV1=times.map((time,i)=>[String(i),0,"A","B",time,null]);
const starts=times.slice(1).map((time,i)=>({id:String(i+1),time,weeklyAt:updated,away:"A",home:"B",
  status:"Absent",reason:"Unresolved teams",hidden:true}));
d.games=d.weeklyListings=[];
d.evaluation={finals:0};
d.audit={starts,weeklyCount:10,verified:0,overdue:0,matched:0,hidden:9,
  inventory:{weeks:[{week:0,games:10,missing:10,overdue:0,unverified:0,verified:0,updated}]}};
const original=JSON.stringify(d);
const fields={startPriority:{value:"",options:[]},startPriorityHelp:{},
  startRefreshFiles:{parentElement:{}},startRefreshWindows:{},startQuery:{value:"none"},
  startDate:{value:""},startStatus:{value:""},startFreshness:{value:""},startCount:{}};
document.getElementById=id=>fields[id];
document.querySelectorAll=()=>[];
startTable(d.audit);
const plan=at=>{
  filterStarts([],preciseInstant(at));
  return fields.startRefreshWindows.innerHTML;
};
const initial=plan(built);
assert.match(initial,/4 score checks after the schedule minimum.*19:00:00 UTC.*09:59:59.999999 UTC.*10:00:00 UTC/);
assert.match(initial,/2 due at the deadline.*separate score review/);
assert.equal(plan("2026-10-31T17:59:59.999999Z"),initial);
assert.match(plan("2026-10-31T18:00:00Z"),/No later/);
assert.match(fields.startRefreshFiles.textContent,/Combined file window.*09:59:59.999999 UTC/);
assert.equal(plan(built),initial);
assert.equal(JSON.stringify(d),original);
d.audit.inventory.weeks[0].missing--;
startTable(d.audit);
assert.doesNotMatch(plan(built),/score checks after|due at the deadline/);
""")

    def test_later_refresh_keeps_deadline_only_checks_separate(self):
        self.run_script(r"""
const minimum=preciseInstant(built,12), first=preciseInstant(built,30);
const checks=[{due:minimum,count:3},{due:first,count:1},{due:preciseInstant(first,1),count:2}];
const note=laterScoreWindow(checks,minimum,first);
assert.match(note,/Score check · 1 due at the deadline. Plan a separate score review/);
assert.doesNotMatch(note,/generated at or after/);
assert.equal(laterScoreWindow(checks,minimum,preciseInstant(first,-1)),"");
""")

    def test_refresh_window_split_balances_remaining_time_and_rechecks_scores(self):
        self.run_script(r"""
const at=h=>preciseInstant(built,h);
const times=[25,28,28,45,45,48].map(at);
assert.equal(refreshSplit(times,built),3);
assert.equal(refreshSplit([at(25),at(25)],built),null);
assert.equal(refreshSplit([at(25),at(31),at(37)],built),2);
const almost=[at(25),preciseInstant("2026-11-01T19:00:00.000002Z"),at(37)];
assert.equal(refreshSplit(almost,built),1);
assert.equal(refreshSplit(almost,at(23)),2);
const starts=times.map(time=>({time})), indexes=[5,4,3,2,1,0];
const files=[{key:0,source:"Week 0",indexes},{key:-1,source:"Board",indexes}];
const checks=[{due:at(25),count:2},{due:at(31),count:1},
  {due:preciseInstant("2026-11-02T09:00:00Z"),count:1},{due:at(45),count:1},{due:at(46),count:1}];
scheduleGroups.set(starts,{checks:new Map([[0,checks]])});
const before=JSON.stringify({starts,files,checks});
const [boardLine,weekLine]=refreshWindowText(starts,files,built).split("\n\n");
for(const line of [boardLine,weekLine]){
  assert.ok(line.includes("first 3") && line.includes("remaining 3"));
  for(const h of [4,25,24,45]) assert.ok(line.includes(bookUTC(at(h))));
}
assert.doesNotMatch(boardLine,/score check/i);
assert.match(weekLine,/4 score checks between deadlines.*09:00:00 UTC.*1 due at the second deadline/);
assert.equal(JSON.stringify({starts,files,checks}),before);
""")

    def test_refresh_windows_use_elapsed_hours_and_regroup_after_kickoff(self):
        self.run_script(r"""
const starts = ["2026-11-01T09:00:00-05:00","2026-10-31T10:00:00-04:00",
  "2026-11-01T08:59:59.999999-05:00","2026-11-01T14:00:00Z"].map(time=>({time}));
const files = [{key:0,source:"Week 0",indexes:[0,1,2,3]}];
const original=JSON.stringify({starts,files});
const text=refreshWindowText(starts,files,built);
assert.equal(text.split("\n\n").length,2);
assert.match(text.split("\n\n")[0],/first 1 .*remaining 1,.*before.*13:59:59.999999 UTC/s);
assert.doesNotMatch(text.split("\n\n")[1],/Split schedule/);
const tied=[{...files[0],indexes:[1,0,2,3,4]}];
assert.match(refreshWindowText([...starts,{...starts[1]}],tied,built),/first 2 .*remaining 1,.*before/s);
assert.match(text,/Week 0 · 2 starts.*1 in next 24h.*13:59:59.999999 UTC.*14:00:00 UTC/);
assert.match(text,/Week 0 · 2 starts.*0 in next 24h.*10-31 14:00:00 UTC.*11-01 14:00:00 UTC/);
assert.match(refreshWindowText(starts,files,preciseInstant("2026-10-31T13:59:59.999999Z")),/2 starts.*0 in next 24h/);
assert.match(refreshWindowText(starts,files,preciseInstant(starts[1].time)),/No later/);
assert.equal(JSON.stringify({starts,files}),original);
""")

    def test_refresh_file_priorities_share_counts_and_keep_week_zero_across_dst(self):
        self.run_script(r"""
const row={away:"A",home:"B",hidden:false,status:"Shown",reason:"Example",
  weeklyAt:game.weeklyAt,time:"2026-11-01T07:00:00.000001-05:00"};
const starts=[
  row, // Both files
  {...row,weeklyAt:data.built}, // Board alone
  {...row,status:"Board only",weeklyAt:null},
  {...row,status:"Withheld",hidden:true,time:"2026-11-01T10:30:00Z"},
  {...row,status:"Absent",time:"2026-11-01T12:00:00.000002Z"},
  {...row,time:"2026-11-01T10:00:00.000001Z"}, // Exactly 24h old at kickoff
].map((r,i)=>({...r,id:String(i+1)}));
d.games=[];
d.audit={starts,matched:3,hidden:1,expected:5,
  inventory:{weeks:[{week:0,updated:game.weeklyAt},{week:1,updated:data.built},{week:2,updated:game.weeklyAt}]}};
d.weeklyV1=starts.filter(r=>r.weeklyAt).map(r=>[r.id,r.id==="5"?2:r.id==="2"?1:0,"A","B",r.time,null]);
const original=JSON.stringify(d);
const html=startTable(d.audit);
assert.match(html,/Files needed in next 24 hours.*refreshBoard.*refreshWeek0.*refreshWeek2/);
assert.doesNotMatch(html,/refreshWeek1"/);
const priority={value:"refreshDay",options:["refreshDay","refreshBoard","refreshWeek0","refreshWeek2"]
  .map(value=>({value})),focus(){document.activeElement=this;}};
const fields={startPriority:priority,startPriorityHelp:{},startQuery:{value:""},startDate:{value:""},
  startRefreshFiles:{parentElement:{}}, startStatus:{value:""},startFreshness:{value:""},startCount:{}};
const rows=starts.map(()=>({hidden:false,contains(el){return el===this;}}));
document.getElementById=id=>fields[id];
document.querySelectorAll=q=>q==="#scheduleStarts tbody tr"?rows:[];
function shown(key,now=built){
  priority.value=key;
  filterStarts([],preciseInstant(now));
  return rows.flatMap((tr,i)=>tr.hidden?[]:[i]);
}
assert.deepEqual(shown("refreshDay"),[0,1,2,3]);
assert.deepEqual(shown("refreshBoard"),[0,1,2]);
assert.deepEqual(shown("refreshWeek0"),[0,3]);
assert.deepEqual(shown("refreshWeek2"),[]);
fields.startQuery.value="Event 4";
assert.deepEqual(shown("refreshWeek0"),[3]);
assert.match(priority.options[2].textContent,/Week 0.*[(]2[)]/);
assert.match(fields.startRefreshFiles.textContent,/Week 0 · 2 starts.*\nBoard · 3 starts/);
document.activeElement=rows[3];
assert.deepEqual(shown("refreshWeek0",starts[3].time),[]);
assert.equal(document.activeElement,priority);
assert.match(priority.options[2].textContent,/Week 0.*[(]1[)]/);
fields.startQuery.value="";
assert.deepEqual(shown("refreshWeek2","2026-10-31T12:00:00.000002Z"),[4]);
assert.deepEqual(shown("refreshBoard",row.time),[]);
assert.deepEqual(shown("refreshWeek0",row.time),[]);
assert.deepEqual(shown("refreshWeek2",row.time),[4]);
assert.deepEqual(shown("refreshWeek2",starts[4].time),[]);
assert.ok(fields.startRefreshFiles.parentElement.hidden);
assert.equal(JSON.stringify(d),original);
// A mismatched current week cannot be linked from the plan.
d.weeklyV1.find(r=>r[0]==="5")[2]="X";
assert.doesNotMatch(startTable(d.audit),/refreshWeek2/);
priority.options=priority.options.filter(o=>o.value!=="refreshWeek2");
shown("refreshDay",row.time);
assert.match(fields.startRefreshFiles.textContent,/Check weekly file assignments/);
""")

    def test_refresh_day_shortcut_opens_all_sources_and_rechecks_before_navigation(self):
        self.run_script(r"""
const row={...game,away:"A",home:"B",hidden:false,status:"Shown"};
const starts=[row,{...row,id:"two",status:"Withheld",hidden:true},
  {...row,id:"three",status:"Board only",weeklyAt:null},
  {...row,id:"four",time:"2026-11-01T12:00:00.000002Z"}];
d.games=[];
d.audit={starts,matched:2,expected:3,hidden:1};
let now=built;
reviewClock=()=>now;
const button=id=>({id,hidden:true,dataset:{},focus(){document.activeElement=this;}});
const dayButton=button("browseRefreshDay"), all=button("browseStarts");
const fields={browseRefreshDay:dayButton,browseStarts:all,weeklyAge:{classList:{toggle(){}}},
  scheduleStarts:{},startPriorityHelp:{},startCount:{},startPriority:{value:"",options:[{value:"refreshDay"}]},
  startQuery:{value:"old search"},startDate:{value:"old date"},onlyMissing:{checked:true},
  startStatus:{value:"Absent"},startFreshness:{value:"old",options:[]}};
fields.startPriority.focus=()=>document.activeElement=fields.startPriority;
const rows=starts.map(()=>({hidden:false,contains(){return false;}}));
document.getElementById=id=>fields[id];
document.querySelectorAll=q=>q==="#scheduleStarts tbody tr"?rows:[];
configure=()=>startTable(d.audit);
const click=b=>handlers.click({target:{closest:()=>b}});
updateMatchShortcuts(now);
assert.equal(dayButton.hidden,false);
assert.match(dayButton.textContent,/next 24h.*[(]3[)]/);
dirty=true;
save=()=>false;
click(dayButton);
assert.equal(page,"Board");
assert.equal(fields.startQuery.value,"old search");
dirty=false;
click(dayButton);
assert.equal(page,"Health");
assert.ok(fields.scheduleStarts.open);
assert.equal(fields.startPriority.value,"refreshDay");
assert.equal(document.activeElement,fields.startPriority);
assert.deepEqual(rows.map(r=>r.hidden),[false,false,false,true]);
page="Board";
now=preciseInstant(starts[0].time);
updateMatchShortcuts(now);
assert.match(dayButton.textContent,/[(]1[)]/);
dayButton.focus();
now=preciseInstant(starts[3].time);
click(dayButton);
assert.equal(page,"Board");
assert.ok(dayButton.hidden);
assert.equal(document.activeElement,all);
// Even without matched starts a board-only kickoff can require a refresh.
d.audit={starts:[starts[2]],matched:0,expected:0,hidden:0};
updateMatchShortcuts(built);
assert.equal(dayButton.hidden,false);
assert.match(dayButton.textContent,/[(]1[)]/);
""")

    def test_refresh_files_follow_the_whole_day_across_dst_before_filters(self):
        self.run_script(r"""
const row = {away:"A", home:"B", hidden:false, status:"Shown", reason:"Example",
  weeklyAt:game.weeklyAt, time:"2026-11-01T07:00:00.000001-05:00"};
const starts = [
  row,
  {...row, hidden:true, status:"Withheld", time:"2026-11-01T10:30:00Z"},
  {...row, status:"Board only", weeklyAt:null},
  {...row, status:"Absent", time:"2026-11-01T12:00:00.000002Z"},
].map((r,i)=>({...r,id:String(i+1)}));
d.games=[];
d.audit={starts, matched:1, hidden:1,
  inventory:{weeks:[{week:0,updated:game.weeklyAt},{week:2,updated:game.weeklyAt}]}};
d.weeklyV1=starts.filter(r=>r.weeklyAt).map(r=>[r.id,r.id==="4"?2:0,"A","B",r.time,null]);
const original=JSON.stringify(d);
assert.match(startTable(d.audit), /id="startRefreshFiles"/);
const fields={startPriority:{value:"refreshDay",options:[]},startPriorityHelp:{},
  startRefreshFiles:{parentElement:{}}, startQuery:{value:"no results"}, startDate:{value:""},
  startStatus:{value:""}, startFreshness:{value:""}, startCount:{}};
document.getElementById=id=>fields[id];
document.querySelectorAll=()=>[];
function lines(now) {
  filterStarts([],preciseInstant(now));
  return fields.startRefreshFiles.textContent.split("\n").filter(Boolean);
}
const first=lines(built);
assert.equal(fields.startRefreshFiles.parentElement.hidden,false);
assert.equal(first.length,2);
assert.match(first[0],/^Week 0 .*2 starts.*5:30 AM ET.*10:30:00 UTC.*2026-10-31 12:00:00.000001 UTC/);
assert.match(first[1],/^Board .*2 starts.*7:00 AM ET.*12:00:00.000001 UTC.*2026-10-31 12:00:00.000001 UTC/);
d.audit.boardCommittedAt = "2026-10-31T12:00:00Z";
assert.deepEqual(lines(built), first);
d.audit.boardCommittedAt = data.built;
assert.match(lines(built)[1], /Repository updated.*11:00:00.000001 UTC.*predates/);
assert.equal(lines(built)[0], first[0]);
delete d.audit.boardCommittedAt;
const advanced=lines("2026-11-01T10:30:00Z");
assert.equal(advanced.length,3);
assert.match(advanced[0],/^Board .*2 starts/);
assert.match(advanced[1],/^Week 0 .*1 start /);
assert.match(advanced[2],/^Week 2 .*1 start .*12:00:00.000002 UTC/);
assert.equal(lines(row.time).length,1);
assert.deepEqual(lines(starts[3].time),[]);
assert.equal(fields.startRefreshFiles.parentElement.hidden,true);
assert.equal(JSON.stringify(d),original);
""")

    def test_unmatched_kickoffs_advance_across_dst_without_changing_the_audit(self):
        self.run_script(r"""
const row = {away:"A",home:"B",hidden:false,status:"Absent",reason:"Schedule only",
  time:"2026-11-01T12:00:00.000001Z",weeklyAt:data.built};
const starts = [
  {...row,time:"2026-11-01T12:00:00.000002Z",hidden:true},
  {...row,status:"Shown",time:"2026-10-31T14:00Z"},
  row,
  {...row,status:"Withheld",hidden:true},
  {...row,status:"Board only",time:"2026-11-01T07:00:00.000001-05:00",weeklyAt:null},
].map((r,i)=>({...r,id:String(i+1)}));
d.games = [];
d.audit = {starts, matched:1, hidden:2};
const before = JSON.stringify(d);
assert.match(startTable(d.audit), /id="startPriority" aria-describedby="startPriorityHelp"/);
assert.doesNotMatch(startTable({starts:[starts[1]],matched:1}), /startPriority/);
const rows = starts.map(()=>({hidden:false,contains(el){return el===this;}}));
const priority = {value:"next",options:["","upcoming","next","day"].map(value=>({value})),
  focus(){document.activeElement=this;}};
const fields = {startPriority:priority,startPriorityHelp:{},startQuery:{value:""},startDate:{value:""},
  startStatus:{value:""},startFreshness:{value:""},startCount:{},onlyMissing:{checked:false}};
document.getElementById = id=>fields[id];
document.querySelectorAll = () => rows;
const shown = (now=built) => {
  filterStarts(["recent","recent","recent","recent","unlisted"],now);
  return rows.flatMap((tr,i)=>tr.hidden ? [] : [i]);
};
assert.deepEqual(shown(),[2,3,4]);
assert.match(fields.startPriorityHelp.textContent,/7:00 AM ET.*12:00:00.000001 UTC/);
assert.match(fields.startPriorityHelp.textContent,/1 schedule only, 1 hidden, 1 board only/);
assert.match(priority.options[1].textContent,/[(]4[)]/);
priority.value="day";
assert.deepEqual(shown(),[2,3,4]);
assert.deepEqual(shown(preciseInstant("2026-10-31T12:00:00.000002Z")),[0,2,3,4]);
fields.onlyMissing.checked=true;
assert.deepEqual(shown(),[3]);
fields.onlyMissing.checked=false;
fields.startQuery.value="Event 5";
assert.deepEqual(shown(),[4]);
fields.startFreshness.value="recent";
assert.deepEqual(shown(),[]);
fields.startFreshness.value=fields.startQuery.value="";
priority.value="next";
document.activeElement=rows[2];
assert.deepEqual(shown(preciseInstant(row.time)),[0]);
assert.equal(document.activeElement,priority);
assert.deepEqual(shown(preciseInstant(starts[0].time)),[]);
assert.match(fields.startPriorityHelp.textContent,/No upcoming unmatched/);
assert.equal(priority.value,"next");
priority.value="";
assert.deepEqual(shown(preciseInstant(starts[0].time)),[0,1,2,3,4]);
assert.equal(JSON.stringify(d),before);
""")

    def test_unmatched_age_uses_only_the_listing_source_at_build_and_kickoff(self):
        self.run_script(r"""
const row = {away:"A",home:"B",hidden:false,status:"Absent",reason:"Schedule only",
  weeklyAt:data.built,time:"2026-11-01T07:00:00.000001-05:00"};
const starts = [row,
  {...row,hidden:true,status:"Withheld",weeklyAt:"2026-10-30T12:00:00Z"},
  {...row,hidden:true,time:"2026-11-01T12:00:00.000002Z"},
  {...row,status:"Board only",weeklyAt:null},
  {...row,weeklyAt:"2026-10-30T12:00:00.000001Z"},
].map((r,i)=>({...r,id:String(i+1)}));
d.audit = {starts,matched:0,hidden:2};
d.games = [];
const before = JSON.stringify(d);
const html = startTable(d.audit);
assert.match(html,/Unmatched starts by file age/);
assert.match(html,/Weekly file · Within 24h at kickoff/);
assert.match(html,/Board · Expires before kickoff<br>24-hour limit · 2026-11-01 11:00:00[.]000001 UTC/);
assert.match(html,/Weekly file · Expires before kickoff<br>24-hour limit · 2026-11-01 12:00:00[.]000001 UTC/);
assert.match(html,/Weekly file · Over 24h at build/);
assert.match(html,/value="gap-expiring">Expires before kickoff [(]3[)]/);
assert.doesNotMatch(html,/matched-recent">Both/);
const rows = starts.map(()=>({contains:()=>false,hidden:false}));
const fields = {startQuery:{value:""},startDate:{value:""},startStatus:{value:""},
  startFreshness:{value:""},onlyMissing:{checked:false},startCount:{}};
document.getElementById = id=>fields[id];
document.querySelectorAll = () => rows;
const shown = status => {
  fields.startStatus.value=status;
  filterStarts(["old","old","old","unlisted","old"],built);
  return rows.flatMap((tr,i)=>tr.hidden ? [] : [i]);
};
assert.deepEqual(shown("gap-recent"),[0]);
assert.deepEqual(shown("gap-stale"),[1]);
assert.deepEqual(shown("gap-expiring"),[2,3,4]);
fields.onlyMissing.checked=true;
assert.deepEqual(shown("gap-expiring"),[2]);
fields.onlyMissing.checked=false;
fields.startFreshness.value="unlisted";
assert.deepEqual(shown("gap-expiring"),[3]);
Date.now=()=>Date.parse("2026-11-03T12:00Z");
assert.equal(startTable(d.audit),html);
assert.equal(JSON.stringify(d),before);
assert.doesNotMatch(startTable({starts:[{...starts[0],weeklyAt:null}],matched:0}),/gap-recent|gap-stale|gap-expiring/);
""")

    def test_kickoff_priority_returns_from_card_and_clears_after_kickoff(self):
        self.run_script("""
d.games = [{...game,matched:false,weeklyAt:null,codes:["A","B"]}];
d.audit = {starts:[{...d.games[0],hidden:false,status:"Board only"}],expected:0,matched:0};
startTable(d.audit);
let now = built;
const tr = {hidden:false,contains:()=>false};
const link = {closest:()=>tr,focus(){document.activeElement=this;}};
const scroll = {querySelector:()=>link,scrollTo(){}};
const fields = {scheduleStarts:{querySelector:()=>scroll},startPriorityHelp:{},
  startPriority:{id:"startPriority",value:"",options:[{value:"next"},{value:"refreshNext"}]},
  startQuery:{value:"Event ONE"},startDate:{value:""},startStatus:{value:""},
  startFreshness:{value:"",options:[]},startCount:{},match:{scrollIntoView(){}},
  weeklyAge:{classList:{toggle(){}}}};
for (const field of Object.values(fields)) field.focus = ()=>document.activeElement=field;
document.getElementById = id=>fields[id];
document.querySelectorAll = selector=>selector==="#scheduleStarts tbody tr"?[tr]:[];
reviewClock = ()=>now;
configure = ()=>{fields.startPriority.value=fields.startStatus.value="";};
for (const key of ["next","refreshNext"]) {
  now = built;
  fields.startQuery.value="Event ONE";
  fields.startStatus.value="gap-expiring";
  fields.startPriority.value=key;
  handlers.change({target:fields.startPriority});
  assert.equal(fields.startPriority.options[0].textContent,"Next unmatched kickoff (1)");
  assert.equal(fields.startPriority.options[1].textContent,"Next kickoff needing refresh (1)");
  openStart(0);
  returnToStarts();
  assert.equal(fields.startPriority.value,key);
  assert.equal(fields.startQuery.value,"Event ONE");
  assert.equal(fields.startStatus.value,"gap-expiring");
  assert.equal(document.activeElement,link);
  openStart(0);
  now = preciseInstant(game.time);
  returnToStarts();
  assert.equal(fields.startPriority.value,key);
  assert.equal(document.activeElement,fields.startPriority);
  assert.equal(tr.hidden,true);
  showStarts();
  assert.equal(fields.startPriority.value,"");
  assert.equal(tr.hidden,false);
  assert.equal(document.activeElement,fields.startQuery);
}
""")

    def test_matched_sources_split_at_build_and_kickoff_without_device_drift(self):
        self.run_script(r"""
const row = {away:"A", home:"B", hidden:false, status:"Shown", reason:"Teams and kickoff agree",
  time:"2026-11-01T11:00:00.000001Z", weeklyAt:data.built};
const late = "2026-11-01T11:00:00.000002Z";
const older = "2026-10-30T12:00:00Z";
const starts = [row, {...row, weeklyAt:"2026-10-30T12:00:00.000001Z"}, {...row, time:late},
  {...row, time:late, weeklyAt:older}, {...row, status:"Absent"},
  {...row, status:"Withheld", hidden:true}, {...row, status:"Board only", weeklyAt:null}]
  .map((r,i)=>({...r,id:String(i+1)}));
d.games = [];
d.audit = {starts, matched:4, hidden:1};
const html = startTable(d.audit);
assert.match(html, /3 of 4 matches had both files within 24 hours at build/);
assert.match(html, /1 of 4 would meet that limit at kickoff/);
assert.equal(html.match(/At kickoff if unchanged/g).length, 4);
assert.match(html, /At kickoff if unchanged · Only board over 24h/);
for (const key of ["recent","weekly","board","both"])
  assert.match(html, new RegExp('value="matched-'+key+'">[^<]+[(]1[)]'));
const rows = starts.map(()=>({contains:()=>false,hidden:false}));
const fields = {startQuery:{value:""},startDate:{value:""},startStatus:{value:"Shown"},
  startFreshness:{value:""},startCount:{}};
document.getElementById = id=>fields[id];
document.querySelectorAll = () => rows;
const shown = status => {
  fields.startStatus.value = status;
  filterStarts(["recent","recent","recent","old","recent","old","unlisted"], built);
  return rows.flatMap((tr,i)=>tr.hidden ? [] : [i]);
};
assert.deepEqual(shown("Shown"), [0,1,2,3]);
assert.deepEqual(shown("matched-both"), [3]);
assert.deepEqual(shown("matched-board"), [2]);
assert.deepEqual(shown("matched-weekly"), [1]);
assert.deepEqual(shown("matched-recent"), [0]);
fields.startFreshness.value = "old";
assert.deepEqual(shown("matched-board"), []);
fields.startQuery.value = "Event 4";
assert.deepEqual(shown("matched-both"), [3]);
Date.now = () => Date.parse("2026-11-03T12:00Z");
assert.equal(startTable(d.audit),html);
assert.doesNotMatch(startTable({starts:starts.slice(4), matched:0}), /matched-recent|of 0 matches/);
assert.doesNotMatch(startTable({...d.audit, matched:3}), /matched-recent|would meet/);
assert.doesNotMatch(startTable({starts:[{...starts[0],weeklyAt:null}],matched:1}), /matched-recent|would meet/);
d.generated = older;
assert.match(startTable(d.audit), /0 of 4 matches had both files/);
""")

    def test_different_ids_at_one_kickoff_stay_separate_through_filters(self):
        self.run_script(r"""
{
league="cfb";
const fields={search:{value:""}, date:{value:""}, scheduleSource:{value:""}, kickoffAge:{value:""}};
document.getElementById=id=>fields[id];
metrics=Array(12).fill("Metric");
d.teams={Alpha:Array(12).fill(1),Beta:Array(12).fill(2)};
d.history={Alpha:[],Beta:[]};
d.ratedAt=d.generated;
d.plays=0;
const card={...game,id:"10",matched:false,weeklyAt:null,codes:["A","B"]};
d.games=[card,{...card,id:"11",time:"2026-11-01T12:00:00.000001Z"}];
d.weeklyListings=[{...game,id:"1",matched:false,scheduleOnly:true,codes:card.codes}];
d.weeklyV1=[["1",0,"A","B",game.time,null],["2",3,"A","B",game.time,null]];
d.audit={starts:[],inventory:{weeks:[{week:0,updated:"2026-10-31T10:00:00+00:00"},
  {week:3,updated:"2026-10-31T10:00:00.000001+00:00"}]},
  idOverlaps:[{time:game.time,away:"A",home:"B",board:["10"],weekly:["1","2"]}]};
const original=JSON.stringify([d,notes]);
const panel=idOverlapPanel();
assert.match(panel,/Possible duplicate listings · 1/);
assert.match(panel,/Event 1 · Week 0/);
assert.match(panel,/Event 2 · Week 3/);
assert.match(panel,/10:00:00.000001 UTC/);
assert.match(panel,/Event 10/);
assert.doesNotMatch(panel,/Event 11/);
const all=board();
assert.match(all,/3 LISTINGS/);
assert.equal(all.match(/Check event IDs/g).length,2);
assert.match(all,/Event 1 · Check event IDs/);
assert.match(all,/Event 10 · Check event IDs/);
fields.scheduleSource.value="board";
fields.search.value="Event 10";
const single=board();
assert.match(single,/Board only · Event 10/);
assert.match(single,/Weekly · Event 1, Event 2/);
assert.doesNotMatch(single,/data-weekly-game/);
fields.scheduleSource.value="weekly";
fields.search.value="Event 1";
const weekly=board();
assert.match(weekly,/Board only · Event 10/);
assert.doesNotMatch(weekly,/id="save"|id="write"/);
assert.equal(selected,"1");
fields.scheduleSource.value="";
fields.search.value="Event 11";
assert.doesNotMatch(board(),/Check event IDs|Board only · Event 10/);
assert.equal(JSON.stringify([d,notes]),original);
d.audit.idOverlaps[0].away="<img>";
assert.doesNotMatch(idOverlapPanel(),/<img>/);
delete d.audit.idOverlaps;
assert.equal(idOverlapPanel(),"");
}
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

    def run_score_script(self, checks):
        self.run_script("""
const fields = {nextScoreCheck:{}, scoreReminder:{}, clearScoreQuery:{}, clearEarlyScoreQuery:{}};
document.getElementById = id => fields[id];
document.createElement = () => ({dataset:{}, parts:[], contains:()=>false, append(...parts) {this.parts.push(...parts);}});
function Option(textContent, value) { Object.assign(this, {textContent, value}); }
for (const prefix of ["score", "earlyScore"]) {
  const list = {rows:[], get childElementCount() { return this.rows.length; },
    replaceChildren(...rows) { this.rows = rows; }};
  const summary = {};
  fields[prefix+"Checks"] = {dataset:{}, contains:()=>false,
    querySelector:q=>q==="ol" ? list : summary, querySelectorAll:()=>list.rows};
  const label = {};
  fields[prefix+"Forecast"] = {id:prefix+"Forecast", value:"", options:[], closest:()=>label,
    replaceChildren(...options) {this.options=options;this.value=options[0]?.value||"";}};
  fields[prefix+"ForecastHelp"] = {};
  for (const suffix of ["Timing", "Archive", "Commit", "Data", "TimeHelp", "TimeMissing", "Query", "CheckCount"])
    fields[prefix+suffix] = {value:"", options:[], closest:()=>({}), add() {}, replaceChildren() {}};
  fields[prefix+"Data"].add = function(option) { this.options.push(option); };
  fields[prefix+"Data"].replaceChildren = function(...options) { this.options = options; };
  fields[prefix+"Commit"] = {value:"", options:[], closest:()=>({}),
    replaceChildren(...options) {this.options=options;},
    add(option) {this.options.push(option);}};
}
const picker = fields.earlyScoreWindow = {value:"next",
  options:checkWindows.map(([key])=>({value:key}))};
const ageLabel = {};
const agePicker = fields.earlyScoreAge = {id:"earlyScoreAge", value:"", closest:()=>ageLabel,
  options:["", "old", "expiring", "recent"].map(value=>({value}))};
const dueLabel = {};
const dueAge = fields.scoreAge = {id:"scoreAge", value:"", closest:()=>dueLabel,
  focus(){document.activeElement=this;},
  options:["", "old", "since", "recent"].map(value=>({value}))};
const dueRows = () => fields.scoreChecks.querySelectorAll("li");
const shownDue = () => dueRows().filter(item=>!item.hidden).map(item=>reminderRows.get(item).reminder.id);
const rows = () => fields.earlyScoreChecks.querySelectorAll("li");
const visible = () => rows().filter(item=>!item.hidden).map(item=>reminderRows.get(item).reminder.id);
const tick = time => updateScoreChecks(preciseInstant("2026-10-31T"+time+"Z"));
""" + checks)

    def test_frozen_week_moves_keep_both_clocks_and_score_evidence(self):
        self.run_script(r"""
{
league = "cfb";
data.built = "2026-10-31T12:00:00+00:00";
const earlier = "2026-10-31T10:00:00+00:00";
const cutoff = "2026-10-30T12:00:00+00:00", time = "2026-10-31T07:00:00+00:00";
const source = "2026-10-31T08:00:00+00:00", destination = "2026-10-31T09:00:00+00:00";
const later = "2026-10-31T09:00:00.000001+00:00";
function sample(current) {
  const weeklyV1 = [], audit = [], counts = {}, weeks = new Map();
  let graded = 0, verified = 0, finals = 0;
  const prior = [[31,14],[7,3],null,[3,7],[0,0],"unverified",[3,7],null,null,[7,0]];
  const now = [[34,14],[3,7],[7,0],null,[3,3],null,[3,7],"unverified",null,[7,0]];
  (current ? now : prior).forEach((score,i)=>{
    const id = String(i), changed = current && i===8;
    const week = i===9 ? 1 : current ? i+1 : 0;
    const updated = week===0 ? source : week===1 && !current ? later : destination;
    const away = i===7 ? "TBA" : "A"+id;
    weeklyV1.push([id,week,away,"B",changed?later:time,score]);
    const status = changed ? "Schedule changed" : !Array.isArray(score) ? "Unverified" :
      score[0]===score[1] ? "Tie" : "Graded";
    if (status==="Graded") graded++;
    else counts[status]=(counts[status]||0)+1;
    audit.push({id,time,away,home:"B",status,reason:"<img src=x>",weeklyAt:updated,overdue:false});
    if (!weeks.has(week)) weeks.set(week,{week,updated,games:0,verified:0,unverified:0,missing:0});
    const file = weeks.get(week);
    file.games++;
    if (score!==null) finals++;
    if (Array.isArray(score)) { file.verified++; verified++; }
    else if (score===null) file.missing++;
    else file.unverified++;
  });
  return {season:2026,weeklyV1,audit:{weeklyCount:weeklyV1.length,verified,inventory:{weeks:[...weeks.values()]}},
    evaluation:{finals},forward:{audit,counts,graded,size:audit.length,
      cutoff,generated:cutoff,snapshotDigest:"a".repeat(64)}};
}
const previous = sample(false);
previous.forward.audit.reverse();
d = sample(true);
auditGrades.set("0",{row:d.forward.audit[0]});
auditGrades.set("1",{row:previous.forward.audit.find(r=>r.id==="1")});
const original = JSON.stringify([previous,d]);
const status = {}, output = {insertAdjacentHTML(where,html){this.html=html;}};
showFrozenChanges = showPendingFiles = showFrozenFiles = ()=>{};
const compare = ()=>compareFrozen(previous,earlier,status,output);
compare();
assert.match(status.textContent,/Games moved between weekly files · 7/);
assert.match(status.textContent,/New grades 1 · Withdrawn 1 · Reversed winners 1/);
assert.doesNotMatch(status.textContent,/Weekly result warnings|Score changes with the same winner/);
assert.match(output.html,/Event 0 · Week 0 → Week 1 · Away win · Away score changed/);
assert.match(output.html,/Newer than the earlier listing/);
assert.match(output.html,/Older than the earlier Week 1 file/);
assert.match(output.html,/09:00:00.000001 UTC/);
assert.match(output.html,/Check both weekly files/);
assert.match(output.html,/data-grade-event="0"/);
assert.doesNotMatch(output.html,/data-grade-event="1"/);
assert.match(output.html,/Weekly · No score/);
assert.match(output.html,/Weekly · Unverified final/);
for (const label of ["Winner reversed","New grade","Grade withdrawn","Tie score changed",
                     "Unverified final removed","Verified score unchanged","No earlier Week 2 listing"])
  assert.ok(output.html.includes(label),label);
assert.doesNotMatch(output.html,/Event [789]|<img|31,14|34,14/);
assert.equal(JSON.stringify([previous,d]),original);
previous.audit.inventory.weeks[1].updated=destination;
previous.forward.audit[0].weeklyAt=destination;
compare();
assert.match(output.html,/Same timestamp as the earlier Week 1 file/);
previous.audit.inventory.weeks[1].updated=source;
assert.throws(compare);
previous.forward.audit[0].weeklyAt=source;
compare();
assert.match(output.html,/Newer than the earlier Week 1 file/);
assert.doesNotMatch(output.html,/Check both weekly files/);
delete previous.audit.inventory;
compare();
assert.match(output.html,/Earlier weekly inventory unavailable/);
assert.doesNotMatch(output.html,/No earlier Week 2 listing/);
}
""")

    def test_follow_earlier_overdue_forecasts_including_unchanged_games(self):
        self.run_script(r"""
{
league = "cfb";
data.built = "2026-10-31T12:00:00+00:00";
const earlier = "2026-10-31T10:00:00+00:00", cutoff = "2026-10-30T12:00:00+00:00";
const kickoff = "2026-10-31T04:00:00+00:00", tick = "2026-10-31T04:00:00.000001+00:00";
function sample(current) {
  const audit = [], weeklyV1 = [], counts = {};
  let graded = 0, verified = 0;
  for (const id of ["1","10","2","3","4","5","6"]) {
    const time = id==="6" ? tick : kickoff;
    const missing = current && id==="4", changed = current && id==="3";
    const result = current ? ({"1":[3,7],"2":[7,7],"3":[7,3],"5":"unverified","6":[3,7]}[id] ?? null) : null;
    if (!missing) weeklyV1.push([id,current && id==="1"?1:0,"A","B",changed?tick:time,result]);
    if (Array.isArray(result)) verified++;
    const status = current ? ({"1":"Graded","2":"Tie","3":"Schedule changed","6":"Graded"}[id] || "Unverified") : "Unverified";
    if (status==="Graded") graded++;
    else counts[status]=(counts[status]||0)+1;
    audit.push({id,time,away:"A",home:"B",status,reason:current?"Scores agree":"<img src=x>",
      archive:id==="10"?"No score":id==="4"?undefined:"Score recorded",
      weeklyAt:missing?null:current?data.built:earlier,
      overdue:current?id==="10":id!=="6"});
  }
  return {season:2026,weeklyV1,audit:{weeklyCount:weeklyV1.length,verified},
    evaluation:{finals:current?5:0},forward:{audit,counts,graded,size:audit.length,
      cutoff,generated:cutoff,snapshotDigest:"a".repeat(64)}};
}
const previous = sample(false);
d = sample(true);
const original = JSON.stringify([previous,d]);
const fields = {};
for (const key of ["priorDelayResult","priorDelayArchive","priorDelayQuery","priorDelayCount","clearPriorDelay"])
  fields[key]={value:"",addEventListener(k,f){this[k]=f;},focus(){document.activeElement=this;}};
const items = Array.from({length:6},()=>({}));
fields.priorDelays={querySelectorAll:()=>items};
document.getElementById = id=>fields[id];
const output={insertAdjacentHTML(where,html){this.html=html;}};
showFrozenChanges = showPendingFiles = showFrozenFiles = ()=>{};
const compare=()=>compareFrozen(previous,earlier,{},output);
compare();
assert.match(output.html,/Previously overdue · 6 games · 1 new grade/);
for(const label of ["Still overdue","Excluded tie","Schedule changed","Weekly listing missing","Unverified final"])
  assert.ok(output.html.includes(label));
assert.match(output.html,/Week 0.*Week 1/s);
// The grade in a different week, changed schedule and missing game have no comparable clocks.
assert.equal(output.html.match(/Newer weekly timestamp/g).length,3);
assert.match(output.html,/Status unavailable/);
assert.doesNotMatch(output.html,/<img|Event 6\b|7,3/);
const visible=()=>items.flatMap((item,i)=>item.hidden?[]:[i]);
assert.deepEqual(visible(),[0,1,2,3,4,5]);
fields.priorDelayResult.value="New grade";
fields.priorDelayResult.change();
assert.deepEqual(visible(),[0]);
fields.priorDelayQuery.value="Event 10";
fields.priorDelayQuery.input();
assert.match(fields.priorDelayCount.textContent,/hidden by filters/);
fields.priorDelayResult.value="";
fields.priorDelayArchive.value="No score";
fields.priorDelayArchive.change();
assert.deepEqual(visible(),[1]);
fields.clearPriorDelay.click();
assert.equal(document.activeElement,fields.priorDelayQuery);
assert.deepEqual(visible(),[0,1,2,3,4,5]);
assert.equal(JSON.stringify([previous,d]),original);
previous.forward.audit[6].overdue=true;
assert.throws(compare);
previous.forward.audit[6].overdue=false;
d=structuredClone(previous);
d.forward.audit[6].overdue=true;
d.forward.audit.forEach(r=>r.weeklyAt=data.built);
compare();
assert.match(output.html,/Previously overdue · 6 games · 0 new grades/);
assert.match(output.html,/Still overdue · 6/);
}
""")

    def test_frozen_week_filter_preserves_evidence_search_and_file_age(self):
        self.run_script(r"""
{
league = "cfb";
data.built = "2026-10-31T12:00:00.000001+00:00";
const time = "2026-10-31T05:00:00+00:00", cutoff = "2026-10-29T12:00:00+00:00";
const audit = [], gaps = [], weeks = [], weeklyV1 = [], notebookChecks = {};
for (const [week,updated] of [[8,"2026-10-30T12:00:00+00:00"],[0,"2026-10-30T12:00:00.000001+00:00"]]) {
  weeks.push({week,updated,games:2,missing:2,verified:0,unverified:0,overdue:2});
  for (const archive of ["Score recorded","No score"]) {
    const id = String(audit.length+1), reason = "Weekly file predates kickoff";
    weeklyV1.push([id,week,"A","B",time,null]);
    gaps.push({id,week,time,away:"A",home:"B",updated,reason,archive,final:false});
    notebookChecks[id] = {time,updated,overdue:true,archive,reason};
    audit.push({id,time,away:"A",home:"B",weeklyAt:updated,archive,reason,
      overdue:true,status:"Unverified",outcome:null});
  }
}
audit.push({...audit[0],id:"10",weeklyAt:null,overdue:false,reason:"No weekly listing"});
Object.assign(d,{weeklyV1,notebookChecks,evaluation:{finals:0},
  audit:{weeklyCount:4,verified:0,overdue:4,gaps,inventory:{weeks}},
  forward:{audit,cutoff,generated:cutoff,snapshotDigest:"a".repeat(64),size:5,
    counts:{Unverified:5},graded:0}});
const before = JSON.stringify(d);
const html = forwardPanel(d.forward);
assert.match(html,/id="auditWeek"/);
assert.match(html,/Week 0 [(]2[)] · 2 overdue.*Week 8 [(]2[)] · 2 overdue.*No weekly listing [(]1[)]/);
const fields = {auditWeek:{id:"auditWeek",value:"0"},auditEvidence:{value:"weekly"},
  auditFilter:{value:""},auditReason:{value:""},auditTiming:{value:""},auditArchive:{value:""},
  auditOutcome:{value:""},auditQuery:{value:""},auditCount:{},auditRows:{}};
document.getElementById = id => fields[id];
function shown(week) {
  fields.auditWeek.value=week;
  handlers.change({target:fields.auditWeek});
  return [...fields.auditRows.innerHTML.matchAll(/Event ([0-9]+)</g)].map(m=>m[1]);
}
assert.deepEqual(shown("0"),["3"]);
assert.match(fields.auditRows.innerHTML,/Week 0 · Within 24h at build/);
assert.match(fields.auditRows.innerHTML,/2026-10-31 12:00:00[.]000001 UTC/);
assert.deepEqual(shown("8"),["1"]);
assert.match(fields.auditRows.innerHTML,/Week 8 · Over 24h at build/);
assert.deepEqual(shown("missing"),["10"]);
assert.doesNotMatch(fields.auditRows.innerHTML,/24-hour limit/);
fields.auditQuery.value = "Event 10";
assert.deepEqual(shown("8"),[]);
assert.match(fields.auditCount.textContent,/hidden by filters/);
fields.auditQuery.value = fields.auditEvidence.value = "";
Date.now = () => Date.parse("2026-11-03T12:00Z");
assert.deepEqual(shown("0"),["3","4"]);
assert.equal(forwardPanel(d.forward),html);
assert.equal(JSON.stringify(d),before);
d.audit.gaps[0].week=0;
assert.doesNotMatch(forwardPanel(d.forward),/id="auditWeek"|id="auditEvidence"/);
}
""")

    def test_next_pregame_group_checks_both_schedules_before_filtering(self):
        self.run_script(r"""
{
league = "cfb";
data.built = "2026-10-31T12:00:00+00:00";
const first = "2026-11-01T12:00:00+00:00";
const second = "2026-11-01T12:00:00.000001+00:00";
const later = "2026-11-09T12:00:00+00:00";
const old = "2026-10-31T11:59:59.999999+00:00";
const cutoff = "2026-10-30T12:00:00+00:00";
const audit=[], weeklyV1=[], games=[], weeklyListings=[], starts=[];
for (const id of ["1","10","2","3","4","5","6","7"]) {
  const time = ["1","10","2"].includes(id) ? first : id==="6" ? later : second;
  const away="A"+id, home="B", codes=[away,home];
  const matched = !["2","4","5"].includes(id);
  const weeklyAt = matched ? id==="10" ? old : data.built : null;
  audit.push({id,away,home,time,weeklyAt,status:"Pending",reason:"Synthetic",
              overdue:false,archive:"No score",outcome:null});
  const card={id,time:id==="5"?first:time,away,home,codes,weeklyAt,matched};
  if (id==="7") {
    audit.at(-1).status="Schedule changed";
    weeklyV1.push([id,1,away,home,later,null]);
    continue;
  }
  if (matched) weeklyV1.push([id,id==="10"?0:1,away,home,time,null]);
  if (id==="3") {
    weeklyListings.push({...card,scheduleOnly:true});
    starts.push({id,time,away,home,weeklyAt,status:"Absent",reason:"Schedule only",hidden:false});
  } else {
    games.push(card);
    if(time!==later) starts.push({...card,hidden:false,status:matched?"Shown":"Board only",
      reason:matched?"Teams and kickoff agree":"No weekly listing"});
  }
}
const weeks=[0,1].map(week=>({week,updated:week?data.built:old,
  games:week?4:1,missing:week?4:1,unverified:0,verified:0}));
d={games,weeklyListings,weeklyV1,generated:data.built,evaluation:{finals:0},
  audit:{starts,end:"2026-11-07T12:00:00+00:00",inventory:{weeks},weeklyCount:5,verified:0,
         expected:3,matched:2,absent:1,onlyBoard:3,withheld:0,hidden:0,excludedBoard:[]},conflicts:0,
  forward:{audit,size:8,cutoff,generated:cutoff,snapshotDigest:"a".repeat(64),graded:0,
           counts:{Pending:7,"Schedule changed":1}}};
const original=JSON.stringify([d,notes]);
const panel = forwardPanel(d.forward);
assert.match(panel,/id="nextPregame"/);
assert.match(panel,/id="pregameRechecks"/);
assert.match(panel,/value="pregameNext"/);
assert.match(panel,/value="pregameDay"/);
const option={value:"pregame",dataset:{}};
const next={value:"pregameNext",dataset:{}}, day={value:"pregameDay",dataset:{}};
const fields={nextPregame:{},pregameRechecks:{},auditFilter:{value:"pregame",selectedOptions:[option],
  querySelector:q=>q.includes("pregameNext")?next:q.includes("pregameDay")?day:option},
  auditReason:{value:""},auditArchive:{value:""},auditOutcome:{value:""},auditCount:{},
  auditQuery:{value:""},auditRows:{querySelector:()=>null,querySelectorAll:()=>[]}};
document.getElementById=id=>fields[id];
document.querySelectorAll=()=>[];
auditFilter(refreshAuditChecks(preciseInstant(data.built)));
assert.match(option.textContent,/Next frozen kickoff \(3\)/);
assert.match(fields.nextPregame.textContent,/3 pending.*Weekly · 1 missing, 1 over 24h.*Board · 0 without exact card, 0 over 24h/);
assert.match(fields.auditRows.innerHTML,/Event 10<.*Weekly · over 24h.*Board · within 24h/s);
assert.match(fields.pregameRechecks.textContent,/Weekly only 2, board only 0, both 0.*2 affected in next 24h/);
function select(opt,now) {
  fields.auditFilter.value=opt.value;
  fields.auditFilter.selectedOptions=[opt];
  auditFilter(refreshAuditChecks(preciseInstant(now)));
}
select(day,data.built);
assert.equal(fields.auditCount.textContent,"2 of 8 games");
assert.match(fields.auditRows.innerHTML,/Event 10<.*Event 2</s);
assert.doesNotMatch(fields.auditRows.innerHTML,/Event (1|3|7)</);
updateAuditChecks(preciseInstant("2026-10-31T12:00:00.000001Z"));
assert.equal(fields.auditCount.textContent,"5 of 8 games");
select(next,first);
assert.match(fields.pregameRechecks.textContent,/Weekly only 0, board only 0, both 3.*3 affected in next 24h/);
assert.match(fields.auditRows.innerHTML,/Event 3<.*no exact card.*Event 4<.*Event 5</s);
updateAuditChecks(preciseInstant(second));
assert.match(fields.auditRows.innerHTML,/Event 6</);
assert.match(fields.pregameRechecks.textContent,/0 affected in next 24h/);
select(day,second);
assert.match(fields.auditRows.innerHTML,/No games match/);
select(option,data.built);
fields.auditQuery.value="Event 1";
auditFilter(refreshAuditChecks(preciseInstant(data.built)));
assert.equal(fields.auditCount.textContent,"1 of 8 games");
fields.auditQuery.value="";
updateAuditChecks(preciseInstant(first));
assert.match(fields.nextPregame.textContent,/12:00:00.000001 UTC.*3 pending.*Weekly · 2 missing, 1 over 24h.*Board · 2 without exact card, 1 over 24h/);
assert.match(fields.auditRows.innerHTML,/Event 3<.*Event 4<.*Event 5</s);
assert.doesNotMatch(fields.auditRows.innerHTML,/Event (1|7)</);
updateAuditChecks(preciseInstant(second));
assert.match(fields.auditRows.innerHTML,/Event 6</);
updateAuditChecks(preciseInstant(later));
assert.match(fields.auditRows.innerHTML,/No games match/);
assert.equal(fields.nextPregame.hidden,true);
assert.equal(fields.pregameRechecks.hidden,true);
assert.equal(JSON.stringify([d,notes]),original);
for (const change of [()=>d.games.push(d.games[0]),()=>d.generated=first,
                      ()=>d.games.at(-1).codes.reverse(),()=>d.audit.matched++]) {
  d=JSON.parse(original)[0];
  change();
  assert.doesNotMatch(forwardPanel(d.forward),/id="nextPregame"/);
}
}
""")

    def test_frozen_recheck_window_replaces_equal_counts_at_kickoff(self):
        self.run_script(r"""
{
const first=preciseInstant(built,1), second=preciseInstant(first,24);
d.forward={audit:[{id:"one",time:first},{id:"two",time:second}]};
auditKickoffs=new Map([
  ["one",{start:first,weekly:first,board:null}],
  ["two",{start:second,weekly:null,board:null}],
]);
const next={dataset:{}}, day={dataset:{}};
const fields={pregameRechecks:{},auditRows:{querySelector:()=>null,querySelectorAll:()=>[]},
  auditFilter:{value:"pregameDay",selectedOptions:[day],
    querySelector:q=>q.includes("pregameNext")?next:day}};
document.getElementById=id=>fields[id];
document.querySelectorAll=()=>[];
const initial=pregameRechecks(built);
assert.deepEqual([...initial.pregameDay],["one"]);
assert.match(fields.pregameRechecks.textContent,/Weekly only 0, board only 1, both 0/);
const count=day.textContent;
let rendered=[];
auditFilter=checks=>rendered.push([...checks.pregameDay]);
updateAuditChecks(first);
assert.deepEqual(rendered,[["two"]]);
assert.equal(day.textContent,count);
assert.match(fields.pregameRechecks.textContent,/Weekly only 0, board only 0, both 1/);
updateAuditChecks(second);
assert.deepEqual(rendered,[["two"],[]]);
assert.equal(fields.pregameRechecks.hidden,true);
}
""")

    def test_missing_frozen_listing_checks_advance_independently_of_scores(self):
        self.run_script(r"""
league="cfb";
data.built="2026-10-31T12:00:00.000001+00:00";
const cutoff="2026-10-30T12:00:00+00:00";
const first="2026-10-31T07:00:00+00:00", second="2026-10-31T07:00:00.000001+00:00";
const later="2026-11-01T03:00:00+00:00";
const alreadyDue="2026-10-31T06:00:00.000001+00:00";
const audit=[first,second,first,second,alreadyDue,later,later,later].map((time,i)=>{
  const status=i===7?"Schedule changed":i>=5?"Pending":"Unverified";
  return {id:String(i+1),away:"A",home:"B",time,status,weeklyAt:i>=6?data.built:null,
    overdue:false,outcome:null,archive:i===0?"Score recorded":"No score",
    reason:i>=6?"Synthetic":i===5?"No weekly listing yet":"No weekly listing"};
});
d={weeklyV1:[["7",1,"A","B",later,null],["8",1,"B","A",later,null]],
  evaluation:{finals:0},audit:{verified:0,weeklyCount:2,inventory:{
    weeks:[{week:1,updated:data.built,games:2,verified:0,missing:2,unverified:0}]}},
  forward:{audit,size:8,cutoff,generated:cutoff,snapshotDigest:"a".repeat(64),graded:0,
    counts:{Pending:2,Unverified:5,"Schedule changed":1}}};
const before=JSON.stringify(d);
const panel=forwardPanel(d.forward);
assert.match(panel,/value="listingDue"/);
assert.match(panel,/value="listingNext"/);
assert.match(panel,/id="auditListingChecks" role="status"/);
assert.deepEqual([...auditScoreTimes.keys()],["7"]);
const next={value:"listingNext",dataset:{}},due={value:"listingDue",dataset:{}};
const fields={auditFilter:{value:"listingNext",selectedOptions:[next],
  querySelector:q=>q.includes("listingNext")?next:due},
  auditListingChecks:{classList:{toggle(){}}},auditQuery:{value:""},auditCount:{},
  auditReason:{value:""},auditOutcome:{value:""},auditArchive:{value:""},
  auditRows:{querySelector:()=>null,querySelectorAll:()=>[]}};
document.getElementById=id=>fields[id];
document.querySelectorAll=()=>[];
auditFilter(refreshAuditChecks(built));
assert.match(fields.auditListingChecks.textContent,/1 due.*13:00:00 UTC.*2 at that time/);
assert.match(fields.auditRows.innerHTML,/Event 1<.*Listing check.*13:00:00 UTC.*Event 3</s);
fields.auditQuery.value="Event 2";
auditFilter(refreshAuditChecks(built));
assert.match(fields.auditCount.textContent,/hidden by filters/);
fields.auditQuery.value="";
updateAuditChecks(preciseInstant(first,6));
assert.match(fields.auditRows.innerHTML,/Event 2<.*Event 4</s);
assert.match(due.textContent,/\(3\)/);
updateAuditChecks(preciseInstant(second,6));
assert.match(fields.auditRows.innerHTML,/Event 6<.*09:00:00 UTC/s);
fields.auditFilter.value="listingDue";
auditFilter(refreshAuditChecks(preciseInstant(later,6)));
assert.equal(fields.auditCount.textContent,"6 of 8 games");
assert.doesNotMatch(fields.auditRows.innerHTML,/Event [78]<|Score missing after/);
assert.equal(JSON.stringify(d),before);
d.audit.weeklyCount++;
assert.doesNotMatch(forwardPanel(d.forward),/auditListingChecks|listingNext|listingDue/);
""")

    def test_next_frozen_score_check_advances_even_when_count_is_unchanged(self):
        self.run_script(r"""
const roster = new Map();
function add(id, time, weeklyAt, changes = {}) {
  const row = {id, away:"A", home:"B", time, weeklyAt, overdue:false,
               status:"Unverified", reason:"Weekly file predates kickoff", archive:"No score"};
  const event = {away:"A", home:"B", start:time, result:null, ...changes};
  roster.set(id,{row,event});
  return row;
}
const first = "2026-10-31T07:00:00Z", second = "2026-10-31T07:00:00.000001Z";
const equal = "2026-10-30T13:00:00Z", older = "2026-10-30T12:59:59.999999Z";
add("11",second,older);
add("1",first,equal);
add("10",first,older);
add("12",second,equal);
add("13",first,equal,{home:"Different"});
add("14",first,equal,{result:"unverified"});
add("15",first,equal).overdue = true;
add("16",first,equal,{start:second});
add("17",game.time,equal).status = "Pending";
d.forward = {audit:[...roster.values()].map(v=>v.row),size:roster.size};
const before = JSON.stringify(d);
auditScoreTimes = frozenScoreTimes(roster);
assert.equal(auditScoreTimes.size,5);
const scoreNext = {value:"scoreNext",dataset:{}}, scoreDue = {value:"scoreDue",dataset:{}};
const scoreDay = {value:"scoreDay",dataset:{}};
const fields = {
  auditFilter:{value:"scoreNext",selectedOptions:[scoreNext],
    querySelector:q=>[scoreNext,scoreDue,scoreDay].find(o=>q.includes(o.value))},
  auditScoreChecks:{classList:{toggle(){}}},auditQuery:{value:""},
  auditReason:{value:""},auditOutcome:{value:""},auditArchive:{value:""},auditCount:{},
  auditRows:{querySelector:()=>null,querySelectorAll:()=>[]}
};
document.getElementById = id => fields[id];
document.querySelectorAll = () => [];
auditFilter(refreshAuditChecks(built));
assert.match(scoreNext.textContent, /Next six-hour check \(2\)/);
assert.match(fields.auditScoreChecks.textContent, /13:00:00 UTC.*2 games.*1 .*over 24 hours/);
assert.match(fields.auditRows.innerHTML, /Event 1<.*Event 10</s);
assert.doesNotMatch(fields.auditRows.innerHTML, /Event 11</);
assert.match(fields.auditRows.innerHTML,/Event 1<.*File would be within 24h.*Event 10<.*File would be over 24h/s);
fields.auditQuery.value="Event 1";
auditFilter(refreshAuditChecks(built));
assert.equal(fields.auditCount.textContent,"1 of 9 games");
fields.auditTiming = {value:"After kickoff"};
auditFilter(refreshAuditChecks(built));
assert.match(fields.auditCount.textContent,/hidden by filters/);
fields.auditTiming.value="";
fields.auditQuery.value="";
updateAuditChecks(preciseInstant(first,6));
assert.match(fields.auditScoreChecks.textContent,/13:00:00.000001 UTC.*2 games.*2 .*over 24 hours/);
assert.match(fields.auditRows.innerHTML,/Event 11<.*Event 12</s);
assert.doesNotMatch(fields.auditRows.innerHTML,/Event 1<|Event 10</);
assert.match(scoreDue.textContent,/\(2\)/);
updateAuditChecks(preciseInstant(second,6));
assert.match(fields.auditRows.innerHTML,/Event 17</);
updateAuditChecks(preciseInstant(game.time,6));
assert.match(fields.auditRows.innerHTML,/No games match/);
assert.doesNotMatch(fields.auditScoreChecks.textContent,/Next check/);
assert.equal(JSON.stringify(d),before);
""")

    def test_rolling_day_of_frozen_checks_keeps_exact_times_order_and_membership(self):
        self.run_script(r"""
const roster = new Map();
const edge = "2026-11-01T06:00:00.000001Z";
const first = "2026-10-31T07:00:00.000001Z";
function add(id, time, weeklyAt = data.built) {
  const row = {id, away:"A", home:"B", time, weeklyAt, overdue:false,
               status:time===first?"Unverified":"Pending", reason:"Synthetic", archive:"No score"};
  roster.set(id,{row,event:{away:"A",home:"B",start:time,result:null}});
}
add("3",edge,"2026-10-31T12:00:00Z");
add("4","2026-11-01T06:00:00.000002Z");
add("1",first);
add("2",edge);
add("5","2026-11-02T07:00:00Z");
d.forward = {audit:[...roster.values()].map(v=>v.row),size:roster.size};
const before = JSON.stringify(d);
auditScoreTimes = frozenScoreTimes(roster);
const choices = ["scoreNext","scoreDay","scoreDue"].map(value=>({value,dataset:{}}));
const fields = {
  auditFilter:{value:"scoreDay",selectedOptions:[choices[1]],
    querySelector:q=>choices.find(o=>q.includes(o.value))},
  auditScoreChecks:{classList:{toggle(){}}}, auditQuery:{value:""},
  auditReason:{value:""},auditOutcome:{value:""},auditArchive:{value:""},auditCount:{},
  auditRows:{querySelector:()=>null,querySelectorAll:()=>[]}
};
document.getElementById = id => fields[id];
document.querySelectorAll = () => [];
const ids = ()=>[...fields.auditRows.innerHTML.matchAll(/Event (\d+)</g)].map(m=>m[1]);
auditFilter(refreshAuditChecks(built));
assert.deepEqual(ids(),["1","3","2"]);
assert.match(choices[1].textContent,/Next 24 hours.*\(3\)/);
assert.match(fields.auditRows.innerHTML,/2026-11-01 12:00:00.000001 UTC.*File would be over 24h.*Event 2<.*File would be within 24h/s);
assert.match(fields.auditScoreChecks.textContent,/Next 24 hours.*3 games.*2 deadlines/);
assert.match(fields.auditScoreChecks.textContent,/1 game · 0 with a weekly file over 24 hours/);
assert.match(fields.auditRows.innerHTML,/9:00 AM ET.*7:00 AM ET/s);
// A new game enters as the first leaves, keeping the same count.
updateAuditChecks(preciseInstant(first,6));
assert.deepEqual(ids(),["3","2","4"]);
assert.match(fields.auditRows.innerHTML,/12:00:00.000002 UTC/);
fields.auditQuery.value="Event 1";
auditFilter(refreshAuditChecks(preciseInstant(first,6)));
assert.match(fields.auditCount.textContent,/hidden by filters/);
updateAuditChecks(built);
assert.deepEqual(ids(),["1"]);
fields.auditQuery.value="";
updateAuditChecks(preciseInstant("2026-11-01T12:00:00.000002Z"));
assert.deepEqual(ids(),[]);
assert.match(fields.auditScoreChecks.textContent,/Next check.*2026-11-02 13:00:00 UTC/);
updateAuditChecks(preciseInstant("2026-11-01T13:00:00Z"));
assert.deepEqual(ids(),["5"]);
updateAuditChecks(preciseInstant("2026-11-02T13:00:00Z"));
assert.deepEqual(ids(),[]);
assert.equal(JSON.stringify(d),before);
""")

    def run_card_score_script(self, checks):
        self.run_score_script("""
league = "cfb";
data.built = "2026-10-31T12:00:00.000001+00:00";
const start = "2026-11-01T05:30:00.000001+00:00";
const updated = "2026-10-31T10:00:00+00:00";
const card = {...game, id:"10", codes:["A","B"], time:start, weeklyAt:updated};
const weekly = {...card, scheduleOnly:true, matched:false};
const file = {week:1, games:2, verified:0, missing:2, unverified:0, updated};
const check = {time:start, updated, pair:["Alpha","Beta"], reason:"Awaiting kickoff",
  overdue:false, archive:"No score"};
Object.assign(d, {games:[card], outcomes:{}, evaluation:{finals:0},
  audit:{weeklyCount:2, verified:0, gaps:[], starts:[], inventory:{weeks:[file]}},
  weeklyV1:[["10",1,"A","B",start,null],["101",1,"C","D",start,null]],
  notebookChecks:{"10":check,"101":{...check, pair:["Gamma","Delta"]}}});
selected = card.id;
const due = preciseInstant(start, 6);
""" + checks)

    def test_ranking_schedule_score_clock_crosses_kickoff_and_six_hours_without_regrading(self):
        self.run_card_score_script(r"""
d.teams = {Alpha:[],Beta:[],Gamma:[],Delta:[]};
const view = () => teamScheduleContent("Alpha");
const original = JSON.stringify([d,notes]);
assert.match(weeklyCheckNotice(start,preciseInstant(due,-24)),/within 24 hours at check/);
assert.match(weeklyCheckNotice(start,"2026-10-31T11:30:00Z"),/over 24 hours old at check/);
const html = view();
assert.equal((html.match(/data-weekly-check=/g)||[]).length,1);
assert.ok(html.includes('data-weekly-check="'+due+'"'));
assert.match(html,/Six-hour check · 2026-11-01 11:30:00.000001 UTC .*6:30.*ET/);
assert.match(html,/Weekly file over 24 hours old at check/);
const message={textContent:""};
const label={dataset:{weeklyCheck:due},querySelector:()=>message};
document.querySelectorAll=q=>q==="[data-weekly-check]"?[label]:[];
const checkClock=time=>updateWeeklyChecks(preciseInstant(time));
checkClock("2026-11-01T05:30:00Z");
assert.equal(label.hidden,true);
checkClock(start);
assert.equal(label.hidden,false);
assert.equal(message.textContent,"");
checkClock("2026-11-01T11:30:00Z");
assert.equal(message.textContent,"");
checkClock(due);
assert.match(message.textContent,/Score check due.*newer review/);
assert.equal(JSON.stringify([d,notes]),original);
assert.doesNotMatch(view(),/data-team-result|Overdue|Unverified final/);
checkClock(updated);
assert.equal(label.hidden,true);
assert.equal(message.textContent,"");
check.reason="Score conflict";
assert.doesNotMatch(view(),/data-weekly-check/);
check.reason="Awaiting kickoff";
d.audit.gaps.push({id:"10"});
assert.doesNotMatch(view(),/data-weekly-check/);
""")

    def test_ranking_schedule_returns_focus_without_resetting_team_filters(self):
        self.run_card_score_script(r"""
page="Teams";
d.teams={Alpha:[],Beta:[],Gamma:[],Delta:[]};
Object.assign(d,{week:1,plays:0,through:"2026-10-31",count:0});
metrics=Array(12).fill("Field");
fields.sort={value:"8"};
fields.search={value:"alph"};
assert.match(rankings(),/data-team-schedule="Alpha"/);
assert.doesNotMatch(rankings(),/data-team-schedule="Beta"/);
football=false;
assert.doesNotMatch(rankings(),/data-team-schedule/);
football=true;
let close, opened=0;
const dialog={
  setAttribute(k,v){this[k]=v;},
  querySelector(){return {addEventListener(){}};},
  addEventListener(type,fn){if(type==="close")close=fn;},
  showModal(){opened++;},remove(){this.removed=true;}
};
document.createElement=()=>dialog;
document.body={append(){}};
updateTimes=()=>{};
const trigger={dataset:{teamSchedule:"Alpha"},hasAttribute:()=>false,closest:()=>null,
  focus(){document.activeElement=this;}};
const state=()=>JSON.stringify([page,selected,query,notes,d,fields.sort,fields.search]);
const before=state();
handlers.click({target:{closest:()=>trigger}});
assert.equal(opened,1);
assert.equal(dialog["aria-labelledby"],"teamScheduleTitle");
assert.match(dialog.innerHTML,/Alpha · Weekly schedule/);
assert.match(dialog.innerHTML,/Event 10</);
assert.doesNotMatch(dialog.innerHTML,/Event 101</);
close();
assert.ok(dialog.removed);
assert.equal(document.activeElement,trigger);
assert.equal(state(),before);
""")

    def test_schedule_only_history_keeps_selection_filters_and_focus(self):
        self.run_card_score_script(r"""
d.games = [];
d.weeklyListings = [weekly];
d.audit.starts = [{id:"10",time:start,weeklyAt:updated,away:"A",home:"B",
  status:"Absent",hidden:false}];
d.audit.idOverlaps = [{board:["100"],weekly:["10"]}];
d.teams = {Alpha:[],Beta:[]};
d.history = {
  Alpha:[[updated,"Beta",3,7],...Array.from({length:10},()=>[updated,"<Other>",7,10])],
  Beta:[[updated,"Alpha",7,3],[updated,"<Other>",10,10]]
};
fields.search = {value:"Event 10"};
fields.date = {value:day(start)};
fields.scheduleSource = {value:"weekly"};
fields.kickoffAge = {value:"old"};
const state = ()=>JSON.stringify([page,selected,query,notes,d,fields.search,fields.date,
  fields.scheduleSource,fields.kickoffAge]);
const before = state();
const markup = weeklyDetails(weekly);
assert.match(markup,/aria-haspopup="dialog" data-weekly-history="10"/);
assert.match(markup,/id="weeklyLab"/);
let close, change, opened = 0;
const dialog = {
  setAttribute(key,value){this[key]=value;},
  querySelector(){return {addEventListener(){}};},
  addEventListener(type,fn){if(type==="close")close=fn;},
  showModal(){opened++;},remove(){this.removed=true;}
};
document.createElement = ()=>dialog;
document.body = {append(){}};
fields.historySample = {value:"5",addEventListener(type,fn){change=fn;}};
fields.historyLogs = {};
updateTimes = ()=>{};
const trigger = {dataset:{weeklyHistory:"10"},hasAttribute:()=>false,closest:()=>null,
  focus(){document.activeElement=this;}};
const click = ()=>handlers.click({target:{closest:()=>trigger}});
click();
assert.equal(opened,1);
assert.equal(dialog["aria-labelledby"],"historyTitle");
assert.match(dialog.innerHTML,/Verified meetings this season · 1/);
assert.match(dialog.innerHTML,/Verified common opponents · 1/);
assert.match(dialog.innerHTML,/role="status" data-timing="10"/);
const statusLabel = {id:""};
updateMatchupTiming(statusLabel, weekly, built);
assert.match(statusLabel.textContent,/Schedule only · Verify kickoff/);
updateMatchupTiming(statusLabel, weekly, preciseInstant(start));
assert.match(statusLabel.textContent,/Start time passed · result unknown/);
assert.match(dialog.innerHTML,/different event IDs/);
assert.doesNotMatch(dialog.innerHTML,/id="adjacentStarts"|<textarea|<input|<Other>/);
assert.match(fields.historyLogs.innerHTML,/5 games ·/);
fields.historySample.value = "10";
change();
assert.match(fields.historyLogs.innerHTML,/10 games ·/);
fields.historySample.value = "season";
change();
assert.match(fields.historyLogs.innerHTML,/11 games ·/);
assert.match(fields.historyLogs.innerHTML,/&lt;Other&gt;/);
close();
assert.ok(dialog.removed);
assert.equal(document.activeElement,trigger);
assert.equal(state(),before);
selected = "101";
click();
selected = "10";
const original = JSON.stringify(d);
for(const mutate of [
  ()=>d.audit.starts.push(d.audit.starts[0]),
  ()=>d.games.push(card),
  ()=>d.weeklyV1[0][2]="X",
  ()=>d.weeklyV1[0][4]="2026-11-01T05:30:00+00:00",
  ()=>d.notebookChecks["10"].pair.reverse(),
  ()=>d.audit.inventory.weeks[0].updated=data.built,
  ()=>delete d.history.Beta,
]) {
  d=JSON.parse(original);
  mutate();
  assert.doesNotMatch(weeklyDetails(d.weeklyListings[0]),/data-weekly-history/);
  click();
}
assert.equal(opened,1);
""")

    def test_elapsed_matchup_requires_exact_weekly_evidence(self):
        self.run_card_score_script("""
const before = JSON.stringify(d);
assert.equal(matchupScoreTime(card), due);
assert.equal(matchupScoreTime(weekly), due);
assert.match(weeklyDetails(weekly), /id="matchScore"/);
metrics = Array(12).fill("Metric");
d.teams = {Alpha:Array(12).fill(1),Beta:Array(12).fill(2)};
d.history = {Alpha:[],Beta:[]};
d.plays = 0;
d.ratedAt = d.generated;
assert.match(details(card), /id="matchScore" hidden/);
assert.doesNotMatch(details({...card,matched:false}), /id="matchScore"/);
d = JSON.parse(before);
for (const changes of [{matched:false}, {codes:["B","A"]}, {home:"Other"},
    {time:"2026-11-01T05:30:00+00:00"}, {weeklyAt:data.built}])
  assert.equal(matchupScoreTime({...card,...changes}), null);
football = false;
assert.equal(matchupScoreTime(card), null);
football = true;
for (const mutate of [
  () => d.weeklyV1.push(d.weeklyV1[0]),
  () => d.weeklyV1[0][5] = "unverified",
  () => d.audit.inventory.weeks[0].updated = data.built,
  () => d.notebookChecks["10"].overdue = true,
  () => d.notebookChecks["10"].pair.reverse(),
  () => d.audit.gaps.push({id:"10"}),
  () => d.outcomes["10"] = [start,"Alpha","Beta",0,7],
  () => delete d.audit.inventory,
]) {
  d = JSON.parse(before);
  mutate();
  assert.equal(matchupScoreTime(card), null);
}
""")

    def test_score_link_follows_clock_and_opens_only_exact_event(self):
        self.run_card_score_script("""
const button = fields.matchScore = {id:"matchScore",dataset:{},hidden:true};
const detail = {id:"matchTiming",dataset:{timing:"10"}};
const label = {dataset:detail.dataset};
const before = JSON.stringify(d);
const kickoff = preciseInstant(start);
const at = time => updateMatchupTiming(detail, card, preciseInstant(time));
at("2026-11-01T05:30:00Z");
assert.equal(button.hidden,true);
assert.doesNotMatch(detail.textContent,/Six-hour/);
at(kickoff);
assert.equal(button.hidden,false);
assert.match(detail.textContent,/result unknown.*Six-hour score check.*6:30 AM ET.*11:30:00.000001 UTC/s);
updateMatchupTiming(label,card,kickoff);
assert.equal(label.textContent,"Start time passed · result unknown");
at("2026-11-01T11:30:00Z");
assert.doesNotMatch(detail.textContent,/due now/i);
at(due);
assert.match(detail.textContent,/due now.*newer review/is);
let focused;
fields.match = {focus(){focused="match"}};
document.activeElement = button;
at(built);
assert.equal(focused, "match");
assert.equal(button.hidden, true);
document.activeElement = null;
at(kickoff);
for (const key of ["score","earlyScore"]) fields[key+"Query"].focus=()=>{focused=key};
picker.value = "";
const click = () => handlers.click({target:{closest:()=>button}});
dirty = true;
fields.chance = {validity:{badInput:true},reportValidity:()=>false};
Date.now = () => Date.parse("2026-11-01T06:00:00Z");
click();
assert.equal(page,"Board");
dirty = false;
for (const prefix of ["earlyScore","score"]) {
  page = "Board";
  at(kickoff);
  if (prefix === "score") Date.now = () => Date.parse("2026-11-01T11:30:00.001Z");
  configure = () => updateScoreChecks(reviewClock());
  click();
  assert.equal(page,"Health");
  assert.equal(focused,prefix);
  assert.equal(fields[prefix+"Query"].value,"Event 10");
  const panel = fields[prefix+"Checks"];
  assert.equal(panel.open,true);
  assert.deepEqual(panel.querySelectorAll("li").filter(r=>!r.hidden)
    .map(r=>reminderRows.get(r).reminder.id),["10"]);
}
assert.equal(JSON.stringify(d), before);
""")

    def test_reminder_forecast_follows_exact_weekly_id_across_six_hours(self):
        self.run_score_script(r"""
league="cfb";
const utc=s=>"2026-10-31T"+s+"+00:00";
data.built=utc("12:00:00.000001");
const updated=utc("11:00:00");
const times=["07:00:00.000001","07:00:00.000002","08:00:00","12:00:00.000002","06:00:00"];
const ids=["02","2","3","4","5"];
d.weeklyV1=times.map((t,i)=>[ids[i],0,"A","B",utc(t),null]);
d.notebookChecks=Object.fromEntries(d.weeklyV1.map(([id,,,,time])=>
  [id,{time,updated,overdue:id==="5",archive:id==="02"?"Score recorded":id==="3"?"Reconstructed archive":"No score"}]));
d.audit={weeklyCount:5,verified:0,overdue:1,inventory:{weeks:[
  {week:0,updated,games:5,missing:5,verified:0,unverified:0,overdue:1}]},
  gaps:[{id:"5",time:utc(times[4]),away:"A",home:"B",week:0,updated,archive:"No score",final:false}],
  pendingForecasts:{"02":"Flagged freeze","2":"Same-minute live match","5":"Missing freeze"}};
d.evaluation={finals:0};
const original=JSON.stringify(d);
const early=fields.earlyScoreForecast, due=fields.scoreForecast;
picker.value="";
assert.match(scoreFilters("earlyScore"),/earlyScoreForecast.*aria-describedby="earlyScoreForecastHelp"/);
assert.match(scoreFilters("score"),/scoreForecast.*aria-describedby="scoreForecastHelp"/);
assert.match(scoreFilters("score"),/scoreCommit.*aria-describedby="scoreCommitHelp"/);
assert.match(scoreFilters("score"),/scoreData.*aria-describedby="scoreDataHelp"/);
assert.match(scoreFilters("score"),/scoreArchive.*aria-describedby="scoreArchiveHelp"/);
assert.match(scoreFilters("score"),/id="scoreArchiveHelp">Archive status compares/);
const choose=(control,value)=>{control.value=value;handlers.change({target:control});};
const labels=control=>control.options.map(o=>o.textContent).join(" ");
tick("12:00:00.000002");
assert.deepEqual(visible(),ids.slice(0,4));
assert.match(labels(early),/With a forecast check .2.*Flagged freeze .1.*Same-minute live match .1/);
assert.doesNotMatch(labels(early),/Missing freeze/);
assert.match(rows()[0].parts.join(""),/Ungraded forecast · Flagged freeze/);
choose(early,"checked");
assert.deepEqual(visible(),["02","2"]);
assert.match(fields.earlyScoreCheckCount.textContent,/Weekly final needed .1.*Both sources needed .1/);
fields.earlyScoreArchive.value="Score recorded";
filterScoreChecks("earlyScore");
assert.deepEqual(visible(),["02"]);
assert.match(fields.earlyScoreCheckCount.textContent,/Weekly final needed .1.*Both sources needed .0/);
fields.earlyScoreArchive.value="";
choose(early,"Flagged freeze");
tick("13:00:00.000001");
assert.deepEqual(visible(),[]);
assert.equal(early.value,"Flagged freeze");
assert.match(labels(early),/Flagged freeze .0/);
assert.match(labels(due),/Flagged freeze .1/);
choose(due,"Flagged freeze");
tick("13:00:00.000002");
assert.deepEqual(shownDue(),["02"]);
assert.match(fields.scoreCheckCount.textContent,/Weekly final needed .1.*Both sources needed .0/);
assert.equal(dueRows()[0].dataset.forecast,"Flagged freeze");
assert.equal(dueRows()[1].dataset.forecast,"Same-minute live match");
tick("18:00:00.000002");
choose(due,"checked");
assert.deepEqual(shownDue(),["02","2"]);
assert.doesNotMatch(dueRows().slice(2).map(r=>r.parts.join("")).join(""),/Ungraded forecast/);
fields.scoreQuery.focus=()=>{};
showScoreCheck("4");
assert.equal(due.value,"");
assert.deepEqual(shownDue(),["4"]);
assert.match(fields.scoreCheckCount.textContent,/Weekly final needed .0.*Both sources needed .1/);
tick("12:00:00.000001");
assert.equal(JSON.stringify(d),original);
""")

    def test_reminder_shortcut_tracks_only_the_exact_early_search(self):
        self.run_score_script(r"""
league="cfb";
data.built="2026-10-31T12:00:00.000001+00:00";
const start="2026-10-31T07:00:00.000001+00:00", later="2026-10-31T07:30:00+00:00";
const updated="2026-10-31T11:00:00+00:00";
d.weeklyV1=[["12",0,"A","B",start,null],["1",0,"C","D",later,null]];
d.evaluation={finals:0};
d.audit={weeklyCount:2,verified:0,overdue:0,gaps:[],inventory:{weeks:[
  {week:0,games:2,verified:0,missing:2,unverified:0,updated}]},
  pendingForecasts:{"1":"Flagged freeze","12":"Earlier live match"}};
d.notebookChecks=Object.fromEntries(d.weeklyV1.map(([id,,,,time])=>
  [id,{time,updated,overdue:false,archive:"No score"}]));
const before=JSON.stringify(d);
const button=fields.movedReminder={id:"movedReminder",hidden:true,dataset:{}};
fields.scoreQuery.focus=()=>document.activeElement=fields.scoreQuery;
fields.nextScoreCheck.focus=()=>document.activeElement=fields.nextScoreCheck;
const click=()=>handlers.click({target:{closest:()=>button}});
const earlyQuery=fields.earlyScoreQuery;
earlyQuery.value="Event 1";
fields.scoreQuery.value="Event 12";
tick("13:00:00.000001");
assert.equal(button.hidden,true);
earlyQuery.value="12";
filterScoreChecks("earlyScore");
assert.equal(button.hidden,true);
earlyQuery.value=" Event  12 ";
filterScoreChecks("earlyScore");
assert.equal(button.hidden,false);
assert.match(button.textContent,/event 12/);
fields.scoreForecast.value="Earlier live match";
earlyQuery.value="Event 1";
filterScoreChecks("earlyScore");
assert.equal(button.hidden,true);
tick("13:30:00");
assert.equal(fields.earlyScoreChecks.hidden,true);
assert.equal(button.hidden,false);
assert.match(button.textContent,/event 1$/);
assert.equal(fields.scoreQuery.value,"Event 12");
assert.equal(fields.scoreForecast.value,"Earlier live match");
reviewClock=()=>preciseInstant(later,6);
click();
assert.equal(fields.scoreQuery.value,"Event 1");
assert.equal(fields.scoreForecast.value,"");
assert.deepEqual(shownDue(),["1"]);
assert.equal(document.activeElement,fields.scoreQuery);
document.activeElement=button;
reviewClock=()=>preciseInstant(start,6);
click();
assert.equal(button.hidden,true);
assert.equal(document.activeElement,fields.nextScoreCheck);
assert.equal(JSON.stringify(d),before);
""")

    def test_reminder_forecast_fails_closed_without_losing_score_search(self):
        self.run_score_script(r"""
league="cfb";
data.built="2026-10-31T12:00:00.000001+00:00";
const start="2026-10-31T07:00:00+00:00";
d.weeklyV1=[["1",0,"A","B",start,null]];
d.evaluation={finals:0};
d.audit={weeklyCount:1,verified:0,overdue:0,gaps:[],inventory:{weeks:[
  {week:0,games:1,verified:0,missing:1,unverified:0,updated:data.built}]}};
d.notebookChecks={"1":{time:start,updated:data.built,overdue:false,archive:"No score"}};
const early=fields.earlyScoreForecast;
for(const invalid of [undefined,{},null,{"1":"<private>"},{"1":"Flagged freeze","01":"Flagged freeze"}]){
  if(invalid===undefined)delete d.audit.pendingForecasts;
  else d.audit.pendingForecasts=invalid;
  tick("13:00:00");
  early.value="checked";
  tick("12:00:00.000001");
  assert.deepEqual(visible(),["1"]);
  assert.equal(early.value,"");
  assert.equal(early.closest("label").hidden,true);
  assert.equal(fields.earlyScoreForecastHelp.hidden,invalid===undefined);
  assert.doesNotMatch(rows()[0].parts.join(""),/Ungraded forecast|private/);
}
d.audit.pendingForecasts={"1":"Flagged freeze"};
d.notebookChecks["1"].archive="Ambiguous event identity";
tick("13:00:00");
assert.deepEqual(shownDue(),["1"]);
assert.equal(fields.scoreForecast.closest("label").hidden,true);
assert.match(fields.scoreForecastHelp.textContent,/unavailable/);
d.notebookChecks["1"].updated="2026-10-31T12:00:00+00:00";
tick("12:00:00.000001");
assert.match(fields.earlyScoreCheckCount.textContent,/Archive status unavailable .1/);
assert.doesNotMatch(fields.earlyScoreCheckCount.textContent,/Both sources needed .1/);
""")

    def test_score_reminder_exposes_board_commit_timing(self):
        self.run_score_script(r"""
league="cfb";
const utc=s=>"2026-10-31T"+s+"+00:00";
data.built=utc("12:00:00.000001");
d.weeklyV1=[["1",0,"A","B",utc("07:00:00"),null],["2",0,"C","D",utc("13:00:00"),null]];
d.notebookChecks=Object.fromEntries(d.weeklyV1.map(([id,,away,home,time])=>
  [id,{time,updated:utc("11:00:00"),overdue:false,archive:"No score"}]));
d.audit={boardCommittedAt:utc("12:00:00"),weeklyCount:2,verified:0,overdue:0,gaps:[],inventory:{weeks:[
  {week:0,games:2,missing:2,verified:0,unverified:0,updated:utc("11:00:00")}]},
  pendingForecasts:{}};
d.evaluation={finals:0};
const before=JSON.stringify(d);
tick("13:00:00.000002");
assert.match(fields.earlyScoreCommit.options.map(o=>o.textContent).join(" "),/Before kickoff .1/);
assert.doesNotMatch(fields.earlyScoreCommit.options.map(o=>o.textContent).join(" "),/At or after score check/);
fields.earlyScoreCommit.value="Before kickoff";
filterScoreChecks("earlyScore");
assert.deepEqual(visible(),["2"]);
assert.match(rows()[0].parts.join(""),/Review commit · Before kickoff/);
tick("20:00:00");
assert.match(fields.scoreCommit.options.map(o=>o.textContent).join(" "),/Before kickoff .1.*After kickoff, before score check .1/);
fields.scoreCommit.value="After kickoff, before score check";
filterScoreChecks("score");
assert.deepEqual(shownDue(),["1"]);
assert.equal(JSON.stringify(d),before);
""")

    def test_score_reminder_labels_commit_at_or_after_check(self):
        self.run_score_script(r"""
league="cfb";
const utc=s=>"2026-10-31T"+s+"+00:00";
data.built=utc("12:00:00.000001");
d.weeklyV1=[["1",0,"A","B",utc("07:00:00"),null]];
d.notebookChecks={"1":{time:utc("07:00:00"),updated:utc("11:00:00"),overdue:false,archive:"No score"}};
d.audit={boardCommittedAt:utc("20:00:00"),weeklyCount:1,verified:0,overdue:0,gaps:[],inventory:{weeks:[
  {week:0,games:1,missing:1,verified:0,unverified:0,updated:utc("11:00:00")}]},
  pendingForecasts:{}};
d.evaluation={finals:0};
tick("14:00:00");
assert.match(fields.scoreCommit.options.map(o=>o.textContent).join(" "),/At or after score check .1/);
assert.match(dueRows()[0].parts.join(""),/Review commit · At or after score check/);
""")

    def test_score_reminder_labels_commit_at_kickoff(self):
        self.run_score_script(r"""
league="cfb";
const utc=s=>"2026-10-31T"+s+"+00:00";
data.built=utc("12:00:00.000001");
d.weeklyV1=[["1",0,"A","B",utc("07:00:00"),null]];
d.notebookChecks={"1":{time:utc("07:00:00"),updated:utc("11:00:00"),overdue:false,archive:"No score"}};
d.audit={boardCommittedAt:utc("07:00:00"),weeklyCount:1,verified:0,overdue:0,gaps:[],inventory:{weeks:[
  {week:0,games:1,missing:1,verified:0,unverified:0,updated:utc("11:00:00")}]},
  pendingForecasts:{}};
d.evaluation={finals:0};
tick("14:00:00");
assert.match(fields.scoreCommit.options.map(o=>o.textContent).join(" "),/At kickoff .1/);
assert.match(dueRows()[0].parts.join(""),/Review commit · At kickoff/);
""")

    def test_score_reminder_separates_board_data_snapshot_timing(self):
        self.run_score_script(r"""
league="cfb";
const utc=s=>"2026-10-31T"+s+"+00:00";
data.built=utc("12:00:00.000001");
d.generated=utc("07:00:00");
d.weeklyV1=[["1",0,"A","B",utc("07:00:00"),null]];
d.notebookChecks={"1":{time:utc("07:00:00"),updated:utc("11:00:00"),overdue:false,archive:"No score"}};
d.audit={boardCommittedAt:utc("20:00:00"),boardDataGeneratedAt:utc("07:00:00"),weeklyCount:1,verified:0,overdue:0,gaps:[],inventory:{weeks:[
  {week:0,games:1,missing:1,verified:0,unverified:0,updated:utc("11:00:00")}]},
  pendingForecasts:{}};
d.evaluation={finals:0};
tick("14:00:00");
assert.match(fields.scoreData.options.map(o=>o.textContent).join(" "),/At kickoff .1/);
assert.match(dueRows()[0].parts.join(""),/Data snapshot · At kickoff/);
fields.scoreData.value="At kickoff";
filterScoreChecks("score");
assert.deepEqual(shownDue(),["1"]);
""")

    def test_score_reminder_withholds_commit_timing_for_invalid_snapshot_provenance(self):
        self.run_score_script(r"""
league="cfb";
const utc=s=>"2026-10-31T"+s+"+00:00";
data.built=utc("12:00:00");
d.generated=utc("07:00:00");
d.weeklyV1=[["1",0,"A","B",utc("07:00:00"),null]];
d.notebookChecks={"1":{time:utc("07:00:00"),updated:utc("11:00:00"),overdue:false,archive:"No score"}};
d.audit={boardCommittedAt:utc("20:00:00"),boardDataGeneratedAt:utc("07:00:00"),weeklyCount:1,verified:0,overdue:0,gaps:[],inventory:{weeks:[
  {week:0,games:1,missing:1,verified:0,unverified:0,updated:utc("11:00:00")}]},
  pendingForecasts:{}};
d.evaluation={finals:0};
tick("14:00:00");
assert.match(fields.scoreCommit.options.map(o=>o.textContent).join(" "),/At or after score check .1/);
d.audit.boardCommittedAt=utc("06:00:00");
assert.equal(scoreCommitTiming(utc("07:00:00"),utc("13:00:00")),"Timing unavailable");
d.audit.boardCommittedAt=utc("20:00:00");
d.audit.boardDataGeneratedAt=utc("13:00:00");
assert.equal(scoreCommitTiming(utc("07:00:00"),utc("13:00:00")),"Timing unavailable");
d.audit.boardDataGeneratedAt=utc("07:00:00");
d.generated=utc("08:00:00");
assert.equal(scoreCommitTiming(utc("07:00:00"),utc("13:00:00")),"Timing unavailable");
d.generated=utc("07:00:00");
d.audit.boardDataGeneratedAt=null;
assert.equal(scoreCommitTiming(utc("07:00:00"),utc("13:00:00")),"Timing unavailable");
""")

    def test_score_reminder_withholds_invalid_board_data_timing(self):
        self.run_score_script(r"""
league="cfb";
const utc=s=>"2026-10-31T"+s+"+00:00";
data.built=utc("12:00:00");
d.generated=utc("07:00:00");
d.weeklyV1=[["1",0,"A","B",utc("07:00:00"),null]];
d.notebookChecks={"1":{time:utc("07:00:00"),updated:utc("11:00:00"),overdue:false,archive:"No score"}};
d.audit={boardCommittedAt:utc("20:00:00"),boardDataGeneratedAt:utc("13:00:00"),weeklyCount:1,verified:0,overdue:0,gaps:[],inventory:{weeks:[
  {week:0,games:1,missing:1,verified:0,unverified:0,updated:utc("11:00:00")}]},
  pendingForecasts:{}};
d.evaluation={finals:0};
tick("14:00:00");
assert.match(fields.scoreData.options.map(o=>o.textContent).join(" "),/Timing unavailable .1/);
assert.match(dueRows()[0].parts.join(""),/Data snapshot · Timing unavailable/);
fields.scoreData.value="Timing unavailable";
filterScoreChecks("score");
assert.deepEqual(shownDue(),["1"]);
d.audit.boardDataGeneratedAt=utc("07:00:00");
d.generated=utc("08:00:00");
assert.equal(scoreDataTiming(utc("07:00:00"),utc("13:00:00")),"Timing unavailable");
""")

    def test_score_reminder_withholds_malformed_clock_metadata(self):
        self.run_score_script(r"""
league="cfb";
const utc=s=>"2026-10-31T"+s+"+00:00";
data.built=utc("12:00:00");
d.generated=utc("07:00:00");
d.weeklyV1=[["1",0,"A","B",utc("07:00:00"),null]];
d.notebookChecks={"1":{time:utc("07:00:00"),updated:utc("11:00:00"),overdue:false,archive:"No score"}};
d.audit={boardCommittedAt:utc("20:00:00"),boardDataGeneratedAt:utc("07:00:00"),weeklyCount:1,verified:0,overdue:0,gaps:[],inventory:{weeks:[
  {week:0,games:1,missing:1,verified:0,unverified:0,updated:utc("11:00:00")}]},
  pendingForecasts:{}};
d.evaluation={finals:0};
d.audit.boardCommittedAt="not-a-clock";
tick("14:00:00");
assert.match(fields.scoreData.options.map(o=>o.textContent).join(" "),/Timing unavailable .1/);
assert.match(dueRows()[0].parts.join(""),/Data snapshot · Timing unavailable/);
data.built="not-a-clock";
assert.equal(scoreDataTiming(utc("07:00:00"),utc("13:00:00")),"Timing unavailable");
d.audit.boardCommittedAt=utc("20:00:00");
delete data.built;
assert.equal(scoreDataTiming(utc("07:00:00"),utc("13:00:00")),"Timing unavailable");
""")

    def test_reminder_file_age_at_check_and_after_check(self):
        self.run_score_script("""
league = "cfb";
data.built = "2026-10-31T12:00:00.000001+00:00";
const weeks = ["13:00:00", "13:00:00.000001", "13:00:00.000002"].map((time,week)=>({
  week,games:1,verified:0,missing:1,unverified:0,updated:"2026-10-30T"+time+"+00:00"}));
d.audit = {weeklyCount:3, verified:0, inventory:{weeks}};
d.evaluation = {finals:0};
const kickoffAt = "2026-10-31T07:00:00.000001+00:00";
d.weeklyV1 = weeks.map(({week})=>[String(week+1),week,"A","B",kickoffAt,null]);
d.notebookChecks = Object.fromEntries(d.weeklyV1.map(([id,w])=>
  [id,{time:kickoffAt,updated:weeks[w].updated,overdue:false,archive:w===1?"Score recorded":"No score"}]));
d.audit.gaps=[];
d.audit.pendingForecasts={"1":"Earlier live match","2":"Flagged freeze","3":"Missing freeze"};
const before = JSON.stringify(d);
assert.match(scoreFilters("score"), /id="scoreAge"/);
tick("13:00:00");
assert.equal(dueRows().length,0);
tick("13:00:00.000001");
assert.equal(dueLabel.hidden,false);
assert.deepEqual(dueAge.options.map(o=>o.textContent),[
  "All file ages (3)", "Over 24 hours at check (1)", "Recent at check, over 24 hours now (0)",
  "Within 24 hours now (2)"]);
assert.match(dueRows()[0].parts.join(""), /24-hour limit.*13:00:00 UTC.*Over 24 hours at check/);
assert.doesNotMatch(dueRows()[1].parts.join(""), /Over 24 hours at check/);
dueAge.value="recent";
handlers.change({target:dueAge});
assert.deepEqual(shownDue(),["2","3"]);
const row=dueRows()[1];
const button={dataset:{scoreEvent:"2"}};
row.contains=el=>el===button;
document.activeElement=button;
tick("13:00:00.000002");
assert.equal(dueRows()[1],row);
assert.equal(document.activeElement,dueAge);
assert.deepEqual(shownDue(),["3"]);
tick("13:00:00.000003");
assert.deepEqual(shownDue(),[]);
dueAge.value="since";
handlers.change({target:dueAge});
assert.deepEqual(shownDue(),["2","3"]);
fields.scoreArchive.value="Score recorded";
fields.scoreForecast.value="Flagged freeze";
filterScoreChecks();
assert.deepEqual(shownDue(),["2"]);
assert.equal(dueAge.options[2].textContent,"Recent at check, over 24 hours now (2)");
// Recreate the controls as the Performance round trip would.
const {reminder} = reminderRows.get(row);
const original={time:kickoffAt,away:"A",home:"B",status:"Unverified",weeklyAt:weeks[1].updated};
performanceRoster=()=>new Map([["2",{event:{...reminder,result:null},row:original}]]);
reviewClock=()=>preciseInstant("2026-10-31T13:00:00.000003Z");
fields.scoreFrozen={value:"",closest:()=>({hidden:false})};
fields.scoreArchive.options=[{value:"Score recorded"}];
fields.forwardAudit={};
fields.auditQuery={};
fields.auditRows={after(){},querySelector(){return {focus(){}};}};
let goBack, returned;
document.createElement=()=>({addEventListener(type,fn){goBack=fn;}});
configure=()=>{dueAge.value=fields.scoreArchive.value=fields.scoreForecast.value="";};
auditFilter=()=>{};
focusReminder=id=>{returned=id;};
openScoreReview({...button,isConnected:true},reminder,original);
assert.equal(fields.auditQuery.value,"Event 2");
goBack();
assert.equal(returned,"2");
assert.equal(dueAge.value,"since");
assert.equal(fields.scoreArchive.value,"Score recorded");
assert.equal(fields.scoreForecast.value,"Flagged freeze");
assert.deepEqual(shownDue(),["2"]);
tick("13:00:00.000001");
assert.deepEqual(shownDue(),[]);
assert.equal(dueAge.value,"since");
fields.scoreQuery.focus=()=>{};
showScoreCheck("1");
assert.equal(dueAge.value,"");
assert.equal(fields.scoreForecast.value,"");
assert.deepEqual(shownDue(),["1"]);
assert.equal(JSON.stringify(d),before);
""")

    def test_reminder_age_unavailable_without_weekly_evidence(self):
        self.run_score_script("""
d.audit={};
d.weeklyV1=[["10",0,"A","B","2026-10-31T07:00:00Z",null]];
dueAge.value="old";
tick("13:00:00");
assert.equal(dueLabel.hidden,true);
assert.equal(dueAge.value,"");
assert.deepEqual(shownDue(),["10"]);
assert.doesNotMatch(dueRows()[0].parts.join(""),/24-hour limit/);
""")

    def test_early_file_age_changes_without_replacing_games(self):
        self.run_score_script("""
league = "cfb";
data.built = "2026-10-31T12:00:00.000001+00:00";
const week = (week, games, time) => ({week, games, verified:0, missing:games, unverified:0,
  updated:"2026-10-30T"+time+"+00:00"});
const weeks = [week(0, 2, "13:00:00.000001"), week(1, 1, "12:00:00.000001"),
               week(2, 1, "12:00:00")];
d.audit = {weeklyCount:4, verified:0, inventory:{weeks}};
d.evaluation = {finals:0};
d.weeklyV1 = [0,0,1,2].map((w,i)=>[String(i+1),w,"A","B",
  "2026-10-31T07:00:00.00000"+(i+1)+"+00:00",null]);
d.notebookChecks = Object.fromEntries(d.weeklyV1.map(([id,w,,,time])=>
  [id,{time,updated:weeks[w].updated,overdue:false,archive:id==="3"?"Score recorded":"No score"}]));
const before = JSON.stringify(d);
assert.match(scoreFilters("earlyScore"), /id="earlyScoreAge"/);
assert.doesNotMatch(scoreFilters("score"), /id="earlyScoreAge"/);
picker.value = "";
tick("12:00:00.000001");
assert.equal(ageLabel.hidden, false);
assert.deepEqual(agePicker.options.map(o=>o.textContent), [
  "All file ages (4)", "Over 24 hours now (1)", "Recent now, over 24 hours at check (2)",
  "Within 24 hours at check (1)"]);
assert.match(rows()[1].parts.join(""), /24-hour limit.*13:00:00.000001 UTC/);
agePicker.value = "expiring";
handlers.change({target:agePicker});
assert.deepEqual(visible(), ["2","3"]);
fields.earlyScoreArchive.value = "Score recorded";
filterScoreChecks("earlyScore");
assert.deepEqual(visible(), ["3"]);
const item = rows()[2];
tick("12:00:00.000002");
assert.equal(item, rows()[2]);
assert.deepEqual(visible(), []);
assert.equal(agePicker.options[1].textContent, "Over 24 hours now (2)");
agePicker.value = "old";
handlers.change({target:agePicker});
assert.deepEqual(visible(), ["3"]);
tick("13:00:00.000004");
assert.equal(agePicker.value, "");
assert.equal(JSON.stringify(d), before);
""")

    def test_unverified_snapshot_filter_without_overdue_games_and_exact_commit_times(self):
        self.run_script(r"""
data.built="2026-10-31T12:00:00+00:00";
d.generated="2026-10-31T09:00:00+00:00";
const at="2026-10-31T10:00:00+00:00", before="2026-10-31T09:59:59.999999+00:00";
const base={week:0,away:"A",home:"B",time:at,updated:data.built,final:true,
  reason:"Archive score missing",archive:"No score"};
const gaps=[{...base,id:"1"},{...base,id:"2",time:before,week:1,updated:"2026-10-31T10:00:00.000001+00:00"},
  {...base,id:"3",week:2,time:before,updated:at,archive:"Score recorded",reason:"Score conflict"},
  {...base,id:"4",week:3,time:d.generated,updated:before,archive:"Invalid score",reason:"Score conflict"}];
d.audit={gaps,overdue:0,boardCommittedAt:at};
const original=JSON.stringify(d);
const html=gapTimingFilter(d.audit);
assert.match(html,/At or before kickoff .1./);
assert.match(html,/After kickoff, before weekly update .1./);
assert.match(html,/At or after weekly update .2./);
assert.doesNotMatch(html,/All overdue|Oldest overdue kickoff|Weekly files for overdue games/);
assert.match(gapStatus(gaps[0]),/Board commit.*At or before kickoff.*10:00:00 UTC/s);
assert.match(gapStatus(gaps[1]),/09:59:59.999999 UTC.*10:00:00.000001 UTC/s);
assert.doesNotMatch(gapStatus(gaps[2]),/Six-hour check/);
const dialog={setAttribute(){}};
document.createElement=()=>dialog;
document.body={append(){}};
showReview=()=>{};
showGapReview({}, {gap:gaps[1],index:0});
assert.match(dialog.innerHTML,/Board commit · After kickoff, before weekly update.*10:00:00 UTC/s);
assert.match(dialog.innerHTML,/This game stays in the frozen sample without a grade/);
const fields={gapRows:{querySelectorAll:()=>[]},gapAge:{value:"",options:[]},
  gapPage:{value:"",selectedIndex:0},gapPages:{},gapLookup:{},gapActive:{},
  gapCount:{},gapRange:{},revealGap:{}};
for (const id of ["gapEvidence","gapWeek","gapTeam","gapReason","gapArchive","gapTiming","gapKeys"])
  fields[id]={value:""};
document.getElementById=id=>fields[id];
const select=value=>{
  fields.gapTiming.value=value;
  filterGaps({now:preciseInstant("2026-11-02T13:00:00Z")});
  return displayedGaps.get(fields.gapRows).map(r=>r.id);
};
assert.deepEqual(select("boardPregame"),["1"]);
assert.deepEqual(select("boardBehind"),["2"]);
assert.deepEqual(select("boardCaughtUp"),["3","4"]);
fields.gapEvidence.value="conflict";
assert.deepEqual(select("boardCaughtUp"),["3"]);
assert.equal(JSON.stringify(d),original);
for(const invalid of [undefined,"<bad>", "2026-10-31T12:00:00.000001Z","2026-10-31T08:59:59Z"]){
  d.audit.boardCommittedAt=invalid;
  assert.equal(gapTimingFilter(d.audit),"");
  assert.equal(gapStatus(gaps[0]),"Unverified final");
}
d.audit.boardCommittedAt=at;
assert.equal(gapStatus({...gaps[2],time:at,updated:data.built}),"Unverified final");
assert.equal(gapStatus({...base,updated:at}),"Unverified final");
""")

    def test_overdue_snapshot_filter_preserves_microseconds_and_evidence(self):
        self.run_script(r"""
data.built="2026-10-31T12:00:00.000001+00:00";
const at="2026-10-31T10:00:00.000001+00:00", earlier="2026-10-31T10:00:00+00:00";
const base={time:"2026-10-31T04:00:00.000001+00:00",updated:at,week:0,
  away:"Alpha",home:"Beta",final:false,archive:"No score",reason:"Score missing"};
const later="2026-10-31T04:00:00.000002+00:00";
const gaps=[{...base,id:"both"},{...base,id:"board",updated:earlier,week:1},
  {...base,id:"weekly",time:later,updated:"2026-10-31T11:00:00+00:00",week:2},
  {...base,id:"neither",time:later,updated:earlier,week:1},
  {...base,id:"recorded",updated:earlier,week:1,archive:"Score recorded"},{...base,id:"final",final:true}];
d.generated=earlier;
d.audit={gaps,overdue:5};
assert.doesNotMatch(gapTimingFilter(d.audit),/Board commit only/);
assert.doesNotMatch(gapStatus(gaps[1]),/Board commit/);
d.audit.boardCommittedAt=at;
d.audit.sameScoreFiles={previous:earlier,files:{board:0}};
d.audit.scheduleCommittedAt="2026-10-31T11:00:00Z";
const original=JSON.stringify(d);
const html=gapTimingFilter(d.audit);
assert.match(html,/Board commit only \(2\)/);
assert.match(html,/Weekly file only \(1\)/);
assert.match(html,/Both timestamps \(1\)/);
assert.match(html,/Neither timestamp \(1\)/);
assert.match(gapStatus(gaps[1]),/Six-hour check.*10:00:00.000001 UTC.*Board commit.*10:00:00.000001 UTC/s);
assert.match(gapStatus(gaps[1]),/Check a weekly file generated/);
assert.match(gapStatus(gaps[1]),/Archive week 0.*identical.*10:00:00 UTC/);
assert.doesNotMatch(gapStatus(gaps[4]),/identical/);
assert.match(html,/Schedule commit reached six hours, weekly file did not \(3\)/);
assert.match(gapStatus(gaps[1]),/Schedule commit.*11:00:00 UTC.*weekly file predates/s);
assert.doesNotMatch(gapStatus(gaps[0]),/weekly file predates/);
assert.match(html,/Unchanged archive file across six hours \(1\)/);
assert.doesNotMatch(gapStatus(gaps[2]),/Check a weekly file generated/);
assert.doesNotMatch(gapStatus(gaps[5]),/Six-hour check/);
const fields={gapRows:{querySelectorAll:()=>[]},gapAge:{value:"",options:[]},
  gapPage:{value:"",selectedIndex:0},gapPages:{},gapLookup:{},gapActive:{},
  gapCount:{},gapRange:{},revealGap:{}};
for (const id of ["gapEvidence","gapWeek","gapTeam","gapReason","gapArchive","gapTiming","gapKeys"])
  fields[id]={value:""};
document.getElementById=id=>fields[id];
const visible=()=>displayedGaps.get(fields.gapRows).map(r=>r.id);
fields.gapTiming.value="sixBoard";
handlers.change({target:{id:"gapTiming"}});
assert.deepEqual(visible(),["board","recorded"]);
fields.gapTiming.value="sixSchedule";
filterGaps();
assert.deepEqual(visible(),["board","neither","recorded"]);
fields.gapEvidence.value="weekly";
filterGaps();
assert.deepEqual(visible(),["recorded"]);
fields.gapEvidence.value="";
fields.gapTiming.value="sixUnchanged";
filterGaps();
assert.deepEqual(visible(),["board"]);
fields.gapTiming.value="sixBoard";
fields.gapEvidence.value="both";
filterGaps({now:preciseInstant("2026-11-02T13:00:00Z")});
assert.deepEqual(visible(),["board"]);
assert.equal(JSON.stringify(d),original);
d.audit.boardCommittedAt="<bad>";
assert.doesNotMatch(gapStatus(gaps[1]),/<bad>|Board commit/);
assert.doesNotMatch(gapTimingFilter(d.audit),/Board commit only/);
""")

    def test_identical_weekly_file_filters_follow_schedule_without_board_clock(self):
        self.run_script(r"""
data.built="2026-10-31T12:00:00.000001+00:00";
const earlier="2026-10-31T10:00:00+00:00", updated="2026-10-31T08:00:00+00:00";
const base={week:0,updated,final:false,archive:"No score",time:"2026-10-31T04:00:00+00:00"};
const gaps=[base,{...base,time:"2026-10-31T04:00:00.000001+00:00",archive:"Score recorded"},
  {...base,time:"2026-10-31T05:00:00+00:00"},{...base,time:"2026-10-31T05:00:00.000001+00:00"},
  {...base,week:1},{...base,final:true},{...base,updated:earlier}];
const proof={previous:earlier,weeks:[0]};
const summary={previous:"abcdef1234",same:1,newer:1,conflicts:[],identicalFiles:proof};
d.audit={gaps,overdue:6,scheduleCommittedAt:"2026-10-31T11:00:00Z",scheduleComparison:summary,
  inventory:{weeks:[{week:0,updated},{week:1,updated}]}};
const original=JSON.stringify(d);
const filter=key=>gaps.filter(g=>matchesGapTiming(g,key));
assert.deepEqual(filter("weeklyAlreadyDue"),[gaps[0]]);
assert.deepEqual(filter("weeklyNewlyDue"),[gaps[1],gaps[2]]);
assert.deepEqual(filter("sixSchedule"),[...gaps.slice(0,3),gaps[4]]);
assert.match(gapTimingFilter(d.audit),/Same weekly file · already due \(1\)/);
assert.match(gapTimingFilter(d.audit),/Same weekly file · newly due \(2\)/);
assert.match(gapStatus(base),/identical.*10:00:00 UTC.*already due/s);
assert.match(gapStatus(gaps[1]),/identical.*10:00:00 UTC.*newly due/s);
assert.doesNotMatch(gapStatus(gaps[4]),/identical/);
assert.equal(JSON.stringify(d),original);
d.audit.boardCommittedAt="2026-10-31T12:00:00Z";
d.generated=updated;
assert.match(gapStatus(base),/Board commit.*identical/s);
for(const bad of [undefined,{...proof,previous:"<bad>"},{...proof,previous:d.audit.scheduleCommittedAt},
  {...proof,weeks:[false]},{...proof,weeks:[0,0]},{...proof,previous:"2026-10-31T07:59:59Z"}]){
  summary.identicalFiles=bad;
  assert.doesNotMatch(gapTimingFilter(d.audit),/Same weekly file/);
  assert.doesNotMatch(gapStatus(base),/identical|<bad>/);
}
summary.identicalFiles=proof;
summary.conflicts=[0];
assert.deepEqual(filter("weeklyAlreadyDue"),[]);
""")

    def test_overdue_kickoff_filters_use_build_time_and_keep_ties_across_weeks(self):
        self.run_script(r"""
data.built="2026-10-31T12:00:00.000001+00:00";
const base = {time:"2026-10-30T11:00:00.000001+00:00", updated:data.built, week:0,
  away:"Alpha", home:"Beta", final:false, archive:"No entry", reason:"Score missing"};
const gaps = [
  {...base,id:"later",time:"2026-10-30T12:00:00.000002+00:00"},
  ...Array.from({length:50}, (_,i)=>({...base,id:"final"+i,final:true})),
  {...base,id:"boundary",time:"2026-10-30T12:00:00.000001+00:00"},
  {...base,id:"first",archive:"Score recorded"},
  {...base,id:"near",time:"2026-10-30T11:00:00.000002+00:00"},
  {...base,id:"tied",week:1},
];
d.audit = {gaps,overdue:5,oldestPending:base.time};
const before = JSON.stringify(d);
const html = gapTimingFilter(d.audit);
assert.ok(html.includes("Oldest overdue kickoff (2)"));
assert.ok(html.includes("Overdue · 24h+ since kickoff (4)"));
const fields = {gapRows:{querySelectorAll:()=>[]},gapAge:{value:"",options:[]},
  gapPage:{value:"",selectedIndex:0},gapPages:{},gapLookup:{},gapActive:{},
  gapCount:{},gapRange:{},revealGap:{}};
for (const id of ["gapEvidence","gapWeek","gapTeam","gapReason","gapArchive","gapTiming","gapKeys"])
  fields[id]={value:""};
document.getElementById=id=>fields[id];
const visible=()=>displayedGaps.get(fields.gapRows).map(r=>r.id);
fields.gapTiming.value="oldest";
handlers.change({target:{id:"gapTiming"}});
assert.deepEqual(visible(),["first","tied"]);
fields.gapEvidence.value="weekly";
filterGaps();
assert.deepEqual(visible(),["first"]);
fields.gapEvidence.value="";
fields.gapTiming.value="dayOld";
filterGaps({now:preciseInstant("2026-11-02T13:00:00+00:00")});
assert.deepEqual(visible(),["boundary","first","near","tied"]);
assert.equal(JSON.stringify(d),before);
assert.equal(gapTimingFilter({gaps:[gaps[1]],overdue:0}),"");
assert.doesNotMatch(gapTimingFilter({gaps:[gaps[0]],overdue:1,oldestPending:gaps[0].time}),
  /24h\+ since kickoff \(/);
""")

    def test_score_shortcuts_open_matching_evidence_and_restore_focus(self):
        self.run_script(r"""
const old = "2026-10-27T09:00:00+00:00";
const base = {time:old, updated:"2026-10-31T10:00:00+00:00", week:0, away:"A", home:"B",
  final:true, archive:"Score recorded", reason:"Score conflict"};
const gaps = [
  {...base,id:"one"}, {...base,id:"two",week:2},
  {...base,id:"invalid",archive:"Invalid score"},
  {...base,id:"missing",archive:"Incomplete score"},
  {...base,id:"waiting",final:false,reason:"Post-kickoff file missing score"},
  {...base,id:"both",final:false,archive:"No entry",reason:"Post-kickoff file missing score"},
];
d.audit = {gaps,overdue:2};
const before = JSON.stringify(d);
const html = scoreGapShortcuts(d.audit);
assert.match(html,/Scores disagree \(2\)/);
assert.match(html,/Weekly final needed \(1\)/);
assert.match(html,/Both sources needed \(1\)/);
assert.doesNotMatch(html,/invalid|missing|waiting|Archive confirmation/);
assert.equal(scoreGapShortcuts({gaps:gaps.slice(2,4),overdue:0}),"");
assert.equal(scoreGapShortcuts({gaps,overdue:1}),"");
const fields = {gapRows:{querySelectorAll:()=>[]},resultGaps:{open:false},returnScoreGap:{},
  gapAge:{value:"old",options:[]},gapPage:{value:"",selectedIndex:0},gapPages:{},
  gapLookup:{},gapActive:{},gapCount:{},gapRange:{},revealGap:{}};
for (const id of ["gapEvidence","gapWeek","gapTeam","gapReason","gapArchive","gapTiming","gapKeys"])
  fields[id]={value:"prior"};
for (const key of ["conflict","weekly","both"]) {
  assert.ok(html.includes('id="score-gap-'+key+'"'));
  assert.ok(html.includes('data-score-gap="'+key+'"'));
  fields["score-gap-"+key]={id:"score-gap-"+key,dataset:{scoreGap:key}};
}
for(const field of Object.values(fields)) field.focus=()=>document.activeElement=field;
document.getElementById=id=>fields[id];
const click=b=>handlers.click({target:{closest:()=>b}});
page="Board";
let visits=0;
configure=()=>{visits++;};
dirty=true;
save=()=>false;
click(fields["score-gap-conflict"]);
assert.equal(page,"Board");
dirty=false;
for (const [key,ids] of [["conflict",["one","two"]],["weekly",["waiting"]],["both",["both"]]]) {
  const button=fields["score-gap-"+key];
  click(button);
  assert.equal(page,"Health");
  assert.equal(fields.resultGaps.open,true);
  assert.equal(fields.gapEvidence.value,key);
  assert.equal(fields.gapActive.textContent,"1 active filter");
  assert.deepEqual(displayedGaps.get(fields.gapRows).map(r=>r.id),ids);
  assert.equal(document.activeElement,fields.gapEvidence);
  assert.equal(fields.returnScoreGap.hidden,false);
  click({id:"returnScoreGap",dataset:{}});
  assert.equal(document.activeElement,button);
}
assert.equal(visits,1);
click({id:"clearGaps",dataset:{}});
assert.equal(fields.returnScoreGap.hidden,true);
assert.equal(JSON.stringify(d),before);
""")

    def test_recent_results_open_exact_gap_and_restore_kickoff_focus(self):
        self.run_script(r"""
league="cfb";
const base={week:0,away:"A",home:"B",final:true,archive:"Score recorded",reason:"Score conflict",
  time:"2026-10-31T05:00:00Z",updated:"2026-10-31T11:00:00Z"};
d.audit={overdue:0,gaps:[{...base,id:"2"},{...base,id:"02"},{...base,id:"20"}]};
const before=JSON.stringify(d);
const kickoff={open:false};
const link={dataset:{recentEvent:"02",recentTarget:"gap"},closest:()=>kickoff,
  focus(){document.activeElement=this;}};
const back={dataset:{},hidden:true};
const fields={gapRows:{querySelectorAll:()=>[]},resultGaps:{open:false},gapAge:{value:"",options:[]},
  gapPage:{value:"",selectedIndex:0},gapPages:{},gapLookup:{},gapActive:{},gapCount:{},gapRange:{},revealGap:{},
  gapTeam:{value:"old",focus(){document.activeElement=this;}},gapWeek:{value:"0"},gapEvidence:{value:"both"},
  gapReason:{value:""},gapArchive:{value:""},recentResults:{open:false},"recent-event-02":link,gapRecentBack:back};
document.getElementById=id=>fields[id];
const click=b=>handlers.click({target:{closest:()=>b}});
click(link);
assert.ok(fields.resultGaps.open);
assert.equal(fields.gapTeam.value,"Event 02");
assert.equal(fields.gapWeek.value,"0");
assert.equal(fields.gapEvidence.value,"");
assert.deepEqual(displayedGaps.get(fields.gapRows).map(r=>r.id),["02"]);
assert.equal(document.activeElement,fields.gapTeam);
assert.equal(back.hidden,false);
click(back);
assert.ok(fields.recentResults.open && kickoff.open);
assert.equal(document.activeElement,link);
const withdrawn=fields["withdrawal-event-02"]={...link,focus(){document.activeElement=this;}};
const returnLink=fields.gapWithdrawalBack={dataset:{},hidden:true};
fields.weeklyRevision={open:false};
click(withdrawn);
assert.equal(returnLink.hidden,false);
assert.deepEqual(displayedGaps.get(fields.gapRows).map(r=>r.id),["02"]);
click(returnLink);
assert.ok(fields.weeklyRevision.open);
assert.equal(document.activeElement,withdrawn);
fields.gapTeam.value="02";
filterGaps();
assert.equal(back.hidden,true);
assert.equal(returnLink.hidden,true);
assert.equal(JSON.stringify(d),before);
""")

    def test_recent_results_open_current_score_list_across_six_hour_deadline(self):
        self.run_score_script(r"""
league="nfl";
const id="2026_01_A_B", other="2026_01_A_BB";
d.audit={};
d.weeklyV1=[id,other].map(k=>[k,1,"A","B","2026-10-31T07:00:00.000001Z",null]);
const before=JSON.stringify(d);
const kickoff={open:false};
const link={dataset:{recentEvent:id,recentTarget:"check"},closest:()=>kickoff,
  focus(){document.activeElement=this;}};
fields["recent-event-"+id]=link;
fields.recentResults={open:false};
const click=b=>handlers.click({target:{closest:()=>b}});
for(const prefix of ["earlyScore","score"]){
  fields[prefix+"RecentBack"]={dataset:{},hidden:true};
  const input=fields[prefix+"Query"];
  input.dataset={};
  input.focus=()=>document.activeElement=input;
}
tick("12:59:59");
picker.value="later";
agePicker.value="old";
for(const prefix of ["earlyScore","score"]){
  const input=fields[prefix+"Query"];
  const back=fields[prefix+"RecentBack"];
  fields[prefix+"Timing"].value="After kickoff";
  fields[prefix+"Archive"].value="Score recorded";
  reviewClock=()=>preciseInstant(prefix==="earlyScore"?"2026-10-31T13:00:00Z":"2026-10-31T13:00:00.000001Z");
  click(link);
  assert.equal(document.activeElement,input);
  assert.equal(input.value,"Event "+id);
  const panel=fields[prefix+"Checks"];
  assert.ok(panel.open && !panel.hidden);
  assert.deepEqual(panel.querySelectorAll("li").filter(r=>!r.hidden).map(r=>reminderRows.get(r).reminder.id),[id]);
  assert.equal(back.hidden,false);
  click(back);
  assert.ok(fields.recentResults.open && kickoff.open);
  assert.equal(document.activeElement,link);
  input.value="Event "+other;
  filterScoreChecks(prefix);
  assert.equal(back.hidden,true);
  if(prefix==="earlyScore"){
    click(link);
    fields.scoreQuery.value="another reminder";
    panel.contains=el=>el===input;
    fields.recentResults.open=kickoff.open=false;
    tick("13:00:00.000001");
    assert.ok(panel.hidden);
    assert.equal(document.activeElement,link);
    assert.ok(fields.recentResults.open && kickoff.open);
    assert.equal(fields.scoreQuery.value,"another reminder");
    // Leave the list on the previous tick. The next click must move it
    // to the due list even if the periodic update has not run yet.
    tick("13:00:00");
    assert.equal(fields.scoreChecks.hidden,true);
  }
}
assert.equal(JSON.stringify(d),before);
""")

    def test_recent_results_keep_verified_games_when_there_are_no_gaps(self):
        self.run_script("""
{
league = "nfl";
data.built = "2026-10-31T12:00:00+00:00";
d.weeklyV1 = [["2026_01_A_B",1,"A","B","2026-10-30T12:00:00.000001+00:00",[0,7]]];
d.audit = {weeklyCount:1,verified:1,overdue:0,undated:0,gaps:[],
  inventory:{weeks:[{week:1,games:1,verified:1,unverified:0,missing:0,updated:data.built}]}};
d.evaluation = {finals:1};
d.notebookChecks = {};
const html = resultSummary(d.audit);
assert.match(html,/Weekly kickoffs in past 24h · 1 start</);
assert.match(html,/Event 2026_01_A_B<br>Verified final/);
assert.doesNotMatch(html,/Check from|Overdue since|id="resultGaps"|data-recent-event/);
data.built="2026-10-31T12:00:00.000001+00:00";
assert.equal(recentResults(),"");
}
""")

    def test_pending_forecast_filter_includes_older_overdue_only_with_exact_evidence(self):
        self.run_script(r"""
league="cfb";
data.built="2026-10-31T12:00:00.000001+00:00";
const updated="2026-10-31T11:00:00+00:00";
const old="2026-10-30T12:00:00.000001+00:00", recent="2026-10-30T12:00:00.000002+00:00";
const early="2026-10-31T10:00:00+00:00";
const gaps=[["1",old,"Score recorded"],["2",recent,"No score"],["3",old,"Reconstructed archive"],
  ["4",old,"Score recorded"]].map(([id,time,archive])=>({id,time,archive,week:0,updated,away:"A",home:"B",
    final:id==="4",reason:id==="4"?"Score conflict":"Missing score"}));
d.weeklyV1=gaps.map(g=>[g.id,0,"A","B",g.time,g.final?"unverified":null]);
d.weeklyV1.push(["5",0,"A","B",early,null]);
d.evaluation={finals:1};
const pending={"1":"Flagged freeze","2":"Earlier live match","5":"Missing freeze"};
d.audit={weeklyCount:5,verified:0,overdue:3,gaps,pendingForecasts:pending,inventory:{weeks:[
  {week:0,games:5,verified:0,unverified:1,missing:4,overdue:3,updated}]}};
d.notebookChecks=Object.fromEntries(gaps.map(g=>[g.id,{time:g.time,updated,archive:g.archive,overdue:!g.final}]));
d.notebookChecks["5"]={time:early,updated,archive:"No score",overdue:false};
const original=JSON.stringify(d);
const fields={resultGaps:{},gapRows:{querySelectorAll:()=>[]},gapForecastControls:{},
  gapAge:{value:"",options:[]},gapPage:{value:"",selectedIndex:0},gapPages:{},
  gapLookup:{},gapActive:{},gapCount:{},gapRange:{},revealGap:{}};
for(const id of ["gapTeam","gapWeek","gapEvidence","gapForecast","gapTiming","gapArchive","gapReason"])
  fields[id]={value:""};
document.getElementById=id=>fields[id];
const shown=()=>displayedGaps.get(fields.gapRows).map(g=>g.id);
const select=value=>{
  fields.gapForecast.value=value;
  handlers.change({target:{id:"gapForecast"}});
};
assert.match(resultSummary(d.audit),/id="gapForecastControls"/);
const recentHtml=recentResults();
assert.match(recentHtml,/past 24h · 2 starts/);
assert.doesNotMatch(recentHtml,/Flagged freeze/);
showGaps();
assert.match(fields.gapForecastControls.innerHTML,/All overdue forecast checks .2.*Earlier live match.*Flagged freeze/s);
assert.doesNotMatch(fields.gapForecastControls.innerHTML,/Missing freeze/);
assert.equal((fields.gapRows.innerHTML.match(/Ungraded forecast ·/g)||[]).length,2);
select("checked");
assert.deepEqual(shown(),["1","2"]);
fields.gapTiming.value="dayOld";
select("checked");
assert.deepEqual(shown(),["1"]);
assert.match(fields.gapRows.innerHTML,/Ungraded forecast · Flagged freeze/);
fields.gapTeam.value="Event 2";
filterGaps();
assert.equal(fields.revealGap.hidden,false);
filterGaps({reveal:true});
assert.deepEqual(shown(),["2"]);
assert.equal(fields.gapForecast.value,"checked");
fields.gapTeam.value="";
select("Flagged freeze");
assert.deepEqual(shown(),["1"]);
showGaps();
assert.equal(fields.gapForecast.value,"");
assert.deepEqual(shown(),["1","2","3","4"]);
assert.equal(JSON.stringify(d),original);
d.audit.unverifiedForecasts={"4":"Latest live matchup differs"};
fields.gapRows={querySelectorAll:()=>[]};
showGaps();
assert.match(fields.gapForecastControls.innerHTML,/Unverified final forecast checks .1/);
select("unverified");
assert.deepEqual(shown(),["4"]);
assert.match(fields.gapRows.innerHTML,/Ungraded forecast · Latest live matchup differs/);
select("checked");
assert.deepEqual(shown(),["1","2"]);
delete d.audit.unverifiedForecasts;
for(const bad of [{"2":pending["2"],"5":pending["5"]},{...pending,"1":"<bad>"},
                  {...pending,"3":"Flagged freeze"},{...pending,"4":"Missing freeze"}]){
  d.audit.pendingForecasts=bad;
  fields.gapForecastControls={};
  fields.gapRows={querySelectorAll:()=>[]};
  showGaps();
  assert.match(fields.gapForecastControls.textContent,/unavailable/);
  assert.doesNotMatch(fields.gapRows.innerHTML,/Ungraded forecast ·|<bad>/);
}
""")

    def test_recent_results_group_by_week_and_instant_without_grading(self):
        labels = json.dumps(sorted(PENDING_FORECAST_LABELS))
        self.run_script("const pendingLabels = " + labels + ";" + r"""
{
league = "cfb";
data.built = "2026-10-31T12:00:00.000001+00:00";
const kickoff = "2026-10-31T06:00:00.000001+00:00";
const later = "2026-10-31T06:00:00.000002+00:00";
const updated = "2026-10-31T11:00:00+00:00";
const past = "2026-10-30T12:00:00.000001+00:00";
const after = "2026-10-31T12:00:00.000002+00:00";
const rows = [
  ["11",1,"A","B",kickoff,null],
  ["2",0,"A","B",later,null],
  ["3",0,"A","B",kickoff,[17,17]],
  ["4",0,"A","B",kickoff,"unverified"],
  ["5",0,"A","B",kickoff,null],
  ["6",0,"A","B",past,[21,14]],
  ["7",0,"A","B",after,null],
  ["8",0,"A","B",null,null],
  ["9",0,"<img>","B",data.built,null],
  ["10",0,"A","B","2026-10-30T12:00:00.000002+00:00",[7,0]],
];
d.weeklyV1 = rows;
d.evaluation = {finals:4};
d.audit = {weeklyCount:10,verified:3,overdue:2,undated:1,gaps:[],inventory:{weeks:[
  {week:0,games:9,verified:3,unverified:1,missing:5,overdue:1,undated:1,updated},
  {week:1,games:1,verified:0,unverified:0,missing:1,overdue:1,undated:0,updated:past},
]}};
d.notebookChecks = {};
for(const [id,week,away,home,time,result] of rows) {
  if (Array.isArray(result) || !time || time===after) continue;
  const final = result==="unverified", overdue = time===kickoff && !final;
  const archive = ["2","4","5"].includes(id) ? "Score recorded" : "No score";
  const file = week ? past : updated;
  d.notebookChecks[id] = {time,updated:file,archive,overdue};
  if (overdue || final) d.audit.gaps.push({id,week,away,home,time,updated:file,archive,final,
    reason:final?"Score conflict":"Missing score"});
}
const before = JSON.stringify(d);
const html = recentResults();
d.audit.pendingForecasts={"11":"Earlier live match","2":"Flagged freeze","5":"No eligible live entry","9":"Missing freeze"};
const checked=recentResults();
assert.match(checked,/Event 11.*?Ungraded forecast · Earlier live match/s);
assert.match(checked,/Event 2.*?Ungraded forecast · Flagged freeze/s);
assert.equal((checked.match(/Ungraded forecast ·/g)||[]).length,4);
assert.match(checked,/publication/);
const valid = d.audit.pendingForecasts;
for (const label of pendingLabels) {
  d.audit.pendingForecasts = {...valid, "11":label};
  assert.ok(recentResults().includes("Ungraded forecast · " + label));
}
for (const invalid of [null, {}, {...valid, "11":"<img>"}, {...valid, "2":true},
                       {...valid, "4":"Missing freeze"}, {...valid, "7":"Earlier live match"}]) {
  d.audit.pendingForecasts = invalid;
  assert.match(recentResults(), /Recent kickoff review unavailable/);
  assert.doesNotMatch(recentResults(), /<img>|Ungraded forecast ·/);
}
delete d.audit.pendingForecasts;
assert.match(html,/Weekly kickoffs in past 24h · 7 starts/);
assert.equal((html.match(/data-recent-event=/g)||[]).length,5);
assert.match(html,/data-recent-event="4" data-recent-target="gap"/);
assert.match(html,/data-recent-event="5" data-recent-target="gap"/);
assert.match(html,/data-recent-event="2" data-recent-target="check"/);
assert.doesNotMatch(html,/data-recent-event="(?:3|6|7|8|10)"/);
assert.match(html,/2 verified · 1 unverified final · 2 overdue · 2 in first six hours/);
assert.equal((html.match(/<details/g)||[]).length,6);
assert.ok(html.indexOf("Event 10") < html.indexOf("Event 3"));
assert.ok(html.indexOf("Event 5") < html.indexOf("Event 11"));
assert.ok(html.indexOf("Event 11") < html.indexOf("Event 2"));
assert.match(html,/Overdue since 2026-10-31 12:00:00.000001 UTC/);
assert.match(html,/Check from 2026-10-31 12:00:00.000002 UTC/);
assert.match(html,/Before kickoff/);
assert.match(html,/Verified tie/);
assert.match(html,/Scores disagree/);
assert.match(html,/Both sources needed/);
assert.equal((html.match(/Weekly final needed/g)||[]).length,2);
assert.match(html,/&lt;img&gt;/);
assert.doesNotMatch(html,/<img>|Event [678]\b|17,17/);
Date.now=()=>Date.parse("2026-11-02T12:00Z");
assert.equal(recentResults(),html);
assert.equal(JSON.stringify(d),before);
for (const change of [
  ()=>d.weeklyV1.push(rows[0]),
  ()=>d.audit.inventory.weeks[0].missing++,
  ()=>d.audit.gaps[0].id="12",
  ()=>d.audit.gaps[1].away="X",
  ()=>d.notebookChecks["2"].updated=past,
  ()=>d.notebookChecks["5"].archive="No score",
  ()=>delete d.notebookChecks["9"],
]) {
  d=JSON.parse(before);
  change();
  assert.doesNotMatch(recentResults(),/Event |verified ·|data-recent-event/);
}
}
""")

    def test_overdue_file_links_only_matching_weekly_starts_and_tracks_kickoff(self):
        self.run_script("""
{
league = "cfb";
data.built = "2026-10-31T12:00:00.000001+00:00";
const updated = "2026-10-30T14:00:00+00:00";
const time = "2026-10-31T06:00:00+00:00", archive = "Score recorded";
const at = "2026-10-31T14:00:00+00:00", after = "2026-10-31T14:00:00.000001+00:00";
const end = "2026-11-07T12:00:00.000001+00:00";
const starts = [at,after,end].map((time,i)=>({id:String(i+2), time, weeklyAt:updated,
  away:"A",home:"B",status:"Absent",reason:"Unresolved teams",hidden:true}));
d.weeklyV1 = [time,at,after,end].map((t,i)=>[String(i+1),i===3?1:0,"A","B",t,null]);
d.games = d.weeklyListings = [];
d.evaluation = {finals:0};
d.notebookChecks = {"1":{time,updated,archive,overdue:true}};
d.audit = {starts, end, weeklyCount:4, overdue:1, verified:0, expected:3,
  matched:0, hidden:3, absent:3, withheld:0, onlyBoard:0,
  inventory:{weeks:[0,1].map(week=>({week,updated,games:week?1:3,missing:week?1:3,
    unverified:0,verified:0,overdue:week?0:1}))},
  gaps:[{id:"1",week:0,away:"A",home:"B",time,updated,archive,final:false}]};
const before = JSON.stringify(d);
const show = () => {startTable(d.audit); return overdueWeeks(d.audit,built);};
assert.match(show(),/data-due-starts="0"/);
assert.doesNotMatch(show(),/data-due-starts="1"/);
const jump = {dataset:{dueStarts:"0"},focus(){document.activeElement=this;},
  setAttribute(k,v){this[k]=String(v);},getAttribute(k){return this[k];}};
const fields = {overdueWeeks:{open:false},scheduleStarts:{open:false},startUpcoming:{focus(){document.activeElement=this;}},
  startFreshness:{options:[],value:"old"},startStatus:{value:"Shown"},startQuery:{value:"one"},
  startDate:{value:""},startCount:{},weeklyAge:{classList:{toggle(){}}},
  returnDueStarts:{hidden:true},"due-starts-0":jump};
document.getElementById = id => fields[id];
const rows = starts.map((s,i)=>({querySelector:()=>({dataset:{windowWeek:i===2?"1":"0"}}),contains:()=>false}));
document.querySelectorAll = s=>s==="#scheduleStarts tbody tr"?rows:[];
let now = built;
reviewClock = () => now;
updateStartAges(now);
assert.match(jump.textContent,/2 upcoming.*1 over 24h/);
const click = b=>handlers.click({target:{closest:()=>b}});
click(jump);
assert.equal(document.activeElement,fields.startUpcoming);
assert.equal(fields.startUpcoming.value,"0");
assert.deepEqual(rows.map(r=>r.hidden),[false,false,true]);
assert.equal(fields.returnDueStarts.hidden,false);
now = preciseInstant(at);
updateStartAges(now);
assert.match(jump.textContent,/1 upcoming.*1 over 24h/);
assert.deepEqual(rows.map(r=>r.hidden),[true,false,true]);
click({id:"returnDueStarts",dataset:{}});
assert.equal(document.activeElement,jump);
assert.equal(fields.overdueWeeks.open,true);
updateStartAges(preciseInstant(after));
assert.equal(jump["aria-disabled"],"true");
assert.equal(JSON.stringify(d),before);
starts[0].weeklyAt=data.built;
assert.doesNotMatch(show(),/data-due-starts/);
starts[0].weeklyAt=updated;
d.audit.gaps[0].id="2";
assert.doesNotMatch(show(),/data-due-starts/);
}
""")

    def test_refresh_score_checks_follow_deadline_and_device_clock(self):
        self.run_script(r"""
league="cfb";
data.built="2026-10-31T12:00:00.000001+00:00";
const updated="2026-10-30T13:00:00.000001+00:00";
const times=["07:00:00","07:00:00","12:59:59.999999","13:00:00","13:00:00.000001","19:00:00","21:00:00"]
  .map(t=>"2026-10-31T"+t+"+00:00");
d.weeklyV1=times.map((time,i)=>[String(i),0,"A","B",time,null]);
const starts=times.slice(2).map((time,i)=>({id:String(i+2),time,weeklyAt:updated,away:"A",home:"B",
  status:"Absent",reason:"Unresolved teams",hidden:true}));
d.games=d.weeklyListings=[];
d.evaluation={finals:0};
d.audit={starts,weeklyCount:7,verified:0,overdue:0,matched:0,hidden:5,
  inventory:{weeks:[{week:0,games:7,missing:7,overdue:0,unverified:0,verified:0,updated}]}};
const original=JSON.stringify(d);
const fields={startPriority:{value:"refreshDay",options:[]},startPriorityHelp:{},
  startRefreshFiles:{parentElement:{}},startQuery:{value:"none"},startDate:{value:""},
  startStatus:{value:""},startFreshness:{value:""},startCount:{}};
document.getElementById=id=>fields[id];
document.querySelectorAll=()=>[];
function plan(now) {
  filterStarts([],preciseInstant(now));
  return fields.startRefreshFiles.textContent;
}
startTable(d.audit);
const title={}, list={};
fields.weeklyScorePlan={querySelector:q=>q==="summary"?title:list,contains:()=>false};
function reminders(now) {
  updateWeeklyScorePlan(preciseInstant(now));
  return list.innerHTML;
}
const initial=plan(built);
const tasks=reminders(built);
assert.match(tasks,/Before weekly refresh deadline · 2026-10-31 19:00:00 UTC/);
assert.match(tasks,/At weekly refresh deadline · 2026-10-31 19:00:00 UTC · Separate check needed/);
assert.match(tasks,/After weekly refresh deadline · 2026-10-31 19:00:00 UTC · Separate check needed/);
assert.equal((tasks.match(/Separate check needed/g)||[]).length,4);
assert.match(reminders(times[5]),/Before weekly refresh deadline · 2026-10-31 21:00:00 UTC/);
assert.doesNotMatch(reminders(times[6]),/weekly refresh deadline/);
assert.equal(reminders(built),tasks);
assert.match(initial,/3 score checks before this deadline.*Next check.*9:00 AM ET.*13:00:00 UTC.*2 due.*Last .*18:59:59.999999 UTC/);
assert.match(initial,/Combined file window.*3 checks.*generated at or after 2026-10-31 18:59:59.999999 UTC.*before 2026-10-31 19:00:00 UTC/);
assert.match(initial,/Separate score checks in next 24h · 4 games.*19:00:00 UTC.*1 due at the refresh deadline/);
assert.match(plan(times[3]),/2 reached since build.*Next check.*18:59:59.999999 UTC.*1 due/);
assert.match(plan("2026-10-31T18:59:59.999999Z"),/3 reached since build/);
const moved=plan(times[5]);
assert.match(moved,/5 score checks before this deadline.*4 reached since build.*19:00:00.000001 UTC/);
assert.match(moved,/Combined file window.*5 checks.*19:00:00.000001 UTC.*before 2026-10-31 21:00:00 UTC/);
assert.match(moved,/Separate score checks in next 24h · 2 games.*2026-11-01 01:00:00 UTC/);
assert.doesNotMatch(moved,/due at the refresh deadline/);
assert.equal(plan(times[6]),"");
assert.equal(plan(built),initial);
assert.equal(JSON.stringify(d),original);
d.audit.inventory.weeks[0].missing--;
startTable(d.audit);
assert.doesNotMatch(plan(built),/score checks before this deadline|Separate score checks|Combined file window/);
""")

    def test_weekly_score_plan_changes_when_hidden_deadline_enters_rolling_day(self):
        self.run_script(r"""
league="cfb";
data.built="2026-10-31T12:00:00.000001+00:00";
const updated="2026-10-31T11:00:00+00:00";
const first="2026-11-01T12:00:00.000002+00:00";
const start={id:"2",time:first,weeklyAt:updated,away:"A",home:"B",
  status:"Absent",reason:"Unresolved teams",hidden:true};
d.weeklyV1=[["1",0,"A","B","2026-10-31T11:00:00+00:00",null],["2",0,"A","B",first,null]];
d.games=d.weeklyListings=[];
d.evaluation={finals:0};
d.audit={starts:[start],weeklyCount:2,verified:0,overdue:0,matched:0,hidden:1,
  inventory:{weeks:[{week:0,games:2,missing:2,overdue:0,unverified:0,verified:0,updated}]}};
const title={}, list={};
const panel={querySelector:q=>q==="summary"?title:list,contains:()=>false};
document.getElementById=id=>id==="weeklyScorePlan"?panel:null;
startTable(d.audit);
updateWeeklyScorePlan(built);
const initial=list.innerHTML;
assert.match(initial,/Week 0 · 1 due/);
assert.doesNotMatch(initial,/weekly refresh deadline/);
const entry=preciseInstant(first,-24);
updateWeeklyScorePlan(entry);
assert.match(list.innerHTML,/Before weekly refresh deadline · 2026-11-01 12:00:00.000002 UTC/);
updateWeeklyScorePlan(built);
assert.equal(list.innerHTML,initial);
d.audit.starts.push({...start,id:"3"});
startTable(d.audit);
updateWeeklyScorePlan(entry);
assert.equal(list.innerHTML,initial);
""")

    def test_refresh_score_windows_roll_across_dst_and_keep_schedule_minimum(self):
        self.run_script(r"""
const instant = t => preciseInstant("2026-11-01T"+t+"Z");
const checks = [
  {due:instant("05:30:00"),count:2},
  {due:instant("06:30:00"),count:1},
  {due:instant("07:00:00"),count:2},
  {due:instant("12:00:00.000001"),count:1},
  {due:instant("12:00:00.000002"),count:1},
];
const original=JSON.stringify(checks);
const first=instant("07:00:00");
const plan=(now,minimum)=>refreshScoreWindows(checks,first,now,minimum,2);
const atBuild=plan(preciseInstant("2026-10-31T12:00:00.000001Z"),preciseInstant("2026-10-31T12:00:00Z"));
assert.match(atBuild,/Combined file window.*5 checks.*06:30:00 UTC/);
assert.match(atBuild,/Separate score checks in next 24h · 3 games.*2 due at the refresh deadline/);
const shifted=plan(instant("06:45:00"),instant("06:40:00"));
assert.match(shifted,/3 reached since build.*Combined file window.*5 checks.*06:40:00 UTC/);
assert.match(shifted,/Separate score checks in next 24h · 4 games/);
assert.equal(JSON.stringify(checks),original);
assert.equal(refreshScoreWindows([],first,instant("06:45:00"),instant("06:40:00"),2),"");
""")

    def test_shared_refresh_uses_latest_overdue_check_and_rolling_schedule(self):
        self.run_script(r"""
league = "cfb";
data.built = "2026-10-31T12:00:00.000001+00:00";
const updated = "2026-10-30T15:00:00+00:00";
const past = ["2026-10-31T04:00:00.000001+00:00", "2026-10-30T23:00:00+00:00"];
const future = ["2026-10-31T16:00:00+00:00", "2026-11-01T10:00:00+00:00",
                "2026-11-01T12:00:00.000002+00:00"];
const starts = future.map((time,i)=>({id:String(i+3),time,weeklyAt:updated,away:"A",home:"B",
  status:"Absent",reason:"Unresolved teams",hidden:true}));
d.weeklyV1 = past.concat(future).map((t,i)=>[String(i+1),0,"A","B",t,null]);
d.games = d.weeklyListings = [];
d.evaluation = {finals:0};
const gaps = past.map((time,i)=>({id:String(i+1),week:0,away:"A",home:"B",time,updated,
  archive:i?"Score recorded":"No score",final:false}));
d.notebookChecks = Object.fromEntries(gaps.map(({id,time,archive})=>[id,{time,updated,archive,overdue:true}]));
d.audit = {starts,end:"2026-11-07T12:00:00.000001+00:00",weeklyCount:5,overdue:2,verified:0,
  expected:3,matched:0,hidden:3,absent:3,withheld:0,onlyBoard:0,gaps,
  inventory:{weeks:[{week:0,updated,games:5,missing:5,unverified:0,verified:0,overdue:2}]}};
const original = JSON.stringify(d);
const fields = {startPriority:{value:"refreshDay",options:[]},startPriorityHelp:{},
  startRefreshFiles:{parentElement:{}},startQuery:{value:"no results"},startDate:{value:""},
  startStatus:{value:""},startFreshness:{value:""},startCount:{}};
document.getElementById=id=>fields[id];
document.querySelectorAll=()=>[];
function plan(now) {
  filterStarts([],preciseInstant(now));
  return fields.startRefreshFiles.textContent;
}
startTable(d.audit);
assert.match(plan(built),/2 starts.*10:00:00 UTC.*2 overdue score checks.*10:00:00.000001 UTC/);
assert.match(plan("2026-10-31T12:00:00.000002Z"),/3 starts.*2 overdue score checks.*12:00:00.000002 UTC/);
assert.equal(plan(future[2]),"");
assert.equal(JSON.stringify(d),original);
d.audit.scheduleCommittedAt="2026-10-31T10:00:00Z";
assert.match(plan(built),/Repository updated.*15:00:00 UTC.*predates the schedule minimum/);
d.audit.scheduleComparison={same:1,conflicts:[],identicalFiles:{weeks:[0],previous:"2026-10-31T05:00:00Z"}};
assert.match(plan(built),/identical.*05:00:00 UTC/);
assert.doesNotMatch(plan("2026-10-31T12:00:00.000002Z"),/identical/);
assert.doesNotMatch(plan("2026-10-31T12:00:00.000002Z"),/Repository updated/);
for (const bad of ["2026-10-31T09:59:59Z","2026-10-31T12:00:01Z","<bad>"]) {
  d.audit.scheduleCommittedAt=bad;
  assert.doesNotMatch(plan(built),/Repository updated|<bad>/);
}
gaps[0].id="3";
startTable(d.audit);
assert.doesNotMatch(plan(built),/overdue score checks/);
""")

    def test_overdue_week_shows_file_limit_and_live_age_only_for_missing_scores(self):
        self.run_script("""
const updated = "2026-10-30T12:00:00.000001+00:00";
const gap = {week:0, time:"2026-10-31T03:00:00+00:00", updated, archive:"Score recorded"};
const audit = {overdue:1, gaps:[gap, {...gap, week:1, final:true}]};
const html = overdueWeeks(audit, built);
assert.match(html, /Within 24 hours.*24-hour limit.*12:00:00.000001 UTC/s);
assert.equal(html.match(/data-gap-age/g).length, 1);
assert.match(overdueWeeks(audit, preciseInstant("2026-10-31T12:00:00.000002Z")), /Over 24 hours/);
assert.equal(overdueWeeks({...audit, overdue:2}), "");
""")

    def test_device_clock_updates_overdue_files_while_gap_filters_are_open(self):
        self.run_script("""
data.built = "2026-10-31T12:00:00.000001+00:00";
d.games = [];
d.audit = {starts:[]};
const age = {dataset:{gapAge:"2026-10-30T12:00:00.000001+00:00"},
  classList:{toggle(name, value) { this[name] = value; }}};
const labels = selector => selector === "[data-gap-age]" ? [age] : [];
const fields = {scheduleAge:{}, scoreReminder:{}, resultGaps:{open:false},
                overdueWeeks:{querySelectorAll:labels}};
document.getElementById = id => fields[id];
document.querySelectorAll = labels;
updateCoverage = updateRefreshPlan = updateStartAges = () => {};
let ticks = 0;
filterGaps = ({clockTick}) => { if (clockTick) ticks++; };
Date.now = () => Date.parse(data.built);
updateTimes();
assert.equal(age.textContent, "Within 24 hours");
assert.equal(age.classList.warning, false);
fields.resultGaps.open = true;
Date.now = () => Date.parse(data.built) + 1;
updateTimes();
assert.equal(ticks, 1);
assert.equal(age.textContent, "Over 24 hours");
assert.equal(age.classList.warning, true);
""")

    def test_weekly_score_plan_rolls_across_dst_and_preserves_focus(self):
        self.run_score_script(r"""
league="cfb";
data.built="2026-10-31T12:00:00.000001+00:00";
const at="2026-11-01T06:00:00.000001+00:00";
const late="2026-11-01T06:00:00.000002+00:00";
const row=(id,week,time,result=null)=>[id,week,"A","B",time,result];
d.weeklyV1=[row("10",10,at),row("2",0,at),row("02",0,at),row("5",0,late),
  row("3",0,"2026-10-31T06:00:00.000002+00:00"),row("4",0,null),
  row("6",0,"2026-10-31T06:00:00.000001+00:00"),
  row("7",0,"2026-10-31T07:00:00+00:00","unverified"),
  row("8",0,"2026-10-31T08:00:00+00:00",[0,0])];
d.audit={weeklyCount:9,verified:1,overdue:1,undated:1,inventory:{weeks:[
  {week:0,games:8,missing:6,unverified:1,verified:1,updated:data.built},
  {week:10,games:1,missing:1,unverified:0,verified:0,updated:"2026-10-31T12:00:00+00:00"}]}};
d.evaluation={finals:2};
const before=JSON.stringify(d);
const title={dataset:{}}, list={};
const plan=fields.weeklyScorePlan={hidden:true,contains:el=>el===title,
  querySelector:q=>q==="summary"?title:list};
const due=fields.scoreChecks.querySelector("summary");
due.dataset={};
due.focus=()=>document.activeElement=due;
tick("12:00:00.000001");
assert.equal(plan.hidden,false);
assert.match(title.textContent,/4 games.*1 with weekly file over 24h/);
assert.match(list.innerHTML,/12:00:00.000002 UTC.*Kickoff reached.*7:00 AM ET.*Week 0.*2 due.*Within 24h.*Week 10.*1 due.*Over 24h/s);
assert.doesNotMatch(list.innerHTML,/2026-11-01 12:00:00.000002 UTC/);
tick("12:00:00.000002");
assert.match(title.textContent,/4 games.*2 with weekly file over 24h/);
assert.match(list.innerHTML,/2026-11-01 12:00:00.000002 UTC/);
assert.doesNotMatch(list.innerHTML,/Kickoff reached/);
updateScoreChecks(preciseInstant(at));
assert.match(list.innerHTML,/Kickoff reached.*Upcoming kickoff/s);
document.activeElement=title;
updateScoreChecks(preciseInstant(late,6));
assert.equal(plan.hidden,true);
assert.equal(document.activeElement,due);
tick("12:00:00.000001");
assert.equal(plan.hidden,false);
assert.equal(JSON.stringify(d),before);
fields.weeklyScorePlan={...plan};
d.audit.inventory.weeks[0].missing++;
tick("12:00:00.000001");
assert.equal(fields.weeklyScorePlan.hidden,true);
""")

    def test_next_score_check_groups_exact_deadlines_and_advances(self):
        self.run_score_script("""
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
assert.equal(ageLabel.hidden, true);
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

    def test_entry_warning_uses_each_source_at_the_exact_window_boundary(self):
        self.run_script("""
const label = (fraction, status = "Matched", updated = game.weeklyAt) =>
  entryPreviewText("2026-11-08T10:00:00." + fraction + "+00:00", updated, status);
const exact = label("000001");
assert.match(exact, /Enters 7-day window.*Nov 1.*5:00 AM ET.*10:00:00.000001 UTC/);
assert.match(exact, /Weekly file and board within 24 hours/);
assert.match(label("000002"), /Weekly file over 24 hours/);
assert.doesNotMatch(label("000002"), /board/i);
d.generated = "2026-10-31T09:00:00.000001Z";
assert.match(label("000001"), /Board over 24 hours/);
assert.match(label("000002"), /Weekly file and board over 24 hours/);
for (const status of ["Withheld", "No upcoming entry", undefined]) {
  const text = entryPreviewText("2026-11-08T10:00:00.000002+00:00", game.weeklyAt, status);
  assert.match(text, /Weekly file over 24 hours/);
  assert.doesNotMatch(text, /board/i);
}
assert.match(label("000002", "Matched", "missing"), /age unavailable/);
""")

    def test_window_entry_preview_moves_without_changing_the_snapshot(self):
        self.run_script("""
const fields = {windowAge:{}, browseSoon:{}, browseLater:{focus(){focused="browseLater";}},
  browseEntries:{hidden:true}, laterStarts:{open:true}, laterFreshness:{options:[], value:""},
  laterCount:{dataset:{total:"4"}}, laterRows:{querySelector:()=>null},
  laterTiming:{id:"laterTiming",value:"entry",focus(){focused="laterTiming";}}};
let focused;
document.getElementById = id => fields[id];
const iso = text => "2026-11-" + text + "+00:00";
const starts = ["07T12:00:00.000002","08T12:00:00.000001",
                "08T12:00:00.000001","08T12:00:00.000002"].map(iso);
d.audit = {end:iso("07T12:00:00.000001")};
d.weeklyV1 = starts.map((start,i)=>[String(i),i,"A","B",start,null]);
d.weeklyV1.push(["current",0,"A","B",d.audit.end,null],["pending",1,"A","B",null,null]);
const before = JSON.stringify(d);
const labels = starts.map((start,i)=>{
  const row = {dataset:{}, contains:item=>item===i};
  return {dataset:{laterStart:String(reviewTime(start)),startWeek:String(i),entryText:"entry "+i},
          closest:()=>row};
});
document.querySelectorAll = sel => sel === "[data-later-start]" ? labels : [];
const tick = micros => updateCoverage(micros, new Map([[0,"old"],[1,"recent"],
                                                        [2,"recent"],[3,"recent"]]), new Map());
const clock = reviewTime(d.audit.end)-weeklyWindow;
const shown = () => labels.map((r,i)=>r.closest().hidden?null:i).filter(i=>i!==null);
tick(clock);
assert.deepEqual(shown(), [0,1,2]);
assert.equal(fields.laterCount.textContent, "3 of 4 games");
assert.match(fields.browseEntries.textContent,/3/);
assert.equal(fields.browseEntries.hidden,false);
assert.equal(fields.windowAge.textContent,"");
assert.equal(labels[0].textContent,"entry 0");
assert.equal(labels[3].textContent,"");
document.activeElement = 0;
tick(clock+1);
assert.equal(focused,"laterTiming");
assert.deepEqual(shown(), [1,2,3]);
assert.match(labels[0].textContent,/Within 7 days/);
assert.match(fields.windowAge.textContent,/1 weekly start/);
fields.laterFreshness.value = "old";
tick(clock+1);
assert.deepEqual(shown(), []);
assert.match(fields.browseEntries.textContent,/3/);
fields.laterFreshness.value = "";
fields.laterTiming.value = "later";
tick(clock+1);
assert.deepEqual(shown(), [1,2,3]);
fields.laterTiming.value = "entry";
document.activeElement = fields.browseEntries;
fields.browseSoon.focus = () => focused="browseSoon";
tick(clock+86400*1000000+1);
assert.equal(fields.browseEntries.hidden,true);
assert.equal(focused,"browseSoon");
assert.deepEqual(shown(), []);
assert.equal(JSON.stringify(d),before);
""")

    def test_preview_shortcut_clears_filters_and_focuses_timing(self):
        self.run_script("""
const fields = {laterStarts:{},laterTiming:{focus(){focused=true;}}};
for (const suffix of ["Week","Query","Date","Freshness","Board","Frozen"])
  fields["later"+suffix] = {value:"old"};
document.getElementById = id => fields[id];
let focused=false, filtered;
configure = () => {};
filterListings = kind => filtered=kind;
const click = () => handlers.click({target:{closest:()=>({id:"browseEntries",dataset:{}})}});
click();
assert.equal(page,"Health");
assert.equal(filtered,"later");
assert.equal(fields.laterStarts.open,true);
assert.equal(fields.laterTiming.value,"entry");
assert.equal(focused,true);
for (const suffix of ["Week","Query","Date","Freshness","Board","Frozen"])
  assert.equal(fields["later"+suffix].value,"");
assert.match(listingPanel("later", [{start:game.time}], new Map([[0,1]])), /value="entry"/);
""")

    def test_rendered_preview_respects_board_matching_and_team_search(self):
        self.run_script("""
const start = "2026-11-08T12:00:00.000001+00:00";
const fields = {laterWeek:{value:""},laterDate:{value:""},laterQuery:{value:""},
                laterBoard:{value:""},laterRows:{}};
document.getElementById = id => fields[id];
d.audit = {end:"2026-11-07T12:00:00.000001+00:00", inventory:{weeks:[
  {week:0,updated:game.weeklyAt},{week:1,updated:game.weeklyAt}]}};
d.weeklyV1 = [["1",0,"A","B",start,null],["2",1,"C","D",start,null]];
d.notebookChecks = {"1":{pair:["Alpha","Beta"]},"2":{pair:null,reason:"Missing key"}};
laterBoardGames = () => new Map([["1",{status:"Matched"}],["2",{status:"No upcoming entry"}]]);
updateTimes = () => {};
const rows = () => { filterListings("later"); return fields.laterRows.innerHTML; };
assert.match(rows(), /data-start-week="0" data-entry-text="Enters 7-day window.*Weekly file and board over/);
assert.match(rows(), /data-start-week="1" data-entry-text="Enters 7-day window.*Weekly file over/);
fields.laterBoard.value = "No upcoming entry";
assert.doesNotMatch(rows(), /Weekly file and board/);
fields.laterQuery.value = "Alpha";
assert.equal(rows(), "");
fields.laterBoard.value = "";
assert.match(rows(), /Weekly file and board/);
assert.doesNotMatch(rows(), /Missing key/);
""")
