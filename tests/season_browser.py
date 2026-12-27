"""Exercise a private build. Pass its path on the command line."""

from collections import Counter
from pathlib import Path
from playwright.sync_api import expect, sync_playwright
import os
import sys


def check_point_coverage(t):
    """Explain attrition at both cutoffs and distinguish equal values from reuse."""
    t.evaluate("""() => {
      window.savedLeague=d;
      window.savedState=JSON.stringify([d,notes,localStorage]);
      d={...d, evaluation:{...d.evaluation, nPoint:9, revisions:[6,1,2,3],
        pointCoverage:{verified:15,oneHour:{missing:3,matchup:2,invalid:1},
          day:{missing:2,invalid:1},pairs:{reused:1,unchanged:2,changed:3}}}};
      render();
    }""")
    summary = t.locator("#pointCoverage summary")
    assert "9 of 15 verified finals" in summary.inner_text()
    assert "5 of 6 comparisons used a later entry" in t.inner_text("#forecastEntries")
    assert "changed in 3 and stayed the same in 2" in t.inner_text("#forecastEntries")
    assert "same entry for 1 game" in t.inner_text("#forecastEntries")
    summary.press("Enter")
    region = t.get_by_role("region", name="Verified finals by forecast cutoff")
    t.keyboard.press("Tab")
    assert region.evaluate("el=>el===document.activeElement")
    assert region.locator("tbody tr").evaluate_all(
        "rows=>rows.map(r=>Array.from(r.cells,c=>c.textContent))"
    ) == [
        ["Considered", "15", "9"],
        ["No eligible live entry", "3", "2"],
        ["Teams or kickoff differ", "2", "0"],
        ["Missing or invalid values", "1", "1"],
        ["Included", "9", "6"],
    ]
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    t.evaluate("""() => {
      d.evaluation.nPoint=0;
      d.evaluation.revisions=[0];
      d.evaluation.pointCoverage={verified:1,oneHour:{missing:1},day:{},pairs:{}};
      render();
    }""")
    assert "0 of 1 verified finals" in summary.inner_text()
    assert not t.locator("#forecastEntries").count()
    t.evaluate("delete d.evaluation.pointCoverage; render()")
    assert not summary.count()
    t.evaluate("d=savedLeague; render()")
    assert t.evaluate("savedState===JSON.stringify([d,notes,localStorage])")


def check_verified_outcomes(t):
    """Outcome filters must not recalculate grades or hide adverse evidence."""
    t.evaluate("""() => {
        window.previousLeague=d;
        const time="2026-12-13T18:00:00+00:00";
        const audit=["Home win","Away win","Tie",null].map((outcome,i)=>({
          time, id:"EVENT_"+i, away:"A", home:"B", outcome, overdue:false,
          status:["Graded","Graded","Tie","Unverified"][i],
          weeklyAt:"2026-12-14T01:00:00+00:00",
          reason:i<2?"Scores agree":i===2?"Excluded from binary scoring":"Archive score missing",
          archive:i<3?"Score recorded":"No score"
        }));
        d={...d, forward:{generated:time, cutoff:time, size:4, graded:2, audit,
           results:[{brier:0.7,loss:1.4},{brier:0.6,loss:1.2},{brier:0.1,loss:0.3}],
           counts:{Tie:1,Unverified:1}}};
        window.beforeGrades = JSON.stringify(d.forward);
        render();
    }""")
    t.click("#forwardAudit > summary")
    panel = t.locator("article").filter(has=t.locator("#forwardAudit"))
    assert "partial sample" in panel.inner_text()
    assert not panel.locator("[data-grade-event]").count()
    assert not t.locator('#auditFilter option[value="overdue"]').count()
    assert not t.locator("#pendingRecheck").count()
    assert not t.locator('#auditFilter option[value^="recheck"]').count()
    for sample in ["Frozen prospective", "Retrospective"]:
        assert (
            t.get_by_role("region", name=sample + " Brier score and log loss").count()
            == 1
        )
    t.get_by_text("Calibration and definitions", exact=True).click()
    regions = t.locator('#view [role="region"]').evaluate_all(
        "els=>els.map(e=>e.getAttribute('aria-label'))"
    )
    assert len(regions) == len(set(regions))
    rows = t.locator("#auditRows tbody tr")
    for i, outcome in enumerate(["Home win", "Away win", "Tie", "Unconfirmed"]):
        t.select_option("#auditOutcome", outcome)
        assert rows.count() == 1 and f"EVENT_{i}" in rows.inner_text()
        if i == 3:
            assert "win" not in rows.inner_text().lower()
        else:
            assert outcome in rows.inner_text()
        assert "0.6000" in panel.inner_text()
    t.select_option("#auditFilter", "Graded")
    assert not rows.count()
    t.select_option("#auditOutcome", "")
    t.fill("#auditQuery", "event_1")
    assert rows.count() == 1 and "Away win" in rows.inner_text()
    assert rows.locator("td").first.evaluate(
        "c=>c.getBoundingClientRect().right<=innerWidth"
    )
    # A tie can be hidden by all four dropdowns without leaving the cohort.
    t.select_option("#auditOutcome", "Away win")
    t.select_option("#auditReason", "Scores agree")
    t.select_option("#auditArchive", "No score")
    query = t.locator("#auditQuery")
    query.fill("Event EVENT_2")
    assert not rows.count()
    assert "hidden by filters" in t.inner_text("#auditCount")
    query.fill("Event EVENT_20")
    assert "outside this frozen sample" in t.inner_text("#auditCount")
    query.fill("  eVeNt   event_2  ")
    reset = t.get_by_role("button", name="Clear forecast filters and keep search")
    reset.press("Enter")
    assert reset.evaluate("el=>el===document.activeElement")
    assert query.input_value() == "  eVeNt   event_2  "
    assert t.inner_text("#auditCount") == "1 of 4 games"
    assert "Excluded from binary scoring" in rows.inner_text()
    assert "0.6000" in panel.inner_text()
    t.keyboard.press("Tab")
    assert t.evaluate("document.activeElement.matches('#auditRows .scroll')")
    query.fill("")
    assert rows.count() == 4
    assert t.evaluate("window.beforeGrades===JSON.stringify(d.forward)")
    t.evaluate("() => { d = window.previousLeague; render(); }")


def compare_early_evidence(t):
    """One microsecond changes a delay flag but supplies no new weekly score."""
    t.locator("#panelChanges > summary").press("Enter")
    t.evaluate("""() => {
      const old=JSON.parse(earlyFixture)[0];
      const changed=old.forward.audit[1];
      changed.archive=old.notebookChecks[changed.id].archive="No entry";
      const crossing=old.forward.audit[3];
      crossing.overdue=false;
      old.notebookChecks[crossing.id].overdue=false;
      old.audit.inventory.weeks[3].overdue=0;
      old.audit.gaps=[];
      old.audit.overdue=0;
      old.forward.audit.reverse();
      compareFrozen(old,"2026-12-13T19:59:59.999999+00:00",$("panelStatus"),$("panelRows"));
    }""")
    assert "2 of 6 games changed" in t.inner_text("#panelStatus")
    assert "New grades 0" in t.inner_text("#panelStatus")
    changed = t.locator("#panelTable [data-early-event]")
    changed.press("Enter")
    assert "Kickoff-time file missing score" in t.inner_text("#weeklyGap")
    t.keyboard.press("Escape")
    t.locator("#weeklyGap").wait_for(state="detached")
    assert changed.evaluate("b=>b===document.activeElement")
    assert "Score became overdue" in t.inner_text("#panelTable")
    files = t.locator("#frozenFiles")
    files.locator(":scope > summary").press("Enter")
    result = files.get_by_role("combobox", name="Current weekly result")
    result.select_option(label="First six hours (3)")
    visible = files.locator("li:visible")
    assert visible.count() == 3
    assert not files.locator("[data-grade-event]").count()
    event = t.evaluate("d.forward.audit[0].id")
    query = files.locator("#frozenSearch")
    query.fill("Event " + event)
    assert visible.count() == 1
    files.locator("#frozenArchive").select_option("No score")
    assert "Choose All archive statuses" in t.inner_text("#frozenMissingCount")
    result.select_option("Overdue")
    assert "All weekly results and All archive statuses" in t.inner_text("#frozenMissingCount")
    result.select_option("First six hours")
    files.locator("#frozenArchive").select_option("Score recorded")
    files.locator("#frozenDirection").select_option("Same")
    visible.locator("summary").press("Enter")
    button = visible.locator("[data-early-event]")
    button.press("Enter")
    dialog = t.locator("#weeklyGap")
    assert "20:00:00.000001 UTC" in dialog.inner_text()
    assert "without a grade" in dialog.inner_text()
    t.keyboard.press("Escape")
    dialog.wait_for(state="detached")
    assert button.evaluate("b=>b===document.activeElement")
    assert query.input_value() == "Event " + event
    assert t.input_value("#frozenDirection") == "Same"
    query.fill("Event outside")
    assert "outside this comparison" in t.inner_text("#frozenMissingCount")
    query.fill("")
    files.locator("#frozenArchive").select_option("")
    result.select_option(label="Overdue (1)")
    assert visible.count() == 1
    visible.locator("summary").press("Enter")
    assert "Earlier review · First six hours" in visible.inner_text()
    assert "Current review · Overdue" in visible.inner_text()
    assert not visible.locator("[data-early-event]").count()
    visible.locator("[data-gap-event]").press("Enter")
    assert "Overdue score" in dialog.inner_text()
    t.keyboard.press("Escape")
    dialog.wait_for(state="detached")
    assert t.evaluate("earlyFixture===JSON.stringify([d,notes,localStorage])")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")


def check_early_evidence(t):
    """A clock reminder cannot turn early evidence into an overdue gap or a grade."""
    t.evaluate("""() => {
      window.beforeEarly={d,built:data.built,now:Date.now};
      data.built="2026-12-13T20:00:00+00:00";
      Date.now=()=>Date.parse(data.built);
      const cutoff="2026-12-12T12:00:00+00:00";
      const starts=["14:00:00.000001","18:00:00","19:00:00","14:00:00","20:00:00","17:00:00"];
      const updates=["13:00:00","18:00:00","19:30:00","13:00:00","13:00:00","13:00:00"];
      const reasons=["Weekly file predates kickoff","Kickoff-time file missing score",
        "Post-kickoff file missing score","Weekly file predates kickoff","Awaiting kickoff",
        "Team order or kickoff differs"];
      const utc=s=>"2026-12-13T"+s+"+00:00";
      const weeks=[],weeklyV1=[],notebookChecks={},gaps=[];
      const audit=starts.map((start,i)=>{
        const id=league==="cfb"?String(i+1):"2026_0"+i+"_A_B";
        const time=utc(start),updated=utc(updates[i]),overdue=i===3;
        const archive=i===0?"Score recorded":"No score";
        const reason=reasons[i];
        weeks.push({week:i,updated,games:1,verified:0,missing:1,unverified:0,overdue:+overdue});
        weeklyV1.push([id,i,"A","B",time,null]);
        notebookChecks[id]={time,updated,archive,overdue,reason};
        if(overdue) gaps.push({id,week:i,away:"A",home:"B",time,updated,archive,reason,final:false});
        return {id,away:i===5?"B":"A",home:i===5?"A":"B",time,weeklyAt:updated,archive,
          reason,overdue,outcome:null,status:i===4?"Pending":i===5?"Schedule changed":"Unverified"};
      });
      d={...d,season:2026,weeklyV1,notebookChecks,evaluation:{...d.evaluation,finals:0},
        audit:{weeklyCount:6,overdue:1,verified:0,gaps,starts:[],expected:0,inventory:{weeks,unlisted:[],gaps:[]}},
        forward:{snapshotDigest:"b".repeat(64),cutoff,generated:cutoff,graded:0,size:6,
          counts:{Unverified:4,Pending:1,"Schedule changed":1},audit}};
      window.earlyFixture=JSON.stringify([d,notes,localStorage]);
      render();
    }""")
    t.locator("#forwardAudit > summary").press("Enter")
    status = t.locator("#auditFilter")
    compare_early_evidence(t)
    status.select_option(label="First six hours at build (3)")
    buttons = t.locator("#auditRows [data-early-event]")
    assert buttons.count() == 3 and t.inner_text("#auditCount") == "3 of 6 games"
    assert not t.locator("#auditRows [data-gap-event], #auditRows [data-grade-event]").count()
    for label in ("After kickoff", "At kickoff", "Before kickoff"):
        t.select_option("#auditTiming", label)
        assert buttons.count() == 1
    event = buttons.get_attribute("data-early-event")
    t.fill("#auditQuery", "Event " + event)
    buttons.press("Enter")
    dialog = t.get_by_role("dialog", name="Weekly evidence")
    for text in ("First six hours", "Score recorded", "without a grade",
                 "14:00:00.000001 UTC", "20:00:00.000001 UTC", "13:00:00 UTC"):
        assert text in dialog.inner_text()
    assert dialog.evaluate("e=>e.scrollWidth<=e.clientWidth")
    t.evaluate("Date.now=()=>Date.parse(data.built)+1; updateTimes()")
    assert "First six hours" in dialog.inner_text()
    t.keyboard.press("Escape")
    t.locator("#weeklyGap").wait_for(state="detached")
    assert buttons.evaluate("b=>b===document.activeElement")
    assert t.input_value("#auditQuery") == "Event " + event
    status.select_option("scoreDue")
    buttons.press("Enter")
    # Replacing the filtered table while a modal is open must not lose focus.
    t.evaluate("Date.now=()=>Date.parse(data.built)+6*3600000; updateTimes()")
    dialog.get_by_role("button", name="Close").press("Enter")
    t.locator("#weeklyGap").wait_for(state="detached")
    assert buttons.evaluate("b=>b===document.activeElement")
    t.evaluate("Date.now=()=>Date.parse(data.built)+1; updateTimes()")
    assert buttons.evaluate("b=>b===document.activeElement")
    buttons.press("Enter")
    t.evaluate("Date.now=()=>Date.parse(data.built); updateTimes()")
    t.keyboard.press("Escape")
    t.locator("#weeklyGap").wait_for(state="detached")
    assert status.evaluate("e=>e===document.activeElement")
    status.select_option("earlyScore")
    assert t.evaluate("earlyFixture===JSON.stringify([d,notes,localStorage])")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    t.evaluate("d.forward.audit[0].reason='unrelated'")
    buttons.press("Enter")
    assert not dialog.count()
    for change in ("delete d.notebookChecks", "d.weeklyV1[0][4]=d.weeklyV1[3][4]",
                   "d.audit.gaps.push(d.audit.gaps[0])", "delete d.audit.inventory",
                   "d.forward.audit[0].archive='No score'"):
        t.evaluate("()=>{d=JSON.parse(earlyFixture)[0];" + change + ";render()}")
        assert not t.locator('#auditFilter option[value="earlyScore"]').count()
    t.evaluate("""()=>{d=beforeEarly.d;data.built=beforeEarly.built;
      Date.now=beforeEarly.now;render()}""")


def check_grade_evidence(t):
    """Only confirmed non-ties with complete build evidence get a review."""
    t.evaluate("""() => {
      window.previousLeague=d;
      const time="2026-12-13T18:00:00+00:00";
      const updated="2026-12-13T18:00:00.000001+00:00";
      const cutoff="2026-12-13T14:07:16+00:00";
      const weeklyV1=[[17,24],[35,10],[7,7]].map((score,i)=>{
        const away=["A","C","E"][i];
        return ["2026_01_"+away+"_B",1,away,"B",time,score];
      });
      const audit=weeklyV1.map(([id,,away,home],i)=>({
        id,away,home,time,weeklyAt:updated,overdue:false,archive:"Score recorded",
        status:i===2?"Tie":"Graded",outcome:["Home win","Away win","Tie"][i],
        reason:i===2?"Excluded from binary scoring":"Scores agree"
      }));
      const week={week:1,updated,games:3,verified:3,missing:0,unverified:0,overdue:0,undated:0};
      d={...d, season:2026, weeklyV1, evaluation:{...d.evaluation,finals:3},
        audit:{weeklyCount:3,verified:3,overdue:0,starts:[],expected:0,gaps:[],
          inventory:{weeks:[week],unlisted:[],gaps:[]}},
        forward:{snapshotDigest:"a".repeat(64),generated:cutoff,cutoff,size:3,graded:2,
          audit,counts:{Tie:1},results:[]}};
      window.gradeFixture=JSON.stringify(d);
      render();
    }""")
    t.click("#forwardAudit > summary")
    buttons = t.locator("#auditRows [data-grade-event]")
    assert buttons.evaluate_all("els=>els.map(e=>e.dataset.gradeEvent)") == [
        "2026_01_A_B", "2026_01_C_B"
    ]
    query = t.locator("#auditQuery")
    for code, outcome, close in [("A", "Home win", "Escape"), ("C", "Away win", "Enter")]:
        event = f"2026_01_{code}_B"
        query.fill(f"Event {event}")
        t.select_option("#auditOutcome", outcome)
        button = t.get_by_role("button", name=f"Grade evidence for event {event}")
        button.press("Enter")
        dialog = t.get_by_role("dialog", name="Grade evidence")
        body = dialog.inner_text()
        for label in (event, f"{code} vs B", outcome, "Week 1", "archive",
                      "14:07:16 UTC", "18:00:00 UTC", "18:00:00.000001 UTC"):
            assert label in body, label
        assert not any(x in body for x in ("17–24", "35–10", "%", "aaaaaa"))
        assert dialog.evaluate("e=>e.textContent.includes(bookUTC(data.built))")
        assert dialog.evaluate("e=>e.scrollWidth<=e.clientWidth")
        assert dialog.get_by_role("button", name="Close").evaluate(
            "e=>e===document.activeElement"
        )
        t.keyboard.press(close)
        dialog.wait_for(state="detached")
        assert button.evaluate("e=>e===document.activeElement")
        assert query.input_value() == f"Event {event}"
        assert t.input_value("#auditOutcome") == outcome
        assert t.evaluate("JSON.stringify(d)===window.gradeFixture")
        t.select_option("#auditOutcome", "")
    # Earlier grades can be reversed or withdrawn. Only the current file
    # can provide evidence, even with both audit tables open.
    t.click("#panelChanges > summary")
    t.evaluate("""() => {
      const earlier=JSON.parse(window.gradeFixture);
      earlier.weeklyV1[0][5]=[7,7];
      earlier.weeklyV1[1][5]=[10,35];
      earlier.weeklyV1[2][5]=[17,24];
      const [home,away,tie]=earlier.forward.audit;
      Object.assign(tie,{status:home.status,outcome:home.outcome,reason:home.reason});
      Object.assign(home,{status:"Tie",outcome:"Tie",reason:"Excluded from binary scoring"});
      away.outcome="Home win";
      compareFrozen(earlier,"2026-12-13T19:00:00+00:00",$("panelStatus"),$("panelRows"));
    }""")
    assert t.locator("#panelTable [data-grade-event]").count() == 2
    assert not t.locator("#panelTable [data-grade-event='2026_01_E_B']").count()
    t.select_option("#panelFilter", "Earlier tie")
    t.fill("#panelQuery", "Event 2026_01_A_B")
    added = t.locator("#panelTable [data-grade-event]")
    added.press("Enter")
    assert "Home win" in t.inner_text("#gradeReview")
    t.keyboard.press("Escape")
    t.locator("#gradeReview").wait_for(state="detached")
    assert added.evaluate("e=>e===document.activeElement")
    assert t.input_value("#panelFilter") == "Earlier tie"
    assert t.input_value("#panelQuery") == "Event 2026_01_A_B"
    t.select_option("#panelFilter", "Winner reversed")
    t.fill("#panelQuery", "Event 2026_01_C_B")
    current = t.locator("#panelTable td:last-child [data-grade-event]")
    current.press("Enter")
    dialog = t.get_by_role("dialog", name="Grade evidence")
    assert "Away win" in dialog.inner_text() and "Home win" not in dialog.inner_text()
    t.keyboard.press("Escape")
    dialog.wait_for(state="detached")
    assert current.evaluate("e=>e===document.activeElement")
    assert t.input_value("#panelQuery") == "Event 2026_01_C_B"
    assert t.input_value("#panelFilter") == "Winner reversed"
    assert t.evaluate("JSON.stringify(d)===window.gradeFixture")
    # A verified score difference can preserve the winner and the grade.
    t.evaluate("""() => {
      const earlier=JSON.parse(window.gradeFixture);
      earlier.weeklyV1[1][5]=[32,10];
      $("panelRows").replaceChildren();
      compareFrozen(earlier,"2026-12-13T19:00:00+00:00",$("panelStatus"),$("panelRows"));
    }""")
    assert "0 of 3 games changed" in t.inner_text("#panelStatus")
    t.locator("#frozenCorrections > summary").press("Enter")
    t.select_option("#correctionDirection", "Same")
    t.locator("#frozenCorrections li summary").press("Enter")
    evidence = t.locator("#frozenCorrections [data-grade-event]")
    evidence.press("Enter")
    assert "2026_01_C_B" in dialog.inner_text() and "Away win" in dialog.inner_text()
    t.keyboard.press("Escape")
    dialog.wait_for(state="detached")
    assert evidence.evaluate("e=>e===document.activeElement")
    assert t.input_value("#correctionDirection") == "Same"
    assert t.evaluate("JSON.stringify(d)===window.gradeFixture")
    # A stale control must recheck the source evidence on activation.
    t.evaluate("d.forward.audit[1].archive='No score'")
    buttons.press("Enter")
    assert not t.locator("dialog[open]").count()
    for change in (
        "delete r.archive", "delete r.outcome", "r.reason='Archive score missing'",
        "f.generated='2026-12-13T14:07:16.000001+00:00'",
        "r.time='2026-12-13T17:59:59.999999+00:00'",
        "[r.away,r.home]=[r.home,r.away]", "r.outcome='Away win'",
        "r.weeklyAt=d.audit.inventory.weeks[0].updated=r.time",
        "delete d.audit.inventory", "d.weeklyV1[0][5]=[17,17]",
        "d.weeklyV1[1]=d.weeklyV1[0]", "f.audit[1]=r",
    ):
        t.evaluate("""() => {
          d=JSON.parse(window.gradeFixture);
          const f=d.forward, r=f.audit[0];
          """ + change + """;
          render();
        }""")
        assert not t.locator('[data-grade-event="2026_01_A_B"]').count(), change
    t.evaluate("() => { d=window.previousLeague; delete window.gradeFixture; render(); }")


def check_schedule_review(t):
    """Reconcile by exact event ID without adopting the new matchup's result."""
    t.evaluate("""() => {
      window.previousLeague=d;
      const time="2026-12-13T18:00:00+00:00", updated="2026-12-14T01:00:00+00:00";
      const audit=["1","10","11","12"].map((id,i)=>({
        id,time,away:"A",home:"B",weeklyAt:i===3?null:updated,archive:"No entry",
        status:i===3?"Unverified":"Schedule changed",overdue:false,outcome:null,
        reason:i===3?"No weekly listing":"Team order or kickoff differs"
      }));
      const weeklyV1=[
        ["10",0,"A","REPLACEMENT",null,null],
        ["1",0,"B","A","2026-12-13T18:00:00.000001+00:00",[42,13]],
        ["11",0,"<img src=x onerror=alert(1)>",null,time,null]
      ];
      d={...d,weeklyV1,forward:{generated:time,cutoff:time,size:4,graded:0,audit,
          counts:{"Schedule changed":3,Unverified:1}},
        audit:{...d.audit,inventory:{unlisted:[],gaps:[],weeks:[{week:0,updated,missing:2}]}}};
      window.beforeSchedule=JSON.stringify([d,notes]);
      render();
    }""")
    t.click("#forwardAudit > summary")
    assert t.locator("#auditRows [data-schedule-event]").count() == 3
    assert not t.locator("#auditRows [data-gap-event]").count()
    t.select_option("#auditFilter", "Schedule changed")
    t.select_option("#auditOutcome", "Unconfirmed")
    t.fill("#auditQuery", "1")
    assert t.inner_text("#auditCount") == "3 of 4 games"
    t.fill("#auditQuery", "Event 1")
    assert t.inner_text("#auditCount") == "1 of 4 games"
    schedule = t.locator("#auditRows [data-schedule-event]")
    assert schedule.get_attribute("data-schedule-event") == "1"
    t.fill("#auditQuery", "Event REPLACEMENT")
    assert not t.locator("#auditRows tbody tr").count()
    t.fill("#auditQuery", "REVERSED")
    assert t.inner_text("#auditCount") == "1 of 4 games"
    assert "Team order reversed" in t.inner_text("#auditRows")
    button = t.get_by_role("button", name="Compare schedules for event 1", exact=True)
    button.press("Enter")
    modal = t.get_by_role("dialog", name="Schedule changed")
    assert "Team order reversed · Kickoff changed" in modal.inner_text()
    assert "A vs B" in modal.locator("section").first.inner_text()
    weekly = modal.locator("section").last.inner_text()
    assert "Week 0" in weekly and "B vs A" in weekly and "18:00:00.000001 UTC" in weekly
    assert "42" not in weekly and "win" not in weekly
    assert modal.locator("[data-file-age]").inner_text()
    assert modal.evaluate("e=>e.scrollWidth<=e.clientWidth")
    t.keyboard.press("Escape")
    modal.wait_for(state="detached")
    assert button.evaluate("b=>b===document.activeElement")
    assert t.input_value("#auditQuery") == "REVERSED"
    t.fill("#auditQuery", "replacement")
    trigger = t.locator('#auditRows [data-schedule-event="10"]')
    trigger.click()
    assert "Home team differs · Kickoff pending" in modal.inner_text()
    assert "Time pending" in modal.locator("section").last.inner_text()
    modal.get_by_role("button", name="Close").click()
    modal.wait_for(state="detached")
    assert trigger.evaluate("b=>b===document.activeElement")
    t.fill("#auditQuery", "away team differs")
    t.locator('#auditRows [data-schedule-event="11"]').click()
    assert "<img" in modal.inner_text() and "Unknown" in modal.inner_text()
    assert not modal.locator("img").count()
    t.keyboard.press("Escape")
    modal.wait_for(state="detached")
    t.select_option("#auditFilter", "Unverified")
    t.fill("#auditQuery", "")
    assert "No listing" in t.inner_text("#auditRows")
    assert not t.locator("#auditRows button").count()
    assert t.evaluate("""() => {
      const original=d;
      const row=d.forward.audit[0], source=d.weeklyV1[1];
      const rejects=changes=>{
        d={...original,...changes};
        return !changedListing(row);
      };
      const ok=rejects({weeklyV1:[]}) && rejects({weeklyV1:[source,source]}) &&
        rejects({forward:{audit:[row,row]}}) &&
        rejects({weeklyV1:[[row.id,0,row.away,row.home,row.time,null]]}) &&
        rejects({audit:{inventory:{weeks:[{week:0,updated:row.time}]}}});
      d=original;
      return ok && window.beforeSchedule===JSON.stringify([d,notes]);
    }""")
    t.evaluate("() => { d=window.previousLeague; render(); }")


def check_gap_review(t):
    """Only exact, unresolved frozen events get a weekly evidence dialog."""
    t.evaluate("""() => {
      window.previousLeague=d;
      const time="2026-12-13T18:00:00+00:00", updated="2026-12-14T01:00:00+00:00";
      const gaps=["E1","E10","E11"].map((id,i)=>({
        id, week:1, time, away:"A", home:"B", updated, final:i!==1,
        reason:["Archive score missing","Post-kickoff file missing score","Score conflict"][i],
        archive:i===0?"No score":"Score recorded"
      }));
      gaps[1].archive="Different kickoff or teams";
      gaps[1].archiveMatchup={time,away:"B",home:"A"};
      const audit=gaps.map(({id,away,home,reason,archive,final})=>({
        id,time,away,home,reason,archive,weeklyAt:updated,status:"Unverified",overdue:!final
      }));
      d=data.leagues[league]={...d,forward:{generated:time,cutoff:time,size:3,graded:0,
          counts:{Unverified:3},audit},
        weeklyV1:gaps.map(g=>[g.id,1,"A","B",time,g.final?"unverified":null]),
        audit:{...d.audit,gaps,inventory:{...d.audit.inventory,weeks:[
          {week:1,updated,missing:1,verified:0,unverified:2,overdue:1,games:3,lastStart:time,undated:0}
        ]}}};
      window.beforeGap=JSON.stringify([d,notes]);
      render();
    }""")
    t.click("#forwardAudit > summary")
    assert t.locator("#auditRows [data-gap-event]").count() == 3
    t.select_option("#auditFilter", "overdue")
    assert t.inner_text("#auditCount") == "1 of 3 games"
    trigger = t.locator("#auditRows [data-gap-event]")
    assert trigger.get_attribute("data-gap-event") == "E10"
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    t.fill("#auditQuery", "Event E1")
    assert "hidden by filters" in t.inner_text("#auditCount")
    t.locator("#clearAuditFilters").press("Space")
    assert t.inner_text("#auditCount") == "1 of 3 games"
    t.select_option("#auditArchive", "No score")
    button = t.get_by_role("button", name="Review gap for week 1, event E1", exact=True)
    button.press("Enter")
    modal = t.get_by_role("dialog", name="Weekly result gap")
    assert "original archive" in modal.inner_text()
    assert "Event E10" not in modal.inner_text()
    assert modal.locator("[data-file-age]").inner_text()
    assert modal.evaluate("e=>e.scrollWidth<=e.clientWidth")
    t.keyboard.press("Escape")
    modal.wait_for(state="detached")
    assert button.evaluate("b=>b===document.activeElement")
    assert t.input_value("#auditQuery") == "Event E1"
    assert t.inner_text("#auditCount") == "1 of 3 games"
    assert t.evaluate("""() => {
      const original=d, first=d.audit.gaps[0];
      const rejects=(changes)=>{
        d={...original,...changes};
        return !linkedGap("E1");
      };
      const ok=[{id:undefined},{time:"other"},{home:"A",away:"B"},{reason:"other"},
                {archive:"No entry"},{updated:"other"},{final:false},{week:2}].every(patch=>
        rejects({audit:{...original.audit,gaps:[{...first,...patch}]}})) &&
        rejects({audit:{...original.audit,gaps:[first,first]}}) &&
        rejects({weeklyV1:[]}) && rejects({weeklyV1:[...original.weeklyV1, original.weeklyV1[0]]}) &&
        [{weeklyAt:null},{status:"Pending"},{status:"Schedule changed"},{status:"Graded"}].every(patch=>
          rejects({forward:{audit:[{...original.forward.audit[0],...patch}]}}));
      d=original;
      return ok;
    }""")
    t.click("nav [data-page=Health]")
    t.click("#resultGaps summary")
    for event, hint in [("E10", "newer weekly file"), ("E11", "scores disagree")]:
        t.fill("#gapTeam", event.lower())
        assert t.inner_text("#gapCount") == "1 of 3 games"
        trigger = t.locator("#gapRows [data-gap-event]")
        trigger.click()
        assert hint in modal.inner_text() and event in modal.inner_text()
        if event == "E10":
            modal.locator(".archiveDifference summary").press("Enter")
            assert "Team order reversed" in modal.inner_text()
            assert "Overdue score" in modal.inner_text()
            assert modal.evaluate("el=>el.scrollWidth<=el.clientWidth")
        else:
            assert not modal.locator(".archiveDifference").count()
        modal.get_by_role("button", name="Close").click()
        modal.wait_for(state="detached")
        assert trigger.evaluate("b=>b===document.activeElement")
    assert t.evaluate("window.beforeGap===JSON.stringify([d,notes])")
    t.evaluate("() => { d=data.leagues[league]=window.previousLeague; configure(); }")


def check_duplicate_schedules(t):
    """Compare every occurrence independently, without changing the review."""
    t.evaluate("""() => {
      window.previousLeague=d;
      const weekly={week:0,away:"V",home:"H",time:"2026-09-10T18:00:00+00:00"};
      const archiveDuplicates=[
        {id:"E1",weekly,entries:[
          {...weekly,reconstructed:false},
          {...weekly,away:"H",home:"V",time:"2026-09-10T18:00:00.000001+00:00",reconstructed:true},
          {...weekly,week:2,home:"TBD",time:"2026-09-10T17:59:59.999999+00:00"}]},
        {id:"E10<img>",weekly:{...weekly,time:null},entries:[
          {...weekly,week:1,away:"<img src=x>",home:"Z"},
          {...weekly,week:1,away:null,time:"9999-01-01T18:00:00+00:00"}]}
      ];
      d=data.leagues[league]={...d,audit:{...d.audit,archiveDuplicates}};
      window.beforeDuplicates=JSON.stringify([d,notes]);
      render();
    }""")
    panel = t.locator("#duplicateSchedules")
    panel.locator("summary").press("Enter")
    assert "IDs 2 · Entries 5" in panel.inner_text()
    rows = panel.locator("tbody tr")
    assert rows.count() == 5
    for i, parts in enumerate([
        ["E1", "Entry 1 of 3", "Week 0", "Original", "Team order matches", "Kickoff matches"],
        ["Reconstructed", "Team order reversed", "Archive kickoff later", "18:00:00.000001 UTC"],
        ["Week 2", "Team identity unresolved", "Archive kickoff earlier"],
        ["E10<img>", "<img src=x>", "Away team differs", "Home team differs", "Kickoff comparison unavailable"],
        ["Unknown", "Kickoff unavailable", "Team identity unresolved", "Kickoff comparison unavailable"],
    ]):
        assert all(part in rows.nth(i).inner_text() for part in parts)
    assert not panel.locator("img").count()
    panel.get_by_role("region").focus()
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("""() => !duplicateScheduleReview() && !duplicateScheduleReview([]) &&
        duplicateScheduleReview(null).includes("unavailable") &&
        window.beforeDuplicates===JSON.stringify([d,notes])""")
    t.evaluate("() => { d=data.leagues[league]=window.previousLeague; render(); }")


def check_duplicate_links(t):
    """Match the exact weekly gap and keep the caller's filters and focus."""
    t.evaluate("""() => {
      window.previousLeague=d;
      const time="2026-09-10T18:00:00+00:00", updated="2026-09-11T02:00:00+00:00";
      const weekly={week:0,away:"A",home:"B",time};
      const archive="Ambiguous event identity";
      const gaps=["E1","E10"].map((id,i)=>({...weekly,id,updated,archive,final:i===0,
        reason:i===0?archive:"Post-kickoff file missing score"}));
      const archiveDuplicates=gaps.map(({id},i)=>({id,weekly,entries:[
        {...weekly,reconstructed:false},
        {...weekly,week:2,away:i?"Z":"<img src=x>",reconstructed:true}]})).reverse();
      const frozen={...weekly,id:"E1",weeklyAt:updated,archive,reason:archive,
                    status:"Unverified",overdue:false};
      d=data.leagues[league]={...d,forward:{...d.forward,audit:[frozen]},
        weeklyV1:gaps.map(g=>[g.id,0,"A","B",time,g.final?"unverified":null]),
        audit:{...d.audit,gaps,overdue:1,archiveDuplicates,inventory:{...d.audit.inventory,
          weeks:[{week:0,updated,missing:1,verified:0,unverified:1,overdue:1,games:2,lastStart:time,undated:0}]}}};
      window.beforeLinks=JSON.stringify([d,notes]);
      render();
    }""")
    t.locator("#resultGaps > summary").press("Enter")
    t.select_option("#gapArchive", "Ambiguous event identity")
    t.select_option("#gapWeek", "0")
    t.fill("#gapTeam", "e1")
    assert t.locator("#gapRows [data-duplicate-event]").count() == 2
    for key in ("E1", "E10"):
        button = t.locator(f'#gapRows [data-duplicate-event="{key}"]')
        button.press("Enter")
        modal = t.get_by_role("dialog", name=f"Duplicate schedules for event {key}", exact=True)
        expect(modal.locator("tbody tr")).to_have_count(2)
        assert all(label.splitlines()[0] == key for label in modal.locator("tbody th").all_inner_texts())
        assert ("<img src=x>" in modal.inner_text()) == (key == "E1")
        assert not modal.locator("img").count()
        assert modal.evaluate("el=>el.scrollWidth<=el.clientWidth")
        t.keyboard.press("Tab")
        assert modal.get_by_role("region").evaluate("el=>el===document.activeElement")
        if key == "E1":
            t.keyboard.press("Escape")
        else:
            modal.get_by_role("button", name="Close").click()
        modal.wait_for(state="detached")
        assert button.evaluate("el=>el===document.activeElement")
        assert t.input_value("#gapTeam") == "e1"
        assert t.input_value("#gapWeek") == "0"
        assert t.input_value("#gapArchive") == "Ambiguous event identity"
    gap_button = t.locator('#gapRows [data-gap-event="E1"]')
    gap_button.press("Enter")
    nested = t.locator("#weeklyGap [data-duplicate-event]")
    nested.press("Enter")
    t.locator("#duplicateReview").wait_for()
    t.keyboard.press("Escape")
    t.locator("#duplicateReview").wait_for(state="detached")
    assert nested.evaluate("el=>el===document.activeElement")
    t.keyboard.press("Escape")
    t.locator("#weeklyGap").wait_for(state="detached")
    assert gap_button.evaluate("el=>el===document.activeElement")
    assert t.evaluate("""() => {
      const saved=d, {archiveDuplicates:groups,gaps}=d.audit;
      const group=groups[1], listing=d.weeklyV1[0], gap=gaps[0];
      const rejects=(patch, weeklyV1=saved.weeklyV1)=>{
        d={...saved,weeklyV1,audit:{...saved.audit,...patch}};
        return !linkedDuplicate("E1");
      };
      const ok=rejects({archiveDuplicates:null}) &&
        rejects({archiveDuplicates:[groups[0]]}) &&
        rejects({archiveDuplicates:[group,group]}) &&
        rejects({archiveDuplicates:[{...group,entries:group.entries.slice(1)}]}) &&
        rejects({gaps:[gap,gap]}) && rejects({},[listing,listing]) &&
        rejects({},[[...listing.slice(0,5),[3,0]]]) &&
        rejects({gaps:[{...gap,archive:"No entry"}]}) &&
        [{week:1},{away:"B",home:"A"},{time:"2026-09-10T18:00:00.000001+00:00"}]
          .every(change=>rejects({archiveDuplicates:[{...group,weekly:{...group.weekly,...change}}]}));
      d=saved;
      return ok && window.beforeLinks===JSON.stringify([d,notes]);
    }""")
    t.evaluate("() => { d=data.leagues[league]=window.previousLeague; render(); }")


def check_missing_archive_finals(t):
    """A missing file and a missing ID in an available file need different checks."""
    t.evaluate("""() => {
      window.previousLeague=d;
      const gap=(week,archiveWeek,id)=>({week,archiveWeek,id,
        time:"2026-09-10T18:00:00+00:00",updated:"2026-09-11T01:00:00+00:00",
        away:"A",home:"B",final:true,archive:"No entry",reason:"Archive entry missing"});
      const gaps=[
        gap(12,"uncertain","UNCERTAIN"),gap(3,"reconstructed","REBUILT"),
        gap(0,"present","FIRST"),gap(1,"absent","ABSENT"),
        {...gap(0,"present","SECOND"),missingKeySide:"home"},
        {...gap(0,"present","WAIT"),final:false,reason:"Score missing"},
        {...gap(0,"present","OTHER"),archive:"No score",reason:"Archive score missing"},
        gap(4,"<img src=x>","UNKNOWN"),
        gap(7,"present","LEFT"),gap(7,"absent","RIGHT")
      ];
      d=data.leagues[league]={...d,audit:{...d.audit,gaps,overdue:1}};
      window.beforeMissing=JSON.stringify([d,notes,localStorage]);
      render();
    }""")
    t.locator("#resultGaps > summary").press("Enter")
    t.fill("#gapTeam", "no match")
    t.select_option("#gapTiming", "overdue")
    t.select_option("#gapKeys", "missing")
    panel = t.locator("#missingArchiveFinals")
    panel.locator("summary").press("Enter")
    assert "8 finals · 6 weeks" in panel.inner_text()
    assert not panel.locator("img").count()
    rows = panel.locator("tbody tr")
    assert rows.locator("th").all_inner_texts() == ["0", "1", "3", "4", "7", "12"]
    assert "2 of 3" in rows.first.inner_text()
    for i, label in enumerate(["Week file present", "Week file absent",
                               "Reconstructed week file", "Status unavailable",
                               "Status unavailable", "Week mapping uncertain"]):
        assert label in rows.nth(i).inner_text()
    button = panel.get_by_role("button", name="Review 2 missing entries for week 0")
    button.press("Enter")
    assert t.evaluate("document.activeElement.id==='gapWeek'")
    assert t.input_value("#gapArchive") == "No entry"
    assert t.input_value("#gapReason") == "Archive entry missing"
    assert t.input_value("#gapWeek") == "0"
    assert t.inner_text("#gapCount") == "2 of 10 games"
    for key in ["FIRST", "SECOND"]:
        assert key in t.inner_text("#gapRows")
    assert "WAIT" not in t.inner_text("#gapRows")
    t.select_option("#gapKeys", "missing")
    assert t.inner_text("#gapCount") == "1 of 10 games"
    back = t.locator("#returnArchiveWeek")
    back.press("Enter")
    assert button.evaluate("b=>document.activeElement===b")
    rows.nth(1).get_by_role("button").press("Enter")
    assert "ABSENT" in t.inner_text("#gapRows")
    assert t.inner_text("#gapCount") == "1 of 10 games"
    t.locator("#clearGaps").press("Enter")
    assert back.is_hidden()
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("beforeMissing===JSON.stringify([d,notes,localStorage])")
    assert t.evaluate("!missingArchiveFinals(d.audit.gaps.slice(5,7))")
    t.evaluate("() => { d=data.leagues[league]=window.previousLeague; render(); }")


def check_archive_weeks(t):
    """No-entry subsets remain separate from grades and matchup differences."""
    t.evaluate("""() => {
      window.previousLeague=d;
      const time="2026-09-10T18:00:00+00:00", updated="2026-09-11T01:00:00+00:00";
      const gaps=["present","absent","uncertain","reconstructed",undefined,"<img src=x>","present"]
        .map((archiveWeek,i)=>({
          id:"FILE_"+i, week:i, away:"A", home:"B", time, updated, archiveWeek,
          archive:i===6?"No score":"No entry", final:i!==1,
          reason:i===1?"Post-kickoff file missing score":
            i===6?"Archive score missing":"Archive entry missing"
        }));
      const archiveWeekDifferences=[
        {id:"<img src=x>",week:0,files:[
          {week:0,gameWeek:0,reconstructed:false},
          {week:2,gameWeek:2,reconstructed:true}]},
        {id:"OTHER",week:1,files:[{week:3,gameWeek:4,reconstructed:false}]},
        {id:"UNKNOWN",week:5,files:[{week:4,gameWeek:null,reconstructed:true}]}
      ];
      d=data.leagues[league]={...d,audit:{...d.audit,gaps,overdue:1,archiveWeekDifferences}};
      window.beforeFiles=JSON.stringify([d,notes]);
      render();
    }""")
    t.locator("#resultGaps > summary").press("Enter")
    select = t.locator("#gapArchive")
    select.select_option("No entry")
    assert t.inner_text("#gapCount") == "6 of 7 games"
    assert not t.locator("#gapRows img").count()
    for i, label in enumerate(["Week file present", "Week file absent", "Week mapping uncertain", "Reconstructed week file"]):
        select.select_option(label=f"{label} (1)")
        assert t.inner_text("#gapCount") == "1 of 7 games"
        assert f"FILE_{i}" in t.inner_text("#gapRows")
        assert label in t.inner_text("#gapRows")
        assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    t.select_option("#gapTiming", "overdue")
    assert t.inner_text("#gapCount") == "0 of 7 games"
    select.select_option("Week file absent")
    assert t.inner_text("#gapCount") == "1 of 7 games"
    assert t.evaluate("gapFollowUp(d.audit.gaps[1]).includes('newer weekly file')")
    assert t.evaluate("gapFollowUp(d.audit.gaps[0]).includes('event ID')")
    panel = t.locator("#archiveWeekReview")
    panel.locator("summary").press("Enter")
    assert "Event IDs 3 · Duplicate IDs 1" in panel.inner_text()
    rows = panel.locator("tbody tr")
    assert rows.count() == 3
    assert "<img src=x>" in rows.first.inner_text() and not panel.locator("img").count()
    assert "Week 0 · Original" in rows.first.inner_text()
    assert "Week 2 · Reconstructed" in rows.first.inner_text()
    assert "Duplicate ID · Ambiguous" in rows.first.inner_text()
    assert "Single entry" in rows.nth(1).inner_text()
    assert "Game says week 4" in rows.nth(1).inner_text()
    assert "Game week unavailable" in rows.last.inner_text()
    assert panel.get_by_role("button").count() == 1
    t.fill("#gapTeam", "no match")
    panel.get_by_role("button", name="Week 2 · Review uncertain gaps (1)").press("Enter")
    assert t.evaluate("document.activeElement.id==='gapWeek'")
    assert t.input_value("#gapWeek") == "2"
    assert select.input_value() == "Week mapping uncertain"
    assert t.inner_text("#gapCount") == "1 of 7 games"
    assert "FILE_2" in t.inner_text("#gapRows")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("""() => !archiveWeekReview({}) &&
        !archiveWeekReview({archiveWeekDifferences:[]}) &&
        archiveWeekReview({archiveWeekDifferences:null}).includes("unavailable")""")
    assert t.evaluate("window.beforeFiles===JSON.stringify([d,notes])")
    t.evaluate("() => { d=data.leagues[league]=window.previousLeague; render(); }")


def check_archive_differences(t):
    """Separate weekly schedule conflicts without inferring any score."""
    t.evaluate("""() => {
      window.previousLeague=d;
      const time="2026-09-10T18:00:00+00:00", updated="2026-09-11T01:00:00+00:00";
      const earlier="2026-09-10T17:59:59.999999+00:00";
      const gaps=[
        {away:"A", home:"B", time:earlier},
        {away:"B", home:"A", time},
        {away:"<img src=x>", home:"B", time:"2026-09-10T18:00:00.000001+00:00"},
        {away:"A", home:"TBD", time:null},
        undefined
      ].map((archiveMatchup,i)=>({
        id:"DIFF_"+i,week:0,away:"A",home:"B",time,updated,archiveMatchup,
        archive:"Different kickoff or teams",final:i!==3,
        reason:i===3?"Post-kickoff file missing score":"Kickoff or identity conflict"
      }));
      const week={week:0,updated,missing:1,verified:0,unverified:4,overdue:1,
                  games:5,lastStart:time,undated:0};
      d=data.leagues[league]={...d,audit:{...d.audit,gaps,overdue:1,
        inventory:{...d.audit.inventory,weeks:[week]}}};
      window.beforeDiff=JSON.stringify([d,notes]);
      render();
    }""")
    t.locator("#resultGaps > summary").press("Enter")
    select = t.locator("#gapArchive")
    select.select_option("Different kickoff or teams")
    assert t.inner_text("#gapCount") == "5 of 5 games"
    assert t.locator("#gapRows .archiveDifference").count() == 4
    for i, (label, messages) in enumerate([
        ("Kickoff only", ["Archive kickoff earlier", "17:59:59.999999 UTC"]),
        ("Team codes only", ["Team order reversed", "B vs A"]),
        ("Kickoff and team codes", ["Away team differs", "Archive kickoff later",
                                   "18:00:00.000001 UTC", "<img src=x>"]),
        ("Incomplete matchup", ["Team identity unresolved", "Archive kickoff unavailable"]),
    ]):
        select.select_option(label=f"{label} (1)")
        assert t.inner_text("#gapCount") == "1 of 5 games"
        assert f"DIFF_{i}" in t.inner_text("#gapRows")
        detail = t.locator("#gapRows .archiveDifference")
        detail.locator("summary").press("Enter")
        assert "18:00:00 UTC" in detail.inner_text()
        assert all(message in detail.inner_text() for message in messages)
        assert not detail.locator("img").count()
        assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    t.select_option("#gapTiming", "overdue")
    t.select_option("#gapWeek", "0")
    t.fill("#gapTeam", "diff_3")
    assert t.inner_text("#gapCount") == "1 of 5 games"
    t.select_option("#gapReason", "Kickoff or identity conflict")
    assert t.inner_text("#gapCount") == "0 of 5 games"
    t.locator("#weekInventory > summary").press("Enter")
    t.locator('[data-review-week="0"]').press("Enter")
    assert select.input_value() == ""
    assert t.inner_text("#gapCount") == "5 of 5 games"
    assert t.evaluate("window.beforeDiff===JSON.stringify([d,notes])")
    t.evaluate("() => { d=data.leagues[league]=window.previousLeague; configure(); }")


def check_gap_timing(t):
    """One file can span every kickoff boundary. Only missing scores count."""
    t.evaluate("""() => {
      window.previousLeague=d;
      const updated="2026-09-10T18:00:00+00:00";
      const gaps=["18:00:00.000001","18:00:00","17:59:59.999999","12:00:00.000001",
                  "12:00:00","11:59:59.999999","12:00:00"].map((clock,i)=>({
        id:"CLOCK_"+i, week:0, time:"2026-09-10T"+clock+"+00:00", updated,
        away:"A",home:"B",archive:i===2?"No score":"Score recorded",final:i===6,
        reason:i===0?"Weekly file predates kickoff":i===1?"Kickoff-time file missing score":
          i===6?"Score conflict":"Post-kickoff file missing score"
      }));
      const week={week:0,updated,missing:6,verified:0,unverified:1,overdue:6,
                  games:7,lastStart:gaps[0].time,undated:0};
      d=data.leagues[league]={...d,audit:{...d.audit,gaps,overdue:6,
        inventory:{...d.audit.inventory,weeks:[week]}}};
      window.beforeTiming=JSON.stringify([d,notes]);
      render();
    }""")
    t.locator("#resultGaps > summary").press("Enter")
    timing = t.get_by_role("combobox", name="Status and weekly file timing")
    timing.press("ArrowDown")
    assert timing.input_value() == "overdue"
    assert t.inner_text("#gapCount") == "6 of 7 games"
    assert "Before kickoff · 1 · At kickoff · 1 · After kickoff · 4" in t.inner_text(
        "#resultGaps"
    )
    for label, ids in [
        ("All after kickoff", [2, 3, 4, 5]),
        ("Before kickoff", [0]),
        ("At kickoff", [1]),
        ("First six hours", [2, 3]),
        ("6+ hours after kickoff", [4, 5]),
        ("Unverified final", [6]),
    ]:
        timing.select_option(label=f"{label} ({len(ids)})")
        rows = t.locator("#gapRows tbody tr")
        assert rows.count() == len(ids)
        for index, event in enumerate(ids):
            assert f"CLOCK_{event}" in rows.nth(index).inner_text()
        assert t.locator("#gapRows details").count() == (0 if ids == [6] else len(ids))
    timing.select_option("First six hours")
    t.select_option("#gapWeek", "0")
    t.select_option("#gapReason", "Post-kickoff file missing score")
    t.select_option("#gapArchive", "No score")
    t.fill("#gapTeam", "clock_2")
    assert t.inner_text("#gapCount") == "1 of 7 games"
    t.locator("#gapRows summary").press("Enter")
    t.fill("#gapTeam", "  CLOCK_2  ")
    assert t.locator("#gapRows details").evaluate("el=>el.open")
    detail = t.inner_text("#gapRows details")
    assert "17:59:59.999999 UTC" in detail and "18:00:00 UTC" in detail
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    t.fill("#gapTeam", "clock_3")
    assert t.inner_text("#gapCount") == "0 of 7 games"
    assert t.inner_text("#gapActive").endswith("5 active filters")
    t.evaluate("""() => {
      $("weeklyChanges").open=true;
      $("scheduleComparison").innerHTML='<input id="retainedQuery" value="CLOCK_2">';
      window.retained=$("retainedQuery");
    }""")
    t.get_by_role("button", name="Clear result filters").click()
    assert t.evaluate("""() => ["gapWeek","gapTiming","gapReason","gapArchive","gapTeam"]
      .every(id=>$(id).value==="") && $("resultGaps").open && $("weeklyChanges").open &&
      $("retainedQuery")===window.retained && window.retained.value==="CLOCK_2" """)
    assert t.inner_text("#gapCount") == "7 of 7 games"
    assert t.inner_text("#gapActive").endswith("No active filters")
    assert t.locator("#gapRows tbody tr").count() == 7
    timing.select_option("overdue")
    t.fill("#gapTeam", "clock_3")
    t.locator("#weekInventory > summary").press("Enter")
    t.locator('[data-review-week="0"]').press("Enter")
    assert t.evaluate("document.activeElement.id==='gapWeek'")
    assert timing.input_value() == ""
    assert t.inner_text("#gapActive").endswith("1 active filter")
    assert t.inner_text("#gapCount") == "7 of 7 games"
    assert t.evaluate("window.beforeTiming===JSON.stringify([d,notes])")
    t.evaluate("""() => {
      d.audit.gaps=d.audit.gaps.filter(g=>g.final);
      d.audit.overdue=0;
      render();
    }""")
    assert not t.locator("#gapTiming").count()
    t.evaluate("() => { d=data.leagues[league]=window.previousLeague; configure(); }")


def check_pending_files(t):
    """Age a frozen review without changing its dispositions or exclusions."""
    t.evaluate("""() => {
      window.originalClock = {league:d, built:data.built, now:Date.now};
      data.built="2026-12-15T12:00:00.000001+00:00";
      Date.now=()=>Date.parse("2026-12-14T11:00:00Z");
      const times=["2026-12-14T12:00:00Z", "2026-12-14T07:00:00.000001-05:00",
                   null, "2026-12-15T11:59:59Z", null, null];
      const audit=times.map((weeklyAt,i)=>({
        id:"P"+i, away:"V", home:"H", weeklyAt,
        time:i===3?"2026-12-15T12:00:00.001Z":"2026-12-17T12:00:00Z",
        status:i<4?"Pending":i===4?"Schedule changed":"Unverified",
        archive:"No score",reason:weeklyAt?"Awaiting kickoff":"No weekly listing yet"
      }));
      d={...d,forward:{generated:data.built,cutoff:data.built,size:6,graded:0,audit,
        counts:{Pending:4,"Schedule changed":1,Unverified:1}}};
      window.frozenBefore=JSON.stringify([d,notes]);
      render();
    }""")
    t.locator("#forwardAudit > summary").press("Enter")
    rows = t.locator("#auditRows tbody tr")
    summary = t.locator("#pendingRecheck")
    assert summary.count() == 1
    assert "2 of 4 pending" in summary.inner_text()
    assert "Weekly file over 24 hours old" in rows.nth(0).inner_text()
    assert "over 24 hours" not in rows.nth(1).inner_text()
    assert "No weekly listing" in rows.nth(2).inner_text()
    assert "Kickoff reached" not in rows.nth(3).inner_text()
    choices = t.locator('#auditFilter option[value^="recheck"]')
    assert choices.all_text_contents() == [
        "Recheck pending games (2)",
        "Pending · Kickoff reached (0)",
        "Pending · File over 24h (1)",
        "Pending · No listing (1)",
    ]
    t.select_option("#auditFilter", "recheckMissing")
    assert "Event P2" in rows.inner_text()
    t.select_option("#auditFilter", "recheckOld")
    assert "Event P0" in rows.inner_text()
    t.select_option("#auditFilter", "recheckKickoff")
    assert not rows.count()
    t.select_option("#auditFilter", "recheck")
    assert rows.count() == 2
    assert "Event P0" in rows.first.inner_text() and "Event P2" in rows.last.inner_text()
    t.fill("#auditQuery", "Event P1")
    assert "hidden by filters" in t.inner_text("#auditCount")
    t.evaluate("""() => {
      Date.now=()=>Date.parse("2026-12-15T12:00:00.001Z");
      updateTimes();
    }""")
    assert "4 of 4 pending" in summary.inner_text()
    assert t.inner_text("#auditCount") == "1 of 6 games"
    assert "Event P1" in rows.inner_text()
    assert t.evaluate("document.activeElement.id==='auditQuery'")
    t.fill("#auditQuery", "")
    assert rows.count() == 4 and "Kickoff reached" in rows.last.inner_text()
    assert "Pending" in rows.last.inner_text()
    # All four games already need attention. New reasons must still update
    # their own filtered rows even when the overall count stays at four.
    t.select_option("#auditFilter", "recheckKickoff")
    assert "Event P3" in rows.inner_text()
    t.locator("#auditRows .scroll").focus()
    t.evaluate("""() => {
      Date.now=()=>Date.parse("2026-12-18T12:00:00Z");
      updateTimes();
    }""")
    assert t.evaluate("document.activeElement.matches('#auditRows .scroll')")
    assert rows.count() == 4 and "Kickoff reached" in rows.first.inner_text()
    assert "Weekly file over 24 hours old" in rows.first.inner_text()
    assert "No weekly listing" in rows.nth(2).inner_text()
    assert choices.all_text_contents() == [
        "Recheck pending games (4)",
        "Pending · Kickoff reached (4)",
        "Pending · File over 24h (3)",
        "Pending · No listing (1)",
    ]
    assert "4 of 4 pending" in summary.inner_text()
    t.select_option("#auditFilter", "recheckOld")
    assert rows.count() == 3
    t.select_option("#auditReason", "No weekly listing yet")
    assert not rows.count()
    t.select_option("#auditFilter", "recheckKickoff")
    assert "Event P2" in rows.inner_text()
    t.select_option("#auditReason", "")
    t.select_option("#auditFilter", "recheckOld")
    t.fill("#auditQuery", "Event P2")
    assert "hidden by filters" in t.inner_text("#auditCount")
    t.locator("#clearAuditFilters").press("Enter")
    assert t.input_value("#auditQuery") == "Event P2"
    assert "Event P2" in rows.inner_text()
    t.fill("#auditQuery", "")
    t.select_option("#auditFilter", "recheckKickoff")
    t.locator("#auditRows .scroll").focus()
    # Rolling the device clock back cannot make the file newer than at build.
    t.evaluate("""() => {
      Date.now=()=>Date.parse("2026-12-01T00:00:00Z");
      updateTimes();
    }""")
    assert not rows.count()
    assert t.evaluate("document.activeElement.id==='auditFilter'")
    t.select_option("#auditFilter", "recheck")
    assert rows.count() == 2
    t.locator("#auditRows .scroll").focus()
    t.evaluate("updateTimes()")
    assert t.evaluate("document.activeElement.matches('#auditRows .scroll')")
    assert t.evaluate("window.frozenBefore===JSON.stringify([d,notes])")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    t.evaluate("""() => {
      d=originalClock.league;
      data.built=originalClock.built;
      Date.now=originalClock.now;
      render();
    }""")


def check_unverified_files(t):
    """An update in the same displayed minute can still predate kickoff."""
    t.evaluate("""() => {
      window.oldReview = {league:d, built:data.built};
      data.built = "2026-12-15T00:00:00+00:00";
      const time = "2026-12-13T18:00:00.000001+00:00";
      const audit = [
        "2026-12-13T18:00:00Z", "2026-12-13T13:00:00.000001-05:00",
        "2026-12-13T18:00:00.000002Z", null, "2026-12-15T00:00:00.000001Z",
        "2026-12-13T18:00:00Z"
      ].map((weeklyAt,i)=>({
        id:"TEST_"+i, away:"V", home:"H", time, weeklyAt,
        status:i===5?"Schedule changed":"Unverified", overdue:i<3,
        archive:i===0?"Score recorded":"No score", outcome:null,
        reason:["Weekly file predates kickoff","Kickoff-time file missing score",
          "Post-kickoff file missing score","No weekly listing","Future source timestamp",
          "Team order or kickoff differs"][i]
      }));
      d = {...d, forward:{generated:time, cutoff:time, size:audit.length, graded:0,
        counts:{Unverified:5,"Schedule changed":1}, audit}};
      window.beforeTiming=JSON.stringify([d,notes]);
      render();
    }""")
    t.locator("#forwardAudit > summary").press("Enter")
    timing = t.get_by_role("combobox", name="Weekly file timing for unverified games")
    assert timing.count() == 1
    assert t.evaluate("""() => {
      const row = d.forward.audit[0];
      return unverifiedTiming({...row,weeklyAt:data.built}) === "After kickoff"
        && unverifiedTiming({...row,weeklyAt:"bad timestamp"}) === "Timing unavailable";
    }""")
    rows = t.locator("#auditRows tbody tr")
    assert rows.count() == 6 and not rows.last.locator("details").count()
    assert timing.locator("option").count() == 6
    for i, phase in enumerate([
        "Before kickoff", "At kickoff", "After kickoff", "No weekly listing",
        "After review build",
    ]):
        timing.select_option(label=f"{phase} (1)")
        assert rows.count() == 1 and f"Event TEST_{i}" in rows.inner_text()
        assert t.inner_text("#auditCount") == "1 of 6 games"
        if i == 3:
            assert not rows.locator("details").count()
            continue
        details = rows.locator("details")
        assert phase in details.inner_text()
        details.locator("summary").press("Enter")
        assert "18:00:00.000001 UTC" in details.inner_text()
        expected = {
            0: "2026-12-13 18:00:00 UTC",
            1: "2026-12-13 18:00:00.000001 UTC",
            2: "2026-12-13 18:00:00.000002 UTC",
            4: "2026-12-15 00:00:00.000001 UTC",
        }[i]
        assert details.locator("p").nth(1).inner_text() == f"Weekly file\n{expected}"
        assert "2026-12-15 00:00:00 UTC" in details.locator("p").last.inner_text()
        assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    timing.select_option(label="Before kickoff (1)")
    t.select_option("#auditFilter", "overdue")
    t.select_option("#auditArchive", "Score recorded")
    assert rows.count() == 1 and "Unverified" in rows.inner_text()
    t.fill("#auditQuery", "Event TEST_2")
    assert "hidden by filters" in t.inner_text("#auditCount")
    t.locator("#clearAuditFilters").press("Enter")
    assert timing.input_value() == "" and "Event TEST_2" in rows.inner_text()
    assert t.evaluate("window.beforeTiming===JSON.stringify([d,notes])")
    t.evaluate("() => { d=oldReview.league; data.built=oldReview.built; render(); }")


def check_result_sources(t):
    """The two sources must describe the original game before a score counts."""
    t.evaluate("""() => {
      window.savedSources={d,built:data.built,clock:Date.now};
      data.built="2026-12-13T20:00:00+00:00";
      Date.now=()=>Date.parse(data.built);
      const cutoff="2026-12-12T12:00:00+00:00", updated=data.built;
      const time="2026-12-13T14:00:00+00:00", early="2026-12-13T18:00:00+00:00";
      const weeklyV1=[], notebookChecks={}, gaps=[];
      const audit=[
        ["A","Score recorded","Score conflict",true],
        ["C","Invalid score","Score conflict",true],
        ["D","No score","Archive score missing",true],
        ["E","Score recorded","Post-kickoff file missing score",false],
        ["F","Reconstructed archive","Post-kickoff file missing score",false],
        ["G","No score","Post-kickoff file missing score",false],
        ["H","Score recorded","No weekly listing",false],
      ].map(([away,archive,reason,final],i)=>{
        const id="2026_01_"+away+"_B", home="B", start=i===5?early:time;
        const overdue=i===3||i===4;
        if(i!==6){
          weeklyV1.push([id,1,away,home,start,final?"unverified":null]);
          notebookChecks[id]={time:start,archive,reason,updated,overdue};
          if(final||overdue) gaps.push({id,week:1,away,home,time:start,archive,reason,updated,final});
        }
        return {id,away,home,time:start,archive,reason,weeklyAt:i===6?null:updated,
                overdue,status:"Unverified",outcome:null};
      });
      const weeks=[{week:1,updated,games:6,verified:0,unverified:3,overdue:2,missing:3}];
      d={...d,season:2026,weeklyV1,notebookChecks,evaluation:{...d.evaluation,finals:3},
        audit:{weeklyCount:6,verified:0,overdue:2,gaps,starts:[],inventory:{weeks,unlisted:[],gaps:[]}},
        forward:{snapshotDigest:"a".repeat(64),cutoff,generated:cutoff,size:7,graded:0,
          counts:{Unverified:7},audit}};
      window.sourceFixture=JSON.stringify([d,notes,localStorage]);
      render();
    }""")
    summary = t.locator("#resultSources")
    assert summary.count() == 1
    groups = t.locator("#auditEvidence")
    rows = t.locator("#auditRows tbody tr")
    for key, codes in [("weekly", "EH"), ("archive", "CD"), ("both", "FG"), ("conflict", "A")]:
        button = summary.locator(f'[data-evidence="{key}"]')
        assert str(len(codes)) in button.inner_text()
        button.press("Enter")
        assert groups.evaluate("s=>s===document.activeElement")
        assert groups.input_value() == key
        assert rows.count() == len(codes)
        for code in codes:
            assert "Event 2026_01_" + code + "_B" in t.inner_text("#auditRows")
    groups.select_option("weekly")
    files = t.locator("#auditWeek")
    files.select_option("1")
    assert rows.count() == 1 and "2026_01_E_B" in rows.inner_text()
    assert "Week 1 · Within 24h at build" in rows.inner_text()
    files.select_option("missing")
    assert rows.count() == 1 and "2026_01_H_B" in rows.inner_text()
    t.select_option("#auditTiming", "No weekly listing")
    assert rows.count() == 1 and "2026_01_H_B" in rows.inner_text()
    summary.locator('[data-evidence="archive"]').press("Enter")
    assert files.input_value() == ""
    t.select_option("#auditReason", "Score conflict")
    assert rows.count() == 1 and "Invalid score" in rows.inner_text()
    summary.locator('[data-evidence="both"]').press("Enter")
    t.select_option("#auditFilter", "overdue")
    assert rows.count() == 1 and "Reconstructed archive" in rows.inner_text()
    t.fill("#auditQuery", "Event 2026_01_G_B")
    assert "hidden by filters" in t.inner_text("#auditCount")
    t.locator("#clearAuditFilters").press("Enter")
    assert groups.input_value() == "" and rows.count() == 1
    summary.locator('[data-evidence="both"]').press("Enter")
    assert t.input_value("#auditQuery") == "Event 2026_01_G_B"
    assert rows.count() == 1
    t.select_option("#auditFilter", "scoreDue")
    assert not rows.count()
    t.evaluate("Date.now=()=>Date.parse(data.built)+4*3600000; updateTimes()")
    assert rows.count() == 1 and "2026_01_G_B" in rows.inner_text()
    assert t.evaluate("sourceFixture===JSON.stringify([d,notes,localStorage])")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    for change in (
        "d.audit.gaps[0].reason='Archive score missing'",
        "d.forward.audit[1].archive='Score recorded'",
        "d.forward.audit[6].reason='Score conflict'",
        "delete d.notebookChecks", "delete d.audit.inventory",
        "d.audit.gaps.push(d.audit.gaps[1])",
        "d.forward.audit[5].time=d.forward.audit[0].time",
    ):
        t.evaluate("()=>{d=JSON.parse(sourceFixture)[0];" + change + ";render()}")
        assert not groups.count() and not files.count() and not summary.count(), change
    t.evaluate("""()=>{d=savedSources.d;data.built=savedSources.built;
      Date.now=savedSources.clock;render()}""")


def check_delayed_scores(t):
    """Exercise overdue and absent listings even before real results arrive."""
    t.evaluate("""() => {
      window.previousLeague = d;
      const time = "2026-12-13T18:00:00Z";
      const audit = [
        {away:"V", home:"H", status:"Unverified", time, weeklyAt:"2026-12-13T17:00:00Z",
          reason:"Weekly file predates kickoff", archive:"Score recorded", overdue:true},
        {away:"C", home:"D", status:"Unverified", time, weeklyAt:null,
          reason:"No weekly listing", archive:"No entry", overdue:false}
      ];
      d = {...d, forward:{generated:time, cutoff:time, size:2, graded:0,
        counts:{Unverified:2}, audit}};
      render();
    }""")
    t.click("#forwardAudit > summary")
    assert "1 weekly listing still lacked a score" in t.inner_text("#view")
    assert "1 of 2 unverified games" in t.inner_text("#view")
    t.select_option("#auditFilter", "overdue")
    assert t.inner_text("#auditCount") == "1 of 2 games"
    assert "No listing" not in t.inner_text("#auditRows")
    assert "Score missing after 6+ hours" in t.inner_text("#auditRows")
    t.select_option("#auditFilter", "Unverified")
    assert t.inner_text("#auditCount") == "2 of 2 games"
    t.select_option("#auditArchive", "Score recorded")
    t.select_option("#auditReason", "Weekly file predates kickoff")
    assert t.inner_text("#auditCount") == "1 of 2 games"
    assert "Score recorded" in t.inner_text("#auditRows")
    assert "Score missing after 6+ hours" in t.inner_text("#auditRows")
    t.select_option("#auditReason", "No weekly listing")
    assert t.inner_text("#auditCount") == "0 of 2 games"
    t.select_option("#auditArchive", "No entry")
    assert not t.locator("#auditRows .warning").count()
    assert "No listing" in t.inner_text("#auditRows")
    assert t.inner_text("#auditCount") == "1 of 2 games"
    t.evaluate("() => { d = window.previousLeague; render(); }")


def compare_histories(t):
    """The comparison is read-only and a return trip keeps the selected row."""
    trigger = t.locator('[data-history-event="103"]')
    assert trigger.evaluate("b=>b.getBoundingClientRect().right<=innerWidth")
    assert t.evaluate("""() => {
      const check = d.notebookChecks["103"];
      return !canCompareListing(check, "different kickoff")
        && !canCompareListing({...check, pair:["Alpha","Alpha"]},check.time)
        && !canCompareListing({...check, pair:["Alpha","Unknown"]},check.time);
    }""")
    trigger.focus()
    t.keyboard.press("Enter")
    modal = t.get_by_role("dialog", name="Alpha vs Beta")
    modal.wait_for()
    assert t.evaluate("document.activeElement.id === 'closeHistory'")
    assert "Week 0" in modal.inner_text()
    assert "Event 103" in modal.inner_text()
    nearby = modal.locator("#adjacentStarts")
    nearby.locator("summary").press("Enter")
    assert "Event 101" in nearby.inner_text()
    assert "Event 105" in nearby.inner_text()
    assert "Kickoff pending" in nearby.inner_text()
    nearby.locator("summary").press("Enter")
    assert "Within 24 hours" in modal.inner_text()
    assert not modal.locator("textarea, input, [data-game], [data-weekly-game]").count()
    assert modal.locator("#meetings tbody tr").count() == 2
    assert modal.locator("#meetings tbody tr").first.locator(
        "td"
    ).all_inner_texts() == ["0", "7"]
    assert modal.locator("#meetings tbody tr").last.locator("td").all_inner_texts() == [
        "0",
        "0",
    ]
    first = modal.get_by_role("region", name="Alpha game history")
    second = modal.get_by_role("region", name="Beta game history")
    assert first.locator("tbody tr").count() == 5
    assert second.locator("tbody tr").count() == 2
    assert "Unverified finals excluded · 1" in modal.inner_text()
    modal.locator(".filterImpact > summary").press("Enter")
    modal.locator(".leftOut summary").press("Enter")
    excluded = modal.get_by_role("region", name="Alpha outside sample limit")
    assert excluded.locator("tbody td").all_inner_texts() == ["Beta", "0", "0", "0", "0"]
    assert "1 game · 0 losses" in modal.locator(".leftOut summary").inner_text()
    assert modal.evaluate("el=>el.scrollWidth<=el.clientWidth")
    t.select_option("#historySample", "10")
    assert not modal.locator(".leftOut").count()
    assert first.locator("tbody tr").count() == 6
    assert second.locator("tbody tr").count() == 2
    t.select_option("#historySample", "season")
    assert first.locator("tbody tr").count() == 6
    assert "Margin -1.2" in modal.inner_text()
    assert "Margin 3.5" in modal.inner_text()
    assert modal.locator("#meetings tbody tr").count() == 2
    assert modal.evaluate("el=>el.scrollWidth<=el.clientWidth")
    t.keyboard.press("Escape")
    t.locator("#listingHistory").wait_for(state="detached")
    assert trigger.evaluate("b=>b===document.activeElement")
    assert t.input_value("#laterDate") == "2026-12-19"
    assert t.input_value("#laterWeek") == "0"
    assert t.input_value("#laterQuery") == "aLpHa"
    assert t.evaluate("window.savedResearch===JSON.stringify([query,notes])")


def check_later(t):
    """An exact boundary, Eastern midnight, week zero and unmapped teams."""
    t.evaluate("""() => {
      window.savedLeague=d;
      window.savedNow=Date.now;
      window.savedBuilt=data.built;
      data.built="2026-12-13T04:59:00+00:00";
      Date.now=()=>Date.parse(data.built);
      const end="2026-12-20T04:59:00+00:00";
      const first="2026-12-20T04:59:00.000001+00:00";
      const last="2026-12-20T05:00:00+00:00";
      const weeks=[0,2].map((week,i)=>({week,updated:i?"2026-12-11T04:59:00+00:00":"2026-12-12T05:00:00+00:00",
        lastStart:i?last:first,games:i?2:3,verified:0,unverified:0,missing:i?2:3,overdue:0,undated:i?0:1}));
      const alpha=[["2026-12-01","Beta",0,0],["2026-12-10","Beta",0,7],
        ...[2,3,4,5].map(n=>["2026-12-0"+n,"Gamma",3,3])];
      const beta=[["2026-12-01","Alpha",0,0],["2026-12-10","Alpha",7,0]];
      const gap={week:1,time:"2026-12-11T18:00:00+00:00",away:"A",home:"B",
        pair:["Alpha","Beta"],final:true,reason:"Score conflict",archive:"Score recorded",updated:data.built};
      window.savedResearch=JSON.stringify([query,notes]);
      d=data.leagues[league]={...d,games:[],weeklyListings:[],
        teams:{Alpha:[],Beta:[],Other:[],Gamma:[]},history:{Alpha:alpha,Beta:beta,Other:[],Gamma:alpha.slice(2).map(([when])=>[when,"Alpha",3,3])},weeklyV1:[
        ["105",2,"A","O",last,null],
        ["102",0,"A","B",null,null],
        ["104",2,"<img src=x>",null,last,null],
        ["101",0,"A","B",end,null],
        ["103",0,"A","B",first,null]],
        adjacent:{unmapped:1,byGame:{"103":{
          Alpha:{before:[["101","Beta"]],after:[["105","Other"]],overlap:0,undated:1},
          Beta:{before:[["101","Alpha"]],after:[],overlap:0,undated:1}}}},
        notebookChecks:{
          "101":{pair:["Alpha","Beta"]},"102":{pair:["Alpha","Beta"]},
          "103":{pair:["Alpha","Beta"],time:first},"104":{pair:null,reason:"Missing weekly team key"},
          "105":{pair:["Alpha","Other"],time:last}},
        audit:{...d.audit,gaps:[gap],starts:[],expected:0,undated:1,end,inventory:{weeks,unlisted:[],gaps:[],nextStart:end,lastStart:last}}};
      window.savedData=JSON.stringify(d);
      page="Board"; configure();
    }""")
    t.fill("#search", "aLpHa")
    assert not t.locator("[data-game],[data-weekly-game]").count()
    t.focus("#browseLater")
    t.keyboard.press("Enter")
    assert t.evaluate("document.activeElement.id==='laterQuery'")
    assert t.input_value("#laterQuery") == "aLpHa"
    assert t.inner_text("#laterCount") == "2 of 3 games"
    rows = t.locator("#laterRows tbody tr")
    visible = t.locator("#laterRows tbody tr:visible")
    assert not t.text_content("#windowAge")
    age = t.locator("#laterStarts").get_by_role("combobox", name="Weekly file age")
    assert age.locator("option").all_text_contents() == [
        "All ages (3)",
        "Within 24 hours (1)",
        "Over 24 hours (2)",
    ]
    age.select_option("old")
    assert visible.count() == 1 and "105" in visible.inner_text()
    age.select_option("recent")
    assert visible.count() == 1 and "103" in visible.inner_text()
    # At exactly 24 hours the first file is still recent. Both other
    # starts now fall within seven days, even the one hidden by search.
    t.evaluate("() => { Date.now=()=>Date.parse(data.built)+60000; updateTimes(); }")
    assert "2 from files over 24 hours old" in t.inner_text("#windowAge")
    assert "Within 24 hours" in visible.inner_text()
    # Age out the trigger while comparing.
    t.locator('[data-history-event="103"]').press("Enter")
    t.evaluate("""() => {
      Date.now=()=>Date.parse(data.built)+60001;
      document.dispatchEvent(new Event("visibilitychange"));
    }""")
    assert "Over 24 hours" in t.locator("#listingHistory p").first.inner_text()
    t.keyboard.press("Escape")
    t.locator("#listingHistory").wait_for(state="detached")
    assert age.evaluate("s=>s===document.activeElement")
    assert not visible.count()
    assert age.input_value() == "recent"
    assert age.locator("option").last.inner_text() == "Over 24 hours (3)"
    t.evaluate("() => { Date.now=()=>Date.parse(data.built); updateTimes(); }")
    assert visible.count() == 1
    t.focus("#laterRows .scroll")
    t.evaluate("() => { Date.now=()=>Date.parse(data.built)+60001; updateTimes(); }")
    assert age.evaluate("s=>s===document.activeElement")
    t.evaluate("() => { Date.now=()=>Date.parse(data.built); updateTimes(); }")
    t.select_option("#laterTiming", "soon")
    assert not visible.count()
    assert "0 of 3 games" in t.inner_text("#laterCount")
    # First start is one microsecond beyond the original window.
    t.evaluate("""() => {
      Date.now=()=>Date.parse(data.built)+1;
      window.dispatchEvent(new Event("pageshow"));
    }""")
    assert "1 weekly start" in t.inner_text("#windowAge")
    assert "over 24 hours" not in t.inner_text("#windowAge")
    assert visible.count() == 1 and "103" in visible.first.inner_text()
    assert "Within 7 days" in visible.first.inner_text()
    assert t.input_value("#laterQuery") == "aLpHa"
    # At exactly seven days, both simultaneous games enter, including the
    # unmapped one. The explicit shortcut clears the later listing search.
    t.evaluate("() => { Date.now=()=>Date.parse(data.built)+60000; updateTimes(); }")
    assert "3 weekly starts" in t.inner_text("#windowAge")
    assert "2 from files over 24 hours old" in t.inner_text("#windowAge")
    assert visible.count() == 1 and "103" in visible.inner_text()
    age.select_option("old")
    assert visible.count() == 1 and "105" in visible.inner_text()
    t.locator("#browseSoon").press("Enter")
    assert age.input_value() == ""
    assert t.evaluate("document.activeElement.id==='laterTiming'")
    assert t.input_value("#laterQuery") == ""
    assert t.input_value("#laterTiming") == "soon"
    assert visible.count() == 3
    assert not t.locator("#laterRows img").count()
    t.fill("#laterQuery", "aLpHa")
    t.evaluate("() => { Date.now=()=>Date.parse(data.built)+1; updateTimes(); }")
    t.select_option("#laterTiming", "later")
    assert visible.count() == 1 and "105" in visible.first.inner_text()
    t.evaluate("() => { Date.now=()=>Date.parse(data.built); updateTimes(); }")
    t.select_option("#laterTiming", "")
    assert "103" in rows.first.inner_text()
    assert "Within 24 hours" in rows.first.inner_text()
    assert "Over 24 hours" in rows.last.inner_text()
    t.select_option("#laterDate", "2026-12-19")
    assert rows.count() == 1 and "103" in rows.first.inner_text()
    t.select_option("#laterWeek", "0")
    age.select_option("recent")
    compare_histories(t)
    assert age.input_value() == "recent"
    t.locator("#clearLater").press("Enter")
    assert t.evaluate("document.activeElement.id==='laterQuery'")
    assert visible.count() == 3 and age.input_value() == ""
    assert t.input_value("#laterDate") == t.input_value("#laterQuery") == ""
    t.fill("#laterQuery", "aLpHa")
    t.select_option("#laterWeek", "")
    t.select_option("#laterDate", "2026-12-20")
    assert rows.count() == 1 and "105" in rows.first.inner_text()
    t.click('[data-history-event="105"]')
    dialog = t.get_by_role("dialog", name="Alpha vs Other")
    assert "No eligible results" in dialog.inner_text()
    assert "No verified meetings" in dialog.inner_text()
    t.click("#closeHistory")
    t.locator("#listingHistory").wait_for(state="detached")
    assert t.evaluate("document.activeElement.dataset.historyEvent==='105'")
    t.fill("#laterQuery", "104")
    assert "Missing weekly team key" in rows.first.inner_text()
    assert not t.locator("#laterRows img, #laterRows button").count()
    t.select_option("#laterWeek", "0")
    assert t.inner_text("#laterCount") == "0 of 3 games. No games match these filters."
    t.click("#weekInventory summary")
    age.select_option("old")
    t.focus('[data-later-week="0"]')
    t.keyboard.press("Enter")
    assert t.evaluate("document.activeElement.id==='laterWeek'")
    assert age.input_value() == ""
    assert t.input_value("#laterDate") == t.input_value("#laterQuery") == ""
    assert rows.count() == 1 and "103" in rows.first.inner_text()
    t.select_option("#laterWeek", "")
    assert rows.count() == 3
    assert t.locator("#laterRows tbody td:nth-child(3)").all_inner_texts() == [
        "103",
        "104",
        "105",
    ]
    t.evaluate("""()=>{Date.now=()=>Date.parse(d.audit.end)-1; updateTimes()}""")
    assert "expired" not in t.inner_text("#windowAge")
    assert "3 weekly starts" in t.inner_text("#windowAge")
    t.evaluate("""()=>{Date.now=()=>Date.parse(d.audit.end); updateTimes()}""")
    assert "window expired" in t.inner_text("#windowAge")
    assert "3 weekly starts" in t.inner_text("#windowAge")
    assert "Start passed" not in rows.first.inner_text()
    t.select_option("#laterTiming", "soon")
    t.click('[data-history-event="103"]')
    assert "Within 7 days" in t.inner_text("#listingHistory")
    t.evaluate("""()=>{Date.now=()=>Date.parse(d.audit.end)+1; updateTimes()}""")
    assert "Start passed" in t.inner_text("#listingHistory")
    t.keyboard.press("Escape")
    t.locator("#listingHistory").wait_for(state="detached")
    assert t.evaluate("document.activeElement.id==='laterTiming'")
    assert visible.count() == 2 and "2 weekly starts" in t.inner_text("#windowAge")
    assert "2 of 3 games" in t.inner_text("#laterCount")
    t.click("nav [data-page=Board]")
    t.locator("#browseSoon").press("Enter")
    assert t.evaluate("document.activeElement.id==='laterTiming'")
    assert t.input_value("#laterTiming") == "soon"
    assert visible.count() == 2
    t.select_option("#laterTiming", "passed")
    assert visible.count() == 1
    assert "Start passed" in rows.first.inner_text()
    assert "Start passed" not in rows.last.inner_text()
    assert "Over 24 hours" in rows.first.inner_text()
    t.click('[data-history-event="103"]')
    assert "Start passed" in t.inner_text("#listingHistory")
    assert "Over 24 hours" in t.inner_text("#listingHistory")
    t.click("#closeHistory")
    t.locator("#listingHistory").wait_for(state="detached")
    t.select_option("#laterTiming", "soon")
    t.focus("#laterRows .scroll")
    t.evaluate("""()=>{Date.now=()=>Date.parse(d.audit.inventory.lastStart); updateTimes()}""")
    assert t.evaluate("document.activeElement.id==='laterTiming'")
    assert t.locator("#browseSoon").is_hidden()
    assert visible.count() == 0
    assert "window expired" in t.inner_text("#windowAge")
    assert "weekly starts" not in t.inner_text("#windowAge")
    assert t.evaluate("window.savedData===JSON.stringify(d)")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    t.evaluate("""() => {
      Date.now=window.savedNow; data.built=window.savedBuilt;
      d=data.leagues[league]=window.savedLeague; configure();
    }""")


def check_pending(t):
    """Unknown times are reviewable without creating a timed start."""
    t.evaluate("""() => {
      window.savedLeague=d;
      window.savedNow=Date.now;
      window.savedBuilt=data.built;
      data.built="2026-10-01T12:00:00+00:00";
      Date.now=()=>Date.parse(data.built);
      const at=h=>new Date(Date.now()+h*3600000).toISOString();
      const weeks=[0,3].map((week,i)=>({week,updated:at(i?-25:-24),lastStart:i?at(1):null,
        games:2,verified:0,unverified:0,missing:2,overdue:0,undated:i?1:2}));
      d={...d,weeklyV1:[
        ["104",3,"X","Y",at(1).replace("Z","000+00:00"),null],
        ["103",3,"A","B",null,null],
        ["101",0,"A","B",null,null],
        ["102",0,"<img src=x>",null,null,null]],
        notebookChecks:{
          "101":{pair:["Alpha","Beta"]}, "102":{pair:null,reason:"Missing weekly team key"},
          "103":{pair:["Alpha","Beta"]}},
        audit:{...d.audit,undated:3,inventory:{weeks,unlisted:[],gaps:[],nextStart:at(1),lastStart:at(1)}}};
      window.savedData=JSON.stringify(d);
      render();
    }""")
    t.click("#weekInventory summary")
    assert t.locator("[data-pending-week]").count() == 2
    t.click("#pendingStarts summary")
    t.wait_for_selector("#pendingRows tbody tr")
    assert t.locator("#pendingRows tbody tr").count() == 3
    t.click("#pendingStarts summary")
    t.get_by_role("button", name="Time unknown · 2 · Review week 0").focus()
    t.keyboard.press("Enter")
    assert t.evaluate("document.activeElement.id==='pendingWeek'")
    assert t.input_value("#pendingWeek") == "0"
    rows = t.locator("#pendingRows tbody tr")
    assert rows.count() == 2 and t.inner_text("#pendingCount") == "2 of 3 games"
    assert "Missing weekly team key" in t.inner_text("#pendingRows")
    assert not t.locator("#pendingRows img").count()
    t.fill("#pendingQuery", "  alPhA  ")
    assert rows.count() == 1 and "101" in rows.first.inner_text()
    assert "Within 24 hours" in rows.first.inner_text()
    assert "1 from files over 24 hours old" in t.inner_text("#pendingOld")
    t.select_option("#pendingFreshness", "recent")
    t.focus("#pendingRows .scroll")
    t.evaluate("() => { Date.now=()=>Date.parse(data.built)+1; updateTimes(); }")
    assert t.evaluate("document.activeElement.id==='pendingFreshness'")
    assert t.is_visible("#pendingEmpty") and not rows.first.is_visible()
    assert t.inner_text("#pendingCount") == "0 of 3 games"
    t.select_option("#pendingFreshness", "old")
    assert "Over 24 hours" in rows.first.inner_text()
    assert "3 from files over 24 hours old" in t.inner_text("#pendingOld")
    t.select_option("#pendingWeek", "")
    assert rows.count() == 2
    t.fill("#pendingQuery", "102")
    assert rows.count() == 1
    t.fill("#pendingQuery", "104")
    assert rows.count() == 0 and t.inner_text("#pendingCount") == "0 of 3 games"
    t.select_option("#pendingFreshness", "recent")
    t.click('[data-pending-week="3"]')
    assert t.input_value("#pendingQuery") == t.input_value("#pendingFreshness") == ""
    assert rows.count() == 1 and "103" in rows.first.inner_text()
    t.focus("#clearPending")
    t.keyboard.press("Enter")
    assert t.evaluate("document.activeElement.id==='pendingQuery'")
    assert t.input_value("#pendingWeek") == ""
    assert rows.count() == 3
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("window.savedData===JSON.stringify(d)")
    t.evaluate("""() => {
      Date.now=window.savedNow; data.built=window.savedBuilt;
      d=window.savedLeague; render();
    }""")


def check_start_filters(t):
    """Only exact weekly identities may supply names for a withheld start."""
    t.evaluate("""() => {
      window.beforeAudit=d;
      const times=["2026-12-15T04:59:00+00:00","2026-12-15T05:00:00+00:00"];
      const statuses=["Shown","Absent","Withheld","Board only"];
      const starts=statuses.map((status,i)=>({
        id:["K1","K2","K3","K4"][i], time:times[i%2], status,
        away:["A","X","A","Beta"][i], home:["B","Y","Z","Gamma"][i],
        codes:i===3?["BET","GAM"]:undefined,
        weeklyAt:i===3?null:data.built, hidden:i===2,
        reason:["Teams and kickoff agree","Schedule only","Teams or order differ","No weekly listing"][i]
      }));
      d=data.leagues[league]={...d,games:[],weeklyListings:[],weeklyV1:[],
        audit:{...d.audit,starts,expected:3,onlyBoard:1,matched:1,absent:1,withheld:1,hidden:1},
        notebookChecks:{
          K1:{time:times[0],pair:["Alpha","Beta"]},
          K2:{time:times[0],pair:["Wrong","Team"]},
          K3:{time:times[0],pair:["Alpha","<img src=x>"]},
          K4:{time:times[1],pair:["Wrong","Team"]}}};
      window.beforeSearch=JSON.stringify([d,notes,query]);
      page="Board";configure();
    }""")
    t.fill("#search", "aLpHa")
    t.locator("#browseStarts").press("Enter")
    assert t.evaluate("document.activeElement.id==='startQuery'")
    assert t.input_value("#startQuery") == "aLpHa"
    rows = t.locator("#scheduleStarts tbody tr:visible")
    assert rows.count() == 2
    assert "K1" in rows.first.inner_text() and "K3" in rows.last.inner_text()
    assert rows.first.locator("td").first.evaluate(
        "cell=>cell.getBoundingClientRect().right<=innerWidth"
    )
    assert not t.locator("#scheduleStarts img").count()
    assert "1 of 3 weekly games" in t.inner_text("#status")
    t.check("#onlyMissing")
    assert rows.count() == 1 and "Withheld" in rows.inner_text()
    t.select_option("#startStatus", "Shown")
    assert rows.count() == 0 and "0 of 4" in t.inner_text("#startCount")
    t.uncheck("#onlyMissing")
    assert rows.count() == 1 and "K1" in rows.inner_text()
    t.locator("#clearStarts").press("Enter")
    assert rows.count() == 4 and t.evaluate("document.activeElement.id==='startQuery'")
    t.fill("#startQuery", "wrong")
    assert rows.count() == 0
    t.fill("#startQuery", " gAm ")
    assert rows.count() == 1 and "No weekly listing" in rows.inner_text()
    t.fill("#startQuery", "k2")
    assert rows.count() == 1 and "Schedule only" in rows.inner_text()
    t.fill("#startQuery", "")
    t.select_option("#startDate", "2026-12-14")
    assert rows.count() == 2
    t.select_option("#startDate", "2026-12-15")
    t.select_option("#startStatus", "Board only")
    assert rows.count() == 1 and "K4" in rows.inner_text()
    assert t.inner_text("#startCount").startswith("1 of 4")
    t.evaluate('showStarts("", "2026-12-25")')
    assert t.input_value("#startDate") == "2026-12-25"
    assert rows.count() == 0
    t.click("#clearStarts")
    assert rows.count() == 4
    assert t.evaluate("window.beforeSearch===JSON.stringify([d,notes,query])")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    t.evaluate("() => { d=data.leagues[league]=window.beforeAudit; configure(); }")


def check_freshness(t):
    """Simulate independent board and weekly clocks without altering saved data."""
    t.evaluate("""() => {
      window.originalClock = Date.now;
      window.originalLeague = d;
      window.originalBuild = data.built;
      data.built = "2026-10-01T12:00:00.000002+00:00";
      const base = Date.parse(data.built);
      Date.now = () => base;
      const hour = 3600000;
      const at = hours => new Date(base + hours * hour).toISOString().replace("Z", "002+00:00");
      const updates = [at(-1), at(-24), "2026-09-30T12:00:00.000001+00:00", null];
      const starts = ["Shown", "Absent", "Withheld", "Board only"].map((status,i) => ({
        away: "<img src=x>", home: "H", time: at(i + 1), status,
        weeklyAt: updates[i],
        hidden: i === 2,
        reason: ["Teams and kickoff agree","Schedule only","Kickoffs differ","No weekly listing"][i]
      }));
      const inventory = {unlisted:["01","19"],gaps:[2],nextStart:at(1),lastStart:at(2),
        weeks:[{week:1,updated:at(-24),lastStart:at(2),games:2,verified:0,
        unverified:0,missing:2,overdue:0,undated:0}]};
      d = {...d, weeklyV1:[], generated: at(-24), audit: {...d.audit, inventory, starts, undated:0, expected: 3,
        matched: 1, absent: 1, withheld: 1, onlyBoard: 1, hidden: 1}};
      render();
    }""")
    assert "Check weekly file gaps" in t.inner_text("#status")
    assert "01.json, 19.json" in t.inner_text("#view")
    assert "Week numbers with no index entry or file · 2" in t.inner_text("#view")
    t.click("#weekInventory summary")
    assert t.inner_text("[data-file-age]") == "Within 24 hours"
    assert not t.locator("[data-review-week]").count()
    t.click("#scheduleStarts summary")
    assert not t.locator("#scheduleStarts img").count()
    assert "1 of 3" in t.inner_text("#weeklyAge")
    assert "Schedule only" in t.inner_text("#scheduleStarts")
    t.check("#onlyMissing")
    visible = t.locator("#scheduleStarts tbody tr:visible")
    assert visible.count() == 1
    assert "Kickoffs differ" in visible.inner_text()
    assert "Over 24 hours" in visible.inner_text()
    t.uncheck("#onlyMissing")
    assert visible.count() == 4
    assert t.inner_text("#scheduleAge") == ""
    assert t.locator("[data-weekly-age]").all_text_contents() == [
        "Within 24 hours",
        "Within 24 hours",
        "Over 24 hours",
        "No weekly listing",
    ]
    t.evaluate("""() => {
      Date.now = () => Date.parse(data.built) + 1;
      document.dispatchEvent(new Event("visibilitychange"));
    }""")
    assert "2 of 3" in t.inner_text("#weeklyAge")
    assert t.inner_text("[data-file-age]") == "Over 24 hours"
    assert t.evaluate("document.getElementById('weekInventory').open")
    assert "Board over 24 hours old" in t.inner_text("#scheduleAge")
    assert t.inner_text('[data-weekly-age="1"]') == "Over 24 hours"
    assert "Weekly file over 24 hours old" in t.evaluate(
        "scheduleLabel({...d.audit.starts[2], matched:true})"
    )
    assert "Board only" in t.evaluate(
        "scheduleLabel({...d.audit.starts[3], matched:false})"
    )
    t.evaluate("""() => {
      Date.now = () => Date.parse(data.built) + 3600000;
      updateTimes();
    }""")
    assert "Start passed" not in t.inner_text('[data-start-index="0"]')
    t.evaluate("""() => {
      Date.now = () => Date.parse(data.built) + 3600001;
      updateTimes();
    }""")
    assert "Start passed" in t.inner_text('[data-start-index="0"]')
    assert t.locator("#scheduleStarts tbody tr").count() == 4
    assert t.evaluate("document.documentElement.scrollWidth <= innerWidth")
    t.evaluate(
        "() => { Date.now = window.originalClock; data.built = window.originalBuild; d = window.originalLeague; render(); }"
    )


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.getenv("CHROME"), args=["--disable-gpu"])
    for width in [360, 768, 1280]:
        t = b.new_page(viewport=dict(width=width, height=840))
        t.set_default_timeout(3500)
        errors = []
        t.on("pageerror", lambda e: errors.append(str(e)))
        t.on(
            "request",
            lambda r: errors.append(r.url) if r.url.startswith("http") else None,
        )
        t.goto(Path(sys.argv[1]).resolve().as_uri())

        def fits():
            assert t.evaluate("document.documentElement.scrollWidth<=innerWidth"), (
                width,
                t.inner_text("h1"),
            )

        fits()
        assert t.evaluate("typeof performance.now === 'function'")
        for lg in t.evaluate("Object.keys(data.leagues)"):
            t.click(f"[data-league={lg}]")
            t.click("[data-page=Board]")
            fits()
            if t.locator("[data-game]").count():
                t.locator("[data-game]").last.click()
                t.get_by_text("League percentiles", exact=True).click()
                assert t.locator("progress").count() == 2
                t.get_by_text("Game context", exact=True).click()
                fits()
                # Cross kickoff while editing. A label update must not discard notes.
                t.click("#entry summary")
                t.fill("#note", "Unfinished research")
                t.evaluate("""()=>{
                  window.savedNow=Date.now;
                  Date.now=()=>Date.parse(d.games.find(g=>g.id===selected).time);
                  updateTimes();
                }""")
                assert "Start time passed" in t.inner_text("#match [data-timing]")
                assert t.input_value("#note") == "Unfinished research"
                t.evaluate("()=>{Date.now=window.savedNow;updateTimes()}")

                t.fill("#chance", "110")
                t.click("#write")
                assert not t.evaluate(
                    "document.querySelector('#chance').checkValidity()"
                )
                t.fill("#chance", "54.5")
                t.fill("#note", "<img src=x onerror=alert(1)>")
                t.click("#write")
                t.click("[data-page=Saved]")
                assert t.input_value("#chance") == "54.5"
                assert not t.locator("img").count()
                fits()
            t.click("[data-page=Teams]")
            t.select_option("#sort", "8")
            fits()
            t.locator("button[data-team]").first.click()
            t.select_option("#limit", "10")
            t.click("#bookmark")
            t.select_option("#limit", "5")
            t.click("#recall")
            assert t.input_value("#limit") == "10"
            fits()
            t.click("[data-page=Performance]")
            fits()
            if lg in ["nfl", "cfb"]:
                t.get_by_text("Calibration and definitions", exact=True).click()
                assert t.locator("table").count() >= 4
                if t.locator("#forwardAudit").count():
                    t.click("#forwardAudit > summary")
                    count = t.evaluate("d.forward.size")
                    assert t.locator("#auditRows tbody tr").count() == count
                    # Ungraded includes more than just games awaiting kickoff.
                    statuses = Counter(t.locator("#auditRows tbody td:first-of-type").evaluate_all(
                        "cells=>cells.map(cell=>cell.firstChild.textContent)"
                    ))
                    assert statuses["Graded"] == t.evaluate("d.forward.graded")
                    assert {k: v for k, v in statuses.items() if k != "Graded"} == t.evaluate(
                        "d.forward.counts"
                    )
                    assert t.locator("#auditTiming").count() == int(statuses["Unverified"] > 0)
                    if width == 360:
                        print(lg, "frozen dispositions", dict(statuses))
                    t.fill("#auditQuery", "impossible search term")
                    assert t.locator("#auditRows tbody tr").count() == 0
                    t.fill("#auditQuery", "")
                    t.select_option("#auditFilter", index=1)
                    assert t.locator("#auditRows tbody tr").count() > 0
                    t.select_option("#auditReason", index=1)
                    expected = t.evaluate("""d.forward.audit.filter(r =>
                        r.status === d.forward.audit[0].status &&
                        r.reason === d.forward.audit[0].reason).length""")
                    assert t.locator("#auditRows tbody tr").count() == expected
                    t.fill("#auditQuery", "impossible search term")
                    assert t.inner_text("#auditCount") == f"0 of {count} games"
                    t.fill("#auditQuery", "")
                    t.select_option("#auditFilter", "")
                    t.select_option("#auditReason", "")
                    assert t.locator("#auditRows tbody tr").count() == count
                    warnings = t.locator("#auditRows .warning").filter(has_text="Score missing")
                    assert warnings.count() == t.evaluate(
                        "d.forward.audit.filter(r => r.overdue).length"
                    )
                    assert t.locator("#auditRows tbody tr").first.locator(
                        "td"
                    ).last.inner_text().splitlines()[0] == t.evaluate(
                        "d.forward.audit[0].weeklyAt ? stamp(d.forward.audit[0].weeklyAt) : 'No listing'"
                    )
                fits()
                check_early_evidence(t)
                if lg == "nfl":
                    check_point_coverage(t)
                    check_verified_outcomes(t)
                    check_grade_evidence(t)
                    check_pending_files(t)
                    check_unverified_files(t)
                    check_result_sources(t)
                    check_delayed_scores(t)
                    check_schedule_review(t)
                    check_gap_review(t)
            t.click("nav [data-page=Health]")
            if lg in ["nfl", "cfb"]:
                check_duplicate_schedules(t)
                check_duplicate_links(t)
                check_missing_archive_finals(t)
                check_archive_weeks(t)
                check_archive_differences(t)
                check_gap_timing(t)
                assert "Seven-day coverage" in t.inner_text("#view")
                assert "six hours" in t.inner_text("#view")
                assert t.evaluate("""() => {
                    const a = d.audit, weeks = a.inventory.weeks;
                    const sum = key => weeks.reduce((n,r)=>n+r[key],0);
                    return sum("games") === a.weeklyCount && sum("verified") === a.verified &&
                      sum("overdue") === a.overdue && sum("undated") === a.undated &&
                      sum("verified") + sum("unverified") === d.evaluation.finals &&
                      weeks.every(r=>r.games===r.verified+r.unverified+r.missing &&
                        r.unverified+r.overdue===a.gaps.filter(g=>g.week===r.week).length);
                }""")
                assert t.locator("#weekInventory tbody tr").count() == t.evaluate(
                    "d.audit.inventory.weeks.length"
                )
                if not t.evaluate("d.audit.inventory.nextStart"):
                    assert "No later timed start listed" in t.inner_text("#weekRange")
                assert t.locator("#scheduleStarts tbody tr").count() == t.evaluate(
                    "d.audit.expected + d.audit.onlyBoard"
                )
                if not t.evaluate("d.audit.expected"):
                    assert t.inner_text("#weeklyAge") == ""
                    assert "Weekly coverage cannot be established" in t.inner_text(
                        "#view"
                    )
                if lg == "nfl":
                    check_start_filters(t)
                    check_freshness(t)
                    check_pending(t)
                    check_later(t)
                total = t.evaluate(
                    "d.evaluation.finals - d.audit.verified + d.audit.overdue"
                )
                assert t.locator("#resultGaps").count() == int(total > 0)
                if total:
                    t.click("#resultGaps summary")
                    t.wait_for_selector("#gapRows tbody tr")
                    rows = t.locator("#gapRows tbody tr")

                    def check_matches(count):
                        assert t.inner_text("#gapCount") == f"{count} of {total} games"
                        assert rows.count() == min(count, 50)
                        if count > 50:
                            t.select_option("#gapPage", "all")
                            assert rows.count() == count
                            t.select_option("#gapPage", "0")
                        else:
                            assert t.locator("#gapPage").is_hidden()

                    check_matches(total)
                    last = t.evaluate("d.audit.gaps.at(-1).id")
                    t.fill("#gapTeam", f"Event {last}")
                    check_matches(1)
                    assert f"Event {last}" in rows.first.inner_text()
                    t.fill("#gapTeam", "")
                    t.select_option("#gapReason", index=1)
                    expected = t.evaluate(
                        "d.audit.gaps.filter(r => r.reason === d.audit.gaps[0].reason).length"
                    )
                    check_matches(expected)
                    t.select_option("#gapArchive", index=1)
                    check_matches(t.evaluate("""d.audit.gaps.filter(r =>
                        r.reason === d.audit.gaps[0].reason &&
                        r.archive === d.audit.gaps[0].archive).length"""))
                    t.select_option("#gapArchive", "")
                    t.fill("#gapTeam", "impossible team code")
                    assert rows.count() == 0
                    assert t.inner_text("#gapCount") == f"0 of {total} games"
                    t.fill("#gapTeam", "")
                    check_matches(expected)
                    t.fill("#gapTeam", "no match")
                    t.click("#resultGaps summary")
                    t.click("#weekInventory summary")
                    button = t.locator("[data-review-week]").last
                    week = button.get_attribute("data-review-week")
                    button.press("Enter")
                    assert t.evaluate("document.activeElement.id === 'gapWeek'")
                    assert t.input_value("#gapWeek") == week
                    check_matches(t.evaluate(
                        "w=>d.audit.gaps.filter(r=>String(r.week)===w).length", week
                    ))
                    assert set(rows.locator("th").all_inner_texts()) == {week}
                    t.select_option("#gapReason", index=1)
                    check_matches(t.evaluate(
                        """w=>d.audit.gaps.filter(r=>
                        String(r.week)===w && r.reason===d.audit.gaps[0].reason).length""",
                        week,
                    ))
                    t.select_option("#gapReason", "")
                    t.select_option("#gapWeek", "")
                    check_matches(total)
            fits()
        t.click("#pause")
        assert t.locator("dialog").is_visible()
        t.click("#resume")
        t.add_init_script(
            "Object.defineProperty(window,'localStorage',{get(){throw Error()}})"
        )
        t.reload()
        assert "Session only" in t.inner_text("#status")
        assert not errors, errors
        print(width, "passed")
        t.close()
    b.close()
