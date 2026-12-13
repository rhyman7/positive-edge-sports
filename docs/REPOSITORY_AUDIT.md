# Infrastructure review · 2026-12-13

Read-only snapshot. Checked selected code, documentation, workflows and data shapes. No production jobs, model training, grading reruns or end-to-end provenance certification. Schedules describe configured triggers, not uptime. Public visibility does not convey redistribution rights.

## Football integration

**fb-value-board · 6f7a709 · adapter after validation.** Followed run.py and run_cfb.py into both Python pipelines, inspected ratings, weather, forecastlog, ledger, the backfill script and forecast log tests. Daily in-season update workflows, extra Saturday CFB runs, separate market, prop and watchdog jobs. Python, pandas and numerical fitting. Opponent adjustments and quarterback estimates already exist. Audit the earlier-week cutoff against feature arrival times. Market inputs mean a comparison against market prices is not independent. Keep missing weather distinct from any imputed value. The forecast-history workflow concerns precipitation and wind, not model performance.

Read the two 2026 forecast logs and both sets of ledger, ledger_results and line_history CSVs. Counts below are structural checks, never a performance claim.

| League | Snapshots | Live / reconstructed | Game IDs | First flags / grades | Without grade | Line rows |
|---|---:|---:|---:|---:|---:|---:|
| NFL | 3180 | 1773 / 1407 | 175 | 320 / 259 | 61 | 2786 |
| CFB | 9204 | 4259 / 4945 | 426 | 667 / 638 | 29 | 4089 |

No repeated game/time pair, orphan grade or repeated row ID within either ledger or its result file. No snapshot at or beyond listed kickoff at minute resolution assuming documented UTC. These raw counts precede known-bad exclusions. Missing grades can include future events. Logs record changes and logging failures need not halt builds. Reconstructed rows can lack contemporary personnel context. Exclude known-bad builds with published reason counts, reconcile against the full schedule, separate reconstructed observations and retain a single predeclared horizon per game. Never treat flagged selections as all forecasts. Keep provider line histories, player inputs and raw model files outside public builds.

**nfl · d93f9bc · adapt.** scripts/build_from_nflverse.py creates weekly data, scripts/epa_ratings.py fits opponent and home effects on filtered plays. Snapshot through Week 13, 32 teams. Rebuild workflow on spreadsheet changes or dispatch, separate scheduled ESPN injury, officials, prop and PDF tasks. matchup.js limits historical detail, weather.js calls Open-Meteo in the client. Python data build, static JS, Playwright smoke checks. Reuse the comparison approach, replace client weather calls until commercial rights and caching are clear. Validate play filters and weekly coverage before reusing ratings.

**cfb · 5a2ff3f · adapt with identity review.** scripts/build_data.py, epa_ratings.py, injuries.py, fetch_availability.py and phonematchup.js. Python and static JS, scheduled availability and PDF tasks, smoke checks. EPA snapshot through Week 14, 138 teams. Non-FBS pooling complicates individual ratings. Conference reports have limited coverage and separate injury sourcing. Missing reports do not imply availability. Retain progressive disclosure and stable game IDs, never join on similar names.

**Feed trial.** Ran preflight.py on both data/season.json and data/weeks/1.json pairs. NFL schedule.games had 16 of 16 games with string sides. CFB weekGames matched all 99 manifest IDs but 48 games lacked at least one team key. These may be outside the rated population. Both historic files correctly failed freshness for current use. Resolve against a versioned identity table before publishing. Do not infer identity from a display name. No weekly payload committed.

## Other repositories

| Snapshot and decision | Evidence reviewed, cadence and limits |
|---|---|
| positive-edge-sports 483c0ff · retain | Only README and Python ignore rules at baseline. No existing app or deployment workflow. |
| github.io eebd4d0 · direct | Static holding page, index.html and brand SVG. Reused owner's wordmark. No domain changes or runtime data. |
| rhyman7.github.io 5826772 · refactor | Static routing, glossary.js reads definitions from Start. Smoke workflow. Use local definitions to avoid client dependency. |
| gridiron-app a501327 · defer | Expo/React Native, src/lib/api.ts consumes existing feeds with timeout, games and team-color tests, daily workflow. Shared schema risk, no independent database. |
| bb-value-board ab2a43c · defer | Python NBA and college ratings, odds and blend tests, scheduled refreshes in season. Check market coupling, possession definitions and holdout leakage before expansion. |
| nba 0357b32 · defer | scripts/build_data.py, check_data.py, matchup.js. Python/JS, four scheduled rebuilds daily in season. 30-team check cannot prove game completeness. |
| cbb 3298983 · defer | Parallel builder and UI, four in-season runs daily. Broad team count check can miss a wrong assignment. Audit parquet lineage and season membership. |
| prop-ladder ff92baa · do not import | scripts/build.py and refresh workflow. Chained price updates with three-hour recovery trigger. Python, external odds and fitted distributions. Quotas, correlated books and tail calibration need review. |
| Restricted data and model archives · do not use | README-level review only. No private datasets, parameters or archive code approved for transfer. Cadence and performance unverified. |
| Review and experimental copies · defer | README sampling only across football, basketball, dashboard and restricted-data copies. No parity or canonical status assumed. |
| cfb.github.io, ncaa, Markets · exclude | README-only tree, empty repository, and unrelated financial research respectively. |

## Implementation order

1. Use the existing brand and validated historical facts for local board, comparisons, logs and notes.
2. Resolve team aliases and source permissions, check manifests, event delays and timestamp drift on successive snapshots. Validate NFL first, then CFB.
3. Compare raw and adjusted metrics against independent play samples. Gate availability, weather and markets separately.
4. Run private chronological evaluation. Approve only a narrow aggregate export with version, coverage, uncertainty and benchmark before showing any performance or forecasts.

## Phase 2 source review

Reviewed updated snapshots nfl d93f9bc82e, cfb 75d5758282 and fb-value-board c73f94d855. The board supplements the college postseason beyond the weekly schedule. One board listing had already kicked off by build time. One college final occurred under two week IDs. Quarantine both records. Missing weekly team keys affect 127 college pairings across the season, including the original Week 1 flags. These are not necessarily errors. Retain original IDs for grading and exclude unsupported matches from history.

Basketball snapshots nba 0357b32777 and cbb 32989839d0 use separate team environments and season-ending years. Both publish possession-adjusted ratings. The college implementation strongly regularizes the home effect, reflecting early-season opponent imbalance. Check estimates separately before cross-season comparisons. Reviewed team and game-log shapes and refresh workflows. No basketball forecast approval.
