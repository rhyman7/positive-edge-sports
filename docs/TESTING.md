# Local acceptance

Run from the repository root on Python 3.11+.

    python build.py
    python -m unittest discover -s tests
    python -m pip install playwright
    python -m playwright install chromium
    python tests/browser.py

Set CHROME to use an existing Chromium executable. Check outputs before committing. The release must match a fresh build and remain under 50 KB. Browser checks cover 360, 768 and 1280 px, no remote requests, filters, missing samples, results, sorting, storage failure and inert note text. Independently check Philadelphia scoring (22+28+55)/3 = 35 and Kansas City allowance (14+29)/2 = 21.5 before the final.

Optional private check outside the build, using local files only

    python preflight.py NFL /path/to/season.json /path/to/weeks/1.json

Use CFB for college. Nonzero exit means invalid, incomplete or older than 24 hours. A pass does not authorize data release. Require manual keyboard and screen-reader checks, Safari and Firefox tests and source reconciliation before launch.
