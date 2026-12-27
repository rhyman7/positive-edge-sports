"""Offline comparison with synthetic events in a disposable browser tab."""

from copy import deepcopy
from datetime import datetime, timedelta
import json
import os
import sys
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

START = "2026-01-01T18:00:00+00:00"
EARLIER = "2026-01-02T18:00:00+00:00"
CURRENT = "2026-01-03T18:00:00+00:00"


def snapshot(rows):
    return dict(
        weeklyV1=rows,
        season=2026,
        evaluation=dict(finals=sum(r[-1] is not None for r in rows)),
        audit=dict(
            weeklyCount=len(rows), verified=sum(isinstance(r[-1], list) for r in rows)
        ),
    )


def fixture(key, result=None, away="V", start=START, week=1, home="H"):
    return [str(key), week, away, home, start, result]


def compare(
    t,
    rows,
    expected,
    built=EARLIER,
    season=2026,
    truncate=False,
    index=None,
    overdue=None,
    undated=None,
    checks=None,
    gaps=None,
    sources=None,
):
    old = {**snapshot(rows), "season": season, **(sources or {})}
    if index is not None:
        old["audit"]["inventory"] = index
    if overdue is not None:
        old["audit"]["overdue"] = overdue
    if undated is not None:
        old["audit"]["undated"] = undated
    if checks is not None:
        old["notebookChecks"] = checks
        old["audit"]["gaps"] = gap_rows(rows, checks) if gaps is None else gaps
    if truncate:
        old["weeklyV1"] = rows[:-1]
    payload = json.dumps(dict(built=built, leagues={t.evaluate("league"): old}))
    html = f"<script>const data={payload};\nwindow.executed=true;</script>"
    t.set_input_files(
        "#priorReview",
        dict(name="earlier.html", mimeType="text/html", buffer=html.encode()),
    )
    expect(t.locator("#priorReview")).to_have_value("")
    expect(t.locator("#changeStatus")).to_contain_text(expected)


def inventory(rows, updated=EARLIER):
    weeks = []
    for number in sorted({r[1] for r in rows}):
        results = [r[-1] for r in rows if r[1] == number]
        weeks.append(
            dict(
                week=number,
                updated=updated,
                games=len(results),
                verified=sum(isinstance(x, list) for x in results),
                missing=results.count(None),
                undated=sum(r[4] is None for r in rows if r[1] == number),
                unverified=results.count("unverified"),
            )
        )
    return {"weeks": weeks}


def compare_opponents(t):
    """A named team can still lack a weekly key. Keep revisions separate."""
    start = "2026-01-15T18:00:00+00:00"
    moved = "2026-01-15T18:00:00.000001+00:00"
    pairs = [
        (("TBD", "H"), ("A", "H")),
        (("B", "TBD"), ("B", "H")),
        (("TBD", "TBD"), ("C", "H")),
        (("TBD", "TBD"), ("D", "TBD")),
        (("E", "H"), ("TBD", "H")),
        (("F", "TBD"), ("TBD", "TBD")),
        (("TBD", "H"), ("G", "Z")),  # Named side also changed.
        (("TBD", "H"), ("H", "TBD")),
        (("TBD", "H"), ("h", "H")),
        (("TBD", "H"), (" tba ", "H")),
        (("TBD", "H"), (None, "H")),
        (("TBD", "H"), ("K", "H")),  # Different kickoff.
        (("TBD", "H"), ("L", "H")),  # Different week.
        (("TBD", "H"), ("M", "H")),  # No kickoff.
        (("TBD", "H"), ("TBD", "H")),
    ]

    def review(side):
        rows = [
            fixture(i, away=pair[side][0], home=pair[side][1],
                    week=int(i == 2), start=None if i == 14 else start)
            for i, pair in enumerate(pairs, 1)
        ]
        if side:
            rows[11][4] = moved
            rows[12][1] = 1
        result = snapshot(rows)
        keys = [[r[0], "pending" if "TBD" in r[2:4] else "present"] for r in rows]
        if side:
            keys[0][1] = "away"
        index = inventory(rows)
        if side:
            index["weeks"][1]["updated"] = CURRENT
        result["audit"].update(inventory=index, weeklyKeysV1=keys[::-1])
        return result

    before, after = review(0), review(1)
    t.evaluate("""([review,built])=>{
        d=review;
        data.built=built;
        window.savedOpponents=JSON.stringify([d,notes,localStorage]);
    }""", [after, CURRENT])
    compare(t, before["weeklyV1"], "14 changed events", sources=before)
    control = t.get_by_role("combobox", name="Filter by listing change")
    assert control.count() == 1
    status = t.inner_text("#changeStatus")
    assert "Newly verified IDs · 0" in status
    assert "Prior board-only games confirmed" not in status
    assert not t.locator("#changeKeys").count()
    shown = t.locator("#changeRows tbody th")
    for label, ids in [
        ("Both teams now named", ["1", "2", "3"]),
        ("One team now named", ["4"]),
        ("Team back to TBD", ["5", "6"]),
        ("Other weekly changes", [str(i) for i in range(7, 15)]),
    ]:
        control.select_option(label=f"{label} · {len(ids)}")
        assert shown.all_inner_texts() == ids
    control.select_option("Both teams now named")
    assert "Away key missing" in t.inner_text("#changeRows")
    assert "Both keys present" in t.inner_text("#changeRows")
    assert "18:00:00 UTC" in t.inner_text("#changeRows")
    t.select_option("#changeClock", "Same")
    assert shown.all_inner_texts() == ["1", "3"]
    t.select_option("#changeClock", "")
    t.select_option("#changeWeek", "1")
    assert shown.all_inner_texts() == ["2"]
    t.select_option("#changeWeek", "")
    t.fill("#eventLookup", "Event 4")
    t.get_by_role("button", name="Weekly changes (filtered)", exact=True).press("Enter")
    expect(control).to_be_focused()
    control.select_option("One team now named")
    assert shown.all_inner_texts() == ["4"]
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("savedOpponents===JSON.stringify([d,notes,localStorage])")
    del before["audit"]["weeklyKeysV1"]
    compare(t, before["weeklyV1"], "14 changed events", sources=before)
    control.select_option("Team back to TBD")
    assert "Both keys present" not in t.inner_text("#changeRows")
    assert shown.all_inner_texts() == ["5", "6"]

    # A final in the newer file belongs to a revised listing. The earlier
    # pending matchup cannot earn a verification from the new team codes.
    pending = [fixture(1, away="TBD"), fixture(2, away="TBD", home="TBD")]
    named = [fixture(1, [0, 7]), fixture(2, "unverified")]
    t.evaluate("review=>{d=review}", snapshot(named))
    compare(t, pending, "2 changed events")
    control.select_option(label="Both teams now named · 2")
    t.select_option("#changeResult", "gained")
    assert shown.all_inner_texts() == ["1"]
    assert "Verified on revised listing" in t.inner_text("#changeRows")
    t.select_option("#changeResult", "")
    assert "Unverified score added" in t.inner_text("#changeRows")
    compare(t, named, "0 changed events")
    assert not control.count()


def compare_team_keys(t):
    """Compare presence only, independently of archive verification."""
    old = [fixture(i, week=0) for i in range(1, 10)]
    old[6][4] = None
    old[7][2] = "TBD"
    new = deepcopy(old)
    new[1][-1] = [0, 7]
    new[3][4] = "2026-01-01T18:00:00.000001+00:00"
    new[4][1] = 1
    new[5][2:4] = ["H", "V"]
    prior = ["present", "away", "home", "away", "away", "away", "home", "pending", "both"]
    current = ["away", "present", "away", "present", "present", "present", "present", "pending", "away"]

    def keys(states):
        return [[str(i), state] for i, state in enumerate(states, 1)]

    review = snapshot(new)
    review["audit"].update(inventory=inventory(new), weeklyKeysV1=keys(current))
    t.evaluate("""([review, built])=>{
      data.built=built;
      d=review;
      window.beforeKeys=JSON.stringify([d,notes,localStorage]);
    }""", [review, CURRENT])

    def upload(index, message="7 changed events", **extra):
        earlier = {**snapshot(old), **extra}
        earlier["audit"]["inventory"] = inventory(old)
        if index is not None:
            earlier["audit"]["weeklyKeysV1"] = index
        compare(t, old, message, sources=earlier)

    upload(keys(prior))
    key_filter = t.get_by_role("combobox", name="Filter by weekly team key change")
    assert key_filter.count() == 1
    rows = t.locator("#changeRows tbody tr")
    key_filter.select_option(label="All key changes · 4")
    assert rows.locator("th").all_inner_texts() == ["1", "2", "3", "9"]
    assert "Away key missing" in rows.first.inner_text()
    assert "Home key missing" in rows.nth(2).inner_text()
    assert "Both keys missing" in rows.last.inner_text()
    assert "Same weekly timestamp" in rows.first.inner_text()
    assert "Newly verified IDs · 1" in t.inner_text("#changeStatus")
    key_filter.select_option(label="Newly missing · 2")
    assert rows.locator("th").all_inner_texts() == ["1", "3"]
    t.select_option("#changeResult", "gained")
    assert rows.count() == 0
    key_filter.select_option(label="Restored · 3")
    assert rows.count() == 1 and rows.locator("th").inner_text() == "2"
    t.select_option("#changeResult", "")
    t.select_option("#changeWeek", "0")
    t.select_option("#changeClock", "Same")
    assert rows.locator("th").all_inner_texts() == ["2", "3", "9"]
    t.select_option("#changeWeek", "")
    t.fill("#eventLookup", "Event 1")
    t.get_by_role("button", name="Weekly changes (filtered)", exact=True).press("Enter")
    expect(key_filter).to_be_focused()
    key_filter.select_option("missing")
    assert rows.count() == 1 and rows.locator("th").inner_text() == "1"
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("beforeKeys===JSON.stringify([d,notes,localStorage])")
    upload(None, "4 changed events")
    assert "Team key comparison unavailable" in t.inner_text("#changeStatus")
    assert not key_filter.count()
    for bad in [keys(prior)[:-1], keys(prior)[:-1]+[["1", "home"]],
                keys(prior)[1:]+[["1", "<img src=x>"]], keys(prior)[:-1]+[["9", "pending"]]]:
        upload(bad, "Cannot compare")
        assert not t.locator("#changeRows, #changeKeys, #scheduleComparison img").count()
    for extra in (dict(unresolved=0), dict(outcomes={"2": [START, "V", "H", 7, 0]}),
                  dict(notebookChecks={"3": {"pair": ["Visitors", "Hosts"]}})):
        upload(keys(prior), "Cannot compare", **extra)
    upload(keys(prior))
    assert key_filter.count() == 1
    compare(t, new, "0 changed events", sources=review)
    assert not key_filter.count() and "Weekly team key changes · 0" in t.inner_text("#changeStatus")


def compare_persistent_keys(t):
    """A side must be missing in both reviews of the same timed matchup."""
    rows = [fixture(i, "unverified", week=0) for i in range(1, 11)]
    rows[0][2] = "<img src=x>"
    rows[5][2] = "H"
    rows[6][4:] = [None, None]
    rows[7][2], rows[7][-1] = "TBD", None
    rows[8][1] = 1
    states = ["away", "home", "both", "away", "both", "away", "home", "pending", "away", "home"]

    def review(games, keys):
        result = snapshot(games)
        result["audit"].update(
            inventory=inventory(games),
            weeklyKeysV1=[[g[0], key] for g, key in zip(games, keys)],
        )
        return result

    current = review(rows, states)
    current["audit"]["inventory"]["weeks"][0]["updated"] = CURRENT
    t.evaluate("""review=>{
      d=review;
      window.beforeKeys=JSON.stringify([d,notes,localStorage]);
    }""", current)
    earlier = review(rows, states)
    compare(t, rows, "0 changed events", sources=earlier)
    panel = t.locator("#persistentKeyChanges")
    assert panel.count() == 1
    panel.locator(":scope > summary").press("Enter")
    shown = panel.locator("tbody th")
    assert shown.all_inner_texts() == ["1", "2", "3", "4", "5", "9", "10"]
    assert "<img src=x>" in panel.inner_text() and not panel.locator("img").count()
    assert not t.locator("#changeRows, #changeKeys").count()
    control = t.get_by_role("combobox", name="Filter persistent team keys")
    control.select_option(label="Same weekly timestamp · 1")
    assert shown.all_inner_texts() == ["9"]
    t.fill("#eventLookup", "Event 1")
    t.get_by_role("button", name="Persistent team keys (filtered)").press("Enter")
    expect(control).to_be_focused()
    control.select_option(label="Newer weekly timestamp · 6")
    assert shown.all_inner_texts() == ["1"]
    panel.locator("tbody summary").press("Enter")
    assert "2026-01-03 18:00:00 UTC" in panel.inner_text()
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("beforeKeys===JSON.stringify([d,notes,localStorage])")

    old = deepcopy(rows)
    old[0][4] = "2026-01-01T18:00:00.000001+00:00"
    old[1][1] = 1
    old[2][2:4] = ["H", "V"]
    prior = states.copy()
    prior[3:5] = ["both", "home"]
    prior[8:] = ["home", "present"]
    earlier = review(old, prior)
    del earlier["audit"]["inventory"]
    compare(t, old, "7 changed events", sources=earlier)
    panel.locator(":scope > summary").press("Enter")
    assert shown.all_inner_texts() == ["4", "5"]
    assert "Update times unavailable" in panel.inner_text()
    control.select_option(label="Away key missing · 1")
    assert shown.all_inner_texts() == ["4"]
    control.select_option(label="Home key missing · 1")
    assert shown.all_inner_texts() == ["5"]
    assert "Weekly team key changes · 4" in t.inner_text("#changeStatus")
    compare(t, rows, "0 changed events")
    assert not panel.count()


def compare_key_results(t):
    """Current gap evidence must agree with the listing and archive check."""
    rows = [
        fixture(1, "unverified", week=0),
        fixture(2, start="2026-01-03T12:00:00+00:00"),
        fixture(3, start="2026-01-03T12:00:00.000001+00:00"),
        fixture(4, start="2026-01-03T19:00:00+00:00"),
        fixture(5, [7, 0]),
        fixture(6, "unverified"),
    ]
    keys = [[r[0], "away" if r[0] != "2" else "home"] for r in rows]
    old = snapshot(rows)
    old["audit"].update(weeklyKeysV1=keys, inventory=inventory(rows))
    current = deepcopy(old)
    checks = {
        r[0]: dict(time=r[4], updated=CURRENT, overdue=r[0] == "2",
                   archive="No entry", reason="Missing weekly team key")
        for r in rows if r[0] in ("1", "2", "6")
    }
    gaps = gap_rows(rows, checks)
    for gap, key in zip(gaps, ("1", "2", "6")):
        gap.update(id=key, missingKeySide=dict(keys)[key], archiveWeek="absent",
                   reason={"1": "Archive entry missing", "2": "Post-kickoff file missing score",
                           "6": "<img src=x>"}[key])
    current["audit"].update(gaps=gaps[::-1], inventory=inventory(rows, CURRENT))
    current["notebookChecks"] = checks
    t.evaluate("""review=>{
      d=review;
      window.savedKeys=JSON.stringify([d,notes,localStorage]);
    }""", current)
    compare(t, rows, "0 changed events", sources=old)
    panel = t.locator("#persistentKeyChanges")
    panel.locator(":scope > summary").press("Enter")
    result = panel.get_by_role("combobox", name="Current result for persistent team keys")
    assert result.count() == 1
    shown = panel.locator("tbody th")
    # The overdue listing and inconsistent reason also say "absent".
    # Neither can join the current archive group.
    result.select_option(label="Week file absent · 1")
    assert shown.all_inner_texts() == ["1"]
    result.select_option(label="Unverified final · 2")
    assert shown.all_inner_texts() == ["1", "6"]
    panel.get_by_text("Archive entry missing", exact=True).press("Enter")
    assert "Week file absent" in panel.inner_text()
    assert "Check for an original archive file" in panel.inner_text()
    assert "Reason unavailable" in panel.inner_text() and not panel.locator("img").count()
    t.select_option("#persistentKeyFilter", "Home key missing")
    assert not shown.count() and "Choose Any result" in t.inner_text("#persistentKeyCount")
    t.select_option("#persistentKeyFilter", "")
    t.fill("#eventLookup", "Event 2")
    t.get_by_role("button", name="Persistent team keys (filtered)").press("Enter")
    expect(result).to_be_focused()
    result.select_option(label="Overdue score · 1")
    assert shown.all_inner_texts() == ["2"]
    panel.get_by_text("Post-kickoff file missing score", exact=True).press("Enter")
    assert "Check a newer weekly file" in panel.inner_text()
    t.locator("#clearEvent").press("Enter")
    for label, key in [("First six hours", "3"), ("Before kickoff", "4"), ("Verified", "5")]:
        result.select_option(label=label + " · 1")
        assert shown.all_inner_texts() == [key]
        assert "Archive ·" not in panel.inner_text()
    assert t.evaluate("savedKeys===JSON.stringify([d,notes,localStorage])")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    # Even a complete earlier gap cannot supply missing current evidence.
    t.evaluate("delete d.audit.gaps; delete d.notebookChecks")
    earlier = deepcopy(old)
    earlier["audit"]["gaps"] = [dict(g, updated=EARLIER) for g in gaps if g["final"]]
    earlier["notebookChecks"] = {k: dict(checks[k], updated=EARLIER) for k in ("1", "6")}
    compare(t, rows, "0 changed events", sources=earlier)
    panel.locator(":scope > summary").press("Enter")
    assert "Reason unavailable" in panel.inner_text()
    assert "Archive entry missing" not in panel.inner_text()
    assert not result.locator("optgroup").count()
    t.evaluate("d=JSON.parse(savedKeys)[0]; d.audit.gaps[0].time=d.weeklyV1[1][4]")
    compare(t, rows, "Cannot compare", sources=old)
    assert not panel.count()


def compare_archive_weeks(t):
    """Only current, identified missing entries can explain a weekly final."""
    labels = {
        "absent": "Week file absent",
        "present": "Week file present",
        "uncertain": "Week mapping uncertain",
        "reconstructed": "Reconstructed week file",
    }
    states = [*labels, None, "<img src=x>", "present", "present"]
    games = [fixture(i, "unverified", week=i-1) for i in range(1, 9)]
    old = [fixture(i, week=i-1) for i in range(1, 8)] + games[-1:]
    keys = [[r[0], "away"] for r in games]
    earlier = snapshot(old)
    earlier["audit"].update(weeklyKeysV1=keys, inventory=inventory(old))
    current = snapshot(games)
    checks = {
        key: dict(time=START, updated=CURRENT, overdue=False,
                  archive="No score" if key == "7" else "No entry")
        for key, _ in keys
    }
    gaps = []
    for (key, _), gap, state in zip(keys, gap_rows(games, checks), states):
        gap.update(id=key, missingKeySide="away",
                   reason="Archive score missing" if key == "7" else "Archive entry missing")
        if state is not None:
            gap["archiveWeek"] = state
        gaps.append(gap)
    current["audit"].update(weeklyKeysV1=keys, inventory=inventory(games, CURRENT), gaps=gaps[::-1])
    current["notebookChecks"] = checks
    t.evaluate("""review=>{
      d=review;
      window.savedWeeks=JSON.stringify([d,notes,localStorage]);
    }""", current)
    compare(t, old, "7 changed events", sources=earlier)
    t.locator("#persistentKeyChanges > summary").press("Enter")
    for prefix, selector in [("persistentKey", "#persistentKeyResult"), ("change", "#changeReason")]:
        control = t.locator(selector)
        group = control.locator("optgroup")
        assert group.count() == 1
        assert group.get_attribute("label") == "Unverified finals without an archive entry"
        assert group.locator("option").count() == 4
        ids = t.locator(f"#{prefix}Rows tbody th")
        for i, label in enumerate(labels.values(), 1):
            expected = ["2", "8"] if i == 2 and prefix == "persistentKey" else [str(i)]
            control.select_option(label=f"{label} · {len(expected)}")
            assert sorted(ids.all_inner_texts()) == expected
        control.select_option("Week file absent")
        assert not t.locator("#scheduleComparison img").count()
        assert "<img src=x>" not in control.inner_text()
    t.select_option("#changeWeek", "1")
    assert t.inner_text("#changedCount") == "0 of 7 changed events"
    t.select_option("#changeWeek", "0")
    assert t.locator("#changeRows tbody th").all_inner_texts() == ["1"]
    t.fill("#eventLookup", "Event 2")
    t.get_by_role("button", name="Persistent team keys (filtered)").press("Enter")
    expect(t.locator("#persistentKeyResult")).to_be_focused()
    t.select_option("#persistentKeyResult", "Week file present")
    assert t.locator("#persistentKeyRows tbody th").all_inner_texts() == ["2"]
    assert t.evaluate("savedWeeks===JSON.stringify([d,notes,localStorage])")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    t.evaluate("d.audit.gaps.forEach(row=>delete row.archiveWeek)")
    compare(t, old, "7 changed events", sources=earlier)
    assert not t.locator("#persistentKeyResult optgroup, #changeReason optgroup").count()
    assert "Archive entry missing · 6" in t.inner_text("#changeReason")


def compare_week_coverage(t, sport):
    """Week coverage may change while every archive ID stays missing."""
    weeks = [0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
    games = []
    for i, week in enumerate(weeks):
        away = chr(65 + i)
        key = f"2026_{week:02d}_{away}_Z" if sport == "nfl" else str(i + 1)
        games.append(fixture(key, None if i == 10 else "unverified", away, START, week, "Z"))
    ids = [g[0] for g in games]

    def review(rows, states):
        result = snapshot(rows)
        checks = {g[0]: dict(time=g[4], updated=EARLIER, overdue=g[-1] is None,
                             archive="No entry") for g in rows}
        gaps = gap_rows(rows, checks)
        for g, gap, state in zip(rows, gaps, states):
            gap.update(id=g[0], reason="Archive entry missing" if gap["final"]
                       else "Post-kickoff file missing score")
            if state:
                gap["archiveWeek"] = state
        result["notebookChecks"] = checks
        result["audit"].update(gaps=gaps[::-1], inventory=inventory(rows))
        return result

    before = ["absent", "absent", "present", "uncertain", "reconstructed",
              "present", None, "<img src=x>", "present", "absent", "absent"]
    after = ["present", "present", "absent", "present", "present",
             "reconstructed", "present", "present", "present", "reconstructed", "present"]
    current = review(games, after)
    t.evaluate("""([review, built])=>{
      data.built=built;
      d=review;
      window.coverageBaseline=JSON.stringify([d,notes,localStorage]);
    }""", [current, CURRENT])
    prior = review(games, before)
    compare(t, games, "0 changed events", sources=prior)
    status = t.inner_text("#changeStatus")
    assert "Archive status changes · 0 of 11" in status
    assert "Archive week coverage · 7 affected games across 6 weeks" in status
    assert "Unavailable · 2" in status
    panel = t.locator("#archiveFileChanges")
    panel.locator(":scope > summary").press("Enter")
    shown = panel.locator("tbody th")
    assert shown.all_inner_texts() == ids[:6] + [ids[9]]
    assert not panel.locator("img").count() and "<img" not in panel.inner_text()
    assert "Same weekly timestamp" in panel.inner_text()
    control = t.locator("#archiveFileFilter")
    control.select_option(label="Week 0 · 2")
    assert shown.all_inner_texts() == ids[:2]
    t.fill("#eventLookup", ids[2])
    t.get_by_role("button", name="Archive week coverage (filtered)").press("Enter")
    expect(control).to_be_focused()
    control.select_option("File now absent")
    assert shown.all_inner_texts() == [ids[2]]
    assert "Week file present" in panel.inner_text() and "Week file absent" in panel.inner_text()
    t.locator("#clearEvent").press("Enter")
    control.select_option("File now supplied")
    assert shown.all_inner_texts() == ids[:2] + [ids[9]]
    control.select_option("Mapping changed")
    assert shown.all_inner_texts() == [ids[3]]
    control.select_option("Original entries now present")
    assert shown.all_inner_texts() == [ids[4]]
    control.select_option("Now reconstructed only")
    assert shown.all_inner_texts() == [ids[5]]
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("coverageBaseline===JSON.stringify([d,notes,localStorage])")
    # Conflicting week evidence must suppress both IDs in week zero.
    prior["audit"]["gaps"][-1]["archiveWeek"] = "present"
    compare(t, games, "0 changed events", sources=prior)
    assert "Unavailable · 4" in t.inner_text("#changeStatus")
    assert "Week 0" not in control.inner_text()
    moved = deepcopy(games)
    moved[2][4] = "2026-01-01T18:00:00.000001+00:00"
    compare(t, moved, "1 changed event", sources=review(moved, before))
    assert ids[2] not in shown.all_text_contents()
    compare(t, games, "0 changed events", sources=current)
    assert not panel.count()
    legacy = review(games, before)
    for gap in legacy["audit"]["gaps"]:
        del gap["id"]
    compare(t, games, "0 changed events", sources=legacy)
    assert not panel.count() and "Unavailable · 10" in t.inner_text("#changeStatus")


def compare_archive_transitions(t, sport):
    """An archive ID can appear or disappear without verifying the matching weekly final."""
    rows = []
    for i, away in enumerate("ABCDEFG"):
        week = i if i < 6 else 0
        key = f"2026_{week:02d}_{away}_Z" if sport == "nfl" else str(i + 1)
        rows.append(fixture(key, None if i == 5 else "unverified", away, START, week, "Z"))
    ids = [r[0] for r in rows]

    def review(labels, reasons):
        result = snapshot(rows)
        checks = {
            key: dict(time=START, updated=EARLIER, overdue=i == 5, archive=labels[i])
            for i, key in enumerate(ids)
        }
        gaps = [dict(g, id=key, reason=reason)
                for g, key, reason in zip(gap_rows(rows, checks), ids, reasons)]
        result["audit"].update(gaps=gaps[::-1], inventory=inventory(rows))
        result["notebookChecks"] = checks
        return result

    earlier = review(["No entry"] * 7, ["Archive entry missing"] * 7)
    for gap, state in zip(reversed(earlier["audit"]["gaps"]),
                          ["absent", "present", "reconstructed", "uncertain", "<img src=x>"]):
        gap["archiveWeek"] = state
    current = review(
        ["Results unavailable", "Score recorded", "Reconstructed archive", "Invalid score",
         "Incomplete score", "No score", "No entry"],
        ["Archive score missing", "Score conflict", "Reconstructed archive", "Score conflict",
         "<img src=x>", "Post-kickoff file missing score", "Archive entry missing"],
    )
    t.evaluate("""review=>{
      d=review;
      window.savedEntries=JSON.stringify([d,notes,localStorage]);
    }""", current)
    compare(t, rows, "0 changed events", sources=earlier)
    assert "Archive status changes · 6 of 7" in t.inner_text("#changeStatus")
    panel = t.locator("#evidenceChanges")
    panel.locator(":scope > summary").press("Enter")
    shown = panel.locator("tbody th")
    control = t.locator("#evidenceWeek")
    assert control.count() == 1
    t.select_option("#evidenceFilter", label="New entry still unverified · 5")
    assert shown.all_inner_texts() == ids[:5]
    assert "<img" not in panel.inner_text() and not panel.locator("img").count()
    control.select_option(label="Earlier · Week file absent · 1")
    assert shown.all_inner_texts() == ids[:1]
    panel.locator("tbody summary").press("Enter")
    assert "Results unavailable" in panel.inner_text()
    assert "Archive score missing" in panel.inner_text()
    assert "Check the original archive" in panel.inner_text()
    t.fill("#eventLookup", ids[1])
    t.select_option("#evidenceFilter", "")
    t.get_by_role("button", name="Archive changes (filtered)").press("Enter")
    expect(control).to_be_focused()
    control.select_option("Earlier · Week file present")
    assert shown.all_inner_texts() == [ids[1]]
    panel.locator("tbody summary").press("Enter")
    assert "recorded scores disagree" in panel.inner_text()
    t.locator("#clearEvent").press("Enter")
    control.select_option("Earlier · Week mapping uncertain")
    assert shown.all_inner_texts() == [ids[3]]
    panel.locator("tbody summary").press("Enter")
    assert "valid score before comparing" in panel.inner_text()
    control.select_option("Earlier coverage unavailable")
    assert shown.all_inner_texts() == [ids[4]]
    assert "Reason unavailable" in panel.inner_text()
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("savedEntries===JSON.stringify([d,notes,localStorage])")
    # Reverse the two archives. Only paired finals qualify, even if the
    # earlier entry had a score or the current week cannot be identified.
    t.evaluate("""review=>{
      d=review;
      window.savedEntries=JSON.stringify([d,notes,localStorage]);
    }""", earlier)
    compare(t, rows, "0 changed events", sources=current)
    assert "Newly verified IDs · 0" in t.inner_text("#changeStatus")
    panel.locator(":scope > summary").press("Enter")
    t.select_option("#evidenceFilter", label="Entry now missing · 5")
    assert shown.all_inner_texts() == ids[:5]
    assert "<img" not in panel.inner_text() and not panel.locator("img").count()
    control.select_option(label="Current · Week file absent · 1")
    assert shown.all_inner_texts() == ids[:1]
    assert "Earlier reason · Archive score missing" in panel.inner_text()
    panel.locator("tbody summary").press("Enter")
    assert "original archive file for this week" in panel.inner_text()
    t.fill("#eventLookup", ids[1])
    t.select_option("#evidenceFilter", "")
    t.get_by_role("button", name="Archive changes (filtered)").press("Enter")
    expect(control).to_be_focused()
    control.select_option("Current · Week file present")
    assert shown.all_inner_texts() == [ids[1]]
    assert "Earlier reason · Score conflict" in panel.inner_text()
    panel.locator("tbody summary").press("Enter")
    assert "Check the event ID" in panel.inner_text()
    t.locator("#clearEvent").press("Enter")
    control.select_option("Current · Reconstructed week file")
    assert shown.all_inner_texts() == [ids[2]]
    assert "Earlier reason · Reconstructed archive" in panel.inner_text()
    control.select_option("Current · Week mapping uncertain")
    panel.locator("tbody summary").press("Enter")
    assert "Check the week numbering" in panel.inner_text()
    control.select_option("Current coverage unavailable")
    assert shown.all_inner_texts() == [ids[4]]
    assert "Earlier reason · Reason unavailable" in panel.inner_text()
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("savedEntries===JSON.stringify([d,notes,localStorage])")

    # Opposite directions in one comparison. An unchanged gap contradicts
    # the first game's file status, so it cannot support specific advice.
    before, after = deepcopy(current), deepcopy(earlier)
    key = ids[1]
    old, new = before["notebookChecks"], after["notebookChecks"]
    old[key], new[key] = new[key], old[key]
    old, new = before["audit"]["gaps"], after["audit"]["gaps"]
    old[-2], new[-2] = new[-2], old[-2]
    new[0]["archiveWeek"] = "present"
    moved = "2026-01-01T18:00:00.000001+00:00"
    before["weeklyV1"][2][4] = before["notebookChecks"][ids[2]]["time"] = old[-3]["time"] = moved
    t.evaluate("review=>{d=review}", after)
    compare(t, rows, "Archive status changes · 5 of 6", sources=before)
    panel.locator(":scope > summary").press("Enter")
    t.select_option("#evidenceFilter", label="Entry now missing · 3")
    control.select_option("Current coverage unavailable")
    assert shown.all_inner_texts() == [ids[0], ids[4]]
    panel.locator("tbody summary").first.press("Enter")
    assert "original archive file for this week" not in panel.inner_text()
    control.select_option("Earlier · Week file present")
    assert not shown.count()
    t.select_option("#evidenceFilter", label="New entry still unverified · 1")
    assert shown.all_inner_texts() == [ids[1]]

    t.evaluate("review=>{d=review}", earlier)
    legacy = deepcopy(current)
    for gap in legacy["audit"]["gaps"]:
        del gap["id"]
    compare(t, rows, "0 changed events", sources=legacy)
    panel.locator(":scope > summary").press("Enter")
    t.select_option("#evidenceFilter", "Entry now missing")
    assert panel.inner_text().count("Earlier reason · Reason unavailable") == 5

    t.evaluate("review=>{d=review}", current)
    for gap in earlier["audit"]["gaps"]:
        del gap["id"]
    compare(t, rows, "0 changed events", sources=earlier)
    assert "Earlier coverage unavailable · 5" in control.text_content()
    compare(t, rows, "0 changed events", sources=current)
    assert not panel.count()


def compare_later_freshness(t, sport):
    """An unchanged later schedule can age even when its files do not move."""
    cutoff = "2026-01-10T18:00:00+00:00"
    beyond = "2026-01-10T18:00:00.000001+00:00"
    later = "2026-01-11T18:00:00+00:00"
    stale = "2026-01-02T17:59:59.999999+00:00"
    old = "2026-01-01T17:59:59.999999+00:00"

    def game(week, away, start=beyond):
        key = f"2026_{week:02d}_{away}_Z" if sport == "nfl" else str(ord(away[0]))
        return fixture(key, away=away, week=week, home="Z", start=start)

    rows = [
        game(0, "A", later), game(1, "B"), game(2, "C"), game(3, "D"),
        game(4, "E"), game(0, "F"), game(0, "G", cutoff), game(0, "H", None),
        game(0, "TBA"),
    ]
    ids = [r[0] for r in rows]
    before, after = inventory(rows), inventory(rows)
    for item, prev, now in zip(before["weeks"], [START, old, old, EARLIER, EARLIER],
                               [START, EARLIER, stale, stale, CURRENT]):
        item["updated"] = prev
        after["weeks"][item["week"]]["updated"] = now
    current = snapshot(rows)
    current["audit"]["inventory"] = after
    t.evaluate("""([review,built])=>{
        d=review;
        data.built=built;
        window.savedLater=JSON.stringify([d,notes,localStorage]);
    }""", [current, CURRENT])
    compare(t, rows, "0 changed events", index=before)
    panel = t.locator("#laterAgeChanges")
    assert panel.count() == 1
    assert "6 of 7 matched" in panel.inner_text()
    assert "4 over 24 hours across 3 weeks" in panel.inner_text()
    panel.locator("summary").press("Enter")
    assert "Unresolved teams · 1" in panel.inner_text()
    shown = panel.locator("tbody th")

    def ordered(indexes):
        return [ids[i] for i in sorted(indexes, key=lambda i: (rows[i][4], ids[i]))]

    assert shown.all_inner_texts() == ordered(range(6))
    assert "18:00:00.000001 UTC" in panel.inner_text()
    assert "17:59:59.999999Z" in panel.inner_text()
    for label, indexes in [
        ("Still within 24 hours", [4]), ("Now within 24 hours", [1]),
        ("Still over 24 hours", [2]), ("Now over 24 hours", [3, 5, 0]),
        ("Currently over 24 hours", [2, 3, 5, 0]),
    ]:
        t.select_option("#laterAgeFilter", label)
        assert shown.all_inner_texts() == ordered(indexes)
    direction = t.locator("#laterAgeDirection")
    direction.select_option(label="Newer · 3")
    assert shown.all_inner_texts() == [ids[2]]
    t.fill("#eventLookup", "Event " + ids[3])
    assert not shown.count()
    t.select_option("#laterAgeFilter", "")
    t.get_by_role("button", name="Later file age (filtered)").press("Enter")
    expect(direction).to_be_focused()
    direction.select_option("Older")
    assert shown.all_inner_texts() == [ids[3]]
    t.locator("#clearEvent").press("Enter")
    direction.select_option("Same")
    assert shown.all_inner_texts() == [ids[5], ids[0]]
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")

    revised = deepcopy(rows)
    revised[1][4] = cutoff
    if sport == "cfb":
        revised[2][2:4] = ["Z", "C"]
    else:
        revised[2] = game(2, "X")
    revised.pop(3)
    compare(t, revised, "changed events", index=inventory(revised))
    panel.locator("summary").press("Enter")
    assert "No matching earlier listing · 3" in panel.inner_text()
    assert shown.all_inner_texts() == ordered([4, 5, 0])
    compare(t, rows, "0 changed events")
    assert not panel.count()
    assert "File times unavailable · 6" in t.inner_text("#scheduleComparison")
    assert t.evaluate("savedLater===JSON.stringify([d,notes,localStorage])")


def compare_shared_freshness(t, sport):
    """File age can change even if every board match stays the same."""
    first = "2026-01-03T18:00:00.000001+00:00"
    last = "2026-01-09T18:00:00+00:00"
    entry = "2026-01-09T18:00:00.000001+00:00"
    stale = "2026-01-02T17:59:59.999999+00:00"

    def game(week, away, start):
        key = f"2026_{week:02d}_{away}_Z" if sport == "nfl" else str(ord(away[0]))
        return fixture(key, away=away, home="Z", week=week, start=start)

    rows = [
        game(1, "A", last), game(1, "B", first), game(2, "C", first),
        game(3, "D", last), game(1, "E", CURRENT), game(1, "F", entry),
        game(1, "G", None), game(1, "TBD", first),
    ]
    a, b, c, d, elapsed, entering, _, pending = [r[0] for r in rows]

    def review(built, starts, updates):
        states = {a: "Shown", b: "Absent", c: "Withheld", d: "Hidden",
                  pending: "Withheld", starts: "Shown"}
        result = board_snapshot(rows, states, built, board_only=False)
        audit = result["audit"]
        for week in audit["inventory"]["weeks"]:
            week["updated"] = updates[week["week"] - 1]
        times = {r[0]: updates[r[1] - 1] for r in rows}
        for item in audit["starts"] + result["games"] + result["weeklyListings"]:
            item["weeklyAt"] = times[item["id"]]
        return result

    prior = review(EARLIER, elapsed, [stale, START, EARLIER])
    current = review(CURRENT, entering, [stale, EARLIER, START])
    t.evaluate("""([review,built])=>{
        d=review;
        data.built=built;
        window.savedShared=JSON.stringify([d,notes,localStorage]);
    }""", [current, CURRENT])
    compare(t, rows, "0 changed events", sources=prior)
    assert not t.locator("#boardChanges, #laterAgeChanges").count()
    assert t.locator("#entryRows tbody th").all_text_contents() == [entering]
    panel = t.locator("#sharedAgeChanges")
    assert "4 of 5 matched" in panel.inner_text(timeout=2000)
    assert "3 over 24 hours across 2 weeks" in panel.inner_text()
    panel.locator("summary").press("Enter")
    assert "Unresolved teams · 1" in panel.inner_text()
    shown = panel.locator("tbody th")
    assert shown.all_inner_texts() == [b, c, a, d]
    age = t.locator("#sharedAgeFilter")
    age.select_option("Still within 24 hours")
    assert shown.all_inner_texts() == [c]
    age.select_option("Now over 24 hours")
    direction = t.locator("#sharedAgeDirection")
    direction.select_option("Same")
    assert shown.all_inner_texts() == [b, a]
    coverage = t.locator("#sharedAgeCoverage")
    coverage.select_option("Board match")
    assert shown.all_inner_texts() == [a]
    t.fill("#eventLookup", "Event " + b)
    t.get_by_role("button", name="Upcoming file age (filtered)").press("Enter")
    expect(coverage).to_be_focused()
    coverage.select_option("Schedule only")
    assert shown.all_inner_texts() == [b]
    t.locator("#clearEvent").press("Enter")
    direction.select_option("")
    age.select_option("")
    for value, key in [("Withheld", c), ("Absent and hidden", d)]:
        coverage.select_option(value)
        assert shown.all_inner_texts() == [key]
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")

    # Weekly evidence remains useful without either board audit.
    standalone = snapshot(rows)
    standalone["audit"]["inventory"] = current["audit"]["inventory"]
    assert t.evaluate("savedShared===JSON.stringify([d,notes,localStorage])")
    t.evaluate("review=>{d=review}", standalone)
    revised = deepcopy(rows)
    revised[0][4] = entry
    revised.pop(1)
    if sport == "cfb":
        revised[1][1] = 4
        revised[2][2:4] = ["Z", "D"]
    compare(t, revised, "changed events", index=inventory(revised))
    assert not coverage.count()
    assert shown.all_text_contents() == ([] if sport == "cfb" else [c, d])
    omitted = 4 if sport == "cfb" else 2
    assert f"No matching earlier listing · {omitted}" in t.text_content("#scheduleComparison")
    compare(t, rows, "0 changed events")
    assert not panel.count()
    assert "File times unavailable · 4" in t.inner_text("#scheduleComparison")


def compare_frozen_freshness(t, sport):
    """Shared IDs can describe different matchups from the original forecast."""
    starts = ["2026-01-09T18:00:00+00:00", "2026-01-09T18:00:00.000001+00:00",
              "2026-01-10T18:00:00.000001+00:00"]
    rows, audit = [], []
    for i, away in enumerate("ABCDEFGHI"):
        key = f"2026_01_{away}_Z" if sport == "nfl" else str(i + 1)
        start = starts[i // 3]
        rows.append(fixture(key, away=away, home="Z", start=start))
        if i % 3 == 2:
            continue
        original = dict(id=key, away=away, home="Z", time=start, weeklyAt=START,
                        status="Pending", reason="Awaiting kickoff", overdue=False)
        if i % 3 == 1:
            original.update(status="Schedule changed", reason="Team order or kickoff differs")
            if i == 1:
                original["time"] = starts[1]
            elif i == 4:
                original.update(away="Z", home=away)
            else:
                original["home"] = "<img src=x>"
        audit.append(original)

    def review(count, built):
        states = {r[0]: "Shown" for r in rows[:count]}
        review = board_snapshot(rows, states, built, board_only=False)
        review["audit"]["inventory"] = inventory(rows, START)
        for item in review["games"] + review["audit"]["starts"]:
            item["weeklyAt"] = START
        return review

    prior = review(3, EARLIER)
    prior["forward"] = {"size": 99}  # Imported forecasts never establish membership.
    current = review(6, CURRENT)
    current["forward"] = dict(
        frozen_snapshot([])["forward"], size=6, audit=audit[::-1],
        counts={"Pending": 3, "Schedule changed": 3},
    )
    t.evaluate("""([review,built])=>{
        d=review;
        data.built=built;
        window.beforeFreshness=JSON.stringify([d,notes,localStorage]);
    }""", [current, CURRENT])
    compare(t, rows, "0 changed events", sources=prior)
    for i, (prefix, reason) in enumerate([
        ("sharedAge", "Kickoff changed"),
        ("entry", "Team order reversed"),
        ("laterAge", "Home team differs"),
    ]):
        exact, revised, outside = [r[0] for r in rows[3*i:3*i+3]]
        panel = t.locator(f"#{prefix}Changes")
        assert "Exact frozen matchups · 1 (1 over 24 hours)" in panel.inner_text()
        panel.locator("summary").press("Enter")
        panel.locator(f"#{prefix}Direction").select_option("Same")
        age = "entryAge" if prefix == "entry" else prefix + "Filter"
        t.select_option("#" + age, "Now over 24 hours")
        frozen = panel.locator(f"#{prefix}Frozen")
        shown = panel.locator("tbody th")
        frozen.select_option(label="Exact matchup · 1")
        assert shown.all_inner_texts() == [exact]
        t.fill("#eventLookup", "Event " + revised)
        assert not shown.count()
        t.locator("#eventLinks button").press("Enter")
        expect(frozen).to_be_focused()
        frozen.select_option(label="Revised matchup · 1")
        assert shown.all_inner_texts() == [revised]
        assert reason in panel.inner_text()
        assert not panel.locator("img").count()
        if i == 0:
            assert "18:00:00.000001 UTC" in panel.inner_text()
        t.locator("#clearEvent").press("Enter")
        frozen.select_option(label="Outside sample · 1")
        assert shown.all_inner_texts() == [outside]
        assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("beforeFreshness===JSON.stringify([d,notes,localStorage])")

    # A file exactly 24 hours old is still within the limit. Original
    # membership remains available even if the earlier forecast is absent.
    del prior["forward"]
    t.evaluate("""time=>{
        d.audit.inventory.weeks[0].updated=time;
        for(const r of [...d.games,...d.audit.starts,...d.forward.audit]) r.weeklyAt=time;
    }""", EARLIER)
    compare(t, rows, "0 changed events", sources=prior)
    for prefix in ["entry", "sharedAge", "laterAge"]:
        assert "Exact frozen matchups · 1 (0 over 24 hours)" in t.inner_text(f"#{prefix}Changes")

    # Suppress all three classifications together, even with zero weekly changes.
    t.evaluate("d.forward.audit[0].id=d.forward.audit[1].id")
    compare(t, rows, "Frozen roster could not be validated", sources=prior)
    for prefix in ["entry", "sharedAge", "laterAge"]:
        assert not t.locator(f"#{prefix}Frozen").count()
        assert t.locator(f"#{prefix}Rows tbody th").count() == 3
        assert "Exact frozen matchups" not in t.locator(f"#{prefix}Changes").text_content()
    prior["forward"] = current["forward"]
    t.evaluate("delete d.forward")
    compare(t, rows, "0 changed events", sources=prior)
    assert not t.locator("#entryFrozen, #sharedAgeFrozen, #laterAgeFrozen").count()


def compare_sources(t, sport):
    """A newer HTML build can contain an older board with identical games."""
    rows = [fixture("2026_01_V_H" if sport == "nfl" else 1)]
    tick = "2026-01-02T17:59:59.999999+00:00"
    current = dict(snapshot(rows), generated=tick, ratedAt=CURRENT, reportTime=None)
    current["audit"]["inventory"] = inventory(rows, CURRENT)
    t.evaluate(
        """([current, built])=>{
          data.built=built;
          d={...current,games:[],audit:{...current.audit,starts:[],expected:0}};
          window.beforeSources=JSON.stringify([d,notes]);
        }""",
        [current, CURRENT],
    )
    old = dict(generated=EARLIER, ratedAt=START)
    if sport == "nfl":
        old["reportTime"] = START
    compare(t, rows, "0 changed events", index=inventory(rows), sources=old)
    status = t.inner_text("#changeStatus")
    assert "Board update moved backward" in status
    assert "Older weekly updates · none" in status
    clocks = t.locator("#sourceChanges")
    assert clocks.evaluate("el=>el.open")
    board = clocks.locator("tbody tr").first
    assert (
        "Older update" in board.inner_text() and "Over 24 hours" in board.inner_text()
    )
    assert "17:59:59.999999Z" in board.inner_text()
    assert "Newer update" in clocks.locator("tbody tr").nth(1).inner_text()
    assert "Over 24 hours" not in clocks.locator("tbody tr").nth(1).inner_text()
    assert ("Report missing" in clocks.inner_text()) == (sport == "nfl")
    assert t.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert t.evaluate("window.beforeSources===JSON.stringify([d,notes])")
    t.focus("#sourceChanges summary")
    t.keyboard.press("Enter")
    assert not clocks.evaluate("el=>el.open")
    t.keyboard.press("Enter")
    assert clocks.evaluate("el=>el.open")

    # A newer board can still be stale. The label is fixed to the build,
    # independent of the device clock and unrelated to score changes.
    compare(t, rows, "0 changed events", sources=dict(generated=START))
    assert "Newer update" in board.inner_text()
    assert "Board was over 24 hours old" in t.inner_text("#changeStatus")
    assert "moved backward" not in t.inner_text("#changeStatus")
    assert "Report missing" not in clocks.inner_text()

    # An unchanged board reaches exactly 24 hours while the weekly clock retreats.
    t.evaluate(
        """updated=>{
      d.generated=updated;
      d.audit.inventory.weeks[0].updated="2026-01-01T18:00:00+00:00";
      if(league==="nfl") d.reportTime=updated;
    }""",
        EARLIER,
    )
    compare(t, rows, "0 changed events", index=inventory(rows), sources=old)
    status = t.inner_text("#changeStatus")
    assert "Older weekly updates · 1" in status
    assert "Board update moved backward" not in status
    assert t.locator("#weekChanges tbody tr").count() == 1
    assert (
        "Same update" in board.text_content()
        and "Over 24 hours" not in board.text_content()
    )
    if sport == "nfl":
        assert "Newer update" in clocks.locator("tbody tr").last.text_content()

    # Check file timing at the changed event, including a correction that
    # does not advance the weekly update. Never substitute the board clock.
    moved = [fixture(rows[0][0], start="2026-01-01T17:00:00+00:00")]
    for index, expected in [
        (inventory(moved), "Older weekly timestamp"),
        (inventory(moved, START), "Same weekly timestamp"),
        (None, "Update times unavailable"),
    ]:
        compare(
            t, moved, "1 changed event.", index=index, sources=dict(generated=START)
        )
        assert "Kickoff changed" in t.inner_text("#changeRows")
        assert expected in t.inner_text("#changeRows")
        assert t.locator("#changeClock").count() == int(index is not None)
        assert t.locator("#changeRows .warning").count() == int(index is not None)
    # Ratings can roll back while the board advances. A legacy review can
    # lack source times entirely, which cannot establish an update order.
    t.evaluate("at=>{d.ratedAt=at}", START)
    compare(t, rows, "0 changed events", sources=dict(generated=START, ratedAt=EARLIER))
    assert "Ratings update moved backward" in t.inner_text("#changeStatus")
    assert "Newer update" in board.inner_text()
    compare(t, rows, "0 changed events")
    assert "Cannot compare" in board.text_content()
    assert "Board time unavailable" in t.inner_text("#changeStatus")
    assert "moved backward" not in t.inner_text("#changeStatus")
    for bad in [
        dict(generated=None),
        dict(generated="2026-01-02T18:00:00.000001+00:00"),
        dict(generated="2026-02-30T00:00:00+00:00"),
        dict(ratedAt=CURRENT),
        dict(generated="<img src=x onerror=alert(1)>"),
    ] + ([dict(reportTime=CURRENT)] if sport == "nfl" else []):
        compare(t, rows, "Cannot compare", sources=bad)
        assert not t.locator("#scheduleComparison *").count()
    t.evaluate("at=>{d.generated=at}", "2026-01-03T18:00:00.000001+00:00")
    compare(t, rows, "Cannot compare", sources=old)
    assert not t.locator("#scheduleComparison *").count()


def board_snapshot(rows, states, built, *, board_only=True):
    """Synthetic audit with an independent schedule-only list and board-only card."""
    end = (datetime.fromisoformat(built) + timedelta(days=7)).isoformat()
    updated = min(EARLIER, built)
    data = snapshot(rows)
    cards, listings, starts = [], [], []
    for key, _, away, home, start, _ in rows:
        if key not in states:
            continue
        status = states[key]
        hidden = status in ("Withheld", "Hidden")
        reason = {
            "Shown": "Teams and kickoff agree",
            "Withheld": "Kickoffs differ",
            "Absent": "Schedule only",
            "Hidden": "No team mapping",
        }[status]
        identity = dict(id=key, away=away, home=home, time=start, weeklyAt=updated)
        starts.append(
            dict(
                **identity,
                status="Absent" if status == "Hidden" else status,
                hidden=hidden,
                reason=reason,
            )
        )
        if status == "Shown":
            cards.append(dict(**identity, codes=[away, home], matched=True))
        if status == "Absent":
            listings.append(dict(**identity, codes=[away, home], scheduleOnly=True))
    if board_only:
        extra = dict(id="99", time=end, weeklyAt=None, away="C", home="D", codes=["C", "D"])
        starts.append(
            dict(**extra, status="Board only", hidden=False, reason="No weekly listing")
        )
        cards.append(dict(**extra, matched=False))
    data.update(games=cards, weeklyListings=listings, generated=updated)
    data["audit"].update(
        end=end,
        starts=starts,
        expected=len(states),
        onlyBoard=int(board_only),
        matched=sum(s["status"] == "Shown" for s in starts),
        hidden=sum(s["hidden"] for s in starts),
        absent=sum(s["status"] == "Absent" for s in starts),
        withheld=sum(s["status"] == "Withheld" for s in starts),
        inventory=inventory(rows, updated),
    )
    return data


def compare_later_board(t):
    """Equal board totals can conceal a swap across two unchanged schedules."""
    edge = "2026-01-10T18:00:00+00:00"
    after = "2026-01-10T18:00:00.000001+00:00"
    games = [fixture(i, start=after) for i in range(1, 8)] + [
        fixture(8, start=edge), fixture(9, start=after, home="TBD"),
    ]
    old = board_snapshot(games, {}, EARLIER, board_only=False)
    current = board_snapshot(games[::-1], {"8": "Absent"}, CURRENT, board_only=False)
    for data, matched, withheld in [(old, "1358", "46"), (current, "235", "16")]:
        data["games"].extend(
            dict(id=i, codes=["V", "H"], time=edge if i == "8" else after,
                 weeklyAt=EARLIER, matched=True)
            for i in matched
        )
        data["conflicts"] = len(withheld)
        data["audit"]["excludedBoard"] = [
            dict(id=i, time=edge, away="<img src=x>", home="H", reason="Kickoffs differ")
            for i in withheld
        ]
    old["weeklyV1"] = deepcopy(games)
    old["weeklyV1"][4][3] = "X"
    old["games"][2]["codes"] = ["V", "X"]
    t.evaluate("current=>{d=current; window.savedBoard=JSON.stringify([d,notes])}", current)

    def upload(prior):
        compare(t, prior["weeklyV1"], "1 changed event", sources=prior)
        t.locator("#laterAgeChanges summary").press("Enter")

    upload(old)
    assert "Board matches lost · 1 · Gained · 1" in t.inner_text("#laterAgeChanges summary")
    select = t.locator("#laterAgeBoard")
    expect(select.locator("option")).to_have_text([
        "Any board change", "Board match lost · 1", "Board match gained · 1",
        "Other status change · 1", "Still matched · 1", "Still withheld · 1",
        "Still no upcoming entry · 1",
    ])
    rows = t.locator("#laterAgeRows")
    assert not rows.locator("img").count()
    assert "<img src=x>" in rows.inner_text()
    select.press("ArrowDown")
    expect(select).to_be_focused()
    assert rows.locator("tbody th").all_inner_texts() == ["1"]
    assert "Kickoffs differ" in rows.inner_text()
    for value, key in [("Board match gained", "2"), ("Other status change", "4")]:
        select.select_option(value)
        assert rows.locator("tbody th").all_inner_texts() == [key]
    t.fill("#eventLookup", "2")
    assert not rows.locator("tbody th").count()
    select.select_option("Board match gained")
    assert rows.locator("tbody th").all_inner_texts() == ["2"]
    t.fill("#eventLookup", "")
    t.locator("#entryChanges summary").press("Enter")
    assert "Earlier board · Matched" in t.inner_text("#entryRows")
    assert "Schedule only" in t.inner_text("#entryRows")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    for edit in [
        lambda d: d["audit"].pop("excludedBoard"),
        lambda d: d["games"][0].update(codes=["H", "V"]),
        lambda d: d["games"][0].update(time=edge),
        lambda d: d["audit"]["excludedBoard"][0].update(id="1"),
        lambda d: d["audit"]["excludedBoard"][0].update(away={}),
    ]:
        invalid = deepcopy(old)
        edit(invalid)
        upload(invalid)
        assert not select.count()
        assert rows.locator("tbody th").count() == 6
        assert "Board comparison unavailable" in t.inner_text("#laterAgeChanges")
        assert "Earlier board ·" not in t.locator("#entryRows").text_content()
    assert t.evaluate("window.savedBoard===JSON.stringify([d,notes])")


def compare_board(t):
    edge = "2026-01-09T18:00:00+00:00"
    after = "2026-01-09T18:00:00.000001+00:00"
    inside = "2026-01-03T18:00:00.000001+00:00"
    games = [fixture(i, start=inside) for i in range(1, 6)] + [
        fixture(6, start=CURRENT),
        fixture(7, start=edge),
        fixture(8, start=after),
    ]
    old = board_snapshot(
        games,
        {
            "1": "Shown",
            "2": "Shown",
            "3": "Absent",
            "4": "Hidden",
            "5": "Shown",
            "6": "Shown",
            "7": "Withheld",
        },
        EARLIER,
    )
    # Already on the earlier board, but just outside its audited window.
    old["games"].append(dict(id="8", time=after, matched=True,
                             codes=["V", "H"], weeklyAt=EARLIER))
    current = board_snapshot(
        games[::-1],
        {
            "1": "Absent",
            "2": "Withheld",
            "3": "Shown",
            "4": "Absent",
            "5": "Shown",
            "7": "Hidden",
            "8": "Shown",
        },
        CURRENT,
    )
    t.evaluate(
        """current=>{d=current; window.originalBoard=JSON.stringify([d,notes])}""",
        current,
    )

    def upload(prior, message="0 changed events", built=EARLIER):
        compare(t, prior["weeklyV1"], message, built=built, sources=prior)

    upload(old)
    status = t.inner_text("#changeStatus")
    assert "6 unchanged weekly matchups" in status
    assert t.locator("#elapsedRows tbody th").all_text_contents() == ["6"]
    assert "Board matches lost · 2" in status and "Gained · 1" in status
    assert "Entered the seven-day window · 1." in status
    assert t.locator("#entryRows tbody th").all_text_contents() == ["8"]
    assert not t.locator("#changeRows table").count()
    t.locator("#boardChanges summary").press("Enter")
    rows = t.locator("#boardRows tbody tr")
    assert rows.count() == 5
    assert "Schedule only" in t.inner_text("#boardRows")
    assert "No team mapping" in t.inner_text("#boardRows")
    assert "Kickoffs differ" in t.inner_text("#boardRows")
    t.fill("#eventLookup", "1")
    assert t.locator("#boardRows tbody th").all_inner_texts() == ["1"]
    assert "1 schedule only, 1 unavailable" in status
    assert "Same board timestamp" in t.inner_text("#boardChanges summary")
    assert not t.locator("#boardFrozen").count()
    t.select_option("#boardFilter", "Board match lost")
    t.select_option("#boardDirection", "Same")
    t.select_option("#boardAge", "Still within 24 hours")
    t.select_option("#boardCoverage", "Withheld")
    assert "hidden by current coverage" in t.inner_text("#boardCount")
    t.get_by_role("button", name="Board coverage (filtered)", exact=True).press("Enter")
    expect(t.locator("#boardCoverage")).to_be_focused()
    t.select_option("#boardCoverage", "Schedule only")
    assert t.locator("#boardRows tbody th").all_inner_texts() == ["1"]
    t.select_option("#boardCoverage", "")
    t.fill("#eventLookup", "8")
    t.get_by_role("button", name="Entering the window").press("Enter")
    expect(t.locator("#entryRows .scroll")).to_be_focused()
    assert not rows.count()
    assert t.inner_text("#changeStatus") == status
    t.fill("#eventLookup", "")
    for reason, ids in [
        ("Board match lost", ["1", "2"]),
        ("Board match gained", ["3"]),
        ("Schedule only added", ["4"]),
        ("Exclusion changed", ["7"]),
    ]:
        t.select_option("#boardFilter", reason)
        assert sorted(t.locator("#boardRows tbody th").all_inner_texts()) == ids
        assert t.inner_text("#boardCount") == f"{len(ids)} of 5 games"
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    # A weekly identity correction excludes that ID from the comparison.
    for patch in [dict(start=edge), dict(away="X"), dict(week=2)]:
        changed = board_snapshot(
            [fixture(1, **{"start": inside, **patch}), *games[1:]],
            {
                "1": "Shown",
                "2": "Shown",
                "3": "Absent",
                "4": "Hidden",
                "5": "Shown",
                "6": "Shown",
                "7": "Withheld",
            },
            EARLIER,
        )
        upload(changed, "1 changed event.")
        assert "5 unchanged weekly matchups" in t.inner_text("#changeStatus")
        assert "Board matches lost · 1" in t.inner_text("#changeStatus")

    # The earlier window ends exactly when the current one begins.
    distant = "2025-12-27T18:00:00+00:00"
    upload(board_snapshot(games, {"6": "Shown"}, distant), built=distant)
    assert "windows do not overlap" in t.inner_text("#changeStatus")
    assert "Entered the seven-day window · 7." in t.inner_text("#changeStatus")
    assert not t.locator("#boardChanges").count()
    legacy = deepcopy(old)
    for start in legacy["audit"]["starts"]:
        del start["id"]
    upload(legacy)
    assert "Board comparison unavailable" in t.inner_text("#changeStatus")
    assert not t.locator("#elapsedChanges").count()
    assert not t.locator("#entryChanges").count()
    assert not t.locator("#boardChanges").count()
    for change in [
        lambda s: s["audit"].update(end=CURRENT),
        lambda s: s["audit"].update(matched=1),
        lambda s: s["audit"]["starts"].pop(0),
        lambda s: s["audit"]["starts"][0].pop("id"),
        lambda s: s["audit"]["starts"][0].update(id="2"),
        lambda s: s["audit"]["starts"][0].update(weeklyAt=START),
        lambda s: s["audit"]["starts"][0].update(time=edge),
        lambda s: s["audit"]["starts"][0].update(away="X"),
        lambda s: s["audit"]["starts"][0].update(hidden=True),
        lambda s: s["games"][0].update(codes=["H", "V"]),
        lambda s: s["weeklyListings"].clear(),
    ]:
        bad = deepcopy(old)
        change(bad)
        upload(bad, "Cannot compare")
        assert not t.locator("#scheduleComparison *").count()
    old["audit"]["starts"][3]["reason"] = "<img src=x onerror=alert(1)>"
    upload(old)
    assert not t.locator("#boardRows img").count()
    assert t.evaluate("window.originalBoard===JSON.stringify([d,notes])")

    # A placeholder opponent cannot establish that a matchup is unchanged.
    pending = [fixture(1, start=inside, away="TBD")]
    t.evaluate(
        "current=>{d=current}", board_snapshot(pending, {"1": "Withheld"}, CURRENT)
    )
    upload(board_snapshot(pending, {"1": "Hidden"}, EARLIER))
    assert "No unchanged weekly matchups" in t.inner_text("#changeStatus")
    assert not t.locator("#boardChanges").count()


def compare_window_entries(t):
    """Previously indexed weekly games can enter coverage without a listing change."""
    first = "2026-01-09T18:00:00.000001+00:00"
    last = "2026-01-10T18:00:00+00:00"
    beyond = "2026-01-10T18:00:00.000001+00:00"
    rows = [
        fixture(1, start=first, away="<img src=x>"),
        fixture(10, start=first),
        fixture(2, start=first),
        fixture(3, start=last, week=2),
        fixture(4, start=beyond),
        fixture(5, start=first, home=" tBa "),
        fixture(6, start=first, away=" h "),
        fixture(7, start=None),
    ]
    states = {
        "1": "Shown", "10": "Absent", "2": "Hidden",
        "3": "Withheld", "5": "Withheld", "6": "Hidden",
    }
    current = board_snapshot(rows, states, CURRENT)
    stale = "2026-01-02T17:59:59.999999+00:00"
    current["audit"]["inventory"]["weeks"][1]["updated"] = stale
    current["audit"]["starts"][3].update(
        reason="<img src=x onerror=alert(1)>", weeklyAt=stale
    )
    t.evaluate("s=>{d=s;window.beforeEntries=JSON.stringify([d,notes,query])}", current)

    def upload(games, expected):
        earlier = board_snapshot(games[::-1], {}, EARLIER)
        compare(t, games, expected, sources=earlier)

    upload(rows, "0 changed events")
    assert "Entered the seven-day window · 4." in t.inner_text("#changeStatus")
    assert not t.locator("#boardChanges, #changeRows").count()
    t.locator("#entryChanges summary").press("Enter")
    panel = t.locator("#entryRows")
    assert not panel.locator("img").count()
    assert "<img src=x>" in panel.inner_text()
    assert "18:00:00.000001 UTC" in panel.inner_text()
    assert "Same weekly timestamp" in panel.inner_text()
    assert "Older weekly timestamp" in panel.inner_text()
    assert panel.inner_text().count("Within 24 hours") == 7
    assert panel.inner_text().count("Over 24 hours") == 1
    assert "17:59:59.999999Z" in panel.inner_text()
    for group, ids in [
        ("Board match", ["1"]),
        ("Schedule only", ["10"]),
        ("Absent and hidden", ["2"]),
        ("Withheld", ["3"]),
        ("Unavailable in Matchups", ["2", "3"]),
        ("", ["1", "10", "2", "3"]),
    ]:
        t.select_option("#entryFilter", group)
        assert sorted(panel.locator("tbody th").all_inner_texts()) == ids
        assert t.inner_text("#entryCount") == f"{len(ids)} of 4 games"
        assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")

    t.select_option("#entryAge", "Now over 24 hours")
    assert panel.locator("tbody th").all_inner_texts() == ["3"]
    t.select_option("#entryDirection", "Same")
    assert not panel.locator("tbody th").count()
    t.fill("#eventLookup", "3")
    t.get_by_role("button", name="Entering the window (filtered)").press("Enter")
    expect(t.locator("#entryDirection")).to_be_focused()
    t.select_option("#entryDirection", "Older")
    t.select_option("#entryFilter", "Unavailable in Matchups")
    assert panel.locator("tbody th").all_inner_texts() == ["3"]
    t.locator("#clearEvent").press("Enter")
    t.select_option("#entryAge", "Still within 24 hours")
    t.select_option("#entryDirection", "Same")
    assert panel.locator("tbody th").all_inner_texts() == ["2"]

    legacy = board_snapshot(rows, {}, EARLIER)
    del legacy["audit"]["inventory"]
    compare(t, rows, "0 changed events", sources=legacy)
    t.locator("#entryChanges summary").press("Enter")
    t.select_option("#entryAge", label="File times unavailable · 4")
    assert panel.locator("tbody th").count() == 4
    assert not t.locator("#entryDirection").count()

    # An added ID, a different week, a one-microsecond move and reversed
    # teams belong only to the ordinary changes table.
    revised = [
        fixture(1, start=first, week=2, away="<img src=x>"),
        fixture(10, start="2026-01-09T18:00:00.000002+00:00"),
        fixture(2, start=first, away="H", home="V"),
        *rows[4:],
    ]
    upload(revised, "4 changed events")
    assert not t.locator("#entryChanges").count()
    assert t.locator("#changeRows tbody tr").count() == 4
    upload(rows, "0 changed events")
    upload(rows + [rows[0]], "Cannot compare")
    assert not t.locator("#scheduleComparison *").count()
    assert t.evaluate("window.beforeEntries===JSON.stringify([d,notes,query])")


def compare_elapsed_forecasts(t, sport, *, cards=False):
    """An earlier listing, current final and original forecast must all agree."""
    six = "2026-01-03T12:00:00+00:00"
    moved = "2026-01-03T12:00:00.000001+00:00"

    def game(away, score=None, start=six):
        key = f"2026_01_{away}_Z" if sport == "nfl" else str(ord(away))
        return fixture(key, away=away, home="Z", start=start, result=score)

    earlier = [game(a) for a in "ABCDEFGH"] + [game("I", start=CURRENT)]
    ids = [r[0] for r in earlier]
    new = [
        game("A", [7, 3]), game("B", [0, 0]), game("C"), game("D", "unverified"),
        game("E", [7, 3], moved), game("F", [7, 3]), game("G", [7, 3]),
        game("I", start=CURRENT),
    ]
    if sport == "cfb":
        earlier[5][2:4] = ["Z", "F"]
        earlier.extend([game("J"), game("K")])
        new.extend([game("J", [7, 3]), game("K", [7, 3])])
        earlier[-1][2] = "TBD"
        if not cards:
            new[-2][1] = 2
    else:
        earlier[5][4] = moved
    if cards:
        prior = board_snapshot([game("X", start=None)], {}, EARLIER, board_only=False)
        for key, _, away, home, time, _ in earlier:
            add_card(prior, key, time, away, home)
    else:
        prior = board_snapshot(earlier, {r[0]: "Shown" for r in earlier},
                               EARLIER, board_only=False)
    prior["forward"] = {"audit": []}
    current = snapshot(new)
    current["audit"]["inventory"] = inventory(new, CURRENT)
    audit = []
    for key, _, away, home, time, result in new + [game("H")]:
        if away == "G":
            continue
        row = dict(id=key, away=away, home=home, time=time, weeklyAt=CURRENT,
                   status="Graded", outcome="Away win", archive="Score recorded",
                   reason="Scores agree", overdue=False)
        if away == "B":
            row.update(status="Tie", outcome="Tie", reason="Excluded from binary scoring")
        if away in "CDH":
            row.update(status="Unverified", outcome=None, archive="No score",
                       overdue=away == "C", reason="Archive score missing")
            if away == "H":
                row.update(weeklyAt=None, reason="No weekly listing")
        if away == "E":
            row.update(status="Schedule changed", outcome=None, time=six,
                       reason="Team order or kickoff differs")
        if away == "I":
            row.update(status="Pending", outcome=None, archive="No score",
                       reason="Awaiting kickoff")
        audit.append(row)
    current["forward"] = dict(
        frozen_snapshot([])["forward"], audit=audit[::-1], size=len(audit),
        counts={"Unverified": 3, "Schedule changed": 1, "Tie": 1, "Pending": 1},
        graded=len(audit)-6,
    )
    t.evaluate("""([review,built])=>{
        d=review;
        data.built=built;
        d.games=[]; d.generated=built; d.audit.starts=[]; d.audit.expected=0;
        window.savedElapsed=JSON.stringify([d,notes,localStorage]);
    }""", [current, CURRENT])
    compare(t, prior["weeklyV1"], "changed events", sources=prior)
    prefix = "card" if cards else "elapsed"
    panel = t.locator(f"#{prefix}Changes")
    panel.locator(":scope > summary").press("Enter")
    select = t.locator(f"#{prefix}Frozen")
    expect(select).to_have_count(1, timeout=2000)
    shown = panel.locator("tbody th")
    exact = ids[:4] + [ids[8]] + ([game("J")[0]] if cards else [])
    select.select_option(label=f"Exact matchup · {len(exact)}")
    assert sorted(shown.all_inner_texts()) == sorted(exact)
    assert "Frozen status · Pending" in panel.inner_text()
    assert "Frozen status · Tie" in panel.inner_text()
    t.select_option(f"#{prefix}Filter", "Score overdue")
    assert shown.all_inner_texts() == [ids[2]]
    assert "Frozen status · Unverified" in panel.inner_text()
    t.select_option(f"#{prefix}Filter", "")
    t.fill("#eventLookup", ids[0])
    button = panel.locator("[data-grade-event]")
    button.press("Enter")
    dialog = t.locator("#gradeReview")
    assert "Away win" in dialog.inner_text() and ids[0] in dialog.inner_text()
    t.keyboard.press("Escape")
    expect(dialog).to_have_count(0)
    expect(button).to_be_focused()
    assert select.input_value() == "Exact matchup"
    t.fill("#eventLookup", ids[5])
    t.get_by_role("button", name=("Earlier board-only starts" if cards else "Earlier starts") + " (filtered)").press("Enter")
    expect(select).to_be_focused()
    t.locator("#clearEvent").press("Enter")
    groups = [("Revised matchup", ids[4:6]), ("Outside sample", [ids[6]]),
              ("No current listing", [ids[7]])]
    if sport == "cfb":
        groups.append(("Unresolved identity", [game("K")[0]]))
        if not cards:
            groups.append(("Week changed", [game("J")[0]]))
    for label, keys in groups:
        select.select_option(label)
        assert sorted(shown.all_inner_texts()) == sorted(keys)
        assert not panel.locator("[data-grade-event]").count()
        assert "Away win" not in panel.inner_text()
        if label == "Revised matchup":
            assert "Kickoff changed" in panel.inner_text()
            if sport == "cfb":
                assert "Team order reversed" in panel.inner_text()
        assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("savedElapsed===JSON.stringify([d,notes,localStorage])")
    select.select_option("Exact matchup")
    t.fill("#eventLookup", ids[0])
    # The current roster and weekly row can still agree after a move,
    # but the displayed evidence was for the earlier kickoff.
    t.evaluate("""time=>{
        d.weeklyV1[0][4]=time;
        d.forward.audit.find(r=>r.id===d.weeklyV1[0][0]).time=time;
    }""", moved)
    button.press("Enter")
    assert not dialog.count()
    t.evaluate("d.forward.audit[0].id=d.forward.audit[1].id")
    button.press("Enter")
    assert not dialog.count()
    compare(t, prior["weeklyV1"], "Frozen roster could not be validated", sources=prior)
    assert not select.count() and not panel.locator("[data-grade-event]").count()
    assert shown.count() == len(earlier)


def compare_elapsed(t):
    """Reconcile the earlier audit by ID, independently of changed-event counts."""
    six = "2026-01-03T12:00:00+00:00"
    recent = "2026-01-03T12:00:00.000001+00:00"
    future = "2026-01-03T18:00:00.000001+00:00"
    old = [
        fixture(1, start=six), fixture(10, start=six), fixture(11, start=six),
        fixture(2, start=six), fixture(3, start=recent), fixture(4, start=CURRENT),
        fixture(5, start=six), fixture(6, start=six), fixture(7, start=six),
        fixture(8, start=six), fixture(9, start=six, away="TBD"),
        fixture(12, start=future, week=2), fixture(13, start=None),
    ]
    states = {r[0]: "Shown" for r in old if r[4]}
    states.update({"10": "Hidden", "11": "Withheld", "4": "Absent", "9": "Hidden"})
    prior = board_snapshot(old, states, EARLIER)
    new = [
        fixture(1, [0, 0], start=six), fixture(10, [7, 3], start=six),
        fixture(11, "unverified", start=six), *old[3:6],
        fixture(5, [42, 13], start=recent),
        fixture(6, [42, 13], start=six, away="H", home="V"),
        fixture(7, start=six, week=3), *old[10:],
    ]
    current = board_snapshot(new[::-1], {"12": "Shown"}, CURRENT)
    current["audit"]["inventory"]["weeks"][0]["updated"] = CURRENT
    checks = {
        "11": dict(time=six, updated=CURRENT, overdue=False, archive="No score"),
        "2": dict(time=six, updated=CURRENT, overdue=True, archive="Score recorded"),
        "7": dict(time=six, updated=EARLIER, overdue=True, archive="No entry"),
        "9": dict(time=six, updated=CURRENT, overdue=True, archive="No entry"),
    }
    current["notebookChecks"] = checks
    current["audit"]["gaps"] = [
        dict(row, id=key, reason="Archive score missing" if key == "11" else "No final")
        for key, row in zip(checks, gap_rows(new, checks))
    ]
    t.evaluate("s=>{d=s;window.beforeElapsed=JSON.stringify([d,notes,query])}", current)
    compare(t, old, "7 changed events", sources=prior)
    panel = t.locator("#elapsedChanges")
    panel.locator(":scope > summary").press("Enter")
    lookup = t.get_by_role("searchbox", name="Exact event ID")
    expect(lookup).to_have_count(1)
    lookup.fill(" Event  1 ")
    assert t.locator("#changeRows tbody th").all_inner_texts() == ["1"]
    assert t.locator("#elapsedRows tbody th").all_inner_texts() == ["1"]
    assert "1 of 7 changed events" in t.inner_text("#changedCount")
    assert t.inner_text("#elapsedCount") == "1 of 11 games"
    assert t.inner_text("#eventStatus") == "Matching tables · 2. Hidden by filters · 0."
    t.select_option("#elapsedFilter", "No score")
    assert t.inner_text("#elapsedCount") == "0 of 11 games"
    assert "Hidden by filters · 1" in t.inner_text("#eventStatus")
    panel.locator(":scope > summary").press("Enter")
    t.get_by_role("button", name="Earlier starts (filtered)").press("Enter")
    expect(t.locator("#elapsedFilter")).to_be_focused()
    t.select_option("#elapsedFilter", "Verified result")
    t.get_by_role("button", name="Weekly changes", exact=True).press("Enter")
    expect(t.locator("#changeRows .scroll")).to_be_focused()
    for invalid in ["01", "1" + "0" * 40, "<img src=x>", "V", "1.0"]:
        lookup.fill(invalid)
        assert "No matching event" in t.inner_text("#eventStatus")
        assert not t.locator(
            "#eventLinks button, #changeRows tbody tr, #elapsedRows tbody tr"
        ).count()
    lookup.fill("10")
    assert t.locator("#elapsedRows tbody th").all_inner_texts() == ["10"]
    t.locator("#clearEvent").press("Enter")
    expect(lookup).to_be_focused()
    assert t.inner_text("#elapsedCount") == "2 of 11 games"
    assert t.inner_text("#changedCount") == "7 of 7 changed events"
    assert "11 earlier starts" in panel.inner_text()
    assert "Verified 2 · Unverified finals 1 · No score 3 · Check listing 5" in panel.inner_text()
    for reason, ids in [
        ("Verified result", ["1", "10"]), ("Unverified final", ["11"]),
        ("Score overdue", ["2"]), ("First six hours", ["3", "4"]),
        ("No score", ["2", "3", "4"]), ("Listing missing", ["8"]),
        ("Unresolved identity", ["9"]),
        ("Check listing", ["5", "6", "7", "8", "9"]),
        ("Schedule changed", ["5", "6", "7"]),
    ]:
        t.select_option("#elapsedFilter", reason)
        assert sorted(panel.locator("tbody th").all_inner_texts()) == ids
        assert t.inner_text("#elapsedCount") == f"{len(ids)} of 11 games"
        if reason == "Verified result":
            assert "Verified tie" in panel.inner_text()
        if reason == "Unverified final":
            assert "Archive score missing" in panel.inner_text()
        if reason == "Score overdue":
            assert "Score recorded" in panel.inner_text()
            panel.locator(".gapTiming summary").press("Enter")
            assert "6+ hours after kickoff" in panel.inner_text()
    for label in ["Team order reversed", "Week changed", "Kickoff changed", "12:00:00.000001 UTC"]:
        assert label in panel.inner_text()
    assert "Verified" not in t.inner_text("#elapsedRows")
    assert "42" not in t.inner_text("#elapsedRows")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("window.beforeElapsed===JSON.stringify([d,notes,query])")
    prior["audit"]["starts"].pop(0)
    compare(t, old, "Cannot compare", sources=prior)
    assert not panel.count() and not lookup.count()


def add_card(review, key, time, away="V", home="H"):
    card = dict(
        id=str(key),
        time=time,
        weeklyAt=None,
        away="Visitors",
        home="Hosts",
        codes=[away, home],
    )
    review["games"].append(dict(**card, matched=False))
    if time <= review["audit"]["end"]:
        review["audit"]["onlyBoard"] += 1
        review["audit"]["starts"].append(
            dict(
                **card,
                status="Board only",
                hidden=False,
                reason="No weekly listing",
            )
        )


def compare_upcoming_cards(t):
    """Board-only changes can happen without a single weekly index change."""
    early = "2026-01-03T18:00:00.000001+00:00"
    later = "2026-01-11T18:00:00+00:00"
    moved = "2026-01-11T18:00:00.000001+00:00"
    base = [fixture(90, start=None)]
    prior = board_snapshot(base, {}, EARLIER)
    current = board_snapshot(base, {}, CURRENT)
    # The fixture's extra card 99 has the same time in both snapshots here.
    for row in (current["games"][0], current["audit"]["starts"][0]):
        row["time"] = prior["audit"]["end"]
    add_card(prior, 1, early)
    add_card(current, 10, early)
    add_card(prior, 2, later)
    add_card(current, 2, moved)
    add_card(prior, 3, later)
    add_card(current, 3, later, away="H", home="V")
    add_card(prior, 4, later, away="<img src=x>")
    add_card(current, 4, moved, away="TBD")
    add_card(prior, 5, CURRENT)
    add_card(current, 5, later)
    add_card(prior, 6, later)
    add_card(current, 6, later)
    current["games"].reverse()
    t.evaluate("s=>{d=s;window.oldCards=JSON.stringify([d,notes,query])}", current)

    def upload(source):
        compare(t, source["weeklyV1"], "0 changed events", sources=source)

    upload(prior)
    panel = t.locator("#upcomingChanges")
    assert "Upcoming board-only changes · 5" in t.inner_text("#changeStatus")
    assert not t.locator("#changeRows, #boardChanges, #elapsedChanges").count()
    assert t.locator("#cardRows tbody th").all_text_contents() == ["5"]
    panel.locator(":scope > summary").press("Enter")
    t.fill("#eventLookup", "1")
    assert t.locator("#upcomingRows tbody th").all_inner_texts() == ["1"]
    assert t.text_content("#cardCount") == "0 of 1 game"
    t.fill("#eventLookup", "5")
    assert t.text_content("#cardCount") == "1 of 1 game"
    assert t.inner_text("#upcomingCount") == "0 of 5 games"
    t.fill("#eventLookup", "")
    assert "Same board timestamp" in panel.inner_text()
    assert "Weekly report time" not in panel.inner_text()
    assert "<img src=x>" in panel.inner_text() and not panel.locator("img").count()
    assert "18:00:00.000001 UTC" in panel.inner_text()
    assert "Team order reversed" in panel.inner_text()
    assert "Unresolved identity" in panel.inner_text()
    for reason, ids in [
        ("Card added", ["10"]), ("Card missing", ["1"]),
        ("Kickoff changed", ["2"]), ("Teams changed", ["3"]),
        ("Teams and kickoff changed", ["4"]), ("All revisions", ["2", "3", "4"]),
    ]:
        t.select_option("#upcomingFilter", reason)
        assert sorted(panel.locator("tbody th").all_inner_texts()) == ids
        assert t.inner_text("#upcomingCount") == f"{len(ids)} of 5 games"
        assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    prior["generated"] = START
    upload(prior)
    assert "Newer board timestamp" in panel.text_content()
    del prior["generated"]
    upload(prior)
    assert "Board times unavailable" in panel.text_content()
    assert t.evaluate("window.oldCards===JSON.stringify([d,notes,query])")
    t.evaluate("at=>{d.generated=at}", START)
    prior["generated"] = EARLIER
    upload(prior)
    assert "Older board timestamp" in t.inner_text("#changeStatus")
    assert "Board update moved backward" in t.inner_text("#changeStatus")
    # Reusing the current audit with an earlier build clock is invalid.
    compare(t, base, "Cannot compare", sources=current)
    assert not panel.count()
    upload(prior)
    assert panel.count() == 1
    for row in prior["audit"]["starts"]:
        del row["id"]
    upload(prior)
    assert not panel.count()


def compare_elapsed_board_only(t):
    """Keep earlier college board cards separate from the audited weekly sample."""
    six = "2026-01-03T12:00:00+00:00"
    moved = "2026-01-03T12:00:00.000001+00:00"
    future = "2026-01-03T18:00:00.000001+00:00"
    prior = board_snapshot([fixture(90)], {}, EARLIER)
    for key in (1, 10, 2, 3, 4, 5, 6, 7):
        add_card(prior, key, six)
    add_card(prior, 8, six, away="<img src=x>")
    add_card(prior, 9, CURRENT)
    add_card(prior, 11, future)
    rows = [
        fixture(1, [0, 0], start=six),
        fixture(10, [7, 3], start=six),
        fixture(2, "unverified", start=six),
        fixture(3, start=six),
        fixture(4, [42, 13], start=moved),
        fixture(5, [42, 13], start=six, away="H", home="V"),
        fixture(6, start=None),
        fixture(7, start=six, away="TBD"),
        fixture(9, start=CURRENT),
        fixture(90),
    ]
    current = board_snapshot(rows[::-1], {}, CURRENT)
    current["audit"]["inventory"] = inventory(rows, CURRENT)
    t.evaluate("s=>{d=s;window.beforeCards=JSON.stringify([d,notes,query])}", current)
    compare(t, prior["weeklyV1"], "9 changed events", sources=prior)
    assert not t.locator("#elapsedChanges").count()
    panel = t.locator("#cardChanges")
    panel.locator(":scope > summary").press("Enter")
    assert "10 earlier board-only starts" in panel.inner_text()
    assert "Exact weekly matches 5" in panel.inner_text()
    assert "<img src=x>" in panel.inner_text() and not panel.locator("img").count()
    for reason, ids in [
        ("Exact weekly match", ["1", "10", "2", "3", "9"]),
        ("Verified result", ["1", "10"]),
        ("Unverified final", ["2"]),
        ("Score overdue", ["3"]),
        ("First six hours", ["9"]),
        ("No exact match", ["4", "5", "6", "7", "8"]),
        ("No weekly listing", ["8"]),
        ("Unresolved identity", ["6", "7"]),
        ("Board conflict", ["4", "5"]),
    ]:
        t.select_option("#cardFilter", reason)
        assert sorted(panel.locator("tbody th").all_inner_texts()) == ids
        assert t.inner_text("#cardCount") == f"{len(ids)} of 10 games"
        if reason == "Verified result":
            assert "Verified tie" in panel.inner_text()
        if reason == "Score overdue":
            assert "6+ hours after kickoff" in panel.inner_text()
        if reason == "First six hours":
            assert "At kickoff" in panel.inner_text()
    assert "Team order reversed" in panel.inner_text()
    assert "12:00:00.000001 UTC" in panel.inner_text()
    assert "Verified" not in t.inner_text("#cardRows")
    assert "42" not in t.inner_text("#cardRows")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("window.beforeCards===JSON.stringify([d,notes,query])")

    # Clock movement alone is enough, even for a card beyond the prior audit.
    later = "2026-01-03T17:00:00+00:00"
    distant = "2025-12-26T18:00:00+00:00"
    older = board_snapshot([fixture(90, start=None)], {}, distant)
    add_card(older, 100, later)
    t.evaluate("s=>{d=s}", board_snapshot([fixture(90, start=None)], {}, CURRENT))
    compare(t, older["weeklyV1"], "0 changed events", sources=older, built=distant)
    assert sorted(t.locator("#cardRows tbody th").all_text_contents()) == ["100", "99"]
    assert "Later board card with this ID" in t.text_content("#cardRows")
    assert not t.locator("#elapsedChanges").count()
    invalid = deepcopy(older)
    invalid["games"][-1]["id"] = "X" * 41
    compare(t, invalid["weeklyV1"], "Cannot compare", sources=invalid, built=distant)
    assert not panel.count()
    older["games"].append(older["games"][-1])
    compare(t, older["weeklyV1"], "Cannot compare", sources=older, built=distant)
    assert not t.locator("#scheduleComparison *").count()


def compare_board_only(t):
    """A new weekly ID can already be on the college board, even beyond day seven."""
    start = "2026-01-09T18:00:00+00:00"
    later = "2026-01-12T18:00:00+00:00"
    prior = board_snapshot(
        [fixture(90), fixture(16, start=start)], {"16": "Shown"}, EARLIER
    )
    current = board_snapshot(
        [
            fixture(90),
            fixture(1, start=start),
            fixture(10, start=start, away="H", home="V"),
            fixture(11, start="2026-01-09T18:00:00.000001+00:00"),
            fixture(12, start=start),
            fixture(13, start=start, away="TBD"),
            fixture(14, start=None),
            fixture(15, start=later, week=2),
        ],
        {"1": "Shown", "10": "Shown", "11": "Shown", "12": "Shown", "13": "Hidden"},
        CURRENT,
    )

    for key in [1, 10, 11, 13, 14]:
        add_card(prior, key, start)
    add_card(prior, 15, later)
    add_card(current, 16, start)
    t.evaluate("s=>{d=s;window.beforeTransition=JSON.stringify([d,notes])}", current)

    def upload(review, expected="8 changed events"):
        compare(t, review["weeklyV1"], expected, sources=review)

    upload(prior)
    assert "Prior board-only games confirmed · 2" in t.inner_text("#changeStatus")
    assert t.locator("#upcomingRows tbody th").all_text_contents() == ["99"]
    assert "Weekly confirmation · 1" in t.inner_text("#weekChanges")
    assert "New listing · 1" in t.inner_text("#weekChanges")
    assert "1 unchanged weekly matchup" not in t.inner_text("#changeStatus")
    rows = t.locator("#changeRows tbody tr")
    assert rows.count() == 8
    assert "Team order reversed" in t.inner_text("#changeRows")
    assert "18:00:00.000001 UTC" in t.inner_text("#changeRows")
    assert "Kickoff pending" in t.inner_text("#changeRows")
    assert "Visitors" not in t.inner_text("#changeRows")
    for label, ids in [
        ("Weekly confirmation", ["1", "15"]),
        ("Board conflict", ["10", "11"]),
        ("Unresolved identity", ["13", "14"]),
        ("Now board only", ["16"]),
        ("New listing", ["12"]),
    ]:
        t.select_option("#changeType", label)
        assert sorted(t.locator("#changeRows tbody th").all_inner_texts()) == ids
    t.select_option("#changeType", "Weekly confirmation")
    t.select_option("#changeWeek", "2")
    assert t.inner_text("#changedCount") == "1 of 8 changed events"
    assert "15" == rows.locator("th").inner_text()
    assert "Board only" in rows.inner_text()
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("window.beforeTransition===JSON.stringify([d,notes])")
    for patch in [
        lambda s: s["audit"]["starts"][2].update(codes=["H", "V"]),
        lambda s: s["audit"]["starts"][2].update(away="Other"),
        lambda s: s["games"].append(dict(s["games"][2], time=later)),
        lambda s: s["games"][-1].update(weeklyAt=START),
        lambda s: s["games"][-1].update(codes=["V"]),
        lambda s: s["games"][-1].update(id="90"),
    ]:
        bad = deepcopy(prior)
        patch(bad)
        upload(bad, "Cannot compare")
        assert not t.locator("#scheduleComparison *").count()
    injected = deepcopy(prior)
    injected["games"][-1]["codes"][0] = "<img src=x onerror=alert(1)>"
    upload(injected)
    assert "Prior board-only games confirmed · 1" in t.inner_text("#changeStatus")
    assert "<img" in t.inner_text("#changeRows")
    assert not t.locator("#changeRows img").count()
    legacy = deepcopy(prior)
    for r in legacy["audit"]["starts"]:
        del r["id"]
    upload(legacy)
    assert "Prior board-only games confirmed" not in t.inner_text("#changeStatus")
    assert not t.locator("#changeType").count()
    assert "Weekly confirmation" not in t.inner_text("#changeRows")


def compare_file_warnings(t):
    """Compare membership in each shared week, even across a week move."""
    old = [
        fixture(1, week=0),
        fixture(2, week=0),
        fixture(3, [0, 0]),
        fixture(4, "unverified"),
        fixture(5, [7, 0]),
        fixture(6, week=2),
        fixture(7, week=3),
        fixture(8, week=0),
        fixture(9, "unverified"),
    ]
    new = [
        fixture(1),
        fixture(2, [0, 0], week=0),
        fixture(3, [0, 7]),
        fixture(4, [3, 0]),
        fixture(5, "unverified"),
        fixture(6, "unverified", week=2),
        fixture(9),
        fixture(10, week=0),
        fixture(11, week=4),
    ]
    current = snapshot(new[::-1])
    index = inventory(new)
    index["weeks"][1]["updated"] = "2026-01-02T17:59:59.999999+00:00"
    index["weeks"][2]["updated"] = "2026-01-02T18:00:00.000001+00:00"
    current["audit"]["inventory"] = index
    t.evaluate(
        """current=>{
          d={...current,games:[],generated:data.built,audit:{...current.audit,starts:[],expected:0}};
          window.beforeWarnings=JSON.stringify([d,notes]);
        }""",
        current,
    )
    compare(t, old, "11 changed events", index=inventory(old))
    assert "Changes without a newer weekly timestamp · 6" in t.inner_text("#changeStatus")
    weeks = t.inner_text("#weekChanges")
    assert "Changed with same timestamp · 4" in weeks
    assert "Changed with older timestamp · 3" in weeks
    assert "17:59:59.999999Z" in weeks
    clock = t.get_by_role("combobox", name="Filter by weekly timestamp warning")
    ids = t.locator("#changeRows tbody th")
    clock.press("ArrowDown")
    assert clock.input_value() == "flagged"
    assert ids.all_inner_texts() == ["1", "2", "3", "8", "9", "10"]
    assert t.inner_text("#changedCount") == "6 of 11 changed events"
    assert t.locator("#changeRows tbody tr").first.locator(".warning").count() == 2
    clock.select_option(label="Older timestamp · 3")
    assert ids.all_inner_texts() == ["1", "3", "9"]
    t.select_option("#changeWeek", "0")
    assert t.inner_text("#changedCount") == "0 of 11 changed events"
    clock.select_option(label="Same timestamp · 4")
    assert ids.all_inner_texts() == ["1", "2", "8", "10"]
    t.select_option("#changeResult", "gained")
    assert ids.all_inner_texts() == ["2"]
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("window.beforeWarnings===JSON.stringify([d,notes])")
    # Legacy reviews, identical content and failed imports leave no warnings.
    compare(t, old, "11 changed events")
    assert not clock.count()
    compare(t, new, "0 changed events", index=inventory(new))
    assert "Older weekly updates · 1" in t.inner_text("#changeStatus")
    assert not clock.count()
    compare(t, old, "11 changed events", index=inventory(old))
    compare(t, old, "Cannot compare", built=CURRENT)
    assert not t.locator("#changeClock, #weekChanges, #changeRows").count()


def compare_weeks(t):
    old = [
        fixture(1, [0, 0], week=0),
        fixture(2, week=4),
        fixture(3, week=1),
        fixture(5, week=2),
    ]
    new = [fixture(2, week=3), fixture(4, week=1), fixture(5, week=2)]
    current = snapshot(new)
    current["audit"]["inventory"] = inventory(new)
    current["audit"]["inventory"]["weeks"][1]["updated"] = START
    t.evaluate(
        """current=>{
        d={...current,games:[],generated:data.built,audit:{...current.audit,starts:[],expected:0}};
        window.baseline=JSON.stringify(d);
    }""",
        current,
    )
    compare(t, old, "4 changed events", index=inventory(old))
    status = t.inner_text("#changeStatus")
    assert "Weeks added · 3" in status and "Weeks missing · 0, 4" in status
    assert "Older weekly updates · 2" in status
    assert "Previously verified results now missing or unverified · 1" in status
    assert t.locator("#weekChanges tbody tr").count() == 5
    for text in ["New listing", "Listing missing", "Moved in", "Moved out"]:
        assert text in t.inner_text("#weekChanges")
    totals = t.inner_text("#weekChanges")
    t.fill("#eventLookup", "2")
    t.focus("#changeWeek")
    t.keyboard.press("ArrowDown")
    assert t.input_value("#changeWeek") == "0"
    assert t.evaluate("document.activeElement.id === 'changeWeek'")
    assert not t.locator("#changeRows tbody tr").count()
    t.get_by_role("button", name="Weekly changes (filtered)").press("Enter")
    expect(t.locator("#changeWeek")).to_be_focused()
    for number in ["3", "4"]:
        t.select_option("#changeWeek", number)
        assert t.locator("#changeRows tbody th").all_inner_texts() == ["2"]
    assert t.inner_text("#weekChanges") == totals
    assert t.inner_text("#changeStatus") == status
    t.fill("#eventLookup", "")
    for number, ids in [(0, ["1"]), (1, ["3", "4"]), (3, ["2"]), (4, ["2"])]:
        t.select_option("#changeWeek", str(number))
        assert t.locator("#changeRows tbody th").all_inner_texts() == ids
        assert t.inner_text("#changedCount") == f"{len(ids)} of 4 changed events"
    t.select_option("#changeWeek", "")
    assert t.locator("#changeRows tbody tr").count() == 4
    assert "No shared week" in t.inner_text("#changeRows")
    assert t.evaluate("document.documentElement.scrollWidth <= innerWidth")
    # Reordered rows and forward-moving clocks must not create changes.
    compare(t, new[::-1], "0 changed events", index=inventory(new, START))
    assert not t.locator("#weekChanges table, #changeWeek, #changeRows table").count()
    compare(t, new, "0 changed events", index=inventory(new))
    assert "Older weekly updates · 2" in t.inner_text("#changeStatus")
    assert not t.locator("#changeWeek, #changeRows table").count()
    compare(t, old, "4 changed events")
    assert "Weeks missing · 0, 4" in t.inner_text("#changeStatus")
    assert "Update times unavailable" in t.inner_text("#changeStatus")
    for patch in [
        {"week": 1},
        {"updated": CURRENT},
        {"updated": START},
        {"games": 2},
        {"verified": 0},
    ]:
        bad = inventory(old)
        bad["weeks"][0].update(patch)
        compare(t, old, "Cannot compare", index=bad)
        assert not t.locator(
            "#weekChanges table, #changeWeek, #changeRows table"
        ).count()
    assert t.evaluate("window.baseline === JSON.stringify(d)")


def compare_kickoffs(t):
    old = [fixture(1, start=None), fixture(2), fixture(3), fixture(4, start=None)]
    new = [
        fixture(1),
        fixture(2, start=None),
        fixture(3, start=EARLIER),
        fixture(4, start=None),
    ]
    current = snapshot(new)
    current["audit"].update(inventory=inventory(new), undated=2)
    t.evaluate(
        """current=>{
        d={...current,games:[],generated:data.built,audit:{...current.audit,starts:[],expected:0}};
        window.baseline=JSON.stringify(d);
    }""",
        current,
    )
    compare(t, old, "3 changed events", index=inventory(old), undated=2)
    assert t.locator("#changeRows tbody td:first-of-type").all_inner_texts() == [
        "Kickoff time added",
        "Kickoff time removed",
        "Kickoff changed",
    ]
    compare(t, old, "Cannot compare", undated=1)
    bad = inventory(old)
    bad["weeks"][0]["undated"] = 0
    compare(t, old, "Cannot compare", index=bad)
    assert not t.locator("#changeRows table").count()
    compare(t, old, "3 changed events")
    assert t.evaluate("window.baseline === JSON.stringify(d)")


def compare_missing_timing(t, sport):
    # Use the earlier review clock even when the weekly file predates kickoff.
    due = "2026-01-02T12:00:00+00:00"
    inside = "2026-01-02T12:00:00.000001+00:00"
    future = "2026-01-02T18:00:00.000001+00:00"
    old = []
    for i, start in enumerate(
        [due, inside, EARLIER, future, START, due, due, START], 1
    ):
        week = 2 if i == 5 else 1
        away = chr(64 + i)
        key = f"2026_{week:02}_{away}_Z" if sport == "nfl" else i
        old.append(
            fixture(
                key,
                "unverified" if i == 8 else None,
                away=away,
                home="Z",
                week=week,
                start=start,
            )
        )
    new = deepcopy(old)
    for row in new:
        row[-1] = [0, 0]
    new[5][4] = inside
    new[6][-1] = "unverified"
    if sport == "cfb":
        old.append(fixture(9, away=None, start=due))
        new.append(fixture(9, [3, 7], away=None, start=due))
    current = snapshot(new)
    current["audit"]["inventory"] = inventory(new, CURRENT)
    t.evaluate(
        """current=>{
        d={...current,games:[],generated:data.built,audit:{...current.audit,starts:[],expected:0}};
        window.beforeTiming=JSON.stringify([d,notes]);
    }""",
        current,
    )
    index = inventory(old)
    index["weeks"][0]["updated"] = "2026-01-02T11:59:59.999999+00:00"
    compare(t, old, f"{len(old)} changed events", index=index)
    choices = t.inner_text("#changeResult")
    assert "Verified after no score · 5" in choices
    ids = t.locator("#changeRows tbody th")
    for label, positions in [
        ("No score · overdue", [0, 4]),
        ("No score · first six hours", [1, 2]),
        ("No score · before kickoff", [3]),
    ]:
        assert f"{label} · {len(positions)}" in choices
        t.select_option("#changeResult", label)
        assert ids.all_inner_texts() == [old[i][0] for i in positions]
    t.select_option("#changeResult", "No score · overdue")
    t.select_option("#changeWeek", "1")
    assert t.inner_text("#changedCount") == f"1 of {len(old)} changed events"
    t.fill("#eventLookup", old[0][0])
    t.focus("#changeRows summary")
    t.keyboard.press("Enter")
    t.get_by_role("button", name="Overdue games", exact=True).press("Enter")
    t.select_option("#delayFilter", "Verified result")
    assert t.locator("#changeRows details[open]").count() == 1
    t.click("#delayChanges > summary")
    text = t.inner_text("#changeRows")
    assert "Weekly file · Before kickoff" in text
    assert "11:59:59.999999 UTC" in text
    assert "2026-01-02 18:00:00 UTC" in text
    assert "2026-01-02 12:00:00 UTC" in text
    t.fill("#eventLookup", "")
    t.select_option("#changeWeek", "2")
    t.click("#changeRows summary")
    assert "Weekly file · 6+ hours after kickoff" in t.inner_text("#changeRows")
    assert t.evaluate(
        "window.beforeTiming===JSON.stringify([d,notes]) && document.documentElement.scrollWidth<=innerWidth"
    )
    t.click("#delayChanges > summary")
    t.select_option("#delayFilter", "Verified result")
    assert t.locator("#delayRows tbody th").all_inner_texts() == [
        old[i][0] for i in (0, 4)
    ]
    compare(t, old, "Verified weekly results")
    t.select_option("#changeResult", "No score · first six hours")
    t.locator("#changeRows summary").first.click()
    assert "Weekly file time unavailable" in t.inner_text("#changeRows")
    assert "12:00:00.000001 UTC" in t.inner_text("#changeRows")
    compare(t, old, "Cannot compare", overdue=0)
    assert not t.locator("#changeResult").count()


def compare_persistent_delays(t, sport):
    """A newer file can still predate kickoff. Compare only unchanged games."""
    rows = []
    for index, week in enumerate([0, 0, 1, 2, 2, 2]):
        away = chr(65 + index)
        key = f"2026_{week:02}_{away}_Z" if sport == "nfl" else index + 1
        rows.append(fixture(key, away=away, home="Z", week=week))
    # One unresolved matchup and one game moved by a microsecond.
    if sport == "cfb":
        rows[4][2] = "TBD"
    else:
        rows[4][2] = "Z"
        rows[4][0] = "2026_02_Z_Z"
    # Two starts a microsecond apart share the same newer week-zero file.
    rows[1][4] = "2026-01-01T17:59:59.999999+00:00"
    new = deepcopy(rows)
    new[5][4] = "2026-01-01T18:00:00.000001+00:00"
    old_index = inventory(rows)
    old_index["weeks"][0]["updated"] = "2026-01-01T17:59:59.999998+00:00"
    old_index["weeks"][1]["updated"] = "2026-01-01T18:00:00.000001+00:00"
    current = snapshot(new[::-1])
    index = inventory(new)
    index["weeks"][0]["updated"] = "2026-01-01T17:59:59.999999+00:00"
    index["weeks"][1]["updated"] = old_index["weeks"][1]["updated"]
    index["weeks"][2]["updated"] = "2026-01-02T17:59:59.999999+00:00"
    current["audit"]["inventory"] = index
    t.evaluate(
        """current=>{
          d={...current,games:[],generated:data.built,audit:{...current.audit,starts:[],expected:0}};
          window.beforeDelays=JSON.stringify([d,notes]);
        }""",
        current,
    )
    compare(t, rows, "1 changed event", index=old_index)
    summary = t.locator("#delayChanges > summary")
    assert "Still overdue · 4" in summary.inner_text()
    summary.press("Enter")
    select = t.locator("#delayFilter")
    ids = t.locator("#delayRows tbody th")
    select.select_option("Still overdue")
    assert ids.all_inner_texts() == [r[0] for r in rows[:4]]
    lookup = t.locator("#eventLookup")
    expect(lookup).to_have_count(1)
    lookup.fill("event " + rows[0][0].lower())
    assert ids.all_inner_texts() == [rows[0][0]]
    assert t.inner_text("#changedCount") == "0 of 1 changed event"
    lookup.fill("")
    select.press("ArrowDown")
    assert select.input_value() == "Still overdue · Newer timestamp"
    assert ids.all_inner_texts() == [r[0] for r in rows[:2]]
    assert t.inner_text("#delayCount") == "2 of 6 games"
    t.locator("#delayRows summary").first.press("Enter")
    detail = t.locator("#delayRows details").first.inner_text()
    assert "17:59:59.999998 UTC" in detail and "17:59:59.999999 UTC" in detail
    assert "Earlier file · Before kickoff" in detail
    timing = t.get_by_role("combobox", name="Current file timing for overdue games")
    assert timing.locator("option").all_inner_texts() == [
        "Any file timing", "Before kickoff · 1", "At kickoff · 1",
        "First six hours · 1", "6+ hours after kickoff · 1",
    ]
    timing.press("ArrowDown")
    expect(timing).to_be_focused()
    assert ids.all_inner_texts() == [rows[0][0]]
    assert "Current file · Before kickoff" in t.inner_text("#delayRows summary")
    lookup.fill(rows[1][0])
    assert not ids.count() and "Hidden by filters · 1" in t.inner_text("#eventStatus")
    assert "Choose Any file timing" in t.inner_text("#delayCount")
    timing.select_option("At kickoff")
    assert ids.all_inner_texts() == [rows[1][0]]
    assert "Current file · At kickoff" in t.inner_text("#delayRows summary")
    assert select.input_value() == "Still overdue · Newer timestamp"
    lookup.fill("")
    select.select_option("")
    for phase, pos in [("First six hours", 2), ("6+ hours after kickoff", 3)]:
        timing.select_option(phase)
        assert ids.all_inner_texts() == [rows[pos][0]]
        assert "Current file · " + phase in t.inner_text("#delayRows summary")
    timing.select_option("")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    for direction, pos in [("Same", 2), ("Older", 3)]:
        select.select_option(label=f"Still overdue · {direction} timestamp · 1")
        assert ids.all_inner_texts() == [rows[pos][0]]
    assert t.locator("#changeRows tbody tr").count() == 1
    compare(t, rows, "1 changed event")
    summary.press("Enter")
    select.select_option("Still overdue · Time unknown")
    assert ids.count() == 4
    assert "Newer timestamp" not in select.inner_text()
    timing.select_option("Before kickoff")
    assert ids.all_inner_texts() == [rows[0][0]]
    t.locator("#delayRows summary").first.press("Enter")
    assert "Earlier file · Time unavailable" in t.inner_text("#delayRows")
    assert "Current file · Before kickoff" in t.inner_text("#delayRows")
    lookup.fill(rows[0][0])
    compare(t, new, "0 changed events", index=old_index)
    expect(lookup).to_have_value("")
    summary.press("Enter")
    select.select_option("Still overdue · Newer timestamp")
    assert ids.count() == 2 and not t.locator("#changeRows table").count()
    t.evaluate("delete d.audit.inventory")
    compare(t, rows, "1 changed event", index=old_index)
    summary.press("Enter")
    timing.select_option(label="Time unknown · 4")
    assert ids.all_inner_texts() == [r[0] for r in rows[:4]]
    assert "Current file · Time unknown" in t.inner_text("#delayRows")
    t.evaluate("d=JSON.parse(window.beforeDelays)[0]")
    old_index["weeks"][0]["updated"] = CURRENT
    compare(t, rows, "Cannot compare", index=old_index)
    assert not select.count() and not timing.count() and not t.locator("#delayRows").count()
    assert t.evaluate("window.beforeDelays===JSON.stringify([d,notes])")


def compare_delay_archives(t, sport):
    """A recorded archive score leaves the absent weekly score unresolved."""
    boundary = "2026-01-03T12:00:00+00:00"
    rows = []
    for i, away in enumerate("ABCDEF"):
        key = f"2026_{i:02d}_{away}_Z" if sport == "nfl" else i + 1
        rows.append(fixture(key, away=away, home="Z", week=i,
                            start=boundary if i == 2 else START))
    ids = [row[0] for row in rows]
    new = deepcopy(rows)
    new[4][4] = "2026-01-01T18:00:00.000001+00:00"
    new[5][-1] = [7, 0]

    def review(games, labels, updates):
        result = snapshot(games)
        checks = {}
        index = inventory(games)
        for i, (game, label, updated) in enumerate(zip(games, labels, updates)):
            index["weeks"][i]["updated"] = updated
            if label:
                checks[game[0]] = dict(time=game[4], updated=updated, overdue=True,
                                       archive=label)
        gaps = [dict(g, id=key) for g, key in zip(gap_rows(games, checks), checks)]
        result["audit"].update(gaps=gaps[::-1], inventory=index)
        result["notebookChecks"] = checks
        return result

    before = review(rows, ["No score", "Score recorded", None, "No entry",
                           "No score", "Score recorded"], [START] * 6)
    after = review(new, ["Score recorded", "No score", "Score recorded",
                        "Reconstructed archive", "Score recorded", None],
                   [EARLIER, EARLIER, EARLIER, START, EARLIER, CURRENT])
    t.evaluate("""([review,built])=>{
        data.built=built;
        d=review;
        window.savedDelays=JSON.stringify([d,notes,localStorage]);
    }""", [after, CURRENT])
    compare(t, rows, "2 changed events", sources=before)
    assert "Newly verified IDs · 1" in t.inner_text("#changeStatus")
    summary = t.locator("#delayChanges > summary")
    summary.press("Enter")
    assert "New archive scores awaiting weekly finals · 1" in summary.inner_text()
    assert "Archive scores no longer shown while overdue · 1" in summary.inner_text()
    follow = t.get_by_role("combobox", name="Follow-up for overdue games and late finals")
    follow.select_option(label="Both sources needed · 2")
    assert t.locator("#delayRows tbody th").all_inner_texts() == [ids[1], ids[3]]
    assert "archive no longer shows a score" in t.inner_text("#delayRows")
    t.fill("#eventLookup", ids[0])
    t.get_by_role("button", name="Overdue games (filtered)", exact=True).press("Enter")
    expect(follow).to_be_focused()
    follow.select_option("Weekly final needed")
    assert t.locator("#delayRows tbody th").all_inner_texts() == ids[:1]
    t.locator("#clearEvent").press("Enter")
    follow.select_option("")
    assert t.inner_text("#delayRows").count("Check for a matching weekly final") == 1
    assert t.evaluate('gapFollowUp({final:false, archive:"Score recorded"}).includes("archive alone")')
    archive = t.get_by_role("combobox", name="Current archive status for overdue games")
    assert archive.count() == 1
    shown = t.locator("#delayRows tbody th")
    archive.select_option(label="Score recorded · 2")
    assert shown.all_inner_texts() == [ids[0], ids[2]]
    t.select_option("#delayFilter", "Still overdue · Newer timestamp")
    assert shown.all_inner_texts() == ids[:1]
    t.select_option("#delayDirection", "Newer")
    t.select_option("#delayEarlierArchive", "No score")
    assert shown.all_inner_texts() == ids[:1]
    t.select_option("#delayEarlierArchive", "")
    t.select_option("#delayDirection", "")
    assert "Archive · No score" in t.inner_text("#delayRows")
    assert "Archive · Score recorded" in t.inner_text("#delayRows")
    t.select_option("#delayTiming", "Before kickoff")
    assert not shown.count()
    t.select_option("#delayFilter", "Crossed six hours")
    assert shown.all_inner_texts() == [ids[2]]
    assert t.inner_text("#delayRows").count("Archive ·") == 1
    # Keep two matching filters active. The lookup must focus the one
    # that actually hides this ID.
    t.select_option("#delayFilter", "Still overdue")
    t.select_option("#delayTiming", "6+ hours after kickoff")
    t.fill("#eventLookup", ids[1])
    assert "Choose Any archive status" in t.inner_text("#delayCount")
    t.get_by_role("button", name="Overdue games (filtered)", exact=True).press("Enter")
    expect(archive).to_be_focused()
    archive.select_option("No score")
    assert shown.all_inner_texts() == [ids[1]]
    t.locator("#clearEvent").press("Enter")
    t.select_option("#delayTiming", "")
    archive.select_option("Reconstructed archive")
    assert shown.all_inner_texts() == [ids[3]]
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("savedDelays===JSON.stringify([d,notes,localStorage])")

    compare(t, rows, "2 changed events", index=inventory(rows, START))
    summary.press("Enter")
    assert "New archive scores" not in summary.inner_text()
    assert "Check for a matching weekly final" not in t.inner_text("#delayRows")
    archive.select_option("No score")
    assert "Archive · Status unavailable" in t.inner_text("#delayRows")
    t.evaluate("()=>{delete d.notebookChecks;delete d.audit.gaps}")
    compare(t, rows, "2 changed events", sources=before)
    summary.press("Enter")
    assert not archive.count()
    assert "Archive · Status unavailable" in t.inner_text("#delayRows")
    before["notebookChecks"][ids[0]]["archive"] = "<img src=x>"
    compare(t, rows, "Cannot compare", sources=before)
    assert not t.locator("#delayRows, #scheduleComparison img").count()


def compare_verified_delays(t, sport):
    """Ending a delay does not necessarily produce a grade for the original game."""
    moved = "2026-01-01T18:00:00.000001+00:00"
    rows = [fixture(f"2026_{i:02}_V_H" if sport == "nfl" else i + 1, week=i)
            for i in range(9)]
    ids = [r[0] for r in rows]
    new = deepcopy(rows)
    for row in new[:-1]:
        row[-1] = [7, 3]
    new[1][-1] = [3, 7]
    new[2][-1] = [0, 0]
    new[7][4] = moved
    prior = {
        key: dict(time=START, updated=EARLIER, overdue=True,
                  archive="Score recorded" if i in (0, 3, 7, 8) else "No score")
        for i, key in enumerate(ids)
    }
    current = snapshot(new)
    index = inventory(new, CURRENT)
    index["weeks"][0]["updated"] = EARLIER
    index["weeks"][1]["updated"] = "2026-01-02T17:59:59.999999+00:00"
    index["weeks"][2]["updated"] = "2026-01-02T18:00:00.000001+00:00"
    current["audit"]["inventory"] = index
    forward = frozen_snapshot([r[-1] for r in new[:6]])["forward"]
    for i, entry in enumerate(forward["audit"]):
        entry.update(id=ids[i], away="V", home="H", archive="Score recorded",
                     weeklyAt=index["weeks"][i]["updated"], outcome="Away win")
    forward["audit"][1]["outcome"] = "Home win"
    forward["audit"][2]["outcome"] = "Tie"
    for entry in forward["audit"][3:5]:
        entry.update(status="Schedule changed", reason="Team order or kickoff differs",
                     outcome=None, time=moved)
    if sport == "cfb":
        forward["audit"][4].update(time=START, away="H", home="V")
    del forward["audit"][5]["outcome"]
    forward.update(graded=3, counts={"Tie": 1, "Schedule changed": 2})
    forward["audit"].reverse()
    current["forward"] = forward
    t.evaluate("""([review,built])=>{
        data.built=built;
        d=review;
        d.games=[]; d.generated=built; d.audit.starts=[]; d.audit.expected=0;
        window.savedVerified=JSON.stringify([d,notes,localStorage]);
    }""", [current, CURRENT])

    def upload():
        compare(t, rows, "8 changed events", checks=prior, index=inventory(rows),
                sources={"forward": {"audit": []}})
        t.locator("#delayChanges > summary").press("Enter")

    upload()
    panel = t.locator("#delayRows")
    shown = panel.locator("tbody th")
    control = t.locator("#delayFilter")
    assert "Verified after delay · 7 · With grade evidence · 2" in t.inner_text("#delayChanges > summary")
    control.select_option(label="Verified result · 7")
    assert shown.all_inner_texts() == ids[:7]
    assert panel.locator("[data-grade-event]").count() == 2
    t.select_option("#delayEvidence", "Result verified")
    t.select_option("#delayFrozen", "Exact matchup")
    assert shown.all_inner_texts() == [ids[0], ids[1], ids[2], ids[5]]
    assert panel.locator("[data-grade-event]").count() == 2
    t.select_option("#delayFrozen", "Revised matchup")
    assert shown.all_inner_texts() == ids[3:5]
    assert not panel.locator("[data-grade-event]").count()
    t.select_option("#delayEvidence", "")
    t.select_option("#delayFrozen", "")
    direction = t.get_by_role("combobox", name="Weekly timestamp for earlier delays")
    assert "Late finals without a newer weekly timestamp · 2" in t.inner_text("#delayChanges > summary")
    assert panel.inner_text().count("Final without a newer weekly timestamp") == 2
    direction.select_option(label="Newer · 6")
    assert shown.all_inner_texts() == ids[2:7]
    assert "Final without" not in panel.inner_text()
    direction.select_option(label="Same · 1")
    assert shown.all_inner_texts() == ids[:1]
    t.fill("#eventLookup", ids[1])
    t.get_by_role("button", name="Overdue games (filtered)", exact=True).press("Enter")
    expect(direction).to_be_focused()
    direction.select_option(label="Older · 1")
    assert shown.all_inner_texts() == ids[1:2]
    assert "Final without a newer weekly timestamp" in panel.inner_text()
    t.locator("#clearEvent").press("Enter")
    direction.select_option("")
    for label, keys in [
        ("Frozen grade", ids[:2]), ("Excluded tie", ids[2:3]),
        ("Revised matchup", ids[3:5]), ("Grade evidence unavailable", ids[5:6]),
        ("Outside sample", ids[6:7]),
    ]:
        control.select_option(label=f"Verified result · {label} · {len(keys)}")
        assert shown.all_inner_texts() == keys
        if label != "Frozen grade":
            assert not panel.locator("[data-grade-event]").count()
        if label == "Revised matchup":
            assert "Kickoff changed" in panel.inner_text()
            if sport == "cfb":
                assert "Team order reversed" in panel.inner_text()
    control.select_option("Schedule changed")
    assert shown.all_inner_texts() == [ids[7]]
    assert not panel.locator("[data-grade-event], .gapTiming").count()
    control.select_option("Verified result · Frozen grade")
    archive = t.locator("#delayEarlierArchive")
    archive.select_option(label="Score recorded · 3")
    assert shown.all_inner_texts() == ids[:1]
    assert "Same weekly timestamp" in panel.inner_text()
    assert "Archive · Score recorded" in panel.inner_text()
    t.fill("#eventLookup", ids[1])
    t.get_by_role("button", name="Overdue games (filtered)", exact=True).press("Enter")
    expect(archive).to_be_focused()
    archive.select_option("No score")
    panel.locator(".gapTiming summary").press("Enter")
    assert "Earlier file · 6+ hours after kickoff" in panel.inner_text()
    assert "Current file · 6+ hours after kickoff" in panel.inner_text()
    button = panel.locator("[data-grade-event]")
    button.press("Enter")
    dialog = t.locator("#gradeReview")
    assert ids[1] in dialog.inner_text() and "Home win" in dialog.inner_text()
    t.keyboard.press("Escape")
    expect(dialog).to_have_count(0)
    expect(button).to_be_focused()
    assert t.input_value("#eventLookup") == ids[1]
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("savedVerified===JSON.stringify([d,notes,localStorage])")

    t.evaluate("d.forward.audit[0].id=d.forward.audit[1].id")
    button.press("Enter")
    assert not dialog.count()
    upload()
    assert "With grade evidence" not in t.inner_text("#delayChanges > summary")
    control.select_option("Verified result · Roster unavailable")
    assert shown.all_inner_texts() == ids[:7]
    assert not panel.locator("[data-grade-event]").count()
    t.evaluate("delete d.forward")
    compare(t, rows, "8 changed events", sources={"forward": forward})
    t.locator("#delayChanges > summary").press("Enter")
    control.select_option("Verified result")
    assert not archive.count() and not panel.locator("[data-grade-event]").count()
    assert "Status unavailable" in panel.inner_text()
    direction.select_option(label="Time unknown · 8")
    assert shown.all_inner_texts() == ids[:7]
    assert "Final without" not in panel.inner_text()


def compare_late_finals(t, sport):
    """A weekly final can end a delay while still failing verification."""
    rows = [fixture(f"2026_{i:02}_V_H" if sport == "nfl" else i+1, week=i)
            for i in range(7)]
    ids = [row[0] for row in rows]
    new = deepcopy(rows)
    for row in new[:-1]:
        row[-1] = "unverified"
    new[5][4] = "2026-01-01T18:00:00.000001+00:00"
    prior = {key: dict(time=START, updated=START, overdue=True, archive="No score")
             for key in ids}
    prior[ids[0]]["archive"] = "No entry"
    prior[ids[1]]["updated"] = EARLIER
    old_index = inventory(rows, START)
    old_index["weeks"][1]["updated"] = EARLIER
    labels = ["No score", "Score recorded", "No entry", "Reconstructed archive",
              "No score", "No score", "No score"]
    reasons = ["Archive score missing", "Score conflict", "Archive entry missing",
               "Reconstructed archive", "<img src=x>", "Archive score missing",
               "Score missing"]
    checks = {r[0]: dict(time=r[4], updated=CURRENT, overdue=r[-1] is None, archive=label)
              for r, label in zip(new, labels)}
    checks[ids[1]]["updated"] = EARLIER
    gaps = [dict(g, id=key, reason=why)
            for g, key, why in zip(gap_rows(new, checks), ids, reasons)]
    gaps[2]["archiveWeek"] = "present"
    current = snapshot(new)
    current["audit"].update(inventory=inventory(new, CURRENT), gaps=gaps[::-1])
    current["audit"]["inventory"]["weeks"][1]["updated"] = EARLIER
    current["notebookChecks"] = checks
    forward = frozen_snapshot([None])["forward"]
    forward["audit"][0].update(id=ids[0], away="V", home="H", time=START,
        weeklyAt=CURRENT, overdue=False, archive=labels[0], reason=reasons[0])
    current["forward"] = forward
    t.evaluate("""([review,built])=>{
      data.built=built;
      d=review;
      d.games=[]; d.generated=built; d.audit.starts=[]; d.audit.expected=0;
      window.savedLate=JSON.stringify([d,notes,localStorage]);
    }""", [current, CURRENT])
    compare(t, rows, "6 changed events", index=old_index, checks=prior)
    assert "Newly verified IDs · 0" in t.inner_text("#changeStatus")
    summary = t.locator("#delayChanges > summary")
    summary.press("Enter")
    control = t.locator("#delayFilter")
    panel = t.locator("#delayRows")
    shown = panel.locator("tbody th")
    control.select_option(label="Unverified score · 5")
    t.select_option("#delayEvidence", "Archive confirmation needed")
    assert shown.all_inner_texts() == [ids[0], ids[2], ids[3]]
    t.select_option("#delayEvidence", "Scores disagree")
    assert shown.all_inner_texts() == [ids[1]]
    t.select_option("#delayEvidence", "Evidence unavailable")
    assert shown.all_inner_texts() == [ids[4]]
    t.select_option("#delayEvidence", "")
    assert shown.all_inner_texts() == ids[:5]
    assert "Late finals without a newer weekly timestamp · 1" in summary.inner_text()
    assert "New archive scores" not in summary.inner_text()
    t.select_option("#delayDirection", "Same")
    assert shown.all_inner_texts() == [ids[1]]
    assert "Final without a newer weekly timestamp" in panel.inner_text()
    t.select_option("#delayDirection", "")
    assert "Archive · No entry" in panel.locator("tbody tr").first.inner_text()
    assert not panel.locator("img").count() and "<img" not in panel.inner_text()
    assert "No score · 1" in t.locator("#delayArchive").inner_text()
    for i, reason in enumerate(reasons[:4] + ["Reason unavailable"]):
        control.select_option(label=f"Unverified score · {reason} · 1")
        assert shown.all_inner_texts() == [ids[i]]
        if i < 4:
            panel.get_by_text(reason, exact=True).press("Enter")
            assert "Archive · " + labels[i] in panel.inner_text()
        if i == 2:
            assert "Check the event ID" in panel.inner_text()
    t.fill("#eventLookup", ids[0])
    t.get_by_role("button", name="Overdue games (filtered)", exact=True).press("Enter")
    expect(control).to_be_focused()
    control.select_option("Unverified score")
    panel.locator(".gapTiming summary").press("Enter")
    assert "Earlier file · At kickoff" in panel.inner_text()
    assert "Current file · 6+ hours after kickoff" in panel.inner_text()
    button = panel.locator("[data-gap-event]")
    button.press("Enter")
    assert "Archive score missing" in t.inner_text("#weeklyGap")
    t.keyboard.press("Escape")
    expect(button).to_be_focused()
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("savedLate===JSON.stringify([d,notes,localStorage])")

    t.evaluate("()=>{for(const g of d.audit.gaps) delete g.id}")
    compare(t, rows, "6 changed events")
    summary.press("Enter")
    control.select_option(label="Unverified score · Reason unavailable · 5")
    assert panel.inner_text().count("Archive · Status unavailable") == 5
    assert not panel.locator("[data-gap-event]").count()


def compare_withdrawals(t, sport):
    """A missing weekly score can follow an excluded or verified final."""
    rows = [fixture(f"2026_{i:02}_V_H" if sport == "nfl" else i+1, week=i)
            for i in range(7)]
    ids = [r[0] for r in rows]
    old = deepcopy(rows)
    for row in old[:5]:
        row[-1] = "unverified"
    old[4][4] = "2026-01-01T18:00:00.000001+00:00"
    old[5][-1] = [0, 7]

    def review(games, labels, updates, reasons):
        result = snapshot(games)
        index = inventory(games)
        checks = {}
        for i, (row, label, updated) in enumerate(zip(games, labels, updates)):
            index["weeks"][i]["updated"] = updated
            if label:
                checks[row[0]] = dict(time=row[4], updated=updated,
                                      overdue=row[-1] is None, archive=label)
        gaps = [dict(g, id=key, reason=reasons[key])
                for g, key in zip(gap_rows(games, checks), checks)]
        result["audit"].update(inventory=index, gaps=gaps[::-1])
        result["notebookChecks"] = checks
        return result

    prior = review(old, ["Score recorded", "No entry", "Reconstructed archive",
                         "No score", "No score", None, "No score"],
                   [EARLIER]*7, dict(zip(ids, ["Score conflict", "Archive entry missing",
                   "Reconstructed archive", "<img src=x>", "Archive score missing",
                   None, "Score missing"])))
    current = review(rows, ["No score", "Score recorded"] + ["No score"]*5,
                     [START, CURRENT, EARLIER] + [CURRENT]*4,
                     dict.fromkeys(ids, "Score missing"))
    t.evaluate("""([review,built])=>{
        data.built=built;
        d=review;
        window.savedWithdrawals=JSON.stringify([d,notes,localStorage]);
    }""", [current, CURRENT])
    compare(t, old, "6 changed events", sources=prior)
    assert "Newly verified IDs · 0" in t.inner_text("#changeStatus")
    summary = t.locator("#delayChanges > summary")
    assert "Still overdue · 1" in summary.inner_text()
    summary.press("Enter")
    control = t.locator("#delayFilter")
    panel = t.locator("#delayRows")
    shown = panel.locator("tbody th")
    control.select_option(label="Score withdrawn · 5")
    assert shown.all_inner_texts() == ids[:4] + [ids[5]]
    assert "<img" not in panel.inner_text() and not panel.locator("img").count()
    for i, label in enumerate(["Score conflict", "Archive entry missing",
                               "Reconstructed archive", "Reason unavailable"]):
        control.select_option(label=f"Score withdrawn · {label} · 1")
        assert shown.all_inner_texts() == [ids[i]]
        assert "Earlier reason · " + label in panel.inner_text()
    control.select_option(label="Score withdrawn · Previously verified · 1")
    assert shown.all_inner_texts() == [ids[5]]
    assert "Earlier reason" not in panel.inner_text()
    control.select_option("Score withdrawn")
    t.select_option("#delayTiming", "At kickoff")
    assert shown.all_inner_texts() == ids[:1]
    assert "Archive · Score recorded" in panel.inner_text()
    assert "Archive · No score" in panel.inner_text()
    panel.locator(".gapTiming summary").press("Enter")
    assert "Older weekly timestamp" in panel.inner_text()
    assert "Earlier file · 6+ hours after kickoff" in panel.inner_text()
    t.select_option("#delayTiming", "")
    t.select_option("#delayArchive", "Score recorded")
    assert shown.all_inner_texts() == [ids[1]]
    t.fill("#eventLookup", ids[0])
    t.get_by_role("button", name="Overdue games (filtered)", exact=True).press("Enter")
    expect(t.locator("#delayArchive")).to_be_focused()
    t.select_option("#delayArchive", "No score")
    assert shown.all_inner_texts() == ids[:1]
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("savedWithdrawals===JSON.stringify([d,notes,localStorage])")

    for gap in prior["audit"]["gaps"]:
        del gap["id"]
    compare(t, old, "6 changed events", sources=prior)
    summary.press("Enter")
    control.select_option(label="Score withdrawn · Reason unavailable · 4")
    assert shown.all_inner_texts() == ids[:4]
    assert not panel.locator("[data-gap-event]").count()


def compare_crossed_files(t, sport):
    """Moving past six hours does not require a newer file or a score."""
    start = "2026-01-03T12:00:00+00:00"
    times = [
        "2026-01-03T11:59:59.999999+00:00", start,
        "2026-01-03T12:00:00.000001+00:00", CURRENT,
    ]
    rows = [fixture(f"2026_{i:02}_V_H" if sport == "nfl" else i+1,
                    week=i, start=start) for i in range(4)]
    current = snapshot(rows)
    index = inventory(rows)
    for week, updated in zip(index["weeks"], times):
        week["updated"] = updated
    checks = {r[0]: dict(time=start, updated=u, overdue=True, archive="No score")
              for r, u in zip(rows, times)}
    gaps = gap_rows(rows, checks)
    for gap, row in zip(gaps, rows):
        gap.update(id=row[0], reason="Score missing")
    current["audit"].update(inventory=index, gaps=gaps)
    current["notebookChecks"] = checks
    forward = frozen_snapshot([None])["forward"]
    forward["audit"][0].update(id=rows[0][0], away="V", home="H", time=start,
        weeklyAt=times[0], overdue=True, archive="No score", reason="Score missing")
    current["forward"] = forward
    t.evaluate("""current=>{
      d={...current,games:[],generated:data.built,audit:{...current.audit,starts:[],expected:0}};
      window.beforeCrossing=JSON.stringify([d,notes,localStorage]);
    }""", current)
    compare(t, rows, "0 changed events", index=inventory(rows))
    summary = t.locator("#delayChanges > summary")
    summary.press("Enter")
    assert "Crossed six hours · 4 · Still overdue · 0" in summary.inner_text()
    select = t.locator("#delayFilter")
    ids = t.locator("#delayRows tbody th")
    assert t.locator("#delayRows details").count() == 4
    assert t.locator("#delayRows [data-gap-event]").count() == 1
    for row, label in zip(rows, [
        "Before kickoff", "At kickoff", "First six hours", "6+ hours after kickoff"
    ]):
        select.select_option(label=f"Crossed six hours · {label} · 1")
        assert ids.all_inner_texts() == [row[0]]
        detail = t.locator("#delayRows details")
        assert "Newer weekly timestamp" in detail.locator("summary").inner_text()
        detail.locator("summary").press("Enter")
        assert "Current file · " + label in detail.inner_text()
        assert "Earlier file · Before kickoff" in detail.inner_text()
    t.fill("#eventLookup", "Event " + rows[0][0])
    assert not ids.count()
    select.select_option("Crossed six hours · Before kickoff")
    t.locator("#delayRows summary").press("Enter")
    assert "11:59:59.999999 UTC" in t.inner_text("#delayRows")
    button = t.locator("#delayRows [data-gap-event]")
    button.press("Enter")
    assert "Overdue score" in t.inner_text("#weeklyGap")
    t.keyboard.press("Escape")
    expect(button).to_be_focused()
    assert t.input_value("#eventLookup") == "Event " + rows[0][0]
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert t.evaluate("window.beforeCrossing===JSON.stringify([d,notes,localStorage])")
    t.evaluate("delete d.audit.inventory")
    compare(t, rows, "0 changed events", index=inventory(rows))
    summary.press("Enter")
    select.select_option(label="Crossed six hours · Time unknown · 4")
    assert ids.count() == 4 and not t.locator("#delayRows [data-gap-event]").count()


def compare_delays(t):
    # One microsecond separates a due game from one still inside six hours.
    exact = "2026-01-03T12:00:00+00:00"
    inside = "2026-01-03T12:00:00.000001+00:00"
    same = [
        fixture(1, start=exact),
        fixture(2, start=inside),
        fixture(3, start=None),
        fixture(4),
        fixture(5, start=exact, week=2),
    ]
    old = same + [fixture(6), fixture(7), fixture(8), fixture(9), fixture(10, [7, 0])]
    new = same + [
        fixture(6, [0, 0]),
        fixture(7, "unverified"),
        fixture(9, start=inside),
        fixture(10),
        fixture(11),
    ]
    current = snapshot(new)
    index = inventory(new)
    index["weeks"][1]["updated"] = CURRENT
    current["audit"]["inventory"] = index
    t.evaluate(
        """current=>{
        d={...current,games:[],generated:data.built,audit:{...current.audit,starts:[],expected:0}};
        window.baseline=JSON.stringify(d);
    }""",
        current,
    )
    compare(t, old, "6 changed events", index=inventory(old), overdue=5)
    assert "Overdue at build time · 5 earlier · 5 now" in t.inner_text(
        "#delayChanges > summary"
    )
    assert "Crossed six hours · 2" in t.inner_text("#delayChanges > summary")
    t.click("#delayChanges > summary")
    rows = t.locator("#delayRows tbody tr")
    assert rows.count() == 9
    for label in [
        "Still overdue",
        "Verified result",
        "Unverified score",
        "Listing missing",
        "Schedule changed",
        "Score withdrawn",
        "New listing",
    ]:
        assert label in t.inner_text("#delayRows")
    t.focus("#delayFilter")
    t.keyboard.press("ArrowDown")
    assert t.evaluate("document.activeElement.id === 'delayFilter'")
    assert t.input_value("#delayFilter") == "Crossed six hours"
    assert t.locator("#delayRows tbody th").all_inner_texts() == ["1", "5"]
    assert "Same weekly timestamp" in rows.first.inner_text()
    assert "Newer weekly timestamp" in rows.last.inner_text()
    assert t.inner_text("#delayCount") == "2 of 9 games"
    timing = t.locator("#delayTiming")
    timing.select_option(label="6+ hours after kickoff · 3")
    assert t.locator("#delayRows tbody th").all_inner_texts() == ["5"]
    t.select_option("#delayFilter", "")
    assert t.locator("#delayRows tbody th").all_inner_texts() == ["4", "5", "10"]
    t.select_option("#delayFilter", "Verified result")
    assert not rows.count() and "Choose Any file timing" in t.inner_text("#delayCount")
    timing.select_option("")
    assert t.locator("#delayRows tbody th").all_inner_texts() == ["6"]
    assert t.locator("#changeRows tbody tr").count() == 6
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    compare(t, new, "0 changed events")
    t.click("#delayChanges > summary")
    assert "Update times unavailable" in t.inner_text("#delayRows")
    assert not t.locator("#changeRows table").count()
    compare(t, old, "Cannot compare", overdue=4)
    assert not t.locator("#delayChanges").count()
    bad = inventory(old)
    bad["weeks"][0]["overdue"] = 99
    compare(t, old, "Cannot compare", index=bad)
    assert not t.locator("#delayChanges").count()
    assert t.evaluate("window.baseline===JSON.stringify(d)")


def gap_rows(games, checks):
    return [
        dict(
            week=week,
            away=away,
            home=home,
            time=start,
            final=result == "unverified",
            updated=checks[key]["updated"],
            archive=checks[key]["archive"],
        )
        for key, week, away, home, start, result in games
        if key in checks
    ]


def compare_result_changes(t):
    # The same ID does not establish that the schedule stayed the same.
    old = [
        fixture(1, "unverified"),
        fixture(10),
        fixture(11, "unverified"),
        fixture(12, "unverified"),
        fixture(13, "unverified"),
        fixture(14, "unverified", away=None),
        fixture(15, "unverified", away="TBA"),
        fixture(16, "unverified", away="H"),
        fixture(20, [3, 7]),
        fixture(21, [3, 7]),
        fixture(22, [3, 7]),
        fixture(23, [3, 7]),
        fixture(24, [3, 7]),
        fixture(25, [3, 7]),
        fixture(26, "unverified"),
    ]
    new = [
        fixture(1, [0, 0]),
        fixture(10, [3, 7]),
        fixture(11, [3, 7], week=2),
        fixture(12, [3, 7], away="H", home="V"),
        fixture(13, [3, 7], start="2026-01-01T18:00:00.000001+00:00"),
        fixture(14, [3, 7], away=None),
        fixture(15, [3, 7], away="TBA"),
        fixture(16, [3, 7], away="H"),
        fixture(17, [3, 7]),
        fixture(20, "unverified"),
        fixture(21),
        fixture(23, [7, 3]),
        fixture(24, [3, 7]),
        fixture(25, [3, 14], week=2),
        fixture(26, "unverified"),
    ]
    current = snapshot(new)
    current["audit"]["inventory"] = inventory(new)
    t.evaluate(
        """current=>{
        d={...current,games:[],generated:data.built,audit:{...current.audit,starts:[],expected:0}};
        window.baseline=JSON.stringify([d,notes]);
    }""",
        current,
    )
    compare(t, old[::-1], "14 changed events", index=inventory(old))
    assert "Verified weekly results · 6 earlier, 12 now" in t.inner_text(
        "#changeStatus"
    )
    assert "Newly verified IDs · 9" in t.inner_text("#changeStatus")
    assert "Previously verified results now missing or unverified · 3" in t.inner_text(
        "#changeStatus"
    )
    ids = t.locator("#changeRows tbody th")
    for label, expected in [
        ("Verified after unverified final", ["1"]),
        ("Verified after no score", ["10"]),
        ("Verified on revised listing", ["11", "12", "13"]),
        ("Verified with unresolved identity", ["14", "15", "16"]),
        ("Verified on new listing", ["17"]),
        ("Verification lost", ["20"]),
        ("Verified score withdrawn", ["21"]),
        ("Verified listing missing", ["22"]),
        ("Verified score changed", ["23"]),
        ("Scores differ on unmatched listings", ["25"]),
    ]:
        t.select_option("#changeResult", label)
        assert sorted(ids.all_inner_texts()) == expected
        assert label in t.inner_text("#changeRows")
        assert f"{label} · {len(expected)}" in t.inner_text("#changeResult")
    t.select_option("#changeResult", "gained")
    assert ids.count() == 9
    t.select_option("#changeResult", "lost")
    assert sorted(ids.all_inner_texts()) == ["20", "21", "22"]
    t.select_option("#changeResult", "Verified on revised listing")
    assert "18:00:00.000001 UTC" in t.inner_text("#changeRows")
    t.select_option("#changeWeek", "2")
    assert ids.all_inner_texts() == ["11"]
    t.select_option("#changeWeek", "1")
    assert t.inner_text("#changedCount") == "3 of 14 changed events"
    t.select_option("#changeReason", "unverified")
    assert t.inner_text("#changedCount") == "0 of 14 changed events"
    t.select_option("#changeResult", "Verification lost")
    assert ids.all_inner_texts() == ["20"]
    assert t.evaluate(
        "window.baseline===JSON.stringify([d,notes]) && document.documentElement.scrollWidth<=innerWidth"
    )
    compare(t, old, "Cannot compare", built=CURRENT)
    assert not t.locator("#changeResult").count()
    compare(t, new, "0 changed events")
    assert not t.locator("#changeResult").count()


def compare_verification_reasons(t):
    # Same teams and kickoff, shuffled gaps, and a reason from an older file.
    old = [
        fixture(1, [13, 20]),
        fixture(10),
        fixture(11, "unverified"),
        fixture(12, "unverified"),
    ]
    games = [
        fixture(1, "unverified"),
        fixture(10, "unverified"),
        fixture(11, [7, 14]),
        fixture(12, "unverified"),
        fixture(13, "unverified", week=2),
        fixture(14, "unverified", week=2),
    ]
    reasons = {
        "1": ("Score recorded", "Score conflict"),
        "10": ("Ambiguous event identity", "Ambiguous event identity"),
        "12": ("No entry", "Archive entry missing"),
        "13": ("Score recorded", "Score conflict"),
        "14": ("No score", "<img src=x> 99-88"),
    }
    checks = {
        key: dict(time=START, updated=EARLIER, overdue=False, archive=label)
        for key, (label, _) in reasons.items()
    }
    gaps = [
        dict(row, id=key, reason=reasons[key][1])
        for key, row in zip(checks, gap_rows(games, checks))
    ]
    current = snapshot(games)
    current["audit"].update(inventory=inventory(games), gaps=gaps[::-1])
    current["notebookChecks"] = checks
    t.evaluate(
        """current=>{
        d={...current,games:[],generated:data.built,audit:{...current.audit,starts:[],expected:0}};
        window.baseline=JSON.stringify([d,notes]);
    }""",
        current,
    )
    prior = {
        key: dict(time=START, updated=EARLIER, overdue=key == "10", archive="No entry")
        for key in ("10", "11", "12")
    }
    imported = [
        dict(row, id=key, reason="Archive entry missing")
        for key, row in zip(prior, gap_rows(old, prior))
    ]
    compare(t, old, "5 changed events", checks=prior, gaps=imported)
    assert "Changed events currently unverified · 4" in t.inner_text("#changeStatus")
    assert "Archive entry missing" not in t.inner_text("#changeRows")
    assert "99-88" not in t.inner_text("#changeRows")
    assert not t.locator("#changeRows img").count()
    ids = t.locator("#changeRows tbody th")
    t.select_option("#changeReason", "unverified")
    assert sorted(ids.all_inner_texts()) == ["1", "10", "13", "14"]
    t.select_option("#changeReason", "Score conflict")
    assert sorted(ids.all_inner_texts()) == ["1", "13"]
    assert "Verification lost" in t.inner_text("#changeRows")
    assert "Score conflict · 2" in t.inner_text("#changeReason")
    t.select_option("#changeWeek", "2")
    assert ids.all_inner_texts() == ["13"]
    t.focus("#changeRows summary")
    t.keyboard.press("Enter")
    assert "Archive · Score recorded" in t.inner_text("#changeRows")
    assert "recorded scores disagree" in t.inner_text("#changeRows")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    t.select_option("#changeReason", "Ambiguous event identity")
    assert t.inner_text("#changedCount") == "0 of 5 changed events"
    t.select_option("#changeWeek", "")
    assert ids.all_inner_texts() == ["10"]
    assert "Ambiguous event identity" in t.inner_text("#changeRows")
    t.select_option("#changeReason", "Reason unavailable")
    assert ids.all_inner_texts() == ["14"]
    assert not t.locator("#changeRows summary").count()
    assert t.evaluate(
        "window.baseline===JSON.stringify([d,notes]) && document.documentElement.scrollWidth<=innerWidth"
    )
    compare(t, old, "Cannot compare", built=CURRENT)
    assert not t.locator("#changeReason").count()
    # Only the current review can supply these schedule details.
    imported[0]["archiveMatchup"] = dict(away="UNTRUSTED", home="X", time=START)
    t.evaluate("""() => {
      const gap = d.audit.gaps.find(g=>g.id==="10");
      gap.archive = d.notebookChecks["10"].archive = "Different kickoff or teams";
      gap.reason = "Kickoff or identity conflict";
      gap.archiveMatchup = {away:"H",home:"V",time:gap.time};
    }""")
    compare(t, old, "5 changed events", checks=prior, gaps=imported)
    t.select_option("#changeReason", "Kickoff or identity conflict")
    assert ids.all_inner_texts() == ["10"]
    t.locator("#changeRows summary").first.press("Enter")
    t.locator("#changeRows .archiveDifference summary").press("Enter")
    assert "Team order reversed" in t.inner_text("#changeRows")
    assert "UNTRUSTED" not in t.text_content("#scheduleComparison")
    t.evaluate("d.audit.gaps.forEach(row=>delete row.id)")
    compare(t, old, "5 changed events")
    assert "Reason unavailable · 4" in t.inner_text("#changeReason")
    compare(t, games, "0 changed events")
    assert not t.locator("#changeReason").count()

    # Matching placeholders do not establish two opponents.
    games = [fixture(1, "unverified", home=" v ")]
    checks = {"1": dict(time=START, updated=EARLIER, overdue=False,
                        archive="Unresolved team codes")}
    gap, = gap_rows(games, checks)
    gap.update(id="1", reason="Unresolved team codes")
    current = snapshot(games)
    current["audit"].update(inventory=inventory(games), gaps=[gap])
    current["notebookChecks"] = checks
    t.evaluate("current=>{d=current}", current)
    compare(t, [fixture(1, home=" v ")], "1 changed event")
    t.select_option("#changeReason", "Unresolved team codes")
    assert ids.all_inner_texts() == ["1"]
    t.locator("#changeRows summary").press("Enter")
    assert "two distinct team codes" in t.inner_text("#changeRows")
    assert "Score recorded" not in t.inner_text("#changeRows")



def compare_archive_conflicts(t):
    """A conflict can persist while its archived kickoff or team order changes."""
    games = [fixture(i, "unverified") for i in (1, 10, 2, 3, 4, 5, 6, 7)]
    games[1][-1] = None
    checks = {
        row[0]: dict(time=START, updated=EARLIER, overdue=row[-1] is None,
                     archive="Different kickoff or teams")
        for row in games
    }
    old = [
        dict(row, id=key, archiveMatchup=dict(away="V", home="H", time=EARLIER))
        for key, row in zip(checks, gap_rows(games, checks))
    ]
    now = deepcopy(old)
    now[0]["archiveMatchup"]["time"] = "2026-01-02T18:00:00.000001+00:00"
    now[1]["archiveMatchup"].update(away="H", home="V")
    old[2]["archiveMatchup"]["away"] = "<img src=x>"
    now[2]["archiveMatchup"]["time"] = "2026-01-01T18:00:00.000001+00:00"
    old[3]["archiveMatchup"]["time"] = "2026-01-02T18:00:00.000000+00:00"
    del old[4]["archiveMatchup"]
    old[5]["archiveMatchup"]["time"] = None
    now[6]["archiveMatchup"]["away"] = "TBD"
    old[7]["archive"] = "No entry"
    del old[7]["archiveMatchup"]
    prior = deepcopy(checks)
    prior["7"]["archive"] = "No entry"
    current = snapshot(games)
    current["audit"].update(inventory=inventory(games), gaps=now[::-1])
    current["notebookChecks"] = checks
    t.evaluate("""s=>{
      d={...s,games:[],generated:data.built,audit:{...s.audit,starts:[],expected:0}};
      window.beforeConflict=JSON.stringify([d,notes,query]);
    }""", current)

    def upload(gaps, expected="0 changed events", rows=games):
        compare(t, rows, expected, index=inventory(rows), checks=prior, gaps=gaps)

    upload(old[::-1])
    status = t.inner_text("#changeStatus")
    assert "Archive status changes · 1 of 8" in status
    assert "Persistent archive conflicts · 7" in status
    assert "Revised · 3 · Unchanged · 1 · Unavailable · 3" in status
    assert t.locator("#evidenceRows tbody th").all_text_contents() == ["7"]
    assert not t.locator("#changeRows").count()
    panel = t.locator("#archiveConflictChanges")
    panel.locator(":scope > summary").press("Enter")
    assert "18:00:00.000001 UTC" in panel.inner_text()
    assert "Later kickoff" in panel.inner_text() and "Earlier kickoff" in panel.inner_text()
    assert "Team order reversed" in panel.inner_text()
    assert "<img src=x>" in panel.inner_text() and not panel.locator("img").count()
    for label, ids in [
        ("Kickoff changed", ["1"]), ("Team codes changed", ["10"]),
        ("Teams and kickoff changed", ["2"]), ("Unchanged conflict", ["3"]),
        ("Details unavailable", ["4", "5", "6"]), ("All revisions", ["1", "10", "2"]),
    ]:
        t.select_option("#archiveConflictFilter", label)
        assert sorted(panel.locator("tbody th").all_inner_texts()) == ids
        assert t.inner_text("#archiveConflictCount") == f"{len(ids)} of 7 games"
        assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    t.fill("#eventLookup", "10")
    t.get_by_role("button", name="Archive conflicts", exact=True).press("Enter")
    expect(t.locator("#archiveConflictRows .scroll")).to_be_focused()
    assert panel.locator("tbody th").all_inner_texts() == ["10"]
    assert t.inner_text("#changeStatus") == status
    # No older IDs means no trustworthy attachment of matchup details.
    legacy = deepcopy(old)
    for gap in legacy:
        del gap["id"]
    upload(legacy)
    assert "Revised · 0 · Unchanged · 0 · Unavailable · 7" in t.inner_text("#changeStatus")
    moved = deepcopy(games)
    moved[0][1] = 2
    shifted = deepcopy(old)
    shifted[0]["week"] = 2
    upload(shifted, "1 changed event", moved)
    assert "1" not in panel.locator("tbody th").all_text_contents()
    # A loss of the weekly score is independent of the archive revision.
    changed = deepcopy(games)
    changed[1][-1] = "unverified"
    earlier_checks = deepcopy(prior)
    earlier_checks["10"]["overdue"] = False
    earlier_gaps = deepcopy(old)
    earlier_gaps[1]["final"] = True
    compare(t, changed, "1 changed event", index=inventory(changed),
            checks=earlier_checks, gaps=earlier_gaps)
    assert "Revised · 3" in t.inner_text("#changeStatus")
    assert t.locator("#changeRows tbody th").all_inner_texts() == ["10"]
    assert panel.locator("tbody tr").count() == 7
    for patch in [dict(time="invalid"), dict(time=START), dict(away=3),
                  dict(home="X" * 41), dict(away=" "), dict(score=99)]:
        bad = deepcopy(old)
        bad[0]["archiveMatchup"].update(patch)
        upload(bad, "Cannot compare")
        assert not t.locator("#scheduleComparison *").count()
    assert t.evaluate("window.beforeConflict===JSON.stringify([d,notes,query])")


def compare_archive(t):
    # Simultaneous starts must stay distinct even if rows change order.
    games = [
        fixture(1),
        fixture(2, "unverified"),
        fixture(3),
        fixture(4, "unverified"),
        fixture(5, [0, 0]),
    ]

    def checks(labels):
        return {
            str(i): dict(
                time=START, updated=EARLIER, overdue=i in (1, 3), archive=label
            )
            for i, label in enumerate(labels, 1)
        }

    old = checks(["No score", "Score recorded", "No entry", "Incomplete score"])
    new = checks(
        ["Score recorded", "No entry", "Reconstructed archive", "Incomplete score"]
    )
    current = snapshot(games)
    current["audit"]["inventory"] = inventory(games)
    current["notebookChecks"] = new
    current["audit"]["gaps"] = [
        dict(row, id=key) for key, row in zip(new, gap_rows(games, new))
    ]
    t.evaluate(
        """current=>{
        d={...current,games:[],generated:data.built,audit:{...current.audit,starts:[],expected:0}};
        window.baseline=JSON.stringify(d);
    }""",
        current,
    )
    compare(t, games[::-1], "0 changed events", index=inventory(games), checks=old)
    assert "Archive status changes · 3 of 4" in t.inner_text("#changeStatus")
    assert not t.locator("#changeRows table").count()
    t.focus("#evidenceChanges summary")
    t.keyboard.press("Enter")
    rows = t.locator("#evidenceRows tbody tr")
    assert rows.count() == 3
    t.fill("#eventLookup", "2")
    assert t.locator("#evidenceRows tbody th").all_inner_texts() == ["2"]
    t.fill("#eventLookup", "")
    assert "Reconstructed archive" in t.inner_text("#evidenceRows")
    assert "Same weekly timestamp" in t.inner_text("#evidenceRows")
    t.focus("#evidenceFilter")
    t.keyboard.press("ArrowDown")
    assert t.evaluate("document.activeElement.id === 'evidenceFilter'")
    assert t.inner_text("#evidenceCount") == "1 of 3 games"
    for reason, key in [
        ("Now recorded", "1"),
        ("No longer recorded", "2"),
        ("Other status change", "3"),
    ]:
        t.select_option("#evidenceFilter", reason)
        assert t.locator("#evidenceRows tbody th").all_inner_texts() == [key]
    assert t.evaluate("document.documentElement.scrollWidth <= innerWidth")
    compare(t, games, "Archive status changes · 0 of 4", checks=new)
    assert not t.locator("#evidenceChanges").count()
    compare(t, games, "Archive comparison unavailable")
    # A different week, kickoff or team cannot supply earlier archive evidence.
    moved = [
        fixture(1, week=2),
        fixture(2, "unverified", away="X"),
        fixture(3, start="2026-01-01T17:00:00+00:00"),
        *games[3:],
    ]
    rescheduled = {**old, "3": {**old["3"], "time": moved[2][4]}}
    compare(t, moved, "Archive status changes · 0 of 1", checks=rescheduled)
    assert t.locator("#changeRows tbody tr").count() == 3
    for patch in [
        {"archive": "<img src=x onerror=alert(1)>"},
        {"archive": "not a status"},
        {"time": EARLIER},
        {"overdue": False},
        {"updated": START},
        {"updated": CURRENT},
    ]:
        bad = {**old, "1": {**old["1"], **patch}}
        compare(t, games, "Cannot compare", index=inventory(games), checks=bad)
        assert not t.locator("#scheduleComparison *").count()
    gaps = gap_rows(games, old)
    identified = [dict(row, id=key) for key, row in zip(old, gaps)]
    compare(t, games, "0 changed events", checks=old, gaps=identified[::-1])
    for inconsistent in [
        [gaps[0], *identified[1:]],
        [dict(identified[0], id="3"), *identified[1:]],
        [
            dict(identified[0], id="3"),
            identified[1],
            dict(identified[2], id="1"),
            identified[3],
        ],
        [dict(identified[0], id=1), *identified[1:]],
        gaps[:-1],
        [gaps[0], *gaps[0:3]],
        [{**gaps[0], "archive": "Score recorded"}, *gaps[1:]],
    ]:
        compare(t, games, "Cannot compare", checks=old, gaps=inconsistent)
        assert not t.locator("#scheduleComparison *").count()
    compare(t, games, "Cannot compare", checks={})
    assert t.evaluate("window.baseline===JSON.stringify(d)")


def frozen_snapshot(results):
    rows = [fixture(i, result, away=f"V{i}") for i, result in enumerate(results)]
    data = snapshot(rows)
    audit = []
    counts = {}
    for key, _, away, home, time, score in rows:
        if isinstance(score, list):
            status = "Graded" if score[0] != score[1] else "Tie"
            reason = (
                "Scores agree" if status == "Graded" else "Excluded from binary scoring"
            )
        else:
            status, reason = "Unverified", "Archive score missing"
        if status != "Graded":
            counts[status] = counts.get(status, 0) + 1
        audit.append(
            dict(
                id=key,
                time=time,
                away=away,
                home=home,
                status=status,
                reason=reason,
                overdue=False,
                weeklyAt=EARLIER,
            )
        )
    data["forward"] = dict(
        generated="2026-01-01T10:00:00+00:00",
        cutoff="2026-01-01T12:00:00+00:00",
        snapshotDigest="a" * 64,
        size=len(audit),
        audit=audit,
        counts=counts,
        graded=len(audit) - sum(counts.values()),
        results=[],
    )
    return data


def compare_frozen_listings(t, sport):
    """Only the current roster can identify a frozen game in weekly changes."""
    def game(n, result=None, start=START):
        away = chr(65 + n)
        key = f"2026_01_{away}_Z" if sport == "nfl" else str(n)
        return fixture(key, result, away=away, home="Z", start=start)

    moved = "2026-01-01T18:00:00.000001+00:00"
    old = [game(1, [0, 7]), game(2), game(3), game(4, [7, 0]), game(10)]
    new = [
        game(1, [7, 0]),
        game(2, [0, 0], moved),
        game(4, "unverified"),
        game(5, [0, 0]),
        game(10, [7, 0]),
    ]
    if sport == "cfb":
        old[0][1] = 0  # Week alone is not part of the frozen matchup.
        new[1][2:4] = ["Z", "C"]
        old[3][2] = "<img src=x onerror=alert(1)>"
    current = snapshot(new)
    forward = frozen_snapshot([[7, 0], [0, 0], None, "unverified", [0, 0]])["forward"]
    audit = forward["audit"]
    for i, row in enumerate(audit, 1):
        key, _, away, home, _, _ = game(i)
        row.update(id=key, away=away, home=home)
    audit[1].update(status="Schedule changed", reason="Team order or kickoff differs")
    audit[2].update(weeklyAt=None, reason="No weekly listing")
    audit[3].update(archive="No score")
    forward["counts"] = {"Schedule changed": 1, "Unverified": 2, "Tie": 1}
    forward["audit"].reverse()
    current["forward"] = forward
    checks = {
        game(4)[0]: dict(time=START, updated=EARLIER, overdue=False, archive="No score")
    }
    current["notebookChecks"] = checks
    gaps = gap_rows(new, checks)
    gaps[0].update(id=game(4)[0], reason="Archive score missing")
    current["audit"].update(inventory=inventory(new), gaps=gaps)
    t.evaluate(
        """current=>{
          d={...current,games:[],generated:data.built,audit:{...current.audit,starts:[],expected:0}};
          // Replace the old league's age labels along with its underlying data.
          document.querySelector("#view").innerHTML=weeklyPanel();
          document.querySelector("#weeklyChanges").open=true;
          window.beforeLinks=JSON.stringify([d,notes]);
        }""",
        current,
    )
    compare(t, old, "6 changed events", index=inventory(old))
    assert "Changed IDs in the frozen cohort · 5" in t.inner_text("#changeStatus")
    select = t.get_by_role("combobox", name="Filter by current frozen matchup")
    ids = t.locator("#changeRows tbody th")
    select.press("ArrowDown")
    assert select.input_value() == "all"
    assert ids.all_inner_texts() == [game(i)[0] for i in range(1, 6)]
    select.select_option(label="Revised matchup · 1")
    t.fill("#eventLookup", game(2)[0])
    assert ids.all_inner_texts() == [game(2)[0]]
    details = t.locator("#changeRows .frozenListing")
    details.locator("summary").press("Enter")
    assert "Earlier · Exact matchup" in details.inner_text()
    assert "Kickoff changed" in details.inner_text()
    assert "18:00:00.000001 UTC" in t.inner_text("#changeRows")
    if sport == "cfb":
        assert "Team order reversed" in details.inner_text()
    button = details.get_by_role("button", name="Compare schedules", exact=False)
    button.press("Enter")
    expect(t.locator("#scheduleReview")).to_be_visible()
    assert "Frozen matchup" in t.inner_text("#scheduleReview")
    t.keyboard.press("Escape")
    expect(t.locator("#scheduleReview")).to_have_count(0)
    expect(button).to_be_focused()
    assert select.input_value() == "Revised matchup"
    assert t.input_value("#eventLookup") == game(2)[0]
    t.fill("#eventLookup", "")
    select.select_option("No current listing")
    details.locator("summary").press("Enter")
    assert ids.all_inner_texts() == [game(3)[0]]
    assert "Current · No weekly listing" in details.inner_text()
    assert not details.locator("button").count()
    select.select_option(label="Exact matchup · 3")
    assert ids.all_inner_texts() == [game(i)[0] for i in (1, 4, 5)]
    t.select_option("#changeResult", "Verification lost")
    assert t.inner_text("#changedCount") == "1 of 6 changed events"
    details.locator("summary").press("Enter")
    assert "Current frozen status · Unverified" in details.inner_text()
    assert not t.locator("#changeRows img").count()
    trigger = details.locator("[data-gap-event]")
    trigger.press("Enter")
    expect(t.locator("#weeklyGap")).to_be_visible()
    assert "Archive score missing" in t.inner_text("#weeklyGap")
    t.keyboard.press("Escape")
    expect(t.locator("#weeklyGap")).to_have_count(0)
    expect(trigger).to_be_focused()
    t.select_option("#changeResult", "Verified on new listing")
    details.locator("summary").press("Enter")
    assert "Earlier · No weekly listing" in details.inner_text()
    assert "Current frozen status · Tie" in details.inner_text()
    t.select_option("#changeClock", "Same")
    assert ids.all_inner_texts() == [game(5)[0]]
    select.select_option("Revised matchup")
    assert t.inner_text("#changedCount") == "0 of 6 changed events"
    assert t.evaluate(
        "window.beforeLinks===JSON.stringify([d,notes]) && document.documentElement.scrollWidth<=innerWidth"
    )
    # A legacy import cannot supply a replacement roster or invent a grade.
    compare(t, old, "6 changed events", sources={"forward": {"size": 99}})
    assert t.locator("#changeRows .frozenListing").count() == 5
    compare(t, old, "Cannot compare", built=CURRENT)
    assert not select.count()
    compare(t, new, "0 changed events")
    assert not select.count()
    t.evaluate("d.forward.audit[1].id=d.forward.audit[0].id")
    compare(t, old, "Frozen roster could not be validated")
    assert not select.count() and ids.count() == 6
    t.evaluate("delete d.forward")
    compare(t, old, "6 changed events", sources={"forward": forward})
    assert not select.count() and not details.count()


def compare_panel(t):
    old = frozen_snapshot([[7, 0], "unverified", [3, 0], [0, 0], [7, 3], "unverified"])
    new = frozen_snapshot(
        ["unverified", [0, 7], [0, 3], "unverified", [10, 3], "unverified"]
    )
    old["forward"]["audit"][-1]["reason"] = "<img src=x onerror=alert(1)>"
    new["forward"]["audit"][-1]["archive"] = "Score recorded"
    old["forward"]["audit"].reverse()

    def install_current(snapshot):
        # The 30-second age refresh reads the active schedule even when the
        # comparison only uses frozen games. Exercise it on every swap.
        t.evaluate(
            """([current, built]) => {
              data.built = built;
              d = {...current, games: [], generated: built,
                   audit: {...current.audit, starts: [], expected: 0}};
              updateTimes();
            }""",
            [snapshot, CURRENT],
        )

    install_current(new)
    t.evaluate("""() => {
      window.baseline = JSON.stringify(d);
      document.querySelector("#view").innerHTML = forwardPanel(d.forward);
    }""")
    t.click("#panelChanges summary")

    def upload(snapshot, expected, built=EARLIER):
        payload = json.dumps(dict(built=built, leagues=dict(cfb=snapshot)))
        html = f"<script>const data={payload};\nwindow.executed=true;</script>"
        t.set_input_files(
            "#priorPanel",
            dict(name="old.html", mimeType="text/html", buffer=html.encode()),
        )
        expect(t.locator("#priorPanel")).to_have_value("")
        expect(t.locator("#panelStatus")).to_contain_text(expected)

    # File times change while the frozen statuses and kickoffs stay fixed.
    prior_build = "2026-01-03T13:00:00+00:00"
    exact = "2026-01-03T12:00:00+00:00"
    short = "2026-01-03T11:59:59.999999+00:00"

    def pending_snapshot(current):
        sample = frozen_snapshot([None] * 8)
        clocks = [exact, short, exact, short, short, exact, exact, exact] if current else [
            short, EARLIER, exact, exact, short, exact, exact, exact
        ]
        for i, (event, row) in enumerate(zip(sample["weeklyV1"], sample["forward"]["audit"])):
            if i == 5:
                event[0] = row["id"] = "10"
            event[1] = 9 if current and i == 5 else i
            event[4] = CURRENT if i == 6 else "2026-01-04T12:00:00+00:00"
            row.update(time=event[4], weeklyAt=clocks[i], status="Pending", reason="Awaiting kickoff")
            if i == 7:
                event[2] = "OTHER"
                row["status"] = "Schedule changed"
        sample["forward"]["counts"] = {"Pending": 7, "Schedule changed": 1}
        index = inventory(sample["weeklyV1"])
        for file, updated in zip(index["weeks"], clocks):
            file["updated"] = updated
        sample["audit"]["inventory"] = index
        return sample

    prior = pending_snapshot(False)
    prior["forward"]["audit"].reverse()
    install_current(pending_snapshot(True))
    t.evaluate("""() => {
      window.beforePending=JSON.stringify([d,notes]);
      window.savedClock=Date.now;
      Date.now=()=>Date.parse(data.built);
      $("view").innerHTML=forwardPanel(d.forward);
      $("panelChanges").open=true;
      updateTimes();
    }""")
    upload(prior, "0 of 8 games changed", prior_build)
    panel = t.locator("#pendingFiles")
    assert panel.count() == 1 and not t.locator("#panelFilter").count()
    panel.locator(":scope > summary").press("Enter")
    age = panel.get_by_role("combobox", name="File age at kickoff")
    direction = panel.get_by_role("combobox", name="Pending file timestamp")
    query = panel.get_by_role("searchbox")
    entries = panel.locator("li:visible")
    assert entries.count() == 5
    age.select_option("Now within 24 hours")
    assert entries.count() == 1 and "Event 0" in entries.inner_text()
    entries.locator("summary").press("Enter")
    assert "2026-01-03 11:59:59.999999 UTC" in entries.inner_text()
    assert "2026-01-04 11:59:59.999999 UTC" in entries.inner_text()
    assert "2026-01-04 12:00:00 UTC" in entries.inner_text()
    age.select_option("Still over 24 hours")
    assert entries.count() == 2
    direction.select_option("Newer")
    assert "Event 1" in entries.inner_text()
    query.fill("  Event 1 ")
    entries.locator("summary").press("Enter")
    link = entries.get_by_role("button", name="Review current forecast for event 1", exact=True)
    assert link.count() == 1
    audit = t.locator("#forwardAudit")
    audit.locator(":scope > summary").press("Enter")
    t.fill("#auditQuery", "Event 7")
    t.select_option("#auditFilter", "Schedule changed")
    link.press("Enter")
    table = t.locator("#auditRows .scroll")
    expect(table).to_be_focused()
    assert t.input_value("#auditQuery") == "Event 1"
    assert t.inner_text("#auditCount") == "1 of 8 games"
    assert "Reaches 24 hours" in table.inner_text()
    t.evaluate("Date.now=()=>Date.parse(data.built)+86400000; updateTimes()")
    assert "Weekly file over 24 hours old" in table.inner_text()
    assert "Kickoff reached" in table.inner_text()
    expect(table).to_be_focused()
    t.fill("#auditQuery", "Event 10")
    back = t.get_by_role("button", name="Back to pending comparison")
    back.press("Enter")
    expect(link).to_be_focused()
    assert query.input_value() == "  Event 1 "
    assert age.input_value() == "Still over 24 hours" and direction.input_value() == "Newer"
    assert t.input_value("#auditQuery") == "Event 7"
    assert t.input_value("#auditFilter") == "Schedule changed"
    assert "Event 7" in table.inner_text()
    audit.locator(":scope > summary").press("Enter")
    t.evaluate('d.weeklyV1[1][2]="OTHER"')
    link.press("Enter")
    assert "could not be confirmed" in panel.get_by_role("status").inner_text()
    assert not back.count() and not audit.evaluate("x=>x.open")
    t.evaluate('d.weeklyV1[1][2]="V1"')
    link.press("Enter")
    back.press("Enter")
    expect(link).to_be_focused()
    assert not audit.evaluate("x=>x.open")
    # A manual change to the comparison can hide the original button.
    link.press("Enter")
    query.fill("Event 4")
    back.press("Enter")
    expect(query).to_be_focused()
    assert query.input_value() == "Event 4"
    assert not entries.count() and "0 of 5" in panel.get_by_role("status").inner_text()
    direction.select_option("Same")
    assert "Event 4" in entries.inner_text()
    query.fill("")
    age.select_option("Still within 24 hours")
    assert "Event 2" in entries.inner_text()
    direction.select_option("Older")
    age.select_option("Now over 24 hours")
    assert "Event 3" in entries.inner_text()
    assert t.evaluate("window.beforePending===JSON.stringify([d,notes])")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    entries.locator("summary").press("Enter")
    entries.get_by_role("button").press("Enter")
    assert back.count() == 1
    invalid = deepcopy(prior)
    invalid["audit"]["inventory"]["weeks"][0]["updated"] = exact
    upload(invalid, "Cannot compare", prior_build)
    assert not panel.count() and not back.count()
    assert not audit.evaluate("x=>x.open")
    assert t.input_value("#auditQuery") == "Event 7"
    missing = deepcopy(prior)
    missing["weeklyV1"].pop(0)
    missing["audit"]["weeklyCount"] -= 1
    missing["audit"]["inventory"]["weeks"].pop(0)
    missing["forward"]["audit"][-1]["weeklyAt"] = None
    upload(missing, "Weekly listings added 1", prior_build)
    assert panel.locator("li").count() == 4
    assert "Event 0" not in panel.text_content()
    del prior["audit"]["inventory"]
    upload(prior, "0 of 8 games changed", prior_build)
    assert not panel.count()
    t.evaluate("""() => {
      Date.now=window.savedClock;
      d=JSON.parse(window.baseline);
      $("view").innerHTML=forwardPanel(d.forward);
      $("panelChanges").open=true;
    }""")

    # Three identical weekly matchups have newer, identical and older files.
    # A week reassignment and a placeholder must stay out of that comparison.
    def file_snapshot(current):
        sample = frozen_snapshot([None] * 5)
        tick = timedelta(microseconds=1 if current else 2)
        kickoff = datetime.fromisoformat(START)
        clocks = [kickoff - tick, kickoff, kickoff + tick, kickoff, kickoff]
        for i, (event, row) in enumerate(
            zip(sample["weeklyV1"], sample["forward"]["audit"])
        ):
            event[1] = 9 if current and i == 3 else i
            if i == 4:
                event[2] = row["away"] = "TBD"
            row.update(
                weeklyAt=clocks[i].isoformat(),
                overdue=True,
                reason="No verified score",
            )
        return sample

    prior = file_snapshot(False)
    prior["forward"]["audit"].reverse()
    install_current(file_snapshot(True))
    t.evaluate("window.beforeFiles=JSON.stringify([d,notes])")
    upload(prior, "0 of 5 games changed")
    files = t.locator("#frozenFiles")
    assert files.count() == 1
    assert not t.locator("#panelFilter").count()
    assert "New grades 0 · Withdrawn 0 · Reversed winners 0" in t.inner_text(
        "#panelStatus"
    )
    files.locator(":scope > summary").press("Enter")
    direction = files.get_by_role("combobox", name="Compare weekly timestamps")
    entries = files.locator("li:visible")
    assert entries.count() == 3
    assert not files.locator("button").count()
    cases = [
        ("Newer", "Before kickoff", "17:59:59.999998", "17:59:59.999999"),
        ("Same", "At kickoff", "18:00:00", "18:00:00"),
        ("Older", "First six hours", "18:00:00.000002", "18:00:00.000001"),
    ]
    for i, (label, phase, earlier, current) in enumerate(cases):
        direction.select_option(label=f"{label} (1)")
        assert entries.count() == 1 and f"Event {i}" in entries.inner_text()
        entries.locator("summary").press("Enter")
        assert f"Earlier file · {phase}\n2026-01-01 {earlier} UTC" in entries.inner_text()
        assert f"Current file · {phase}\n2026-01-01 {current} UTC" in entries.inner_text()
    direction.select_option("")
    assert entries.count() == 3
    timing = files.get_by_role("combobox", name="File timing without a score")
    assert timing.count() == 1
    for i, label in enumerate(["Current file before kickoff", "Current file at kickoff", "Both after kickoff"]):
        timing.select_option(label=f"{label} (1)")
        assert entries.count() == 1 and f"Event {i}" in entries.inner_text()
        assert entries.locator("details").evaluate("el=>el.open")
    timing.select_option("")
    assert t.evaluate("window.beforeFiles===JSON.stringify([d,notes])")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    invalid = deepcopy(prior)
    invalid["forward"]["audit"][0]["weeklyAt"] = CURRENT
    upload(invalid, "Cannot compare")
    assert not files.count()
    t.evaluate("d=JSON.parse(window.baseline)")

    # Archive updates can arrive independently of the weekly file. A missing
    # label in a legacy review cannot establish that a score was absent.
    prior = file_snapshot(False)
    latest = file_snapshot(True)
    for sample, labels in [
        (prior, ["No score", None, "Score recorded"]),
        (latest, ["Score recorded", "Score recorded", "Ambiguous event identity"]),
    ]:
        for row, label in zip(sample["forward"]["audit"], labels):
            if label:
                row["archive"] = label
    prior["forward"]["audit"].reverse()
    install_current(latest)
    t.evaluate("window.beforeArchives=JSON.stringify([d,notes])")
    upload(prior, "2 of 5 games changed")
    files.locator(":scope > summary").press("Enter")
    archive = files.get_by_role("combobox", name="Current archive status")
    assert archive.count() == 1
    archive.select_option(label="Score recorded (2)")
    assert entries.count() == 2
    timing.select_option("Current file before kickoff")
    direction.select_option("Newer")
    assert "Event 0" in entries.inner_text()
    entries.locator("summary").press("Enter")
    assert "Earlier archive · No score" in entries.inner_text()
    assert "Current archive · Score recorded" in entries.inner_text()
    direction.select_option("Same")
    assert "0 of 3" in files.get_by_role("status").inner_text()
    timing.select_option("")
    entries.locator("summary").press("Enter")
    assert "Earlier archive · Status unavailable" in entries.inner_text()
    assert "Current archive · Score recorded" in entries.inner_text()
    direction.select_option("")
    archive.select_option("Ambiguous event identity")
    entries.locator("summary").press("Enter")
    assert "Earlier archive · Score recorded" in entries.inner_text()
    assert "Current archive · Ambiguous event identity" in entries.inner_text()
    archive.select_option("")
    assert entries.count() == 3 and entries.locator("details[open]").count() == 3
    assert "New grades 0" in t.inner_text("#panelStatus")
    assert t.evaluate("window.beforeArchives===JSON.stringify([d,notes])")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    prior["forward"]["audit"][-1]["archive"] = "<img src=x>"
    upload(prior, "Cannot compare")
    assert not files.count()
    t.evaluate("d=JSON.parse(window.baseline)")

    # Compare the file clocks, even when neither audit disposition changes.
    def scoreless_files(offsets):
        sample = frozen_snapshot([None] * len(offsets))
        for i, (event, row) in enumerate(zip(sample["weeklyV1"], sample["forward"]["audit"])):
            event[1] = i
            stamp = datetime.fromisoformat(START) + timedelta(microseconds=offsets[i])
            row.update(weeklyAt=stamp.isoformat(), overdue=True, reason="No verified score")
        return sample

    prior = scoreless_files([-1, 0, -2, 1, 1, -1])
    prior["forward"]["audit"].reverse()
    install_current(scoreless_files([1, 1, -1, 0, 2, 0]))
    t.evaluate("window.beforeClocks=JSON.stringify([d,notes])")
    upload(prior, "0 of 6 games changed")
    summary = t.inner_text("#panelStatus")
    assert "Advanced past kickoff without a score · 2" in summary
    assert not t.locator("#panelFilter").count()
    files.locator(":scope > summary").press("Enter")
    timing.select_option(label="Advanced past kickoff (2)")
    assert entries.count() == 2
    assert all(f"Event {i}" in entries.nth(i).inner_text() for i in range(2))
    entries.last.locator("summary").press("Enter")
    assert "18:00:00.000001 UTC" in entries.last.inner_text()
    direction.select_option("Older")
    assert not entries.count() and "0 of 6" in files.get_by_role("status").inner_text()
    timing.select_option("Back to kickoff or earlier")
    assert "Event 3" in entries.inner_text()
    direction.select_option("Newer")
    for label, key in [("Current file before kickoff", 2), ("Both after kickoff", 4),
                       ("Current file at kickoff", 5)]:
        timing.select_option(label)
        assert f"Event {key}" in entries.inner_text()
    timing.select_option("Advanced past kickoff")
    assert entries.last.locator("details").evaluate("el=>el.open")
    assert t.inner_text("#panelStatus") == summary
    assert t.evaluate("window.beforeClocks===JSON.stringify([d,notes])")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    t.evaluate("d=JSON.parse(window.baseline)")

    # A final can change without changing the winner or the frozen disposition.
    # A one-microsecond advance clears the warning. A rollback does not.
    first = frozen_snapshot([[24, 13], [10, 31], [34, 17]])
    later = frozen_snapshot([[27, 13], [10, 38], [30, 14]])
    for i, delta in enumerate([0, -1, 1]):
        first["weeklyV1"][i][1] = later["weeklyV1"][i][1] = i
        later["forward"]["audit"][i]["weeklyAt"] = (
            datetime.fromisoformat(EARLIER) + timedelta(microseconds=delta)
        ).isoformat()
    install_current(later)
    t.evaluate("window.beforeWarnings=JSON.stringify([d,notes])")
    upload(first, "0 of 3 games changed")
    warnings = t.locator("#frozenWarnings")
    assert warnings.count() == 1
    assert "Weekly result warnings 2" in t.inner_text("#panelStatus")
    assert not files.count() and not t.locator("#panelFilter").count()
    corrections = t.locator("#frozenCorrections")
    assert "Score changes with the same winner · 3" in t.inner_text("#panelStatus")
    assert "New grades 0 · Withdrawn 0 · Reversed winners 0" in t.inner_text("#panelStatus")
    corrections.locator(":scope > summary").press("Enter")
    selector = corrections.get_by_role("combobox", name="Filter score changes")
    matches = corrections.locator("li:visible")
    assert matches.count() == 3
    for i, (clock_label, winner, side) in enumerate([
        ("Same", "Away win", "Away score changed"),
        ("Older", "Home win", "Home score changed"),
        ("Newer", "Away win", "Both scores changed"),
    ]):
        selector.select_option(label=f"{clock_label} (1)")
        assert matches.count() == 1
        assert all(term in matches.inner_text() for term in (f"Event {i}", winner, side))
        matches.locator("summary").press("Enter")
        assert "Earlier file" in matches.inner_text() and "Current file" in matches.inner_text()
    assert "18:00:00.000001 UTC" in matches.inner_text()
    assert not corrections.locator("button").count()  # Legacy file lacks archive evidence.
    warnings.locator(":scope > summary").press("Enter")
    warning_filter = warnings.get_by_role("combobox", name="Filter result warnings")
    flagged = warnings.locator("li:visible")
    assert flagged.count() == 2
    assert "Event 2" not in warnings.text_content()
    for i, direction_label in enumerate(["Same", "Older"]):
        warning_filter.select_option(label=f"{direction_label} (1)")
        assert flagged.count() == 1
        assert f"Event {i}" in flagged.inner_text()
        assert "Verified score changed" in flagged.inner_text()
        flagged.locator("summary").press("Enter")
        assert "Earlier file" in flagged.inner_text()
        assert "Current file" in flagged.inner_text()
    assert "17:59:59.999999 UTC" in flagged.inner_text()
    assert selector.input_value() == "Newer" and matches.count() == 1
    selector.select_option("")
    assert matches.count() == 3 and flagged.count() == 1
    assert t.evaluate("window.beforeWarnings===JSON.stringify([d,notes])")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    invalid = deepcopy(first)
    invalid["forward"]["audit"][0]["weeklyAt"] = CURRENT
    upload(invalid, "Cannot compare")
    assert not warnings.count() and not corrections.count()
    t.evaluate("d=JSON.parse(window.baseline)")

    # The same weekly rows must also agree with the frozen kickoff.
    for sample in (first, later):
        for event, row in zip(sample["weeklyV1"], sample["forward"]["audit"]):
            event[4] = "2026-01-01T18:01:00+00:00"
            row.update(status="Schedule changed", reason="Revised kickoff")
        sample["forward"].update(graded=0, counts={"Schedule changed": 3})
    install_current(later)
    upload(first, "0 of 3 games changed")
    assert not warnings.count() and not corrections.count()

    # A changed tie has no winner. A reassigned week is a different listing.
    first = frozen_snapshot([[3, 3], [7, 3], [7, 3]])
    later = frozen_snapshot([[6, 6], [8, 3], [7, 3]])
    later["weeklyV1"][1][1] = 2
    install_current(later)
    upload(first, "0 of 3 games changed")
    assert not corrections.count()
    assert warnings.locator("li").count() == 1
    assert "Event 0" in warnings.text_content()
    moves = t.locator("#frozenMoves")
    moves.locator(":scope > summary").press("Enter")
    assert moves.locator("li").count() == 1
    moves.locator("li summary").press("Enter")
    assert "Event 1 · Week 1 → Week 2 · Away win · Away score changed" in moves.inner_text()
    assert "Earlier weekly inventory unavailable" in moves.inner_text()
    assert "Same timestamp as the earlier listing" in moves.inner_text()
    assert not moves.locator("button").count()
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")

    # Final additions and removals can also accompany grade changes.
    first = frozen_snapshot([None, [7, 3]])
    later = frozen_snapshot([[0, 7], None])
    for sample, index in [(first, 0), (later, 1)]:
        sample["forward"]["audit"][index].update(overdue=True, reason="No score")
    install_current(later)
    upload(first, "2 of 2 games changed")
    assert not moves.count()
    assert "New grades 1 · Withdrawn 1 · Reversed winners 0" in t.inner_text(
        "#panelStatus"
    )
    assert warnings.locator("li").count() == 2
    assert "Weekly final added · New grade" in warnings.text_content()
    assert "Weekly final removed · Grade withdrawn" in warnings.text_content()
    t.evaluate("d=JSON.parse(window.baseline)")

    # Compare weekly evidence even if the audit reasons and grade counts agree.
    # Event 1 loses its final in an older file. Event 2 moves to another week.
    def result_snapshot(current):
        final = "unverified"
        results = [final, None, final, None, final] if current else [
            None, final, None, None, final
        ]
        sample = frozen_snapshot(results)
        for i, (event, row) in enumerate(
            zip(sample["weeklyV1"], sample["forward"]["audit"])
        ):
            event[1] = 9 if current and i == 2 else i
            event[4] = row["time"] = "2026-01-02T17:00:00+00:00"
            row.update(
                reason="Awaiting confirmation",
                weeklyAt=START if current and i == 1 else EARLIER,
                overdue=current and results[i] is None,
            )
        return sample

    prior = result_snapshot(False)
    prior["forward"]["audit"].reverse()
    install_current(result_snapshot(True))
    t.evaluate("window.beforeResults=JSON.stringify([d,notes])")
    upload(prior, "3 of 5 games changed")
    status = t.inner_text("#panelStatus")
    assert "New grades 0 · Withdrawn 0 · Reversed winners 0" in status
    assert "Unverified finals added 1 · Removed 1" in status
    assert "Weekly result warnings 2" in status
    warnings.locator(":scope > summary").press("Enter")
    assert flagged.count() == 2
    assert "Weekly final added" in flagged.nth(0).inner_text()
    assert "Weekly final removed" in flagged.nth(1).inner_text()
    assert "Event 2" not in warnings.text_content()
    warning_filter.select_option("Older")
    selector = t.locator("#panelFilter")
    assert "All grade changes" not in selector.inner_text()
    changes = t.locator("#panelTable tbody tr")
    assert changes.locator("td:first-of-type").all_inner_texts() == [
        "Unverified final added",
        "Unverified final removed",
        "Score became overdue",
    ]
    for index, action in enumerate(["added", "removed"]):
        selector.select_option(label=f"Unverified final {action} · 1")
        assert changes.count() == 1 and f"Event {index}" in changes.inner_text()
        before, after = changes.locator("td").all_inner_texts()[-2:]
        assert "Weekly · No score" in (after if index else before)
        assert "Weekly · Unverified final" in (before if index else after)
        assert ("Older" if index else "Same") + " weekly timestamp" in after
        assert t.inner_text("#panelStatus") == status
    selector.select_option("")
    search = t.locator("#panelQuery")
    search.fill("weekly · no score")
    assert changes.count() == 3
    search.fill("weekly · unverified final")
    assert changes.count() == 2
    files.locator(":scope > summary").press("Enter")
    assert entries.count() == 4 and "Event 2" not in files.text_content()
    direction.select_option("Older")
    assert entries.count() == 1 and "Unverified final removed" in entries.inner_text()
    direction.select_option("Same")
    assert entries.count() == 3 and "Unverified final added" in files.inner_text()
    assert "Still no score" in files.inner_text()
    result = files.locator("#frozenResult")
    result.select_option(label="Unverified final (2)")
    assert entries.count() == 2
    query = files.locator("#frozenSearch")
    query.fill("v4")
    assert entries.count() == 1 and "Event 4" in entries.inner_text()
    query.fill("")
    result.select_option("")
    assert "Final still unverified" in files.inner_text()
    timing.select_option("Both after kickoff")
    assert entries.count() == 1 and "Event 3" in entries.inner_text()
    assert "Advanced past kickoff" not in timing.inner_text()
    timing.select_option("")
    assert flagged.count() == 1 and "Event 1" in flagged.inner_text()
    assert t.evaluate("window.beforeResults===JSON.stringify([d,notes])")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    t.evaluate("d=JSON.parse(window.baseline)")

    # The build clock can pass kickoff without any change to the weekly file.
    def clock_snapshot(pending):
        data = frozen_snapshot([None, None, None, None])
        starts = [
            "2026-01-03T12:00:00.000001+00:00",
            "2026-01-03T12:00:00+00:00",
            EARLIER,
            "2026-01-02T17:59:59+00:00",
        ]
        for i, start in enumerate(starts):
            data["weeklyV1"][i][4] = start
            row = data["forward"]["audit"][i]
            waiting = pending and i != 3
            row.update(
                time=start,
                weeklyAt=START,
                status="Pending" if waiting else "Unverified",
                reason=(
                    "Awaiting kickoff" if waiting else "Weekly file predates kickoff"
                ),
                overdue=not pending and i != 0,
            )
        data["forward"]["counts"] = (
            {"Pending": 3, "Unverified": 1} if pending else {"Unverified": 4}
        )
        return data

    install_current(clock_snapshot(False))
    t.evaluate("window.clockState=JSON.stringify(d)")
    upload(clock_snapshot(True), "4 of 4 games changed")
    assert not warnings.count()
    assert files.locator("li").count() == 1
    assert "Event 3 · Same weekly timestamp" in files.locator("li summary").text_content()
    assert "New grades 0 · Withdrawn 0 · Reversed winners 0" in t.inner_text(
        "#panelStatus"
    )
    assert t.locator("#panelRows tbody td:first-of-type").all_inner_texts() == [
        "Scheduled kickoff passed · no score",
        "Scheduled kickoff passed · score overdue",
        "Scheduled kickoff passed · score overdue",
        "Score became overdue",
    ]
    assert t.evaluate("window.clockState===JSON.stringify(d)")
    t.evaluate("d=JSON.parse(window.baseline)")

    upload(old, "5 of 6 games changed")
    # Winner reversal and same-winner correction only. Verification changes
    # alone are insufficient to infer a change to an existing final.
    assert warnings.locator("li").count() == 2
    assert "Event 2" in warnings.text_content() and "Event 4" in warnings.text_content()
    assert corrections.locator("li").count() == 1
    assert "Event 4" in corrections.locator("li").text_content()
    assert files.locator("li").count() == 1
    assert "Event 5" in files.locator("li summary").text_content()
    assert "Jan 2" in t.inner_text("#panelStatus")
    assert t.locator("#panelRows tbody tr").count() == 5
    assert "New grades 1 · Withdrawn 1 · Reversed winners 1" in t.inner_text(
        "#panelStatus"
    )
    for text in [
        "Grade withdrawn",
        "New grade",
        "Winner reversed",
        "Status changed",
        "Reason changed",
    ]:
        assert text in t.inner_text("#panelRows")
    assert not t.locator("#panelRows img").count()
    assert t.evaluate(
        "!window.executed && document.documentElement.scrollWidth <= innerWidth"
    )
    # Two wins in opposite directions can only be read from the validated
    # weekly results. This fixture predates explicit outcome labels.
    summary = t.inner_text("#panelStatus")
    select = t.get_by_role("combobox", name="Change type")
    query = t.get_by_role("searchbox", name="Search frozen changes")
    table = t.get_by_role("region", name="Changes to frozen football games")
    rows = table.locator("tbody tr")
    select.press("ArrowDown")
    assert select.input_value() == "grades"
    assert t.inner_text("#panelCount") == "3 of 5 changed games shown"
    assert rows.locator("td:first-of-type").all_inner_texts() == [
        "Grade withdrawn",
        "New grade",
        "Winner reversed",
    ]
    for label, event in [
        ("New grade", 1),
        ("Grade withdrawn", 0),
        ("Winner reversed", 2),
    ]:
        select.select_option(label=f"{label} · 1")
        assert rows.count() == 1 and f"Event {event}" in rows.inner_text()
        assert t.inner_text("#panelStatus") == summary
    earlier, current = rows.locator("td").all_inner_texts()[-2:]
    assert "Away win" in earlier and "Home win" in current
    query.fill("  HoMe Win  ")
    assert rows.count() == 1
    query.fill("event 1")
    assert t.inner_text("#panelCount") == "0 of 5 changed games shown"
    assert "No changed games" in t.inner_text("#panelRows")
    assert t.inner_text("#panelStatus") == summary
    query.fill("  EVENT   2 ")
    assert rows.count() == 1
    t.get_by_role("button", name="Clear comparison filters").press("Enter")
    expect(query).to_be_focused()
    assert query.input_value() == select.input_value() == ""
    assert rows.count() == 5
    for text, expected in [("v3", 1), ("<img", 1), ("archive score missing", 4)]:
        query.fill(text)
        assert rows.count() == expected
        assert not t.locator("#panelRows img").count()
    assert t.evaluate("window.baseline===JSON.stringify(d)")
    upload(new, "0 of 6 games changed")
    assert not t.locator("#panelRows table, #panelFilter, #panelQuery").count()
    # Every withdrawal keeps the prior winner. The current listing and
    # archive evidence determine the group, even when several files changed.
    prior = frozen_snapshot([[21, 10]] * 10)
    prior["forward"]["audit"].reverse()
    prior["forward"]["audit"][0]["reason"] = "Score conflict"
    later = frozen_snapshot([
        "unverified", [0, 7], None, [7, 7], "unverified",
        "unverified", "unverified", "unverified", [0, 7], "unverified",
    ])
    audit = later["forward"]["audit"]
    later["weeklyV1"].pop()
    later["audit"]["weeklyCount"] -= 1
    later["evaluation"]["finals"] -= 1
    audit[9].update(weeklyAt=None, reason="No weekly listing")
    later["weeklyV1"][1][4] = "2026-01-01T18:00:00.000001+00:00"
    audit[1].update(status="Schedule changed", reason="Team order or kickoff differs")
    later["forward"]["graded"] -= 1
    later["forward"]["counts"]["Schedule changed"] = 1
    audit[2].update(overdue=True, archive="No score", reason="Post-kickoff file missing score")
    audit[0].update(archive="No score")
    audit[4].update(archive="Score recorded", reason="Score conflict")
    audit[5].update(archive="Ambiguous event identity", reason="Ambiguous event identity")
    audit[6].update(reason="Score conflict")  # Legacy, no supporting archive label.
    audit[7].update(archive="Score recorded", reason="No verified final")
    install_current(later)
    t.evaluate("window.beforeWithdrawals=JSON.stringify([d,notes])")
    upload(prior, "10 of 10 games changed")
    summary = t.inner_text("#panelStatus")
    assert "New grades 0 · Withdrawn 9 · Reversed winners 1" in summary
    select.select_option("Grade withdrawn")
    assert rows.count() == 9
    assert select.locator('optgroup[label="Reasons for withdrawal"] option').count() == 7
    for reason, ids in [
        ("Weekly listing missing", [9]),
        ("Schedule revised", [1]),
        ("Weekly final missing", [2]),
        ("Verified tie", [3]),
        ("Archive unconfirmed", [0, 5]),
        ("Scores disagree", [4]),
        ("Final unverified", [6, 7]),
    ]:
        select.select_option(label=f"{reason} · {len(ids)}")
        assert rows.count() == len(ids)
        for row, event in zip(rows.all(), ids):
            assert f"Event {event}" in row.inner_text()
            assert "Away win" in row.locator("td").nth(-2).inner_text()
            assert reason in row.locator("td").last.inner_text()
        assert t.inner_text("#panelStatus") == summary
    query.fill("Event 4")
    assert not rows.count()
    query.fill("Event 6")
    assert rows.count() == 1
    t.locator("#clearPanel").press("Enter")
    expect(query).to_be_focused()
    assert select.input_value() == "" and rows.count() == 10
    query.fill("sCoReS dIsAgReE")
    assert rows.count() == 1 and "Event 4" in rows.inner_text()
    assert t.evaluate("window.beforeWithdrawals===JSON.stringify([d,notes])")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    t.evaluate("d=JSON.parse(window.baseline)")

    # Earlier validated schedules, not free-text reasons, distinguish new
    # grades. A missing listing can also be pending in the earlier review.
    prior = frozen_snapshot([
        [0, 9], None, None, [7, 7], "unverified", None, [0, 7], [0, 7], None,
    ])
    later = frozen_snapshot([[21, 10]] * 7 + [[3, 3], [10, 21]])
    before = prior["forward"]["audit"]
    for row in later["forward"]["audit"]:
        row["weeklyAt"] = CURRENT
    prior["weeklyV1"][0][4] = "2026-01-01T18:00:00.000001+00:00"
    before[0].update(status="Schedule changed", reason="Team order or kickoff differs")
    for i in (1, 8):
        for sample in (prior, later):
            sample["weeklyV1"][i][4] = sample["forward"]["audit"][i]["time"] = EARLIER
        before[i].update(status="Pending", reason="Awaiting kickoff")
    for i in (8, 2):
        prior["weeklyV1"].pop(i)
        before[i].update(weeklyAt=None, reason="No weekly listing")
    prior["audit"]["weeklyCount"] -= 2
    before[4].update(reason="No weekly listing")  # Actual weekly final takes priority.
    before[5].update(overdue=True, reason="No verified final")
    prior["forward"].update(
        graded=2, counts={"Schedule changed": 1, "Pending": 2, "Tie": 1, "Unverified": 3}
    )
    before.reverse()
    install_current(later)
    t.evaluate("window.beforeAdditions=JSON.stringify([d,notes])")
    upload(prior, "9 of 9 games changed")
    summary = t.inner_text("#panelStatus")
    assert "New grades 7 · Withdrawn 1 · Reversed winners 1" in summary
    delayed = t.locator("#priorDelays")
    delayed.locator(":scope > summary").press("Enter")
    assert "Previously overdue · 1 game · 1 new grade" in delayed.inner_text()
    delayed.locator("#priorDelayResult").select_option("New grade")
    delayed.locator("#priorDelayArchive").select_option("Status unavailable")
    delayed_query = delayed.locator("#priorDelayQuery")
    delayed_query.fill("Event 5")
    assert "Event 5" in delayed.locator("li:visible").inner_text()
    delayed_query.fill("Event 1")
    assert "outside the earlier overdue group" in delayed.inner_text()
    delayed.locator("#clearPriorDelay").press("Enter")
    expect(delayed_query).to_be_focused()
    assert delayed.locator("li:visible").count() == 1
    assert t.inner_text("#panelStatus") == summary
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    delayed.locator(":scope > summary").press("Enter")
    select.select_option("New grade")
    assert rows.count() == 7
    assert select.locator('optgroup[label="Earlier evidence for new grades"] option').count() == 6
    for label, ids in [
        ("Earlier schedule differed", [0]),
        ("Previously pending", [1]),
        ("No earlier listing", [2, 8]),
        ("Earlier tie", [3]),
        ("Earlier final unverified", [4]),
        ("Earlier final missing", [5]),
    ]:
        select.select_option(label=f"{label} · {len(ids)}")
        assert rows.count() == len(ids)
        for row, event in zip(rows.all(), ids):
            assert f"Event {event}" in row.inner_text()
            assert label in row.locator("td").nth(-2).inner_text()
            winner = "Home win" if event == 8 else "Away win"
            assert winner in row.locator("td").last.inner_text()
        assert t.inner_text("#panelStatus") == summary
    select.select_option("No earlier listing")
    query.fill("Event 8")
    assert rows.count() == 1 and "Pending" in rows.inner_text()
    query.fill("Event 1")
    assert not rows.count()
    t.locator("#clearPanel").press("Enter")
    expect(query).to_be_focused()
    query.fill("EARLIER TIE")
    assert rows.count() == 1 and "Event 3" in rows.inner_text()
    select.select_option("Verified tie")
    query.fill("")
    assert rows.count() == 1 and "Event 7" in rows.inner_text()
    assert t.evaluate("window.beforeAdditions===JSON.stringify([d,notes])")
    assert t.evaluate("document.documentElement.scrollWidth<=innerWidth")
    t.evaluate("d=JSON.parse(window.baseline)")

    # Exact IDs distinguish simultaneous games with overlapping identifiers.
    prior = frozen_snapshot([[0, 7]] * 11)
    later = frozen_snapshot([[7, 0]] * 11)
    install_current(later)
    upload(prior, "11 of 11 games changed")
    assert not select.locator("optgroup").count()
    assert not files.count()
    select.select_option("Winner reversed")
    query.fill("1")
    assert rows.count() == 2
    query.fill("Event 1")
    assert rows.count() == 1 and "V1 vs H" in rows.inner_text()
    query.fill(" eVeNt   10 ")
    assert rows.count() == 1 and "V10 vs H" in rows.inner_text()
    query.fill("Event V10")
    assert not rows.count()
    t.evaluate("d=JSON.parse(window.baseline)")
    prior = json.loads(json.dumps(new))
    del prior["forward"]["audit"][-1]["archive"]
    upload(prior, "0 of 6 games changed")
    prior["forward"]["audit"][-1]["archive"] = "No score"
    upload(prior, "1 of 6 games changed")
    assert "Archive status changed" in t.inner_text("#panelRows")
    assert "New grades 0 · Withdrawn 0 · Reversed winners 0" in t.inner_text(
        "#panelStatus"
    )
    prior["forward"]["audit"][-1]["archive"] = "<img src=x onerror=alert(1)>"
    upload(prior, "Cannot compare")
    assert not t.locator("#panelRows img, #panelFilter, #panelQuery, #panelCount").count()
    for patch in [
        {"snapshotDigest": "b" * 64},
        {"cutoff": START},
        {"graded": 0},
        {"counts": {}},
        {"audit": old["forward"]["audit"][:-1]},
    ]:
        upload({**old, "forward": {**old["forward"], **patch}}, "Cannot compare")
    for field, value in [
        ("id", "1"),
        ("away", "X"),
        ("time", CURRENT),
        ("status", "Graded"),
        ("weeklyAt", CURRENT),
        ("overdue", True),
        ("archive", {}),
    ]:
        corrupted = json.loads(json.dumps(old))
        corrupted["forward"]["audit"][0][field] = value
        upload(corrupted, "Cannot compare")
    # Legacy rows omit outcomes. New rows must agree with verified scores.
    outcomes = json.loads(json.dumps(old))
    for row in outcomes["forward"]["audit"]:
        score = outcomes["weeklyV1"][int(row["id"])][-1]
        row["outcome"] = (
            None
            if score == "unverified"
            else "Tie" if score[0] == score[1] else "Away win"
        )
    upload(outcomes, "5 of 6 games changed")
    for index in (0, 1, 2):
        bad = json.loads(json.dumps(outcomes))
        bad["forward"]["audit"][index]["outcome"] = "Home win"
        upload(bad, "Cannot compare")
        assert not t.locator("#panelRows table").count()

    # The frozen row and the weekly inventory must agree down to the microsecond.
    indexed = json.loads(json.dumps(new))
    indexed["audit"]["inventory"] = inventory(indexed["weeklyV1"])
    upload(indexed, "0 of 6 games changed")
    earlier_tick = "2026-01-02T17:59:59.999999+00:00"
    for i in [0, 1]:
        bad = json.loads(json.dumps(indexed))
        bad["forward"]["audit"][i]["weeklyAt"] = earlier_tick
        upload(bad, "Cannot compare")
    for r in bad["forward"]["audit"]:
        r["weeklyAt"] = earlier_tick
    upload(bad, "Cannot compare")
    bad["audit"]["inventory"]["weeks"][0]["updated"] = earlier_tick
    upload(bad, "0 of 6 games changed")
    # Three unconfirmed finals share one weekly file. Count games, not weeks.
    assert files.locator("li").count() == 3
    assert "Newer (3)" in files.locator("#frozenDirection").text_content()
    assert not timing.count()
    assert "3 of 3" in files.locator("#frozenMissingCount").text_content()
    bad["forward"]["audit"][1]["archive"] = "No score"
    upload(bad, "Cannot compare")
    assert not t.locator("#panelRows table").count()

    # An older review can lack the inventory, but two rows for the same
    # weekly file cannot have different timestamps.
    legacy = json.loads(json.dumps(new))
    legacy["forward"]["audit"][0]["weeklyAt"] = earlier_tick
    upload(legacy, "Cannot compare")

    evidence = json.loads(json.dumps(indexed))
    evidence["notebookChecks"] = {
        key: dict(time=START, updated=EARLIER, overdue=False, archive="Score recorded")
        for key, _, _, _, _, result in evidence["weeklyV1"]
        if result == "unverified"
    }
    upload(evidence, "0 of 6 games changed")
    identified = json.loads(json.dumps(evidence))
    checks = identified["notebookChecks"]
    identified["audit"]["gaps"] = [
        dict(row, id=key)
        for key, row in zip(checks, gap_rows(identified["weeklyV1"], checks))
    ]
    upload(identified, "0 of 6 games changed")
    # An earlier grade can be withdrawn. Only the current review supplies
    # the action and evidence, even when the imported reason contains markup.
    t.evaluate(
        """snapshot=>{
      window.savedLeague=d;
      for(const gap of snapshot.audit.gaps) {
        gap.reason="Archive score missing";
        gap.archive=snapshot.notebookChecks[gap.id].archive="No score";
        snapshot.forward.audit.find(row=>row.id===gap.id).archive="No score";
      }
      d={...d,...snapshot,audit:{...d.audit,...snapshot.audit}};
    }""",
        identified,
    )
    upload(old, "5 of 6 games changed")
    files.locator(":scope > summary").press("Enter")
    direction.select_option("Same")
    entries.locator("summary").press("Enter")
    button = entries.get_by_role("button", name="Review gap for week 1, event 5")
    button.press("Enter")
    assert "Archive score missing" in t.inner_text("#weeklyGap")
    assert "Event 5" in t.inner_text("#weeklyGap")
    assert not t.locator("#weeklyGap img").count()
    t.keyboard.press("Escape")
    t.wait_for_selector("#weeklyGap", state="detached")
    expect(button).to_be_focused()
    assert direction.input_value() == "Same"
    files.locator(":scope > summary").press("Enter")
    select.select_option("Archive unconfirmed")
    query.fill("event 0")
    row = t.locator("#panelRows tr").filter(has_text="Grade withdrawn")
    assert "Event 0" in row.inner_text()
    row.get_by_role("button", name="Review gap for week 1, event 0").click()
    assert "Archive score missing" in t.inner_text("#weeklyGap")
    assert not t.locator("#weeklyGap img").count()
    t.keyboard.press("Escape")
    t.wait_for_selector("#weeklyGap", state="detached")
    expect(row.get_by_role("button")).to_be_focused()
    assert select.input_value() == "Archive unconfirmed"
    assert query.input_value() == "event 0"
    t.evaluate("()=>{d=window.savedLeague}")
    identified["audit"]["gaps"][0]["id"] = "5"
    upload(identified, "Cannot compare")
    evidence["notebookChecks"]["5"]["archive"] = "No score"
    upload(evidence, "Cannot compare")
    # For a reschedule the archive may match only the original kickoff.
    moved = "2026-01-01T19:00:00+00:00"
    evidence["notebookChecks"]["5"]["time"] = moved
    evidence["weeklyV1"][-1][4] = moved
    evidence["forward"]["audit"][-1].update(
        status="Schedule changed", reason="Team order or kickoff differs"
    )
    evidence["forward"]["counts"] = {"Schedule changed": 1, "Unverified": 2}
    upload(evidence, "1 of 6 games changed")

    # A second move can leave the exclusion, reason and archive label unchanged.
    revised = json.loads(json.dumps(evidence))
    revised["weeklyV1"][-1][2:5] = ["H", "V5", "2026-01-01T19:00:00.000001+00:00"]
    revised["notebookChecks"]["5"]["time"] = revised["weeklyV1"][-1][4]
    t.evaluate(
        """current=>{
      d={...d,...current,audit:{...d.audit,...current.audit}};
    }""",
        revised,
    )
    upload(evidence, "1 of 6 games changed")
    assert "Weekly schedule revised" in t.inner_text("#panelRows")
    earlier, current = t.locator("#panelRows tbody td").all_inner_texts()[-2:]
    assert "V5 vs H" in earlier and "H vs V5" in current
    assert "19:00:00.000001" in current
    assert "New grades 0" in t.inner_text("#panelStatus")
    t.locator("#panelRows [data-schedule-event]").press("Enter")
    assert "H vs V5" in t.inner_text("#scheduleReview")
    t.keyboard.press("Escape")
    t.wait_for_selector("#scheduleReview", state="detached")
    # Keep withdrawals ahead of schedule edits when both happen together.
    graded = frozen_snapshot(
        ["unverified", [0, 7], [0, 3], "unverified", [10, 3], [42, 13]]
    )
    upload(graded, "1 of 6 games changed")
    assert "New grades 0 · Withdrawn 1 · Reversed winners 0" in t.inner_text(
        "#panelStatus"
    )
    assert "Grade withdrawn" in t.inner_text("#panelRows")
    assert "H vs V5" in t.inner_text("#panelRows")
    upload(revised, "0 of 6 games changed")
    assert files.locator("li").count() == 2
    assert "Event 5" not in files.text_content()
    moved_again = json.loads(json.dumps(revised))
    moved_again["weeklyV1"][-1][2] = "<img src=x onerror=alert(1)>"
    moved_again["weeklyV1"][-1][-1] = [42, 13]
    moved_again["audit"]["verified"] += 1
    moved_again["audit"]["inventory"] = inventory(moved_again["weeklyV1"])
    upload(moved_again, "1 of 6 games changed")
    assert (
        "<img" in t.inner_text("#panelRows") and not t.locator("#panelRows img").count()
    )
    assert "42" not in t.inner_text("#panelRows")
    query.fill("<img")
    assert rows.count() == 1
    query.fill("42")
    assert not rows.count()
    query.fill("Away win")
    assert not rows.count()
    moved_again["forward"]["audit"][-1]["outcome"] = "Away win"
    upload(moved_again, "Cannot compare")
    assert not t.locator("#panelRows table").count()
    t.evaluate("d=JSON.parse(window.baseline)")

    # A previously missing listing can reappear without earning a grade.
    missing = json.loads(json.dumps(new))
    missing["weeklyV1"].pop()
    missing["audit"]["weeklyCount"] -= 1
    missing["evaluation"]["finals"] -= 1
    missing["forward"]["audit"][-1].update(weeklyAt=None, reason="No weekly listing")
    upload(missing, "1 of 6 games changed")
    assert not warnings.count()
    assert files.locator("li").count() == 2
    assert "Event 5" not in files.text_content()
    assert "Weekly listings added 1 · Removed 0" in t.inner_text("#panelStatus")
    assert "New grades 0" in t.inner_text("#panelStatus")
    assert "Weekly listing added" in t.inner_text("#panelRows")
    assert "No weekly listing" in t.inner_text("#panelRows")
    assert "Jan 2" in t.inner_text("#panelRows")
    assert t.evaluate("window.baseline === JSON.stringify(d)")

    # Reverse the transition. Losing a weekly listing is distinct from
    # withdrawing a grade that was never awarded.
    install_current(missing)
    upload(new, "Weekly listings added 0 · Removed 1")
    assert files.locator("li").count() == 2
    assert "Event 5" not in files.text_content()
    assert "Weekly listing removed" in t.inner_text("#panelRows")
    assert "Withdrawn 0" in t.inner_text("#panelStatus")
    t.evaluate("d=JSON.parse(window.baseline)")


with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path=os.getenv("CHROME"), args=["--disable-gpu"]
    )
    for width in [360, 768, 1280]:
        t = browser.new_page(viewport=dict(width=width, height=840))
        errors = []
        t.on("pageerror", lambda e: errors.append(str(e)))
        t.on(
            "request",
            lambda r: errors.append(r.url) if r.url.startswith("http") else None,
        )
        t.goto(Path(sys.argv[1]).resolve().as_uri())
        for sport in ["nfl", "cfb"]:
            t.click(f"[data-league={sport}]")
            t.click("nav [data-page=Health]")
            t.click("#weeklyChanges summary")
            # Keep the real comparison controls, but detach the previous
            # inventory before swapping in smaller synthetic schedules.
            t.evaluate('document.querySelector("#view").replaceChildren(document.querySelector("#weeklyChanges"))')
            if sport == "cfb":
                compare_opponents(t)
                compare_team_keys(t)
                compare_persistent_keys(t)
                compare_key_results(t)
                compare_archive_weeks(t)
            compare_week_coverage(t, sport)
            compare_archive_transitions(t, sport)
            compare_later_freshness(t, sport)
            compare_shared_freshness(t, sport)
            compare_frozen_freshness(t, sport)
            compare_sources(t, sport)
            compare_missing_timing(t, sport)
            compare_persistent_delays(t, sport)
            compare_delay_archives(t, sport)
            compare_verified_delays(t, sport)
            compare_late_finals(t, sport)
            compare_withdrawals(t, sport)
            compare_crossed_files(t, sport)
            compare_elapsed_forecasts(t, sport)
            if sport == "cfb":
                compare_elapsed_forecasts(t, sport, cards=True)
            compare_frozen_listings(t, sport)
        old = [
            fixture(1, [0, 0]),
            fixture(2, [7, 3]),
            fixture(3, [1, 2]),
            fixture(4, "unverified"),
            fixture(5, start=None),
            fixture(6, away="<img src=x onerror=alert(1)>"),
            fixture(10),
            fixture(7),
            fixture(8),
        ]
        new = [
            fixture(1, [0, 7]),
            fixture(2, "unverified"),
            fixture(3),
            fixture(4, [7, 0]),
            fixture(5, week=2),
            fixture(6),
            fixture(8),
            fixture(9),
            fixture(10, "unverified"),
        ]
        t.evaluate(
            """([current, built]) => {
          d = {...current, games: [], generated: built, audit: {...current.audit, starts: [], expected: 0}};
          data.built = built;
          window.baseline = JSON.stringify(d);
        }""",
            [snapshot(new), CURRENT],
        )
        # Exercise the periodic age refresh even on runs shorter than 30 seconds.
        t.evaluate("updateTimes()")
        compare(t, old, "9 changed events")
        rows = t.locator("#changeRows tbody tr")
        assert rows.count() == 9
        assert (
            "Previously verified results now missing or unverified · 2"
            in t.inner_text("#changeStatus")
        )
        for label in [
            "Verified score changed",
            "Verification lost",
            "Verified score withdrawn",
            "Verified after unverified final",
            "Kickoff time added",
            "Team order or identity changed",
            "Week changed",
            "Unverified score added",
            "Listing missing",
            "New listing",
        ]:
            assert label in t.inner_text("#changeRows")
        assert not t.locator("#changeRows img, #delayRows img").count()
        assert t.evaluate(
            "!window.executed && document.documentElement.scrollWidth <= innerWidth"
        )
        compare(t, new, "0 changed events")
        assert not rows.count()
        for invalid in [
            [],
            old + old,
            [fixture(1, [True, 0])],
            [fixture(1, [0, 7], away="TBD")],
            [fixture(1, "unverified", home="TBD")],
            [fixture(1, [0, 7], start=CURRENT)],
            [fixture(1, start="invalid")],
        ]:
            compare(t, invalid, "Cannot compare")
        compare(t, old, "Cannot compare", built=CURRENT)
        compare(t, old, "Cannot compare", season=2025)
        compare(t, old, "Cannot compare", truncate=True)
        assert t.evaluate("window.baseline === JSON.stringify(d)")
        compare_later_board(t)
        compare_board(t)
        compare_window_entries(t)
        compare_elapsed(t)
        compare_board_only(t)
        compare_elapsed_board_only(t)
        compare_upcoming_cards(t)
        compare_weeks(t)
        compare_file_warnings(t)
        compare_kickoffs(t)
        compare_delays(t)
        compare_archive(t)
        compare_archive_conflicts(t)
        compare_result_changes(t)
        compare_verification_reasons(t)
        compare_panel(t)
        assert not errors, errors
        t.close()
        print(width, "passed")
    browser.close()
