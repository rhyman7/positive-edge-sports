"""Round-trip large synthetic private notebooks through real file controls."""

import json
import os
from pathlib import Path
import tempfile

from playwright.sync_api import expect, sync_playwright

from context_browser import open_review, review


def byte_boundary(page):
    # Build an exact UTF-8 boundary without large data transfers to Playwright.
    assert page.evaluate("""async () => {
      const max = 10 * 1024 * 1024;
      const entries = Array.from({length:2500}, (_,i)=> [
        'cfb/2026/'+i, {note:'',chance:'',edited:'2026-10-01T09:00:00Z'}
      ]);
      const raw = () => JSON.stringify({format:'pes-notes-1',entries});
      let remaining = max - new Blob([raw()]).size;
      for (const [,r] of entries) {
        const bytes = Math.min(4400,remaining);
        r.note = '界'.repeat(Math.floor(bytes/3)) + 'x'.repeat(bytes%3);
        remaining -= bytes;
      }
      const exact = backupFiles(entries);
      if (remaining || exact.length!==1 || exact[0].blob.size!==max ||
          await exact[0].blob.text()!==raw()) return false;
      entries.at(-1)[1].note += 'x';
      try {
        await readBackup([new Blob([raw()])]);
        return false;
      } catch {}
      const files = backupFiles(entries).map(f=>f.blob);
      if (files.length!==2 || files.some(f=>f.size>max)) return false;
      const restored = await readBackup(files);
      return restored.size===entries.length &&
        entries.every(([key,r])=>restored.get(key).note===r.note);
    }""")


def exercise(browser, path, width):
    errors = []
    page = open_review(browser, path.as_uri(), width, errors)
    page.set_default_timeout(8000)
    page.evaluate("""() => {
      d.outcomes = {};
      window.original = {};
      for(let i=0; i<5001; i++)
        original['cfb/2026/'+i] = {note:'Example '+i, chance:'0',
          edited:'2026-10-01T09:00:00Z'};
      notes = {...original, 'query-nfl':{first:'Visitors'}};
    }""")
    page.click("nav [data-page=Saved]")
    move = page.get_by_text("Move notes to another snapshot", exact=True)
    move.click()
    page.click("#exportBook")
    parts = page.locator("#bookParts button")
    assert parts.count() == 2
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    files = []
    for index in range(2):
        with page.expect_download() as event:
            parts.nth(index).press("Enter")
        file = path.parent / event.value.suggested_filename
        event.value.save_as(file)
        files.append(file)
    assert files[0] != files[1]
    assert [len(json.loads(f.read_bytes())["entries"]) for f in files] == [5000, 1]
    page.evaluate("notes = {}")

    def restore(paths, message):
        page.set_input_files("#importBook", [str(p) for p in paths])
        expect(page.locator("#bookStatus")).to_contain_text(message)

    restore(files[:1], "Could not")
    assert page.evaluate("Object.keys(notes).length === 0")
    second = json.loads(files[1].read_bytes())
    for patch in [{"part": 1}, {"id": "a" * 32}, {"count": 5002}]:
        bad = {**second, "bundle": {**second["bundle"], **patch}}
        files[1].write_text(json.dumps(bad))
        restore(files, "Could not")
        assert page.evaluate("Object.keys(notes).length === 0")
    files[1].write_text(
        json.dumps(
            {**second, "entries": [json.loads(files[0].read_bytes())["entries"][0]]}
        )
    )
    restore(files, "Could not")
    assert page.evaluate("Object.keys(notes).length === 0")
    files[1].write_text(json.dumps(second))
    restore(files[::-1], "Added 5001")
    assert page.evaluate("""Object.keys(notes).length===5001 &&
      Object.entries(original).every(([key,r])=>notes[key].note===r.note &&
        notes[key].chance===r.chance && notes[key].edited===r.edited)""")
    move.click()
    restore(files, "Matching 5001")
    assert not page.locator("#bookConflicts").count()
    if width == 1280:
        byte_boundary(page)
        page.evaluate("data.leagues.cfb.outcomes = {}")
        page.click("[data-league=cfb]")
        page.fill("#bookQuery", "Event 5000")
        assert page.inner_text("#bookCount") == "1 of 5001 entries"
        row = page.locator("#bookRows tbody tr:not([hidden])")
        assert row.count() == 1 and "Event 5000" in row.inner_text()
        row.locator("summary").press("Enter")
        assert "Example 5000" in row.inner_text()
        page.locator("#clearBookSearch").press("Enter")
        assert page.inner_text("#bookCount") == "5001 of 5001 entries"
    page.close()
    assert not errors, errors


with tempfile.TemporaryDirectory() as folder, sync_playwright() as p:
    path = Path(folder) / "synthetic.html"
    path.write_text(review(), encoding="utf8")
    browser = p.chromium.launch(
        executable_path=os.getenv("CHROME"), args=["--disable-gpu"]
    )
    for width in [360, 768, 1280]:
        exercise(browser, path, width)
        print(width, "passed")
    browser.close()
