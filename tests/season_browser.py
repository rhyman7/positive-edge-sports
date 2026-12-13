"""Exercise a private build. Pass its path on the command line."""

from pathlib import Path
from playwright.sync_api import sync_playwright
import os
import sys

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
                    t.click("#forwardAudit summary")
                    count = t.evaluate("d.forward.size")
                    assert t.locator("#auditRows tbody tr").count() == count
                    t.fill("#auditQuery", "impossible search term")
                    assert t.locator("#auditRows tbody tr").count() == 0
                    t.fill("#auditQuery", "")
                    t.select_option("#auditFilter", index=1)
                    assert t.locator("#auditRows tbody tr").count() > 0
                fits()
            t.click("nav [data-page=Health]")
            if lg in ["nfl", "cfb"]:
                assert "Seven-day coverage" in t.inner_text("#view")
                assert "six hours" in t.inner_text("#view")
                total = t.evaluate(
                    "d.evaluation.finals - d.audit.verified + d.audit.overdue"
                )
                assert t.locator("#resultGaps").count() == int(total > 0)
                if total:
                    t.click("#resultGaps summary")
                    t.wait_for_selector("#gapRows tbody tr")
                    rows = t.locator("#gapRows tbody tr")
                    assert rows.count() == total
                    t.select_option("#gapReason", index=1)
                    expected = t.evaluate(
                        "d.audit.gaps.filter(r => r.reason === d.audit.gaps[0].reason).length"
                    )
                    assert rows.count() == expected
                    t.fill("#gapTeam", "impossible team code")
                    assert rows.count() == 0
                    assert t.inner_text("#gapCount") == f"0 of {total} games"
                    t.fill("#gapTeam", "")
                    assert rows.count() == expected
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
