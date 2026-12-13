"""Test calculator, local notebook transport, scoring and preview response headers."""

import os
import sys
import tempfile
import threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import sync_playwright, expect

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pages_build import assets

files = assets()


class Preview(BaseHTTPRequestHandler):
    def do_GET(self):
        found = self.path == "/"
        self.send_response(200 if found else 404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        for line in files["_headers"].splitlines()[1:]:
            key, value = line.strip().split(": ", 1)
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(files["index.html" if found else "404.html"].encode())

    def log_message(self, *args):
        pass


with ThreadingHTTPServer(("127.0.0.1", 0), Preview) as server, sync_playwright() as p:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    browser = p.chromium.launch(
        executable_path=os.getenv("CHROME"), args=["--disable-gpu"]
    )
    errors = []
    url = f"http://127.0.0.1:{server.server_port}/"
    report = Path(sys.argv[1]).resolve().as_uri()
    for width in [360, 768, 1280]:
        page = browser.new_page(viewport={"width": width, "height": 820})
        page.set_default_timeout(4000)
        page.on("pageerror", lambda e: errors.append(str(e)))
        assert page.goto(url + "season.html").status == 404
        for dest in [url, report]:
            page.goto(dest)
            page.click("[data-page=Odds]")
            assert "103.48%" in page.inner_text("#probResults")
            page.fill("#sideA", "-110")
            page.fill("#sideB", "-110")
            assert "4.76%" in page.inner_text("#probResults")
            assert "50.00%" in page.inner_text("#probResults")
            page.select_option("#format", "decimal")
            assert "4.76%" in page.inner_text("#probResults")
            page.fill("#sideA", "1")
            assert "above 1" in page.inner_text("#probResults")
            page.fill("#sideA", "2")
            page.fill("#sideB", "2")
            assert "100.00%" in page.inner_text("#probResults")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        page.click("[data-page=Board]")
        # The first kickoff may only have a weekly listing, without an editor.
        page.locator("[data-game]").first.click()
        page.click("#entry summary")
        page.fill("#chance", "0")
        page.fill("#note", "Private <img src=x onerror=alert(1)>")
        page.click("#write")
        page.click("[data-page=Saved]")
        page.get_by_text("Move notes to another snapshot", exact=True).click()
        with page.expect_download() as event:
            page.click("#exportBook")
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "backup.json"
            event.value.save_as(dest)
            page.evaluate("localStorage.clear()")
            page.reload()
            page.click("[data-page=Saved]")
            page.get_by_text("Move notes to another snapshot", exact=True).click()
            page.set_input_files("#importBook", str(dest))
            expect(page.locator("#bookStatus")).to_contain_text("Added 1")
            assert page.input_value("#chance") == "0"
            assert (
                "Private" in page.input_value("#note")
                and page.locator("img").count() == 0
            )
            page.get_by_text("Move notes to another snapshot", exact=True).click()
            page.set_input_files("#importBook", str(dest))
            expect(page.locator("#bookStatus")).to_contain_text("Kept 1")
            dest.write_text('{"format":"pes-notes-1","entries":[["__proto__",{}]]}')
            page.get_by_text("Move notes to another snapshot", exact=True).click()
            page.set_input_files("#importBook", str(dest))
            expect(page.locator("#bookStatus")).to_contain_text("Could not")
            assert page.evaluate("Object.keys(notes).length===1")
        assert page.evaluate("""()=>{
            const r={away:'A',home:'B',chance:'75',start:'2026-12-13T17:00Z',forecastAt:'2026-12-13T16:00Z'};
            const f=[r.start,'A','B',10,20];
            return grade(r,f).score===.0625 && grade({...r,chance:'0'},f).score===1 &&
              grade({...r,forecastAt:r.start},f).score===undefined &&
              grade({...r,away:'C'},f).score===undefined &&
              grade(r,[r.start,'A','B',14,14]).score===undefined &&
              grade(r,null).score===undefined
        }""")
        print(width, "passed")
        page.close()
    assert not errors, errors
    browser.close()
    server.shutdown()
