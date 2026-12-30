# 23. Comprehensive Feature Backlog

Maintain all 50 features identified in the market research as an initial product backlog.

The original order is a starting point for prioritization, not an immutable development schedule.

| Rank | Feature | Initial phase | Build scope |
|---|---|---| --- |
| 1 | Data freshness and source labels | MVP | Dated snapshots, optional NFL and college schedule comparisons for dropped weeks, older updates, changes at identical timestamps, missing listings, older file times or same-time evidence changes across week moves and revised or withdrawn weekly scores across newer files, weekly football file times checked against the selected schedule commits, league-specific schedule rollback checks across board revisions, comparison of schedule rows with identical board timestamps, six-hour schedule checks for recent board IDs with missing weekly listings or unconfirmed weekly kickoffs, previous board IDs missing from both current football schedules or retained without kickoff times, links from overdue scores to upcoming starts in the same file, unmatched start filters by source age with exact 24-hour limits, matched football starts by age of both files at build and kickoff, NFL playoff file comparisons before matchups are listed, selected football matchup deadlines and schedule age filters at kickoff, precise age warnings, advance counts for later kickoffs in weeks with a recent next start, pre-kickoff file reminders with keyboard access to affected games across both schedule windows, next affected kickoff in each schedule window, weekly file age across reviews for upcoming and later games by update direction, affected week counts and exclusions, current coverage filters for overlapping windows and newly entering games, frozen matchup filters and stale counts for exact forecasts across all three weekly freshness tables, upcoming counts and links by week for older football files, advance file rechecks for exact pending matchups, weekly updates crossing kickoff without a score, file age at kickoff across reviews with keyboard links to current forecast warnings, current pending warnings by kickoff, file age and missing listing, six-hour score checks since build for unchanged frozen matchups in Performance, all weekly games awaiting scores during the first six hours with archive evidence and a filter for checks due within one hour, offline score reminders with UTC timestamps and weekly file age at the six-hour check and now, filtered by weekly update timing and frozen matchup with links to exact forecasts, schedule comparisons for revised games and keyboard return to the selected reminder, football source timestamp comparisons, warnings for changes without newer files, frozen matchup filters with grade and gap evidence for elapsed weekly and college board-only starts, newly overdue and persistent delays by current file timing and archive status, earlier archive filters and grade evidence for late verified results, exclusion reasons for late and withdrawn unverified finals with links to matching frozen result gaps and earlier review timing for verified results |
| 2 | Matchup overview | MVP | Four leagues in private build. Football cards link to the exact weekly score check after scheduled kickoff. |
| 3 | Opponent-adjusted team ratings | MVP | Adapted upstream ratings |
| 4 | Player role and opportunity statistics | Expansion | Basketball rotation summaries |
| 5 | Model performance dashboard | MVP | Private football evaluation with independent board and weekly age checks for the next frozen kickoff, a second check of frozen membership, Brier scores, log loss and calibration before saving, score and file timestamp comparisons across week moves, follow-up on previously overdue frozen games by current status and earlier archive evidence, weekly file filters for unverified games, the next six-hour check for the frozen sample, a rolling 24-hour schedule of checks and projected weekly file ages, exact archive score and probability range checks, point forecast number validation and cutoff counts, frozen result checks by missing source or conflicting scores, retrospective probability coverage by weekly final with links to unverified games, exact event lookup, hidden matches, weekly evidence and file age filters during the first six hours after kickoff, 24-hour file deadlines for overdue weeks, searchable comparisons of games still unverified by result status, overdue score filtering, new archive scores awaiting weekly finals, file timing and late final warnings, paired archive labels and current archive filtering for unverified games, unconfirmed final changes and warnings for results changed without a newer weekly timestamp, searchable grade changes, earlier evidence for new grades and withdrawal reasons, score differences with the same winner by weekly timestamp, verified outcome filters, frozen and weekly schedule comparisons with linked archive conflicts and current grade evidence in the audit and comparison |
| 6 | Injury and lineup status | MVP | Limited NFL listing counts |
| 7 | Game prediction probabilities | MVP after validation | Pending |
| 8 | Daily game board | MVP | Preview and filter for the next games entering the 24-hour refresh plan by file, next-day refresh shortcut and filters by board or weekly file, shortcuts for matched games at the next file age limit and those already stale, warnings for matching football schedules under different event IDs, schedule source and date filters, next unmatched kickoff and rolling 24-hour filters for schedule-only, hidden and board-only starts, a rolling 24-hour preview of seven-day window entries with keyboard access and per-game file age warnings, checks for overlapping team names on board cards, board gains, losses and exclusion details for later weekly starts across reviews, direct coverage checks for schedule-only cards, searchable board exclusions with a separate next kickoff, projected board age and rolling 24-hour filter, games entering seven-day coverage, board losses by current visibility, weekly file age and frozen matchup in shared windows, revised withheld board schedules, expired window warnings, kickoff timing and weekly file age filters for games beyond the original window, upcoming college board-only changes and weekly confirmations |
| 9 | Uncertainty and insufficient-evidence states | MVP | Prior sample checks |
| 10 | Sample-size and contextual checks | MVP | Counts and caveats |
| 11 | Market odds comparison | MVP subject to licensing | Pending |
| 12 | Fair probability comparisons | Expansion | Manual proportional odds conversion |
| 13 | Mobile-responsive layout | MVP | Chromium tested |
| 14 | Forecast change log | Expansion | Freeze checks against both kickoffs after schedule changes, archive additions and losses grouped around kickoff, archive score and freeze checks against both commit times, same-matchup changes grouped by commit times relative to kickoff, weekly archive comparisons for revised probabilities, changed freeze times and missing or late forecast records, current football log checks against the board commit time and game keys, retrospective probability freeze times and schedule agreement with the latest eligible live entry, aggregate 24h and 1h changes, recorded lead times and schedule mismatch reasons at each cutoff, coverage and exclusions, counts of reused entries and later entries with unchanged or changed adjusted margins |
| 15 | Data quality status page | MVP | Season-wide checks for archive scores without timed weekly listings, weekly confirmation and identity checks for added archive scores, rolling 24-hour plan of weekly score checks with file age at each deadline, recent kickoff links to exact result gaps and six-hour reminders with keyboard return, missing scores across weekly updates at least six hours after kickoff, verification of added weekly scores with links to current gaps by week and evidence needed, archive score additions, losses, revisions and changed matchups by file week since the previous board, overdue games and late finals by evidence needed and frozen matchup, lost archive evidence during delays, current overdue games by prior status and destination week, weekly score changes and withdrawals by original and current week with checks against both file timestamps, newly observed weekly finals by earlier wait and file timing across week moves, source checks for unverified weekly listings, notebook evidence and result gaps, exact timestamp checks for schedules, archives and forecasts, duplicate JSON field checks, forecast source and exclusion league checks, archive reconstruction flag validation, season and weekly preflight counts by kickoff and score status, weekly file age filters and per-week freshness limits for games without kickoffs, 24-hour preview of weekly starts entering the seven-day window with board matches and file age at entry, optional refresh summary of weekly board coverage, file age, the next six-hour score check, missing scores by week, file timing and source needed, unverified finals by week and archive evidence, and separate frozen cohort counts, local week priorities for schedule refreshes and score checks from kickoff with simultaneous game counts, follow-up by original week for games awaiting scores during the first six hours, seven-day preflight comparisons by matchup, file age and timestamp direction with affected weeks for older files at kickoff and window entry, previous season counts with missing later and untimed games by original week, local checks for changed or withdrawn weekly finals by week, stale and expiring seven-day starts, early file timing and score checks due within an hour, overdue games with pre-kickoff files, shared final validation including college completion and status agreement, distinct team code checks for weekly and season preflight, board cards and archive verification, pending college opponents with partial, complete and reversed updates across weekly reviews, weekly changes matched to frozen games, follow-up for earlier weekly and college board-only starts, newly missing, restored and persistent college team keys across reviews with weekly timestamps and current result evidence, archive week filters for changed and persistent unverified finals, weekly counts and direct review of finals missing from the archive, week file changes across reviews for missing archive IDs, week coverage and exclusion reasons when archive entries appear or disappear, pending NFL playoff rounds shown separately from listed games, weekly file counts and kickoff ranges reconciled against individual games before saving, shortcuts to gaps with missing team keys, overdue score follow-up by week and missing source, weekly result gaps by evidence needed, current file age, affected side, frozen matchup, event ID and archive week coverage, direct schedule comparisons and original team search for revised matchups, partial and exact ID search with keyboard range selection, active filter count and reset, cross-week IDs and direct duplicate schedule comparisons from ambiguous results, archive kickoff and team discrepancies across reviews, verification gains, losses and score corrections |
| 16 | Paper tracking | MVP | Notebook import, team and event lookup with result filters, saved IDs missing from both schedules, retained without a kickoff or affected by conflicting board timestamps, precise kickoff and estimate checks, saved and revised matchup comparison for estimates and notes, explicit reassignment of notes without estimates, pregame file reminders and six-hour score checks across pregame and post-kickoff reviews for saved football matchups, separate filters for scores overdue at build time and unverified weekly finals across archive reasons, weekly evidence for missing football results, private Brier scoring |
| 17 | Distribution and percentile charts | Advanced | League percentile bars |
| 18 | Historical player prop charts | Expansion | Pending |
| 19 | Implied probability education | MVP | Manual American and decimal prices |
| 20 | Limit and pause controls | MVP | Pause only |
| 21 | Historical query builder | Advanced | Team, date and score filters with game counts, losses and mean margins at each filtering step |
| 22 | Injury scenario comparisons | Advanced | Pending |
| 23 | Historical odds timeline | Expansion | Pending |
| 24 | Walk-forward backtesting | Advanced | Recorded forecast replay only |
| 25 | Player on/off splits | Advanced | Pending |
| 26 | Statistical glossary | MVP | Inline scoring definitions |
| 27 | Team game logs | MVP | Supported opponents, with individual results omitted by the score threshold or recent-game limit |
| 28 | Search and league filters | MVP | Exact football ID lookup from Matchups to weekly coverage and missing results, board and weekly schedule comparisons for withheld starts, weekly status for exact IDs outside result gaps, selective clearing of filters hiding an event, exact event ID lookup across football comparisons, archive status and weekly file timing filters before and after the six-hour check, first-six-hour and reminder search by event ID, weekly or original team code and schedule change, frozen matchup and weekly file age filters for seven-day and later starts, seven-day board status, original team and change search with schedule comparisons for revised weekly starts in both windows, including withheld games, return navigation |
| 29 | Model comparison views | Advanced | Paired football benchmarks |
| 30 | Weather and venue conditions | MVP | Limited wind and neutral-site flag |
| 31 | Saved research and notes | Expansion | Portable notebook and local filters |
| 32 | Rest, travel, and scheduling | MVP | Basketball rest and adjacent football kickoffs with coverage warnings |
| 33 | Correlation risk explanations | Expansion | Pending |
| 34 | Closing line review | Advanced | Pending |
| 35 | Source-linked AI summaries | Expansion | Pending |
| 36 | Authorized CSV exports | Advanced | Personal JSON only |
| 37 | Natural-language statistical queries | Advanced | Pending |
| 38 | Opponent scheme breakdown | Advanced | Pending |
| 39 | Custom dashboard | Expansion | Pending |
| 40 | Optional research update notifications | Expansion | Pending |
| 41 | Custom model builder | Long-term | Pending |
| 42 | Head-to-head historical context | Expansion | Verified football meetings in Research lab and later weekly listings. Common opponents in both views and matchup details. |
| 43 | Live forecasting | Long-term | Pending |
| 44 | Futures research | Long-term | Pending |
| 45 | DFS research workspace | Long-term | Pending |
| 46 | Live scoring | Long-term | Pending |
| 47 | Public market participation information | Expansion | Pending |
| 48 | Social picks feed | Deprioritize | Pending |
| 49 | AI-generated lock of the day | Do not implement | Excluded |
| 50 | Automatic wager execution | Do not implement | Excluded |

Evaluate features across:

- User demand: 20%
- Practical usefulness: 15%
- Analytical value: 20%
- Competitive differentiation: 10%
- Revenue potential: 10%
- Research retention potential: 10%
- Development complexity: 8%
- Data acquisition complexity: 7%

Score each dimension from 1 to 10 and reverse-score complexity when calculating priority.

Document the assumptions behind these ratings.

Do not use hypothetical demand scores as substitutes for actual customer research.

Reprioritize based on verified customer feedback, data availability, implementation dependencies, security requirements, and technical evidence.

Scoring deferred until customer evidence and integration costs are available. Rights, responsible use and validation are hard gates.
