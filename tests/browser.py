"""Optional integration checks. Install Playwright and Chromium first."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

url = (Path(__file__).resolve().parents[1] / 'index.html').as_uri()
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.getenv('CHROME'),args=['--disable-gpu'])
    for width in [360,768,1280]:
        t = browser.new_page(viewport={'width':width,'height':850})
        errors = []
        t.on('pageerror',lambda e: errors.append(str(e)))
        t.on('request',lambda r: errors.append(r.url) if r.url.startswith('http') else None)
        t.goto(url)
        def fits():
            assert t.evaluate("document.documentElement.scrollWidth<=innerWidth"), width
        fits()
        assert t.locator('[data-game]').count()==13
        assert t.evaluate("stats('PHI','2025-02-09').scored")==35
        assert t.evaluate("stats('KC','2025-02-09').allowed")==21.5
        assert t.evaluate("stats('KC','2025-02-09').margin")==6
        assert not t.locator('h3').is_visible()
        t.get_by_text('Reveal final score').click()
        assert 'Philadelphia 40' in t.inner_text('h3')
        t.select_option('#day','2025-01-11')
        assert t.locator('[data-game]').count()==2
        assert t.locator('.notice').is_visible()
        t.fill('#query','Houston')
        assert t.locator('[data-game]').count()==1
        t.fill('#query','unknown')
        assert not t.locator('[data-game]').count()
        t.click('[data-league=CFB]')
        assert t.locator('[data-game]').count()==11
        t.click('[data-game=CFB10]')
        t.get_by_text('Research notes',exact=True).first.click()
        t.fill('#note','<img src=x onerror=alert(1)>')
        t.click('#write')
        t.reload()
        t.click('[data-league=CFB]')
        t.click('nav [data-page=Saved]')
        assert t.input_value('#note').startswith('<img') and not t.locator('img').count()
        fits()
        t.click('[data-page=Teams]')
        t.click('[data-sort=allowed]')
        assert t.locator('tbody tr').count()==12
        fits()
        t.click('nav [data-page=Health]')
        assert '11 of 11' in t.inner_text('article')
        fits()
        t.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw Error()}})")
        t.reload()
        t.click('#save')
        assert 'Session only' in t.inner_text('#feedback')
        assert not errors, errors
        print(width, 'passed')
        t.close()
    browser.close()
