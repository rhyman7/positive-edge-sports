"""Exercise football context, schedules and notes in a synthetic review."""

from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import sys
import tempfile

from playwright.sync_api import expect, sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build import season_page

BASE = datetime(2026, 10, 1, 12, tzinfo=timezone.utc)
HOUR = 3600000


def review():
    def game(key, hours, wind):
        return dict(
            id=key,
            away="Visitors",
            home="Hosts",
            matched=True,
            weeklyAt=BASE.isoformat(),
            wind=wind,
            time=(BASE + timedelta(hours=hours)).isoformat(),
        )

    info = dict(
        games=[game("FIRST", 30, 0), game("SOON", 1, 12), game("LATER", 168, None)],
        teams={"Visitors": [0] * 12, "Hosts": [0] * 12},
        history={"Visitors": [], "Hosts": []},
        generated=BASE.isoformat(),
        reportTime=BASE.isoformat(),
        ratedAt=BASE.isoformat(),
        season=2026,
        plays=1,
        week=1,
        evaluation={},
        injuries={"Visitors": [0, 1, 2]},
    )
    return season_page(
        {"nfl": info, "cfb": {**info, "reportTime": None, "injuries": {}}},
        BASE.isoformat(),
    )


def open_review(browser, url, width, errors):
    page = browser.new_page(viewport=dict(width=width, height=840))
    page.set_default_timeout(3500)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on(
        "request", lambda r: errors.append(r.url) if r.url.startswith("http") else None
    )
    page.clock.install(time=BASE - timedelta(minutes=1))
    page.clock.pause_at(BASE)
    page.goto(url)
    return page


def probability_coverage(browser, url, width):
    """Count weekly finals once even with repeated or absent archive entries."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.evaluate("""() => {
      const time = "2026-10-01T04:00:00+00:00";
      const gap = (id,reason,archive,final=true) => ({
        id,reason,archive,final,week:0,away:"V",home:"H",time,updated:data.built
      });
      d.audit={verified:4,overdue:1,starts:[],expected:0,matched:0,hidden:0,onlyBoard:0,
        absent:0,withheld:0,undated:0,end:"2026-10-08T12:00:00+00:00",gaps:[
          gap("1","Archive entry missing","No entry"),
          gap("2","Ambiguous event identity","Ambiguous event identity"),
          gap("3","Weekly file predates kickoff","No entry",false)
        ]};
      d.evaluation={n:1,finals:6,archived:5,nPoint:0,evaluations:[],point:[],revisions:[0],
        omitted:{"Ambiguous event identity":2},logChecks:{},
        probabilityExclusions:{"Tie":1,"No eligible live entry":2}};
      window.beforeProbability=JSON.stringify([d,notes,localStorage]);
      configure();
    }""")
    page.click("nav [data-page=Performance]")
    summary = page.locator("#probabilityCoverage summary")
    assert "1 of 6 weekly finals" in summary.inner_text()
    summary.press("Enter")
    rows = page.locator("#probabilityCoverage tbody tr")
    assert rows.count() == 5
    assert sum(int(v) for v in rows.locator("td:last-child").all_text_contents()) == 6
    assert "Weekly file predates kickoff" not in page.inner_text("#probabilityCoverage")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    for reason in ["Archive entry missing", "Ambiguous event identity"]:
        button = page.locator(f'[data-final-reason="{reason}"]')
        button.press("Enter")
        expect(page.locator("#gapReason")).to_be_focused()
        assert page.input_value("#gapReason") == reason
        assert page.input_value("#gapTiming") == "Unverified final"
        assert "1 of 3" in page.inner_text("#gapCount")
        assert reason in page.inner_text("#gapRows")
        page.locator("#returnProbability").press("Enter")
        expect(button).to_be_focused()
    assert page.evaluate("beforeProbability===JSON.stringify([d,notes,localStorage])")
    page.evaluate("d.evaluation.n=0; render()")
    assert not summary.count() and "Probability coverage unavailable" in page.inner_text("#view")
    page.evaluate("""() => {
      d.evaluation.probabilityExclusions={Tie:4};
      d.audit.gaps[1].id="1";
      render();
    }""")
    assert not summary.count()
    page.evaluate("""() => {
      d.audit.gaps=[];
      d.evaluation.finals=4;
      render();
    }""")
    assert "0 of 4 weekly finals" in summary.inner_text()
    assert not page.locator("[data-final-reason]").count()
    page.evaluate("delete d.evaluation.probabilityExclusions; render()")
    assert not summary.count() and "Probability coverage unavailable" not in page.inner_text("#view")
    page.close()
    assert not errors, errors


def locate_board_event(browser, url, width):
    """Find an exact football ID even when there is no card to open."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.click("[data-league=cfb]")
    page.evaluate("""() => {
      const updated=data.built, end="2026-10-08T12:00:00+00:00";
      const past="2026-10-01T06:00:00+00:00", first="2026-10-01T06:00:00.000001+00:00";
      const beyond="2026-10-08T12:00:00.000001+00:00";
      const card=(id,time)=>({...d.games[0],id,time,codes:["V","H"],weeklyAt:updated});
      d.games=[card("10",end),card("100","2026-10-03T12:00:00+00:00")];
      d.weeklyListings=[];
      const rows=[["1",end],["10",end],["100",d.games[1].time],["11",beyond],
        ["110",beyond],["2",null],["20",null],["3",past],["30",past,"unverified"],
        ["4",first],["5",past,[7,7]]];
      d.weeklyV1=rows.map(([id,t,r])=>[id,0,"V","H",t,r??null]);
      d.notebookChecks=Object.fromEntries(rows.map(([id,time])=>[id,
        {time,updated,overdue:id==="3",archive:"No score",pair:["Visitors","Hosts"]}]));
      d.evaluation.finals=2;
      const gaps=["3","30"].map(id=>({id,week:0,away:"V",home:"H",time:past,updated,
        final:id==="30",archive:"No score",reason:id==="3"?"Post-kickoff file missing score":"Archive score missing"}));
      const starts=rows.slice(0,3).map(([id,time])=>({id,time,weeklyAt:updated,away:"V",home:"H",
        status:id==="1"?"Withheld":"Shown",hidden:id==="1",
        reason:id==="1"?"Kickoffs differ":"Teams and kickoff agree"}));
      const weeks=[{week:0,updated,games:11,missing:9,overdue:1,verified:1,unverified:1,undated:2}];
      d.audit={starts,end,gaps,weeklyCount:11,verified:1,expected:3,matched:2,absent:0,
        withheld:1,hidden:1,onlyBoard:0,overdue:1,undated:2,inventory:{weeks,gaps:[],unlisted:[]}};
      d.conflicts=4;
      d.audit.excludedBoard=[
        {id:"1",time:beyond,away:"V",home:"H",reason:"Kickoffs differ"},
        {id:"11",time:end,away:"PAN",home:"H",reason:"Kickoffs differ"},
        {id:"2",time:end,away:"V",home:"H",reason:"Opponent pending"},
        {id:"111",time:end,away:"<img src=x>",home:null,reason:"No team mapping"}
      ];
      window.priorBoard=JSON.stringify([d,notes,localStorage]);
      configure();
    }""")
    search = page.locator("#search")
    cards = page.locator(".list button")
    search.fill("10")
    assert cards.count() == 2
    search.fill("  eVeNt   10 ")
    assert cards.count() == 1 and cards.get_attribute("data-game") == "10"
    page.select_option("#date", "2026-10-03")
    page.select_option("#scheduleSource", "weekly")
    page.locator("#clearEventFilters").press("Enter")
    expect(search).to_be_focused()
    assert cards.count() == 1 and page.input_value("#scheduleSource") == ""
    page.select_option("#scheduleSource", "matched")
    page.select_option("#date", "2026-10-03")
    page.locator("#clearEventDate").press("Enter")
    assert page.input_value("#scheduleSource") == "matched"
    expect(search).to_be_focused()
    assert cards.count() == 1 and search.input_value() == "  eVeNt   10 "
    link = page.locator("#locateEvent")
    for key, target, matches in [
        ("1", "startQuery", "#scheduleStarts tbody tr:visible"),
        ("11", "laterQuery", "#laterRows tbody tr:visible"),
        ("2", "pendingQuery", "#pendingRows tbody tr:visible"),
        ("3", "gapTeam", "#gapRows tbody tr:visible"),
        ("30", "gapTeam", "#gapRows tbody tr:visible"),
        ("4", "earlyScoreQuery", "#earlyScoreChecks li:visible"),
    ]:
        search.fill("Event " + key)
        assert not cards.count() and link.count() == 1, key
        link.press("Enter")
        expect(page.locator("#" + target)).to_be_focused()
        assert page.input_value("#" + target) == "Event " + key
        assert page.locator(matches).count() == 1, key
        if key == "1":
            assert not page.locator("[data-open-start]:visible").count()
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        page.click("nav [data-page=Board]")
    search.fill("Event 4")
    page.clock.fast_forward(1)
    link.press("Enter")
    expect(page.locator("#scoreQuery")).to_be_focused()
    assert page.locator("#scoreChecks li:visible").count() == 1
    page.click("nav [data-page=Board]")
    for key, text in [("5", "Verified weekly final"), ("99", "outside this weekly schedule")]:
        search.fill("Event " + key)
        assert text in page.inner_text("#view") and not link.count()
    search.fill("Event 111")
    excluded = page.locator("#openExcluded")
    assert "No team mapping" in page.inner_text("#view") and not link.count()
    excluded.press("Enter")
    query = page.locator("#excludedQuery")
    expect(query).to_be_focused()
    visible = page.locator("#excludedBoard tbody tr:visible")
    assert visible.count() == 1 and "No weekly listing" in visible.inner_text()
    assert "<img src=x>" in visible.inner_text() and not page.locator("img").count()
    query.fill("kickoffs differ")
    assert visible.count() == 2
    query.fill("pan")
    assert visible.count() == 1 and "Week 0" in visible.inner_text()
    assert "12:00:00.000001" in visible.inner_text()
    query.fill("Event 2")
    assert "Time pending" in visible.inner_text()
    query.fill("Event 99")
    assert "0 of 4" in page.inner_text("#excludedCount")
    page.locator("#clearExcluded").press("Enter")
    expect(query).to_be_focused()
    assert visible.count() == 4
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.click("nav [data-page=Board]")
    search.fill("Event 11")
    assert link.count() == 1
    excluded.press("Enter")
    assert visible.count() == 1 and query.input_value() == "Event 11"
    page.click("nav [data-page=Board]")
    search.fill("Event <img src=x>")
    assert not page.locator("img").count()
    assert page.evaluate("priorBoard===JSON.stringify([d,notes,localStorage])")
    # Include a board-only card outside the initial seven-day window.
    page.evaluate("""() => {
      d.notebookChecks["4"].reason="Post-kickoff file missing score";
      d.games.push({...d.games[0],id:"009",time:"2026-10-09T12:00:00+00:00",
        matched:false,weeklyAt:null});
      for (const gap of d.audit.gaps) {
        const check=d.notebookChecks[gap.id];
        check.reason=gap.reason;
        gap.pair=check.pair;
      }
    }""")
    page.click("nav [data-page=Teams]")
    search.fill("visit")
    page.select_option("#sort", "8")
    schedule = page.get_by_role("button", name="Schedule and result checks for Visitors")
    schedule.press("Enter")
    panel = page.get_by_role("dialog", name="Visitors · Weekly schedule")
    assert "Scheduled · 5" in panel.inner_text()
    assert "Kickoff pending · 2" in panel.inner_text()
    assert "Unresolved results · 3" in panel.inner_text()
    assert "Board only · 1" in panel.inner_text()
    assert "Beyond seven days · Withheld" in panel.inner_text()
    assert "Beyond seven days · No upcoming entry" in panel.inner_text()
    assert panel.locator("[data-team-match]").count() == 3
    assert not panel.locator('[data-team-match="009"]').locator("xpath=ancestor::li").locator("[data-file-age]").count()
    assert panel.evaluate("el=>el.scrollWidth<=el.clientWidth")
    # The device is 1 ms past build, just beyond the early game's six-hour mark.
    early = panel.locator('[data-team-result="4"]')
    assert "Score check due" in early.locator("xpath=ancestor::li").inner_text()
    early.press("Enter")
    evidence = page.get_by_role("dialog", name="Weekly evidence")
    assert "At build · First six hours" in evidence.inner_text()
    assert "Score check due" in evidence.inner_text()
    assert evidence.evaluate("el=>el.scrollWidth<=el.clientWidth")
    page.keyboard.press("Escape")
    expect(early).to_be_focused()
    result = panel.locator('[data-team-result="3"]')
    result.press("Enter")
    assert "Overdue score" in page.get_by_role("dialog", name="Weekly evidence").inner_text()
    page.keyboard.press("Escape")
    expect(result).to_be_focused()
    page.keyboard.press("Escape")
    expect(schedule).to_be_focused()
    assert page.input_value("#sort") == "8" and search.input_value() == "visit"
    schedule.press("Enter")
    panel.locator('[data-team-match="100"]').press("Enter")
    expect(page.locator("#match")).to_be_focused()
    assert page.evaluate("selected==='100'")
    page.evaluate("d.weeklyV1.push(d.weeklyV1[0])")
    search.fill("Event 1")
    assert "Weekly status unavailable" in page.inner_text("#view") and not link.count()
    excluded.press("Enter")
    assert "Weekly status unavailable" in visible.inner_text()
    assert "No weekly listing" not in visible.inner_text()
    page.evaluate("delete d.audit.excludedBoard")
    page.click("nav [data-page=Board]")
    search.fill("Event 111")
    assert not excluded.count()
    page.close()
    assert not errors, errors


def coverage_navigation(browser, url, width):
    errors = []
    page = open_review(browser, url, width, errors)
    page.evaluate("""() => {
      const time = d.games[0].time;
      const codes = ["V","H"];
      const game = {...d.games[0],codes};
      const boundary="2026-09-30T12:00:00+00:00";
      const later="2026-09-30T12:00:30+00:00";
      d.games=[{...game,weeklyAt:boundary}, {...game,id:"SECOND",weeklyAt:later},
        {...game,id:"ONLY", matched:false,weeklyAt:null}];
      d.weeklyListings=[{...game,id:"SCHEDULE",scheduleOnly:true,matched:undefined}];
      const row={time,away:"V",home:"H",weeklyAt:data.built,status:"Shown",hidden:false,
        reason:"Teams and kickoff agree"};
      const starts=[
        {...row,id:"FIRST",weeklyAt:boundary}, {...row,id:"SECOND",weeklyAt:later},
        {...row,id:"SCHEDULE",status:"Absent",reason:"Schedule only"},
        {...row,id:"ONLY",status:"Board only",weeklyAt:null,away:"Visitors",home:"Hosts",codes,reason:"No weekly listing"},
        {...row,id:"BLOCKED",hidden:true,status:"Withheld",reason:"Opponent pending",
          weeklyAt:"2026-09-30T11:59:59.999999+00:00"}
      ];
      d.notebookChecks=Object.fromEntries(starts.slice(0,3).map(r=>[r.id,{time,pair:["Visitors","Hosts"]}]));
      d.audit={starts,expected:4,matched:2,absent:1,withheld:1,onlyBoard:1,hidden:1,
               overdue:0,end:"2026-10-08T12:00:00+00:00",undated:0,gaps:[]};
      d.evaluation.finals=0;
      d.outcomes={};
      window.beforeCoverage=JSON.stringify([d,notes,query]);
      configure();
    }""")
    source = page.get_by_role("combobox", name="Schedule source")
    assert source.count() == 1
    assert source.locator("option").all_text_contents() == [
        "All sources (4)", "Board and weekly (2)", "Schedule only (1)", "Board only (1)"
    ]
    kickoff_age = page.get_by_role("combobox", name="Schedule age at kickoff")
    assert kickoff_age.locator("option").all_text_contents() == [
        "All ages at kickoff (4)", "Any over 24h (4)", "Board over 24h (3)",
        "Weekly file over 24h (3)", "All within 24h (0)",
    ]
    kickoff_age.select_option("weekly")
    source.select_option("board")
    page.locator("#clearKickoffAge").press("Enter")
    expect(kickoff_age).to_be_focused()
    assert source.input_value() == "board"
    assert page.locator(".list button").count() == 1
    source.select_option("")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    source.focus()
    source.press("ArrowDown")
    expect(source).to_be_focused()
    assert page.locator(".list button").count() == 2
    source.press("ArrowDown")
    assert page.locator(".list button").count() == 1
    assert not page.locator("#chance, #save").count()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.locator("#weeklyCoverage").press("Enter")
    expect(page.locator("#startQuery")).to_be_focused()
    assert page.input_value("#startQuery") == "Event SCHEDULE"
    assert page.locator("#scheduleStarts tbody tr:visible").count() == 1
    page.locator('[data-open-start="2"]').press("Enter")
    assert page.evaluate("selected") == "SCHEDULE"
    assert source.input_value() == ""
    source.select_option("board")
    assert page.locator(".list button").count() == 1
    assert "Board only" in page.inner_text("#match")
    page.select_option("#date", "2026-10-02")
    page.fill("#search", "Event SCHEDULE")
    assert "hidden by schedule source" in page.inner_text("#view")
    page.locator("#clearSource").press("Enter")
    expect(source).to_be_focused()
    assert page.input_value("#date") == "2026-10-02"
    assert page.input_value("#search") == "Event SCHEDULE"
    assert page.locator("[data-weekly-game]").count() == 1
    page.click("nav [data-page=Board]")
    page.click("#browseStarts")
    assert page.locator("[data-open-start]").count() == 4
    age = page.get_by_role("combobox", name="Weekly file age")
    visible = page.locator("#scheduleStarts tbody tr:visible")
    assert age.locator("option").all_text_contents() == [
        "All ages (5)",
        "Within 24 hours (3)",
        "Over 24 hours (1)",
        "No weekly listing (1)",
    ]
    # Allow for the native arrow and padding even when filters wrap.
    assert age.evaluate("""s => {
      const width = s.clientWidth;
      s.style.width = "max-content";
      s.style.maxWidth = "none";
      const fits = width >= s.clientWidth;
      s.removeAttribute("style");
      return fits;
    }""")
    age.select_option("old")
    page.check("#onlyMissing")
    assert "BLOCKED" in visible.inner_text()
    assert not page.locator("[data-open-start]:visible").count()
    age.select_option("unlisted")
    assert "0 of 5" in page.inner_text("#startCount")
    page.uncheck("#onlyMissing")
    assert "ONLY" in visible.inner_text()
    age.select_option("recent")
    assert visible.count() == 3
    # The first file is exactly 24 hours old. It ages out while focused.
    page.locator('[data-open-start="0"]').focus()
    tick = 30_000
    page.clock.fast_forward(tick)
    expect(age).to_be_focused()
    assert visible.count() == 2
    assert "2 of 4 weekly starts" in page.inner_text("#weeklyAge")
    # The second file ages out while its matchup is open.
    page.locator('[data-open-start="1"]').press("Enter")
    page.clock.fast_forward(1)
    page.locator("#returnStarts").press("Enter")
    expect(age).to_be_focused()
    assert age.input_value() == "recent"
    assert "SCHEDULE" in visible.inner_text()
    assert page.inner_text("#startCount") == "1 of 5 starts shown"
    assert age.locator("option").all_text_contents() == [
        "All ages (5)",
        "Within 24 hours (1)",
        "Over 24 hours (3)",
        "No weekly listing (1)",
    ]
    page.fill("#startQuery", "viSItors")
    page.select_option("#startDate", index=1)
    for i, key, status, freshness in [
        (1, "SECOND", "Shown", "old"),
        (2, "SCHEDULE", "Absent", "recent"),
        (3, "ONLY", "Board only", "unlisted"),
    ]:
        page.select_option("#startStatus", status)
        age.select_option(freshness)
        link = page.locator(f'[data-open-start="{i}"]')
        link.press("Enter")
        assert page.evaluate("document.activeElement.id==='match'")
        assert page.evaluate("selected") == key
        assert page.locator("#chance").count() == int(key != "SCHEDULE")
        if key == "SCHEDULE":
            assert "Schedule only" in page.inner_text("#match")
        if key == "ONLY":
            assert "Board only" in page.inner_text("#match")
        page.locator("#returnStarts").press("Enter")
        assert link.evaluate("b=>b===document.activeElement")
        assert page.input_value("#startQuery") == "viSItors"
        assert page.input_value("#startDate") == "2026-10-02"
        assert page.input_value("#startStatus") == status
        assert age.input_value() == freshness
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert page.evaluate("window.beforeCoverage===JSON.stringify([d,notes,query])")
    # Leave the board-only row selected. Weekly files can age without changing it.
    page.evaluate("""() => {
      window.countChanges = 0;
      new MutationObserver(() => window.countChanges++)
        .observe(document.getElementById("startCount"), {childList:true, subtree:true, characterData:true});
    }""")
    # The last listed kickoff can pass before the coverage window ends.
    page.clock.fast_forward(168 * HOUR - (tick + 1) - 1)
    assert "Start passed" in page.inner_text("#scheduleStarts")
    assert not page.text_content("#windowAge")
    page.clock.fast_forward(1)
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    assert "window expired" in page.inner_text("#windowAge")
    assert page.input_value("#startQuery") == "viSItors"
    assert page.input_value("#startStatus") == "Board only"
    assert age.input_value() == "unlisted"
    assert page.evaluate("window.countChanges") == 0
    assert "4 of 4 weekly starts" in page.inner_text("#weeklyAge")
    assert page.input_value("#startDate") == "2026-10-02"
    assert page.inner_text("#startCount") == "1 of 5 starts shown"
    assert page.evaluate("window.beforeCoverage===JSON.stringify([d,notes,query])")
    page.click("#clearStarts")
    assert age.input_value() == "" and visible.count() == 5
    page.click('[data-open-start="1"]')
    page.click("#entry summary")
    page.fill("#note", "Second only")
    page.fill("#chance", "110")
    assert "window expired" in page.inner_text("#windowAge")
    source.select_option("weekly")
    assert source.input_value() == ""
    assert page.input_value("#chance") == "110"
    assert page.evaluate("dirty && selected==='SECOND'")
    page.click("#returnStarts")
    assert page.input_value("#note") == "Second only"
    page.fill("#chance", "40")
    page.click("#returnStarts")
    assert page.evaluate(
        "Object.keys(notes).length===1 && notes['nfl/2026/SECOND'].note==='Second only'"
    )
    page.evaluate("""() => {
      d.audit.starts[0].hidden=true;
      d.audit.starts[1].time=d.games[0].time.replace("18:00","17:00");
      d.weeklyListings[0].codes=["H","V"];
      d.games.push({...d.games[2]});
      render();
    }""")
    assert not page.locator("[data-open-start]").count()
    page.click("nav [data-page=Board]")
    source.select_option("weekly")
    assert not page.locator("#weeklyCoverage").count()
    page.click("nav [data-page=Saved]")
    assert source.is_hidden() and page.input_value("#scheduleSource") == ""
    page.close()
    assert not errors, errors


def schedule_context(browser, url, width):
    errors = []
    page = open_review(browser, url, width, errors)
    page.evaluate("""() => {
        const when = h => new Date(Date.parse(data.built)+h*3600000).toISOString().replace(".000Z","+00:00");
        const weeks = [0, 2].map(week=>({week,updated:when(week?-24:-25),missing:1}));
        const item = {before:[["EARLY","Rivals"]],after:[["LATE","Other"],["TIE","<img src=x>"]],
                      overlap:0,undated:1};
        const other = {before:[],after:[],overlap:1,undated:0};
        const evidence={time:when(-48),updated:weeks[0].updated,pair:["Visitors","Rivals"],
          archive:"Score recorded",reason:"Score conflict"};
        d.notebookChecks={EARLY:{...evidence,overdue:false}};
        d.audit = {starts:[],expected:0,onlyBoard:1,overdue:0,
                   gaps:[{...evidence,id:"EARLY",week:0,away:"V",home:"R",final:true}],
                   inventory:{weeks,gaps:[1],unlisted:[]}};
        d.weeklyV1 = [["TIE",2,"X","V",when(48),null],["EARLY",0,"V","R",when(-48),"unverified"],
                      ["LATE",2,"V","O",when(48),null],["FIRST",2,"V","H",d.games[0].time,null]];
        d.adjacent = {unmapped:2,byGame:{FIRST:{Visitors:item,Hosts:other}}};
        d.games[1].matched=false;
        window.originalSchedule=JSON.stringify(d);
        configure();
    }""")
    panel = page.locator("#adjacentStarts")
    panel.locator("summary").focus()
    page.keyboard.press("Enter")
    text = panel.inner_text()
    for label in [
        "Visitors",
        "Hosts",
        "Week 0",
        "Rivals",
        "Unverified final",
        "Other",
        "<img src=x>",
        "Multiple listings",
        "78 hr before this matchup",
        "18 hr after this matchup",
        "No earlier start listed",
        "No later start listed",
        "Same kickoff",
        "Kickoff pending",
        "Unmapped games",
        "Check weekly file gaps",
        "Within 24 hours",
        "Over 24 hours",
    ]:
        assert label in text, label
    assert not panel.locator("img").count()
    assert panel.locator("[data-file-age]").count() == 3
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.click("#entry summary")
    page.fill("#note", "draft")
    evidence = panel.get_by_role("button", name="Review result evidence for Visitors, event EARLY")
    evidence.press("Enter")
    dialog = page.get_by_role("dialog", name="Weekly evidence")
    assert "recorded scores disagree" in dialog.inner_text()
    assert "frozen sample" not in dialog.inner_text()
    page.keyboard.press("Escape")
    expect(evidence).to_be_focused()
    assert page.evaluate("dirty && !Object.keys(notes).length")
    page.clock.fast_forward(49 * HOUR)
    assert "Within 24 hours" not in panel.inner_text()
    assert panel.inner_text().count("Start passed") == 2
    assert page.input_value("#note") == "draft"
    assert page.evaluate("JSON.stringify(d)===window.originalSchedule")
    page.fill("#note", "")
    page.on("dialog", lambda dialog: dialog.accept())
    page.click("[data-game=SOON]")
    assert not panel.count()
    assert "No matching weekly start" in page.inner_text("#match")
    page.close()
    assert not errors, errors


def fractional_freshness(browser, url, width):
    errors = []
    page = open_review(browser, url, width, errors)
    page.click("#gameContext summary")
    page.evaluate("""() => {
      data.built = "2026-10-01T12:00:00.000002+00:00";
      d.generated = "2026-10-01T02:00:00.000001-04:00";
      d.reportTime = "2026-09-30T12:00:00.000002Z";
      d.games[0].weeklyAt = "2026-09-30T12:00:00.000001Z";
      updateTimes();
    }""")
    assert "over six hours" in page.inner_text("#windStatus")
    assert "Weekly file over" in page.inner_text("[data-game=FIRST]")
    assert page.locator("#injuryCounts table").count() == 1
    page.evaluate("""() => {
      d.generated = "2026-10-01T06:00:00.000002Z";
      d.reportTime = "2026-09-30T12:00:00.000001Z";
      updateTimes();
    }""")
    assert "0.0 mph" in page.inner_text("#windStatus")
    assert "over 24 hours" in page.inner_text("#injuryStatus")
    page.evaluate("""() => {
      d.generated = "2026-09-30T12:00:00.000001Z";
      d.reportTime = data.built;
      d.games[0].time = "2026-10-08T12:00:00.000001Z";
      updateTimes();
    }""")
    assert "Board over" in page.inner_text("#scheduleAge")
    assert page.locator("#injuryCounts table").count() == 1
    page.evaluate("""() => {
      d.games[0].time = "2026-10-08T08:00:00.000002-04:00";
      d.weeklyListings = [{...d.games[0], id:"EARLIER", time:"2026-10-08T12:00:00.000001Z"}];
      updateTimes();
    }""")
    assert "at least seven days" in page.inner_text("#injuryStatus")
    assert page.evaluate("matchupList().at(-1).id") == "FIRST"
    page.close()
    assert not errors, errors


def reminder_timing(browser, url, width):
    """Compare the weekly file with the listed kickoff at full precision."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.click("[data-league=cfb]")
    page.evaluate("""() => {
      const starts=["10:59:59.999999","11:00:00","11:00:00.000001"];
      d.weeklyV1=starts.map((time,i)=>[String(i+1),0,"V","H",
        "2026-10-01T"+time+"+00:00",null]);
      d.evaluation.finals=0;
      d.audit={starts:[],weeklyCount:3,verified:0,expected:0,matched:0,
        absent:0,withheld:0,onlyBoard:0,end:"2026-10-08T12:00:00+00:00",
        overdue:0,undated:0,gaps:[],inventory:{weeks:[{week:0,games:3,
          verified:0,missing:3,unverified:0,overdue:0,undated:0,
          updated:"2026-10-01T11:00:00+00:00"}],gaps:[],unlisted:[]}};
      window.savedTiming=JSON.stringify([d,notes,localStorage]);
      Date.now=()=>Date.parse(data.built)+5*3600000;
      configure();
    }""")
    page.click("nav [data-page=Health]")
    page.locator("#scoreChecks summary").press("Enter")
    timing = page.get_by_role("combobox", name="Weekly file timing for reminders")
    items = page.locator("#scoreChecks li:visible")
    assert items.count() == 2
    assert "Weekly file · After kickoff" in items.first.inner_text()
    assert "Weekly file · At kickoff" in items.last.inner_text()
    assert "2026-10-01 11:00:00 UTC" in items.first.inner_text()
    assert "10:59:59.999999 UTC" in items.first.inner_text()
    timing.select_option("Before kickoff")
    assert not items.count()
    timing.focus()
    page.evaluate("Date.now=()=>Date.parse(data.built)+5*3600000+1; updateTimes()")
    expect(timing).to_be_focused()
    assert items.count() == 1 and " · 3 · " in items.inner_text()
    assert timing.locator("option").all_text_contents() == [
        "All file times (3)", "Before kickoff (1)", "At kickoff (1)", "After kickoff (1)"
    ]
    page.fill("#scoreQuery", "Event 2")
    assert not items.count() and "hidden" in page.inner_text("#scoreCheckCount")
    timing.select_option("At kickoff")
    assert items.count() == 1 and " · 2 · " in items.inner_text()
    age = items.locator("[data-file-age]")
    page.evaluate("Date.now=()=>Date.parse(data.built)+23*3600000; updateTimes()")
    assert age.inner_text() == "Within 24 hours"
    page.evaluate("Date.now=()=>Date.parse(data.built)+23*3600000+1; updateTimes()")
    assert age.inner_text() == "Over 24 hours"
    assert page.evaluate("window.savedTiming===JSON.stringify([d,notes,localStorage])")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    for change in (
        'd.audit.inventory.weeks[0].updated="2026-10-01T12:00:00.000001+00:00"',
        'd.audit.inventory.weeks[0].missing=2',
        'd.weeklyV1[1][0]="1"',
        'delete d.audit.inventory',
    ):
        page.evaluate("() => {d=JSON.parse(savedTiming)[0];" + change + ";render()}")
        page.locator("#scoreChecks summary").press("Enter")
        assert timing.is_hidden() and items.count() == 3
        assert not items.locator("[data-file-age]").count()
        assert "Weekly file time unavailable" in page.inner_text("#scoreChecks")
    page.close()
    assert not errors, errors


def early_score_checks(browser, url, width):
    """A new kickoff can replace a due game without changing the early count."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.click("[data-league=cfb]")
    page.evaluate("""() => {
      const utc=s=>"2026-10-01T"+s+"+00:00";
      const times=["12:00:00.000001","12:00:00","06:00:00.000001","12:00:00",
                   "06:00:00","09:00:00",null];
      d.weeklyV1=times.map((s,i)=>[String(i+1),0,i===3?"<img src=x>":"V","H",
        s&&utc(s),i===5?"unverified":null]);
      d.evaluation.finals=1;
      const updated=utc("11:00:00");
      d.audit={starts:[],weeklyCount:7,verified:0,expected:0,matched:0,
        absent:0,withheld:0,onlyBoard:0,end:"2026-10-08T12:00:00+00:00",
        overdue:1,undated:1,gaps:[],inventory:{weeks:[{week:0,games:7,
          verified:0,missing:6,unverified:1,overdue:1,undated:1,updated}],gaps:[],unlisted:[]}};
      d.notebookChecks=Object.fromEntries(d.weeklyV1.map(([id,,,,time])=>
        [id,{time,updated,overdue:id==="5",archive:id==="3"?"Score recorded":"No score"}]));
      d.notebookChecks["4"].updated=utc("11:00:00.000001");
      window.savedEarly=JSON.stringify([d,notes,localStorage]);
      configure();
    }""")
    page.click("nav [data-page=Health]")
    panel = page.locator("#earlyScoreChecks")
    summary = panel.locator("summary")
    summary.press("Enter")
    items = panel.locator("li")
    assert items.count() == 3
    window = panel.get_by_role("combobox", name="Time until score check")
    assert window.count() == 1
    assert "1 due within one hour" in summary.inner_text()
    window.select_option(label="Within one hour (1)")
    assert panel.locator("li:visible").count() == 1
    assert " · 3 · Kickoff" in items.first.inner_text()
    assert "12:00:00.000001 UTC" in items.first.inner_text()
    assert "Weekly file · After kickoff" in items.first.inner_text()
    assert "Archive · Score recorded" in items.first.inner_text()
    assert "Weekly file · Before kickoff" in items.nth(1).inner_text()
    assert "Archive · No score" in items.nth(1).inner_text()
    assert "Archive · Status unavailable" in items.last.inner_text()
    assert "<img src=x>" in items.last.inner_text() and not panel.locator("img").count()
    assert not page.locator("#scoreChecks li").count()
    archive = panel.get_by_role("combobox", name="Archive status in first six hours")
    assert archive.count() == 1
    window.select_option("")
    archive.select_option("Status unavailable")
    visible = panel.locator("li:visible")
    assert visible.count() == 1 and " · 4 · " in visible.inner_text()
    search = panel.get_by_role("searchbox", name="Search first six hours")
    search.fill("Event 3")
    assert not visible.count() and "hidden" in panel.get_by_role("status").inner_text()
    archive.select_option("Score recorded")
    window.select_option("soon")
    assert visible.count() == 1 and " · 3 · " in visible.inner_text()
    assert "matching weekly final" in visible.inner_text()
    panel.locator("#earlyScoreTiming").select_option("Before kickoff")
    assert not visible.count()
    panel.locator("#earlyScoreTiming").select_option("After kickoff")
    assert visible.count() == 1
    archive.focus()
    page.clock.fast_forward(1)
    page.evaluate("window.dispatchEvent(new Event('pageshow'))")
    assert items.count() == 3 and " · 1 · Kickoff" in items.last.inner_text()
    assert " · 3 · Kickoff" not in panel.inner_text()
    assert "Score recorded" in page.locator("#scoreChecks li").text_content()
    expect(archive).to_be_focused()
    assert archive.input_value() == "Score recorded" and not visible.count()
    assert "Score recorded (0)" in archive.inner_text()
    assert window.input_value() == "soon" and "Within one hour (0)" in window.inner_text()
    assert "score reminders" in panel.get_by_role("status").inner_text()
    panel.get_by_role("button", name="Clear first six hours search").press("Enter")
    expect(search).to_be_focused()
    archive.select_option("")
    panel.locator("#earlyScoreTiming").select_option("")
    assert visible.count() == 0
    window.select_option(label="More than one hour (3)")
    assert visible.count() == 3
    # Membership stays fixed as two checks enter the window together.
    window.focus()
    page.clock.fast_forward(5 * HOUR - 2)
    page.evaluate("updateTimes()")
    assert visible.count() == 3
    page.clock.fast_forward(1)
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    expect(window).to_be_focused()
    assert "2 due within one hour" in summary.inner_text()
    assert " · 1 · Kickoff" in visible.inner_text()
    assert "1 of 3" in panel.get_by_role("status").inner_text()
    page.clock.fast_forward(1)
    page.evaluate("window.dispatchEvent(new Event('pageshow'))")
    assert not visible.count() and window.input_value() == "later"
    window.select_option(label="Within one hour (3)")
    assert visible.count() == 3
    due = page.locator("#scoreChecks")
    due.locator("summary").press("Enter")
    due.locator("#scoreArchive").select_option("Score recorded")
    assert due.locator("li:visible").count() == 1
    summary.focus()
    page.clock.fast_forward(HOUR - 1)
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    assert items.count() == 1 and " · 1 · Kickoff" in items.inner_text()
    assert page.locator("#scoreChecks li").count() == 3
    assert due.locator("li:visible").count() == 1
    assert "Score recorded (1)" in due.locator("#scoreArchive").inner_text()
    page.clock.fast_forward(1)
    page.evaluate("updateTimes()")
    assert panel.is_hidden() and not items.count()
    expect(page.locator("#scoreChecks summary")).to_be_focused()
    assert page.locator("#scoreChecks li").count() == 4
    page.evaluate("Date.now=()=>Date.parse(data.built); updateTimes()")
    assert items.count() == 3 and page.locator("#scoreChecks").is_hidden()
    assert page.evaluate("savedEarly===JSON.stringify([d,notes,localStorage])")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.evaluate("delete d.audit.inventory;render()")
    assert "Weekly file time unavailable" in panel.text_content()
    assert panel.locator("#earlyScoreArchive").is_hidden()
    assert "Score recorded" not in panel.text_content()
    page.close()
    assert not errors, errors


def score_reminders(browser, url, width):
    errors = []
    page = open_review(browser, url, width, errors)
    page.evaluate("""() => {
      const atBuild = "2026-10-01T06:00:00+00:00";
      const next = "2026-10-01T06:00:00.000001+00:00";
      d.weeklyV1 = [
        ["B",1,"V","H","2026-10-01T07:00:00+00:00",null],
        ["OLD",0,"V","H",atBuild,null],
        ["A",0,"<img src=x>",null,next,null],
        ["UNKNOWN",1,"V","H",null,null],
        ["TIE",1,"V","H",next,[0,0]],
        ["FINAL",1,"V","H",next,"unverified"]
      ];
      d.audit = {starts:[],expected:0,matched:0,absent:0,withheld:0,onlyBoard:0,
        end:data.built,overdue:1,undated:1,gaps:[]};
      window.snapshot = JSON.stringify([d,notes]);
      configure();
    }""")
    assert not page.text_content("#scoreReminder")
    page.clock.fast_forward(1)
    page.evaluate("window.dispatchEvent(new Event('pageshow'))")
    assert "Recheck 1 game" in page.inner_text("#status")
    page.click("nav [data-page=Health]")
    page.locator("#scoreChecks summary").press("Enter")
    rows = page.locator("#scoreChecks li")
    assert rows.count() == 1
    assert not page.locator("#scoreFrozen").count()
    assert "<img src=x>" in rows.first.inner_text()
    assert not page.locator("img").count()
    assert "12:00:00.000001 UTC" in rows.first.inner_text()
    assert "13:00:00 UTC" in page.inner_text("#nextScoreCheck")
    page.clock.fast_forward(HOUR - 1)
    assert rows.count() == 2
    assert "Recheck 2 games" in page.inner_text("#status")
    assert not page.text_content("#nextScoreCheck")
    assert page.evaluate("document.activeElement === document.querySelector('#scoreChecks summary')")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    search = page.get_by_role("searchbox", name="Search score reminders")
    search.fill("<img")
    assert page.locator("#scoreChecks li:visible").count() == 1
    assert not page.locator("img").count()
    search.fill("Event OLD")
    assert "No reminder" in page.inner_text("#scoreCheckCount")
    assert page.evaluate("window.snapshot === JSON.stringify([d,notes])")
    page.click("[data-league=cfb]")
    assert not page.locator("#scoreChecks").count()
    assert "Recheck" not in page.inner_text("#status")
    page.close()
    assert not errors, errors


def upcoming_files(browser, url, width):
    """Count only future timed starts and route each week to the right window."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.click("[data-league=cfb]")
    page.evaluate("""() => {
      const updated="2026-09-30T12:00:00+00:00";
      const past="2026-09-28T12:00:00+00:00";
      const end="2026-10-08T12:00:00+00:00";
      const first="2026-10-08T12:00:00.000001+00:00";
      const last="2026-10-09T12:00:00+00:00";
      const time=d.games[0].time;
      const game={...d.games[0],id:"1",weeklyAt:updated,codes:["V","H"]};
      d.games=[game,{...game,id:"10",matched:false,weeklyAt:null}];
      d.weeklyListings=[];
      const row={time,weeklyAt:updated,away:"V",home:"H",hidden:false,
        status:"Shown",reason:"Teams and kickoff agree"};
      const starts=[{...row,id:"1"},
        {...row,id:"10",away:"Visitors",home:"Hosts",codes:["V","H"],
          status:"Board only",weeklyAt:null,reason:"No weekly listing"},
        {...row,id:"2",hidden:true,time:end,status:"Withheld",reason:"Opponent pending"}];
      d.weeklyV1=[["5",0,"V","H",last,null],["4",0,"TBD","H",first,null],
        ["1",0,"V","H",time,null],["2",0,"TBD","H",end,null],
        ["3",0,"V","H",null,null],["6",1,"V","H",past,[2,3]],
        ["7",2,"V","H",last,null]];
      d.notebookChecks=Object.fromEntries(d.weeklyV1.map(([id,week,away,home,time])=>
        [id,{time,pair:away==="TBD"?null:["Visitors","Hosts"],reason:"Opponent pending"}]));
      starts[2].away="TBD";
      const weeks=[0,1,2].map(week=>({week,updated:[updated,updated,data.built][week],
        games:week?1:5,verified:week===1?1:0,unverified:0,missing:[5,0,1][week],
        overdue:0,undated:week?0:1,lastStart:week===1?past:last}));
      d.audit={starts,end,expected:2,matched:1,absent:0,withheld:1,hidden:1,onlyBoard:1,
        weeklyCount:7,verified:1,overdue:0,undated:1,gaps:[],
        inventory:{weeks,gaps:[],unlisted:[],lastStart:last,nextStart:time}};
      d.evaluation.finals=1;
      window.initialWeekly=JSON.stringify([d,notes,query]);
      configure();
    }""")
    page.click("nav [data-page=Health]")
    summary = page.locator("#weekInventory summary")
    summary.press("Enter")
    count = page.locator("#olderUpcoming")
    panel = page.locator("#nextOlder")
    upcoming = page.locator("#nextOlderWindow")
    beyond = page.locator("#nextOlderLater")
    assert panel.count() == 1 and panel.is_hidden()
    plan = page.locator("#refreshPlan")
    planned = plan.locator("li:visible")
    assert planned.count() == 2
    assert "Week 0" in planned.first.inner_text()
    assert "2026-10-01 12:00:00 UTC" in planned.first.inner_text()
    assert "2026-10-02 18:00:00 UTC" in planned.first.inner_text()
    assert "Week 2" in planned.last.inner_text()
    review = planned.first.get_by_role("button", name="Review 4 games for week 0")
    assert review.count() == 1
    dialog = page.get_by_role("dialog", name="Week 0 schedule recheck")
    review.press("Enter")
    expect(dialog.get_by_role("button", name="Close")).to_be_focused()
    games = dialog.locator("li")
    assert games.count() == 4
    for i, key in enumerate(["1", "2", "4", "5"]):
        text = games.nth(i).inner_text()
        assert f"Event {key} ·" in text
        assert ("7-day window" if i < 2 else "Beyond 7 days") in text
        assert ("Opponent pending" in text) == (key in ["2", "4"])
    assert "2026-10-08 12:00:00.000001 UTC" in games.nth(2).inner_text()
    assert "4 upcoming" in dialog.get_by_role("status").inner_text()
    assert dialog.evaluate("el => el.scrollWidth <= el.clientWidth")
    page.keyboard.press("Escape")
    expect(page.locator("#recheckReview")).to_have_count(0)
    expect(review).to_be_focused()
    planned.last.locator("button").press("Enter")
    other = page.get_by_role("dialog", name="Week 2 schedule recheck")
    assert "Event 7 ·" in other.locator("li").inner_text()
    other.get_by_role("button", name="Close").press("Enter")
    expect(page.locator("#recheckReview")).to_have_count(0)
    expect(planned.last.locator("button")).to_be_focused()
    review.press("Enter")
    expect(dialog).to_be_visible()
    near = page.locator('[data-older-window="0"]')
    later = page.locator('[data-older-later="0"]')
    assert "0 upcoming" in count.inner_text()
    assert not near.is_visible() and not later.is_visible()
    page.clock.fast_forward(1)
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    assert "over 24 hours old" in dialog.get_by_role("status").inner_text()
    page.keyboard.press("Escape")
    expect(page.locator("#recheckReview")).to_have_count(0)
    expect(summary).to_be_focused()
    assert "4 upcoming" in count.inner_text()
    assert planned.count() == 1 and "Week 2" in planned.inner_text()
    assert "2026-10-09 12:00:00 UTC" in planned.inner_text()
    assert "2 upcoming" in near.inner_text() and "2 upcoming" in later.inner_text()
    assert "7-day window · 1 game at" in upcoming.inner_text()
    assert "2026-10-02 18:00:00 UTC · Week 0" in upcoming.inner_text()
    assert "Beyond 7 days · 1 game at" in beyond.inner_text()
    assert "2026-10-08 12:00:00.000001 UTC · Week 0" in beyond.inner_text()
    summary.press("Enter")
    assert upcoming.is_visible() and beyond.is_visible()
    summary.press("Enter")
    assert not page.locator('[data-older-later="1"]:visible').count()
    near.press("Enter")
    week = page.locator("#startUpcoming")
    expect(week).to_be_focused()
    assert week.input_value() == "0" and page.input_value("#startFreshness") == "old"
    rows = page.locator("#scheduleStarts tbody tr:visible")
    assert rows.count() == 2 and "Withheld" in rows.last.inner_text()
    page.locator('[data-open-start="0"]').press("Enter")
    page.locator("#returnStarts").press("Enter")
    assert rows.count() == 2 and week.input_value() == "0"
    summary.press("Enter")
    page.clock.fast_forward(30 * HOUR - 1)
    assert plan.is_hidden()
    assert "1 upcoming" in near.inner_text() and rows.count() == 1
    # The total stays constant as one start passes and a different file ages.
    assert "2026-10-08 12:00:00 UTC · Week 0" in upcoming.inner_text()
    assert "4 upcoming" in count.inner_text()
    page.locator("#clearStarts").press("Enter")
    assert week.input_value() == "" and rows.count() == 3
    later.press("Enter")
    expect(page.locator("#laterTiming")).to_be_focused()
    assert page.input_value("#laterFreshness") == "old"
    assert page.input_value("#laterWeek") == "0"
    visible = page.locator("#laterRows tbody tr:visible")
    assert visible.locator("td:nth-child(3)").all_inner_texts() == ["4","5"]
    near.focus()
    page.clock.fast_forward(138 * HOUR)
    expect(summary).to_be_focused()
    assert "3 upcoming" in count.inner_text() and visible.count() == 2
    assert upcoming.is_hidden() and not upcoming.text_content()
    assert "12:00:00.000001 UTC" in beyond.inner_text()
    page.clock.fast_forward(1)
    page.evaluate("window.dispatchEvent(new Event('pageshow'))")
    assert "2 upcoming" in count.inner_text() and "5" in visible.inner_text()
    assert "2 games at" in beyond.inner_text()
    assert "2026-10-09 12:00:00 UTC · Weeks 0, 2" in beyond.inner_text()
    page.locator("#clearLater").press("Enter")
    assert visible.count() == 3 and page.input_value("#laterFreshness") == ""
    page.clock.fast_forward(24 * HOUR)
    assert "0 upcoming" in count.inner_text() and not later.is_visible()
    assert panel.is_hidden() and not beyond.text_content()
    assert page.evaluate("window.initialWeekly===JSON.stringify([d,notes,query])")

    # Two starts straddle the same file's 24-hour mark by one microsecond.
    # The later game must not mask the earlier kickoff at the threshold.
    page.evaluate("""() => {
      Date.now=()=>Date.parse(data.built);
      const limit="2026-10-02T12:00:00+00:00";
      const after="2026-10-02T12:00:00.000001+00:00";
      const file=d.audit.inventory.weeks[0];
      file.updated=data.built;
      for (const [id,time] of [["1",limit],["2",after]]) {
        d.weeklyV1.find(r=>r[0]===id)[4]=time;
        d.notebookChecks[id].time=time;
        Object.assign(d.audit.starts.find(r=>r.id===id),{time,weeklyAt:data.built});
      }
      Object.assign(d.games[0],{time:limit,weeklyAt:data.built});
      configure();
    }""")
    assert planned.count() == 1 and "Week 2" in planned.inner_text()
    advance = page.locator("#laterRecheck")
    assert advance.count() == 1 and advance.is_visible()
    assert "3 later games" in advance.get_by_role("status").inner_text()
    assert "2026-10-02 12:00:00.000001 UTC" in advance.inner_text()
    assert "0 upcoming" in count.inner_text()
    shortcut = advance.get_by_role("button", name="Review 3 games for week 0")
    shortcut.press("Enter")
    assert games.count() == 3
    for i, key in enumerate(["2", "4", "5"]):
        assert f"Event {key} ·" in games.nth(i).inner_text()
    page.keyboard.press("Escape")
    expect(page.locator("#recheckReview")).to_have_count(0)
    expect(shortcut).to_be_focused()
    # The clock can cross the last covered start with the dialog open.
    shortcut.press("Enter")
    expect(dialog).to_be_visible()
    page.evaluate("Date.now=()=>Date.parse(data.built)+86400000; updateTimes()")
    assert advance.is_hidden()
    page.keyboard.press("Escape")
    expect(page.locator("#recheckReview")).to_have_count(0)
    expect(planned.first.locator("button")).to_be_focused()
    # Rolling back before that start transfers focus in the other direction.
    page.evaluate("Date.now=()=>Date.parse(data.built); updateTimes()")
    expect(shortcut).to_be_focused()
    page.evaluate("Date.now=()=>Date.parse(data.built)+86400000; updateTimes()")
    expect(planned.first.locator("button")).to_be_focused()
    assert planned.count() == 2 and "Week 0" in planned.first.inner_text()
    assert "2026-10-02 12:00:00.000001 UTC" in planned.first.inner_text()
    assert "0 upcoming" in count.inner_text()
    planned.first.locator("button").press("Enter")
    assert games.count() == 3 and "Event 2 ·" in games.first.inner_text()
    assert "12:00:00.000001 UTC" in games.first.inner_text()
    page.evaluate("Date.now=()=>Date.parse(data.built)+86400001; updateTimes()")
    assert "2 upcoming" in dialog.get_by_role("status").inner_text()
    assert "Kickoff reached" in games.first.inner_text()
    dialog.get_by_role("button", name="Close").press("Enter")
    expect(page.locator("#recheckReview")).to_have_count(0)
    expect(summary).to_be_focused()
    assert plan.is_hidden() and "3 upcoming" in count.inner_text()
    # Revalidate on activation. Do not open a stale plan after a file change.
    page.evaluate("Date.now=()=>Date.parse(data.built); updateTimes()")
    only = planned.locator("button")
    page.evaluate("d.audit.inventory.weeks[2].games++")
    only.press("Enter")
    assert not page.locator("#recheckReview").count()
    page.evaluate("d.audit.inventory.weeks[2].games--")
    only.focus()
    page.evaluate("Date.now=()=>Date.parse(data.built)+86400001; updateTimes()")
    expect(summary).to_be_focused()
    # Two weeks have different last covered starts. Count affected games
    # once, even when both files reach 24 hours at the same instant.
    page.evaluate("""() => {
      Date.now=()=>Date.parse(data.built);
      const time="2026-10-01T18:00:00+00:00";
      d.weeklyV1.push(["8",2,"V","H",time,null]);
      d.notebookChecks["8"]={time,pair:["Visitors","Hosts"]};
      d.audit.weeklyCount++;
      const file=d.audit.inventory.weeks[2];
      file.games++;
      file.missing++;
      d.audit.starts.push({...d.audit.starts[0],time,id:"8"});
      d.audit.expected++;
      d.audit.matched++;
      d.games.push({...d.games[0],time,id:"8"});
      configure();
    }""")
    assert plan.is_hidden() and "4 later games" in advance.inner_text()
    assert advance.locator("li:visible").count() == 2
    page.evaluate("Date.now=()=>Date.parse(data.built)+6*3600000; updateTimes()")
    assert "3 later games" in advance.inner_text()
    assert "Week 2" in planned.inner_text() and "0 upcoming" in count.inner_text()
    shortcut.focus()
    page.evaluate("Date.now=()=>Date.parse(data.built)+86400001; updateTimes()")
    expect(summary).to_be_focused()
    assert advance.is_hidden() and plan.is_hidden()
    page.evaluate("""() => {
      Date.now=()=>Date.parse(data.built);
      d.audit.inventory.weeks[2].games++;
      configure();
    }""")
    assert not planned.count() and not advance.count()
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.close()
    assert not errors, errors


def board_conflicts(browser, url, width):
    """Review board differences without changing the weekly schedule or opening a card."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.click("[data-league=cfb]")
    page.evaluate("""() => {
      const time="2026-10-02T12:00:00+00:00";
      const weeklyAt="2026-10-01T11:59:59.999999+00:00";
      const base={time,weeklyAt,away:"V",home:"H",hidden:true,
        status:"Withheld",reason:"Kickoffs differ"};
      const starts=[
        {...base,id:"1",boardMatchup:{time:"2026-10-02T12:00:00.000001+00:00",away:"H",home:"V"}},
        {...base,id:"2",reason:"Teams or order differ",boardMatchup:{time,away:"<img src=x>",home:"ALT"}},
        {...base,id:"3",boardMatchup:{time:"2026-10-01T12:00:00+00:00",away:"V",home:"H"}},
        {...base,id:"4"},
        {...base,id:"5",boardMatchup:{time,away:"V",home:"H"}}
      ];
      d.games=[];
      d.weeklyV1=starts.map(r=>[r.id,0,r.away,r.home,time,null]);
      d.evaluation.finals=0;
      d.audit={starts,expected:5,matched:0,absent:0,withheld:5,onlyBoard:0,hidden:5,
        weeklyCount:5,verified:0,overdue:0,undated:0,gaps:[],end:"2026-10-08T12:00:00+00:00",
        inventory:{gaps:[],unlisted:[],weeks:[{week:0,games:5,updated:weeklyAt,
          verified:0,unverified:0,missing:5,overdue:0,undated:0}]}};
      window.originalBoard=JSON.stringify([d,notes,localStorage]);
      configure();
    }""")
    page.click("nav [data-page=Health]")
    page.locator("#scheduleStarts > summary").press("Enter")
    comparisons = page.locator("#scheduleStarts .boardConflict")
    assert comparisons.count() == 2
    assert not page.locator("[data-open-start]").count()
    page.select_option("#startStatus", "Withheld")
    page.check("#onlyMissing")
    page.fill("#startQuery", "reVERsed")
    visible = page.locator("#scheduleStarts tbody tr:visible")
    assert visible.count() == 1 and "Event 1" in visible.inner_text()
    trigger = visible.locator("summary")
    trigger.press("Enter")
    detail = visible.locator(".boardConflict").inner_text()
    for text in ("Team order reversed", "Board kickoff later", "V vs H", "H vs V",
                 "12:00:00.000001 UTC", "11:59:59.999999 UTC", "Board file newer"):
        assert text in detail, text
    page.clock.fast_forward(30000)
    expect(trigger).to_be_focused()
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.fill("#startQuery", "aLt")
    assert visible.count() == 1 and "Event 2" in visible.inner_text()
    visible.locator("summary").press("Enter")
    assert "<img src=x> vs ALT" in visible.inner_text()
    assert not page.locator("img").count()
    assert "Away team differs" in visible.inner_text()
    page.click("#clearStarts")
    assert visible.count() == 5
    assert page.evaluate("originalBoard===JSON.stringify([d,notes,localStorage])")
    page.evaluate("""() => {
      d.generated=d.audit.starts[0].weeklyAt;
      d.audit.starts[0].boardMatchup.time="2026-10-01T23:00:00+00:00";
      render();
    }""")
    page.locator("#scheduleStarts > summary").press("Enter")
    page.fill("#startQuery", "Board kickoff earlier")
    page.select_option("#startDate", "2026-10-02")
    assert visible.count() == 1 and "Event 1" in visible.inner_text()
    assert "Same file time" in visible.locator(".boardConflict").text_content()
    page.evaluate("""() => {
      d.generated="2026-10-01T10:00:00+00:00";
      render();
    }""")
    page.locator("#scheduleStarts > summary").press("Enter")
    page.fill("#startQuery", "weekly file newer")
    assert visible.count() == 2
    page.evaluate("""() => {
      d.weeklyV1[0][2]="OTHER";
      d.audit.starts[1].weeklyAt=data.built;
      render();
    }""")
    page.locator("#scheduleStarts > summary").press("Enter")
    assert not comparisons.count()
    page.close()
    assert not errors, errors


def frozen_starts(browser, url, width):
    """Keep schedule identity independent of board availability and file age."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.click("[data-league=cfb]")
    page.evaluate("""() => {
      const time=d.games[0].time, codes=["V","H"];
      const weeklyAt="2026-09-30T12:00:00+00:00";
      const card={...d.games[0],codes,weeklyAt};
      d.games=[{...card,id:"1"},{...card,id:"10"},
        {...card,id:"4",matched:false,weeklyAt:null}];
      d.weeklyListings=[{...card,id:"3",scheduleOnly:true,matched:undefined}];
      const base={time,weeklyAt,away:"V",home:"H",hidden:false,
        status:"Shown",reason:"Teams and kickoff agree"};
      const starts=[{...base,id:"1"},
        {...base,id:"2",away:"H",home:"V",hidden:true,status:"Withheld",reason:"Order differs"},
        {...base,id:"3",status:"Absent",reason:"Schedule only"},
        {...base,id:"4",away:"Visitors",home:"Hosts",codes,status:"Board only",
          weeklyAt:null,reason:"No weekly listing"},
        {...base,id:"10"},
        {...base,id:"6",away:"TBD",hidden:true,status:"Withheld",reason:"Opponent pending"}];
      const weekly=starts.filter(r=>r.weeklyAt);
      d.weeklyV1=weekly.map(r=>[r.id,1,r.away,r.home,time,null]);
      d.notebookChecks=Object.fromEntries(weekly.map(r=>[r.id,
        {time,pair:r.hidden?null:["Visitors","Hosts"],updated:weeklyAt,overdue:false,archive:"No score"}]));
      d.evaluation.finals=0;
      d.audit={starts,expected:5,matched:2,absent:1,withheld:2,onlyBoard:1,hidden:2,
        weeklyCount:5,verified:0,overdue:0,undated:0,gaps:[],end:"2026-10-08T12:00:00+00:00",
        inventory:{gaps:[],unlisted:[],weeks:[{week:1,games:5,updated:weeklyAt,
          verified:0,unverified:0,missing:5,overdue:0,undated:0}]}};
      const audit=["6","4","3","2","1"].map(id=>({
        id,away:id==="3"?"OLD":"V",home:"H",weeklyAt:id==="4"?null:weeklyAt,overdue:false,
        time:id==="3"?time.replace("+00:00",".000001+00:00"):time,
        status:["1","4"].includes(id)?"Pending":"Schedule changed",reason:"Synthetic fixture"}));
      const cutoff="2026-09-29T12:00:00+00:00";
      d.forward={generated:cutoff,cutoff,snapshotDigest:"a".repeat(64),size:5,
        graded:0,audit,counts:{Pending:2,"Schedule changed":3}};
      window.savedStarts=JSON.stringify([d,notes,query]);
      configure();
    }""")
    page.click("#browseStarts")
    select = page.get_by_role("combobox", name="Frozen matchup in schedule", exact=True)
    rows = page.locator("#scheduleStarts tbody tr:visible")
    assert select.locator("option").all_text_contents() == [
        "All starts (6)", "Exact matchup (2)", "Revised matchup (2)",
        "Outside sample (1)", "Unresolved teams (1)",
    ]
    assert rows.locator("[data-schedule-event]").count() == 2
    page.select_option("#startStatus", "gap-expiring")
    assert rows.count() == 4
    page.select_option("#startFreshness", "unlisted")
    assert rows.count() == 1 and "Board · Expires before kickoff" in rows.inner_text()
    assert "24-hour limit · 2026-10-02 12:00:00 UTC" in rows.inner_text()
    page.select_option("#startFreshness", "recent")
    assert rows.count() == 3
    page.check("#onlyMissing")
    assert rows.count() == 2
    page.locator("#clearStarts").press("Enter")
    assert rows.count() == 6
    select.select_option("outside")
    assert "Event 10" in rows.inner_text()
    select.select_option("unresolved")
    assert "Event 6" in rows.inner_text()
    select.select_option("revised")
    assert rows.count() == 2
    assert "Event 2" in rows.first.inner_text() and "Event 3" in rows.last.inner_text()
    page.check("#onlyMissing")
    assert "Withheld" in rows.inner_text()
    assert not rows.locator("[data-open-start]").count()
    page.fill("#startQuery", "reVERsed")
    reverse = page.get_by_role("button", name="Compare schedules for event 2", exact=True)
    reverse.press("Enter")
    modal = page.get_by_role("dialog", name="Schedule changed")
    assert "Team order reversed" in modal.inner_text()
    assert "V vs H" in modal.locator("section").first.inner_text()
    assert "H vs V" in modal.locator("section").last.inner_text()
    assert "without a grade" in modal.inner_text()
    assert modal.evaluate("el=>el.scrollWidth<=el.clientWidth")
    modal.get_by_role("button", name="Close").press("Enter")
    expect(reverse).to_be_focused()
    assert page.is_checked("#onlyMissing")
    page.uncheck("#onlyMissing")
    page.fill("#startQuery", "oLd")
    assert rows.count() == 1 and "Away team differs · Kickoff changed" in rows.inner_text()
    moved = page.get_by_role("button", name="Compare schedules for event 3", exact=True)
    moved.press("Enter")
    assert "OLD vs H" in modal.locator("section").first.inner_text()
    assert "18:00:00.000001 UTC" in modal.locator("section").first.inner_text()
    assert "18:00:00 UTC" in modal.locator("section").last.inner_text()
    page.keyboard.press("Escape")
    expect(moved).to_be_focused()
    assert page.input_value("#startQuery") == "oLd" and select.input_value() == "revised"
    page.select_option("#startStatus", "Absent")
    page.select_option("#startDate", index=1)
    page.fill("#startQuery", "VisiTors")
    page.select_option("#startFreshness", "recent")
    assert "Revised matchup" in rows.inner_text()
    link = page.locator('[data-open-start="2"]')
    link.press("Enter")
    page.locator("#returnStarts").press("Enter")
    expect(link).to_be_focused()
    assert select.input_value() == "revised"
    assert page.input_value("#startStatus") == "Absent"
    assert page.input_value("#startDate") == "2026-10-02"
    assert page.input_value("#startQuery") == "VisiTors"
    moved.press("Enter")
    page.clock.fast_forward(30000)
    page.keyboard.press("Escape")
    expect(page.locator("#startFreshness")).to_be_focused()
    assert rows.count() == 0 and select.input_value() == "revised"
    page.select_option("#startFreshness", "old")
    assert "Event 3" in rows.inner_text()
    page.locator("#clearStarts").press("Enter")
    assert select.input_value() == "" and rows.count() == 6
    select.select_option("exact")
    page.select_option("#startFreshness", "unlisted")
    assert "Board only" in rows.inner_text() and "Exact matchup" in rows.inner_text()
    assert page.evaluate("window.savedStarts===JSON.stringify([d,notes,query])")
    # Revalidate a changed original and a changed weekly listing, even if
    # the new evidence would still count as a revised matchup.
    for change in (
        'd.forward.audit[2].away="OTHER"',
        'd.audit.starts[2].away=d.weeklyV1[2][2]=d.weeklyListings[0].codes[0]="NEW"',
        'd.notebookChecks["3"].updated=data.built',
        'd.audit.starts[2].id="2"',
        'delete d.forward',
    ):
        page.evaluate("() => {d=JSON.parse(window.savedStarts)[0]; render()}")
        # Opening details queues a filter refresh. Let it finish before
        # changing the evidence so the stale button is still actionable.
        page.evaluate("""() => {
          window.startsOpened = new Promise(resolve =>
            document.querySelector("#scheduleStarts").addEventListener(
              "toggle", () => resolve(true), {once:true}));
        }""")
        page.click("#scheduleStarts summary")
        page.evaluate("window.startsOpened")
        select.select_option("revised")
        page.fill("#startQuery", "oLd")
        expect(moved).to_be_visible()
        page.evaluate("() => {" + change + "}")
        moved.press("Enter")
        assert not modal.count(), change
    # A changed board-only card has no weekly schedule to compare.
    page.evaluate("""() => {
      d=JSON.parse(window.savedStarts)[0];
      d.audit.starts[3].codes=d.games[2].codes=["H","V"];
      render();
    }""")
    page.click("#scheduleStarts summary")
    select.select_option("revised")
    page.select_option("#startFreshness", "unlisted")
    assert rows.count() == 1 and "Board only" in rows.inner_text()
    assert not rows.locator("[data-schedule-event]").count()
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    for change in (
        'd.forward.audit[0].id="1"', 'd.weeklyV1[1][0]="1"',
        'd.audit.starts[1].id="1"', 'd.audit.starts[0].home="X"',
        'd.games[2].codes=["H","V"]', 'delete d.forward',
    ):
        page.evaluate("""() => {
          d=JSON.parse(window.savedStarts)[0];
          """ + change + """;
          render();
        }""")
        page.click("#scheduleStarts summary")
        assert not select.count() and rows.count() == 6
        assert "Exact matchup" not in page.inner_text("#scheduleStarts")
    page.close()
    assert not errors, errors


def frozen_later(browser, url, width):
    """An aging review keeps the original weekly window and roster fixed."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.click("[data-league=cfb]")
    page.evaluate("""() => {
      const end="2026-10-08T12:00:00+00:00";
      const first="2026-10-08T12:00:00.000001+00:00";
      const later="2026-10-09T12:00:00+00:00";
      const cutoff="2026-09-29T12:00:00+00:00";
      const weeks=[0,2].map((week,i)=>({week,updated:i?data.built:"2026-09-30T12:00:00+00:00",
        games:3,missing:3,verified:0,unverified:0,overdue:0,undated:0}));
      d.games=[]; d.weeklyListings=[];
      d.weeklyV1=[
        ["10",2,"V","H",later,null], ["3",0,"V","H",first,null],
        ["2",2,"H","V",later,null], ["1",0,"V","H",first,null],
        ["4",2,"TBD","H",later,null], ["5",0,"V","H",end,null]
      ];
      d.notebookChecks=Object.fromEntries(d.weeklyV1.map(([id,week,away,home,time])=>
        [id,{time,updated:weeks[week/2].updated,overdue:false,archive:"No score",
          pair:away==="TBD"?null:away==="V"?["Visitors","Hosts"]:["Hosts","Visitors"],
          reason:"Opponent pending"}]));
      d.evaluation.finals=0;
      d.audit={end,starts:[{id:"5",time:end,away:"V",home:"H",weeklyAt:weeks[0].updated,
        hidden:true,status:"Absent",reason:"Team mapping unavailable"}],
        expected:1,matched:0,absent:1,withheld:0,hidden:1,onlyBoard:0,
        weeklyCount:6,verified:0,undated:0,overdue:0,gaps:[],
        inventory:{weeks,unlisted:[],gaps:[],lastStart:later}};
      const audit=["5","4","3","2","1"].map(id=>({
        id,away:id==="3"?"OLD":"V",home:"H",overdue:false,archive:"No score",
        time:id==="3"?end:d.notebookChecks[id].time,
        weeklyAt:d.notebookChecks[id].updated,
        status:["5","1"].includes(id)?"Pending":"Schedule changed",reason:"Synthetic fixture"
      }));
      d.forward={generated:cutoff,cutoff,snapshotDigest:"a".repeat(64),audit,
        size:5,graded:0,counts:{Pending:2,"Schedule changed":3}};
      d.games=[{id:"1",time:first,weeklyAt:weeks[0].updated,matched:true,
        away:"Visitors",home:"Hosts",codes:["V","H"]}];
      d.conflicts=2;
      d.audit.excludedBoard=[
        {id:"3",away:"V",home:"H",time:end,reason:"Kickoffs differ"},
        {id:"4",away:"<img src=x>",home:"H",time:later,reason:"Opponent pending"}
      ];
      window.originalLater=JSON.stringify([d,notes,query]);
      configure();
    }""")
    page.click("nav [data-page=Health]")
    page.locator("#laterStarts > summary").press("Enter")
    select = page.get_by_role("combobox", name="Frozen matchup in later games")
    rows = page.locator("#laterRows tbody tr:visible")
    board = page.get_by_role("combobox", name="Board coverage in later games")
    expect(board).to_be_visible()
    expect(board.locator("option")).to_have_text([
        "All weekly starts (5)", "Matched (1)", "Withheld (2)", "No upcoming entry (2)"
    ])
    board.focus()
    board.press("ArrowDown")
    expect(board).to_be_focused()
    assert rows.locator("td:nth-child(3)").all_inner_texts() == ["1"]
    board.select_option("Withheld")
    assert rows.count() == 2 and not rows.locator("img").count()
    assert "<img src=x>" in rows.all_inner_texts()[1]
    page.fill("#laterQuery", "opponent pending")
    assert rows.locator("td:nth-child(3)").all_inner_texts() == ["4"]
    page.fill("#laterQuery", "")
    select.select_option("revised")
    assert "Kickoffs differ" in rows.inner_text()
    assert "12:00:00 UTC" in rows.inner_text()
    assert "12:00:00.000001 UTC" in rows.inner_text()
    board.select_option("No upcoming entry")
    assert rows.locator("td:nth-child(3)").all_inner_texts() == ["2"]
    page.fill("#laterQuery", "Event 1")
    assert not rows.count()
    page.locator("#clearLater").press("Enter")
    assert board.input_value() == "" and rows.count() == 5
    expected = [
        "All starts (5)", "Exact matchup (1)", "Revised matchup (2)",
        "Outside sample (1)", "Unresolved teams (1)",
    ]
    expect(select.locator("option")).to_have_text(expected)
    assert page.locator("#startFrozen option").all_text_contents() == [
        "All starts (1)", "Exact matchup (1)"
    ]
    for key, ids in [
        ("outside", ["10"]), ("unresolved", ["4"]),
        ("revised", ["3", "2"]), ("exact", ["1"]),
    ]:
        select.select_option(key)
        assert rows.locator("td:nth-child(3)").all_inner_texts() == ids
        assert rows.locator("[data-schedule-event]").count() == (2 if key == "revised" else 0)

    select.select_option("revised")
    page.fill("#laterQuery", "reVERsed")
    assert rows.count() == 1
    reverse = page.get_by_role("button", name="Compare schedules for event 2", exact=True)
    reverse.press("Enter")
    schedule = page.get_by_role("dialog", name="Schedule changed")
    assert "Team order reversed" in schedule.inner_text()
    assert "V vs H" in schedule.locator("section").first.inner_text()
    assert "H vs V" in schedule.locator("section").last.inner_text()
    assert schedule.evaluate("el=>el.scrollWidth<=el.clientWidth")
    schedule.get_by_role("button", name="Close").press("Enter")
    expect(reverse).to_be_focused()

    page.fill("#laterQuery", "oLd")
    assert rows.count() == 1
    assert "Away team differs · Kickoff changed" in rows.inner_text()
    moved = page.get_by_role("button", name="Compare schedules for event 3", exact=True)
    moved.press("Enter")
    assert "OLD vs H" in schedule.locator("section").first.inner_text()
    assert "12:00:00 UTC" in schedule.locator("section").first.inner_text()
    assert "12:00:00.000001 UTC" in schedule.locator("section").last.inner_text()
    assert "Week 0" in schedule.inner_text() and "without a grade" in schedule.inner_text()
    page.keyboard.press("Escape")
    expect(moved).to_be_focused()
    assert select.input_value() == "revised" and page.input_value("#laterQuery") == "oLd"

    # A stale event target must not open the other revised matchup.
    moved.evaluate("b=>{b.dataset.scheduleEvent='2'; b.click(); b.dataset.scheduleEvent='3'}")
    assert not schedule.count()
    # Keep the rendered button but change one side of its evidence.
    for change in (
        'd.forward.audit[2].away="OTHER"',
        'd.weeklyV1[1][2]="NEW"',
        'd.forward.audit[2].time=d.audit.end.replace("12:", "11:")',
        'd.weeklyV1[1][4]=d.notebookChecks["3"].time=d.weeklyV1[1][4].replace("001+", "002+")',
        'd.notebookChecks["3"].updated=data.built',
        'd.audit.inventory.weeks[0].updated=d.audit.starts[0].weeklyAt=data.built;'
        'for(const id of ["1","3","5"]){d.notebookChecks[id].updated=data.built;'
        'd.forward.audit.find(r=>r.id===id).weeklyAt=data.built}',
        'd.weeklyV1[0][0]="3"',
        'delete d.forward',
    ):
        page.evaluate("() => {" + change + "}")
        moved.press("Enter")
        assert not schedule.count(), change
        page.evaluate("d=JSON.parse(window.originalLater)[0]")
    page.fill("#laterQuery", "kickoff changed")
    page.select_option("#laterFreshness", "recent")
    moved.press("Enter")
    page.clock.fast_forward(30000)
    page.keyboard.press("Escape")
    expect(page.locator("#laterFreshness")).to_be_focused()
    assert not rows.count() and select.input_value() == "revised"
    page.fill("#laterQuery", "")
    select.select_option("exact")
    board.select_option("Matched")
    page.select_option("#laterWeek", "0")
    page.select_option("#laterDate", "2026-10-08")
    page.fill("#laterQuery", "VisItors")
    page.select_option("#laterTiming", "soon")
    page.select_option("#laterFreshness", "recent")
    assert not rows.count()
    page.clock.fast_forward(30000)
    assert not rows.count()
    page.select_option("#laterFreshness", "old")
    assert "Exact matchup" in rows.inner_text()
    assert page.inner_text("#laterCount") == "1 of 5 games"
    compare = rows.locator("button")
    compare.press("Enter")
    page.keyboard.press("Escape")
    page.locator("#listingHistory").wait_for(state="detached")
    expect(compare).to_be_focused()
    assert select.input_value() == "exact"
    expect(select.locator("option")).to_have_text(expected)
    assert page.input_value("#laterQuery") == "VisItors"
    page.locator("#browseSoon").press("Enter")
    assert board.input_value() == "" and select.input_value() == "" and rows.count() == 2
    select.select_option("revised")
    page.locator("#clearLater").press("Enter")
    assert select.input_value() == "" and rows.count() == 5
    select.select_option("exact")
    page.click("#weekInventory summary")
    page.locator('[data-later-week="2"]').press("Enter")
    assert select.input_value() == "" and rows.count() == 3
    assert page.evaluate("window.originalLater===JSON.stringify([d,notes,query])")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    for change in (
        'd.forward.audit[0].id="1"', 'd.weeklyV1[0][0]="1"',
        'd.forward.audit[0].weeklyAt=data.built', 'delete d.forward',
    ):
        page.evaluate("""() => {
          d=JSON.parse(window.originalLater)[0];
          """ + change + """;
          render();
        }""")
        page.locator("#laterStarts > summary").press("Enter")
        expect(rows).to_have_count(5)
        assert not select.count(), change
        assert "Exact matchup" not in page.inner_text("#laterRows")
    for change in (
        'd.games[0].time=d.games[0].time.replace("001+", "002+")',
        'd.games[0].id="999"',
        'd.games[0].codes.reverse()',
        'd.games[0].weeklyAt=data.built',
        'd.audit.excludedBoard[0].id="1"',
        'd.audit.excludedBoard[0].id="4"',
        'd.conflicts=3',
        'delete d.audit.excludedBoard',
    ):
        page.evaluate("() => {d=JSON.parse(window.originalLater)[0];" + change + ";render()}")
        page.locator("#laterStarts > summary").press("Enter")
        expect(rows).to_have_count(5)
        assert not board.count(), change
        assert "Board coverage unavailable" in page.inner_text("#laterStarts")
    page.close()
    assert not errors, errors


def pending_file_plans(browser, url, width):
    """A projected file age must not count as an observed warning."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.click("[data-league=cfb]")
    page.evaluate("""() => {
      const cutoff="2026-09-30T12:00:00+00:00";
      const limit="2026-10-02T12:00:00+00:00";
      const after="2026-10-02T12:00:00.000001+00:00";
      const audit=["1","10","2","3","4","5"].map(id=>({
        id,away:"V",home:"H",time:id==="2"?limit:after,
        weeklyAt:id==="1"?cutoff:id==="3"?null:data.built,
        status:["4","5"].includes(id)?"Schedule changed":"Pending",
        overdue:false,archive:"No score",outcome:null,reason:"Synthetic fixture"
      }));
      d.weeklyV1=audit.filter(r=>r.weeklyAt).map(r=>[
        r.id,r.id==="1"?0:1,r.id==="4"?"X":"V","H",r.id==="5"?limit:r.time,null]);
      d.forward={generated:cutoff,cutoff,snapshotDigest:"a".repeat(64),
        audit,size:6,graded:0,counts:{Pending:4,"Schedule changed":2}};
      d.evaluation={finals:0,evaluations:[],point:[],revisions:[],omitted:{},logChecks:{}};
      const weeks=[0,1].map(week=>({week,updated:week?data.built:cutoff,
        games:week?4:1,missing:week?4:1,verified:0,unverified:0,overdue:0,undated:0}));
      d.audit={starts:[],weeklyCount:5,verified:0,expected:0,matched:0,
        absent:0,withheld:0,onlyBoard:0,end:"2026-10-08T12:00:00+00:00",
        overdue:0,undated:0,gaps:[],inventory:{weeks,gaps:[],unlisted:[]}};
      window.beforePlans=JSON.stringify([d,notes,query]);
      configure();
    }""")
    page.click("nav [data-page=Performance]")
    summary = page.locator("#pendingPlan")
    assert summary.count() == 1 and "2 pending games" in summary.inner_text()
    assert "2026-10-01 12:00:00 UTC" in summary.inner_text()
    assert "1 of 4" in page.inner_text("#pendingRecheck")
    page.locator("#forwardAudit > summary").press("Enter")
    status = page.locator("#auditFilter")
    rows = page.locator("#auditRows tbody tr")
    status.select_option("planRefresh")
    assert rows.count() == 2
    assert rows.first.locator("[data-pending-id]").get_attribute("data-pending-id") == "1"
    assert "Event 10" in rows.last.inner_text()
    assert "2026-10-02 12:00:00.000001 UTC" in rows.last.inner_text()
    page.fill("#auditQuery", "Event 1")
    assert rows.count() == 1
    page.clock.fast_forward(1)
    page.evaluate("window.dispatchEvent(new Event('pageshow'))")
    assert not rows.count() and "hidden by filters" in page.inner_text("#auditCount")
    expect(page.locator("#auditQuery")).to_be_focused()
    assert "1 pending game" in summary.inner_text()
    assert "2026-10-02 12:00:00 UTC" in summary.inner_text()
    assert "2 of 4" in page.inner_text("#pendingRecheck")
    status.select_option("recheckOld")
    assert "Weekly file over 24 hours old" in rows.inner_text()
    page.fill("#auditQuery", "")
    status.select_option("planRefresh")
    page.clock.fast_forward(24 * HOUR - 1)
    assert "Event 10" in rows.inner_text()
    page.locator("#auditRows .scroll").focus()
    page.clock.fast_forward(1)
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    assert not rows.count() and summary.is_hidden()
    expect(status).to_be_focused()
    page.evaluate("Date.now=()=>0; updateTimes()")
    assert rows.count() == 2 and "2 pending games" in summary.inner_text()
    assert page.evaluate("window.beforePlans===JSON.stringify([d,notes,query])")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    for change in ('d.weeklyV1[1][0]="1"', 'delete d.audit.inventory',
                   'd.forward.audit[1].weeklyAt=data.built.replace("12:", "11:")'):
        page.evaluate("() => { d=JSON.parse(window.beforePlans)[0]; " + change + "; render() }")
        assert not summary.count() and not status.locator('[value="planRefresh"]').count()
        assert "1 of 4" in page.inner_text("#pendingRecheck")
    page.close()
    assert not errors, errors


def frozen_score_checks(browser, url, width):
    """A device reminder never changes a frozen disposition or a build-time gap."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.click("[data-league=cfb]")
    page.evaluate("""() => {
      const first="2026-10-01T11:00:00+00:00";
      const second="2026-10-01T11:00:00.000001+00:00";
      const early="2026-10-01T06:00:00+00:00";
      const later="2026-10-01T13:00:00+00:00";
      const cutoff="2026-09-30T12:00:00+00:00";
      const audit=["1","10","2","3","4","5","6"].map(id=>({
        id,away:"V",home:"H",time:({"10":second,"2":later,"3":early})[id] || first,
        weeklyAt:id==="4"?null:data.built,overdue:id==="3",archive:"No score",
        status:id==="2"?"Pending":id==="5"?"Schedule changed":"Unverified",
        outcome:null,reason:"Synthetic fixture"
      }));
      d.weeklyV1=audit.filter(r=>r.weeklyAt).map(r=>
        [r.id,0,r.id==="5"?"X":"V","H",r.time,r.id==="6"?"unverified":null]);
      d.weeklyV1.push(["7",0,"X","Y",first,null]);
      d.forward={generated:cutoff,cutoff,snapshotDigest:"a".repeat(64),
        audit,size:7,graded:0,counts:{Pending:1,Unverified:5,"Schedule changed":1}};
      d.evaluation={finals:1,evaluations:[],point:[],revisions:[],omitted:{},logChecks:{}};
      d.audit={starts:[],weeklyCount:7,verified:0,expected:0,matched:0,
        absent:0,withheld:0,onlyBoard:0,end:"2026-10-08T12:00:00+00:00",overdue:1,undated:0,gaps:[],
        inventory:{weeks:[{week:0,games:7,verified:0,missing:6,unverified:1,
          overdue:1,undated:0,updated:data.built}],gaps:[],unlisted:[]}};
      window.originalChecks=JSON.stringify([d,notes,query]);
      configure();
    }""")
    page.click("nav [data-page=Performance]")
    page.locator("#forwardAudit summary").first.press("Enter")
    summary = page.locator("#auditScoreChecks")
    rows = page.locator("#auditRows tbody tr")
    assert "17:00:00 UTC" in summary.inner_text()
    assert "3 games across 3 deadlines" in summary.inner_text()
    page.select_option("#auditFilter", "scoreDay")
    assert rows.count() == 3
    assert "17:00:00 UTC" in rows.first.inner_text()
    assert "17:00:00.000001 UTC" in rows.nth(1).inner_text()
    assert "19:00:00 UTC" in rows.last.inner_text()
    page.select_option("#auditFilter", "scoreDue")
    assert not rows.count()
    page.clock.fast_forward(5 * HOUR)
    assert rows.count() == 1 and "Event 1" in rows.inner_text()
    assert "17:00:00.000001 UTC" in summary.inner_text()
    detail = rows.first.locator("details summary")
    detail.press("Enter")
    page.clock.fast_forward(1)
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    assert rows.count() == 2 and "Event 10" in rows.last.inner_text()
    expect(detail).to_be_focused()
    assert rows.first.locator("details").evaluate("x=>x.open")
    page.fill("#auditQuery", "Event 2")
    assert "hidden by filters" in page.inner_text("#auditCount")
    page.clock.fast_forward(2 * HOUR)
    assert "3" in summary.inner_text()
    assert "Pending" in rows.inner_text() and "19:00:00 UTC" in rows.inner_text()
    page.fill("#auditQuery", "")
    assert rows.count() == 3
    page.select_option("#auditTiming", "After kickoff")
    assert rows.count() == 2
    page.select_option("#auditFilter", "overdue")
    assert "Event 3" in rows.inner_text() and "Score missing" in rows.inner_text()
    assert page.evaluate("window.originalChecks===JSON.stringify([d,notes,query])")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    # Only exact, newly due reminders lead to the frozen audit. IDs 1
    # and 10 overlap, and a later clock tick must keep the focused button.
    page.click("nav [data-page=Health]")
    page.evaluate("Date.now=()=>Date.parse(data.built)+5*3600000; updateTimes()")
    page.locator("#scoreChecks summary").press("Enter")
    group = page.locator("#scoreFrozen")
    group.select_option("exact")
    buttons = page.locator("#scoreChecks [data-score-event]")
    assert buttons.count() == 1
    first = page.get_by_role("button", name="Review forecast for event 1", exact=True)
    first.focus()
    page.evaluate("Date.now=()=>Date.parse(data.built)+5*3600000+1; updateTimes()")
    expect(first).to_be_focused()
    assert buttons.count() == 2
    search = page.get_by_role("searchbox", name="Search score reminders")
    shown = page.locator("#scoreChecks li:visible")
    status = page.locator("#scoreCheckCount")
    search.fill("1")
    assert shown.count() == 2
    search.fill("  eVeNt  1 ")
    assert shown.count() == 1 and first.is_visible()
    assert "Exact matchup (2)" in group.inner_text()
    page.select_option("#scoreTiming", "After kickoff")
    page.select_option("#scoreArchive", "Status unavailable")
    first.press("Enter")
    assert page.input_value("#auditQuery") == "Event 1"
    assert rows.count() == 1 and "Unverified" in rows.inner_text()
    assert "Recheck score" in rows.inner_text()
    expect(page.locator("#auditRows .scroll")).to_be_focused()
    back = page.get_by_role("button", name="Back to score reminders")
    page.fill("#auditQuery", "Event 10")
    page.evaluate("Date.now=()=>Date.parse(data.built)+7*3600000; updateTimes()")
    back.press("Enter")
    expect(first).to_be_focused()
    assert group.input_value() == "exact" and buttons.count() == 3
    assert search.input_value() == "  eVeNt  1 " and shown.count() == 1
    assert "1 of 5" in status.inner_text()
    assert page.input_value("#scoreTiming") == "After kickoff"
    assert page.input_value("#scoreArchive") == "Status unavailable"
    page.select_option("#scoreTiming", "")
    search.fill("Event 5")
    assert not shown.count() and "hidden" in status.inner_text()
    group.select_option("revised")
    assert shown.count() == 1
    for term in ("v", "X", "away team differs"):
        search.fill(term)
        assert shown.count() == 1
    search.fill("Event V")
    assert not shown.count() and "No reminder" in status.inner_text()
    page.get_by_role("button", name="Clear reminder search").press("Enter")
    expect(search).to_be_focused()
    assert search.input_value() == "" and group.input_value() == "revised"
    for label in ("revised", "outside"):
        group.select_option(label)
        assert page.locator("#scoreChecks li:visible").count() == 1
        assert not page.locator("#scoreChecks [data-score-event]:visible").count()
        assert page.locator("#scoreChecks li button:visible").count() == int(label == "revised")
    group.select_option("")
    pending = page.get_by_role("button", name="Review forecast for event 2", exact=True)
    pending.press("Enter")
    assert "Pending" in rows.inner_text() and rows.count() == 1
    back.press("Enter")
    expect(pending).to_be_focused()
    assert group.input_value() == ""
    # A changed weekly record cannot reuse an old shortcut.
    page.evaluate('d.weeklyV1[0][2]="NEW"')
    first.press("Enter")
    assert not back.count()
    assert "could not be confirmed" in page.inner_text("#scoreCheckCount")
    page.evaluate('d.weeklyV1[0][2]="V"')
    pending.press("Enter")
    page.evaluate("Date.now=()=>Date.parse(data.built)+5*3600000; updateTimes()")
    back.press("Enter")
    expect(group).to_be_focused()
    first.press("Enter")
    page.evaluate("Date.now=()=>Date.parse(data.built); updateTimes()")
    back.press("Enter")
    expect(page.locator("#nextScoreCheck")).to_be_focused()
    assert page.locator("#scoreChecks").is_hidden()
    assert page.evaluate("window.originalChecks===JSON.stringify([d,notes,query])")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.click("nav [data-page=Performance]")
    assert not back.count()
    # Keep reminders active even when no game has Pending status.
    page.evaluate("""() => {
      Date.now=()=>Date.parse(data.built)+7*3600000;
      d.forward.audit.splice(2,1); d.forward.size--;
      delete d.forward.counts.Pending;
      render();
    }""")
    assert not page.locator("#pendingRecheck").count()
    page.locator("#forwardAudit summary").first.press("Enter")
    page.select_option("#auditFilter", "scoreDue")
    assert rows.count() == 2
    page.evaluate("Date.now=()=>Date.parse(data.built); updateTimes()")
    assert not rows.count()
    page.evaluate('d.weeklyV1[1][0]="1"; render()')
    assert not summary.count() and not page.locator('#auditFilter [value="scoreDue"]').count()
    page.close()
    assert not errors, errors


def frozen_reminders(browser, url, width):
    """Only a unique, unchanged weekly matchup can identify a frozen reminder."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.click("[data-league=cfb]")
    page.evaluate("""() => {
      const first = "2026-10-01T11:00:00+00:00";
      const later = "2026-10-01T13:00:00+00:00";
      const cutoff = "2026-09-30T12:00:00+00:00";
      d.weeklyV1 = [
        ["1",0,"V","H",first,null], ["2",0,"H","V",first,null],
        ["3",0,"V","H",first,null], ["4",0,"V","H",first,null],
        ["5",0,"V","H",later,null]
      ];
      const audit = ["1","2","3","5"].map(id => ({
        id, away:"V", home:"H", weeklyAt:data.built, overdue:false,
        time:id==="5"?later:id==="3"?"2026-10-01T11:00:00.000001+00:00":first,
        status:id==="5"?"Pending":id==="1"?"Unverified":"Schedule changed",
        reason:"Synthetic fixture"
      }));
      d.forward={generated:cutoff, cutoff, snapshotDigest:"a".repeat(64),
        audit, size:4, graded:0, counts:{Pending:1,Unverified:1,"Schedule changed":2}};
      d.evaluation.finals=0;
      d.audit={starts:[],weeklyCount:5,verified:0,expected:0,matched:0,
        absent:0,withheld:0,onlyBoard:0,end:data.built,overdue:0,undated:0,gaps:[]};
      window.savedChecks=JSON.stringify([d,notes]);
      configure();
    }""")
    page.click("nav [data-page=Health]")
    page.locator("#earlyScoreChecks summary").press("Enter")
    early = page.locator("#earlyScoreChecks li")
    assert [item.split(" · ")[-1] for item in early.all_text_contents()] == [
        "Exact matchup", "Revised matchup", "Revised matchup", "Outside sample",
    ]
    page.select_option("#earlyScoreFrozen", "exact")
    assert page.locator("#earlyScoreChecks li:visible").count() == 1
    page.clock.fast_forward(HOUR)
    assert page.locator("#earlyScoreChecks li:visible").count() == 2
    assert early.count() == 5 and " · 5 · " in early.last.inner_text()
    assert not page.locator("#scoreChecks li").count()
    page.clock.fast_forward(4 * HOUR)
    assert early.count() == 1 and " · 5 · " in early.inner_text()
    page.locator("#scoreChecks summary").press("Enter")
    select = page.get_by_role("combobox", name="Frozen matchup", exact=True)
    items = page.locator("#scoreChecks li:visible")
    assert select.locator("option").all_text_contents() == [
        "All reminders (4)",
        "Exact matchup (1)",
        "Revised matchup (2)",
        "Outside sample (1)",
    ]
    select.select_option("revised")
    assert items.count() == 2
    assert " · 2 · " in items.first.inner_text() and " · 3 · " in items.last.inner_text()
    select.select_option("outside")
    assert " · 4 · " in items.inner_text()
    select.select_option("exact")
    assert " · 1 · " in items.inner_text()
    assert "Exact matchup" in items.inner_text()
    # A legacy review without weekly inventory cannot confirm a shortcut.
    assert not page.locator("#scoreChecks li button").count()
    select.focus()
    page.clock.fast_forward(2 * HOUR)
    expect(select).to_be_focused()
    assert items.count() == 2 and " · 5 · " in items.last.inner_text()
    assert "2 of 5" in page.inner_text("#scoreCheckCount")
    search = page.locator("#scoreQuery")
    search.fill("Event 5")
    page.evaluate("Date.now=()=>Date.parse(data.built)+5*3600000; updateTimes()")
    assert not items.count()
    page.evaluate("Date.now=()=>Date.parse(data.built)+7*3600000; updateTimes()")
    expect(search).to_be_focused()
    assert items.count() == 1 and " · 5 · " in items.inner_text()
    search.fill("")
    assert "Recheck 5 games" in page.inner_text("#scoreReminder")
    assert page.evaluate("window.savedChecks===JSON.stringify([d,notes])")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.evaluate("Date.now=()=>Date.parse(data.built); updateTimes()")
    expect(page.locator("#nextScoreCheck")).to_be_focused()
    assert page.locator("#scoreChecks").is_hidden()
    # An inventory backs both file timestamps and schedule comparisons.
    page.evaluate("""() => {
      d.audit.end="2026-10-08T12:00:00+00:00";
      d.audit.inventory={weeks:[{week:0,games:5,verified:0,missing:5,unverified:0,
        overdue:0,undated:0,updated:data.built}],gaps:[],unlisted:[]};
      window.withInventory=JSON.stringify([d,notes,localStorage]);
      Date.now=()=>Date.parse(data.built)+5*3600000;
      render();
    }""")
    page.locator("#scoreChecks summary").press("Enter")
    select.select_option("revised")
    reverse = page.get_by_role("button", name="Compare schedules for event 2", exact=True)
    moved = page.get_by_role("button", name="Compare schedules for event 3", exact=True)
    modal = page.get_by_role("dialog", name="Schedule changed")
    assert items.locator("button").count() == 2
    assert "Team order reversed" in items.first.inner_text()
    reverse.press("Enter")
    assert "V vs H" in modal.locator("section").first.inner_text()
    assert "H vs V" in modal.locator("section").last.inner_text()
    assert "without a grade" in modal.inner_text()
    assert modal.evaluate("el=>el.scrollWidth<=el.clientWidth")
    # Another reminder replaces the list while the dialog has focus.
    page.evaluate("Date.now=()=>Date.parse(data.built)+7*3600000; updateTimes()")
    page.keyboard.press("Escape")
    expect(reverse).to_be_focused()
    assert select.input_value() == "revised"
    moved.press("Enter")
    assert "11:00:00.000001 UTC" in modal.locator("section").first.inner_text()
    assert "11:00:00 UTC" in modal.locator("section").last.inner_text()
    modal.get_by_role("button", name="Close").press("Enter")
    expect(moved).to_be_focused()
    # Both changes still describe a revision but invalidate the saved comparison.
    for field, replacement, original in (
        ("d.forward.audit[2].away", "OLD", "V"),
        ("d.weeklyV1[2][2]", "NEW", "V"),
    ):
        page.evaluate(f'{field}="{replacement}"')
        moved.press("Enter")
        assert not modal.count()
        assert "could not be confirmed" in page.inner_text("#scoreCheckCount")
        page.evaluate(f'{field}="{original}"')
    moved.press("Enter")
    page.evaluate("Date.now=()=>Date.parse(data.built); updateTimes()")
    page.keyboard.press("Escape")
    expect(page.locator("#nextScoreCheck")).to_be_focused()
    assert page.evaluate("window.withInventory===JSON.stringify([d,notes,localStorage])")
    # Reject duplicate IDs on either side without dropping weekly reminders.
    for duplicate_roster in (True, False):
        page.evaluate("""change => {
          d=JSON.parse(window.savedChecks)[0];
          if (change) d.forward.audit[1].id="1";
          else d.weeklyV1[1][0]="1";
          Date.now=()=>Date.parse(data.built)+7*3600000;
          render();
        }""", duplicate_roster)
        page.locator("#scoreChecks summary").press("Enter")
        assert page.locator("#scoreFrozen").is_hidden()
        assert items.count() == 5
        assert "could not be validated" in page.inner_text("#scoreChecks")
        assert "Exact matchup" not in page.inner_text("#scoreChecks")
        search.fill("Event 1")
        assert items.count() == (1 if duplicate_roster else 2)
        assert "could not be validated" in page.inner_text("#scoreChecks")
    page.close()
    assert not errors, errors


def exercise(browser, url, width):
    errors = []
    page = open_review(browser, url, width, errors)
    panel = page.locator("#gameContext summary")
    counts = page.locator("#injuryCounts table")
    panel.click()
    assert "0.0 mph" in page.inner_text("#windStatus")
    assert counts.locator("tbody td").all_text_contents() == [
        "0",
        "1",
        "2",
        "—",
        "—",
        "—",
    ]
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.click("#entry summary")
    page.fill("#chance", "52.5")
    page.fill("#note", "Keep this draft")
    page.evaluate("document.querySelector('#note').setSelectionRange(2, 5)")

    page.clock.fast_forward(6 * HOUR)
    assert "0.0 mph" in page.inner_text("#windStatus")
    page.clock.fast_forward(30000)
    assert "over six hours" in page.inner_text("#windStatus")
    assert "mph" not in page.inner_text("#windStatus")
    page.clock.fast_forward(18 * HOUR - 30000)
    assert counts.count() == 1
    page.clock.fast_forward(1)
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    assert counts.count() == 0
    assert "over 24 hours" in page.inner_text("#injuryStatus")
    assert page.evaluate("""() => {
      const note = document.querySelector('#note');
      return document.activeElement === note && note.selectionStart === 2 &&
        note.selectionEnd === 5 && document.querySelector('#gameContext').open &&
        document.querySelector('#entry').open && dirty;
    }""")
    assert page.input_value("#note") == "Keep this draft"
    assert page.input_value("#chance") == "52.5"
    page.close()

    # A different tab begins with fresh sources. Kickoff precedes both age limits.
    page = open_review(browser, url, width, errors)
    page.click("[data-game=LATER]")
    page.click("#gameContext summary")
    assert "at least seven days" in page.inner_text("#injuryStatus")
    assert "No forecast" in page.inner_text("#windStatus")
    page.click("[data-game=SOON]")
    page.click("#gameContext summary")
    assert "12.0 mph" in page.inner_text("#windStatus")
    page.focus("#injuryCounts .scroll")
    page.clock.fast_forward(HOUR)
    assert page.locator("#injuryCounts table").count() == 0
    assert page.evaluate(
        "document.activeElement === document.querySelector('#gameContext summary')"
    )
    assert "start has passed" in page.inner_text("#windStatus")
    assert "start has passed" in page.inner_text("#injuryStatus")
    page.click("[data-league=cfb]")
    page.click("#gameContext summary")
    assert "No injury report" in page.inner_text("#injuryStatus")
    page.close()

    # Source ages can differ. Reopening or restoring must not wait for the timer.
    page = open_review(browser, url, width, errors)
    page.evaluate("""() => {
      d.reportTime = new Date(Date.parse(data.built) - 86400001).toISOString();
      window.dispatchEvent(new Event("pageshow"));
    }""")
    assert not page.locator("#injuryCounts table").count()
    assert "0.0 mph" in page.text_content("#windStatus")
    page.evaluate("""() => {
      d.generated = new Date(Date.parse(data.built) - 21600001).toISOString();
      d.reportTime = data.built;
      d.injuries = {};
    }""")
    page.click("#gameContext summary")
    expect(page.locator("#windStatus")).to_contain_text("over six hours")
    assert "either team" in page.inner_text("#injuryStatus")
    assert not page.locator("#injuryCounts table").count()
    page.close()
    assert not errors, errors


def filter_impact(browser, url, width):
    errors = []
    page = open_review(browser, url, width, errors)
    # The last two starts straddle midnight Eastern. One game below the
    # score floor is recent enough to displace an older qualifying game.
    scores = [(0, 40), (8, 4), (6, 4), (5, 5), (8, 2), (4, 6), (0, 8), (10, 0), (0, 50)]
    rows = [
        [f"2026-09-{i:02}T16:00:00Z", "Hosts", a, b]
        for i, (a, b) in enumerate(scores, 1)
    ]
    rows[-2][0] = "2026-09-09T03:59:59Z"
    rows[-1][0] = "2026-09-09T04:00:00Z"
    page.evaluate("""rows => {
      d.history.Visitors = rows.slice().reverse();
      d.history.Hosts = rows.map(([time, , a, b]) => [time, "Visitors", b, a]);
      window.originalHistory=JSON.stringify(d.history);
    }""", rows)
    page.click("nav [data-page=Lab]")
    page.select_option("#first", "Visitors")
    page.select_option("#second", "Hosts")
    page.fill("#cut", "2026-09-08")

    def minimum(points):
        page.fill("#minimum", str(points))
        page.locator("#minimum").blur()

    minimum(10)
    summaries = page.locator("#log .filterImpact > summary")
    assert summaries.count() == 2
    assert "5 of 8 games" in summaries.first.inner_text()
    assert "Mean margin from -3.5 to 3.2" in summaries.first.inner_text()
    assert "Mean margin from 3.5 to -3.2" in summaries.last.inner_text()
    summaries.first.press("Enter")
    impact = page.get_by_role("region", name="Visitors filter impact")
    assert [
        row.locator("td").all_inner_texts() for row in impact.locator("tbody tr").all()
    ] == [["8", "3", "-3.5"], ["7", "2", "-2.9"], ["5", "1", "3.2"]]
    assert page.locator("#meetings tbody tr").count() == 7
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert "Through Tue, Sep 8 ET" in impact.inner_text()
    groups = page.locator("#log .filterImpact").first.locator(".leftOut")
    assert groups.count() == 2
    assert "Below 10 combined points · 1 game · 1 loss" in groups.first.inner_text()
    assert "Outside last 5 qualifying games · 2 games · 1 loss" in groups.last.inner_text()
    for group in groups.all():
        group.locator("summary").press("Enter")
    low = page.get_by_role("region", name="Visitors below minimum score")
    older = page.get_by_role("region", name="Visitors outside sample limit")
    assert low.locator("tbody td").all_inner_texts() == ["Hosts", "0", "8", "8", "-8"]
    assert older.locator("tbody td").all_inner_texts() == [
        "Hosts", "8", "4", "12", "4", "Hosts", "0", "40", "40", "-40"
    ]
    older.focus()
    expect(older).to_be_focused()
    summaries.last.press("Enter")
    page.locator("#log .filterImpact").last.locator(".leftOut summary").last.press("Enter")
    reverse = page.get_by_role("region", name="Hosts outside sample limit")
    assert reverse.locator("tbody td:last-child").all_inner_texts() == ["-4", "40"]
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.click("#bookmark")
    saved = page.evaluate("JSON.stringify(notes)")
    page.locator("#fullHistory").press("Enter")
    expect(page.locator("#fullHistory")).to_be_focused()
    assert page.input_value("#cut") == "2026-09-08"
    assert page.input_value("#limit") == "999" and page.input_value("#minimum") == "0"
    assert page.locator("#meetings tbody tr").count() == 8
    assert not summaries.count() and not groups.count()
    page.click("#recall")
    assert page.input_value("#minimum") == "10"
    assert "5 of 8 games" in summaries.first.inner_text()
    minimum(0)
    assert "5 of 8 games" in summaries.first.inner_text()
    summaries.first.press("Enter")
    assert groups.count() == 1 and "Outside last 5" in groups.first.inner_text()
    assert impact.locator("tbody tr").count() == 2
    assert impact.locator("tbody tr").last.locator("td").all_inner_texts() == [
        "5", "2", "1.2"
    ]
    minimum(10)
    page.select_option("#limit", "10")
    assert "7 of 8 games" in summaries.first.inner_text()
    assert groups.count() == 1 and "Below 10" in groups.first.text_content()
    minimum(40)
    assert "One result cannot establish a trend" in page.inner_text("#log")
    minimum(41)
    assert "0 of 8 games" in summaries.first.inner_text()
    assert "No eligible results" in page.inner_text("#log")
    summaries.first.press("Enter")
    assert impact.locator("tbody tr").last.locator("td").last.inner_text() == "—"
    assert groups.count() == 1
    groups.first.locator("summary").press("Enter")
    assert low.locator("tbody tr").count() == 8
    assert low.locator("tbody th").first.inner_text() == "Tue, Sep 8"
    assert "50" not in low.inner_text()
    page.fill("#cut", "2026-08-31")
    assert not summaries.count()
    assert "No eligible results" in page.inner_text("#log")
    assert page.evaluate("JSON.stringify(notes)") == saved
    assert page.evaluate("window.originalHistory===JSON.stringify(d.history)")
    # Identical dates and opponents must not collapse separate results.
    page.evaluate("""() => {
      d.history.Visitors = [[0,0],[0,3],[3,3]].map(([a,b]) =>
        ["2026-08-31", "<img src=x>", a, b]);
      updateLab();
    }""")
    summaries.first.press("Enter")
    groups.first.locator("summary").press("Enter")
    assert "3 games · 1 loss" in groups.first.inner_text()
    assert low.locator("tbody td:last-child").all_inner_texts() == ["0", "-3", "0"]
    assert low.inner_text().count("<img src=x>") == 3
    assert not low.locator("img").count()
    page.close()
    assert not errors, errors


def weekly_only(browser, url, width):
    errors = []
    page = open_review(browser, url, width, errors)
    page.evaluate("""() => {
      d.history = {
        Visitors: [["2026-09-02T02:00:00Z", "Hosts", 7, 3]],
        Hosts: [["2026-09-02T02:00:00Z", "Visitors", 3, 7]]
      };
      const gap = {time:"2026-09-03T02:00:00+00:00", week:1, away:"V", home:"H",
        updated:data.built, archive:"No entry", final:true, pair:["Visitors","Hosts"],
        reason:"Archive entry missing"};
      d.audit = {starts:[], expected:0, onlyBoard:0, overdue:1, gaps:[
        {...gap, time:"2026-09-03T05:00:00+00:00", reason:"Score conflict", archive:"Score recorded"},
        {...gap, pair:null, reason:"Unresolved teams"},
        {...gap, pair:["Visitors B","Alternate"], reason:"Other game"},
        {...gap, final:false, updated:"2026-09-02T00:00:00+00:00", reason:"Weekly file predates kickoff"},
        gap
      ]};
      d.weeklyListings = [{
        id: "MISSING", codes: ["XYZ", "ZZZ"], away: "Visitors", home: "Hosts",
        time: "2026-10-04T12:00:00Z", weeklyAt: data.built, scheduleOnly: true
      }];
      configure();
    }""")
    assert page.locator("[data-game]").count() == 3
    assert page.locator("[data-weekly-game]").count() == 1
    page.fill("#search", "xyz")
    assert not page.locator("[data-game]").count()
    assert "Schedule only" in page.inner_text("#match")
    page.fill("#search", "")
    page.select_option("#date", "2026-10-04")
    assert not page.locator("[data-game]").count()
    page.click("[data-weekly-game]")
    assert page.evaluate("document.activeElement.id === 'match'")
    assert not page.locator("#gameContext, #save, #entry, #chance").count()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.clock.fast_forward(25 * HOUR)
    assert "over 24 hours" in page.inner_text("#match")
    page.clock.fast_forward(47 * HOUR)
    assert "result unknown" in page.inner_text("#match")
    page.click("#weeklyLab")
    assert page.input_value("#first") == "Visitors"
    assert page.input_value("#second") == "Hosts"
    meetings = page.locator("#meetings tbody tr")
    assert meetings.count() == 1
    assert meetings.locator("td").all_inner_texts() == ["7", "3"]
    page.select_option("#first", "Hosts")
    assert not page.locator("#meetings").count()
    page.select_option("#second", "Visitors")
    assert meetings.locator("td").all_inner_texts() == ["3", "7"]
    page.fill("#cut", "2026-08-31")
    assert not meetings.count()
    page.fill("#cut", "2026-09-01")
    assert meetings.count() == 1
    page.fill("#cut", "2026-09-30")
    page.fill("#minimum", "10")
    page.locator("#minimum").blur()
    assert meetings.count() == 1
    for team in ["Visitors", "Hosts"]:
        assert page.get_by_role("region", name=team + " game history").count() == 1
    assert "Unverified finals excluded · 2" in page.inner_text("#log")
    for team in ["Visitors", "Hosts"]:
        summary = page.get_by_text(
            team + " · Unverified finals excluded · 2", exact=False
        )
        summary.focus()
        page.keyboard.press("Enter")
        region = page.get_by_role("region", name=team + " result gaps")
        assert region.locator("tbody tr").count() == 3
        for label in [
            "Score conflict",
            "Score recorded",
            "Weekly file predates kickoff",
            "Archive entry missing",
        ]:
            assert label in region.inner_text()
        assert "Other game" not in region.inner_text()
        assert "Unresolved teams" not in region.inner_text()
        assert "Overdue · 1" in summary.inner_text()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.fill("#cut", "2026-09-02")
    assert "Unverified finals excluded · 1" in page.inner_text("#log")
    page.fill("#minimum", "50")
    page.locator("#minimum").blur()
    assert "No verified meetings" in page.inner_text("#meetings")
    assert "No eligible results" in page.inner_text("#log")
    excluded = page.locator(".filterImpact").first
    assert "0 of 1 game" in excluded.locator(":scope > summary").inner_text()
    excluded.locator(":scope > summary").press("Enter")
    excluded.locator(".leftOut summary").press("Enter")
    assert excluded.locator(".leftOut tbody td").all_inner_texts() == [
        "Visitors", "3", "7", "10", "-4"
    ]
    assert "Unverified finals excluded · 1" in page.inner_text("#log")
    page.locator("#log .teamGaps summary").first.click()
    assert "Score conflict" not in page.inner_text("#log")
    assert "Archive entry missing" in page.inner_text("#log")
    page.fill("#cut", "2026-09-01")
    assert not page.locator("#log .teamGaps").count()
    assert "Unverified finals excluded" not in page.inner_text("#log")
    page.click("nav [data-page=Saved]")
    assert not page.locator("[data-weekly-game]").count()
    assert page.evaluate("Object.keys(notes).length === 0")
    page.click("nav [data-page=Board]")
    page.click("[data-game=FIRST]")
    assert page.locator("#chance").count() == 1
    page.get_by_text("Recent results", exact=True).click()
    assert "Unverified finals excluded · 2" in page.inner_text("#match")
    assert "archive" in page.inner_text("#match")
    page.locator("#match .teamGaps summary").first.click()
    assert "Score conflict" in page.inner_text("#match")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.evaluate("() => { d.games = []; configure(); }")
    assert page.locator("#weeklyLab").count() == 1
    page.evaluate("""() => {
      d.audit.gaps[1].away = "UNK";
      d.audit.gaps[2].pair[1] = "<img src=x onerror=alert(1)>";
      document.querySelector("#view").innerHTML = resultSummary(d.audit);
    }""")
    page.click("#resultGaps summary")
    page.fill("#gapTeam", "  HoSTS  ")
    assert page.locator("#gapRows tbody tr").count() == 3
    assert "Visitors vs Hosts" in page.inner_text("#gapRows")
    page.select_option("#gapReason", "Score conflict")
    assert page.locator("#gapRows tbody tr").count() == 1
    page.select_option("#gapReason", "")
    page.fill("#gapTeam", "UNK")
    assert "Unresolved teams" in page.inner_text("#gapRows")
    page.fill("#gapTeam", "Visitors B")
    assert "Other game" in page.inner_text("#gapRows")
    assert not page.locator("#gapRows img").count()
    page.close()
    assert not errors, errors


def frozen_gaps(browser, url, width):
    """Search the whole season for frozen matchups, including later pages."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.click("[data-league=cfb]")
    page.evaluate("""() => {
      const time="2026-10-01T06:00:00+00:00";
      const cutoff="2026-09-29T12:00:00+00:00";
      const updated=data.built;
      const gaps=Array.from({length:56}, (_,i)=>({
        id:String(i+1), week:0, away:"V", home:"H", time, updated,
        final:i===55, archive:"No score", reason:"Archive score missing"
      }));
      for (const g of gaps.slice(0,50)) g.missingKeySide="away";
      gaps[50].missingKeySide="home";
      gaps[51].missingKeySide="both";
      d.weeklyV1=gaps.map(g=>[g.id,g.week,g.away,g.home,time,g.final?"unverified":null]);
      d.notebookChecks=Object.fromEntries(gaps.map(g=>[g.id,{
        time,updated,overdue:!g.final,archive:g.archive
      }]));
      const weeks=[{week:0,updated,games:56,missing:55,overdue:55,
        lastStart:time,verified:0,unverified:1,undated:0}];
      d.audit={starts:[],weeklyCount:56,verified:0,expected:0,matched:0,
        absent:0,withheld:0,onlyBoard:0,end:data.built,overdue:55,undated:0,
        gaps,inventory:{weeks,gaps:[],unlisted:[],lastStart:time}};
      d.evaluation.finals=1;
      const audit=gaps.slice(52).map((g,i)=>({
        ...g, weeklyAt:updated, overdue:i===2,
        status:i<2?"Schedule changed":"Unverified",
        away:i===0?"H":i===1?"OLD":"V", home:i===0?"V":"H",
        time:i===1?"2026-10-01T06:00:00.000001+00:00":time
      }));
      d.forward={generated:cutoff,cutoff,snapshotDigest:"b".repeat(64),audit,
        size:4,graded:0,counts:{Unverified:2,"Schedule changed":2}};
      window.savedGapData=JSON.stringify([d,notes]);
      configure();
    }""")
    page.click("nav [data-page=Health]")
    page.locator("#resultGaps > summary").press("Enter")
    select = page.get_by_role("combobox", name="Frozen matchup in result gaps")
    rows = page.locator("#gapRows tbody tr")
    expect(rows).to_have_count(50)
    assert select.locator("option").all_text_contents() == [
        "All gaps (56)",
        "Exact matchup (2)",
        "Revised matchup (2)",
        "Outside sample (52)",
    ]
    keys = page.get_by_role("combobox", name="Weekly team keys")
    assert keys.count() == 1
    keys.select_option(label="Any missing key (52)")
    assert "52 of 56 games" in page.inner_text("#gapCount")
    assert "Missing team key · Away" in rows.first.inner_text()
    page.select_option("#gapPage", "50")
    assert "Missing team key · Home" in rows.first.inner_text()
    assert "Missing team keys · Both" in rows.last.inner_text()
    assert not rows.locator("[data-gap-event]").count()
    keys.select_option(label="Home only (1)")
    assert "Event 51" in rows.inner_text()
    keys.select_option(label="Both teams (1)")
    assert "Event 52" in rows.inner_text()
    keys.select_option(label="Away only (50)")
    select.select_option("outside")
    page.select_option("#gapWeek", "0")
    page.select_option("#gapTiming", "overdue")
    page.select_option("#gapArchive", "No score")
    page.select_option("#gapReason", "Archive score missing")
    page.fill("#gapTeam", "Event 1")
    assert rows.count() == 1 and "7 active filters" in page.inner_text("#gapActive")
    keys.select_option(label="No missing key flagged (4)")
    assert not rows.count()
    page.locator("#clearGaps").press("Enter")
    assert keys.input_value() == "" and page.input_value("#gapPage") == "0"
    assert "No active filters" in page.inner_text("#gapActive")
    page.select_option("#gapPage", "50")
    compare = page.get_by_role("button", name="Compare schedules for event 53", exact=True)
    compare.press("Enter")
    schedule = page.get_by_role("dialog", name="Schedule changed")
    assert "Team order reversed" in schedule.inner_text()
    assert "H vs V" in schedule.locator("section").first.inner_text()
    assert "V vs H" in schedule.locator("section").last.inner_text()
    assert schedule.evaluate("d=>d.scrollWidth<=d.clientWidth")
    page.keyboard.press("Escape")
    expect(compare).to_be_focused()
    assert page.input_value("#gapPage") == "50"
    select.select_option("revised")
    assert rows.count() == 2 and page.is_hidden("#gapPage")
    assert "Event 53" in rows.first.inner_text() and "Event 54" in rows.last.inner_text()
    assert not rows.locator("[data-gap-event]").count()
    assert rows.locator("[data-schedule-event]").count() == 2
    page.fill("#gapTeam", "Event OLD")
    assert not rows.count()
    page.fill("#gapTeam", "oLd")
    assert rows.count() == 1 and "Event 54" in rows.inner_text()
    page.select_option("#gapTiming", "overdue")
    second = rows.locator("[data-schedule-event]")
    second.press("Enter")
    assert "Away team differs · Kickoff changed" in schedule.inner_text()
    assert "06:00:00.000001 UTC" in schedule.locator("section").first.inner_text()
    assert "06:00:00 UTC" in schedule.locator("section").last.inner_text()
    assert "without a grade" in schedule.inner_text()
    schedule.get_by_role("button", name="Close").press("Enter")
    expect(second).to_be_focused()
    assert page.input_value("#gapTeam") == "oLd"
    assert select.input_value() == "revised" and page.input_value("#gapTiming") == "overdue"
    # A stale gap must not open a comparison by event ID alone.
    page.evaluate("d.audit.gaps[53].away='OTHER'")
    second.press("Enter")
    assert not schedule.count()
    page.evaluate("d.audit.gaps[53].away='V'")
    page.fill("#gapTeam", "reVERsed")
    assert rows.count() == 1 and "Event 53" in rows.inner_text()
    page.fill("#gapTeam", "")
    page.select_option("#gapTiming", "")
    select.select_option("exact")
    assert rows.count() == 2 and rows.locator("[data-gap-event]").count() == 2
    assert not rows.locator("[data-schedule-event]").count()
    page.select_option("#gapWeek", "0")
    page.select_option("#gapTiming", "overdue")
    page.select_option("#gapReason", "Archive score missing")
    page.select_option("#gapArchive", "No score")
    page.fill("#gapTeam", "Event 55")
    assert "Event 55" in rows.inner_text()
    assert "6 active filters" in page.inner_text("#gapActive")
    assert "Frozen sample · Exact matchup" in rows.inner_text()
    trigger = rows.locator("[data-gap-event]")
    trigger.press("Enter")
    modal = page.get_by_role("dialog", name="Weekly result gap")
    expect(modal).to_be_visible()
    page.keyboard.press("Escape")
    expect(trigger).to_be_focused()
    assert select.input_value() == "exact" and page.input_value("#gapTeam") == "Event 55"
    select.select_option("outside")
    assert not rows.count()
    keys.select_option("away")
    assert "Frozen matchup" in page.inner_text("#gapLookup")
    assert "Weekly team keys" in page.inner_text("#gapLookup")
    page.locator("#revealGap").press("Enter")
    assert "Event 55" in rows.inner_text()
    assert "5 active filters" in page.inner_text("#gapActive")
    page.locator("#clearGaps").press("Enter")
    assert select.input_value() == "" and rows.count() == 50
    select.select_option("outside")
    page.select_option("#gapPage", "50")
    assert rows.count() == 2 and "Event 52" in rows.last.inner_text()
    keys.select_option("away")
    page.click("#weekInventory summary")
    assert "52 games with missing team keys" in page.inner_text("#weekInventory > summary")
    shortcut = page.get_by_role("button", name="Missing team keys · 52 games in week 0")
    assert shortcut.count() == 1 and "Review 56" in page.inner_text("#weekInventory")
    page.select_option("#gapTiming", "Unverified final")
    page.select_option("#gapArchive", "No score")
    page.select_option("#gapReason", "Archive score missing")
    page.fill("#gapTeam", "Event 56")
    page.locator("#resultGaps > summary").press("Enter")
    shortcut.press("Enter")
    expect(keys).to_be_focused()
    assert keys.input_value() == "missing" and page.input_value("#gapWeek") == "0"
    assert "2 active filters" in page.inner_text("#gapActive")
    assert "52 of 56 games" in page.inner_text("#gapCount")
    assert rows.count() == 50 and page.input_value("#gapPage") == "0"
    page.select_option("#gapPage", "50")
    assert rows.count() == 2 and "Event 52" in rows.last.inner_text()
    back = page.get_by_role("button", name="Back to week 0 in weekly files")
    page.locator("#weekInventory > summary").press("Enter")
    back.press("Enter")
    expect(shortcut).to_be_focused()
    assert page.input_value("#gapPage") == "50"
    shortcut.press("Space")
    expect(keys).to_be_focused()
    assert page.input_value("#gapPage") == "0" and rows.count() == 50
    page.locator('[data-review-week="0"]').press("Enter")
    assert not back.is_visible() and "56 of 56 games" in page.inner_text("#gapCount")
    assert keys.input_value() == ""
    assert select.input_value() == "" and page.input_value("#gapPage") == "0"
    assert page.evaluate("window.savedGapData===JSON.stringify([d,notes])")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    for invalid in ("duplicate", "weekly", "gap", "legacy", "missing"):
        page.evaluate("""mode => {
          d=JSON.parse(window.savedGapData)[0];
          if (mode==="duplicate") d.forward.audit[1].id="53";
          if (mode==="weekly") d.weeklyV1[1][0]="1";
          if (mode==="gap") d.audit.gaps[1].id="1";
          if (mode==="legacy") d.audit.gaps.forEach(g=>delete g.id);
          if (mode==="missing") delete d.forward;
          render();
        }""", invalid)
        page.locator("#resultGaps > summary").press("Enter")
        expect(rows).to_have_count(50)
        assert not select.count()
        page.select_option("#gapPage", "all")
        assert not rows.locator("[data-schedule-event]").count()
        assert "56 of 56" in page.inner_text("#gapCount")
    # A second week with one final must use its own count and return target.
    page.evaluate("""() => {
      const {gaps, inventory}=d.audit;
      const first=inventory.weeks[0];
      first.games--;
      first.unverified--;
      inventory.weeks.push({...first,week:1,games:1,missing:0,overdue:0,unverified:1});
      gaps.at(-1).week=d.weeklyV1.at(-1)[1]=1;
      gaps.at(-1).missingKeySide="home";
      render();
    }""")
    page.locator("#weekInventory > summary").press("Enter")
    single = page.get_by_role("button", name="Missing team keys · 1 game in week 1")
    assert "53 games with missing team keys" in page.inner_text("#weekInventory > summary")
    assert shortcut.count() == 1
    single.press("Enter")
    expect(keys).to_be_focused()
    assert "Event 56" in rows.inner_text() and "1 of 56 games" in page.inner_text("#gapCount")
    assert not back.is_visible()
    page.get_by_role("button", name="Back to week 1 in weekly files").press("Enter")
    expect(single).to_be_focused()
    page.select_option("#gapWeek", "0")
    back.press("Enter")
    expect(shortcut).to_be_focused()
    page.locator("#clearGaps").press("Enter")
    assert page.is_hidden("#returnKeyWeek")
    page.evaluate("d.audit.gaps.forEach(g=>delete g.missingKeySide); render()")
    assert not page.locator("[data-key-week]").count()
    assert "missing team keys" not in page.inner_text("#weekInventory > summary")
    assert not keys.count()
    page.close()
    assert not errors, errors


def shared_weekly_starts(browser, url, width):
    """Follow an overdue file to upcoming starts, then return after kickoff."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.evaluate("""() => {
      const updated="2026-09-30T12:00:01+00:00", time="2026-10-01T06:00:00+00:00";
      const first="2026-10-01T12:00:01+00:00", last="2026-10-01T12:00:02+00:00";
      const archive="Score recorded", id="2026_01_V_H";
      d.games=[]; d.weeklyListings=[];
      d.weeklyV1=[[id,1,"V","H",time,null],["2026_01_A_B",1,"A","B",first,null],
                  ["2026_01_C_D",1,"C","D",last,null]];
      d.evaluation={finals:0};
      d.notebookChecks={[id]:{time,updated,archive,overdue:true}};
      const starts=d.weeklyV1.slice(1).map(([id,week,away,home,time])=>({
        id,away,home,time,weeklyAt:updated,status:"Absent",hidden:true,reason:"No team mapping"
      }));
      const weeks=[{week:1,updated,games:3,missing:3,overdue:1,verified:0,unverified:0,lastStart:last}];
      d.audit={starts,expected:2,matched:0,absent:2,withheld:0,hidden:2,onlyBoard:0,
        verified:0,overdue:1,weeklyCount:3,undated:0,end:"2026-10-08T12:00:00+00:00",
        gaps:[{id,week:1,time,updated,archive,away:"V",home:"H",final:false,
               reason:"Weekly file predates kickoff"}],
        inventory:{weeks,unlisted:[],gaps:[],nextStart:first,lastStart:last}};
      window.initialShared=JSON.stringify([d,notes,localStorage]);
      configure();
    }""")
    page.click("nav [data-page=Health]")
    page.locator("#overdueWeeks > summary").press("Enter")
    jump = page.locator("#due-starts-1")
    expect(jump).to_contain_text("2 upcoming · 1 over 24h")
    jump.press("Enter")
    expect(page.locator("#startUpcoming")).to_be_focused()
    rows = page.locator("#scheduleStarts tbody tr:visible")
    expect(rows).to_have_count(2)
    page.clock.fast_forward(1000)
    page.evaluate("updateTimes()")
    expect(rows).to_have_count(1)
    expect(jump).to_contain_text("1 upcoming · 1 over 24h")
    page.locator("#returnDueStarts").press("Enter")
    expect(jump).to_be_focused()
    page.clock.fast_forward(1000)
    page.evaluate("updateTimes()")
    expect(jump).to_be_disabled()
    expect(jump).to_be_focused()
    assert page.evaluate("initialShared===JSON.stringify([d,notes,localStorage])")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.close()
    assert not errors, errors


def overdue_weeks(browser, url, width):
    """Separate overdue source checks from weekly finals and device reminders."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.evaluate("""() => {
      const gaps=Array.from({length:56},(_,i)=>({
        id:"G"+i, week:i===0?2:0, away:"V", home:"H",
        final:i>=52, time:i===0?"2026-10-01T03:00:00+00:00":"2026-10-01T06:00:00+00:00",
        updated:i===0?"2026-09-30T12:00:00+00:00":data.built,
        archive:i===0||i===51||i===52?"Score recorded":i===53?"Invalid score":"No entry",
        reason:i===52||i===53?"Score conflict":i>=54?"Archive entry missing":
          i===0?"Weekly file predates kickoff":"Post-kickoff file missing score"
      }));
      d.audit={gaps,verified:0,overdue:52,starts:[],expected:0,matched:0,
        absent:0,withheld:0,onlyBoard:0,end:data.built};
      d.evaluation={finals:4};
      window.beforeWeeks=JSON.stringify([d,notes,localStorage]);
      configure();
    }""")
    page.click("nav [data-page=Health]")
    panel = page.locator("#overdueWeeks")
    assert panel.count() == 1
    panel.locator("summary").press("Enter")
    assert "52 games" in panel.inner_text()
    assert panel.locator("tbody th").all_inner_texts() == ["2", "0"]
    page.locator("#resultGaps > summary").press("Enter")
    rows = page.locator("#gapRows tbody tr")
    expect(rows).to_have_count(50)
    evidence = page.get_by_role("combobox", name="Evidence needed in result gaps")
    expect(evidence.locator("option")).to_have_text([
        "All evidence (56)", "Weekly final needed (2)", "Archive confirmation needed (3)",
        "Both sources needed (50)", "Scores disagree (1)",
    ])
    evidence.select_option("conflict")
    assert "Event G52" in rows.inner_text()
    evidence.select_option("archive")
    assert rows.count() == 3 and "Event G53" in page.inner_text("#gapRows")
    evidence.select_option("")
    page.select_option("#gapPage", "50")
    button = panel.get_by_role("button", name="Review 50 games · Week 0 · Both sources needed", exact=True)
    button.press("Enter")
    expect(evidence).to_be_focused()
    assert page.input_value("#gapWeek") == "0" and evidence.input_value() == "both"
    assert rows.count() == 50 and page.locator("#gapPage").is_hidden()
    page.locator("#returnOverdueWeek").press("Enter")
    expect(button).to_be_focused()
    page.fill("#gapTeam", "Event G51")
    assert "Evidence needed" in page.inner_text("#gapLookup")
    page.locator("#revealGap").press("Enter")
    assert "Event G51" in rows.inner_text() and evidence.input_value() == ""
    assert page.input_value("#gapWeek") == "0"
    assert page.locator("#returnOverdueWeek").is_hidden()
    panel.get_by_role("button", name="Review 1 game · Week 2 · Weekly final needed", exact=True).press("Enter")
    assert "Event G0" in rows.inner_text() and page.input_value("#gapTeam") == ""
    page.select_option("#gapAge", "old")
    assert not rows.count()
    page.clock.fast_forward(1)
    page.evaluate("window.dispatchEvent(new Event('pageshow'))")
    assert "Event G0" in rows.inner_text()
    assert "52 games" in panel.inner_text()
    page.locator("#clearGaps").press("Enter")
    assert rows.count() == 50 and evidence.input_value() == ""
    assert page.evaluate("beforeWeeks===JSON.stringify([d,notes,localStorage])")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.evaluate("d.audit.gaps[1].updated=d.audit.gaps[0].updated;render()")
    assert not panel.count()
    page.locator("#resultGaps > summary").press("Enter")
    expect(rows).to_have_count(50)
    page.evaluate("d.audit.gaps=d.audit.gaps.filter(g=>g.final);d.audit.overdue=0;render()")
    assert not panel.count()
    page.close()
    assert not errors, errors


def gap_file_age(browser, url, width):
    """A recent file can predate kickoff. Aging cannot supply a score."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.evaluate("""() => {
      const gaps=Array.from({length:54},(_,i)=>({
        id:"G"+i, week:i<2?0:i===2?1:2, away:"VIS", home:"HST",
        final:i!==0, time:i===0?"2026-10-01T04:00:00+00:00":"2026-09-25T18:00:00+00:00",
        updated:i<2?"2026-09-30T12:00:00+00:00":
          i===2?"2026-09-30T11:59:59.999999+00:00":data.built,
        archive:"No score", reason:i===0?"Weekly file predates kickoff":"Score missing"
      }));
      d.audit={gaps,verified:0,overdue:1,starts:[],expected:0,matched:0,
        absent:0,withheld:0,onlyBoard:0,end:data.built};
      d.evaluation={finals:53};
      window.beforeAging=JSON.stringify([d,notes,localStorage]);
      configure();
    }""")
    page.click("nav [data-page=Health]")
    page.locator("#resultGaps > summary").press("Enter")
    age = page.get_by_role("combobox", name="Result file age")
    rows = page.locator("#gapRows tbody tr")
    expect(age.locator("option")).to_have_text(
        ["All ages (54)", "Within 24 hours (53)", "Over 24 hours (1)"]
    )
    assert "Within 24 hours" in rows.first.inner_text()
    assert "Over 24 hours" in rows.nth(2).inner_text()
    page.locator("#gapRows summary").first.press("Enter")
    page.clock.fast_forward(1)
    page.evaluate("window.dispatchEvent(new Event('pageshow'))")
    assert "Over 24 hours" in rows.first.inner_text()
    assert page.locator("#gapRows details").first.evaluate("el=>el.open")
    page.clock.set_system_time(BASE)
    page.evaluate("window.dispatchEvent(new Event('pageshow'))")
    assert "Within 24 hours" in rows.first.inner_text()
    age.select_option("recent")
    page.select_option("#gapPage", "50")
    page.clock.fast_forward(1)
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    assert page.input_value("#gapPage") == "50" and rows.count() == 1
    assert "Event G53" in rows.inner_text()
    assert page.inner_text("#gapCount") == "51 of 54 games"
    page.select_option("#gapTiming", "Before kickoff")
    page.fill("#gapTeam", "Event G0")
    assert not rows.count() and "hidden by Result file age" in page.inner_text("#gapLookup")
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    expect(page.locator("#gapRows .scroll")).to_be_focused()
    assert age.input_value() == "" and page.input_value("#gapTiming") == "Before kickoff"
    assert rows.count() == 1 and "Over 24 hours" in rows.inner_text()
    assert "Overdue" in rows.inner_text()
    page.locator("#clearGaps").press("Enter")
    age.select_option("old")
    assert rows.count() == 3
    assert "Unverified final" in rows.nth(1).inner_text()
    page.locator("#gapRows summary").first.press("Enter")
    page.clock.fast_forward(30000)
    assert page.locator("#gapRows details").first.evaluate("el=>el.open")
    age.select_option("recent")
    page.locator("#gapRows .scroll").focus()
    page.clock.fast_forward(24 * HOUR)
    expect(age).to_be_focused()
    assert age.input_value() == "recent" and not rows.count()
    assert "Within 24 hours (0)" in age.inner_text()
    page.locator("#clearGaps").press("Enter")
    assert age.input_value() == "" and rows.count() == 50
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert page.evaluate("beforeAging===JSON.stringify([d,notes,localStorage])")
    page.close()
    assert not errors, errors


def gap_lookup(browser, url, width):
    """Explain zero matches using the weekly evidence at build time."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.click("[data-league=cfb]")
    page.evaluate("""() => {
      const utc=s=>"2026-10-01T"+s+"+00:00";
      const overdue=utc("06:00:00");
      const time=utc("05:00:00");
      const updated=data.built;
      d.weeklyV1=[
        ["1",0,"V","H",overdue,null],
        ["10",0,"V","H",time,[0,0]],
        ["2",0,"V","H",utc("06:00:00.000001"),null],
        ["3",0,"V","H",utc("12:00:00.000001"),null],
        ["4",0,"V","H",null,null],
        ["5",0,"V","H",time,"unverified"]
      ];
      d.evaluation.finals=2;
      const gaps=[
        {id:"1",week:0,away:"V",home:"H",time:overdue,updated,
         final:false,archive:"No score",reason:"Post-kickoff file missing score"},
        {id:"5",week:0,away:"V",home:"H",time,updated,
         final:true,archive:"No entry",reason:"Archive entry missing"}
      ];
      d.notebookChecks=Object.fromEntries(gaps.map(g=>[g.id,
        {time:g.time,updated,archive:g.archive,overdue:!g.final}]));
      const weeks=[{week:0,updated,games:6,missing:4,overdue:1,
        verified:1,unverified:1,undated:1}];
      d.audit={starts:[],weeklyCount:6,verified:1,expected:0,matched:0,
        absent:0,withheld:0,onlyBoard:0,end:data.built,overdue:1,undated:1,
        gaps,inventory:{weeks,gaps:[],unlisted:[]}};
      window.beforeLookup=JSON.stringify([d,notes,localStorage]);
      configure();
    }""")
    page.click("nav [data-page=Health]")
    page.locator("#resultGaps > summary").press("Enter")
    search = page.locator("#gapTeam")
    rows = page.locator("#gapRows tbody tr")
    status = page.locator("#gapStatusText")
    reveal = page.get_by_role("button", name="Show this event")
    page.select_option("#gapWeek", "0")
    page.select_option("#gapTiming", "Unverified final")
    page.select_option("#gapArchive", "No entry")
    page.select_option("#gapReason", "Archive entry missing")
    search.fill("  eVeNt   1  ")
    assert not rows.count()
    assert "hidden by" in status.inner_text()
    for label in ("Status and weekly file timing", "Archive status", "Reason"):
        assert label in status.inner_text()
    page.keyboard.press("Tab")
    expect(reveal).to_be_focused()
    reveal.press("Enter")
    expect(page.locator("#gapRows .scroll")).to_be_focused()
    assert rows.count() == 1 and "Event 1" in rows.inner_text()
    assert search.input_value() == "  eVeNt   1  "
    assert page.input_value("#gapWeek") == "0"
    assert "2 active filters" in status.inner_text()
    assert not reveal.count()
    for key, phrase in [
        ("10", "Verified weekly final"),
        ("2", "12:00:00.000001 UTC"),
        ("3", "Before kickoff"),
        ("4", "Kickoff unknown"),
        ("999", "outside this weekly schedule"),
    ]:
        search.fill("Event " + key)
        assert phrase in status.inner_text()
        assert not rows.count() and not reveal.count()
    search.fill("Event 2")
    page.clock.fast_forward(7 * HOUR)
    assert "First six hours at build" in status.inner_text()
    search.fill("Event <img src=x>")
    assert not page.locator("img").count()
    search.fill("10")
    assert not page.inner_text("#gapLookup")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert page.evaluate("beforeLookup===JSON.stringify([d,notes,localStorage])")
    page.evaluate("d.weeklyV1.push(d.weeklyV1[1]); render()")
    page.locator("#resultGaps > summary").press("Enter")
    search.fill("Event 10")
    assert "Weekly status unavailable" in status.inner_text()
    assert "Verified weekly final" not in status.inner_text()
    page.close()
    assert not errors, errors


def large_gap_filters(browser, url, width):
    """Bound formatting work without setting machine-specific timing limits."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.evaluate("""() => {
      const gaps=Array.from({length:520},(_,i)=>({
        id:"EVENT_"+i, week:i%16, away:i<50?"AAA":"V", home:i<51?"BBB":"H",
        pair:["Visitors","Hosts"], archive:"No entry", final:true,
        reason:"Archive entry missing", time:"2026-09-11T18:00:00+00:00",
        updated:"2026-09-12T06:00:00+00:00"
      }));
      d.audit={gaps,verified:0,overdue:0,starts:[],expected:0};
      d.forward={audit:gaps.slice(0,37).map(r=>({...r,status:"Graded"}))};
      d.evaluation={finals:gaps.length};
      window.beforeFilters=JSON.stringify([d,notes]);
      $("view").innerHTML=resultSummary(d.audit);
      // Count per-call locale work only after the app initialized.
      window.localeCalls=0;
      for(const key of ["toLocaleDateString","toLocaleTimeString"]){
        const original=Date.prototype[key];
        Date.prototype[key]=function(...args){
          window.localeCalls++;
          return original.apply(this,args);
        };
      }
      Intl.DateTimeFormat=new Proxy(Intl.DateTimeFormat,{
        construct(target,args){window.localeCalls++;return new target(...args);}
      });
    }""")
    page.locator("#resultGaps > summary").press("Enter")
    rows = page.locator("#gapRows tbody tr")
    expect(rows).to_have_count(50)
    ranges = page.get_by_role("combobox", name="Result range")
    assert ranges.locator("option").count() == 12
    assert page.inner_text("#gapCount") == "520 of 520 games"
    assert page.inner_text("#gapRange").endswith("Showing 1–50")
    seen = []
    for offset in range(0, 520, 50):
        ranges.select_option(str(offset))
        seen.extend(rows.evaluate_all(
            "rows=>rows.map(r=>Number(r.cells[1].textContent.split('EVENT_')[1]))"
        ))
    assert seen == list(range(520))
    assert page.inner_text("#gapRange").endswith("Showing 501–520")
    ranges.press("Home")
    expect(ranges).to_have_value("0")
    ranges.press("ArrowDown")
    expect(ranges).to_have_value("50")
    assert ranges.evaluate("el=>el===document.activeElement")
    assert "EVENT_50" in rows.first.inner_text()
    page.fill("#gapTeam", "vis")
    assert ranges.input_value() == "50"
    page.get_by_role("button", name="Clear result filters").press("Enter")
    assert ranges.input_value() == "0"
    page.fill("#gapTeam", "AAA")
    assert rows.count() == 50 and not ranges.count()
    assert not page.inner_text("#gapRange")
    page.fill("#gapTeam", "BBB")
    assert page.inner_text("#gapCount") == "51 of 520 games"
    ranges.select_option("50")
    assert rows.count() == 1 and "EVENT_50" in rows.first.inner_text()
    assert page.inner_text("#gapRange").endswith("Showing 51")
    page.fill("#gapTeam", "EVENT_5")
    assert page.inner_text("#gapCount") == "31 of 520 games"
    page.fill("#gapTeam", "  eVeNt   EVENT_5  ")
    assert rows.count() == 1
    assert rows.first.locator("td").first.inner_text().endswith("Event EVENT_5")
    page.select_option("#gapWeek", "2")
    assert not rows.count()
    assert "hidden by Week" in page.inner_text("#gapLookup")
    page.locator("#revealGap").press("Enter")
    assert rows.count() == 1 and not page.input_value("#gapWeek")
    page.fill("#gapTeam", "Event EVENT_")
    assert not rows.count()
    page.fill("#gapTeam", "EVENT_519")
    assert not ranges.count()
    assert rows.count() == 1 and "EVENT_519" in rows.first.inner_text()
    page.fill("#gapTeam", "")
    assert ranges.input_value() == "0"
    page.evaluate("window.initialTable=document.querySelector('#gapRows table')")
    reset = page.get_by_role("button", name="Clear result filters")
    assert reset.count() == 1
    assert not page.locator("#gapTiming").count()
    page.fill("#gapTeam", "  Vis  ")
    assert page.inner_text("#gapActive").endswith("1 active filter")
    page.keyboard.press("Tab")
    assert reset.evaluate("el=>el===document.activeElement")
    page.keyboard.press("Space")
    assert not page.input_value("#gapTeam")
    assert page.inner_text("#gapActive").endswith("No active filters")
    assert page.evaluate("initialTable===document.querySelector('#gapRows table')")
    page.fill("#gapTeam", "  Vis  ")
    assert page.evaluate("initialTable===document.querySelector('#gapRows table')")
    assert page.evaluate("document.activeElement.id==='gapTeam'")
    for week in ("2", "3"):
        page.select_option("#gapWeek", week)
        expected = list(range(int(week), 520, 16))
        assert rows.count() == len(expected)
        assert page.inner_text("#gapCount") == f"{len(expected)} of 520 games"
        assert rows.evaluate_all(
            "rows=>rows.map(r=>r.cells[1].textContent.split('EVENT_')[1]).map(Number)"
        ) == expected
    page.fill("#gapTeam", "absent")
    assert not rows.count()
    assert page.inner_text("#gapActive").endswith("2 active filters")
    reset.press("Enter")
    assert reset.evaluate("el=>el===document.activeElement")
    assert page.input_value("#gapWeek") == page.input_value("#gapTeam") == ""
    assert page.inner_text("#gapCount") == "520 of 520 games"
    assert rows.count() == 50
    page.keyboard.press("Tab")
    assert ranges.evaluate("el=>el===document.activeElement")
    ranges.press("End")
    expect(ranges).to_have_value("all")
    assert page.inner_text("#gapRange").endswith("Showing all 520")
    assert rows.count() == 520
    assert rows.evaluate_all(
        "rows=>rows.every((r,i)=>r.cells[1].textContent.endsWith('EVENT_'+i))"
    )
    page.keyboard.press("Tab")
    assert page.evaluate("document.activeElement.matches('#gapRows .scroll')")
    assert page.evaluate("window.localeCalls===0 && beforeFilters===JSON.stringify([d,notes])")
    assert page.evaluate("""() => {
      const samples=["2026-01-02T04:59:59Z","2026-03-08T06:59:59Z",
        "2026-03-08T07:00:00Z","2026-07-01T04:00:00Z",
        "2026-11-01T05:30:00Z","2026-11-01T06:30:00Z"];
      const timeZone="America/New_York";
      return day("2026-01-02")==="2026-01-02" && day(samples[0])==="2026-01-01" &&
        dateText("2026-01-02")===dateText("2026-01-02T12:00Z") &&
        samples.every(s=>{
          const date=new Date(s);
          return day(s)===date.toLocaleDateString("sv-SE",{timeZone}) &&
            dateText(s)===date.toLocaleDateString("en-US",{timeZone,weekday:"short",month:"short",day:"numeric"}) &&
            time(s)===date.toLocaleTimeString("en-US",{timeZone,hour:"numeric",minute:"2-digit"});
        });
    }""")
    page.close()
    assert not errors, errors


def notebook_results(browser, url, width):
    errors = []
    page = open_review(browser, url, width, errors)
    page.evaluate("""() => {
      const start = "2026-10-01T06:00:00Z", forecastAt = "2026-10-01T05:00:00Z";
      const record = {away:"Visitors",home:"Hosts",start,forecastAt,chance:"0",note:"<img src=x>"};
      const check = {pair:["Visitors","Hosts"],time:start,updated:forecastAt,
        overdue:true,reason:"Weekly file predates kickoff",archive:"Score recorded"};
      d.outcomes = {LOSS:[start,"Visitors","Hosts",0,7], TIE:[start,"Visitors","Hosts",0,0]};
      d.notebookChecks = {
        LATE:check,
        CONFLICT:{...check, overdue:false, reason:"Score conflict"},
        MOVED:{...check,time:"2026-10-01T07:00:00Z"},
        SWAP:{...check,pair:["Hosts","Visitors"]},
        FIRST:{...check,time:d.games[0].time,reason:"Awaiting kickoff",overdue:false,archive:"No score"}
      };
      for (const id of ["LOSS","TIE","LATE","CONFLICT","MOVED","SWAP","ABSENT"])
        notes["nfl/2026/"+id] = {...record};
      notes["nfl/2026/FIRST"] = {...record,start:d.games[0].time};
      notes["nfl/2026/NOTE"] = {...record,chance:""};
      notes["nfl/2026/MISSED"] = {...record,forecastAt:start};
      window.originalNotes = JSON.stringify(notes);
    }""")
    page.click("nav [data-page=Saved]")
    assert "10 saved · 1 graded" in page.inner_text(".record")
    assert not page.locator("#bookRows img").count()
    page.fill("#note", "Draft in progress")
    page.focus("#bookFilter")
    page.keyboard.press("ArrowDown")
    assert page.evaluate("document.activeElement.id === 'bookFilter'")
    assert page.input_value("#bookFilter") == "Graded"
    visible = page.locator("#bookRows tbody tr:visible")
    assert visible.count() == 1 and "0–7" in visible.inner_text()
    for label, count in [
        ("Weekly file predates kickoff", 1),
        ("Schedule changed", 2),
        ("Score conflict", 1),
        ("Awaiting kickoff", 1),
        ("No weekly listing", 1),
        ("After cutoff", 1),
        ("Note only", 1),
        ("Tie excluded", 1),
        ("", 10),
    ]:
        page.select_option("#bookFilter", label)
        assert visible.count() == count
        assert page.inner_text("#bookCount") == f"{count} of 10 entries"
        assert "Mean Brier score 1.0000" in page.inner_text(".record")
        if label == "Schedule changed":
            assert "Weekly start" in visible.first.inner_text()
            assert "Weekly teams or order differ" in visible.last.inner_text()
        if label == "Weekly file predates kickoff":
            assert "Score missing after 6+ hours" in visible.inner_text()
            assert "Archive · Score recorded" in visible.inner_text()
            assert visible.locator("td").last.inner_text() == "—"
    assert page.input_value("#note") == "Draft in progress"
    assert page.evaluate("dirty && JSON.stringify(notes) === window.originalNotes")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.close()
    assert not errors, errors


def notebook_refresh(browser, url, width):
    errors = []
    page = open_review(browser, url, width, errors)
    page.click("[data-league=cfb]")
    page.evaluate("""() => {
      const early="2026-09-30T11:00:00+00:00";
      d.games[0].id="1";
      const limit="2026-10-02T12:00:00+00:00";
      const later="2026-10-02T12:00:00.000001+00:00";
      d.games[0].time=later;
      const past="2026-09-30T06:00:00+00:00";
      notes["cfb/2026/9"]={start:past,away:"Visitors",home:"Hosts",chance:"0",
        forecastAt:"2026-09-29T12:00:00Z",note:"Earlier loss"};
      d.outcomes={"9":[past,"Visitors","Hosts",0,7]};
      d.notebookChecks={};
      d.weeklyV1=[];
      d.evaluation.finals=0;
      const weeks=[data.built,early].map((updated,week)=>({
        week,updated,verified:0,unverified:0,missing:0,games:0}));
      for (const id of ["1","10","2","3","4","5","6","7"]) {
        const week=id==="10"?1:0;
        const time=id==="2"?limit:later;
        weeks[week].games++;
        weeks[week].missing++;
        d.weeklyV1.push([id,week,id==="5"?"TBD":"V","H",time,null]);
        d.notebookChecks[id]={time,pair:["Visitors","Hosts"],reason:"Awaiting kickoff",
          updated:weeks[week].updated,overdue:false,archive:"No score"};
        notes["cfb/2026/"+id]={away:"Visitors",home:"Hosts",start:time,note:"Original",
          forecastAt:data.built,chance:id==="10"?"":"40"};
      }
      d.audit={starts:[],expected:0,weeklyCount:8,verified:0,overdue:0,
        inventory:{weeks,gaps:[],unlisted:[]}};
      notes["cfb/2026/1"].start="2026-10-02T08:00:00.000001-04:00";
      notes["cfb/2026/3"].start="2026-10-02T12:00:00.000001001Z";
      d.notebookChecks["4"].pair.reverse();
      d.notebookChecks["6"].updated=early;
      d.notebookChecks["7"].pair=null;
      window.initialBook=JSON.stringify([d,notes,localStorage]);
    }""")
    page.click("nav [data-page=Saved]")
    refresh = page.get_by_role("combobox", name="Weekly schedule recheck")
    assert refresh.count() == 1
    page.fill("#note", "Unsaved draft")
    visible = page.locator("#bookRows tbody tr:visible")
    refresh.select_option(label="All pregame rechecks (2)")
    assert visible.count() == 2
    page.select_option("#bookFilter", "Note only")
    assert "Event 10" in visible.inner_text() and "File over 24 hours old" in visible.inner_text()
    page.select_option("#bookFilter", "")
    page.fill("#bookQuery", "Event 1")
    refresh.select_option("planned")
    assert "Recheck before kickoff" in visible.inner_text()
    summary = visible.locator("summary")
    summary.press("Enter")
    assert "2026-10-02 12:00:00 UTC" in visible.inner_text()
    page.evaluate("Date.now=()=>Date.parse(data.built)+86400000; updateTimes()")
    expect(summary).to_be_focused()
    page.evaluate("Date.now=()=>Date.parse(data.built)+86400001; updateTimes()")
    assert visible.count() == 0 and "hidden by" in page.inner_text("#bookCount")
    expect(refresh).to_be_focused()
    # The well-covered kickoff reaches six hours one microsecond before
    # the other two games. A clock reminder cannot supply a final.
    checks = page.locator("#bookScoreChecks")
    assert checks.count() == 1
    assert "Next check · 2026-10-02 18:00:00 UTC" in checks.inner_text()
    refresh.select_option(label="First six hours (3)")
    assert "Score check · 2026-10-02 18:00:00.000001 UTC" in visible.inner_text()
    summary.focus()
    page.evaluate("Date.now=()=>Date.parse(data.built)+30*3600000;updateTimes()")
    expect(summary).to_be_focused()
    assert "Score checks due · 1" in checks.inner_text()
    assert "Next check · 2026-10-02 18:00:00.000001 UTC" in checks.inner_text()
    page.evaluate("Date.now=()=>Date.parse(data.built)+30*3600000+1;updateTimes()")
    expect(refresh).to_be_focused()
    assert not visible.count()
    assert "Score checks due · 3" in checks.inner_text() and "Next check" not in checks.inner_text()
    refresh.select_option(label="Score check due (3)")
    assert "Original" in visible.inner_text() and "Awaiting kickoff" in visible.inner_text()
    page.fill("#bookQuery", "")
    assert visible.count() == 3 and not visible.locator("[data-book-event]").count()
    page.select_option("#bookFilter", "Note only")
    assert "Event 10" in visible.inner_text()
    page.select_option("#bookFilter", "")
    page.fill("#bookQuery", "Event 1")
    refresh.select_option("planned")
    page.evaluate("Date.now=()=>Date.parse(data.built); updateTimes()")
    assert "Original" in visible.inner_text()
    assert "Score checks due · 0" in checks.inner_text()
    page.evaluate("Date.now=()=>Date.parse(data.built)+24*3600000-1;updateTimes()")
    assert visible.count() == 1
    assert "Mean Brier score 1.0000" in page.inner_text(".record")
    assert "1 of 9 entries" in page.inner_text("#bookCount")
    assert page.input_value("#note") == "Unsaved draft"
    assert page.evaluate("""dirty && document.documentElement.scrollWidth<=innerWidth &&
      initialBook===JSON.stringify([d,notes,localStorage])""")
    page.fill("#search", "no matches")
    assert refresh.input_value() == "planned" and visible.count() == 1
    # Give the kickoff more time after the file deadline to observe both states.
    page.evaluate("""() => {
      const start="2026-10-03T12:00:00+00:00";
      notes["cfb/2026/1"].start=d.notebookChecks["1"].time=d.weeklyV1[0][4]=start;
      render();
    }""")
    page.evaluate("Date.now=()=>Date.parse(data.built)+86400001;updateTimes()")
    assert not visible.count()
    refresh.select_option(label="File over 24 hours old (1)")
    assert "Event 1" in visible.inner_text()
    page.evaluate("Date.now=()=>Date.parse(data.built)+172800000;updateTimes()")
    assert not visible.count() and "All pregame rechecks (0)" in refresh.inner_text()
    assert "Mean Brier score 1.0000" in page.inner_text(".record")
    page.evaluate("d.weeklyV1.push(d.weeklyV1[0]);render()")
    assert not refresh.count() and not page.locator("[data-book-limit]").count()
    page.close()
    assert not errors, errors


def notebook_elapsed(browser, url, width):
    """Carry a score check across a rebuild during the first six hours."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.click("[data-league=cfb]")
    page.evaluate("""() => {
      const first="2026-10-01T06:00:00.000001+00:00";
      const past="2026-10-01T05:00:00+00:00";
      const exact="2026-10-01T06:00:00+00:00";
      const middle="2026-10-01T09:00:00+00:00";
      const pre="Weekly file predates kickoff";
      const post="Post-kickoff file missing score";
      d.outcomes={};
      d.weeklyV1=[];
      d.notebookChecks={};
      const weeks=[],gaps=[];
      for(const [id,time,updated,reason] of [
        ["1",first,past,pre],
        ["2",middle,middle,"Kickoff-time file missing score"],
        ["3",middle,data.built,post],
        ["4",exact,past,pre],
        ["5",middle,data.built,"Score conflict"],
        ["6",middle,past,post],
        ["7",middle,past,pre],
      ]) {
        const week=Number(id), final=id==="5", overdue=id==="4";
        const pair=["Visitors","Hosts"];
        const check={time,updated,reason,pair,overdue,archive:final?"Score recorded":"No score"};
        d.notebookChecks[id]=check;
        d.weeklyV1.push([id,week,"V","H",time,final?"unverified":null]);
        weeks.push({week,updated,games:1,verified:0,missing:+!final,unverified:+final,overdue:+overdue});
        if(overdue || final || id==="7") gaps.push({...check,id,week,away:"V",home:"H",final});
        notes["cfb/2026/"+id]={away:pair[0],home:pair[1],start:time,
          forecastAt:past,chance:id==="3"?"":"40",note:"Original"};
      }
      d.games[0].id="1";
      d.games[0].time=first;
      d.evaluation.finals=1;
      d.audit={starts:[],expected:0,weeklyCount:7,verified:0,overdue:1,
        inventory:{weeks,gaps:[],unlisted:[]},gaps};
      window.elapsedState=JSON.stringify([d,notes,localStorage]);
    }""")
    page.click("nav [data-page=Saved]")
    refresh = page.locator("#bookRefresh")
    assert refresh.count() == 1
    page.fill("#note", "Unsaved draft")
    visible = page.locator("#bookRows tbody tr:visible")
    refresh.select_option(label="Overdue at build (1)")
    assert "Event 4" in visible.inner_text()
    assert "Overdue at build · 1" in page.inner_text("#bookScoreChecks")
    page.select_option("#bookFilter", "Weekly file predates kickoff")
    visible.locator("[data-book-event]").press("Enter")
    dialog = page.get_by_role("dialog", name="Weekly evidence")
    assert "Overdue score" in dialog.inner_text()
    page.keyboard.press("Escape")
    dialog.wait_for(state="detached")
    expect(visible.locator("[data-book-event]")).to_be_focused()
    page.fill("#bookQuery", "Event 5")
    assert not visible.count() and "hidden by" in page.inner_text("#bookCount")
    page.fill("#bookQuery", "")
    page.select_option("#bookFilter", "")
    refresh.select_option(label="First six hours (3)")
    assert visible.locator("details").evaluate_all(
        "rows=>rows.map(el=>el.dataset.eventId)"
    ) == ["1", "2", "3"]
    assert "Next check · 2026-10-01 12:00:00.000001 UTC" in page.inner_text("#bookScoreChecks")
    page.fill("#bookQuery", "Event 1")
    button = visible.locator("[data-book-event]")
    button.press("Enter")
    dialog = page.get_by_role("dialog", name="Weekly evidence")
    expect(dialog).to_be_visible()
    page.clock.fast_forward(1)
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    assert "First six hours" in dialog.inner_text() and "remains ungraded" in dialog.inner_text()
    page.keyboard.press("Escape")
    dialog.wait_for(state="detached")
    expect(refresh).to_be_focused()
    assert not visible.count() and "hidden by" in page.inner_text("#bookCount")
    refresh.select_option(label="Score check due (1)")
    assert "Event 1" in visible.inner_text()
    button.press("Enter")
    dialog.get_by_role("button", name="Close").press("Enter")
    dialog.wait_for(state="detached")
    expect(button).to_be_focused()
    assert page.evaluate("dirty && elapsedState===JSON.stringify([d,notes,localStorage])")
    page.fill("#bookQuery", "")
    # Simulate a suspended page. Move directly to the six-hour deadline
    # without firing interval callbacks before the pageshow handler.
    page.evaluate("Date.now=()=>Date.parse(data.built)+3*3600000")
    assert visible.count() == 1
    page.evaluate("window.dispatchEvent(new Event('pageshow'))")
    expect(visible).to_have_count(3)
    assert "Next check" not in page.inner_text("#bookScoreChecks")
    assert visible.locator("[data-book-event]").count() == 2
    assert "0 graded" in page.inner_text(".record")
    assert page.input_value("#note") == "Unsaved draft"
    assert page.evaluate("""dirty && document.documentElement.scrollWidth<=innerWidth &&
      elapsedState===JSON.stringify([d,notes,localStorage])""")
    refresh.select_option(label="Overdue at build (1)")
    # Device time cannot undo a recorded gap or turn it into a future check.
    page.evaluate("Date.now=()=>Date.parse(data.built)-3600000; updateTimes()")
    assert "Event 4" in visible.inner_text()
    assert "Score checks due · 0" in page.inner_text("#bookScoreChecks")
    assert "Next check · 2026-10-01 12:00:00.000001 UTC" in page.inner_text("#bookScoreChecks")
    assert page.evaluate("dirty && elapsedState===JSON.stringify([d,notes,localStorage])")
    # An overdue note alone must keep the filter available without adding a grade.
    page.evaluate("""() => {
      for (const key of Object.keys(notes)) if (key!=="cfb/2026/4") delete notes[key];
      notes["cfb/2026/4"].chance="";
      render();
    }""")
    assert refresh.input_value() == "overdue" and "Note only" in visible.inner_text()
    assert "Next check" not in page.inner_text("#bookScoreChecks")
    assert not visible.locator("[data-book-event]").count()
    assert page.evaluate("""() => {
      const gap=d.audit.gaps.find(g=>g.id==="4"), check=d.notebookChecks["4"];
      const linked=()=>notebookRefreshPlans("cfb/2026/").has("4");
      d.audit.gaps.push(gap);
      if(linked()) return false;
      d.audit.gaps.pop();
      for (const patch of [{away:"X"},{week:9},{pair:["Hosts","Visitors"]},
          {updated:data.built},{archive:"No entry"},{final:true}]) {
        const old={...gap};
        Object.assign(gap,patch);
        if(linked()) return false;
        Object.assign(gap,old);
      }
      if(!linked()) return false;
      check.reason=gap.reason="Post-kickoff file missing score";
      if(linked()) return false;
      check.reason=gap.reason="Weekly file predates kickoff";
      d.audit.gaps=[];
      return !linked();
    }""")
    page.evaluate("render()")
    assert not refresh.count()
    page.close()
    assert not errors, errors


def notebook_unverified(browser, url, width):
    errors = []
    page = open_review(browser, url, width, errors)
    page.click("[data-league=cfb]")
    page.evaluate("""() => {
      const time="2026-10-01T06:00:00+00:00", updated="2026-10-01T06:00:00.000001+00:00";
      const pair=["Visitors","Hosts"];
      const record={away:pair[0],home:pair[1],start:time,
        chance:"0",forecastAt:"2026-10-01T05:00:00Z",note:"Synthetic"};
      d.games[0].id="1";
      d.games[0].time=time;
      d.outcomes={LOSS:[time,...pair,0,7]};
      notes["cfb/2026/LOSS"]=record;
      d.weeklyV1=[];
      d.notebookChecks={};
      const gaps=[];
      for (const [id,reason,archive] of [
        ["1","Score conflict","Score recorded"],
        ["10","Archive entry missing","No entry"],
        ["2","Reconstructed archive","Reconstructed archive"],
        ["3","Archive score missing","Incomplete score"],
        ["4","Score conflict","No entry"],
        ["5","Archive entry missing","No entry"],
        ["6","Archive entry missing","No entry"],
        ["7","Archive entry missing","No entry"],
        ["8","Archive entry missing","No entry"],
        ["9","Post-kickoff file missing score","No score"]
      ]) {
        const final=id!=="9";
        const check={time,updated,pair,reason,archive,overdue:!final};
        d.notebookChecks[id]=check;
        d.weeklyV1.push([id,1,"V","H",time,final?"unverified":null]);
        const gap={...check,id,week:1,away:"V",home:"H",final};
        gaps.push(gap);
        if (id==="5") gaps.push(gap);
        notes["cfb/2026/"+id]={...record};
      }
      notes["cfb/2026/6"].chance="";
      notes["cfb/2026/7"].forecastAt=time;
      notes["cfb/2026/8"].start="2026-10-01T06:00:00.000000001Z";
      d.evaluation.finals=9;
      d.audit={starts:[],expected:0,weeklyCount:10,verified:0,overdue:1,gaps,
        inventory:{unlisted:[],gaps:[],weeks:[
          {week:1,updated,games:10,missing:1,verified:0,unverified:9,overdue:1}]}};
      window.beforeFinals=JSON.stringify([d,notes,localStorage]);
    }""")
    page.click("nav [data-page=Saved]")
    page.fill("#note", "Unfinished draft")
    result = page.locator("#bookFilter")
    visible = page.locator("#bookRows tbody tr:visible")
    group = "All unverified finals (4)"
    assert group in result.inner_text()
    result.select_option(label=group)
    assert visible.locator("details").evaluate_all(
        "items=>items.map(el=>el.dataset.eventId)"
    ) == ["1", "10", "2", "3"]
    assert visible.locator("[data-book-event]").count() == 4
    assert "Score conflict" in visible.first.inner_text()
    assert "Archive score missing" in visible.last.inner_text()
    page.fill("#bookQuery", "Event 1")
    assert page.inner_text("#bookCount") == "1 of 11 entries"
    page.select_option("#bookRefresh", "overdue")
    assert not visible.count() and "All entries" in page.inner_text("#bookCount")
    page.select_option("#bookRefresh", "")
    button = visible.locator("[data-book-event]")
    button.press("Enter")
    dialog = page.get_by_role("dialog", name="Weekly evidence")
    assert "Unverified final" in dialog.inner_text() and "scores disagree" in dialog.inner_text()
    dialog.get_by_role("button", name="Close").press("Enter")
    dialog.wait_for(state="detached")
    expect(button).to_be_focused()
    page.clock.fast_forward(48 * HOUR)
    page.evaluate("window.dispatchEvent(new Event('pageshow'))")
    assert group == result.locator("option:checked").inner_text()
    assert page.input_value("#note") == "Unfinished draft"
    assert page.evaluate("dirty && beforeFinals===JSON.stringify([d,notes,localStorage])")
    assert "Mean Brier score 1.0000" in page.inner_text(".record")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.fill("#search", "no matches")
    assert result.locator("option:checked").inner_text() == group
    assert visible.count() == 1
    page.fill("#bookQuery", "")
    assert visible.count() == 4
    result.select_option("Score conflict")
    assert visible.count() == 2 and visible.locator("[data-book-event]").count() == 1
    result.select_option(label=group)
    page.evaluate("d.audit.gaps=[]; render()")
    assert result.input_value() == "" and "All unverified finals" not in result.inner_text()
    assert visible.count() == 11
    page.close()
    assert not errors, errors


def notebook_evidence(browser, url, width):
    errors = []
    page = open_review(browser, url, width, errors)
    page.evaluate("""() => {
      const start="2026-10-01T06:00:00+00:00", updated="2026-10-01T05:00:00+00:00";
      const pair=["Visitors","Hosts"], reason="Weekly file predates kickoff";
      const missing={time:start,updated,pair,reason,archive:"No score",overdue:true};
      const early={...missing,time:"2026-10-01T06:00:00.000001+00:00",overdue:false};
      const conflict={...missing,updated:"2026-10-01T10:00:00+00:00",
        reason:"Score conflict",archive:"Score recorded",overdue:false};
      d.outcomes={};
      d.notebookChecks={E1:missing,E10:early,E11:conflict};
      d.weeklyV1=[];
      d.audit={starts:[],expected:0,overdue:1,gaps:[],inventory:{unlisted:[],gaps:[],
        weeks:[{week:1,updated,missing:2},{week:2,updated:conflict.updated,missing:0}]}};
      for (const [id,check] of Object.entries(d.notebookChecks)) {
        const final=id==="E11", week=final?2:1;
        d.weeklyV1.push([id,week,"V","H",check.time,final?"unverified":null]);
        if(final || check.overdue) d.audit.gaps.push({...check,id,week,away:"V",home:"H",final});
        notes["nfl/2026/"+id]={away:pair[0],home:pair[1],start:check.time,
          chance:"40",forecastAt:updated,note:"<img src=x>"};
      }
      notes["nfl/2026/E1"].start="2026-10-01T02:00:00-04:00";
      notes["nfl/2026/FIRST"]={note:"",chance:""};
      window.beforeEvidence=JSON.stringify([d,notes,localStorage.getItem(storage)]);
    }""")
    page.click("nav [data-page=Saved]")
    assert page.locator("#bookRows [data-book-event]").count() == 3
    page.fill("#note", "Unsaved draft")
    for event, result, status in [
        ("E1", "Weekly file predates kickoff", "Overdue score"),
        ("E10", "Weekly file predates kickoff", "First six hours"),
        ("E11", "Score conflict", "Unverified final"),
    ]:
        page.fill("#bookQuery", "Event " + event)
        page.select_option("#bookFilter", result)
        button = page.get_by_role("button", name="Review weekly evidence for event " + event, exact=True)
        button.press("Enter")
        dialog = page.get_by_role("dialog", name="Weekly evidence")
        text = dialog.inner_text()
        assert status in text and result in text and "frozen" not in text
        assert "Review built · 2026-10-01 12:00:00 UTC" in text
        assert "remains ungraded" in text
        assert dialog.locator("[data-file-age]").inner_text() == "Within 24 hours"
        assert dialog.evaluate("e=>e.scrollWidth<=e.clientWidth")
        assert not dialog.locator("img").count()
        if event == "E10":
            assert "06:00:00.000001 UTC" in text
            assert "12:00:00.000001 UTC" in text and "Overdue" not in text
        if event == "E11":
            assert "scores disagree" in text
        page.keyboard.press("Escape")
        dialog.wait_for(state="detached")
        expect(button).to_be_focused()
        assert page.input_value("#bookQuery") == "Event " + event
        assert page.input_value("#bookFilter") == result
        assert page.input_value("#note") == "Unsaved draft"
        assert page.inner_text("#bookCount") == "1 of 4 entries"
    assert page.evaluate("""dirty && beforeEvidence===JSON.stringify([d,notes,localStorage.getItem(storage)])""")
    assert page.evaluate("""() => {
      const id="E1", r=notes["nfl/2026/E1"], check=d.notebookChecks[id];
      const gap=d.audit.gaps[0], weekly=d.weeklyV1[0], weeks=d.audit.inventory.weeks;
      const linked=()=>!!notebookVerdict(id,r).evidence;
      function rejects(target,patch) {
        const old={...target};
        Object.assign(target,patch);
        const rejected=!linked();
        Object.assign(target,old);
        return rejected;
      }
      function duplicate(rows) {
        rows.push(rows[0]);
        const rejected=!linked();
        rows.pop();
        return rejected;
      }
      return linked() && [{chance:""},{away:"Hosts"},{start:"2026-10-01T06:00:00.000000001Z"},
          {forecastAt:r.start}].every(p=>rejects(r,p)) &&
        rejects(check,{pair:null}) && rejects(check,{overdue:false}) &&
        rejects(gap,{archive:"No entry"}) && rejects(gap,{pair:["Hosts","Visitors"]}) &&
        rejects(weekly,{5:"unverified"}) && rejects(weeks[0],{updated:gap.time}) &&
        [d.audit.gaps,d.weeklyV1,weeks].every(duplicate) && linked();
    }""")
    # Recheck the current evidence at click time, even for an existing button.
    page.evaluate("d.audit.gaps.length=0")
    page.locator('#bookRows [data-book-event="E11"]').press("Enter")
    assert not page.locator("#weeklyGap").count()
    page.close()
    assert not errors, errors


def notebook_lookup(browser, url, width):
    errors = []
    page = open_review(browser, url, width, errors)
    page.evaluate("""() => {
      const start = "2026-10-01T06:00:00Z";
      const record = {away:"North",home:"South",start,
        forecastAt:"2026-10-01T05:00:00Z",chance:"0",note:"private-text"};
      data.leagues.cfb.outcomes = {};
      d.games[0].id = "1";
      d.outcomes = {"1":[start,"North","South",0,7]};
      notes = {
        "nfl/2026/1": record,
        "nfl/2026/10": {...record,away:'<img src=x>',chance:""},
        "nfl/2026/MIX_1": {note:"North",chance:""},
        "cfb/2026/2": record, "nfl/2025/2": record
      };
      window.savedState = JSON.stringify([notes,d,localStorage.getItem(storage)]);
    }""")
    page.click("nav [data-page=Saved]")
    page.fill("#note", "Unfinished draft")
    search = page.get_by_role("searchbox", name="Search saved teams or event ID")
    result = page.locator("#bookFilter")
    count = page.locator("#bookCount")
    visible = page.locator("#bookRows tbody tr:visible")
    search.fill("1")
    assert visible.count() == 3
    search.fill("  eVeNt   1  ")
    assert visible.count() == 1 and "Event 1" in visible.inner_text()
    visible.locator("summary").press("Enter")
    assert "private-text" in visible.inner_text()
    result.select_option("Note only")
    assert not visible.count() and "hidden by the result filter" in count.inner_text()
    page.get_by_role("button", name="Clear result filter").press("Enter")
    expect(search).to_be_focused()
    assert search.input_value().strip() == "eVeNt   1"
    assert "private-text" in visible.inner_text()
    search.fill("Event 2")
    assert "not saved" in count.inner_text() and not visible.count()
    search.fill("Event mix_1")
    assert visible.count() == 1 and "Event MIX_1" in visible.inner_text()
    search.fill("private-text")
    assert not visible.count()
    search.fill("NORTH")
    assert visible.count() == 1
    result.select_option("Note only")
    search.fill("<img")
    assert visible.count() == 1 and "Event 10" in visible.inner_text()
    assert not page.locator("#bookRows img").count()
    page.get_by_role("button", name="Clear notebook search").press("Enter")
    expect(search).to_be_focused()
    assert result.input_value() == "Note only" and visible.count() == 2
    assert count.inner_text() == "2 of 3 entries"
    assert "Mean Brier score 1.0000" in page.inner_text(".record")
    assert page.input_value("#note") == "Unfinished draft"
    assert page.evaluate("""dirty && document.documentElement.scrollWidth<=innerWidth &&
        savedState===JSON.stringify([notes,d,localStorage.getItem(storage)])""")
    # The board can redraw the notebook. Preserve filters within this league.
    search.fill("Event MIX_1")
    page.fill("#search", "not on board")
    assert search.input_value() == "Event MIX_1" and result.input_value() == "Note only"
    assert visible.count() == 1 and "Event MIX_1" in visible.inner_text()
    page.click("[data-league=cfb]")
    assert search.input_value() == result.input_value() == ""
    assert visible.count() == 1 and "Event 2" in visible.inner_text()
    page.close()
    assert not errors, errors


def notebook_schedule_change(browser, url, width):
    errors = []
    page = open_review(browser, url, width, errors)
    page.evaluate("""() => {
      d.outcomes = {};
      notes["nfl/2026/FIRST"] = {
        away:"Hosts", home:"Visitors", note:"Original", chance:"0",
        start:"2026-10-01T09:00:00Z", forecastAt:"2026-10-01T08:00:00Z"
      };
    }""")
    page.click("nav [data-page=Saved]")
    assert page.input_value("#chance") == ""
    assert "Hosts vs Visitors" in page.inner_text("#originalEstimate")
    assert page.get_attribute("#chance", "aria-describedby") == "originalEstimate"
    for target in ["#write", "nav [data-page=Board]"]:
        page.fill("#note", target)
        page.click(target)
        stored = page.evaluate(
            "JSON.parse(localStorage.getItem(storage))['nfl/2026/FIRST']"
        )
        assert stored["chance"] == "0" and stored["note"] == target
        assert stored["start"] == "2026-10-01T09:00:00Z"
        assert stored["forecastAt"] == "2026-10-01T08:00:00Z"
        assert [stored["away"], stored["home"]] == ["Hosts", "Visitors"]
    page.click("[data-game=FIRST]")
    page.fill("#chance", "105")
    page.click("#write")
    assert page.locator("#originalEstimate").count() == 1
    assert page.evaluate('notes["nfl/2026/FIRST"].chance === "0"')
    page.fill("#chance", "0")
    page.click("#write")
    assert not page.locator("#originalEstimate").count()
    assert not page.get_attribute("#chance", "aria-describedby")
    assert page.evaluate("""() => {
        const r = notes["nfl/2026/FIRST"];
        return r.chance === "0" && r.start === d.games[0].time &&
          r.home === "Hosts" && r.forecastAt === new Date().toISOString();
    }""")
    page.close()
    assert not errors, errors


def notebook_comparison(browser, url, width):
    errors = []
    page = open_review(browser, url, width, errors)
    page.evaluate("""() => {
      const start="2026-10-01T09:00:00.000000001Z";
      const forecastAt="2026-10-01T05:00:00-04:00";
      const record={away:"Visitors",home:"Hosts",start,forecastAt,
        chance:"0",note:"Private example"};
      const same="2026-10-01T05:00:00.000000001-04:00";
      d.outcomes={
        LOSS:[same,"Visitors","Hosts",0,7],
        E1:[forecastAt,"Hosts","Visitors",31,17],
        LATE:[forecastAt,"Hosts","Visitors",31,17]
      };
      d.notebookChecks={
        E10:{time:"2026-10-01T09:00:00.000000002Z",pair:["Other","Hosts"]},
        UNKNOWN:{time:"2026-10-01T08:30:00Z",pair:null},
        SWAP:{time:same,pair:["Hosts","Visitors"]},
        FIRST:{time:null,pair:["Visitors","Hosts"]}
      };
      for (const id of ["LOSS","E1","E10","SWAP","UNKNOWN"])
        notes["nfl/2026/"+id]={...record};
      notes["nfl/2026/LATE"]={...record,forecastAt:start};
      notes["nfl/2026/FIRST"]={...record,away:"<img src=x>"};
      window.beforeSchedule=JSON.stringify([d,notes,localStorage.getItem(storage)]);
    }""")
    page.click("nav [data-page=Saved]")
    assert "Mean Brier score 1.0000" in page.inner_text(".record")
    assert page.locator("[data-book-schedule]").count() == 5
    page.fill("#note", "Keep draft")
    page.select_option("#bookFilter", "Schedule changed")
    for event, source, expected in [
        ("E1", "Result matchup", [
            "Team order reversed", "Earlier start", "Saved at the revised start"
        ]),
        ("E10", "Weekly matchup", [
            "Away team differs", "Later start", "09:00:00.000000002 UTC",
            "Saved before the revised start",
        ]),
        ("SWAP", "Weekly matchup", ["Team order reversed", "Same start"]),
        ("UNKNOWN", "Weekly matchup", [
            "Teams unavailable", "Earlier start", "Saved after the revised start"
        ]),
        ("FIRST", "Weekly matchup", ["<img src=x>", "Start unavailable"]),
    ]:
        page.fill("#bookQuery", "Event " + event)
        button = page.get_by_role(
            "button", name="Compare schedules for event " + event, exact=True
        )
        button.press("Enter")
        dialog = page.get_by_role("dialog", name="Schedule comparison")
        text = dialog.inner_text()
        assert all(label in text for label in expected)
        assert "09:00:00.000000001 UTC" in text and "09:00:00 UTC" in text
        assert "31–17" not in text and "Private example" not in text
        assert "0% for the original second team" in text
        assert "excluded from your Brier score" in text
        if event in ("E1", "SWAP"):
            assert dialog.locator("section strong").all_inner_texts() == [
                "Visitors vs Hosts", "Hosts vs Visitors"
            ]
        assert not dialog.locator("img").count()
        assert dialog.locator("h3").all_inner_texts() == ["Saved matchup", source]
        assert dialog.evaluate("e=>e.scrollWidth<=e.clientWidth")
        page.keyboard.press("Escape")
        # A closed dialog leaves the accessibility tree before its close
        # handler removes the element. Wait for removal before reusing the ID.
        page.locator("#bookSchedule").wait_for(state="detached")
        expect(button).to_be_focused()
        assert page.input_value("#bookQuery") == "Event " + event
        assert page.input_value("#bookFilter") == "Schedule changed"
        assert page.input_value("#note") == "Keep draft"
        assert page.inner_text("#bookCount") == "1 of 7 entries"
    assert page.evaluate("""dirty && document.documentElement.scrollWidth<=innerWidth &&
      beforeSchedule===JSON.stringify([d,notes,localStorage.getItem(storage)])""")
    page.evaluate("delete d.notebookChecks.FIRST")
    page.locator('[data-book-schedule="FIRST"]').press("Enter")
    assert not page.locator("#bookSchedule").count()
    page.close()
    assert not errors, errors


def notebook_precision(browser, url, width):
    """Cutoffs, result identity, editing and backup checks share one clock."""
    errors = []
    page = open_review(browser, url, width, errors)
    page.evaluate("""() => {
      const start="2026-10-01T00:00:00.123456+00:00";
      const forecastAt="2026-09-30T20:00:00.123455-04:00";
      const record={start,forecastAt,edited:start,away:"Visitors",home:"Hosts",
        note:"Original",chance:"0"};
      const moved="2026-10-01T00:00:00.123457Z";
      const equivalent="2026-10-01T05:30:00.123456000+05:30";
      const final=[equivalent,"Visitors","Hosts",0,7];
      d.outcomes={LOSS:final,MOVED:[moved,...final.slice(1)],EXACT:final,LATE:final};
      d.notebookChecks={GAP:{time:moved,pair:["Visitors","Hosts"]}};
      notes={
        "nfl/2026/LOSS":record,
        "nfl/2026/MOVED":{...record},
        "nfl/2026/GAP":{...record},
        "nfl/2026/EXACT":{...record,forecastAt:equivalent},
        "nfl/2026/LATE":{...record,forecastAt:moved},
        "nfl/2026/FIRST":{...record,start:"2026-10-02T18:00:00.000001Z"}
      };
      d.games[0].time="2026-10-02T18:00:00+00:00";
      d.notebookChecks.FIRST={time:d.games[0].time,pair:["Visitors","Hosts"]};
      persist();
    }""")
    assert page.evaluate("""() => {
      const a=notes["nfl/2026/LOSS"];
      const b={...a,start:d.outcomes.LOSS[0],forecastAt:"2026-10-01T00:00:00.1234550Z"};
      return !bookDifferences(a,b).length &&
        grade({...a,forecastAt:"2026-10-01T00:00:00.123455999Z"},d.outcomes.LOSS).score===1 &&
        grade({...a,forecastAt:"2026-10-01T00:00:00.123456001Z"},d.outcomes.LOSS).label==="After cutoff" &&
        bookUTC("2024-02-29T23:59Z")==="2024-02-29 23:59:00 UTC" &&
        !startPassed("2026-10-01T12:00:00.000001Z") &&
        startPassed("2026-10-01T12:00:00Z");
    }""")
    page.click("nav [data-page=Saved]")
    assert "6 saved · 1 graded" in page.inner_text(".record")
    assert "Mean Brier score 1.0000" in page.inner_text(".record")
    assert page.input_value("#chance") == ""
    warning = page.inner_text("#originalEstimate")
    assert "18:00:00.000001 UTC" in warning and "18:00:00 UTC" in warning
    page.fill("#note", "Keep the estimate")
    page.click("#write")
    saved = page.evaluate("JSON.parse(localStorage.getItem(storage))")
    assert saved["nfl/2026/FIRST"]["start"].endswith(".000001Z")
    assert saved["nfl/2026/FIRST"]["forecastAt"] == "2026-09-30T20:00:00.123455-04:00"
    page.select_option("#bookFilter", "After cutoff")
    assert page.inner_text("#bookCount") == "2 of 6 entries"
    page.select_option("#bookFilter", "Schedule changed")
    assert page.inner_text("#bookCount") == "3 of 6 entries"
    rows = page.locator("#bookRows tbody tr:visible")
    assert "Result start · 2026-10-01 00:00:00.123457 UTC" in rows.first.inner_text()
    assert "Weekly start · 2026-10-01 00:00:00.123457 UTC" in rows.nth(1).inner_text()
    page.select_option("#bookFilter", "Graded")
    rows.locator("summary").press("Enter")
    assert "00:00:00.123455 UTC" in rows.inner_text()
    assert "00:00:00.123456 UTC" in rows.inner_text()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.close()
    assert not errors, errors


def notebook_conflicts(browser, url, width):
    errors = []
    page = open_review(browser, url, width, errors)
    saved = dict(
        note="Original",
        chance="0",
        away="Visitors",
        home="Hosts",
        start="2026-10-01T09:00:00Z",
        forecastAt="2026-10-01T08:00:00Z",
        edited="2026-10-01T08:01:00Z",
    )
    loss, other, same, added = (
        "nfl/2026/LOSS",
        "cfb/2026/OTHER",
        "cfb/2026/SAME",
        "nba/2026-27/NEW",
    )
    original = {loss: saved, other: saved, same: saved}
    page.evaluate(
        """entries => {
        notes = entries;
        d.outcomes = {LOSS:[notes["nfl/2026/LOSS"].start,"Visitors","Hosts",0,7]};
        persist();
    }""",
        original,
    )
    page.click("nav [data-page=Saved]")

    def upload(entries, status):
        page.get_by_text("Move notes to another snapshot", exact=True).click()
        payload = json.dumps(dict(format="pes-notes-1", entries=entries)).encode()
        page.set_input_files(
            "#importBook",
            dict(name="test.json", mimeType="application/json", buffer=payload),
        )
        expect(page.locator("#bookStatus")).to_contain_text(status)

    changed = dict(
        saved,
        note="<img src=x onerror=alert(1)>",
        chance="100",
        forecastAt="2026-10-01T09:00:00Z",
    )
    equivalent = dict(
        saved, edited=BASE.isoformat(), chance="0.00", start="2026-10-01T05:00:00-04:00"
    )
    moved = dict(
        saved, start=BASE.isoformat(), away="Hosts", home="Visitors", chance=""
    )
    upload(
        [[loss, changed], [same, equivalent], [added, saved], [other, moved]], "Added 1"
    )
    assert page.evaluate("document.activeElement.id === 'bookStatus'")
    assert "Matching 1" in page.inner_text("#bookStatus")
    assert "Conflicts 2" in page.inner_text("#bookStatus")
    assert "Mean Brier score 1.0000" in page.inner_text(".record")
    assert page.evaluate("JSON.parse(localStorage.getItem(storage))") == {
        **original,
        added: saved,
    }
    page.click("#bookConflicts summary")
    assert "0%" in page.inner_text("#conflictRows") and "100%" in page.inner_text(
        "#conflictRows"
    )
    assert changed["note"] in page.inner_text("#conflictRows")
    assert not page.locator("img").count()
    assert "Estimate time" in page.inner_text("#conflictRows")
    assert "Visitors vs Hosts" in page.inner_text("#conflictEntry")
    assert page.locator("#conflictRows tbody tr").count() == 3
    page.focus("#conflictEntry")
    page.keyboard.press("ArrowDown")
    assert page.evaluate("document.activeElement.id === 'conflictEntry'")
    assert "No estimate" in page.inner_text("#conflictRows")
    assert "Scheduled start" in page.inner_text("#conflictRows")
    assert "First team" in page.inner_text("#conflictRows")
    assert "Second team" in page.inner_text("#conflictRows")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.evaluate("notes") == {**original, added: saved}
    precise = dict(
        saved,
        start="2026-10-01T05:00:00.000001-04:00",
        forecastAt="2026-10-01T08:00:00.000002Z",
    )
    upload([[loss, precise]], "Conflicts 1")
    page.locator("#bookConflicts summary").press("Enter")
    assert page.locator("#conflictRows tbody tr").count() == 2
    assert "09:00:00.000001 UTC" in page.inner_text("#conflictRows")
    assert "08:00:00.000002 UTC" in page.inner_text("#conflictRows")
    assert page.evaluate("notes") == {**original, added: saved}
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    # A different estimate time matters even when probability and note match.
    undated = dict(saved)
    del undated["forecastAt"]
    upload([[loss, undated]], "Conflicts 1")
    page.click("#bookConflicts summary")
    assert page.locator("#conflictRows tbody tr").count() == 1
    assert "Missing" in page.inner_text("#conflictRows")
    upload([["nfl/2026/BAD", saved], [loss, changed], [loss, saved]], "Could not")
    assert not page.locator("#bookConflicts").count()
    assert page.input_value("#importBook") == ""
    for bad in [
        "2026-02-29T08:00:00Z",
        "2026-10-01T08:00:00",
        "2026-10-01T08:00:00.1234567891Z",
        "2026-10-01T08:00:00+25:00",
    ]:
        invalid = dict(saved, forecastAt=bad)
        upload([["nfl/2026/OK", saved], ["nfl/2026/BAD", invalid]], "Could not")
        assert page.evaluate("notes") == {**original, added: saved}
        assert page.evaluate("r=>grade(r,d.outcomes.LOSS).label", invalid) == "Unverified time"
    # A read completed after leaving and returning must not affect the new view.
    page.evaluate("""() => {
        File.prototype.text = () => new Promise(resolve => { window.finish = resolve; });
    }""")
    page.set_input_files(
        "#importBook", dict(name="late.json", mimeType="application/json", buffer=b"{}")
    )
    expect(page.locator("#importBook")).to_be_disabled()
    page.click("nav [data-page=Board]")
    page.click("nav [data-page=Saved]")
    page.evaluate(
        "data => window.finish(JSON.stringify(data))",
        dict(format="pes-notes-1", entries=[["nfl/2026/LATE", saved]]),
    )
    assert not page.inner_text("#bookStatus")
    assert page.evaluate("notes") == {**original, added: saved}
    page.close()
    assert not errors, errors


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as p:
        path = Path(folder) / "synthetic.html"
        path.write_text(review(), encoding="utf8")
        browser = p.chromium.launch(
            executable_path=os.getenv("CHROME"), args=["--disable-gpu"]
        )
        for width in [360, 768, 1280]:
            probability_coverage(browser, path.as_uri(), width)
            locate_board_event(browser, path.as_uri(), width)
            coverage_navigation(browser, path.as_uri(), width)
            upcoming_files(browser, path.as_uri(), width)
            board_conflicts(browser, path.as_uri(), width)
            frozen_starts(browser, path.as_uri(), width)
            frozen_later(browser, path.as_uri(), width)
            schedule_context(browser, path.as_uri(), width)
            fractional_freshness(browser, path.as_uri(), width)
            reminder_timing(browser, path.as_uri(), width)
            early_score_checks(browser, path.as_uri(), width)
            score_reminders(browser, path.as_uri(), width)
            pending_file_plans(browser, path.as_uri(), width)
            frozen_score_checks(browser, path.as_uri(), width)
            frozen_reminders(browser, path.as_uri(), width)
            exercise(browser, path.as_uri(), width)
            filter_impact(browser, path.as_uri(), width)
            weekly_only(browser, path.as_uri(), width)
            overdue_weeks(browser, path.as_uri(), width)
            shared_weekly_starts(browser, path.as_uri(), width)
            gap_file_age(browser, path.as_uri(), width)
            gap_lookup(browser, path.as_uri(), width)
            large_gap_filters(browser, path.as_uri(), width)
            frozen_gaps(browser, path.as_uri(), width)
            notebook_results(browser, path.as_uri(), width)
            notebook_lookup(browser, path.as_uri(), width)
            notebook_refresh(browser, path.as_uri(), width)
            notebook_elapsed(browser, path.as_uri(), width)
            notebook_unverified(browser, path.as_uri(), width)
            notebook_evidence(browser, path.as_uri(), width)
            notebook_schedule_change(browser, path.as_uri(), width)
            notebook_comparison(browser, path.as_uri(), width)
            notebook_precision(browser, path.as_uri(), width)
            notebook_conflicts(browser, path.as_uri(), width)
            print(width, "passed")
        browser.close()
