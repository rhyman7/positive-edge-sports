"""Exercise football context expiry in a synthetic standalone review."""

from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
import sys
import tempfile

from playwright.sync_api import sync_playwright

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
    page.wait_for_function(
        "document.querySelector('#windStatus').textContent.includes('over six hours')"
    )
    assert "either team" in page.inner_text("#injuryStatus")
    assert not page.locator("#injuryCounts table").count()
    page.close()
    assert not errors, errors


def weekly_only(browser, url, width):
    errors = []
    page = open_review(browser, url, width, errors)
    page.evaluate("""() => {
      d.history = {
        Visitors: [["2026-09-01", "Hosts", 7, 3]],
        Hosts: [["2026-09-01", "Visitors", 3, 7]]
      };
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
    for team in ["Visitors", "Hosts"]:
        assert page.get_by_role("region", name=team + " game history").count() == 1
    page.click("nav [data-page=Saved]")
    assert not page.locator("[data-weekly-game]").count()
    assert page.evaluate("Object.keys(notes).length === 0")
    page.click("nav [data-page=Board]")
    page.click("[data-game=FIRST]")
    assert page.locator("#chance").count() == 1
    page.evaluate("() => { d.games = []; configure(); }")
    assert page.locator("#weeklyLab").count() == 1
    page.close()
    assert not errors, errors


with tempfile.TemporaryDirectory() as folder, sync_playwright() as p:
    path = Path(folder) / "synthetic.html"
    path.write_text(review(), encoding="utf8")
    browser = p.chromium.launch(
        executable_path=os.getenv("CHROME"), args=["--disable-gpu"]
    )
    for width in [360, 768, 1280]:
        exercise(browser, path.as_uri(), width)
        weekly_only(browser, path.as_uri(), width)
        print(width, "passed")
    browser.close()
