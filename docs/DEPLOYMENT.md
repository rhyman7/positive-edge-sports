# Local only

Open index.html directly or serve only a copy of that file from a dedicated folder on localhost. Browser storage depends on origin. No publishing workflow exists. Production, DNS and main-branch changes require explicit authorization. Retain the last verified artifact for rollback.

## Local season builds

- Use `python refresh.py` for current heads or `python refresh.py --pinned` to replay the five reviewed source revisions. Git must support partial clones. Network or schema failures abort the run. Check stderr and retry after correcting the source or connection. Never replace a previous report with an incomplete build.
- Use `python season.py /path/to/inputs /path/outside/repo/report.html` with authorized existing local snapshots. The input root contains nfl and cfb (data/season.json, data/weeks, data/epa.json, optional NFL data/injuries.json), fb-value-board (docs, docs/cfb, weekly archives, data/forecast_log) and optionally nba and cbb (data/data.json). A revisions.json mapping is optional.
- Output names must be new. The current clock controls future games even in a pinned replay. On an older snapshot a game can have started since generation. No in-browser fetching or publishing.
- Keep generated HTML on a private device. Reopen the same file and browser profile for saved work. Use Data health to erase the notebook. No cloud account recovery.
