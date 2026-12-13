"""Offline comparison with synthetic events in a disposable browser tab."""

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


def fixture(key, result=None, away="V", start=START, week=1):
    return [str(key), week, away, "H", start, result]


def compare(t, rows, expected, built=EARLIER, season=2026, truncate=False):
    old = {**snapshot(rows), "season": season}
    if truncate:
        old["weeklyV1"] = rows[:-1]
    payload = json.dumps(dict(built=built, leagues=dict(cfb=old)))
    html = f"<script>const data={payload};\nwindow.executed=true;</script>"
    t.set_input_files(
        "#priorReview",
        dict(name="earlier.html", mimeType="text/html", buffer=html.encode()),
    )
    expect(t.locator("#priorReview")).to_have_value("")
    expect(t.locator("#changeStatus")).to_contain_text(expected)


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
        t.click("[data-league=cfb]")
        t.click("nav [data-page=Health]")
        t.click("#weeklyChanges summary")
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
        compare(t, old, "9 changed events")
        rows = t.locator("#changeRows tbody tr")
        assert rows.count() == 9
        for label in [
            "Verified score changed",
            "Verification lost",
            "Score withdrawn",
            "Newly verified",
            "Kickoff changed",
            "Team order or identity changed",
            "Week changed",
            "Unverified score added",
            "Listing missing",
            "New listing",
        ]:
            assert label in t.inner_text("#changeRows")
        assert not t.locator("#changeRows img").count()
        assert t.evaluate(
            "!window.executed && document.documentElement.scrollWidth <= innerWidth"
        )
        compare(t, new, "0 changed events")
        assert not rows.count()
        for invalid in [
            [],
            old + old,
            [fixture(1, [True, 0])],
            [fixture(1, [0, 7], start=CURRENT)],
            [fixture(1, start="invalid")],
        ]:
            compare(t, invalid, "Cannot compare")
        compare(t, old, "Cannot compare", built=CURRENT)
        compare(t, old, "Cannot compare", season=2025)
        compare(t, old, "Cannot compare", truncate=True)
        assert t.evaluate("window.baseline === JSON.stringify(d)")
        assert not errors, errors
        t.close()
        print(width, "passed")
    browser.close()
