# Local only

Open index.html directly or serve only a copy of that file from a dedicated folder on localhost. Browser storage depends on origin. No publishing workflow exists. Production, DNS and main-branch changes require explicit authorization. Retain the last verified artifact for rollback.

## Local season builds

- Use `python refresh.py` for current heads or `python refresh.py --pinned` to replay the five reviewed source revisions. Git must support partial clones. Temporary connection failures during Git fetch or file reads get up to two retries, after one and two seconds. Persistent failures or invalid inputs stop the run. Check source access, coverage and the local connection before trying again. Never replace a previous report with an incomplete build.
- Use `python season.py /path/to/inputs /path/outside/repo/report.html` with authorized existing local snapshots. The input root contains nfl and cfb (data/season.json, data/weeks, data/epa.json, optional NFL data/injuries.json), fb-value-board (docs, docs/cfb, weekly archives, data/forecast_log) and optionally nba and cbb (data/data.json). A revisions.json mapping is optional.
- Output names must be new and outside this checkout. Use a private local folder that supports hard links on macOS or Linux. The completed temporary file is linked to the new filename on those systems or renamed without replacement on Windows. A forced process termination may leave a private .pes-*.tmp file in that folder. Keep it private and discard it once no refresh is running.
- The current clock controls future games even in a pinned replay. On an older snapshot a game can have started since generation. No in-browser fetching or publishing.
- Keep generated HTML on a private device. Reopen the same file and browser profile for saved work. Use Data health to erase the notebook. No cloud account recovery.

## Cloudflare preparation · no deployment

The owner uses Cloudflare for positiveedgesports.com. The specific hosting configuration is unverified. This build is compatible with Cloudflare Pages static assets. No hosting project, Git integration, preview URL, route, DNS record, Worker or billing setting was created or modified.

Run `python build.py`, inspect the public archive and run `python pages_build.py` from a clean checkout. The output directory is dist/pages. The builder refuses an existing destination. For repeated local checks supply a fresh path such as `python pages_build.py ../preview-2`. It reconstructs the approved archive, compares against index.html, checks its script hash and outputs only index.html, 404.html, robots.txt and _headers. Never serve the repository root or any directory containing season reports or notebook backups.

The proposed static review package denies framing and third-party network access, disables referrer transmission and requests no indexing. Indexing controls provide no privacy. Cloudflare documents [static response headers](https://developers.cloudflare.com/pages/configuration/headers/) and [custom 404 behavior](https://developers.cloudflare.com/pages/configuration/serving-pages/). Do not apply script injection, analytics or transformations without retesting the content policy. No hosting plan entitlements or commercial permissions are inferred from the domain.

Before an authorized release, review the existing project type and production branch, isolate preview traffic, verify browser headers on the actual origin, check missing paths and approve a rollback to the existing holding page. Dependencies remain field-specific rights, owner approval, security and launch review. No upload or deployment command runs in this repository.
