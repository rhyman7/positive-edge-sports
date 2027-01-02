# Development report · December 13, 2026

**Status.** Functional private research build, not approved for commercial release. Existing website, main, source repositories and production workflows unchanged. No added infrastructure cost or paid service.

| Area | Implemented | Open |
|---|---|---|
| Discovery and foundation | Read-only source inspection, public archive, source inventory and local verification | Private review copies were sampled at documentation level. No full model reproduction or customer interviews. |
| Football | Separate NFL and CFB adapters, upcoming games, adjusted and raw efficiency, success, logs, limited wind and NFL report summaries, filters and timestamps | No public current-data license, complete college availability feed, live scoreboard or current projections. |
| Research intelligence | Deterministic comparisons, conditional caveats, earlier and later forecast comparison, calibration and sample sensitivity | No per-feature causal explanation or certified time machine. |
| Basketball | NBA and men's college schedules, possession metrics, team histories, rest and rotation summaries | No probability release, complete player explorer or cross-sport comparability claim. |
| Research lab | Compare two teams, filter scores and dates, vary samples, restore filters, inspect ranges and drop-one sensitivity, export and restore personal entries, score verified outcomes, compare two-way implied probabilities | No synchronized accounts, scenario forecasts or historical odds. |
| Commercial readiness and expansion | Security tests, source review, refresh and rollback instructions, evaluation policy, customer test plan and provider gates | No commercial launch, new sport activation, payments or customer results. See RELEASE.md. |

## Verification

The reviewed build linked 32 NFL, 138 college football, 30 NBA and 365 men's college basketball teams. The board counts vary by time. Current-season files remain outside version control. Two pinned fetches reproduced the normalized datasets. A separate pandas/NumPy implementation matched cohort sizes, Brier scores and log losses. The paired samples are short and incomplete. Do not interpret these checks as forward validation.

30 unit and release tests passed, including malformed input, fixed forecast cutoffs, known-bad builds, repeated event IDs and zero/one probability handling. Both HTML builds passed Chromium checks at 360, 768 and 1280 pixels. Desktop axe-core found no violations on seven default season views and five archive views. Tested storage failure and inactive user-provided HTML. No external requests observed in browser tests. No guarantee of universal accessibility or security.

## Decisions and next dependencies

Use an offline private build separate from the shareable playoff example. Keep source data temporary. Require new filenames for each review. Main implementation files are refresh.py, season.py, evaluation.py, basketball.py, build.py, web/season.* and tests/. The current report contains aggregate model results, not per-event model inputs. No estimate is certified for publication.

The first prospective sample is frozen. Next evidence needed includes verified future results, training lineage, field-level publication rights and actual usability sessions. Resolve browser portability and source failures before any deployment. No scheduled jobs or recurring service changes were made.

## Current checkpoint

The local Cloudflare Pages build contains only the historical archive, two-way calculator and static review controls. The current-season app has a distinct offline report and a portable notebook. The normal refresh reproduced identical normalized data from five repositories. The first 67-event prospective test has 30 NFL and 37 college games pending at preparation. No forward result is available yet. No Cloudflare project, DNS, domain or production change has occurred. See DEPLOYMENT.md and MODEL_STANDARDS.md.

## Schedule coverage update · December 13, 2026

Added seven-day weekly-to-board reconciliation, separate single-source and withheld counts, unconfirmed starts and late score warnings to the private football views. Matchups flag elapsed starts without clearing unsaved work. The prospective panel and scoring rules were unchanged. No private reports were added to Git.

33 unit and release tests passed. Verified both browser builds, the local Pages response simulation, notebook transfer and the kickoff transition at 360, 768 and 1280 CSS pixels. Next dependency is postseason schedule and final-result corroboration. Preserve the original cohort and keep unresolved outcomes ungraded.

## Forward test review · December 13, 2026

Added a searchable game list to the private Performance view. Each frozen matchup has one disposition, including explanations for missing weekly listings, absent scores, identity conflicts and reconstructed archives. Archive verification rejects Boolean scores. The frozen inputs, forecast selection and model remain unchanged.

All 38 unit and release tests passed. Three browser suites passed at 360, 768 and 1280 CSS pixels. Automated accessibility checks found no violations on the sampled screens. Rebuilding the preceding revision with the same refreshed inputs reproduced both leagues' retrospective and prospective scoring summaries. No private data or reports were added to Git.

Next, check that postseason games appear in the weekly feed and reconcile completed games against the archive as finals arrive. Keep unresolved games visible and ungraded.

## Weekly result reconciliation · December 13, 2026

The private football Data health view now accounts for weekly finals with no archive entry, ambiguous matches, reconstructed games and conflicting or missing scores. Filter by reason and team code to inspect kickoff and weekly update times. Overdue starts are separate from reported finals. No forecast, grade or exclusion rule changed.

All 41 unit and release tests passed, including tracked-file checks. Three Chromium suites passed at 360, 768 and 1280 pixels. Desktop axe-core found no violations in either expanded football result review. With identical inputs and clock, every existing normalized football field matched the previous revision, including both scoring summaries and the original 67-game panel.

College postseason listings are still absent from the weekly feed. Next, track changes in schedule and score coverage between private snapshots so corrections and newly available finals can be reviewed without overwriting earlier evidence.

## Weekly snapshot comparison · December 13, 2026

Added an offline comparison to private football Data health. Each changed weekly event appears once with its earlier and current listing and verification status. The comparison requires two builds with the new index. It cannot infer cancellations, authenticate imported files or compare board-only events.

All 42 unit and release tests passed. Four Chromium suites passed at 360, 768 and 1280 pixels. Two local builds compared successfully in both football leagues. Desktop axe-core found no violations in the sampled comparison views. Identical inputs and clock reproduced every pre-existing normalized football field from the parent revision, including the 67-game panel. Public files contain no generated season review.

Weekly college postseason listings and corroborated finals remain dependencies. Next, distinguish stale weekly updates from current source coverage across the full upcoming window, including starts withheld from the board. Preserve the original prospective sample and exclusions.

## Seven-day source ages · December 13, 2026

The private football header now counts weekly starts drawn from files older than 24 hours. Data health shows the kickoff, board status, update time and age for each start. Absent and withheld weekly games remain in the count. Board-only games have no weekly age. Warnings refresh in place without shifting the build window.

All 44 unit and release tests passed, including public-file checks. Four Chromium suites passed at 360, 768 and 1280 pixels. Desktop axe-core found no violations on the two expanded football schedule views. Replaying the same inputs at the same instant reproduced every pre-existing football field, including the original 67-game panel, exclusions and scores. No model or public archive changes.

College postseason corroboration and verified finals remain external dependencies. Next, check wind and availability freshness while a matchup stays open across age thresholds, preserving edits and keyboard focus.

## Pregame context expiry · December 13, 2026

Football Game context now rechecks forecast wind and injury counts while the page stays open. Stale values disappear independently. Both pregame displays expire at scheduled kickoff. Draft notes, selections and probability edits stay intact. Focus moves to the disclosure only when the disappearing injury table held focus.

All 44 unit and release tests and five Chromium suites passed at the applicable widths of 360, 768 and 1280 pixels. Synthetic clock tests covered age boundaries, missing teams, zero values, page restoration and focus. Desktop axe-core found no violations in the sampled expanded NFL and college matchup views. Rebuilding the previous revision with identical refreshed inputs and time reproduced the entire normalized payload, including the original 67-game panel and exclusions.

The latest refresh exposed upcoming NFL weekly starts absent from the timed board. Next, provide a clearly labeled schedule-only path to those games without fabricating forecasts, using unverified context or changing grading. College postseason corroboration and verified results remain pending.

## Schedule-only Matchups · December 13, 2026

The private football list now includes eligible weekly starts missing from the board. These read-only entries support date and team filters, kickoff and age warnings, and a direct comparison of the two teams’ histories. Board coverage remains separately counted. The refreshed NFL list covered every timed weekly start in the seven-day window. The college weekly source still lacks postseason corroboration.

All 46 unit and release tests passed, including public-file checks. Five Chromium suites passed at 360, 768 and 1280 pixels. Desktop axe-core identified duplicate region labels on paired histories. After labeling each by team, the schedule-only and paired-history views passed. With identical inputs and clock, every existing football field matched the previous revision, including all 67 prospective records, exclusions and scoring.

Next, make the reasons for withheld and unresolved weekly starts visible in Data health. Keep monitoring for corroborated finals without substituting newer forecasts or treating missing results as losses.

## Missing matchup explanations · December 13, 2026

Data health now distinguishes weekly games missing from the timed board from games unavailable in Matchups. Each start shows why it was included or excluded. A keyboard-accessible filter isolates unavailable games. The build reconciles weekly starts against matched, schedule-only and unavailable counts.

All 50 unit and release tests passed, including tracked-file safety checks. Five Chromium suites passed at 360, 768 and 1280 pixels. Desktop axe-core found no violations in the expanded league tables or a synthetic filtered view. The refreshed feeds had no hidden timed weekly starts, so synthetic cases exercised the conflict paths. Same-clock replay reproduced every existing normalized football field, including all 67 prospective records and their scoring.

College postseason coverage and corroborated finals remain outstanding. Next, distinguish weekly files that predate kickoff from post-kickoff reports still missing scores in the frozen panel. Keep every unresolved game outside grading.

## Frozen review report timing · December 13, 2026

Performance now shows the weekly update alongside the original kickoff and distinguishes missing scores in files generated before, at or after kickoff. An exact reason filter combines with status and team search. Six-hour warnings apply to matching weekly listings without scores. The review also rejects a score timestamped at or before kickoff if the normal schedule adapter is bypassed.

All 54 unit and release tests passed, including public-file checks. Five Chromium suites passed at 360, 768 and 1280 pixels. Desktop axe-core reported no violations in the expanded NFL and college forward reviews. Keyboard filtering and snapshot comparison passed. Same-clock replay against the parent reproduced both leagues’ prior normalized fields apart from timing diagnostics, including all 67 prospective records, exclusions and scoring summaries.

The refreshed panel still needs post-kickoff weekly updates, corroborated scores and college postseason listings. Next, track changes in individual frozen game dispositions between compatible private reviews, including withdrawn grades. Preserve the original forecast and retain adverse evidence.

## Frozen grade comparison · December 13, 2026

Performance now compares individual dispositions across compatible private reviews. New grades, withdrawals and winner reversals are counted separately. The comparison checks the frozen source identity, full event membership, timing, weekly outcomes and status counts. It requires two builds containing the new identifiers and cannot authenticate user-edited files.

All 55 unit and release tests passed, including tracked-file checks. Five Chromium suites passed at 360, 768 and 1280 pixels. Desktop axe-core found no violations on the two expanded comparison views. Both leagues accepted an earlier compatible file and rejected the same file without altering the current data. Rebuilding the parent on identical inputs reproduced every existing normalized field, including all 67 frozen records. Synthetic tests covered grade withdrawals and reversals because the refreshed reviews had no verified grades.

The weekly source still predates kickoff for several elapsed NFL starts. Next, trace the update cadence and coverage of the existing weekly and archive sources read-only, and distinguish a delayed source from a missing archive grade without weakening verification. College postseason listings remain pending.

## Independent archive availability · December 13, 2026

Performance and Data health now distinguish delayed weekly reports from missing, unusable or populated archive entries. Both views filter by archive status. Frozen comparisons report changes in availability when both files include the check. The diagnostic exposes no archive score values.

Read-only review found separate daily dashboard tasks and board workflows with additional kickoff refreshes. These schedules do not guarantee that any particular weekly file or archive record changed. The archive lacks a result timestamp. Some matching archive entries already contain scores while their weekly files predate kickoff. No forward grade was verified in this refresh.

All 61 unit and release tests passed, including public-file checks. Five Chromium suites passed at 360, 768 and 1280 pixels. Keyboard filtering, earlier-file comparison and same-file rejection passed in both leagues. Desktop axe-core reported no violations on the four expanded football views. Replaying the parent on identical inputs and clock reproduced every existing normalized field, including all 67 frozen records, exclusions and adverse evidence. The public build remains unchanged.

Next, reconcile the first post-kickoff weekly refresh against the same frozen records and check any new grades or conflicts. College postseason listings are still pending. While those feeds lag, improve the private research notebook’s explanation of unresolved estimates using the same verification rules.

## Notebook result review · December 13, 2026

The private Notebook now explains missing football grades with weekly report timing, archive availability, team mapping and schedule checks. A result filter works across all four leagues. Filtering preserves the overall personal Brier score, saved entries and unsaved editor text. After a schedule change, the editor leaves the probability field blank and explains how to keep or replace the original estimate. Note edits preserve its original team order, time and probability. Personal entries remain separate from the frozen forecast sample.

All 64 unit and release tests and five Chromium suites passed. Browser widths were 360, 768 and 1280 pixels. Desktop axe-core reported no violations in the four populated notebooks. Synthetic checks included an adverse grade, changed kickoff and teams, conflicting scores, a late estimate, an archive score without weekly confirmation, manual note saves and navigation autosaves after a schedule change. Replaying the parent against the same inputs and clock reproduced every prior normalized football field, including all 67 frozen records and exclusions. Each weekly event had either an existing notebook outcome or a diagnostic, never both. The public build was unchanged.

The archive advanced while both weekly source revisions stayed fixed. No new forward grade could be verified. Next, reconcile post-kickoff weekly updates and college postseason listings when available. While waiting, distinguish identical notebook backup entries from conflicting estimates on import, preserving existing entries and making differences reviewable.

## Notebook backup conflicts · December 13, 2026

The private notebook now reports additions, matching entries and conflicts across leagues. A keyboard-accessible comparison shows only the fields that differ between the saved entry and the backup. Existing entries win every conflict. Choosing a different file clears the comparison. Leaving the notebook cancels the effect of a pending read, even after returning to the same league.

All 64 unit and release checks passed, including the public-file scan. Five Chromium suites passed at 360, 768 and 1280 pixels. Synthetic imports covered a mixed backup, an adverse personal grade, equivalent offsets, blank versus zero estimates, an absent forecast time, inert note markup, duplicate keys and a delayed file read. At 360 and 1280 pixels, axe-core reported no violations on the expanded comparison with long entries. Under simulated storage failure, re-export contained the retained and newly added entries without rejected values. The public build remained unchanged.

Both weekly football sources remained at their prior revisions. A fresh archive alone could not confirm any new forward grade. Replaying the parent on the same inputs and clock reproduced all normalized football fields, including the 67 original records and exclusions. Next, reconcile the first post-kickoff weekly update and check college postseason coverage. While waiting, check notebook portability when multiple imports push a combined backup above the reader’s size or entry limits.

## Large notebook backups · December 13, 2026

The private notebook previously combined entries into a single export even when the reader would reject it. Export now validates every file and splits large collections at the existing entry or UTF-8 byte limit. Restore checks the complete set before adding any entries. Previously oversized single files still exceed the reader limits. A browser storage failure can leave imported entries available only in the current session.

All 64 unit and release tests passed, including public-file checks. Six Chromium suites passed at 360, 768 and 1280 pixels. Synthetic tests recovered 5,001 entries from two downloads, rejected incomplete and mixed sets, and verified the exact 10 MiB boundary and one byte over with multibyte notes. Tab focus reached the download controls and axe-core reported no violations on the expanded view at 360 and 1280 pixels. The public build remained unchanged.

The NFL source revision advanced, but the weekly report still predates kickoff for elapsed frozen games. No new grade could be verified. Same-clock replay matched the parent across both normalized football datasets, including the original 67 records and exclusions. Next, reconcile post-kickoff weekly updates and college postseason listings. While waiting, check refresh resilience when individual source reads fail and ensure a failed refresh cannot replace a usable private report.

## Private refresh reliability · December 14, 2026

Added bounded retries for transient Git reads, redacted failure diagnostics and validation of weekly manifest numbers. The private report now renders before the output is opened. A same-directory temporary file is synced before creating the final name without replacement. No failed source is filled from an older copy.

All 76 unit and release tests passed, including 12 synthetic refresh checks and the public-file scan. Six Chromium suites passed at 360, 768 and 1280 pixels. The five-source read completed. Replaying those inputs with the same build clock produced HTML byte-for-byte identical to the parent, preserving the 67 frozen records, exclusions and adverse evidence. The Linux output was owner-only. Simulated interruptions and a competing writer left no partial report. Native Windows behavior remains unverified.

The weekly feeds still lack confirmation for elapsed frozen games and college postseason listings. Next, reconcile new weekly updates when available. Meanwhile, check coverage when the source contains weekly files outside its manifest and distinguish omitted weeks from truly empty schedules without adding unverified games.

## Weekly file coverage · December 14, 2026

Data health now compares the season index to available weekly filenames and flags extra files and numbering gaps. The next and latest timed starts show how far the weekly feed extends beyond the current window. Each week shows its own update time, age and result counts. The Review button opens the corresponding unresolved games and focuses the week filter. Unlisted files cannot contribute games, results or grades.

All 80 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Keyboard navigation passed and axe-core found no violations in the expanded weekly and result tables for both leagues at 360 and 1280 pixels. Every weekly review count matched its filtered result list. At the same build time and inputs, removing only the new inventory reproduced all prior normalized football fields, including the original 67 prospective records and exclusions.

The refreshed indexes had no extra weekly files or internal numbering gaps. This cannot prove complete coverage. The college index still had no upcoming timed listing and elapsed NFL starts still lacked post-kickoff confirmation. Next, reconcile new weekly updates and college postseason coverage when available. While waiting, check for entire weeks lost or added at the edges of the index between consecutive private reviews.

## Changes in weekly coverage · December 14, 2026

The private football comparison now identifies whole weeks added or missing, including at either end of the index. It separates moves from new and missing event IDs, counts previously verified results that lost confirmation and flags older weekly file timestamps even with no event changes. Reviews without timestamps retain the week comparison. No imported data enters grading.

All 80 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Keyboard filtering passed and axe-core found no violations on the synthetic comparison at all three widths. Both leagues accepted an earlier private review and rejected the current file itself. The compared private listings were unchanged, so edge losses and clock regressions were tested synthetically. Same-clock replay against the parent preserved all normalized football fields, including all 67 frozen records and exclusions.

The weekly sources still lack post-kickoff confirmation for elapsed NFL games and college postseason listings. Next, reconcile those updates when available. In the meantime, distinguish games crossing the six-hour delay threshold between builds from changes in the underlying weekly reports.

## Overdue football scores between reviews · December 14, 2026

Data health now compares overdue games using each file's build time. The keyboard filter separates six-hour crossings from schedule changes, withdrawn scores and verified or unverified updates. Weekly timestamps provide context without changing the result. Supplied delay counts must agree with the game rows.

All 80 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Axe-core reported no violations in the expanded synthetic comparison at those widths or in both leagues' private schedule and frozen comparisons at 360 and 1280. Both private builds had the same weekly listings and results. Synthetic cases covered the delay boundary and result transitions. Same-clock replay preserved all normalized football fields, including the 67 prospective records and exclusions.

Post-kickoff NFL weekly confirmation and college postseason listings remain outstanding. Reconcile them when available. Meanwhile, check the Research lab and matchup history summaries for weekly scores that lack archive confirmation.

## Verified football team histories · December 14, 2026

Recent results and Research lab previously included weekly football scores without archive agreement. Both now use confirmed finals with distinct, resolved team identities. Team exclusion counts use kickoff times only. The selected Eastern date limits the count before score and sample filters. Data health retains the reconciliation evidence.

All 82 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. At each width, every football team's recent row and exclusion counts matched the private build and axe-core found no violations on the four leagues' Research lab screens. Replaying the parent at the same clock and inputs confirmed that every retained log row matched a verified outcome from that team's perspective. All fields outside history and the new exclusion list matched, including the 67 prospective records, exclusions, notebook outcomes and evaluation. No model changes.

The next source dependency remains post-kickoff weekly NFL confirmation and college postseason listings. When updates arrive, reconcile them against the archive. Meanwhile, connect team exclusion counts to the corresponding Data health rows so researchers can inspect why a game was left out without searching the season list.

## Reviewing football result gaps by team · December 14, 2026

Recent results and Research lab now show the Data health rows behind each team’s exclusion count. Overdue starts are separate from unverified finals. Both follow the Eastern date cutoff before score and sample filters. The build matches events by ID and assigns only unambiguous team pairs. Data health keeps unmapped games and supports searches by code or mapped name.

All 83 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Keyboard expansion worked and axe-core found no violations on the expanded Research lab and Data health reviews for both football leagues at each width. Replaying the same inputs and build time matched every prior team exclusion by kickoff and multiplicity. Apart from replacing the exclusion lists with team pairs on gap rows, all normalized football fields matched, including all 67 prospective records and exclusions.

The refreshed weekly files still lack post-kickoff NFL confirmation for the elapsed cohort games and college postseason listings. Reconcile new reports against the archive when available. Next, distinguish changes in archive evidence for unresolved weekly games across private reviews, even when weekly listings and scores stay unchanged.

## Archive status changes for unresolved football games · December 14, 2026

The private weekly comparison now reports archive label changes separately for games unresolved in both files. It requires matching event IDs, weeks, kickoff times and ordered teams. An independent check reconciles labels with Data health gap rows. Older reviews without per-event archive checks retain weekly comparison support. No archive score enters grading through this view.

All 83 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Keyboard filtering passed and axe-core found no violations in the expanded synthetic and private comparisons at each width. Two private input sets had identical weekly indexes with changed NFL archive labels. An independent replay verified the matched counts, changed event IDs and both labels for each league. Same-clock replay against the parent preserved every normalized football field, including all 67 prospective records and exclusions.

The refreshed NFL weekly file still predates the elapsed cohort starts and college postseason listings remain absent. Reconcile new weekly reports against the archive when available. Meanwhile, make weekly listings with unknown kickoff times individually reviewable in Data health without guessing a date or adding them to the timed schedule.

## Weekly games awaiting kickoff times · December 14, 2026

Data health now lists untimed weekly games by week, event ID, team mapping and file age. Selecting Time unknown opens the corresponding week. Preflight and the season builder agree on pending kickoff markers. Comparisons check week and season counts and separate added, removed and changed times.

All 85 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. The accessibility check caught a button label mismatch. After correction, axe-core reported no violations on the expanded synthetic view and private comparisons in both leagues at all three widths. The refreshed feeds contained no untimed weekly games, so pending cases were exercised synthetically. Same-clock replay matched all normalized football fields, including the original 67 prospective records, exclusions and grades.

Post-kickoff NFL weekly confirmation and college postseason listings are still outstanding. Reconcile new weekly updates against the archive when available. Meanwhile, make later indexed weekly starts searchable beyond the seven-day window, keeping them separate from short-term board coverage and forecasts.

## Later weekly football starts · December 14, 2026

Matchups now carries a team search into a separate Data health view for games beyond seven days. The weekly file table links to each affected week. The later view shows Eastern kickoff times, file age and team mapping failures. Elapsed starts retain an unknown result. This view adds no games to the board, seven-day counts or forecast sample.

All 85 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Keyboard navigation and filters passed. Axe-core found no violations in the expanded synthetic views for both leagues or the private NFL table at those widths. Independent replay matched the NFL event IDs, ordering, week and Eastern date counts. No later college starts appeared in the index and the shortcut stayed hidden. Same-clock replay matched every normalized football field, including all 67 prospective records and exclusions.

The weekly sources still lack post-kickoff confirmation for the elapsed NFL cohort games and college postseason listings. Reconcile new reports against the archive when available. Next, let researchers compare the histories of two uniquely mapped teams from a later listing without losing their schedule filters or implying a forecast.

## Verified football meetings · December 14, 2026

Later weekly games with two distinct mapped teams now open a read-only comparison that preserves schedule filters and returns keyboard focus. Research lab shows verified meetings for any two football teams using its Eastern date and combined score filters. Each meeting appears once, independently of the per-team sample limit. Unverified finals and overdue scores stay outside the logs. No forecasts or model changes were added.

All 85 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Axe-core found no violations in the tested comparison dialogs or football Research lab views at those widths. Checked meeting scores and full-season log counts for every eligible later NFL game. Later college listings were absent, so that dialog used synthetic coverage. Same-clock replay matched all normalized football fields, including the original 67 prospective records and exclusions.

Post-kickoff NFL weekly confirmation and college postseason listings remain outstanding. Reconcile new reports against the archive when available. Next, show each team's adjacent weekly starts for schedule context, flagging missing or uncertain listings before drawing any conclusions about time between games.

## Nearby football kickoffs · December 14, 2026

Matchups, schedule-only games and later comparisons now show the closest earlier and later indexed kickoffs for both teams. The view preserves simultaneous listings, flags pending times and missing mappings, and updates file ages and elapsed-start labels. It makes no assumptions about days of rest. Board-only games without a weekly match show an explanation.

All 87 unit and release checks and six Chromium suites passed. Independent lookup matched the adjacent event IDs and opponents for every eligible NFL game. The college review had no eligible future weekly starts and showed the unavailable state. Axe-core found no violations in the tested NFL views at 360, 768 and 1280 pixels. Same-clock replay matched every previous normalized football field, including all 67 original prospective records, exclusions and adverse evidence. No model or grade changes.

The refreshed NFL source still lacks weekly confirmation after the outstanding kickoffs. College postseason listings remain absent. Reconcile the next weekly reports against the archive. Meanwhile, add a team filter to the seven-day coverage audit so a researcher can locate withheld and board-only games without changing the coverage denominator.

## Searchable seven-day coverage · December 14, 2026

Matchups now carries a football search and Eastern date to the seven-day audit. Search by team name, code or event ID and combine board status with the missing-from-Matchups filter. Weekly names require a matching event ID and kickoff. Clearing filters restores the table and keyboard focus. Filtering leaves coverage counts and freshness labels intact.

All 87 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Independent name, code, ID and status searches matched the expected rows for both football leagues. Axe-core found no violations in the tested audit views. The first two columns fit at 360 pixels. Same-clock replay matched all prior normalized fields, including the original 67 prospective records and exclusions. No model or grade changes.

NFL weekly reports still lack post-kickoff confirmation for the outstanding games. The newer college index still lacks future postseason starts. Reconcile the next source updates against the archive. Meanwhile, link eligible audit rows back to the exact Matchups card while keeping unavailable games read-only and preserving audit filters on return.

## College postseason coverage restored · December 14, 2026

The refreshed college index included a week that failed validation because both participants in some games were still TBD. The private build now retains explicit unscored placeholders for coverage, labels pending opponents and excludes them from Matchups and team histories. Frozen comparisons distinguish added or removed weekly listings from changes in grades and check report times and archive evidence.

All 90 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Comparing the parent on the earlier college index with the refreshed file confirmed that all 37 original college games now have weekly matches by ID, ordered teams and kickoff. They remain pending. No new grades resulted. Both leagues passed same-file rejection and unchanged-data checks. Axe-core found no violations in the tested comparisons and pending-opponent view. The original 67-game cohort, exclusions, adverse evidence and models are unchanged.

NFL weekly reports still predate the outstanding kickoffs. Reconcile new weekly finals with the archive when available. Next, link eligible seven-day audit rows to their exact Matchups cards and restore the audit filters and keyboard focus on return. Keep pending opponents and other hidden rows read-only.

## First prospective reconciliation and event navigation · December 14, 2026

A new post-kickoff NFL weekly report allowed the private review to reconcile the previously overdue games. Twelve met the original grading criteria. One still lacked an archive score and remains unverified. The other NFL games and all college games remain pending in this snapshot. This is a partial sample. No model, selection, exclusion or scoring rule changed.

The prospective audit shows verified outcomes and supports event ID searches. Imported outcomes must match weekly evidence. Seven-day audit links open exact Matchups cards, preserve schedule-only restrictions and restore filters and keyboard focus. Score tables and calibration regions have distinct accessible names.

All 91 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Independent replay checked the original 67 events, reproduced all three paired Brier and log loss summaries and matched all prior fields at the same clock. Comparing the earlier NFL weekly revision confirmed the new grades. Every eligible seven-day card opened and returned correctly at all three widths. Axe-core found no violations in the tested expanded audits and matchup views.

Recheck the outstanding archive entry against the weekly report and watch for corrections and newly completed games. Next, link unverified frozen games to the corresponding weekly result gap by exact identity, keeping schedule changes and missing listings distinct.

## Exact weekly evidence for unverified games · December 14, 2026

Private football reviews now show which source needs checking for an unverified frozen game. Review gap opens the matching weekly record from Performance, grade changes and Data health. Closing the dialog preserves filters and keyboard focus. Weekly gap rows include searchable event IDs. Both comparisons reject inconsistent gap IDs and retain support for older reviews.

The refreshed archive still lacks the outstanding NFL score. Same-clock replay matched every prior field in both leagues, including all 67 original events, exclusions and grades. Every new gap ID matched the weekly index. The model and grading rules are unchanged.

All 91 unit and release tests passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. At all three widths, comparisons with a parent build on the same inputs showed no weekly or frozen changes. Axe-core found no violations in the tested expanded NFL audit, filtered gap list and dialog.

Recheck the outstanding score and any corrections when new source evidence arrives. Next, show the original and current weekly teams and kickoff side by side for changed frozen schedules. Keep missing listings distinct and never transfer a grade across a changed matchup.

## Changed frozen matchups · December 14, 2026

Performance now compares the original teams and kickoff with the current weekly listing and identifies changes in team order, opponents or time. Searches include replacement codes and the specific change. The earlier-review comparison catches a second move even if both files exclude the same game for the same reason. A withdrawal keeps its own label and count. Missing listings cannot open a comparison.

The refreshed NFL archive still lacks one outstanding score. Same-clock private replay matched all prior football fields and checked the 67 frozen identities against the weekly index. No frozen game had a schedule change in this refresh. Synthetic cases exercised the changes without altering any model, grade or exclusion.

All 92 unit and release checks passed, including public-file safety. All six Chromium suites passed at 360, 768 and 1280 pixels. Parent and current reviews built from the same inputs showed zero weekly and frozen changes. Axe-core found no violations in the tested filtered audit and schedule dialogs at those widths.

Reconcile the outstanding score when both sources can confirm it. Next, check for a board timestamp moving backward between private reviews, independent of weekly timestamps and the age of the HTML build.

## Independent football source updates · December 14, 2026

Data health compares the board, ratings and NFL injury report timestamps across private reviews. It flags updates that moved backward separately from board and injury report ages at build time. Each changed weekly event shows whether the same week's report time advanced, stayed the same or moved backward when both timestamps are available. No source clock changes a grade or adds a game to the change count.

The parent missed a synthetic board rollback with zero changed events. The updated comparison caught it in both leagues. All 92 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Axe-core found no violations in the tested expanded comparisons. Two builds from the same inputs showed matching source times and zero weekly or frozen changes.

Same-clock replay preserved all fields for both leagues and all 67 original games. The refreshed archive still lacks one NFL score. Recheck it when new evidence arrives. Next, compare board coverage for unchanged weekly matchups in the overlap of two seven-day windows, separating lost coverage from games that simply left the window.

## Board coverage and archive reconciliation · December 14, 2026

Data health now tracks board matches gained or lost across the overlap of two seven-day windows. The comparison checks unchanged weekly identities, separates schedule-only visibility from board matches and excludes elapsed games. Synthetic cases caught two losses and a gain with zero weekly event changes. Legacy reviews without coverage IDs remain usable for weekly changes.

The new archive supplied the outstanding NFL score. Replaying the prior archive against the same weekly inputs verified one new grade and no withdrawals or winner reversals. The original sample now has 13 graded NFL games, 17 pending NFL games and 37 pending college games. This remains a partial sample. Independent checks matched the original identities, kickoff times, post-kickoff weekly scores and unique original archive entries for every grade. All three paired Brier and log loss summaries reproduced. The models, exclusions and grading rules are unchanged.

All 92 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Axe-core found no violations in the tested expanded comparison. Same-clock replay matched every prior field in both leagues. Comparing the private builds confirmed no board gains or losses on unchanged weekly matchups.

Watch for later finals and corrections. Next, distinguish a board-only college matchup gaining a weekly listing from a genuinely new matchup, and verify ordered teams and kickoff before treating the listing as confirmation.

## College board-only transitions · December 14, 2026

Data health now distinguishes weekly confirmation of a college board-only matchup from a new listing. The reverse transition, conflicts and unresolved identities have separate labels. Researchers can combine listing and week filters. The comparison uses the full timed board without changing the seven-day denominator.

Replaying a prior college index against the same board reproduced the split between earlier board-only matchups, other added listings and changes to existing weekly events. An independent check against the source files matched every confirmation by ID, ordered codes and kickoff. One updated weekly final outside the frozen sample remains excluded because its archive identity is ambiguous.

All 92 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Axe-core found no violations in the tested filtered college comparisons. Same-clock replay preserved all normalized football fields. All 67 original events remain in the sample with 13 graded and 54 pending. No changes to models, exclusions or adverse results.

Watch for additional finals and corrections. Next, show the current verification reason for newly unverified weekly results in the change table. Keep ambiguous archive entries excluded and withhold unverified score values.

## Verification reasons for changed weekly finals · December 14, 2026

Data health now counts changed games that currently have an unverified final. Combine reason, week and listing filters, then open a reason for the archive status and next check. Only a matching current gap can supply the explanation. Older gaps without IDs fall back to Reason unavailable. Score values stay hidden.

Replaying the earlier college index against the same board isolated one changed final with ambiguous identity. An independent archive check confirmed repeated membership for that ID. It remains excluded. Same-clock comparison against the previous build preserved all normalized football data, including adverse results and exclusions. The original 67 games remain at 13 graded and 54 pending.

All 92 unit and release checks passed, including public-file safety. All six Chromium suites passed at 360, 768 and 1280 pixels. Keyboard expansion worked at each width and axe-core found no violations in the tested filtered college comparison with the reason open.

A unique original archive match and agreeing final are still required for verification. Watch for new finals and corrections. Next, distinguish recovered verification from first-time verified results in weekly comparisons and retain the separate frozen grade audit.

## Weekly verification gains and losses · December 14, 2026

Data health now reconciles verified weekly totals and filters gains, losses and score changes. Unchanged matchups distinguish a final that previously lacked confirmation from a game with no prior score. New, revised and unresolved listings stay separate. Kickoff changes show exact UTC times.

A private replay of the earlier college index matched every gain to a prior listing without a final and independently confirmed each against a unique original archive entry. The ambiguous final remains excluded. All 37 frozen college games gained weekly listings in that comparison and stayed pending. The later board revision alone changed no normalized football fields. Same-clock replay against the previous build preserved the original 67 games, 13 graded and 54 pending, including exclusions and adverse evidence.

All 92 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Keyboard filtering worked at each width and axe-core reported no violations in the tested filtered college comparisons.

Watch for new finals and archive corrections. Next, let researchers isolate verified results that followed an overdue score and distinguish them from games still inside the six-hour window at the earlier review. Retain the exact matchup checks.

## Earlier review timing and frozen kickoff changes · December 14, 2026

Data health now separates verified results that previously lacked a score by the earlier review time. Open the timing to compare kickoff, build and weekly file timestamps. The overdue comparison also excludes unresolved identities from matched results. Performance distinguishes passing scheduled kickoff from becoming overdue when both files lack a score.

A private college replay independently matched all timing groups against weekly files and unique archive entries. An overdue review included a weekly file from before kickoff. The ambiguous archive entry remains excluded. Replaying the same inputs at the same instant preserved normalized football data, models, exclusions and adverse results.

At 8:16 p.m. Eastern the original 67 games included 13 graded, 53 pending and one unverified. Across scheduled kickoff one NFL game moved from Pending to Unverified with unchanged weekly data. Its weekly file predated kickoff and the score was not overdue. No grade was added, withdrawn or reversed.

All 92 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Keyboard checks passed and axe-core reported no violations in the tested college comparisons with timing details open.

Watch for a post-kickoff weekly update and matching original archive evidence. Next, separate outstanding overdue games whose latest weekly file predates kickoff from those with a later update still missing the score, with a filter for each in Data health.

## Outstanding scores by weekly file time · December 14, 2026

Data health now separates overdue games by whether the weekly file was generated before, at or after scheduled kickoff. The post-kickoff filters distinguish files from the first six hours and later updates. Expand a row for exact timestamps in Data health or team histories.

The 8:55 p.m. Eastern review contained no overdue games. The frozen 67 still included 13 graded, 53 pending and one unverified. The unresolved NFL game’s weekly file predated kickoff. Replaying the same inputs and clock against the parent reproduced all normalized fields, including exclusions and adverse results. No model or grade changed.

All 92 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Older private files produced 13 overdue NFL games and one overdue college game, all with pre-kickoff updates. Filtered IDs matched independent weekly file checks at each width. Axe-core found no violations in the tested expanded result panels. Synthetic games covered the remaining timing boundaries.

Watch for a post-kickoff weekly update and matching original archive evidence. Next, let researchers isolate games still overdue across two reviews despite a newer weekly report. Separate unchanged and older timestamps and exclude revised matchups from that comparison.

## Scores still overdue across weekly updates · December 14, 2026

Data health now groups games that stayed overdue by newer, unchanged, older or unavailable weekly file times. Open the comparison for exact UTC timestamps and each file’s timing relative to kickoff. Revised listings and unresolved teams stay separate.

A private replay of two historical NFL week files matched 13 still-overdue games independently. Both files predated their kickoffs. Repeating the later file moved all 13 into the unchanged timestamp group. These were historical inputs, separate from the current review.

The 10:01 p.m. Eastern refresh had no overdue games. The frozen 67 retained 13 graded, 53 pending and one unverified. The unresolved NFL game’s weekly file still predated kickoff. Parent and current builds produced identical normalized data at the same instant, including exclusions, grades and adverse results.

All 92 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Axe-core found no violations in the tested expanded delay panel at those widths.

Watch for an updated weekly score and matching original archive evidence. Next, flag weekly listing or result changes that arrive with an unchanged or older file timestamp, separately from clock-only changes. Keep the comparison independent of scoring.

## Weekly changes without a newer timestamp · December 14, 2026

Data health now flags changed listings and scores in shared weeks with unchanged or older file times. The week table shows exact UTC times. Moved events count once overall and can be filtered by the warning in either week. Archive verification alone cannot trigger the warning.

A controlled replay reversed two historical NFL week files. All 13 changed IDs matched the independent schedule and score availability check. Only the reversed comparison flagged them. The test simulated a source rollback.

At 10:50 p.m. Eastern the original 67 games still included 13 graded, 53 pending and one unverified. The NFL game’s weekly file predated kickoff. Parent and current builds produced identical normalized data at the same clock time, preserving exclusions, grades and adverse evidence.

All 92 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Axe-core found no violations in the tested weekly comparison with warnings selected at those widths.

Watch for a post-kickoff weekly score and matching original archive evidence. Next, identify which weekly changes concern the frozen cohort and distinguish exact matchups from revised listings. Keep original grades and the separate Performance comparison intact.

## Frozen games in weekly changes · December 14, 2026

Data health now links changed weekly IDs to the current review’s frozen roster. Researchers can filter exact, revised and missing matchups, compare each listing with the original and open the existing schedule or result evidence. Invalid local rosters suppress links. Imported forecast panels cannot supply grades to this view.

A controlled private replay of earlier NFL and college schedules independently matched 13 changed NFL games and 37 added college listings to the original team order and kickoff. All 37 college games remained pending. At 11:53 p.m. Eastern the original 67 games included 13 graded, 53 pending and one unverified. The unresolved NFL game’s weekly file still predated kickoff. Parent and current builds at the same instant produced identical normalized data, including the original exclusions and adverse results.

All 92 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. The expanded private weekly comparisons had no axe-core violations in either league at the tested widths.

Watch for an updated weekly score and corroborating original archive evidence. Next, make new grades, withdrawals and winner reversals individually searchable in Performance while preserving the full comparison totals and all exclusions.

## Searchable frozen grade changes · December 15, 2026

Performance now filters new grades, withdrawals, winner reversals and other changes. Search both reviews by team code, event ID, outcome or reason. Graded entries show the winning side from the checked weekly result. Filtering leaves the comparison summary and full evaluation intact.

In a controlled historical replay, all 13 newly graded NFL IDs and winning sides matched the original matchups, post-kickoff weekly results and unique original archive scores. All 37 added college listings remained pending. These were historical differences. At 12:55 a.m. Eastern the current 67 games still included 13 graded, 53 pending and one unverified. The unresolved NFL game’s weekly file predated kickoff. A same-clock parent replay matched every normalized field, including exclusions and adverse evidence.

All 92 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Axe-core found no violations in the tested filtered comparisons for either league.

Watch for an updated weekly score and matching original archive evidence. Next, check the personal notebook’s cutoff, matchup and backup comparisons for timestamps that differ by less than a millisecond. Keep personal estimates separate from the frozen cohort.

## Notebook cutoff and schedule precision · December 15, 2026

The private notebook now distinguishes estimates and kickoffs within one millisecond. A revised start prevents grading and reuse of a prior estimate in the editor. Exact UTC times explain differences in result checks and backups. Imports accept equivalent offsets and reject ambiguous or invalid timestamps before adding any entries.

All 92 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. In three browser time zones, UTC conversion matched Python for 1,000 synthetic timestamps and all 397 board starts in the review. Axe-core found no violations in the tested expanded notebook entries.

At 1:49 a.m. Eastern, the 67 frozen games still included 13 graded, 53 pending and one unverified. The unresolved NFL game’s weekly file predated kickoff. Replaying the parent at the same instant produced identical normalized fields across all four leagues, including exclusions and adverse evidence.

Watch for a post-kickoff weekly score and matching original archive evidence. Next, check the six-hour wind, 24-hour source freshness and seven-day injury report thresholds for the same loss of fractional precision. Preserve the existing inclusive and exclusive boundaries.

## Offline football score checks and source freshness · December 15, 2026

Private Data health now shows the next six-hour score check and lists weekly games that reached that point after the snapshot was built. The status line prompts a recheck. Device time cannot add an overdue result or change a grade. Wind, weekly files, board and schedule ages, NFL injury limits and mixed schedule ordering preserve fractional seconds.

At 2:57 a.m. Eastern, the 67 frozen games included 13 graded, 53 pending and one unverified. The unresolved NFL game became overdue at 2:15 a.m. Eastern. Its weekly file still predated kickoff. Replaying the same inputs one microsecond before and at the threshold confirmed the change from zero to one overdue with no new grade. The parent produced identical normalized fields across all four leagues at the same build time, including exclusions and adverse evidence.

All 92 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. In three browser time zones, 1,000 synthetic elapsed-hour calculations matched Python. The pre-threshold file showed the reminder when the clock advanced, while the rebuilt file counted the gap once. Axe-core found no violations in the expanded reminder in those checks.

Reconciliation still needs a post-kickoff weekly score and matching original archive evidence. Next, warn readers when the entire seven-day coverage window has elapsed while an offline review remains open. Preserve the original window, denominators and start filters.

## Expiring football coverage and later weekly starts · December 15, 2026

Private reviews now warn when the original seven-day coverage window expires. Matchups and Data health offer a shortcut for later weekly games now within seven days. The timing filter updates in place, preserves the original audit and returns keyboard focus to the filter if the selected game leaves the list.

All 92 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Independent UTC calculations matched the visible event IDs and alert counts in 72 checks across both leagues, 12 clock positions and three time zones. Axe-core found no violations in the tested status and later games panels.

At 3:51 a.m. Eastern, the parent and updated builds produced identical normalized data across all four leagues at the same instant. The 67 frozen games included 13 graded, 53 pending and one unverified. The archive recorded a score for the overdue NFL matchup, but its weekly file still predated kickoff. Leave it ungraded until a post-kickoff weekly result agrees with the original archive.

Next, compare two builds to identify unchanged weekly games that entered the newer seven-day window and show which matched the board, remained schedule-only or were withheld. Keep them separate from changes to coverage in the overlapping window.

## Weekly games entering seven-day coverage · December 15, 2026

Data health now separates unchanged football matchups entering the newer seven-day window from gains and losses inside both windows. The comparison shows current coverage, exclusion reasons, exact kickoff and weekly file ages at each build. It excludes unresolved opponents and revised listings.

All 92 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. With identical private inputs and simulated build shifts of four, seven and ten days, independent checks matched every displayed entry ID and coverage category in both leagues. All six comparisons had zero weekly changes. Axe-core found no violations in the tested expanded entry panels.

At 4:58 a.m. Eastern, normalized fields matched the parent across all four leagues at the same build time. The original 67 games included 13 graded, 53 pending and one unverified. The overdue NFL matchup still requires a post-kickoff weekly result agreeing with the original archive. The weekly file predates kickoff.

Next, reconcile games from the earlier seven-day audit whose scheduled starts have passed by the newer build. Keep revised or missing listings separate from unchanged matchups with verified, unverified or missing results. Preserve the frozen grades.

## Following up earlier scheduled games · December 15, 2026

Data health checks earlier weekly starts against the newer build even if the weekly listing did not change. It separates verified results, unverified finals and missing scores from revised, missing or unresolved listings. Exact matches show both weekly file times relative to kickoff. A confirmed link to an unresolved frozen game opens the existing gap review.

All 92 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. A private replay from December 14 at 6 p.m. Eastern to December 15 at 5:59 a.m. Eastern found one eligible NFL start and no eligible college starts. The NFL event ID, file timing, gap dialog and keyboard focus return passed at all three widths. Axe-core reported no violations in the expanded panel.

Both weekly snapshots lacked the score and predated kickoff. The original archive had one matching entry with a score. The 67 frozen games still include 13 graded, 53 pending and one unverified. Normalized data matched the parent at the same build clock for all four leagues. The remaining game needs a matching post-kickoff weekly final.

Next, distinguish earlier college board-only starts from weekly starts after kickoff. Check later weekly evidence only for an exact ID, ordered team codes and kickoff. Keep absent or revised listings outside the weekly denominator and the frozen grades.

## College board-only starts after kickoff · December 15, 2026

Data health separately follows earlier college board-only games through their original kickoff, including starts beyond seven days. Only an exact weekly match can display result evidence. Missing, unresolved and conflicting listings stay visible without inheriting a score. The earlier weekly denominator and frozen grades are unchanged.

All 92 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. The current college review had no board-only games. A private replay using an older college index and three simulated clock positions matched independently checked event IDs and statuses for every eligible card. Axe-core found no violations in the expanded panels. Synthetic fixtures covered verified and unverified results.

At 6:56 a.m. Eastern, all normalized fields matched the parent at the same build time across four leagues. The 67 frozen games included 13 graded, 53 pending and one unverified. The unresolved NFL weekly file still predated kickoff. A matching post-kickoff weekly final is required before grading.

Next, check for changes to upcoming college board-only games when neither weekly index lists the event. Separate changed kickoffs and teams from missing cards without inferring cancellation or changing the weekly count.

## Upcoming college board-only changes · December 15, 2026

Data health now separates added, missing and revised upcoming college cards when neither weekly index lists the event. The comparison includes kickoffs beyond seven days and shows the direction of the board timestamp. Games that reached their earlier kickoff stay in the elapsed review.

All 93 unit and release checks passed, including public-file safety and the new check of the assembled season script. Six Chromium suites passed at 360, 768 and 1280 pixels. The current college build had no board-only games. In a separate private replay using a fixed older college index and two board revisions, all three changed IDs and reasons matched the source comparison with zero weekly changes. Keyboard expansion passed and axe-core found no violations in the expanded panel at all three widths.

At 7:59 a.m. Eastern, normalized data matched the parent at the same build time across all four leagues. The original 67 games still include 13 graded, 53 pending and one unverified. A matching post-kickoff NFL weekly final is still required. The archive score alone cannot resolve the gap.

Next, support exact event ID lookup across weekly changes and schedule follow-up tables. Keep existing reason filters and full comparison totals so reviewers can trace a single game without confusing similar IDs.

## Exact event lookup across football comparisons · December 15, 2026

Data health can now trace one full ID across weekly changes and seven follow-up tables. Keyboard users can jump to a matching table or its first active filter when the match is hidden. Clearing the ID retains local filters. The full weekly totals, source warnings and grades stay fixed.

All 93 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. A controlled private replay used the older frozen board and omitted the later injury report for the simulated pre-kickoff review. With zero weekly changes, the same unresolved NFL ID appeared in earlier starts and overdue games. The gap dialog, keyboard focus return and both navigation targets passed at all three widths. Axe-core found no violations in the comparison output.

At 8:58 a.m. Eastern, normalized data matched the parent at the same build time across all four leagues. The 67 frozen games include 13 graded, 53 pending and one unverified. The NFL weekly file still predates kickoff. A matching post-kickoff weekly final is required before grading.

Next, show how minimum score and sample limits narrow verified team histories in the Research lab. Keep the date cutoff fixed and show how filtered margins compare with the full eligible history, including adverse results.

## Team history filter impact · December 15, 2026

Research lab now shows how a minimum score and a recent-game limit change the number of games, losses and mean margin for each team. Show all through date keeps the teams, cutoff and saved filters. Recent results and later football matchup histories use the same comparison when the sample narrows.

All 93 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. An independent calculation checked 565 team histories across four leagues at a fixed date, including 1,505 displayed sample rows. Axe-core found no violations in the expanded Research lab article for one team per league at each width.

At 9:49 a.m. Eastern, all normalized data matched the parent at the same build clock. The 67 frozen games still include 13 graded, 53 pending and one unverified. The remaining NFL weekly file predates kickoff. A matching post-kickoff weekly final is required before grading.

Next, let researchers inspect the individual games left out by the minimum score and sample limit. Distinguish these from unresolved results and keep the same cutoff and team perspective.

## Reconciled NFL final and inspectable history exclusions · December 15, 2026

At 10:57 a.m. Eastern, a post-kickoff NFL weekly final matched the frozen matchup and a unique original archive entry by event ID, team order, kickoff and score. Replaying the prior weekly files against the same archive confirmed one new grade, no withdrawals and no winner reversals. The original 67 games now include 14 graded and 53 pending. No frozen game remains unverified. Both frozen hashes, all graded outcomes, Brier scores and log losses passed independent checks. Other historical verification gaps remain excluded.

Filter impact now lists the individual games removed by each filter, with losses visible and football result gaps kept separate. Independent checks matched 2,821 omitted team rows across 565 histories at a fixed cutoff. These are team perspectives and can include the same game twice. All four leagues’ normalized data matched the parent at the same clock.

All 93 unit and release checks passed, including public-file safety. Six Chromium suites and the private weekly and frozen grade comparisons passed at 360, 768 and 1280 pixels. Axe-core found no violations in the expanded Research lab article for one team per league at each width.

Next, distinguish kickoff discrepancies from team mismatches in historical archive conflicts. Keep disputed scores hidden and excluded. Future frozen grades still require matching weekly and original archive evidence.

## Historical archive matchup discrepancies · December 15, 2026

Data health now separates kickoff differences, team code differences, both and incomplete matchups under Archive status. Expand a mismatch to inspect team order and both kickoff times in Eastern time and exact UTC. Team history gaps, changed weekly finals and linked frozen gap dialogs share the comparison. Earlier uploads cannot supply this evidence.

At 11:52 a.m. Eastern, independent checks of the weekly files and original archive found two NFL and three college conflicts. All five had matching team order and different kickoffs. All remain excluded and their scores stay hidden. The original 67 games still include 14 graded and 53 pending. Both frozen hashes matched. Removing only the new gap schedule details reproduced all normalized fields from the parent at the same clock across four leagues.

All 95 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Private replay matched the five IDs and both timestamps at each width. Axe-core found no violations in either expanded result gap panel. An older build with identical football inputs produced no false weekly or archive status changes.

Next, distinguish a revised archive matchup from an unchanged conflict across two reviews when the weekly identity stays fixed. Preserve the original exclusion and treat missing detail in older files as unavailable evidence.

## Persistent archive conflicts · December 15, 2026

Data health now compares archive schedules when both reviews flag the same weekly matchup as conflicting. Exact event lookup and reason filters separate revised schedules, unchanged conflicts and unavailable evidence. The earlier review cannot supply a score or change a grade.

All 95 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. At each width, two NFL and three college conflicts matched the original archive and weekly files by ID and displayed time. All five were unchanged across the private replay. Removing earlier matchup details made all five unavailable. Synthetic tests exercised actual revisions. Axe-core found no violations in the expanded comparison in either replay.

At 12:49 p.m. Eastern, normalized data matched the parent at the same clock across four leagues. Both original snapshot hashes matched. The 67 frozen games still include 14 graded and 53 pending. All 16 NFL and 11 college starts in the seven-day weekly audit matched the board. This check covers the supplied listings only.

Next, distinguish an absent weekly archive file from a missing event in the available archive when investigating historical verification gaps. Check how archive weeks map to weekly listings before assigning a cause. Keep uncertain cases excluded.

## Missing archive IDs by week · December 15, 2026

Data health now separates missing IDs by same-week file availability, reconstructed-only files and uncertain mappings. Team history and linked gap reviews share the labels. When a college ID appeared in different weeks across sources, both weeks were treated as uncertain for missing IDs. No grade depends on this classification.

At 1:58 p.m. Eastern, an independent file inventory and season-wide ID lookup confirmed the labels. Of 81 NFL gaps with no archive entry, 79 had no same-week file and two had a file present. Of 127 college gaps with no entry, 122 had reconstructed-only files, one had a file with original records and four had uncertain week alignment. All remain excluded. These counts describe supplied files only.

Removing only archiveWeek reproduced the parent’s normalized data across all four leagues at the same clock. Both frozen hashes matched, with 14 graded and 53 pending among the original 67. All 16 NFL and 12 college weekly starts in the seven-day check matched the board. All 100 unit and release checks passed including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Axe-core found no violations in the expanded result gaps for either league at those widths.

Next, expose which archive and weekly week numbers disagree for exact event IDs in Data health. Keep that schedule evidence separate from grades, avoid inferring a reschedule and distinguish duplicate identities from unique links.

## Cross-week football archive IDs · December 15, 2026

Data health shows every archive occurrence for weekly IDs that appear in another week. Reviewers can open uncertain gaps for the affected weeks by keyboard. The comparison contains no scores and does not infer a reschedule.

At 2:52 p.m. Eastern, independent grouping of the supplied weekly and archive files found one college week 11 ID in both week 11 and week 12 archives. It remains excluded as ambiguous. The week 12 shortcut opened four other missing IDs with uncertain mappings. No NFL ID crossed weeks. The seven-day board matched all 16 NFL and 12 college starts in the supplied weekly listings. Both frozen hashes matched and the original 67 games retained 14 grades and 53 pending.

Removing only archiveWeekDifferences reproduced the parent’s normalized fields in all four leagues at the same clock. All 102 unit and release checks passed including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Axe-core found no violations in the expanded week comparison and result gaps at those widths.

Next, compare kickoff and team order for duplicate archive occurrences against the weekly schedule. Keep every duplicate excluded, hide scores and mark incomplete evidence explicitly.

## Duplicate archive schedules · December 15, 2026

Data health now compares every occurrence of a repeated archive ID with the weekly listing, including repeats in the same file. Kickoff and team order are checked independently. The table omits scores and forecast fields.

At 3:52 p.m. Eastern, independent grouping confirmed two college IDs with four entries and no linked NFL duplicates. Both entries spanning weeks 11 and 12 matched the weekly schedule. For the second ID, both week 14 entries matched the weekly kickoff. The original reversed team order and the reconstructed entry matched it. Both IDs remain excluded as ambiguous.

Removing only archiveDuplicates reproduced the parent’s normalized data across all four leagues at the same clock. Both frozen hashes matched. The original cohort retained 14 graded and 53 pending games. All 16 NFL and 12 college starts supplied for the seven-day window matched the board. Keyboard checks passed and axe-core found no violations in the expanded comparison at 360, 768 and 1280 pixels.

All 103 unit and release checks passed, including public-file safety. Six Chromium suites passed at all three widths. The weekly suite initially hit a refresh error after swapping in a smaller synthetic schedule. Reproduced in both leagues, then isolated the comparison controls from stale fixture labels and checked the refresh explicitly.

Next, connect ambiguous results directly to their duplicate schedule evidence by exact event ID. Preserve filters and keyboard focus on return. Keep missing or non-unique links unavailable.

## Direct review of ambiguous football results · December 15, 2026

Compare duplicates now opens only the selected event’s schedule entries. The link requires one exact group, weekly listing and ambiguous gap, with matching weekly week number, team order, kickoff and result status. Closing the dialog keeps filters and returns keyboard focus to the trigger. Scores and model inputs stay outside this comparison.

At 4:47 p.m. Eastern, an independent count of the supplied archive files confirmed two college IDs with four entries and no linked NFL duplicates. Both college IDs remained excluded. Keyboard checks opened both dialogs from filtered results at 360, 768 and 1280 pixels. All displayed team orders and exact UTC kickoffs matched the evidence. Axe-core reported no violations in those dialogs. Both mapped team histories retained their research filters on mobile.

Normalized data matched the parent at the same clock across four leagues. Both frozen hashes matched. The original 67 games retained 14 grades and 53 pending. All 16 NFL and 12 college starts supplied for the seven-day window matched the board.

All 103 unit and release checks passed, including public-file safety. Six Chromium suites passed at all three widths. Two earlier season runs timed out at the existing 3.5-second limit during page load and a week filter reset. The full rerun passed without changing that limit.

Next, profile large football result lists during filtering and reset. Check the cost of repeated schedule lookups and table rendering before changing the interface. Preserve full counts, exclusions and keyboard navigation.

## Large football result filters · December 15, 2026

The private review now reuses Eastern date and time formatters. Searches that keep exactly the same ordered games preserve the result table and open details. Different games with equal counts still replace the table.

In local Chromium at 360 pixels, two 520-game synthetic runs per build measured median resets from week 2 to all games at 556 and 577 ms on the parent and 122 and 189 ms after the change. Each median covers five measured resets after one warmup, including layout. Repeating the unchanged selection took at most 0.1 ms by the same median measure on the revised build. Device load affects timing. These observations do not establish a production latency target.

At 5:58 p.m. Eastern, all four normalized leagues matched the parent at the same clock. Both frozen hashes matched, with 14 graded and 53 ungraded among the original 67 games. All 16 NFL and 12 college starts in the supplied seven-day listings matched the board. Independent checks of every week filter and reset preserved IDs, order and Eastern kickoff text for 83 NFL and 520 college gaps. Axe-core found no violations in the tested filtered panels at 360, 768 and 1280 pixels.

All 103 unit and release checks passed including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. The new synthetic case failed against the parent on unnecessary table replacement and passed on this revision. It also checks both daylight saving transitions and equal-count week changes.

Next, add a single keyboard-accessible reset for the result filters. Restore the full list and count without closing Data health or clearing the weekly comparison.

## Clear football result filters · December 15, 2026

Data health shows the number of active result filters even when every row matches. Clear result filters restores all unverified finals and overdue starts while keeping the weekly comparison open. Week shortcuts use the same defaults. Enter and Space leave focus on the button so Tab reaches the table.

At 6:56 p.m. Eastern, normalized data matched the parent at the same clock for all four leagues. Both frozen hashes matched. The original 67 games retained 14 grades and 53 ungraded. All 16 NFL and 12 college starts in the supplied seven-day listings matched the board.

With an earlier private review loaded, clearing a zero-match search and combined filters restored 83 NFL and 520 college gaps in the original order. Both leagues retained the comparison, notes and grades at 360, 768 and 1280 pixels. Axe-core found no violations in the expanded result panels at those widths.

All 103 unit and release checks passed, including public-file safety. Six Chromium suites passed at all three widths. The context and season suites each hit a 3.5-second timeout opening 520 rows during concurrent runs. Both passed sequentially with the same timeout.

Next, measure the cost of opening the full college gap table under load. Check whether rendering only the first visible rows initially can preserve complete search, accessible counts and keyboard access to every entry before changing the presentation.

## Large football result reviews · December 15, 2026

Data health now opens the first 50 matching unverified finals and overdue games. Result range offers every subsequent group and Show all. Filters search the entire list. A pasted Event label finds the exact ID, while a partial ID can find multiple games. Changing ranges leaves the filters in place. Clear result filters returns to the first range.

At 8:02 p.m. Eastern, all four normalized leagues matched the parent at the same clock. Both frozen hashes matched. The 67 original games retained 14 grades and 53 ungraded. The supplied seven-day listings matched the board for 16 NFL and 12 college starts. This checks agreement between snapshots and cannot establish live coverage.

At 360, 768 and 1280 pixels, the ranges and Show all reproduced the original 83 NFL and 520 college gaps in order. Exact lookup returned the matching row for every ID. League data and notebook contents stayed unchanged. Axe-core found no violations in the expanded result panels.

On a local 360-pixel synthetic review with 520 games, median opening times were 59.6 and 17.6 ms for 50 initial rows versus 408.4 and 391.7 ms for all 520 in the parent. Each median used five runs after warmup. Build order was reversed for the second comparison. These timings depend on the machine and load. Show all still renders every match.

All 103 unit and release tests passed, including public-file safety. Six Chromium suites passed at all three widths for the range change. The context and season suites passed again with exact ID search. One concurrent context run timed out during page load and passed alone with the same 3.5-second timeout.

Next, align the full frozen forecast table with exact ID search in the comparison and result lists. Check overlapping IDs, revised schedules and excluded games without changing the graded sample. Additional grades still require verified outcomes.

## Exact frozen forecast lookup and overdue scores · December 15, 2026

Performance accepts the same Event label as result gaps and grade changes. An exact search checks the full league sample first. It distinguishes a hidden game from an unknown ID. Clearing the four filters keeps the query and keyboard focus. The status selector can isolate games that still lacked scores six hours after scheduled kickoff. Games without weekly listings stay separate.

At 8:59 p.m. Eastern, all four normalized leagues matched the parent at the same clock. Both frozen hashes matched. The original 67 games retained 14 grades and 53 ungraded. The 83 NFL and 520 college result gaps remained unchanged. Neither league had an overdue score in this replay, so overdue filtering used synthetic cases.

The supplied seven-day listings matched board IDs, team order and kickoff for 16 NFL and 13 college games. Both boards and all corresponding weekly files were within 24 hours of the build. Applying the previous review’s clock to the same listings gave 12 college starts. One kickoff entered the window. These checks establish agreement within the snapshots only.

At 360, 768 and 1280 pixels, all 67 exact lookups matched the original rows. Clearing the search restored their order without changing league or notebook data. Axe-core found no violations in the expanded frozen tables.

All 103 unit and release checks passed, including public-file safety. Six Chromium suites passed at all three widths. The weekly suite initially failed when a periodic age refresh ran during a synthetic snapshot swap. Reproduced the failure with an explicit refresh, supplied the missing schedule fields in the active fixtures and ran the refresh on every replacement. The full weekly suite then passed.

Next, identify pending frozen games whose weekly listing needs rechecking as a private review ages. Distinguish a stale file from an absent listing and keep historical grades fixed. New grades require verified outcomes.

## Pending forecast reminders and disposition correction · December 15, 2026

The private Performance view counts pending games needing a newer review. Recheck pending games filters for missing weekly listings, weekly files over 24 hours old and scheduled kickoffs reached on this device. Multiple reasons count once. Search and keyboard focus survive clock updates. The original status and reason at build remain visible.

Correction to the four entries from 5:58 through 8:59 p.m. Eastern today. The 53 ungraded games were incorrectly described as pending. Checking the frozen kickoffs against those clocks and the current weekly listings gives 52 pending and one unverified at each clock. The season suite now counts the displayed dispositions separately and checks them against the audit.

At 10 p.m. Eastern the original 67 games included 14 graded, 51 pending and two unverified. Both unverified college games had weekly files from before kickoff and no archive score. Neither earned a grade. Both frozen hashes matched and all four normalized leagues matched the parent at the same clock, including exclusions and adverse results.

The seven-day weekly listings matched board IDs, team order and kickoffs for 16 NFL and 12 college games. Both boards and all corresponding weekly files were within 24 hours of the build. These checks cover the supplied snapshots only.

All 104 unit and release checks passed, including public-file safety. Six Chromium suites passed at 360, 768 and 1280 pixels. Independent pending ID lists matched at build time and after 12, 24, 48 and 168 simulated hours in both leagues. No pending games needed rechecking at build time. All 51 did after 24 simulated hours. Grades and notes stayed fixed. Axe-core found no violations in the expanded frozen tables at those widths.

Next, check the two unverified college games against newer weekly files and original archive records. Require matching identity, scheduled kickoff and verified final evidence before grading. While evidence is missing, make it easier to identify which unresolved frozen listings still rely on a pre-kickoff weekly file.

## Weekly file timing for unverified forecasts · December 15, 2026

Performance now filters unverified games by weekly file timing. Before, at and after kickoff are distinct. Missing listings, unavailable timestamps and files dated after the review build stay separate. Expand the weekly update to compare exact UTC times for the scheduled start, file and review. The filter combines with existing searches, overdue flags and archive status.

At 10:57 p.m. Eastern, the 67 frozen games included 14 graded, 51 pending and two unverified. Both college games still had pre-kickoff weekly files and no score in their unique original archive entries. Both need post-kickoff weekly finals and matching archive scores. All 14 graded games matched the frozen ID, team order, kickoff, post-kickoff weekly score and original archive score. Both frozen hashes matched. Same-clock normalized data matched the parent in all four leagues, including exclusions and adverse results.

All 16 NFL and 12 college starts in the supplied seven-day window matched board IDs, team order and kickoff. Both boards and the corresponding weekly files were within 24 hours of the build. These checks concern the supplied snapshots only.

Keyboard selection returned both unverified IDs in order. All six UTC timestamps matched the underlying review at 360, 768 and 1280 pixels. Axe-core found no violations in the expanded frozen tables at those widths. The filter was absent in the NFL view. Synthetic coverage included one microsecond either side of kickoff, equal instants with different offsets, a missing listing, a future update and a revised schedule.

All 104 unit and release checks passed, including public-file safety. Six Chromium suites passed at all three widths. The football source heads were unchanged at the final recheck.

Next, check for matching post-kickoff evidence for the two outstanding games. When comparing two reviews, distinguish updates to the weekly file for a still-unverified frozen game from changes in its grade or matchup. Keep timing-only differences outside the grade change count.

## Weekly updates across frozen reviews · December 15, 2026

The private Performance comparison now shows newer, unchanged and older weekly timestamps for games still unverified on the same weekly matchup. Expand a game to check kickoff and both file times in UTC. Timing alone leaves the changed-game and grade counts untouched.

At 11:55 p.m. Eastern, 14 of the original 67 games were graded, 51 pending and two unverified. Both college games matched their frozen and weekly listings and unique original archive entries. The weekly files predated kickoff and both archive scores were absent. Replaying the same inputs at 10:57 and 11:55 p.m. showed one score becoming overdue, two unchanged timestamps and zero grade changes.

All 16 NFL and 12 college starts in the supplied seven-day window matched. Both boards and the weekly files covering those starts were within 24 hours of the review. Both frozen hashes matched. Normalized data for all four leagues matched the parent at the same build time, preserving exclusions and adverse results.

At 360, 768 and 1280 pixels, both college IDs and their exact timestamps matched the source records. The list was absent for the NFL. Only the overdue game had a matching current gap. Escape returned focus to its button and retained the timestamp filter. Axe-core found no violations in the expanded comparison or gap dialog. League data and notebook entries stayed unchanged.

All 104 unit and release checks passed, including public-file safety. Six Chromium suites passed at all three widths. The five source heads were unchanged at recheck.

Next, recheck the two games for post-kickoff weekly finals and matching original archive scores. For games still awaiting confirmation, distinguish a newly reported weekly final from a missing or withdrawn score across reviews, even when neither review can award a grade.

## Unverified finals across frozen reviews · December 16, 2026

Performance now counts and filters weekly finals added or removed for the same game still unverified in both reviews. Both weekly statuses are searchable. The timestamp direction helps identify an older file that omits a previously reported final. The timing list also distinguishes games still missing a score from finals still awaiting confirmation.

A synthetic comparison previously missed a final when the file time and reason stayed unchanged. It now identifies the added final, a removed final in an older file and a separate overdue score. A week change stayed outside the final counts. None of these changes affected grades.

At 12:51 a.m. Eastern, all 16 NFL and 12 college starts in the supplied seven-day window matched the boards. The boards and weekly files covering those starts were less than 16 hours old. Both frozen hashes matched. All 67 audit rows matched the previous review replay despite a newer NFL board. The 14 graded games matched their weekly finals and original archive scores. Another 51 remained pending. Both unverified college games had pre-kickoff weekly files and no original archive score. One was overdue.

All four leagues matched the parent at the same build time, including exclusions and adverse results. At 360, 768 and 1280 pixels, the private comparison showed two unchanged missing scores and no grade changes. Axe-core found no violations in the expanded private and synthetic comparisons.

All 104 unit and release checks passed, including public-file safety. All six Chromium suites passed at the three widths. The five source heads were unchanged at recheck.

Next, recheck both outstanding games for post-kickoff weekly finals and matching original archive scores. Flag weekly result changes that arrive with an unchanged or older file timestamp so reviewers can find them without inspecting every row. Keep those warnings separate from grades.

## Frozen result freshness warnings · December 16, 2026

Performance now lists weekly result changes with an unchanged or older file timestamp. Reviewers can filter by timestamp direction and expand the exact UTC times. A correction that preserves the winner can trigger a warning without changing a grade or the frozen audit count.

Synthetic corrections with the same winner produced two warnings and zero frozen changes. The comparison caught the identical timestamp and the one-microsecond rollback. A one-microsecond advance produced no warning. Grade changes remained separate, and a change in archive verification alone produced no warning.

At 1:53 a.m. Eastern, all 16 NFL and 12 college starts in the supplied seven-day window matched. Both boards and the weekly files covering those starts were less than 17 hours old. Both frozen hashes matched. All 67 audit rows and both weekly result lists matched the preceding review replay. The 14 graded games agreed with the weekly finals and original archive scores. Another 51 remained pending. Both unverified college games still had pre-kickoff weekly files and no original archive scores. One was overdue.

The private comparison showed no result warnings. All four leagues matched the parent at the same build time, preserving exclusions and adverse results. Axe-core found no violations in the private comparisons or the expanded synthetic warning panel at 360, 768 and 1280 pixels.

All 104 unit and release checks passed, including public-file safety. Six Chromium suites passed at all three widths. All five source heads were unchanged at recheck.

Next, check both outstanding games for post-kickoff weekly finals and matching original archive scores. While waiting for those sources, support exact event lookup in the saved research notebook alongside its result filter so reviewers can trace a game without changing the overall score.

## Saved notebook search · December 16, 2026

The private notebook shows event IDs and supports team, partial ID and exact Event searches alongside the result filter. An exact search explains whether the filter hid a game or the current league and season have no matching entry. Clearing either control keeps the other and returns keyboard focus to search. The filters survive a board redraw and reset across leagues.

Synthetic checks covered overlapping IDs, entries missing team names, inert markup, private note text, an unsaved draft and an adverse score. Filtering preserved the full Brier score and stored entries. The multipart backup test found entry 5,001 by ID and restored the full list after clearing search.

At 2:54 a.m. Eastern, all 16 NFL and 12 college starts in the supplied seven-day window matched. Both boards and the weekly files covering those starts were less than 18 hours old. All 67 frozen audit rows and both weekly result lists matched the previous review replay. Both frozen hashes matched. The 14 graded games agreed with their weekly finals and original archive scores. Another 51 remained pending. Both unverified college games had pre-kickoff weekly files and no original archive score. One was overdue.

Normalized data for all four leagues matched the parent at the same build time, including exclusions and adverse results.

At 360, 768 and 1280 pixels, each of the 67 football IDs and six basketball samples matched one synthetic saved entry in an isolated private replay. Notes, league data and local storage stayed unchanged. Axe-core found no violations in the tested notebook panel. Six Chromium suites and all 104 unit and release checks passed, including public-file safety. All five source heads were unchanged at recheck.

Next, recheck both outstanding games for post-kickoff weekly finals and matching original archive scores. For saved football estimates with missing results, make it possible to inspect matching weekly evidence without losing the notebook search or editing the estimate.

## Weekly evidence for saved football estimates · December 16, 2026

The notebook now opens matching weekly evidence for ungraded football estimates. It distinguishes a missing score in the first six hours, an overdue score and an unverified final. The dialog shows exact UTC times, file age, archive status and the next check. Closing it returns focus without saving the draft or clearing filters.

At 3:50 a.m. Eastern, all 16 NFL and 12 college starts in the supplied seven-day window matched. The boards and weekly files covering those starts were less than 19 hours old. Both frozen hashes matched. The 14 graded games agreed with the weekly finals and original archive scores. Another 51 remained pending. Both unverified college games were overdue. One crossed six hours since the previous review without a new source file. Both weekly files predated kickoff and neither original archive entry contained a score.

All four leagues matched the parent at the same build time, preserving exclusions and adverse results. Synthetic checks covered the six-hour boundary, a one-microsecond difference, equivalent offsets, a one-nanosecond mismatch and duplicate or inconsistent records.

With synthetic estimates in memory, the private replay linked all 83 NFL and 395 college gaps with confirmed team mappings. It omitted the 127 college gaps without a mapping. The notebook awarded no grades. At 360, 768 and 1280 pixels, representative dialogs matched source times, including both overdue games. Axe-core found no violations in the tested notebook and dialogs. All six Chromium suites and 104 unit and release checks passed, including public-file safety. The five source heads were unchanged at recheck.

Next, check for post-kickoff weekly finals and matching original archive scores for both outstanding games. For saved estimates excluded after a schedule change, show the saved and revised matchup side by side while preserving the original estimate and cutoff.

## Compare saved and revised matchups · December 16, 2026

The notebook now compares the saved matchup with the result or weekly listing that caused a schedule exclusion. It identifies team changes, reversals and earlier or later starts. Exact UTC times show whether an estimate preceded, matched or followed a revised start. The original probability, cutoff and grading rules remain unchanged.

Synthetic checks covered equivalent offsets, a one-nanosecond change, missing fields, a zero-percent estimate, an adverse result and a stale button. Escape returned focus to the same entry without clearing the search, result filter or unsaved draft.

At 4:58 a.m. Eastern, all 16 NFL and 12 college starts in the supplied seven-day window matched. Both boards and the weekly files covering those starts were less than 20 hours old. Both frozen hashes matched. All 14 graded games agreed with the weekly finals and original archive scores. Another 51 remained pending. Both overdue college games still had pre-kickoff weekly files and no original archive score. All four leagues matched the parent at the same build time, preserving exclusions and adverse results.

An isolated replay used 1,143 synthetic estimates with deliberately reversed teams and shifted starts across four leagues. All expected comparison IDs matched and none earned a grade. Eight sample dialogs per width showed the correct ordered teams and UTC starts. Axe-core found no violations in those dialogs at 360, 768 and 1280 pixels. All six Chromium suites and 104 unit and release checks passed, including public-file safety. The five source heads were unchanged at recheck.

Next, recheck the two outstanding games for matching weekly finals and original archive scores. In the seven-day coverage table, let reviewers isolate starts with weekly files over 24 hours old and distinguish them from starts without a weekly listing. Preserve the selection when returning from a matchup.

## Filter seven-day starts by weekly file age · December 16, 2026

In Data health, reviewers can isolate games with a weekly file over 24 hours old, a file within 24 hours or no weekly listing. Counts update offline. Returning from Matchups restores the selection and keyboard focus. When a game leaves the selected group, focus goes to the age filter.

At 6:01 a.m. Eastern the supplied seven-day schedule matched 16 of 16 NFL and 12 of 12 college starts by ID, team order and kickoff. Both boards and the weekly files covering those starts were under 21 hours old. Both frozen hashes matched. Of the original 67 games, all 14 grades agreed with weekly finals and original archive scores, 51 remained pending and two overdue college games still had pre-kickoff weekly files and no original archive score. All four leagues matched the parent at the same build time, including exclusions and adverse results.

Synthetic tests covered the exact 24-hour boundary, older and missing listings, combined filters, focus recovery and unchanged live counts. A separate 300-start fixture checked 16 ordered result sets and the control width at nine sizes from 320 to 1280 pixels. In the private review all 96 selections matched the expected IDs across two leagues, four clock times and three widths. Axe-core found no violations in the coverage panel at 360, 768 or 1280 pixels.

All six Chromium suites and 104 unit and release checks passed, including public-file safety. The five source heads were unchanged at recheck.

Next, recheck both overdue games for post-kickoff weekly finals and matching original archive scores. Extend weekly age filtering to later games moving within seven days, keeping the original coverage window and the timing filter independent.

## Weekly file ages for approaching games · December 16, 2026

The private review now flags how many starts moving within seven days rely on weekly files over 24 hours old. The later games list combines age with kickoff timing, week, date and search. Reviewers can clear all filters by keyboard. When a game leaves the current selection during a history comparison, focus returns to the filter that hid it.

At 6:53 a.m. Eastern all 16 NFL and 12 college starts in the original seven-day window matched the supplied board IDs, team order and kickoff times. Both boards and the corresponding weekly files were under 22 hours old. The later list contained 48 NFL and 33 college starts, all from files within 24 hours at build time.

Both frozen hashes matched. The 67 original games retained 14 grades confirmed against weekly finals and original archive scores, 51 pending and two overdue college games with pre-kickoff weekly files and no original archive score. All four normalized leagues matched the parent at the same clock, including exclusions and adverse evidence. The five source heads were unchanged at recheck.

Synthetic tests covered mixed file ages, simultaneous starts, the exact 24-hour boundary, a one-millisecond transition, shortcut resets and keyboard focus. All 360 timing and age selections matched the ordered IDs computed from weekly files across two leagues, five clock settings and three widths. Axe-core found no violations in the later games panel at 360, 768 and 1280 pixels. All six Chromium suites and 104 unit and release checks passed, including public-file safety.

Next, recheck the two outstanding games for matching post-kickoff weekly finals and original archive scores. In the frozen audit, let reviewers distinguish pending games that reached kickoff from those with stale files or missing listings. A game can have multiple reasons to recheck and must count only once in the overall total.

## Pending forecast reminders by reason · December 16, 2026

The frozen audit now filters pending games by reached kickoff, a weekly file over 24 hours old or no weekly listing. Each event counts once in the combined total. Individual counts and filtered rows update even when a second reminder leaves the total unchanged. Build reasons, exclusions, adverse outcomes and grades stay fixed.

All 240 selections matched independently calculated IDs and counts from the frozen schedules and weekly files across two leagues, ten clock settings and three widths. Synthetic checks covered overlapping reasons, missing listings, precise cutoffs, search, keyboard reset and focus after clock rollback. Axe-core found no violations in the expanded audit at 360, 768 and 1280 pixels. All six Chromium suites and 104 unit and release checks passed, including public-file safety.

The football board revision advanced during verification. All approved input hashes were unchanged. A 7:59 a.m. Eastern replay differed from the 7:57 review only in the recorded source revision and rolling window end. All four leagues matched the parent at the same clock. The supplied seven-day schedule matched 16 of 16 NFL and 12 of 12 college starts by ID, ordered teams and kickoff. Both boards and the weekly files covering those starts were under 23 hours old.

Both frozen hashes matched. All 14 grades agreed with weekly finals and original archive scores. All 51 pending games had weekly listings within 24 hours. The remaining two college games still had pre-kickoff files and no original archive score. Both remain unverified.

Next, recheck those two games for post-kickoff weekly finals and matching original archive scores. In Data health, identify six-hour score reminders that match the frozen sample by unique event ID, ordered teams and exact kickoff. Keep device reminders separate from overdue counts recorded at build time.

## Six-hour score reminders by frozen matchup · December 16, 2026

Data health now separates exact frozen matchups, revised listings and games outside the sample when a score check comes due after the build. It validates the current roster and weekly index before assigning labels. Failed validation leaves all weekly reminders available. The filter keeps its selection and keyboard focus as more games reach six hours.

At 8:49 a.m. Eastern the supplied seven-day schedule matched 16 of 16 NFL and 12 of 12 college starts by ID, team order and kickoff. Both boards and the weekly files covering those starts were within 24 hours. Both frozen hashes matched. The 67 games retained 14 grades confirmed against weekly finals and original archive scores, 51 pending and two overdue college games with pre-kickoff weekly files and no original archive score. All four normalized leagues matched the parent at the same time, preserving exclusions and adverse outcomes. All five source heads were unchanged at recheck.

Advancing a private copy through the last scheduled reminder produced 51 exact matches and 58 other weekly games. These were simulated reminders only. The 120 selections across two leagues, five clock settings and three widths matched the independently calculated ordered IDs. The underlying data and notes stayed unchanged. Synthetic tests covered a team reversal, a one-microsecond revision, simultaneous games, duplicate IDs in either source and clock rollback. Axe-core found no violations in the expanded reminder panel at 360, 768 and 1280 pixels. All six Chromium suites and 104 unit and release checks passed, including public-file safety.

Next, recheck both outstanding games for post-kickoff weekly finals and original archive scores. Extend frozen matchup filtering to the build-time result gaps so reviewers can isolate affected forecasts among historical gaps while retaining week, archive and timing filters.

## Frozen forecasts in weekly result gaps · December 16, 2026

Data health now filters build-time result gaps by exact frozen matchup, revised matchup or outside sample. Validation and matching cover the full season before pagination. The new filter works with timing, week, reason, archive and search. Missing or duplicate IDs leave gaps available without assigning a matchup group.

At 9:51 a.m. Eastern both previously overdue college games had post-kickoff weekly finals. Neither matching original archive entry contained a score. Both remain unverified and excluded from grading. Both frozen hashes matched. The original 67 retained 14 grades confirmed by both sources and 51 pending games alongside those two exclusions. All four normalized leagues matched the parent at the same build time, including adverse results.

All 16 NFL and 12 college starts in the supplied seven-day window matched ordered teams, event IDs and kickoffs. Both boards and the corresponding weekly files were within 24 hours. The board repository advanced during checks without changing any approved input file. The replay changed only the source revision and coverage window end.

The private check compared all 605 gap IDs with the frozen sources. Both exact matches were among 522 college gaps. All 83 NFL gaps were outside the sample. Ordered IDs, counts, combined filters and keyboard return passed at 360, 768 and 1280 pixels. Axe-core found no violations in the filtered result panel. Synthetic tests covered later pages, reversed teams, a one-microsecond change, duplicate IDs, legacy rows and reset. All six Chromium suites and 104 unit and release checks passed, including public-file safety.

Next, check for original archive scores matching both college finals. For revised matchups in the gaps table, let reviewers compare the weekly and frozen schedules directly while retaining the current search, filters and range. Keep these games excluded.

## Verify two college grades and compare revised schedules · December 16, 2026

Both previously missing original college archive scores now agree with post-kickoff weekly finals. Each game matched a unique original archive entry by ID, ordered teams and exact kickoff. The unchanged rules graded both. The original 67 games now have 16 verified grades and 51 pending. Both frozen hashes matched. All 16 grades agreed with both sources. Independent calculations reproduced the paired Brier scores and log losses without changing the models or exclusions.

At 10:59 a.m. Eastern all 16 NFL and 12 college starts in the supplied seven-day window matched by ID, team order and kickoff. Both boards and the weekly files for those starts were under 11 hours old. All four normalized leagues matched the parent at the same clock, including adverse outcomes. The NFL revision advanced during testing without any approved input changes. Only the recorded revision and window ends differed on replay.

Revised weekly result gaps now offer the schedule comparison from Performance. Reviewers can search original and current team codes or the type of change. The dialog rechecks the evidence and keeps revised games ungraded. Escape and Close return to the same row, filters and range.

None of the 603 current weekly gaps involved the frozen sample. A separate synthetic replay tested 60 revisions per league at 360, 768 and 1280 pixels. Ordered IDs and searches matched, and axe-core found no violations in 18 sampled dialogs. Tests covered a stale gap, a team reversal and a one-microsecond kickoff change. All six Chromium suites and 104 unit and release checks passed, including public-file safety.

Next, add an evidence view for graded games in the private Performance audit. Recheck original matchup identity, weekly timing, archive confirmation and outcome before showing the basis for a grade. Keep probabilities and raw source records out of the view.

## Grade evidence in Performance · December 16, 2026

The private football audit and grade comparison now explain each confirmed current grade. Reviewers can check team order, verified winner and all five UTC times from forecast generation through the review build. Opening the dialog rechecks the local frozen roster, weekly final, file timing and recorded archive confirmation. It displays no probabilities or raw scores. Earlier files cannot supply evidence for a current grade.

At 11:53 a.m. Eastern, all 16 NFL and 12 college starts in the supplied seven-day window matched by ID, ordered teams and kickoff. Both boards and the weekly files for those starts were under 12 hours old. All 51 pending forecasts had weekly listings. None of the 603 historical result gaps involved the original 67 games.

Both frozen hashes matched. All 14 NFL and two college grades agreed with unique original archive entries and post-kickoff weekly finals. Independent calculations reproduced the paired Brier scores and log losses. The four normalized leagues matched the parent revision at the same clock, preserving the models, exclusions and adverse outcomes.

All 48 private dialog checks passed across 360, 768 and 1280 pixels. Axe-core reported no violations in those dialogs. Escape and Close restored focus without changing notes, storage or review data. Synthetic tests covered a reversed winner, a withdrawn grade, a tie, a one-microsecond timing boundary and stale evidence.

All six Chromium suites and 104 unit and release checks passed, including public-file safety.

Next, distinguish verified score corrections that leave the winner unchanged in the frozen Performance comparison. Include newer weekly files as well as the existing timestamp warnings. Count these separately from added, withdrawn and reversed grades. Further grades require matching post-kickoff weekly finals and original archive scores.

## Score differences with an unchanged winner · December 16, 2026

The private Performance comparison now identifies which side’s score changed when two verified non-ties have the same winner. Reviewers can filter by weekly file time and open current grade evidence. Added grades, withdrawals and reversals keep their own counts. Differences without a newer weekly timestamp remain in the warnings as well.

At 12:50 p.m. Eastern all 16 NFL and 12 college starts in the supplied seven-day window matched by event ID, ordered teams and kickoff. The boards and relevant weekly files were under 13 hours old. Both frozen hashes matched. The original 67 retained 14 NFL and two college grades confirmed against post-kickoff weekly finals and unique original archive scores. All 51 pending games had weekly listings. None of the 603 historical weekly gaps involved the frozen sample.

Independent calculations reproduced the paired Brier scores and log losses. All four normalized leagues matched the parent at the same build time, including exclusions and adverse outcomes. All five source heads were unchanged at recheck. Comparing the two private builds showed no frozen changes or score differences.

A separate synthetic replay with 60 games per league found all 48 score differences per league, including 32 timestamp warnings and zero grade changes. Ordered IDs matched for newer, unchanged and older files. Focus, filters, data and storage stayed intact. Axe-core found no violations across 18 filtered views at 360, 768 and 1280 pixels. All six Chromium suites and 104 unit and release checks passed, including public-file safety.

Next, distinguish why frozen grades were withdrawn when comparing reviews. Separate missing listings, revised schedules, missing weekly finals, lost archive confirmation and verified ties where the evidence permits. Preserve the prior outcome and current exclusion. New grades still require matching weekly and original archive results.

## Reasons for withdrawn football grades · December 16, 2026

The private Performance comparison now groups withdrawn grades by missing listing, schedule revision, verified tie, missing weekly final, unavailable archive confirmation, score disagreement or insufficient evidence. The earlier winner stays visible beside the current exclusion. Each withdrawal counts once. A reversal remains a separate grade change.

At 1:55 p.m. Eastern the supplied seven-day window matched all 16 NFL and 12 college starts by ID, team order and kickoff. Both boards and the relevant weekly files were under 14 hours old. Both frozen hashes matched. The original 67 games retained 14 NFL and two college grades verified against unique original archive scores and post-kickoff weekly finals. All 51 pending games had weekly listings. None of the 603 historical weekly gaps involved this cohort.

Independent calculations reproduced the paired Brier scores and log losses. All four normalized leagues matched the parent at the same clock, including exclusions and adverse results. No grades were withdrawn between the two private builds. All five source heads were unchanged at recheck.

A separate synthetic replay covered 56 withdrawals per league. All 42 keyboard selections across two leagues and three widths matched the expected ordered event IDs and prior winners. Axe-core reported no violations in those filtered views. Data, storage and notes stayed unchanged.

All six Chromium suites and 104 unit and release checks passed, including public-file safety.

Next, distinguish new grades by the evidence available in the earlier review. Separate games that were pending, lacked a weekly listing or final, had an unconfirmed final, had a different schedule or were previously tied. Avoid inferring when a score was added. Further grades depend on matching post-kickoff weekly finals and original archive scores.

## Earlier evidence for new grades · December 16, 2026

Performance now filters newly graded football games by what the earlier review showed. The six groups cover missing listings, revised schedules, pending games, verified ties, missing weekly finals and unverified finals. A pending game without a listing appears once under No earlier listing. Reviewers can see the original status, search by the new label and open the current grade evidence.

At 2:53 p.m. Eastern all 16 NFL and 13 college starts in the supplied seven-day window matched by event ID, ordered teams and kickoff. Replaying the current weekly files at the previous 1:55 p.m. clock showed one fewer college start. The game entering the window was outside the frozen cohort. Both boards and the relevant weekly files were under 15 hours old.

Both original hashes matched. All 14 NFL and two college grades agreed with unique original archive entries and post-kickoff weekly finals. The remaining 51 games had weekly listings and were pending. None of the 603 historical weekly gaps involved the original 67 games. Independent calculations reproduced the paired Brier scores and log losses. All four normalized leagues matched the parent at the same clock, retaining the exclusions and adverse outcomes. The private builds showed no grade changes. All five source heads were unchanged at recheck.

A separate synthetic replay covered 60 additions per league. All 36 keyboard filter checks across both leagues and three widths matched the expected ordered IDs and winners. Closing current grade evidence restored focus and the selected filter. Axe-core reported no violations in these views. All six Chromium suites and 104 unit and release checks passed, including public-file safety.

Next, identify frozen games in the seven-day schedule audit. Distinguish exact matchups from schedule revisions and other listings while preserving the existing board, date, freshness and search filters. Keep forecast membership separate from board availability. Additional grades still require matching post-kickoff weekly finals and original archive scores.

## Frozen forecasts in the seven-day audit · December 16, 2026

The private Data health schedule now labels and filters exact frozen matchups, revised matchups, unresolved teams and starts outside the sample. The filter works with board status, weekly file age, missing games, Eastern date and search. Opening a matchup and returning preserves the selection. Failed validation leaves the full schedule available without frozen labels.

At 3:54 p.m. Eastern all 16 NFL and 13 college starts in the supplied seven-day window matched the boards by event ID, team order and kickoff. Both boards and the relevant weekly files were under seven hours old. All 16 NFL and 12 college starts matched the frozen roster exactly. The remaining college start was outside the sample. Another 23 pending college forecasts matched weekly listings beyond the window, all with files under 24 hours old.

Both frozen hashes matched. The original 67 games retained 14 NFL and two college grades verified against post-kickoff weekly finals and unique original archive scores, plus 51 pending games. None of the 603 historical gaps affected this cohort. Independent calculations reproduced the paired Brier scores and log losses. All four normalized leagues matched the parent at the same clock, including exclusions and adverse outcomes. All five source heads were unchanged at recheck.

The ordered IDs for all nine available group selections matched independent source checks across 360, 768 and 1280 pixels. Keyboard return, combined filters and unchanged notes and storage passed. Axe-core reported no violations in those schedule views. Synthetic tests covered overlapping IDs, a team reversal, a one-microsecond revision, board-only codes, a pending opponent, stale files and invalid records.

All six Chromium suites and 104 unit and release checks passed, including public-file safety.

Next, carry frozen matchup filtering into weekly games beyond seven days. Verify the remaining pending forecasts by exact ID, ordered teams and kickoff as games enter the rolling window. Preserve week, timing, freshness, search and history navigation. New grades still require matching post-kickoff weekly finals and original archive scores.

## Frozen forecasts beyond seven days · December 16, 2026

Data health now filters later weekly games by frozen matchup. Reviewers can combine that selection with week, Eastern date, team or event search, kickoff timing and weekly file age. Closing a history comparison restores focus to the selected game. When validation fails, the list remains available without frozen labels.

At 4:54 p.m. Eastern all 16 NFL and 13 college starts in the supplied seven-day window matched their boards by ID, team order and kickoff. Both boards and the weekly files for those starts were under eight hours old. All 16 NFL and 12 college starts matched original forecasts.

Beyond the window, 23 of 32 college starts matched the remaining pending forecasts exactly. All 32 came from files under eight hours old. All 48 later NFL starts were outside the frozen sample. Of those, 32 came from weekly files over 24 hours old. All five source heads were unchanged at recheck.

Both frozen hashes matched. The original 67 games retained 51 pending entries and 16 grades supported by post-kickoff weekly finals and unique original archive scores. None of the 603 historical gaps involved a frozen ID. Independent calculations reproduced paired Brier scores and log losses. Normalized data for all four leagues matched the parent at the same clock, including exclusions and adverse outcomes.

Across 360, 768 and 1280 pixels, all 141 checks of ordered IDs and counts passed, including simulated clock changes. Axe-core found no violations in nine filtered panel views. Notes and storage stayed unchanged. All six Chromium suites and 104 unit and release tests passed, including public-file safety.

Next, recheck the older NFL files and let reviewers compare the original teams and kickoff with a revised later listing directly from the filtered table. Verify the event and weekly timestamp again when opening the comparison. New grades still require matching post-kickoff weekly finals and original archive scores.

## Compare revised games beyond seven days · December 16, 2026

Data health now explains team and kickoff changes in revised later games. Search by original code or change reason and open Compare schedules for both listings and the weekly file age. Opening requires a fresh check of the roster, event identity, both matchups, week and source timestamp. Closing returns focus to the same game or the filter that hid it.

At 5:59 p.m. Eastern all 16 NFL and 14 college starts in the supplied seven-day window matched the boards by ID, ordered teams and kickoff. The relevant boards and weekly files were under nine hours old. One more pending college matchup entered the window since the prior review. All 16 NFL and 13 college starts matched frozen forecasts. The other 22 pending college games matched later weekly listings.

Of 48 later NFL starts, 32 still relied on files about 31 hours old. All 48 were outside the frozen cohort. No later listing had a revised frozen matchup. The current review offered no revision buttons and returned the expected older NFL and exact later college IDs at all three widths.

Both original hashes matched. The 67 games retained 51 pending entries and 16 grades verified against post-kickoff weekly finals and unique original archive scores. None of the 603 historical gaps affected the cohort. Normalized data for all four leagues matched the parent at the same clock, preserving exclusions and adverse outcomes.

Synthetic comparisons covered a reversal, a replacement opponent, a one-microsecond change, altered evidence, an incorrect event target and focus when the age filter hides a game. Axe-core found no violations in the filtered panel or either dialog at 360, 768 and 1280 pixels.

All six Chromium suites and 104 unit and release tests passed, including public-file safety. All five source heads were unchanged at recheck.

Next, provide the same schedule comparison for revised seven-day weekly starts, including withheld games. Keep board-only listings separate when weekly confirmation is missing. Recheck the older NFL weeks as new source files arrive. Additional grades require matching post-kickoff weekly finals and original archive scores.

## Compare revised seven-day games · December 16, 2026

Data health now compares revised weekly starts with frozen forecasts across both schedule windows. The seven-day table supports original team code and change reason searches, including on withheld games. Board-only cards and unresolved opponents have no weekly comparison. The dialog rechecks both schedules and the weekly timestamp when opened. If an age change hides the row, closing returns focus to the age filter.

At 6:51 p.m. Eastern all 16 NFL and 14 college starts in the supplied seven-day window matched their boards by ID, ordered teams and kickoff. All relevant files were under nine hours old. All 16 NFL and 13 college starts matched frozen forecasts. The other 22 pending college games matched later listings. Of 48 later NFL games, 32 still relied on files about 32 hours old. None of those 48 belonged to the cohort. Four gaps in college week numbering do not establish missing games.

Both frozen hashes matched. The original 67 games retained 51 pending entries and 16 grades supported by post-kickoff weekly finals and unique original archive scores. None of the 603 historical gaps affected the cohort. All four normalized leagues matched the parent at the same clock, preserving exclusions and adverse outcomes. The football board source advanced during testing with all 32 allowlisted files unchanged.

No current weekly start required a revision comparison. The private replay confirmed the expected IDs, keyboard return and absence of comparison buttons in both windows. Synthetic tests covered a withheld reversal, a schedule-only replacement with a one-microsecond change, altered evidence, a revised board-only game and file age changes during review. Axe-core found no violations in nine filtered table and dialog views across 360, 768 and 1280 pixels. All six Chromium suites and 104 unit and release checks passed, including public-file safety.

Next, surface the count of upcoming games from older weekly files directly in the weekly inventory. Separate completed weeks from future kickoffs and link to affected starts as the review ages. Recheck the older NFL files when upstream data changes. Further grades require matching post-kickoff weekly finals and original archive scores.

## Upcoming games in older weekly files · December 16, 2026

The weekly inventory now counts future timed starts from files over 24 hours old. Each affected week links to the matching games in the original seven-day or later schedule. Counts update with the device clock and exclude elapsed, untimed and board-only games. The seven-day week filter survives a visit to Matchups. A shortcut that expires while focused returns focus to the inventory summary.

At 7:51 p.m. Eastern all 16 NFL and 14 college starts in the supplied seven-day window matched their boards by ID, team order and kickoff. The relevant weekly files and boards were under ten hours old. All 16 NFL and 13 college starts matched original forecasts. The other 21 pending college forecasts matched later starts. Of 48 later NFL starts, 32 came from weekly files about 33 hours old. All 48 were outside the frozen cohort.

One college game reached kickoff without a completed weekly result. Its weekly file predates kickoff and the original archive has no score. It remains unverified within the first six hours. Both original hashes matched. The 67 games retained 16 grades verified against post-kickoff weekly finals and unique original archive scores, 50 pending and one unverified. None of the 603 historical gaps affected this sample. All four normalized leagues matched the parent at the same clock, including exclusions and adverse outcomes. All five source heads were unchanged at recheck.

The private replay matched source IDs for all 66 visible shortcut checks across six review times and three widths. No page overflow or changes to notes or storage were observed. Axe-core found no inventory violations in six views. Synthetic checks included week zero, a completed week, a withheld opponent, the 24-hour threshold and kickoffs one microsecond apart across the window boundary. All six Chromium suites and 104 unit and release checks passed, including public-file safety.

Next, recheck the unverified college game against a post-kickoff weekly file and the original archive. Keep it ungraded without matching finals. Make it easier to identify frozen games that need another score check when an open review crosses six hours, while retaining the original build-time disposition.

## Six-hour score checks in Performance · December 16, 2026

Performance now shows the next score check in Eastern time and UTC. The new status filter selects unchanged frozen matchups that reached six hours after kickoff since the review was built. It works with exact event search and weekly file timing. Pending and unverified games can qualify. Already overdue games remain in the build-time filter. Reminders cannot award a grade.

At 8:53 p.m. Eastern the unverified college game still had a weekly file from before kickoff and no original archive score. Its six-hour check falls at 1:30 a.m. Eastern on December 17. Both frozen hashes matched. The original 67 games retained 16 grades supported by post-kickoff weekly finals and unique original archive scores, 50 pending and one unverified. None of the 603 historical gaps involved the cohort. All four normalized leagues matched the parent at the same clock, including exclusions and adverse results.

All 16 NFL and 14 college starts in the supplied seven-day window matched their boards by ID, ordered teams and kickoff. The boards and relevant weekly files were under 12 hours old. Of 48 later NFL starts, 32 came from files about 34 hours old. No later NFL start belonged to the cohort. All five source heads were unchanged at recheck.

The private replay matched the full set of reminder IDs and counts before and at each of 43 distinct league check times, plus clock rollback, for 264 checks across 360, 768 and 1280 pixels. Axe-core found no violations in six filtered audit views. Data, notes and storage stayed unchanged. Synthetic tests covered a one-microsecond difference, keyboard focus, open timing details, missing and changed listings, a final without verification, duplicate IDs and a roster with no pending games.

All six Chromium suites and 104 unit and release checks passed, including public-file safety.

Next, link exact frozen reminders in Data health to their Performance rows by event ID. Preserve the selected reminder group and keyboard focus on return. Recheck the unverified college game when a newer weekly file and original archive evidence become available. Keep it ungraded until both sources agree.

## Review a forecast from a score reminder · December 16, 2026

Data health now opens the exact Performance row for an unchanged frozen matchup when its six-hour check comes due. The shortcut rechecks the listing, weekly timestamp and due time. Returning restores the group and keyboard focus, with a fallback when the clock moves back.

At 9:52 p.m. Eastern all 16 NFL and 15 college starts in the supplied seven-day window matched the boards by ID, team order and kickoff. The boards and relevant weekly files were under 13 hours old. One college start was outside the cohort. Of 48 later NFL starts, 32 came from files about 35 hours old. None belonged to the cohort. The board repository advanced during testing, with identical paths and hashes for all 32 selected files.

Both frozen hashes matched. All four normalized leagues matched the parent at the same clock, including exclusions and adverse outcomes. The original 67 retained 16 grades verified against post-kickoff weekly finals and unique original archive scores, 50 pending and one unverified. None of the 603 historical gaps affected the sample. The unverified college game still had a weekly file from before kickoff and no archive score.

Advancing the private review clock brought 16 NFL and 35 college checks due. All 153 keyboard trips to Performance and back at 360, 768 and 1280 pixels selected the correct event and restored focus. No changes to data, notes or storage were observed. Axe-core found no violations in the 12 tested reminder and audit views. Synthetic tests covered overlapping IDs, a changed weekly listing, clock rollback and checks a microsecond apart. All six Chromium suites and 104 unit and release checks passed, including public-file safety.

Next, recheck the unverified college game against a post-kickoff weekly file and the original archive. Its six-hour reminder falls at 1:30 a.m. Eastern on December 17. Keep it ungraded until the finals agree. For revised reminders, show the original and weekly schedules together so a changed kickoff or team order is clear before any result review.

## Compare revised score reminders · December 16, 2026

Revised reminders now identify schedule differences in Data health. Compare schedules shows the original and weekly teams, precise kickoffs and weekly file age. Opening the dialog validates both listings again. Closing it restores keyboard focus even if another reminder has arrived. A revised game remains ineligible to grade the original forecast.

At 10:53 p.m. Eastern the supplied seven-day window contained 16 NFL and 15 college starts. All matched the boards by ID, team order and kickoff. One college start was outside the frozen sample. Relevant boards and weekly files were under 14 hours old. Of 48 later NFL starts outside the cohort, 32 came from files about 36 hours old. All five source heads matched at recheck.

Both frozen hashes matched. The 67 games retained 16 grades verified against weekly finals and unique original archive scores, 50 pending and one unverified. The college game still lacked a completed weekly result and original archive score. Its weekly file predated kickoff. None of the 603 historical gaps affected the sample. All four normalized leagues matched the parent at the same clock, including exclusions and adverse outcomes.

No frozen schedule revisions appeared in this snapshot. Synthetic tests covered reversed teams, a one-microsecond kickoff change, stale comparisons, clock rollback and focus return. Advancing the private clock reproduced the expected 51 exact reminder IDs at each width. Axe-core found no violations in 15 reminder and comparison views across 360, 768 and 1280 pixels. All six Chromium suites and 104 unit and release tests passed, including public-file safety.

Next, check for a post-kickoff weekly final and matching original archive score. The six-hour check falls at 1:30 a.m. Eastern on December 17. Keep the game ungraded without both. Add event ID and team search to longer reminder lists, including the original team codes for revised listings, and retain the search when returning from Performance.

## Find score reminders by event or team · December 16, 2026

Data health now searches due reminders by team code, partial ID or exact Event label. Validated revisions also match the original codes and schedule differences. The status distinguishes matches hidden by the selected group from a search with no matches. Returning from Performance restores the query, group and focus. Invalid rosters retain the warning and weekly search, including duplicate IDs.

At 11:56 p.m. Eastern the seven-day window contained 16 NFL and 15 college starts. All matched their supplied boards by ID, ordered teams and kickoff. One college start was outside the original cohort. The boards and relevant weekly files were under 15 hours old. Of 48 later NFL starts, 32 came from files about 37 hours old. All 48 were outside the cohort. All five source heads matched at recheck.

Both frozen hashes matched. All four normalized leagues matched the parent at the same clock, including exclusions and adverse results. The 67 games retained 16 grades verified against post-kickoff weekly finals and unique original archive scores, 50 pending and one unverified. None of the 603 historical gaps involved this sample. The unverified college game still had a weekly file from before kickoff and no original archive score.

A simulated clock brought all 51 ungraded games to their check times. At each of 360, 768 and 1280 pixels, all 51 exact ID and 102 team code searches matched the expected games. Axe-core found no violations in 12 filtered reminder views. At the college game's simulated six-hour boundary the shortcut appeared and the forecast remained unverified. The replay left data, notes and storage unchanged. Synthetic fixtures covered revised games, overlapping and duplicate IDs, clock rollback and keyboard navigation.

All six Chromium suites and 104 unit and release tests passed, including public-file safety.

Next, check for a post-kickoff weekly file and matching original archive score at the December 17, 1:30 a.m. Eastern reminder. Keep the game ungraded without both. Show the weekly update time alongside due reminders so reviewers can distinguish pre-kickoff files from later updates that still lack a score.

## Weekly file timing for score reminders · December 17, 2026

Data health now shows the weekly update and scheduled kickoff in UTC, with a file age indicator. Filter by updates before, at or after the weekly kickoff. The timing filter works with search and frozen matchup groups and survives a return from Performance. Without a validated inventory the review retains searchable reminders and withholds timing.

At 12:53 a.m. Eastern all 16 NFL and 15 college starts in the supplied seven-day window matched their boards by ID, team order and kickoff. One college start was outside the frozen sample. The boards and relevant weekly files were under 16 hours old. Of 48 later NFL games outside the cohort, 32 came from files about 38 hours old. All five source heads matched at recheck.

Both frozen hashes matched. The original 67 games retained 16 grades verified against post-kickoff weekly finals and unique original archive scores, 50 pending and one unverified. The college game still had a pre-kickoff weekly file and no original archive score. None of the 603 historical gaps involved the cohort. All four normalized leagues matched the parent at the same clock, including exclusions and adverse outcomes.

A private replay advanced only the device clock. All 64 NFL and 45 college reminders matched the source times and expected age labels at 360, 768 and 1280 pixels. Axe-core found no violations in 15 reminder views. Data, notes and storage stayed unchanged. Synthetic tests covered week zero, updates one microsecond either side of kickoff, equality, the 24-hour age boundary, keyboard focus and invalid inventories. All six Chromium suites and 104 unit and release tests passed, including public-file safety.

Next, check for a post-kickoff weekly final and matching original archive score after the December 17, 1:30 a.m. Eastern threshold. Keep the game ungraded without both. In comparisons of games crossing six hours, distinguish weekly files that still predate kickoff from post-kickoff updates without a score, even when the file itself has advanced.

## Reconcile newly overdue games · December 17, 2026

At 1:57 a.m. Eastern the college game had crossed six hours after its scheduled kickoff. The weekly file still predated kickoff and the original archive still lacked a score. The game now accounts for one of 604 result gaps across the two leagues. It remains ungraded. The other 603 gaps were outside the cohort.

Both frozen hashes matched. The 67 games retained 16 grades supported by post-kickoff weekly finals and unique original archive scores, 50 pending and one unverified. All four normalized leagues matched the parent at the same clock, including exclusions and adverse outcomes.

All 16 NFL and 15 college starts in the supplied seven-day window matched their boards by ID, team order and kickoff. One college game was outside the cohort. The relevant weekly files and boards were under 17 hours old. Of 48 later NFL starts outside the cohort, 32 came from files about 39 hours old. All five source heads matched at recheck.

Weekly comparison now groups games crossing six hours by the current file time relative to kickoff. Open the timestamp to compare both updates and review a matching overdue frozen gap. A replay using the same inputs one microsecond before the threshold and after it showed one newly overdue game and zero weekly event changes. Comparing two later builds showed one persistent delay. Both paths preserved the lookup, keyboard focus, data, notes and storage at 360, 768 and 1280 pixels. Axe-core found no violations in the 12 tested comparison and gap views.

All six Chromium suites and 104 unit and release checks passed, including public-file safety. Synthetic cases covered a newer file still before kickoff, kickoff equality, a one-microsecond difference, the six-hour boundary and an unavailable timestamp.

Next, recheck the overdue game when the weekly file or archive advances. Require matching finals before grading. Make it possible to identify persistent delays where the current file still predates kickoff directly in the comparison list, while preserving the newer, same and older timestamp filters.

## Filter persistent delays by current weekly timing · December 17, 2026

Weekly comparisons show the current file timing on persistent delays before the timestamp details are opened. Combine the timing filter with an exact event ID and timestamp direction. File timing remains available when only the earlier timestamp is absent. Timing counts include only unchanged, identified matchups that crossed six hours or stayed overdue without a score.

At 2:57 a.m. Eastern the one overdue college game still had a pre-kickoff weekly file and no original archive score. It remains ungraded. The other 603 result gaps were outside the cohort. Both frozen hashes matched. The original 67 games retained 16 grades verified against post-kickoff weekly finals and unique original archive scores, 50 pending and one unverified. All four normalized leagues matched the parent at the same clock, including exclusions and adverse outcomes.

All 16 NFL and 15 college starts in the supplied seven-day window matched the boards by ID, team order and kickoff. One college start was outside the original sample. The relevant weekly files and boards were under 18 hours old. Of 48 later NFL starts outside the cohort, 32 came from files about 40 hours old. All five source heads matched at recheck.

Two private builds using the same inputs showed one persistent delay and zero weekly event changes. Filtering by unchanged timestamp and pre-kickoff update isolated the correct event. At 360, 768 and 1280 pixels, opening and closing the gap restored the lookup, both filters and keyboard focus. Data, notes and storage stayed unchanged. Axe-core found no violations in nine tested views. Synthetic fixtures covered a newer file still before kickoff, a one-microsecond difference, missing clocks and conflicting filters.

All six Chromium suites and 104 unit and release tests passed, including public-file safety.

Next, recheck the overdue game when the weekly file or archive advances. Require matching finals before grading. For schedule freshness, identify the earliest future kickoff affected by a weekly file over 24 hours old in each schedule window, including when an open review crosses the age threshold.

## Identify the next kickoff from older football files · December 17, 2026

Data health shows the earliest future kickoff from files over 24 hours old in each original schedule window. Each line gives Eastern time, exact UTC, the number of games starting together and the affected weeks. Each weekly shortcut shows its next start. The lines update with the inventory closed and disappear as starts pass.

At 3:55 a.m. Eastern all 16 NFL and 15 college weekly starts in the seven-day window matched the boards by ID, team order and kickoff. Their weekly files and boards were under 19 hours old. Of 48 later NFL starts, 32 came from files about 41 hours old. All five source heads matched on recheck.

Both frozen hashes matched. The 67 games retained 16 grades with matching post-kickoff weekly finals and unique original archive scores, 50 pending and one unverified. The overdue college game still had a pre-kickoff weekly file and no original archive score. The other 603 gaps were outside the cohort. All four normalized leagues matched the parent at the same clock, preserving exclusions and adverse outcomes.

Across 360, 768 and 1280 pixels, both windows matched independent calculations in 660 simulated clock checks. All 36 weekly shortcut checks returned the expected IDs. Six inventory views had no axe-core violations. No page overflow, network requests or changes to data, notes or storage appeared in the replay. Synthetic coverage includes simultaneous starts across weeks, the exact age boundary, a one-microsecond cutoff difference and a changing next kickoff with an unchanged total.

All six Chromium suites and 104 unit and release tests passed, including public-file safety.

Next, recheck the overdue game when the weekly file or archive advances. Require matching finals before grading. For schedule freshness, identify which currently recent files would cross 24 hours before their next kickoff if the source stays unchanged. Keep that projection separate from observed file age.

## Plan football schedule rechecks before kickoff · December 17, 2026

Data health now lists recent weekly files that would be over 24 hours old at their next timed kickoff if unchanged. Entries show both instants in Eastern time and exact UTC, sorted by the 24-hour mark and week. The list updates while open and requires a validated weekly index and inventory. Current age counts stay separate.

At 4:53 a.m. Eastern two NFL files and one college file met this condition. All 16 NFL and 15 college starts in the seven-day window matched their boards by ID, team order and kickoff. The relevant files and boards were under 20 hours old. Of 48 later NFL starts, 32 were already in files over 24 hours old. All five source heads matched at recheck.

The original 67 retained 16 grades verified against post-kickoff weekly finals and unique original archive scores, 50 pending and one unverified. The overdue college game still had a pre-kickoff file and no original archive score. The other 603 result gaps were outside the cohort. Both frozen hashes matched. All four normalized leagues matched the parent at the same clock, including exclusions and adverse outcomes.

At 360, 768 and 1280 pixels, independent calculations matched the planned rechecks and observed older counts at 660 simulated clock settings across both leagues. All 36 shortcut checks returned the expected IDs. Axe-core found no violations in 12 scoped views. The replay showed no page overflow, external requests or changes to data, notes or storage. Synthetic tests covered a kickoff at 24 hours followed by one a microsecond later, equal deadlines and inconsistent inventory counts.

All six Chromium suites and 104 unit and release tests passed, including public-file safety.

Next, recheck the overdue game when either source advances. Require matching finals before grading. For pending forecasts, identify exact frozen matchups whose weekly files would cross 24 hours before kickoff, keeping those separate from files already over 24 hours old and from revised listings.

## Plan rechecks for pending football forecasts · December 17, 2026

Performance now separates advance file rechecks from current pending warnings. A recent weekly file qualifies for a specific pending game only when the validated listing matches the frozen ID, team order and kickoff and would pass 24 hours before that start. The filter shows both UTC instants. The summary tracks the next 24-hour mark. An elapsed threshold transfers the game to the older-file group.

At 5:52 a.m. Eastern all 16 NFL and 34 college pending games qualified if their files remained unchanged. All 16 NFL and 15 college weekly starts in the seven-day window matched the boards by ID, team order and kickoff. One college start was outside the sample. Of 48 later NFL starts, 32 came from files already over 24 hours old.

Both frozen hashes matched. All 16 grades in the original 67 matched post-kickoff weekly finals and unique original archive scores. The overdue college game remained unverified with a pre-kickoff weekly file and no archive score. The other 603 gaps were outside the cohort. All four normalized leagues matched the parent at the same clock, including exclusions and adverse outcomes. The board repository advanced during testing. All approved input hashes stayed unchanged and a same-clock rebuild differed only in source revision metadata.

At 360, 768 and 1280 pixels, four filters returned the independently expected IDs at 426 simulated clock settings. Advance rows matched the calculated UTC times. Twelve scoped axe-core checks found no violations. The replay showed no external requests, page overflow or changes to data, notes or storage. Synthetic tests covered the 24-hour boundary, a one-microsecond difference, revised and missing listings, invalid evidence, focus and clock rollback.

All six Chromium suites and 104 unit and release tests passed, including public-file safety.

Next, check the overdue game when its weekly or archive evidence changes. Require matching finals before grading. Compare unchanged pending matchups across reviews to identify which updated weekly files would now stay within 24 hours through kickoff and which still need a refresh.

## Compare pending forecasts across weekly updates · December 17, 2026

Performance now compares both weekly files at each unchanged pending kickoff. The new section distinguishes files that gained or lost coverage through kickoff from files that stayed within or beyond 24 hours. Combine timestamp direction, age group and team or event search. The historical comparison stays independent of the device clock and grade changes.

Two private builds used identical source revisions. At 6:55 a.m. Eastern all 16 pending NFL and 34 pending college games had unchanged weekly timestamps and would exceed 24 hours at kickoff without a refresh. All 16 NFL and 15 college weekly starts in the seven-day window matched their boards by ID, team order and kickoff. Of 48 later NFL starts, 32 came from files already over 24 hours old. All five source heads matched on recheck.

Both frozen hashes matched. The 67 games retained 16 grades confirmed against post-kickoff weekly finals and unique original archive scores, 50 pending and one unverified. The overdue college game still had a pre-kickoff file and no original archive score. The other 603 gaps were outside the cohort. All four normalized leagues matched the parent at the same clock, including exclusions and adverse outcomes.

Across 360, 768 and 1280 pixels, all 150 exact ID searches and the UTC timestamps for each pending game matched independent checks. Moving the device clock ahead two weeks preserved the selected comparison and focus. Same-build uploads cleared earlier results. Twelve scoped axe-core checks found no violations. No external requests, page overflow or changes to data, notes or storage appeared in the replay. Synthetic tests covered newer files still short of the limit, equality, one microsecond, rollback, missing listings and inconsistent evidence.

All six Chromium suites and 104 unit and release tests passed, including public-file safety.

Next, recheck the overdue game when the weekly file or original archive advances. Require matching finals before grading. Link pending comparisons to the current forecast audit by exact ID so a reviewer can check current file warnings and return without losing the comparison filters or focus.

## Check a pending comparison against current warnings · December 17, 2026

Open a pending forecast from the file age comparison by exact event ID. The shortcut revalidates the current frozen matchup, weekly listing and file timestamp. The audit can update its clock warnings without changing the comparison. Returning restores the audit search, filters and expanded file evidence, plus focus on the original comparison button. Replacing the uploaded review ends the visit.

At 7:53 a.m. Eastern all 16 NFL and 15 college starts in the seven-day window matched the boards by ID, team order and kickoff. Of the 48 later NFL starts, 32 came from files already over 24 hours old. Both private builds used identical source revisions. All 50 pending forecasts would have files over 24 hours old at kickoff without a refresh.

Both frozen hashes matched. In the original 67, all 16 grades matched post-kickoff weekly finals and unique original archive scores. The overdue college game still had a pre-kickoff file and no archive score. It remained unverified. The other 603 result gaps were outside the sample. All four normalized leagues matched the parent at the same clock, including exclusions and adverse outcomes.

At 360, 768 and 1280 pixels, all 150 visits opened the intended forecast, showed the older-file warning after a simulated clock advance and returned with filters and focus intact. The college audit retained its expanded unverified file evidence. Twelve scoped axe-core checks found no violations. The replay showed no page overflow, external requests or changes to data, notes or storage. Synthetic tests covered overlapping IDs, a changed opponent, a hidden return target and an invalid replacement review.

All six Chromium suites and 104 unit and release tests passed, including public-file safety. The board repository advanced at recheck. All approved input hashes matched and only the board revision metadata changed in a same-clock rebuild.

Next, check the overdue college game when its weekly or original archive evidence advances. Require matching finals before grading. For games still unverified in both frozen reviews, show when a weekly file first advances past kickoff without a score, separately from timestamp changes that still predate kickoff.

## Find weekly files that advanced past kickoff without a score · December 17, 2026

Performance now counts unchanged unverified matchups whose weekly file moved from at or before kickoff to after kickoff while both weekly scores were missing. Filter by that transition, a rollback, two post-kickoff files, or a current file still at or before kickoff. Combining this with timestamp direction reports the visible count and preserves expanded details. Timing alone changes no disposition or grade.

At 8:51 a.m. Eastern, all 16 NFL and 15 college starts in the seven-day window matched the boards by ID, team order and kickoff. Of 48 later NFL starts, 32 came from files over 24 hours old. The NFL and board revisions advanced since the previous check. Only the NFL injury input changed. Both football weekly indexes and frozen audits matched across the two private builds.

Both frozen digests matched. Of the original 67 games, 16 grades agreed with post-kickoff weekly finals and original archive scores, 50 were pending and one overdue college game still had a pre-kickoff weekly file and no archive score. The other 603 gaps fell outside the cohort. All four leagues matched the parent at the same clock, preserving exclusions and adverse results.

Synthetic cases covered advances one microsecond past kickoff, rollbacks, unchanged dispositions and unverified finals. In the private comparison the unchanged pre-kickoff filter found the one overdue game and no game advanced past kickoff without a score. At 360, 768 and 1280 pixels, opening the gap and pressing Escape restored focus. A simulated clock advance preserved both filters. Twelve scoped axe checks found no violations. The replay showed no page overflow, external requests or changes to data, notes or storage. All six Chromium suites and 104 unit and release tests passed, including public-file safety.

Next, recheck the overdue game when its weekly file or original archive advances. Require matching finals before grading. Within the filtered missing-score list, show the earlier and current archive labels beside the file times so a reviewer can see whether the archive has a score without leaving the list.

## Reconcile the overdue game and compare archive evidence · December 17, 2026

At 9:56 a.m. Eastern the previously overdue college game had a completed weekly final generated after kickoff and a matching score in a unique original archive entry. Both matched the frozen event ID, team order and kickoff. Both cohort digests matched. Independent checks of the original 67 found 17 graded and 50 pending. All 16 previous grades retained the same scores and outcomes. The remaining 603 result gaps were outside the cohort. No models, exclusions or grading rules changed.

All 16 NFL and 15 college starts in the seven-day window matched the boards by ID, team order and kickoff. Of 48 later NFL starts, 32 still used files over 24 hours old. All four normalized leagues matched the parent at the same clock. A subsequent board revision left all 32 approved board inputs unchanged. A same-clock rebuild differed only in source revision metadata.

Performance now shows earlier and current archive labels beside weekly file times for games still unverified in both reviews. Filter by current archive status alongside file timing and direction. Synthetic cases covered a missing legacy label, ambiguous identity, reordered rows, invalid markup and empty intersections.

At 360, 768 and 1280 pixels, replaying the earlier source revisions found the original gap with all three filters. Comparing against the updated sources showed one new grade and opened the correct grade evidence. Escape restored focus and a simulated clock advance preserved the comparison. Twelve scoped axe checks found no violations. No page overflow, external requests or data, notebook or storage changes were observed. All six Chromium suites passed.

All 104 unit and release tests passed, including the public-file safety check.

Next, verify the 32 later NFL starts against refreshed weekly files when available. Add keyboard links from the pre-kickoff recheck list to the affected week’s games so reviewers can inspect the next kickoff and return without losing their place.

## Inspect starts behind a weekly recheck · December 17, 2026

Data health now opens the affected games for each pre-kickoff file reminder. The dialog shows both original schedule windows in kickoff order, with event IDs, pending opponents and exact UTC times. File age and upcoming counts update in place. Escape and Close restore keyboard focus to the reminder or the inventory summary if it expired.

At 10:53 a.m. Eastern all 64 upcoming NFL starts used weekly files over 24 hours old. Weeks 15 and 16 refreshed during testing. At 10:55 a.m. the 16 NFL starts within seven days and 16 later starts had recent files. The other 32 later starts still had older files. Weekly listings and scores were unchanged. All 16 NFL and 15 college starts in the seven-day window matched the boards by ID, team order and kickoff. A subsequent NFL revision changed no approved input hashes and only revision metadata differed at the same clock.

Both frozen digests matched. All 17 graded games in the original 67 matched post-kickoff weekly finals and unique original archive scores. The other 50 were pending. All 603 result gaps were outside the sample. All four normalized leagues matched the parent at each build clock. No model, exclusion or grade changed.

At 360, 768 and 1280 pixels, private replays matched all 64 earlier and 32 remaining older NFL starts by ID. The refreshed recheck dialogs matched 16 NFL and 44 college listings by ID, time and window. The other recent NFL week had a start before its deadline. Simulated expiry preserved focus on return without changing data, notes or storage. All 33 scoped axe checks found no violations. All six Chromium suites and 104 unit and release tests passed, including public-file safety. Synthetic tests covered the exact deadline, microsecond boundaries, week zero, invalid inventory and both keyboard return paths.

Next, recheck the remaining 32 later NFL starts when their files advance. Show how many later games would need a refresh in weeks whose first kickoff still falls within 24 hours of the file update. Keep that advance notice separate from current warnings and next-kickoff reminders.

## Identify later kickoffs before the next game needs a refresh · December 17, 2026

Data health separates later games that would use a file over 24 hours old from weeks where the next kickoff already needs a refresh. The advance notice counts only starts after the deadline and opens the exact affected games. Focus follows the week when the clock moves it between lists, including on return from the dialog. Expiry sends focus to the inventory summary.

At 11:51 a.m. Eastern one NFL week had a next start within the file’s first 24 hours and 15 later starts after that mark. The next-kickoff reminders covered another 16 NFL and 44 college games. The remaining 32 later NFL starts still had older files. All 16 NFL and 15 college starts within seven days matched the boards by event ID, ordered teams and kickoff.

Both frozen hashes matched. Of the original 67 games, all 17 grades matched post-kickoff weekly finals and unique original archive scores. The other 50 were pending and all 603 result gaps were outside the cohort. Normalized data for all four leagues matched the parent at the same clock, preserving models, exclusions and adverse outcomes.

Private Chromium replays at 360, 768 and 1280 pixels verified all 75 reminder entries by ID, time and window and all 32 older starts by ID. Clock changes preserved keyboard return and kept each week in one visible group. All 27 scoped axe checks passed with no page overflow, network requests or changes to data, notes or storage. Synthetic tests covered shared deadlines, a one-microsecond difference, clock rollback and expiry. After an initial timeout, the test now waits for dialog removal before reopening. Three consecutive focused runs and all six Chromium suites passed. All 104 unit and release tests passed, including public-file safety.

Next, recheck the 32 later NFL starts when their files advance. In the notebook, flag saved upcoming football matchups whose weekly file would be over 24 hours old at kickoff. Require an exact weekly match and keep freshness separate from estimate eligibility and grading.

## Check weekly freshness for saved football matchups · December 17, 2026

Notebook now flags upcoming saved games with weekly files already over 24 hours old or due to cross that mark before kickoff. This includes notes without estimates. Expand the entry for exact UTC file times. Combine the recheck filter with team or event search and the result filter. The clock updates labels without changing grades. Focus returns to the filter if a focused row leaves its group.

At 12:57 p.m. Eastern all 16 NFL and 15 college starts in the seven-day window matched board IDs, team order and kickoff. No approved NFL input changed since the previous check. Of 48 later NFL starts, 32 still used older files. A subsequent board revision changed none of the 32 approved board files and only revision metadata differed in a same-clock rebuild.

Private replays used temporary synthetic notes and estimates for 64 NFL and 37 college starts with confirmed teams. Seven additional college starts had pending opponents. Independent file clocks identified 32 games with older files, 68 games needing a refresh before kickoff and one covered start. All three filters matched the expected IDs and counts at build time, after 25 hours, after two weeks and on rollback. At 360, 768 and 1280 pixels, 24 scoped axe checks found no violations. No page overflow, external requests or changes to data, notes or storage were observed.

Both frozen digests matched. All 17 grades in the original 67 matched post-kickoff weekly finals and unique original archive scores. The other 50 were pending and all 603 result gaps remained outside the cohort. All four normalized leagues matched the parent at the same clock. Models, exclusions and adverse results were preserved.

All six Chromium suites and 104 unit and release tests passed, including public-file safety. Synthetic fixtures covered equivalent offsets, a nanosecond mismatch, unresolved and reordered teams, invalid inventory, exact clock boundaries, filter combinations, an unsaved draft and unchanged scoring for a graded loss.

Next, recheck the remaining 32 later NFL starts when their files advance. For saved matchups whose scheduled kickoff passes while a review is open, show when to check for a missing result without assigning a score or altering the saved estimate.

## Check saved football results six hours after scheduled kickoff · December 17, 2026

Notebook now shows the number of score checks due and the next UTC check for matching games awaiting kickoff at build time. The weekly filter separates the first six hours after scheduled kickoff from checks already due. Games with fresh files at kickoff also qualify. The clock leaves build results, notes and scoring unchanged.

At 1:55 p.m. Eastern, all 16 NFL and 15 college starts in the seven-day window matched the boards by ID, ordered teams and kickoff. No approved NFL input changed since the previous check. Of 48 later NFL starts, 32 still used files over 24 hours old. Both frozen hashes matched. All 17 grades in the original 67 agreed with post-kickoff weekly finals and unique original archive scores. The other 50 remained pending and all 603 result gaps were outside the sample. All four normalized leagues matched the parent at the same clock. No model, exclusion or outcome changed.

Private replays used temporary synthetic entries for all 64 NFL and 37 college starts with resolved teams. Seven additional college starts had pending opponents. All five filter groups matched independently calculated event IDs and counts at build time, kickoff, one millisecond before and at the first six-hour check, after all checks and on rollback. All 101 individual deadlines matched. No grade, data, storage or notebook changes occurred. There were no external requests or page overflow.

All six Chromium suites passed at 360, 768 and 1280 pixels. All 36 scoped axe checks and 104 unit and release tests passed, including public-file safety. Synthetic cases covered checks one microsecond apart, keyboard focus, preserved draft text, notes without estimates and unchanged Brier scoring on a graded loss.

Next, recheck the remaining 32 later NFL starts when the weekly files advance. Extend the notebook reminder to games already in their first six hours at build time when the weekly evidence still shows no score. Preserve the existing evidence dialog and exclude games with an unverified final.

## Keep the original score check across notebook rebuilds · December 17, 2026

Saved football games missing a weekly score during the first six hours at build time now keep the scheduled kickoff plus six hours as their deadline. The reason must agree with the weekly file time. Conflicting gaps, overdue games and unverified finals stay outside these reminders. Weekly evidence retains its build-time label. Closing it preserves unfinished drafts and returns focus to the schedule filter if the row disappeared.

At 2:51 p.m. Eastern, all 16 NFL and 16 college starts in the seven-day window matched their boards by event ID, teams in order and kickoff. Of 48 later NFL starts, 32 still used files over 24 hours old. All four normalized leagues matched the parent at the same clock. Both frozen hashes matched. The original 67 retained 17 grades verified against post-kickoff weekly finals and unique original archive scores, with 50 pending. All 603 gaps were outside the cohort and none were overdue. No model, exclusion or result changed.

Separate simulated build clocks and temporary synthetic notebook entries kept 16 NFL and four college reminders in the first six hours and excluded 48 NFL and 17 college games already overdue at those simulated build times. Filter IDs, counts and next checks matched before and at the deadline, after all checks and after clock rollback. No grades or stored records changed. Synthetic regression tests covered a one-microsecond boundary, inconsistent evidence, Escape, Close and draft preservation.

The standalone build, 104 unit and release tests including public-file safety, all six Chromium suites at 360, 768 and 1280 pixels, 36 scoped axe checks and formatting checks for both edited scripts passed.

Next, recheck the 32 later NFL starts when weekly files change. Add a separate notebook filter for games already overdue at build time with a unique matching weekly gap. Keep these distinct from unverified finals and reminders that became due after the build.

## Separate overdue notebook scores from later reminders · December 17, 2026

Notebook now offers **Overdue at build** for saved games already missing a weekly score six hours or more after scheduled kickoff. The saved matchup, weekly listing, file time, missing-score reason and one unique result gap must agree. Notes without estimates qualify for the filter without gaining a grade. Device time cannot move a game into this group or count it again under **Score check due**.

At 3:48 p.m. Eastern, all 16 NFL and 16 college starts within seven days matched the boards by ID, ordered teams and kickoff. The approved football inputs were unchanged from the previous check. Of 48 later NFL starts, 32 still used files older than 24 hours. Both original cohort digests matched. All 17 grades in the original 67 agreed with post-kickoff weekly finals and unique original archive scores. The other 50 remained pending. All 603 gaps were outside the cohort and none were overdue. The four normalized leagues matched the parent at the same clock. Models, exclusions and results were unchanged.

Private simulations moved the build clock to six hours after a scheduled start in each league without changing source files. With temporary synthetic estimates for 64 NFL and 37 college games, the filter identified exactly 33 and 19 overdue games respectively. IDs and counts stayed correct before and at the next deadline, after all checks and on clock rollback. No grades, saved entries, source data or storage changed. Evidence dialogs returned keyboard focus. All 36 scoped axe checks passed.

The standalone build, 104 unit and release tests including public-file safety, all six Chromium suites at 360, 768 and 1280 pixels and formatting for the edited script passed. Synthetic tests cover absent, duplicate and inconsistent gaps, the six-hour boundary, combined filters and an overdue note as the only saved entry.

Next, recheck the 32 later NFL starts when the weekly files change. Let researchers find saved games with an unverified weekly final across the different archive reasons, using unique matching evidence and keeping those games separate from missing scores and verified grades.

## Find unverified football finals across archive reasons · December 17, 2026

Notebook now groups saved pregame estimates under **All unverified finals** when the weekly listing and one matching gap support the evidence dialog. Archive status and reason must agree with the same rules used in weekly comparisons. Each entry keeps its own reason. Selecting a schedule reminder alongside this group explains how to restore the results. No score or grade comes from this filter.

At 4:53 p.m. Eastern, all 16 NFL and 16 college starts within seven days matched the boards by ID, ordered teams and kickoff. Of 48 later NFL starts, 32 still used weekly files older than 24 hours. Both frozen digests matched. The original 67 retained 17 grades verified against post-kickoff weekly finals and unique original archive scores, with 50 pending. All 603 gaps remained outside the cohort and none were overdue. All four normalized leagues matched the parent at the same clock. Models, exclusions and outcomes were unchanged.

An independent review of weekly and archive records reproduced all gap reasons. A private replay used synthetic estimates for 208 NFL and 778 college finals with mapped teams. The combined filter matched exactly 83 NFL and 393 college IDs and reasons. The remaining 127 college gaps lacked a weekly team key and stayed outside the group. At each width, a dialog for each represented reason in each league returned focus correctly. Counts, personal scoring, saved entries and storage stayed unchanged. No external requests or page errors occurred.

The standalone build, 104 unit and release tests including public-file safety, all six Chromium suites at 360, 768 and 1280 pixels, 21 scoped axe checks and formatting for both edited scripts passed. Synthetic tests cover inconsistent archive labels, duplicate gaps, cutoff and schedule exclusions, a graded loss, draft retention and removal of stale filter options.

Next, recheck the 32 later NFL starts when weekly files change. Make weekly gaps with missing team keys easy to isolate in Data health so researchers can distinguish mapping problems from archive discrepancies. Keep these games unlinked until the weekly evidence supports an exact matchup.

## Identify missing weekly team keys in Data health · December 17, 2026

The result gap table now flags which named college team lacks a weekly identifier. The Weekly team keys filter works with week, timing, archive, frozen matchup, reason and event search. It distinguishes pending opponents from missing identifiers and retains the original archive reason. Preflight rejects malformed keys even if the other team has no key.

A synthetic regression reproduced a personal grading risk when another week supplied a name for an unresolved code. Notebook outcomes now require a resolved weekly pairing and distinct, uniquely mapped rated teams. No model, archive verification rule, prospective exclusion or recorded result changed.

At 5:59 p.m. Eastern, all 16 NFL and 16 college starts within seven days matched the boards by ID, ordered teams and kickoff. Of 48 later NFL starts, 32 still used files older than 24 hours. Both frozen hashes matched and all 17 grades agreed with post-kickoff weekly finals and unique original archive scores. The other 50 of the original 67 remained pending. All 603 gaps were outside the cohort and none were overdue.

Independent weekly checks identified 127 missing away keys across eight weeks. In a private Chromium replay, the filter returned the exact IDs for each week and all 127 together, leaving 393 other college gaps. None of the affected games supplied a notebook outcome. The NFL review omitted the control. Nine scoped axe checks passed. No external requests, page errors, storage changes or changes to saved records occurred. After a college basketball update, a fresh build and parent comparison at the same clock again found only the 127 new side flags across the four normalized leagues.

The standalone build, 108 unit and release tests including public-file safety, six Chromium suites at 360, 768 and 1280 pixels and formatting for the edited script passed.

Next, recheck the 32 later NFL starts when weekly files advance. Add week-level counts and direct links to missing-key gaps from the weekly inventory, preserving week zero and the full result totals. Linking affected games to team history still depends on complete weekly identifiers.

## Open missing-key result gaps from weekly files · December 17, 2026

The Data health inventory now counts games with missing team keys across the season’s result gaps. Affected weeks have a separate shortcut alongside the full review count. It opens the first matching range, clears conflicting filters and focuses Weekly team keys. Returning to the week preserves the selected range. A game with two missing keys counts once.

Private Chromium checks followed all eight affected college weeks at 360, 768 and 1280 pixels. All 127 IDs matched the named sides missing identifiers in the weekly sources. Each return restored keyboard focus, ordinary Review kept the full week total and no affected game supplied a notebook outcome. The NFL inventory had no missing-key shortcuts. All 27 scoped axe checks passed with no page errors, external requests or changes to data, notes or storage.

At 6:56 p.m. Eastern, all 16 NFL and 16 college starts within seven days matched their boards by ID, teams in order and kickoff. Of 48 later NFL games, 32 still used weekly files over 24 hours old. The college board and archive advanced while the weekly schedules remained unchanged. Both frozen digests matched. The original 67 retained 17 grades independently checked against post-kickoff weekly finals and unique original archive scores, with 50 pending. All 603 gaps remained outside the cohort and none were overdue. The four normalized leagues matched the parent at the same clock. No model, exclusion or result changed.

The standalone build, 108 unit and release tests including public-file safety, all six Chromium suites at three widths and formatting for both edited web files passed. Synthetic cases covered week zero, both sides missing, an individual final in a second week, conflicting filters, pagination, keyboard return and older reviews without flags.

Next, recheck the 32 later NFL starts when weekly files advance. In weekly comparisons, distinguish newly missing or restored team identifiers for unchanged listings when both reviews contain sufficient evidence. Treat absent metadata in older reviews as unknown and keep identity changes separate from score verification.

## Compare missing and restored college team keys · December 17, 2026

Weekly comparisons now identify the affected side when an unchanged college matchup loses or regains a team identifier. A side switch appears in both filters but counts once overall. Older reviews without the index report the comparison as unavailable. Key changes alone cannot verify a score.

At 8:02 p.m. Eastern, after an NFL board and archive refresh, all 16 NFL and 17 college starts within seven days matched by ID, ordered teams and kickoff. Of 48 later NFL starts, 32 still relied on weekly files over 24 hours old. Both frozen digests matched. All 17 grades in the original 67 matched post-kickoff weekly finals and unique original archive scores. The other 50 remained pending. All 603 result gaps were outside the cohort and none were overdue. The four leagues matched the parent at the same clock apart from the new availability index. Models, exclusions and adverse results were unchanged.

All 949 college statuses matched the weekly files. Both keys were present for 815 games, 127 lacked the away key and seven had a pending opponent. In a controlled replay, all 144 simulated changes appeared under the expected filters with unchanged timestamp warnings and no verification gains. These were test changes. All nine scoped axe checks passed at 360, 768 and 1280 pixels with no page errors, external requests or data, storage or note changes.

The standalone build, 108 unit and release tests including public-file safety, JavaScript formatting and six Chromium suites passed. The context suite timed out at desktop width during parallel execution and passed all three widths on its own.

Next, recheck the 32 later NFL starts when the weekly files advance. Distinguish college games that still lack the same key across comparable reviews from newly affected games, keeping unchanged gaps out of the change count.

## Follow up on college team keys missing in both reviews · December 17, 2026

Data health now lists unchanged timed matchups missing a key on the same side in both files. Filter by side or weekly timestamp, inspect both file times against kickoff and trace an exact event by keyboard. A side switch stays in the change list only. A partial restoration leaves the other side visible for follow-up.

Two private builds using the same pinned sources showed zero changed events. All 127 affected IDs matched away keys missing from the college weekly files and had unchanged timestamps. This checks repeat observations of the same files. It does not establish persistence after a source update. Nine scoped axe checks passed at 360, 768 and 1280 pixels with no external requests, page errors or changes to data, notes or storage. All four normalized leagues matched the parent at the same clock.

At 8:51 p.m. Eastern, 16 NFL and 17 college starts in the next seven days matched by ID, ordered teams and kickoff. Of 47 later NFL starts, 32 relied on weekly files over 24 hours old. Both frozen digests matched. The original 67 had 17 grades independently matched to post-kickoff weekly finals and unique original archive scores, 49 pending and one unverified NFL game. Its weekly file predated kickoff and supplied no score. It was within six hours of kickoff and had no notebook outcome. All 603 result gaps remained outside the original sample and none were overdue. No model, exclusion or adverse evidence changed.

The context suite initially timed out while testing a stale schedule action. The test now waits for the panel’s opening refresh before mutating the fixture. The affected scenario passed 12 consecutive runs. All six Chromium suites passed at all three widths, along with nine scoped accessibility checks, the standalone build, 108 unit and release tests including public-file safety, and JavaScript formatting.

Next, reconcile the unverified NFL start when a post-kickoff weekly update and original archive result are available. Recheck the 32 later starts as weekly files advance. For persistent college gaps, connect exact matches to the current result evidence while keeping future and unverified games distinct.

## Current result evidence for persistent college key gaps · December 17, 2026

Weekly comparisons now filter persistent team key gaps by the current result. Expand a reason for the current archive status and follow-up guidance. Earlier reviews cannot supply missing current evidence. Scores, notebook grades and weekly change counts stay independent of the filter.

At 9:51 p.m. Eastern, the private comparison returned all 127 expected college IDs under unverified finals. Each lacked an away identifier and an archive entry. Both builds used the same weekly files. No affected ID supplied a notebook outcome. The nine scoped axe checks passed at 360, 768 and 1280 pixels with no external requests, page errors or changes to the data, notes or storage. All four normalized leagues matched the parent at the same clock.

All 16 NFL and 17 college starts within seven days matched the boards by ID, ordered teams and kickoff. Of 47 later NFL starts, 32 still used files over 24 hours old. The NFL injury update supplied no new weekly schedule. Both frozen digests matched. All 17 graded outcomes in the original 67 agreed with post-kickoff weekly finals and unique original archive scores. Another 49 were pending and one NFL start remained unverified within six hours of kickoff with a pre-kickoff file. All 603 result gaps were outside the cohort and none were overdue. Models, exclusions and adverse results were unchanged.

The build, 108 unit and release tests including public-file safety, JavaScript formatting and all six Chromium suites passed. Synthetic checks covered conflicting filters, exact ID focus, reordered evidence, missing or inconsistent reasons, the six-hour boundary and a one-microsecond difference.

Next, check the NFL start for a post-kickoff weekly final and unique original archive score when sources advance. Recheck the 32 later NFL starts. For college gaps without an entry, separate missing archive weeks from missing events in available weeks so follow-up can target the right file.

## Archive week coverage in weekly comparison filters · December 17, 2026

Weekly changes and persistent college team keys now group unverified finals without an archive entry by current week file status. Each table counts its own IDs. An overdue game still needs a weekly score. Missing metadata leaves the broader result filter available.

At 9:56 p.m. Eastern, an independent check of file headers, game weeks and IDs across all supplied archives matched 208 weekly finals without an archive entry. NFL had 79 in absent weeks and two missing from available weeks. College had 122 in reconstructed weeks, four with uncertain week mappings and one missing from an available week. All 127 college IDs also lacked a team key. These are coverage findings only.

A controlled private replay omitted those IDs from an earlier listing to exercise weekly changes. These simulated additions returned the exact expected ID sets. A separate same-source comparison found zero changes and the same 127 college IDs in persistent keys. All 24 scoped axe checks passed at 360, 768 and 1280 pixels with no external requests, page errors or changes to data, notes or storage. The four normalized leagues matched the parent at the same clock.

All 16 NFL and 17 college starts within seven days matched by ID, ordered teams and kickoff. Of 47 later NFL starts, 32 still used files over 24 hours old. Both frozen digests matched. The original 67 retained 17 grades checked against post-kickoff weekly finals and unique original archive scores, 49 pending and one unverified NFL start with a pre-kickoff file. All 603 result gaps remained outside the cohort and none were overdue. No model, exclusion or adverse evidence changed.

The build, 108 unit and release tests including public-file safety, JavaScript formatting and all six Chromium suites passed. Next, reconcile the NFL start when a post-kickoff weekly final and original archive score arrive. Recheck later NFL starts as files advance. Track archive week coverage changes for unchanged unresolved IDs across reviews, distinguishing a newly supplied file from an actual recovered result.

## Archive week coverage changes for unresolved games · December 17, 2026

Data health now compares week file coverage when the same unverified final is missing from both archives. It separates affected games from distinct weeks, supports week and change filters and exact ID navigation, and shows the next check for each row. Contradictory week evidence and older gaps without IDs cannot establish a change.

A private replay with identical inputs found zero coverage changes. A second replay changed only earlier week labels. It returned the exact expected 81 NFL IDs across six weeks and 127 college IDs across eight weeks, with zero weekly changes, archive event status changes or verification gains. These were simulated file changes. All 15 scoped axe checks passed at 360, 768 and 1280 pixels with no external requests, page errors or changes to notes, data or storage. All four normalized leagues matched the parent at the same clock.

At 10:57 p.m. Eastern, 16 NFL and 17 college starts within seven days matched by ID, ordered teams and kickoff. Of 47 later NFL starts, 32 used files over 24 hours old. Both frozen digests matched. The original 67 retained 17 graded outcomes independently matched to weekly finals and unique original archive scores, 49 pending and one unverified NFL start with a pre-kickoff weekly file. All 603 gaps were outside the cohort and none overdue. Models, exclusions and adverse evidence were unchanged.

The standalone build, 108 unit and release tests including public-file safety, JavaScript formatting and six Chromium suites passed. The first context run missed a notebook deadline during simulated time advancement. The test now isolates page resume at the exact deadline without interval callbacks. It passed 15 focused repetitions and the full context rerun at all three widths.

Next, check the NFL start for a post-kickoff weekly final and a matching original archive result. Recheck the 32 later NFL starts as weekly files advance. When an archive entry appears for an unresolved game, show whether the earlier week file was available and why the current entry still fails verification.

## Isolate unusable football results and review newly available entries · December 17, 2026

The evaluator now checks archive schedule and score validity before reading result fields. Seven synthetic error cases that previously interrupted evaluation now leave affected games out of scoring. In a separate in-memory replay, substituting a null result for one graded NFL entry withheld that grade, removed the notebook outcome and preserved the other 29 NFL audit records. With unchanged inputs all four normalized leagues matched the parent at the same clock.

Weekly comparisons now filter newly listed archive entries that still lack verification. A controlled replay simulated earlier missing entries for 395 unresolved games. All IDs and reasons matched independent checks of current archive schedules, reconstruction flags and duplicate IDs. This simulated change produced zero verification gains. The same-source comparison showed no archive changes. All 12 scoped axe checks passed at 360, 768 and 1280 pixels with no external requests, page errors or changes to data, notes or storage.

At 11:51 p.m. Eastern, 16 NFL and 17 college starts within seven days matched by ID, ordered teams and kickoff. Of 47 later NFL starts, 32 still used files over 24 hours old. Both frozen digests matched. The original 67 retained 17 graded outcomes checked against post-kickoff weekly finals and unique original archive scores, 49 pending and one unverified NFL start with a pre-kickoff file. All 603 gaps remained outside the cohort with none overdue. Models, exclusions and adverse evidence were unchanged.

The standalone build, 110 unit and release tests including public-file safety, JavaScript formatting and six Chromium suites passed. Next, check the NFL start for a post-kickoff weekly final and original archive score when sources advance. Recheck the 32 later starts. Trace the reverse archive transition when an entry disappears, preserving the earlier exclusion and distinguishing a missing week from a missing event.

## Trace missing archive entries back to earlier exclusions · December 18, 2026

Data health now shows the earlier exclusion reason and current week coverage when a football archive entry disappears for an unchanged unverified final. Legacy gaps without IDs cannot supply earlier reasons. Contradictory file states cannot trigger week-specific advice.

An unchanged-source comparison showed no archive changes. A private replay simulated earlier conflicting entries for 81 NFL and 127 college finals absent from the current archives. All expected IDs appeared in the correct coverage groups with zero weekly changes or verification gains. All 15 scoped axe checks passed across 360, 768 and 1280 pixels with no external requests, page errors, overflow or changes to data, notes or storage. The standalone build, 110 unit and release tests including public-file safety, JavaScript formatting and six Chromium suites passed. Normalized data for all four leagues matched the parent at the same clock.

At 12:55 a.m. Eastern, 16 NFL and 17 college starts within seven days matched the board by ID, ordered teams and kickoff. Of 47 later NFL starts, 32 used files over 24 hours old. Both frozen digests matched. The original 67 retained 17 graded outcomes checked against post-kickoff weekly finals and unique original archive scores, 49 pending and one unverified NFL start with a pre-kickoff weekly file and no archive score. All 603 result gaps were outside the cohort and none overdue. Models, exclusions and adverse outcomes remain unchanged.

Next, check the unverified NFL start for a post-kickoff final and matching original archive score when the sources advance. Recheck the 32 later NFL starts and compare file freshness across reviews for later games outside the frozen sample.

## Compare football weekly file ages beyond seven days · December 18, 2026

Data health now compares later weekly schedules at the two saved build times, including games outside the frozen cohort. The comparison separates file age from timestamp direction, counts distinct stale weeks and explains exclusions. Age changes alone leave weekly change counts and grading untouched.

At 1:52 a.m. Eastern, all 16 NFL and 17 college starts within seven days matched the board by ID, team order and kickoff. Of 47 later NFL starts, 32 used files over 24 hours old across two weeks. All 47 were outside the frozen sample. Of 27 later college starts, 20 qualified for comparison and seven had unresolved teams. All 20 matched files were within 24 hours.

Using the same sources at two build times, the full and filtered ID order matched an independent weekly file check. All 12 scoped axe checks passed across 360, 768 and 1280 pixels with no overflow, page errors, external requests or changes to data, notes or storage. All four normalized leagues matched the parent at the same clock.

Both frozen digests matched. The original 67 retained 17 graded outcomes checked against post-kickoff weekly finals and unique original archive scores, 49 pending and one unverified NFL start with a pre-kickoff weekly file and no archive score. All 603 result gaps remained outside the cohort with none overdue. Models, exclusions and adverse outcomes were unchanged.

The standalone build, 110 unit and release tests including public-file safety, JavaScript formatting and six Chromium suites passed. Next, recheck the NFL final and original archive score when the sources advance. Track updates to the two older NFL files and distinguish newly resolved college opponents from other listing changes as the seven pending matchups acquire teams.

## Track pending college opponents across reviews · December 18, 2026

Weekly comparisons now distinguish partial, complete and reversed changes to pending college matchups. The listing filter shows available weekly key status and retains independent timestamp and result warnings. Revised kickoffs, moved weeks and conflicting opponents stay under ordinary changes.

At 2:48 a.m. Eastern, all 16 NFL and 17 college starts within seven days matched the board by ID, team order and kickoff. Two older weekly files still covered 32 of 47 later NFL starts. Of 27 later college games, four had one TBD and three had two. The unchanged-source comparison showed zero changed events. Simulated changes in both directions matched the seven expected IDs with no verification gains. All 12 scoped axe checks passed across 360, 768 and 1280 pixels with no overflow, page errors, external requests or changes to data, notes or storage.

Both frozen digests matched. The original 67 retained 17 graded outcomes independently checked against post-kickoff weekly finals and unique original archive scores, 49 pending and one unverified NFL start. That start crossed six hours with a pre-kickoff weekly file and no archive score. It was the only overdue game and the only frozen ID among 604 result gaps. Models, exclusions and adverse outcomes were unchanged.

All four normalized leagues matched the parent at the same clock. The standalone build, 110 unit and release tests including public-file safety, JavaScript formatting and six Chromium suites passed.

Next, recheck the overdue NFL game for a post-kickoff final and matching original archive score as sources advance. Show the current archive status alongside weekly timing in the overdue comparison so an archive score without a weekly final can be identified directly.

## Compare archive status for overdue football scores · December 18, 2026

Data health now filters unchanged overdue matchups by current archive status alongside file timing and delay reason. Games overdue in both reviews show both archive labels. Exact ID navigation focuses the filter hiding a match when the other filters agree.

At 3:50 a.m. Eastern, all 16 NFL and 17 college starts within seven days matched the board by ID, team order and kickoff. Two weekly files over 24 hours old covered 32 of 47 later NFL starts. Seven of 27 later college matchups still had pending opponents.

The overdue NFL game still had a pre-kickoff weekly file and no score in its unique original archive entry. It was the only frozen ID among 604 result gaps. Both frozen digests matched. The original 67 retained 17 graded outcomes independently checked against post-kickoff weekly finals and original archive scores, 49 pending and one unverified. Models, exclusions and adverse outcomes were unchanged.

A private replay returned the exact overdue ID with the actual No score label and again with a simulated Score recorded label. Both checks showed zero weekly changes and zero verification gains. All 12 scoped axe checks passed at 360, 768 and 1280 pixels without overflow, page errors, external requests or changes to data, notes or storage. All four normalized leagues matched the parent at the same clock.

The standalone build, 110 unit and release tests including public-file safety, JavaScript formatting and six Chromium suites passed. Next, check the overdue NFL start for a post-kickoff final and matching original archive score as the sources advance. For a previously overdue game that gains an unverified weekly final, surface its current exclusion reason in the delay table and preserve the earlier archive check.

## Preserve exclusion evidence for late football finals · December 18, 2026

The overdue comparison now groups late unverified weekly finals by current exclusion reason. It preserves the earlier archive check, compares weekly file times and links matching frozen gaps. Games with a final leave the current delay counts. A revised kickoff or pairing cannot qualify for this comparison.

A private in-memory replay supplied a synthetic post-kickoff weekly final for the overdue NFL game. The delay cleared, the missing archive score stayed visible and no grade or notebook outcome appeared. Frozen metrics and disposition counts stayed unchanged. All six scoped axe checks passed at 360, 768 and 1280 pixels with keyboard return, no external requests, page errors or overflow and no changes to notes, storage or review data. All four normalized leagues matched the parent at the same clock on unchanged inputs.

At 4:55 a.m. Eastern, the actual weekly file still predated kickoff and the unique original archive entry lacked a score. The game remained the only overdue listing and the only frozen ID among 604 gaps. Both frozen digests matched. The original 67 retained 17 graded outcomes independently checked against weekly finals and original archive scores, 49 pending and one unverified. Models, exclusions and adverse outcomes were unchanged.

All 16 NFL and 17 college starts within seven days matched the board by ID, team order and kickoff. Two weekly files over 24 hours old still covered 32 of 47 later NFL starts. Seven of 27 later college games had pending opponents.

The standalone build, 110 unit and release tests including public-file safety, JavaScript formatting and six Chromium suites passed. The initial context run caught a race in the saved schedule test. A delayed removal replay reproduced the failure. Waiting for the closed dialog element to be removed passed that replay, 15 focused runs and the full context rerun.

Next, recheck the NFL game when weekly or archive scores advance. Preserve the earlier exclusion reason when an unverified final is withdrawn and the weekly score becomes overdue again.

## Trace withdrawn football scores to their earlier exclusions · December 18, 2026

The overdue comparison now separates previously verified withdrawals from earlier unverified finals. It retains the checked earlier reason and archive status, includes withdrawn scores in current timing and archive filters and links only to current frozen gap evidence. A revised matchup cannot qualify.

A private replay simulated an earlier unverified final against the current scoreless weekly file. It showed the earlier missing archive score and the older current timestamp for the correct ID. The current gap opened and returned focus by keyboard. Neither review awarded a grade or notebook outcome. Frozen metrics and dispositions matched. The unchanged-source control showed zero weekly changes and one persistent delay. All 12 scoped axe checks passed at 360, 768 and 1280 pixels without external requests, page errors, overflow or changes to notes, data or storage.

At 5:53 a.m. Eastern, all 16 NFL and 17 college starts within seven days matched the board by ID, team order and kickoff. Two weekly files over 24 hours old still covered 32 of 47 later NFL starts. Seven of 27 later college matchups had pending opponents. The actual overdue NFL game still had a pre-kickoff file and no original archive score. It was the only frozen ID among 604 result gaps.

Both frozen digests matched. The original 67 retained 17 graded outcomes independently checked against weekly finals and unique original archive scores, 49 pending and one unverified. Models, exclusions and adverse outcomes were unchanged. All four normalized leagues matched the parent at the same clock.

The standalone build, 110 unit and release tests including public-file safety, JavaScript formatting and six Chromium suites passed. Next, recheck the NFL score and stale weekly files as sources advance. Compare weekly file freshness for unchanged matchups inside both seven-day windows even when board coverage stays the same.

## Compare weekly freshness across the seven-day football window · December 18, 2026

The private comparison now shows file age for unchanged matchups inside both windows, including games with unchanged board coverage. It counts distinct stale weeks and explains exclusions. Filter by age, timestamp direction and current coverage. Games entering the window have separate age and direction filters. Older files without timestamps retain coverage and show that timing is unavailable.

At 6:58 a.m. Eastern, all 16 NFL and 17 college starts in the next seven days matched the board by ID, ordered teams and exact kickoff. All 33 were in both reviews and had weekly files within 24 hours at both builds. Two older weekly files covered 32 of 47 later NFL starts. Seven of 27 later college starts had pending opponents.

Both frozen digests matched. The original 67 retained 17 graded games independently checked against post-kickoff weekly finals and unique original archive scores, 49 pending and one unverified. The overdue NFL game still had a pre-kickoff weekly file and no archive score. It remained the only frozen ID among 604 result gaps. The four normalized leagues matched the parent at the same clock. Models, exclusions and adverse outcomes were unchanged.

The standalone build, 110 unit and release tests including public-file safety, JavaScript formatting and all six Chromium suites passed. Twelve private and six synthetic scoped axe checks passed at 360, 768 and 1280 pixels. Keyboard lookup reached the intended table or blocking filter. No external requests, page errors, overflow or private replay changes to notes, storage or review data were observed.

Next, recheck the overdue NFL result and stale weeks when sources advance. Connect the freshness comparisons to the current frozen roster so reviewers can isolate affected original matchups without treating a changed kickoff or team order as an exact match.

## Identify original forecasts affected by stale weekly files · December 18, 2026

The private comparison now counts exact frozen matchups and their stale subset for games in both seven-day windows, games entering the window and later games. A revision shows the original teams and kickoff. An invalid current roster suppresses membership labels and keeps the weekly rows available. Imported forecasts cannot determine membership.

At 7:56 a.m. Eastern, all 16 NFL and 17 college starts in the next seven days matched the board by ID, ordered codes and kickoff. Of the 49 pending forecasts, 15 NFL and 16 college games matched in both windows and 18 college games matched later. None had weekly files over 24 hours old. Two stale files covered 32 of 47 later NFL starts, all outside the original sample. Seven of 27 later college starts had pending opponents. No games entered the window between the two builds, so entry behavior was tested with synthetic games.

Both frozen digests matched. All 17 grades in the original 67 agreed with post-kickoff weekly finals and unique original archive scores. The only frozen ID among 604 result gaps was still unverified. Its NFL weekly file predated kickoff and neither source supplied a score. All four normalized leagues matched the parent at the same clock. Models, exclusions and adverse results stayed unchanged.

The standalone build, 110 unit and release tests including public-file safety, JavaScript formatting and six Chromium suites passed. Independent replay matched the ordered IDs and filters. Twelve private and 18 synthetic scoped axe checks passed at 360, 768 and 1280 pixels. Keyboard lookup reached the blocking filter. No page errors, external requests, overflow or changes to notes, storage or review data were observed.

Next, recheck the missing NFL result and stale weekly files when sources advance. Follow earlier seven-day starts into result reconciliation by frozen identity, keeping revised or missing current listings separate from outcomes for the original matchup.

## Reconcile earlier starts with original forecast evidence · December 18, 2026

The private football comparison now filters earlier weekly starts and earlier college board-only starts by frozen identity. Grade and gap evidence require agreement among the earlier start, the current weekly listing and the current review’s original forecast. A revised listing can be inspected without attributing an outcome to it. Grade evidence rechecks the displayed matchup when opened.

At 8:49 a.m. Eastern, all 16 NFL and 17 college starts within seven days matched the board by ID, team order and kickoff. Two weekly files over 24 hours old covered 32 of 47 later NFL starts. Seven of 27 later college starts had pending opponents. All 49 pending forecasts matched weekly listings within the age limit.

Both original digests matched. The original 67 retained 17 grades checked against post-kickoff weekly finals and unique original archive scores, 49 pending and one unverified. The overdue NFL game remained the only frozen ID among 604 result gaps. Its weekly file predated kickoff and neither source supplied a score. The four normalized leagues matched the parent at the same clock. Models, adverse results and exclusions were unchanged.

The unchanged-source control had no elapsed starts. A simulated earlier schedule exercised all 17 current grades and the NFL gap, including a separate run with the three college games supplied only as earlier board cards. All 63 keyboard dialog checks returned focus. Nine private and 18 synthetic scoped axe checks passed across 360, 768 and 1280 pixels. No page errors, remote requests, overflow or changes to notes, storage or review data were observed.

The standalone build, 110 unit and release tests including public-file safety, JavaScript formatting and all six Chromium suites passed. Next, recheck the NFL gap and stale files when sources advance. Connect the overdue comparison to current grade evidence when a delayed score becomes verified, preserving tie exclusions and distinguishing revised games.

## Follow overdue games through verified finals · December 18, 2026

The private overdue table now counts late verified results separately from those with current grade evidence. The earlier archive filter follows unchanged games through continuing delays, unverified finals and verified results. Both weekly file times remain available. Ties, changed matchups, outside IDs and incomplete evidence cannot provide a grade link.

At 9:55 a.m. Eastern, all 16 NFL and 17 college starts within seven days matched the board by ID, ordered codes and kickoff. Two weekly files over 24 hours old covered 32 of 47 later NFL starts. Seven of 27 later college starts had pending opponents. All 49 pending forecasts matched current weekly schedules with files within the age limit.

Both frozen digests matched. The original 67 retained 17 independently verified grades, 49 pending and one unverified. The only frozen ID among 604 result gaps was the overdue NFL game. Its weekly file predated kickoff and neither source supplied a score. All four normalized leagues matched the parent at the same clock. Models, exclusions and adverse outcomes stayed unchanged.

The unchanged-source control showed zero weekly changes and one continuing delay. A simulated earlier review withheld the weekly scores for the 17 existing grades while retaining archive checks. The comparison recovered all 17 IDs and winners. All 51 keyboard dialog checks returned focus at 360, 768 and 1280 pixels. Six private and 12 synthetic scoped axe checks passed without external requests, page errors, overflow or changes to data, notes or storage. The standalone build, 110 unit and release tests including public-file safety, formatting and six Chromium suites passed.

Next, recheck the missing NFL result and stale weekly files as sources advance. Distinguish late verified finals with unchanged or older weekly timestamps from those backed by a newer file, so reviewers can isolate timing warnings without changing grades.

## Reconcile a delayed NFL final across two source updates · December 18, 2026

The private comparison now identifies new archive scores awaiting weekly finals. A weekly timestamp filter follows unchanged overdue matchups through verification. Same or older timestamps flag late finals for review without changing grades or exclusions.

The archive first gained a score while the weekly file still predated kickoff. Replaying that change produced one reminder and zero new verified results. The subsequent NFL refresh changed one weekly result. The final matched the original event, ordered teams, kickoff and archive scores. Both frozen digests matched. Independent checks confirmed all 18 grades and retained the previous 17 outcomes. The original 67 now have 49 pending and none unverified. Models and exclusions stayed unchanged.

At 10:59 a.m. Eastern, all 16 NFL and 17 college starts in the next seven days matched the board by ID, ordered teams and kickoff. The refresh brought all 15 pending NFL forecasts back within the 24-hour limit. All 34 pending college forecasts were also within it. The remaining 83 NFL and 520 college result gaps were outside the frozen cohort. No overdue scores remained at this build.

All four normalized leagues matched the parent at the same build time. The standalone build, 110 unit and release tests including public-file safety, formatting and all six Chromium suites passed. At 360, 768 and 1280 pixels the private replay linked both earlier states to the same verified grade. Simulated delays with unchanged timestamps preserved grade evidence. Scoped axe checks found no violations in the delay panel. Keyboard focus returned after closing dialogs. No external browser requests or data, note or storage changes were observed.

Next, check for schedule revisions and missing weekly finals as the 49 pending games start. Review the 208 missing archive entries by week for original evidence, keeping reconstructed records and unresolved identities excluded.

## Review finals missing from the archive by week · December 18, 2026

Data health now groups missing archive entries by schedule week, shows their share of unverified finals and directs reviewers to the next source check. Review opens the exact subset and the return button restores keyboard focus. Overdue starts stay separate.

At 11:52 a.m. Eastern, a season-wide comparison found 81 NFL finals across six weeks and 127 college finals across eight weeks without an archive ID. Of these, 79 were in absent weeks, 122 in reconstructed weeks, four in weeks with uncertain numbering and three in available weeks. None had an exact ordered-team and kickoff match elsewhere in the supplied archive. All 208 remain excluded and outside the frozen cohort.

All 16 NFL and 16 college starts in the next seven days matched the board by ID, ordered teams and kickoff. Both frozen digests matched. Independent checks confirmed 18 grades, 48 pending forecasts with weekly files within 24 hours and one unverified college start in the original 67. Its weekly file predated kickoff and the archive had no score. It had not reached the six-hour threshold. No model, exclusion or outcome rules changed.

All four normalized leagues matched the parent at the same clock. The standalone build, 110 unit and release tests including public-file safety, formatting and six Chromium suites passed. All 14 week shortcuts returned the expected IDs and restored focus at 360, 768 and 1280 pixels. All 12 scoped axe checks passed. No page errors, external browser requests, page overflow or changes to review data, notes or storage occurred in that replay.

Next, recheck the elapsed college start against a post-kickoff weekly final and original archive evidence when sources advance. The missing historical entries require original records before verification. Keep uncertain week mappings and reconstructed records excluded.

## Inspect frozen games before the six-hour check · December 18, 2026

Performance now isolates original matchups still awaiting a weekly score during the first six hours after scheduled kickoff. Weekly evidence shows the exact UTC timeline, archive status and next check. Opening the dialog revalidates the sources. The build group stays fixed across reminder changes, including when the active filter replaces the row.

At 12:54 p.m. Eastern, all 16 NFL and 16 college starts in the next seven days matched the board by ID, ordered teams and kickoff. Both frozen digests matched. Independent source checks confirmed 18 grades, 48 pending games with weekly files within 24 hours and one unverified college game in the original 67. Only that game qualified for early evidence. Its weekly file still predated kickoff and neither source supplied a score. The 208 historical finals without archive entries remained excluded. A subsequent NFL revision left all 21 approved file hashes unchanged.

All four normalized leagues matched the parent at the same clock. The standalone build, 110 unit and release tests including public-file safety, formatting and six Chromium suites passed. At 360, 768 and 1280 pixels, the private replay matched each timestamp and retained the same ID when the device reminder became due. Six scoped axe checks passed. Keyboard focus returned correctly without overflow, page errors, external browser requests or changes to review data, notes or storage.

Next, recheck the college game when the weekly or archive source advances. Require a matching post-kickoff weekly final and original archive evidence. If the game remains scoreless at six hours, check the transition to the overdue review without changing the frozen sample or treating a delay as a result.

## Find unchanged unverified forecasts across reviews · December 18, 2026

Performance now supports team and exact event searches within weekly files for games still unverified. The current result filter separates early score checks, overdue games and unverified finals. Expanded games show both build statuses alongside file times. Exact searches identify blocking filters. The comparison opens current weekly evidence before a score becomes overdue.

At 1:57 p.m. Eastern, 17 NFL and 16 college starts in the next seven days matched the board by ID, ordered teams and kickoff. Both frozen digests matched. Independent checks confirmed 18 grades, 48 pending forecasts with weekly files within 24 hours and one unverified college start in the original 67. Its weekly file still predated kickoff and the archive lacked a score. All 208 historical finals missing from the archive remained outside the cohort.

A private comparison found that game with zero frozen changes. A separate simulation advanced only the build clock to exactly six hours after kickoff. The same ID then opened the overdue review with no grade or metric change. Both paths passed at 360, 768 and 1280 pixels, including keyboard return, 12 scoped axe checks, unchanged data and storage, no page overflow, no page errors and no external requests.

All four normalized leagues matched the parent at the same clock. The standalone build, 110 unit and release tests including public-file safety, formatting and six Chromium suites passed. Next, recheck the college start when source records advance. Follow the first confirmed weekly final through the frozen comparison and preserve all exclusions if a score or identity differs.

## Weekly football games awaiting scores · December 18, 2026

Data health now lists games from scheduled kickoff to the six-hour check in deadline order. It includes weekly games outside the frozen sample. Early and due checks share file age, kickoff timing and validated archive evidence. Keyboard focus moves to the due summary when the last early game leaves.

At 2:51 p.m. Eastern, the next seven days matched by ID, ordered teams and kickoff for 17 NFL and 15 college starts. Both original digests matched. Independent checks across the 67 forecasts confirmed 18 grades, 47 pending games with weekly files within 24 hours and two unverified college games. Both weekly files predated kickoff and neither game had an archive score.

A private clock replay checked both deadlines and the additional game entering the list. The displayed IDs and order matched the weekly schedule at 360, 768 and 1280 pixels. Neither expanded list had a scoped axe violation. Stored notes and review data stayed unchanged. All four normalized leagues matched the parent at the same build time.

The standalone build, 110 unit and release tests including public-file safety, and six Chromium suites passed. A repeat run missed the Notebook deadline once. The isolated test passed 12 times. The suspended-page test now pins the clock to the exact deadline before dispatching the page event. Next, reconcile both college games when the weekly and archive sources advance. Keep each ungraded until matching evidence confirms a final and inspect any game still missing a score at six hours in a new build.

## Football point forecast coverage · December 18, 2026

Performance now accounts for verified finals at the one-hour and 24-hour cutoffs. Reviewers can distinguish one entry used twice from a later entry with the same or a different adjusted margin. A malformed numeric value excludes the selected forecast at that step without replacing it or discarding the verified final.

At 3:55 p.m. Eastern, all 17 NFL and 15 college starts in the next seven days matched by ID, ordered teams and kickoff. Both original digests matched. Independent checks confirmed 18 grades, 47 pending games with weekly files within 24 hours and two unverified college games in the original 67. Both still lacked archive scores and their weekly files predated kickoff. A later board revision left the approved input files unchanged.

Independent selection from the pinned logs matched every coverage count for both leagues. All four normalized leagues matched the parent at the same instant after removing only the new coverage field. Existing metrics, exclusions and prospective outcomes stayed unchanged.

The standalone build, 113 unit and release tests including public-file safety, six Chromium suites and formatting passed. Both football views passed keyboard and width checks at 360, 768 and 1280 pixels with no scoped axe violations in the retrospective section. Next, reconcile the two missing college results when source evidence advances. A reused log entry cannot establish update freshness. Independent forecast input timing still requires source lineage.

## Weekly football result validation · December 18, 2026

Preflight and the private season builder now validate the same weekly score candidates. The standalone check separates games in the first six hours from overdue scores and requests review for overdue games even in recent files. Malformed college completion flags, duplicate manifest IDs and invalid score pairs fail validation. Incomplete college games retain no running scores in the review.

At 4:47 p.m. Eastern, independent counts matched all 1,221 games across 34 weekly files. The next seven days matched by ID, ordered teams and kickoff for 18 NFL and 15 college starts. Both frozen digests matched. The original 67 retained 18 grades, 47 pending forecasts with weekly files within 24 hours and two unverified college games. Neither had an archive score or a post-kickoff weekly file.

All four normalized leagues matched the parent at the same instant. Private clock replays for each unresolved game showed no overdue gap one microsecond before six hours and an ungraded gap at six hours. These were simulations. The standalone build, 119 unit and release tests including public-file safety, and six Chromium suites passed.

Next, check the two college games when source files advance. Require matching archive and weekly evidence before grading. A weekly preflight pass alone cannot verify a final.

## Explain missing football results by event ID · December 18, 2026

Data health now names the filters hiding an exact event. Show this event preserves the search and matching selections and focuses the table. For events outside the gap list, the checked weekly index distinguishes verified finals, unknown times, upcoming games and games in the first six hours at build. A missing or inconsistent index leaves the status unavailable.

At 5:54 p.m. Eastern, all 18 NFL and 15 college starts in the next seven days matched by ID, ordered teams and kickoff. Both original digests matched. Independent checks confirmed 18 grades, 47 pending forecasts with weekly files within 24 hours and two unverified college games in the original 67. One had reached the six-hour threshold. Both weekly files predated kickoff and neither archive entry had a score.

All 67 ID searches passed in the private review at 360, 768 and 1280 pixels. The overdue event reopened with its compatible week filter intact. Escape restored focus. Twelve scoped axe checks found no violations. Review data, notes and storage stayed unchanged. All four normalized leagues matched the parent at the same clock and pinned revisions.

The standalone build, 119 unit and release tests including public-file safety, six Chromium suites and formatting passed. Next, check both college IDs against the next weekly and archive updates. Keep overdue games ungraded until the evidence agrees.

## Compare withheld football starts · December 18, 2026

Data health now shows both ordered team pairs, kickoffs and file times when the board and weekly schedule disagree. Search either listing or the difference. The weekly start determines coverage and the game remains withheld.

At 6:46 p.m. Eastern, all 18 NFL and 15 college starts in the seven-day window matched by ID, team order and kickoff. All four normalized leagues matched the parent at the same time and revisions. Both frozen digests matched. Independent checks of the original 67 confirmed 18 graded, 47 pending with weekly files within 24 hours and two unverified college games. One was overdue. Both weekly files predated kickoff and both archive scores were missing.

The standalone build, 121 unit and release tests including public-file safety and six Chromium suites passed. Simulated conflicts in both leagues at 360, 768 and 1280 pixels stayed withheld despite exact frozen matches. Six scoped axe checks found no violations. A second check at 6:51 p.m. Eastern found no scores for either game in the updated archive. Recheck both games after the next weekly or archive update. Keep them ungraded until the evidence agrees.

## Season-wide football coverage and score delays · December 18, 2026

Season preflight now counts stale seven-day starts, overdue games in stale weeks and overdue games whose file predates kickoff. It shares validation with the season build. Even a single-week check rejects college event IDs assigned to multiple weeks.

At 7:55 p.m. Eastern, independent counts covered 272 NFL and 949 college games in 34 weeks. All 18 NFL and 15 college starts in the seven-day window matched the board by ID, team order and kickoff. None relied on files over 24 hours old. Both season checks flagged older weeks elsewhere. The college check also flagged unresolved pairings, four internal week-number gaps and one overdue game. Numbering gaps alone do not prove missing games.

All four normalized leagues matched the parent at the same clock and revisions. Both frozen digests matched. The original 67 retained 18 grades, 47 pending forecasts and two unverified college games. Both weekly files predated kickoff and neither archive entry contained scores.

At 8 p.m. Eastern, one more college kickoff passed on the same inputs. All 32 remaining seven-day starts matched and had weekly files within 24 hours. The cohort now had 18 graded, 46 pending and three unverified games, one overdue. Next, check all three college IDs for matching weekly and archive results. Keep them ungraded until the evidence agrees.

The standalone build and 126 unit and release tests passed, including public-file safety. All six Chromium suites passed at 360, 768 and 1280 pixels.

## Filter games awaiting weekly finals · December 18, 2026

Data health now offers independent archive, weekly timing, frozen matchup and search filters during the first six hours and in later reminders. An exact search can identify a game that moved into reminders. The archive selection survives a return from Performance.

At 8:49 p.m. Eastern, all 19 NFL and 14 college starts in the seven-day window matched the board by ID, kickoff and ordered teams. Their weekly files were within 24 hours. All four normalized leagues matched the parent at the same clock and revisions. Independent checks confirmed both frozen digests and 18 graded, 46 pending and three unverified games in the original 67. Two were overdue. All three weekly files predated kickoff and the archive had no scores for those events.

The standalone build, 126 unit and release tests including public-file safety and all six Chromium suites passed. In a private replay at 360, 768 and 1280 pixels, advancing the device clock across the six-hour boundary preserved the review, notes and storage. Six scoped axe checks found no violations. Recorded archive scores awaiting weekly finals were tested with synthetic fixtures. Next, recheck the three college IDs when the weekly files or archive advance. Keep them ungraded until matching evidence arrives.

## Locate missing football games from Matchups · December 18, 2026

Exact Event searches now distinguish a card hidden by date from a game without a card. Matchups can open a withheld start, later or untimed listing, result gap or score check in Data health with the exact query focused. A verified weekly final carries no claim about grading.

At 9:47 p.m. Eastern, all 19 NFL and 14 college starts in the seven-day window matched by ID, ordered teams and kickoff. Weekly files for those starts were within 24 hours. Both original digests matched. Independent checks confirmed 18 graded, 46 pending and three unverified college games in the original 67. Two were overdue. All three weekly files predated kickoff and the archive lacked scores. Next, recheck all three when weekly or archive evidence changes. Keep them ungraded until matching results arrive.

All four normalized leagues matched the parent at the same clock and revisions. All 67 exact lookups passed at 360, 768 and 1280 pixels. Each unresolved game opened its own evidence by keyboard. Nine scoped axe checks on the missing-card view found no violations. Review data, notes and storage stayed unchanged. The standalone build, 126 unit and release tests including public-file safety and six Chromium suites passed.

## Protect schedule and forecast imports · December 18, 2026

Weekly preflight and private refresh reject repeated JSON fields before a later value can replace an event or score. The forecast and exclusion readers check required columns, header uniqueness, quoting and row width before grading. Synthetic tests cover masked exclusions, conflicting scores, escaped duplicate IDs and rejected builds. The standalone build, 131 unit and release tests including public-file safety and all six Chromium suites passed. With the same clock and source revisions the private review matched the parent byte for byte.

At 10:51 p.m. Eastern all 19 NFL and 14 college starts in the next seven days matched the board by ID, ordered teams and kickoff. Their weekly files were within 24 hours. Both frozen digests matched. Independent checks confirmed 18 graded, 46 pending and three unverified college games in the original 67. Two were overdue. All three weekly files predated kickoff and the archive lacked scores. Next, recheck these IDs when weekly or archive evidence advances. Keep them ungraded until matching results arrive.

## Review excluded board games · December 18, 2026

Data health now lists each excluded future football board game, the first failed check and the weekly schedule for that ID when available. Exact Matchups searches open the exclusion even outside the seven-day weekly window. The board and weekly lists can overlap. Neither changes grading.

At 11:51 p.m. Eastern, independent checks accounted for all 31 NFL and 34 college future board entries. None were excluded, so exclusion cases used synthetic fixtures. All 19 NFL and 14 college starts in the seven-day window matched by ID, ordered teams and kickoff. Their weekly files were within 24 hours. Both frozen digests matched. The original 67 retained 18 graded, 46 pending and three unverified college games, two overdue. All three weekly files predated kickoff and the archive lacked scores. Next, recheck the three IDs when weekly or archive evidence changes. Keep them ungraded until the sources agree.

At identical revisions and build time all four leagues matched the parent except for the new exclusion lists. The standalone build, 133 unit and release tests including public-file safety and six Chromium suites passed. Nine scoped axe checks across 360, 768 and 1280 pixels found no violations. Keyboard checks confirmed exact lookup, focus and reset without changing review data, notes or storage.

## Reconcile retrospective probability coverage · December 19, 2026

Performance now partitions reported weekly football finals into unverified games, verified exclusions and scored games. Unverified reasons link to filtered Data health rows. Verified games distinguish missing, late and flagged freezes, missing or mismatched live entries and entries first matching after the freeze. Existing archive and log counts remain separate.

At 12:51 a.m. Eastern, an independent replay reconciled all 1,114 weekly finals. All four leagues matched the parent at identical revisions and build time except for the new exclusion counts. Both original digests matched and the 67 prospective games retained 18 graded, 46 pending and three unverified. Two were overdue. The three college weekly files still predated kickoff and the archive lacked confirming scores. All 19 NFL and 14 college starts within seven days matched by ID, ordered teams and kickoff with weekly files within 24 hours. Next, recheck the three college IDs when either source advances. Require matching evidence before grading.

The standalone build, 135 unit and release tests including public-file safety and all six Chromium suites passed. At 360, 768 and 1280 pixels all 18 keyboard trips to unverified final groups and back preserved counts, focus, review data, notes and storage. Six scoped axe checks found no violations.

## Identify missing evidence for unverified forecasts · December 19, 2026

Performance now groups unverified frozen games by which source needs confirmation and separates genuine score disagreements from unusable archive values. Each shortcut keeps the search and focuses the result filter. The breakdown requires consistent evidence for every unverified game.

At 1:50 a.m. Eastern, independent checks confirmed both frozen digests and all 67 original games. The sample retained 18 graded, 46 pending and three unverified college games, two overdue at build time. All three needed both sources. The weekly updates predated kickoff and the archive lacked confirming scores. Next, recheck these IDs when the weekly or archive evidence advances. Keep them ungraded until both sources agree.

All 19 NFL and 14 college starts in the seven-day window matched by ID, ordered teams and kickoff. Their weekly files were within 24 hours. All four normalized leagues matched the parent at the same time and revisions. The standalone build, 135 unit and release tests including public-file safety and all six Chromium suites passed. At 360, 768 and 1280 pixels the private review retained the same evidence, grades, notes and storage across a simulated six-hour boundary. Six scoped axe checks found no violations.

## Review weekly result gaps by file age · December 19, 2026

Data health now filters unverified weekly finals and overdue games by the current age of the weekly file. Team result gaps also show age. Counts include every gap before filtering. The age check preserves valid ranges, supports exact event lookup and keeps a selected group visible at zero.

At 2:49 a.m. Eastern, all 19 NFL and 14 college starts in the seven-day window matched on event ID, ordered teams and kickoff with weekly files within 24 hours. Independent checks matched both frozen digests and all 67 games. The sample retained 18 graded, 46 pending and three unverified college games. All three were overdue and had weekly files within 24 hours that still predated kickoff. No matching archive score was available. Next, recheck both sources for those games when the weekly results or archive advances. Keep all three ungraded until the evidence agrees.

All four normalized leagues matched the parent at the same clock and revisions. The standalone build, 135 unit and release tests including public-file safety and six Chromium suites passed. At 360, 768 and 1280 pixels the private review moved the three games between age groups without changing grades, evidence, notes or storage. Six scoped axe checks found no violations.

## Protect kickoff identity and forecast cutoffs · December 19, 2026

Synthetic tests reproduced distinct instants collapsing to the same kickoff through fractional truncation and offset normalization. The importer now requires exact source timestamps and fixed-width UTC forecast minutes. A malformed archive kickoff leaves the weekly final unverified without affecting other games. The standalone build, 144 unit and release tests including public-file safety and all six Chromium suites passed. A separate preflight check confirmed that the diagnostic omitted the rejected value.

At 3:53 a.m. Eastern the private review matched the parent byte for byte at identical revisions and build time. Independent checks matched the 19 NFL and 14 college starts in the next seven days by ID, ordered teams and kickoff. Their weekly files were within 24 hours. Both frozen digests and all 67 original games matched. The sample retained 18 graded, 46 pending and three overdue unverified college games.

Next, recheck those three games when the weekly files or archive advance. The weekly updates still predated kickoff and the archive still lacked scores. Require matching final evidence from both sources before grading.

## Validate football forecast sources before grading · December 19, 2026

Refresh now rejects unknown exclusion leagues, ambiguous CSV headers, unknown log sources and invalid archive reconstruction flags. The first pass checks all archive weeks in each league before accepting results. Synthetic tests reproduced a missed exclusion, fallback to an older forecast and malformed flags being treated as original evidence.

Both current and pinned private reviews matched their parent builds byte for byte at the same clock. Independent checks reproduced the reconstructed, flagged or late log counts and duplicate and reconstructed archive exclusions. The standalone build, 150 unit and release tests including public-file safety and all six Chromium suites passed. The archive browser suite timed out on the notes field once during parallel execution and passed four consecutive standalone runs at 360, 768 and 1280 pixels.

At 4:51 a.m. Eastern, the 19 NFL and 14 college starts in the next seven days matched by event ID, ordered teams and kickoff. Their weekly files were within 24 hours. Both frozen digests and all 67 original games matched. The cohort retained 18 graded, 46 pending and three overdue college games without confirmed results. Next, check for newer weekly finals and matching original archive scores. All three weekly updates still predated kickoff and the archive lacked scores.

## Anticipate weekly file expiry and score checks · December 19, 2026

Single-week and season preflight now count currently fresh seven-day listings that would have a file over 24 hours old at kickoff without another update. For games in the first six hours without a weekly final, the checks distinguish files generated before, at and after kickoff, show stale exposure and count six-hour checks due within the next hour. These advisories preserve exit status and scoring.

At 5:53 p.m. Eastern, independent checks matched all 19 NFL and 16 college starts in the seven-day window on event ID, ordered teams and kickoff. All had weekly files within 24 hours. Without an update, 18 NFL and 15 college starts would exceed that limit at kickoff. The full-season checks still warned about older weeks, college pairing gaps and week numbering gaps.

Compared with the 4:51 a.m. Eastern review, the three previously overdue college games had matching weekly and original archive finals. Both frozen digests and all 67 games matched. The cohort now has 21 graded, 43 pending and three newly started unverified games. No grades were withdrawn or winners reversed. All three new gaps had pregame weekly files and no archive scores. Next, recheck both sources, starting with the one college game reaching the six-hour threshold within an hour of the build. Timing alone cannot verify a result.

The standalone build, 152 unit and release tests including public-file safety, 297 additional synthetic timing combinations and all six Chromium suites passed. Both league comparisons passed at 360, 768 and 1280 pixels without changing the review, notes or storage. The private HTML matched the parent byte for byte at identical source revisions and build time.

## Find weekly score checks due within one hour · December 19, 2026

Data health now counts and filters six-hour checks due within the next hour. A game enters this window exactly five hours after scheduled kickoff. The filter refreshes even when no game enters or leaves the early list. Search, file timing, frozen matchup and archive filters still apply.

At 6:56 p.m. Eastern, all 19 NFL and 16 college starts in the next seven days matched on event ID, ordered teams and kickoff. All weekly files were within 24 hours. Without another update, files for 18 NFL and 15 college starts would exceed that age by kickoff.

Compared with the 5:53 p.m. review, both frozen digests and all 67 original matchups checked out. The same 21 games were graded, 43 pending and three unverified. No grades changed. The overdue college game now has an archive score, but its weekly file predates kickoff. Next, check for a matching weekly final and recheck both sources for the two other games, whose archives still lacked scores.

The standalone build, 152 unit and release tests including public-file safety and all six Chromium suites passed. Keyboard and comparison checks passed in both leagues at 360, 768 and 1280 pixels. Axe found no violations in the expanded early list at those widths. The normalized data matched the parent at identical revisions and build time.

## Prevent rounded archive values from qualifying · December 19, 2026

Synthetic cases in both football leagues reproduced fractional archive scores rounding into agreement with weekly finals. Archive checks now validate the exact decimal score before comparison and the exact probability range before retrospective scoring. An invalid probability preserves the independently verified final and point evaluation. College archive IDs must match the weekly format before the duplicate scan.

At 7:58 p.m. Eastern, the 19 NFL and 16 college starts in the next seven days matched across sources by ID, team order and kickoff. All had weekly files within 24 hours. Without further updates, files for 18 NFL and 16 college games would exceed 24 hours at kickoff.

Both original digests and all 67 frozen matchups matched. Since the 6:56 p.m. review, one college game moved from pending to unverified. The cohort has 21 graded, 42 pending and four unverified. No grade changed. Next, check the overdue college game for a weekly final matching its archive score. All four weekly files predated kickoff and the other three archive scores were absent.

The standalone build, 156 unit and release tests including public-file safety, and all six Chromium suites passed. Independent rational comparisons passed for 4,530 synthetic score checks and 2,265 probability checks. Both private reviews matched their parent builds byte for byte at identical input revisions and clocks.

## Locate schedule-only games from Matchups · December 19, 2026

Football Matchups now filters cards by schedule source and links a schedule-only game to its exact coverage row when both views agree. Date and exact event searches explain which filters hide the game. A blocked autosave restores the previous source selection.

At 8:53 p.m. Eastern, 17 of 19 NFL and all 16 college weekly starts in the seven-day window matched the board. The other two NFL starts matched at 7:58 p.m. but disappeared from the board. Their weekly teams and kickoffs were unchanged. Both remained accessible as schedule-only cards outside the original cohort. All 35 starts had weekly files within 24 hours, and all would need a newer file to stay within that limit at kickoff.

Both frozen digests and all 67 original matchups matched. One NFL game moved from pending to unverified. The cohort retained 21 graded, 41 pending and five unverified games with no withdrawn grades or winner reversals. Next, recheck the two absent board entries and seek weekly finals for all five games. The overdue college game still has only an archive score. The other four lack archive scores.

The standalone build, 156 unit and release tests including public-file safety, and all six Chromium suites passed. A synthetic notebook navigation test needed an empty outcomes map in its fixture. The corrected context suite passed at 360, 768 and 1280 pixels. Both schedule-only cards opened their exact coverage rows at all three widths. Axe found no violations in the tested football filters and filtered views. Comparisons in both leagues preserved notes and storage. Normalized data matched the parent for both private reviews.

## Reconcile later weekly starts with the board · December 19, 2026

Data health now filters weekly games beyond seven days by board coverage. Withheld listings show the first failed check, board codes and both exact kickoff times. The weekly list remains usable when coverage cannot be validated.

At 11:54 p.m. Eastern, all 64 later weekly starts reconciled by ID. The NFL had 10 matched and 32 without an upcoming board entry. College had 16 matched, five without an upcoming entry and one withheld for a pending opponent.

Inside seven days, 17 of 19 NFL starts and all 16 college starts matched. Both NFL games missing at 8:53 p.m. returned while two different games lost board coverage. All weekly kickoffs stayed the same. Both missing games remained available as schedule-only cards outside the frozen sample. All 35 weekly starts had files within 24 hours and would need updates to stay within that limit at kickoff.

Both digests and all 67 frozen matchups matched. The cohort retained 21 graded, 41 pending and five unverified games with no grade changes. All five weekly files predated kickoff. Two overdue college games had archive scores only. One overdue NFL game and two more recent starts lacked archive scores. Next, check newer weekly files for matching finals, recheck coverage by ID and revisit the pending opponent when the teams are confirmed.

The standalone build, 156 unit and release tests including public-file safety, and six Chromium suites passed. The synthetic test now waits for the filter to appear after opening the list. At 360, 768 and 1280 pixels, the filtered IDs matched the source schedules, axe found no violations in the expanded list and browsing preserved notes and storage. Normalized review data matched the parent at both snapshot times.

## Check later board changes across reviews · December 20, 2026

The weekly file age comparison now shows lost and gained board matches separately, including cases where the total stays the same. Games entering the seven-day window show earlier board coverage when available. Missing or inconsistent exclusion details disable the later board comparison while preserving weekly ages.

Comparing 11:54 p.m. Eastern on December 19 with 12:52 a.m. on December 20, 58 of 64 later weekly starts had confirmed team codes and unchanged schedules. Across both reviews, 26 stayed matched and 32 had no upcoming entry. Six college starts had unresolved opponents. In the next seven days the same two NFL games remained schedule only. All other 33 starts matched. All 35 games had weekly files within 24 hours at the second build. Without updates, those files would exceed that age by kickoff.

Both original digests and all 67 frozen matchups checked out. All 21 grades, 41 pending games and five unverified games stayed unchanged. Two overdue college games had archive scores only. An overdue NFL game and two more recent starts lacked archive scores. Next, recheck the college start approaching six hours, seek newer weekly finals for all five and compare coverage after the next board update.

The standalone build and 156 unit and release tests passed, including public-file safety. All six Chromium suites passed at 360, 768 and 1280 pixels after changing the duplicate schedule test to wait for the expected two rows and rerunning the season suite. Independent source checks matched every eligible ID at each width. Axe found no violations in the expanded later comparison. Browsing preserved notes and storage, and both normalized snapshots matched the parent at fixed build times.

## Prevent verification with unresolved team codes · December 20, 2026

A synthetic final with identical missing team codes in the weekly file and archive passed verification before this fix. The two sides now need distinct usable codes. Affected finals stay in result gaps with the score hidden. Board and schedule-only cards use the same check. Duplicate and reconstructed archive exclusions keep precedence.

At 1:51 a.m. Eastern the same two NFL starts remained schedule only. The other 17 NFL and all 16 college starts within seven days matched. All 35 had weekly files within 24 hours. Both original digests and all 67 prospective matchups matched. The 21 grades, 41 pending games and five unverified games remained unchanged from 12:52 a.m. A third college game crossed six hours without a weekly final. Two overdue college games had archive scores only. The remaining college game and both NFL games lacked archive scores. Next, check the second NFL game approaching six hours and seek fresh weekly finals and matching archive scores for all five.

Independent checks confirmed distinct codes and matching archive scores for all 514 verified weekly finals. Both normalized reviews matched the parent at identical clocks and input revisions. The standalone build, 161 unit and release tests including public-file safety, 65,536 synthetic code comparisons and all six Chromium suites passed. The context suite passed on rerun with a text assertion replacing a script wait blocked by the page security policy. At 360, 768 and 1280 pixels, axe found no violations in the expanded result gaps. Comparing grades preserved notes and storage.

## Group overdue football scores by week and evidence · December 20, 2026

Data health now lists weeks with overdue games in order of earliest outstanding kickoff. Choose a count to review games needing a weekly final alone or evidence from both sources. The evidence filter also separates unverified finals needing archive confirmation from genuine score disagreements. Keyboard navigation returns to the selected week and source.

At 2:50 a.m. Eastern the second NFL game had reached six hours without a weekly score. Both overdue NFL games and one college game needed both sources. Two other college games still had archive scores only. All five weekly updates predated kickoff. Both frozen digests and all 67 original matchups matched. The 21 graded, 41 pending and five unverified games retained their dispositions and winners from 1:51 a.m.

The same two NFL games remained schedule only. All other 33 weekly starts within seven days matched the board. All 35 had files within 24 hours. Next, seek post-kickoff weekly finals for all five overdue games, matching archive scores for the three lacking them and a board update for the two missing NFL entries.

Independent source checks accounted for all 608 result gaps across both leagues, including 603 unverified weekly finals. Both normalized reviews matched the parent at the same inputs and clocks. The standalone build, 161 unit and release tests including public-file safety and six Chromium suites passed. Axe caught a mismatch between the visible and accessible button names. After correction, the expanded overdue and result gap sections passed axe and keyboard checks at 360, 768 and 1280 pixels. The context suite passed again. Notes and storage stayed unchanged.

## Flag unusable team codes before building a football review · December 20, 2026

Synthetic checks reproduced both a preflight pass followed by a missing college abbreviation error and a passing NFL season check with repeated codes. Weekly and season preflight now count affected games and flag them for review. An omitted abbreviation preserves the scheduled game without enabling a matchup or a verified result.

At 5:48 a.m. Eastern, independent counts across 272 NFL and 949 college listings found six affected games, all college starts with pending opponents beyond seven days. All 35 nearer starts had usable codes and weekly files within 24 hours. The board matched 17 of 19 NFL and all 16 college starts. Both frozen digests and all 67 original matchups checked out. The cohort retained 21 grades, 41 pending and five unverified games. All five were overdue with pre-kickoff weekly files. Two had archive scores only.

The standalone build and 164 tests passed, including the public-file check. The private football HTML matched the parent byte for byte with the same inputs and clock. Browser suites were unavailable because the Chromium executable was missing and the Playwright download returned HTTP 403.

Next, recheck the two missing NFL board entries and six pending college opponents. Seek post-kickoff weekly finals for all five overdue games and archive scores for the three still missing them.

## Prioritize football files for rechecking · December 20, 2026

Season preflight now supports `--recheck` to group schedule and missing-score warnings by week. Immediate problems come first. Remaining weeks follow the earliest approaching check. The command reads local files only.

At 6:48 a.m. Eastern, independent source counts matched the queue. NFL week 15 had two overdue scores and 13 upcoming starts needing a refresh before kickoff. Week 16 had six such starts. College week 20 had three overdue scores and 16 such starts. All 35 starts still had files within 24 hours. The same two NFL starts remained schedule only.

Compared with 5:48 a.m., one more college archive score appeared. All three overdue college games now have archive scores only. The two overdue NFL games still need both sources. All five weekly updates predated kickoff. Both frozen digests and all 67 original matchups matched. All outcomes and grades stayed unchanged with 21 graded, 41 pending and five unverified.

The standalone build and 168 tests passed, including public-file safety. The private football HTML matched the parent byte for byte using identical inputs and clock. Chromium was unavailable for browser checks.

Next, seek post-kickoff weekly finals for all five games and archive confirmation for both NFL games. Recheck the two NFL board gaps and file ages when the weekly sources update.

## Preserve paired football errors across numeric extremes · December 20, 2026

Synthetic tests reproduced malformed point cells entering the sample and finite errors yielding zero or infinite root mean square errors. The evaluator now checks the selected cells, rescales extreme errors without dropping games and reconciles the paired counts. Only the 24-hour comparison is excluded if the change itself cannot be represented.

At 7:53 a.m. Eastern, the board matched all 19 NFL and 16 college starts within seven days. The two NFL gaps from 6:48 a.m. closed without changes to IDs, teams or kickoff times. Weekly files for all 35 were within 24 hours but would exceed that age by kickoff without updates.

Both overdue NFL games gained archive scores. All five overdue games now have archive scores only and weekly files generated before kickoff. Both frozen digests and all 67 original matchups matched. The 21 graded, 41 pending and five unverified games retained their dispositions and outcomes. Next, seek post-kickoff weekly finals for all five, check archive agreement before grading and recheck weekly freshness before the upcoming starts.

The standalone build and 172 tests passed, including public-file safety. Private football HTML matched the parent byte for byte using identical inputs and clock. Chromium was unavailable for browser checks.

## Reject contradictory college football results · December 20, 2026

A synthetic in-progress score previously passed as a weekly final when its completion flag was true. Weekly validation now rejects conflicting status and completion evidence before archive matching. Single-week, season and recheck commands rejected the synthetic conflict without printing records or partial counts.

At 8:54 a.m. Eastern, all 949 college listings had consistent status and completion fields. The board matched all 19 NFL and 16 college starts within seven days. All 35 weekly listings still had files within 24 hours but would exceed that age by kickoff without updates. Both frozen digests and all 67 matchups checked out. Compared with 7:53 a.m., all 21 graded, 41 pending and five unverified games retained their dispositions and outcomes.

The standalone build and 175 tests passed, including public-file safety. The complete private football HTML matched the parent byte for byte with the same inputs and clock. Chromium was unavailable for browser checks.

Next, recheck weekly freshness and seek post-kickoff weekly finals for all five overdue games. All five still had archive scores only. Require status consistency and matching evidence before grading.

## Reconcile previously overdue football games · December 20, 2026

Season preflight now compares two local snapshots with `--recheck --compare`. It follows the original overdue games across weeks, separates new weekly scores from changes in identity or file time and keeps missing listings visible. The comparison uses aggregate counts and does not grade games.

At 9:48 a.m. Eastern, all three college games overdue at 8:54 a.m. had newer weekly finals. Independent checks confirmed exact frozen matchups, unique original archive entries and matching scores. The two overdue NFL games still had archive scores only and unchanged weekly files from before kickoff. Both frozen digests and all 67 matchups matched. The cohort now has 24 graded, 41 pending and two unverified games. The 21 previously graded games retained their weekly scores.

All 19 NFL and 16 college starts within seven days matched the board. Every weekly file covering these starts was within 24 hours but would exceed that age by kickoff without an update. Next, recheck NFL weeks 15 and 16 as their files reach 24 hours around 10:52 a.m. Eastern and seek post-kickoff finals for both overdue games. Require archive agreement before grading.

The standalone build and 179 tests passed, including public-file safety. Both normalized football reviews matched the parent with identical inputs and clock. The browser suite could not launch because Chromium was missing.

## Reconcile schedule freshness across seven-day windows · December 20, 2026

Season preflight now includes `schedule_7d` with `--recheck --compare`. It separates changes in weekly file age from games entering or leaving the window, replaced listings and revised matchups. An older timestamp for a shared start triggers review even when both files are recent.

Compared with 9:48 a.m. Eastern, the NFL revision available at 10:53 a.m. had crossed the 24-hour limit for all 19 upcoming starts. The next revision appeared at 10:55 a.m. with files generated at 10:51 a.m. The comparison correctly moved all 19 back to recent with newer timestamps. The 16 college starts remained recent. Both checks matched all 35 starts to the board.

Both overdue NFL games gained weekly finals. Independent checks confirmed both scores against unique original archive entries, exact kickoffs and ordered teams. Both frozen digests and all 67 matchups matched. All previously graded scores were retained. The cohort now has 26 graded, 41 pending and none unverified. This is a partial sample.

The standalone build and 182 tests passed, including public-file safety. Both normalized football reviews matched the parent at each fixed clock with the corresponding inputs. Chromium was unavailable for the browser suite.

Next, recheck the seven NFL and 16 college starts whose files would exceed 24 hours by kickoff. Check subsequent results against both sources after kickoff and retain all exclusions.

## Flag changed or withdrawn weekly football scores · December 20, 2026

A synthetic winner reversal passed the previous season comparison with an empty recheck queue. The same input now flags the affected week and exits nonzero. The optional comparison also detects changes involving ties, score revisions with the same winner, withdrawals before six hours and older files. A new final cannot offset a lost one in the diagnostic.

Independent comparison of the 10:53 a.m. and 11:52 a.m. Eastern snapshots confirmed 209 unchanged NFL weekly scores, two additions and 911 unchanged college weekly scores. At 11:54 a.m. all 1,122 weekly candidates remained unchanged. These are source counts only. Separate archive and frozen roster checks retained 26 grades and 41 pending matchups across the original 67 games. Both frozen digests matched.

All 19 NFL and 16 college starts within seven days matched the board and had recent weekly files. Next, recheck the seven NFL and 16 college starts whose files would exceed 24 hours by kickoff. Review any score changes against the original archives before grading.

The standalone build and 185 tests passed, including public-file safety. Both normalized football reviews matched the parent at both fixed clocks with the corresponding inputs. The browser suite could not launch because Chromium was missing.

## Prevent silent fallback to older football forecasts · December 20, 2026

A newer synthetic forecast with a trailing space in its ID previously left an older prediction eligible. The evaluator now rejects malformed live keys and season fields before cutoff selection. It checks all archive identities before verification and rejects files changed between validation and scoring. Existing exclusions and the original prospective panel remain intact.

At 12:52 p.m. Eastern, independent checks covered 13,303 log rows and 980 archive entries. Both normalized football reviews matched the parent at the same clock and inputs. Both frozen digests and all 67 matchups checked out, with 26 graded and 41 pending. All 19 NFL and 16 college starts within seven days matched the board and had recent weekly files.

The standalone build and 190 tests passed, including public-file safety. Chromium was unavailable for browser checks. Next, check the afternoon starts for post-kickoff weekly finals and archive agreement. Recheck the seven NFL and 16 college starts whose weekly files would exceed 24 hours by kickoff.

## Show pending weekly score checks from kickoff · December 20, 2026

The local recheck queue previously omitted score deadlines more than an hour away. It now shows each week's earliest six-hour check from kickoff, how many games reach it together and whether weekly files predate, coincide with or follow kickoff. Early reminders remain advisory.

At 1:53 p.m. Eastern, eight NFL games had reached kickoff with pre-kickoff weekly files and no archive scores. Independent timing checks confirmed a shared deadline 307 minutes away. Both frozen digests and all 67 original matchups matched. The cohort retained 26 grades, with 33 pending and eight unverified. None was overdue. All 17 NFL and 16 college starts within seven days matched the board with recent weekly files.

The standalone build and 193 tests passed, including public-file safety. Both normalized football reviews matched the parent at the same clock and inputs. Chromium was unavailable for browser checks.

Next, seek post-kickoff weekly finals and matching original archive scores for all eight games. If still missing, their six-hour checks fall at 7 p.m. Eastern. Recheck the 13 NFL and 16 college starts whose files would exceed 24 hours by kickoff.

## Track previously unscored starts across weekly updates · December 20, 2026

A synthetic replacement game kept the first-six-hour total unchanged and previously passed the comparison. Season preflight now flags the missing original listing. The optional comparison follows each earlier unscored start by original week and distinguishes revised matchups, new weekly scores, games still waiting and games reaching six hours.

At 2:54 p.m. Eastern, all eight NFL starts awaiting scores at 1:53 p.m. still had the same pre-kickoff weekly timestamps and no archive scores. None was overdue. Both frozen digests and all 67 original matchups matched. The cohort retained 26 grades, 33 pending and eight unverified games. All 17 NFL and 16 college starts within seven days matched the board with recent weekly files.

The standalone build and 196 tests passed, including public-file safety. Both normalized football reviews matched the parent at the same clock and inputs. Chromium was unavailable for browser checks.

Next, verify any new weekly finals against matching original archive scores. The eight NFL games reach six hours at 7 p.m. Eastern if still unscored. Recheck the 13 NFL and 16 college starts whose files would exceed 24 hours by kickoff.

## Withhold football cards with conflicting team names · December 20, 2026

A synthetic longer school name previously passed the board check for a shorter school. Missing and nontext labels could also stop the whole review. The builder now withholds the affected card and keeps the original weekly identity. Independent checks matched all 80 displayed team labels at 3:53 p.m. Eastern, including nine college labels where a shorter rated name also fit.

Compared with 2:54 p.m., 12 NFL week 16 games disappeared from the board. All 12 retained their IDs, ordered teams and kickoff times and remained visible as schedule-only cards. The board matched the other five NFL and all 16 college starts within seven days. All 33 starts had recent weekly files. Both frozen digests and all 67 matchups checked out. The cohort retained 26 grades, 33 pending and eight unverified games. The eight still had pre-kickoff weekly files and no archive scores.

The standalone build and 200 tests passed, including public-file safety. Both normalized football reviews matched the parent at the same clock and inputs. Chromium was unavailable for browser checks.

Next, check whether the 12 NFL board entries return and seek matching weekly and archive finals for the eight earlier starts. Recheck the 13 NFL and 16 college starts whose files would exceed 24 hours by kickoff.

## Show football coverage when a private review is saved · December 20, 2026

Added `--coverage` to the refresh and local season commands. After a successful save, the summary shows board matches, schedule-only cards, hidden games and weekly file age by week. It also separates early and overdue missing finals and identifies how many have only an archive score.

At 4:51 p.m. Eastern, all 14 NFL week 16 starts within seven days were missing from the board and visible as schedule-only cards. The other two NFL and all 16 college starts matched. All 32 starts had recent files. Fifteen NFL and 16 college starts would exceed 24 hours by kickoff without an update.

Both frozen digests and all 67 matchups checked out. The cohort retained 26 grades, 30 pending and 11 unverified. The eight earlier NFL games and three later starts still had pre-kickoff weekly files and no archive scores. None was overdue.

The standalone build and 204 tests passed, including public-file safety. Independent counts matched the summary. The private football HTML matched the parent byte for byte at a fixed clock. Chromium was unavailable for browser checks.

Next, seek matching weekly and archive finals for all 11 games and recheck week 16 board coverage. The first eight games reach six hours at 7 p.m. Eastern if still unscored.

## Validate football board IDs and kickoff evidence · December 20, 2026

Closed a path that let placeholder college IDs produce board-only cards. Invalid supplied IDs and malformed times now stop the review. Elapsed and undated copies of the same event give a consistent reason in either order. A single upcoming copy still takes precedence.

At 5:47 p.m. Eastern, the seven-day check found 14 NFL week 16 starts absent from the board. All 14 remained visible as schedule-only cards. The other two NFL starts and all 16 college starts matched. All 32 weekly listings had files within 24 hours. Without updates, 15 NFL and 16 college listings would exceed that limit by kickoff.

Verified the frozen digests, all 67 matchups and the 26 grades against weekly and archive evidence. Thirty remained pending. All 11 unverified starts had pre-kickoff weekly files and no archive score. No grades, exclusions or models changed.

The standalone build and 208 tests passed, including public-file checks. At a fixed clock both normalized football reviews and the private HTML matched the parent byte for byte. Chromium was unavailable for browser checks.

Next, recheck week 16 board coverage and seek matching weekly and archive finals. If still missing, eight scores reach the six-hour threshold at 7 p.m. Eastern, one at 10:05 p.m. and two at 10:25 p.m.

## Reconcile season and frozen football result counts on refresh · December 20, 2026

The optional `--coverage` summary now distinguishes games awaiting weekly scores from weekly finals without archive agreement. It gives the next six-hour check in UTC, counts simultaneous starts and groups unverified weekly finals by evidence and week. A separate frozen panel count preserves every disposition, including ties and schedule changes. No changes to grades, models, exclusions or HTML.

At 6:54 p.m. Eastern the season audit identified 603 unverified weekly finals across both leagues. Independent checks found 208 missing archive entries, 388 reconstructed records, five kickoff or team discrepancies and two ambiguous identities. These season totals are separate from the 67-game prospective panel.

The standalone build and 212 tests passed, including public-file checks. The private HTML matched the parent byte for byte at a fixed clock. A replay from one microsecond before the six-hour threshold to the exact deadline moved eight starts into the overdue count without changing grades. Browser checks could not run because Chromium was unavailable.

At 7 p.m. Eastern the three source heads were unchanged. Both frozen digests and all 67 matchups checked out. The panel retained 26 grades, 30 pending and 11 unverified. Eight NFL games were overdue and three remained within six hours. All 11 still had pre-kickoff weekly files and no archive score. Fourteen NFL week 16 starts remained visible as schedule-only cards. The other two NFL and 16 college starts matched the board.

Next, seek updated week 15 files and matching original archive finals. The next six-hour check is at 10:05 p.m. Eastern if the score remains missing. Recheck the week 16 board and the 31 weekly listings that would exceed 24 hours by kickoff without updates.

## Catch older weekly files at kickoff and seven-day entry · December 20, 2026

Fixed two cases where preflight accepted an older file for an unchanged matchup. The comparison now checks timestamps as games reach kickoff or enter the seven-day window and lists affected weeks on either side. It separates starts with a new weekly score from those still awaiting one before or after the six-hour threshold.

At 7:55 p.m. Eastern all 16 NFL and 16 college starts in the next seven days matched the board, including the 14 previously missing NFL week 16 entries. Weekly files were within 24 hours for all 32. Without updates, 31 would exceed that limit by kickoff. A fixed-input replay from 12:59 p.m. to 7:55 p.m. agreed with independent counts of eight NFL starts entering the window and 11 reaching kickoff.

Both frozen digests and all 67 matchups checked out. The panel retained 26 grades, 30 pending and 11 unverified. Eight overdue NFL games now had matching original archive entries with scores, but their weekly files still predated kickoff. The other three had neither score source. No grade, exclusion or model changed.

The standalone build and 215 tests passed, including public-file safety. At the same clock the private football HTML and save summary matched the parent byte for byte. Chromium was unavailable for browser checks.

Next, compare the next NFL week 15 update with the eight archive scores. Keep unresolved results ungraded. Recheck the three later starts, beginning at 10:05 p.m. Eastern if scores are still missing, and monitor the 31 listings due for a refresh.

## Prevent stale football verification on retry · December 20, 2026

Fixed two failures in the reusable evaluator. A score conflict could leave an earlier verification in a reused set. An error later in the review could expose partial evidence. A successful call now replaces all four evidence outputs after calculation. A failed call leaves them unchanged. Synthetic tests cover withdrawal, restoration, missing archive weeks and interrupted replays. The normal season builder already used fresh outputs. No model, exclusion or grade changed.

At 8:50 p.m. Eastern all 16 NFL and 16 college starts in the next seven days matched the board. All 32 starts had weekly files within 24 hours at review time. Without an update, all 32 would have files older than 24 hours by kickoff.

Independent checks matched all verified season IDs, both frozen digests and all 67 prospective matchups. The panel retained 26 grades, 29 pending and 12 unverified. Eleven NFL starts had only archive scores, including all eight overdue games. One newer start had neither score. All 12 weekly listings still predated kickoff.

The standalone build and 221 tests passed, including public-file safety. Normalized football reviews, coverage output and private HTML matched the parent at a fixed clock. Chromium was unavailable for browser checks.

Next, check a newer NFL week 15 file against the 11 archive scores and seek both sources for the latest start. Recheck the next six-hour threshold at 10:05 p.m. Eastern if still unscored.

## Validate NFL kickoff timestamps against Eastern listings · December 20, 2026

Added a consistency check for the Eastern date and minute supplied with NFL weekly starts. Conflicts stop preflight and the season build before a schedule or score can rely on them. Pending kickoffs still take precedence. Both the current and pinned NFL snapshots passed an independent reconstruction of all 272 starts each.

At 9:54 p.m. Eastern all 16 NFL and 16 college starts in the next seven days matched the board. All 32 had weekly files within 24 hours and would exceed 24 hours by kickoff without updates. Both frozen digests, all 67 matchups and the verified season IDs checked out. The cohort retained 26 grades, 29 pending and 12 unverified. Eleven NFL games had only archive scores, including all eight overdue games. The latest start still had neither score. No model, grade or exclusion changed.

The standalone build and 227 tests passed, including public-file checks. Normalized football reviews, coverage summary and private HTML matched the parent at the same clock. Chromium was unavailable. The missing time zone diagnostic was tested with a simulated failure. Windows was not tested.

Next, seek matching NFL week 15 scores from a newer weekly file and recheck the next six-hour deadline at 10:05 p.m. Eastern. Monitor file age for all 32 upcoming starts.

## Show missing score sources and weekly file timing together · December 20, 2026

Added weekly follow-up counts to `--coverage`. For each delay group, the summary separates games needing only a weekly score from those needing both sources and shows whether the weekly update preceded kickoff. The check rejects duplicate event IDs and inconsistent result evidence. The default output and grading rules are unchanged.

At 10:49 p.m. Eastern all 11 overdue NFL games had matching original archive scores. One later start still needed both sources. The week 15 file predated all 12 starts. The latest NFL revision changed only the injury file among the reviewed inputs. Both frozen digests, all 67 matchups and verified season IDs checked out. The panel retained 26 grades, 29 pending and 12 unverified. All 32 upcoming starts matched the board and had recent weekly files. All would exceed 24 hours by kickoff without updates.

The standalone build and 231 tests passed, including public-file checks. The private command reproduced the independent counts. Normalized football reviews and HTML matched the parent byte for byte at a fixed clock. Chromium was unavailable for browser checks.

Next, compare a newer week 15 file with the 11 archive scores. Recheck the later game for both sources. Its six-hour threshold is 2:20 a.m. Eastern on December 21 if still unscored.

## Show upcoming board and weekly refresh deadlines · December 20, 2026

The optional `--coverage` summary now orders schedule sources by their 24-hour limits and counts affected starts separately. At 11:53 p.m. Eastern all 16 NFL and 16 college starts in the next seven days matched. Without updates, weekly files would exceed 24 hours by all 32 kickoffs and the boards by 30. Independent counts matched all five source lines.

Both frozen digests, all 67 matchups and verified season IDs checked out. The panel retained 26 grades, 29 pending and 12 unverified. All 11 overdue NFL starts still had only archive scores. One later start needed both sources. No models, grades or exclusions changed.

The standalone build and 234 tests passed, including public-file safety. At a fixed clock, the normalized football data, private HTML and all previous summary lines matched the parent. Browser checks could not launch because Chromium was unavailable.

Next, compare a newer NFL week 15 file with the archive and recheck the remaining start at 2:20 a.m. Eastern on December 21. The first upcoming weekly file reaches 24 hours shortly after 9:36 a.m. Eastern that day if unchanged.

## Bind prospective grades to the verified weekly score · December 20, 2026

Reproduced a stale verification with synthetic data. A weekly score edited after evaluation could reverse the prospective winner while retaining the old verified ID. The season review now checks the exact confirmed pair and agreement evidence for wins and ties. Corrected scores require a fresh evaluation. The confirmation stays in memory.

The build and 239 tests passed, including public-file checks. The fixed-clock replay matched the preceding commit for normalized football data, HTML and coverage output. Independent verification again matched the season IDs and all 67 frozen matchups. No grades, models, exclusions or adverse results changed. Chromium remains unavailable.

Next, recheck the NFL week 15 source and archive for the 12 unverified starts. Eleven need weekly confirmation and one still needs both scores. The next six-hour check is 2:20 a.m. Eastern on December 21 if that start remains unscored.

## Catch missing later and untimed football games · December 21, 2026

Season preflight now follows earlier listings beyond seven days and those without kickoff times. The comparison flags a lost final week even if the remaining files pass standalone checks. It reports missing IDs by original week and reconciles all earlier groups against the full manifest.

At 12:50 a.m. Eastern the NFL and college weekly inputs matched the preceding review. Independent checks accounted for all 55 later starts. All 33 NFL and 19 college matchups agreed. Three college listings in week 20 still had unresolved team codes. No listings disappeared. All 32 starts in the next seven days matched the board.

The build and 245 tests passed, including public-file safety. Normalized football data, coverage lines and private HTML matched the parent at a fixed clock. Both frozen digests, all 67 matchups and verified season IDs checked out. The panel retained 26 grades, 29 pending and 12 unverified. Models, exclusions and adverse results were unchanged. Chromium was unavailable for browser checks.

Next, check college week 20 for resolved opponents and compare NFL week 15 against the archive. Eleven overdue games need weekly scores. One later start needs both sources and reaches six hours at 2:20 a.m. Eastern on December 21.

## Guard retrospective replay times and frozen panel completeness · December 21, 2026

A direct replay could count a synthetic final timestamped at kickoff or after the review. The evaluator now checks the weekly clock and score pair for every candidate. A separate local replay with only one frozen file previously produced a partial panel. The normal 2026 refresh now requires both panels and a local build with an incomplete pair stops before rendering.

At 1:52 a.m. Eastern, independent checks confirmed the timing of all 1,122 weekly score candidates, the verified season IDs, the 32 upcoming board matches and both frozen digests. The original 67 games retained 26 grades, 29 pending and 12 unverified. All 32 approved board input files were unchanged across the two latest reviewed revisions. No models, exclusions or adverse results changed.

The build and 251 tests passed, including public-file checks. At the same clock, normalized league data, HTML and coverage lines matched the parent. The partial private replay failed with no coverage lines. Chromium was unavailable for browser checks.

Next, recheck the later NFL start at the 2:20 a.m. Eastern six-hour threshold on December 21. It still needs both sources. Eleven overdue starts need weekly confirmation against the archive. Continue watching college week 20 for resolved opponents.

## Keep NFL playoff placeholders from blocking refreshes · December 21, 2026

The NFL source can publish playoff weeks with no games yet. Preflight now accepts its explicit empty format for weeks 19 through 22. Data health and `--coverage` identify pending rounds separately. Missing files and withdrawn listings still trigger review.

The build and 256 tests passed, including public-file safety and a Node check of the inventory renderer and weekly comparison. A private simulation with four empty rounds preserved all game and evaluation fields. Current and pinned NFL preflight and inventory matched the parent across 272 games each. Chromium could not launch, so full browser testing remains open.

At 2:57 a.m. Eastern all 32 upcoming starts matched the board. Both frozen digests, all 67 matchups and verified season IDs checked out. The panel retained 26 grades, 29 pending and 12 unverified. All 12 NFL starts are now overdue. Eleven have only archive scores and one still needs both sources. Models, exclusions and adverse results were unchanged.

Next, compare fresh NFL week 15 results with the archive and watch for the first actual playoff files. Recheck the college week 20 schedule before its weekly file reaches 24 hours at about 9:37 a.m. Eastern on December 21.

## Reject conflicting NFL team assignments · December 21, 2026

Preflight and the season builder now reject double bookings, bye conflicts, inconsistent regular-season rosters and conflicting code-to-name assignments. The current and pinned NFL schedules each had 272 games and the same 32 clubs accounted for in all 18 regular-season weeks.

At 3:53 a.m. Eastern, all 32 upcoming seven-day starts matched the board and their weekly files were within 24 hours. Independent checks confirmed the verified season IDs, both frozen digests and all 67 original matchups. The cohort retained 26 grades, 29 pending and 12 overdue NFL games without verified results. Models, exclusions and adverse results were unchanged.

The build and 264 tests passed, including public-file safety. At the same clock, current and pinned NFL preflight reports, coverage, normalized league data and private HTML matched the parent. Chromium was unavailable for browser checks.

Next, compare a fresh NFL week 15 file against the archive. Eleven overdue games need weekly corroboration and one needs both sources. Recheck college week 20 before the file reaches 24 hours at about 9:37 a.m. Eastern on December 21.

## Flag games first observed at or after kickoff · December 21, 2026

Football preflight comparisons now count all newly observed IDs by week and status. A game first seen after kickoff triggers review immediately, including during the first six hours. Additions without a newer weekly timestamp also require review, including the first game in an empty NFL playoff round.

The build and 267 tests passed, including public-file checks. At 4:49 a.m. Eastern, a private replay of the unchanged football inputs matched the parent for coverage, normalized league data and HTML. Both frozen digests and all original IDs checked out. The 67 games retained 26 grades, 29 pending and 12 overdue unverified NFL starts. All 32 upcoming seven-day starts matched the board. No models, exclusions or adverse results changed. Chromium was unavailable for browser tests.

Next, compare NFL week 15 with the archive when the sources update. Eleven starts need weekly confirmation and one needs both sources. College week 20 reaches 24 hours at about 9:37 a.m. Eastern on December 21, followed by NFL weeks 15 and 16 at about 10:52 a.m.

## Report rejected board games even with full weekly coverage · December 21, 2026

The football refresh now accounts for every timed future board ID and reports excluded games by board window and weekly status. Hidden starts shared with the weekly window remain counted once in weekly coverage.

At 5:56 a.m. Eastern, all 52 timed future board entries were accounted for with no exclusions. All 32 weekly starts in the next seven days matched. Both frozen digests and all 67 original IDs checked out. The cohort retained 26 grades, 29 pending and 12 overdue unverified NFL starts. Models, exclusions and adverse results were unchanged.

The build and 270 tests passed, including public-file checks. Coverage, normalized football data and private HTML matched the parent at the same clock. A synthetic extra NFL entry with no weekly listing added just the expected warning to the coverage summary. Chromium remained unavailable.

Next, recheck NFL week 15 against the archive when either source changes. Eleven starts need weekly confirmation and one needs both sources. Recheck college week 20 before about 9:37 a.m. Eastern on December 21 and NFL weeks 15 and 16 before about 10:52 a.m. Eastern when the files reach 24 hours.

## Reconcile weekly kickoffs with the season calendar · December 21, 2026

Preflight and private season builds now reject NFL and college weekly files that contradict the season index's Eastern date range. Pending times remain unconfirmed. Corrected one synthetic playoff date that used the UTC day.

At 6:48 a.m. Eastern all 34 current and 33 pinned football weeks matched their date bounds. Preflight reports, coverage, normalized football data and private HTML matched the parent. An inconsistent college week 20 range stopped a private simulation before rendering or reporting. The build and 275 tests passed, including public-file safety. Chromium remained unavailable.

All 32 upcoming seven-day starts matched the board. Both frozen digests and all 67 IDs checked out with 26 grades, 29 pending and 12 overdue unverified NFL starts. Models, exclusions and adverse results stayed unchanged.

Next, check college week 20 before about 9:37 a.m. Eastern on December 21 and NFL weeks 15 and 16 before about 10:52 a.m. when the files reach 24 hours. Compare new week 15 results with the archive. Eleven games need weekly confirmation and one needs both sources.

## Separate frozen result follow-up from season totals · December 21, 2026

The optional football coverage summary now distinguishes missing weekly evidence, missing archive confirmation, games needing both sources and conflicting scores within the frozen cohort. It checks each unverified row against the weekly and result evidence before printing counts.

At 7:47 a.m. Eastern the updated archive supplied the last outstanding record. All 12 overdue NFL games had unique original archive records matching the frozen teams and kickoffs. The week 15 file still lacked all 12 finals. Both frozen digests and all 67 original matchups checked out with 26 graded, 29 pending and 12 unverified. All 32 upcoming seven-day starts matched the board. No models, exclusions or adverse results changed.

The build and 278 tests passed, including public-file checks. The private replay matched the parent for normalized data and HTML. Only the NFL follow-up line changed in the summary. Chromium remained unavailable.

Next, check a newer NFL week 15 file against all 12 archive records before grading. College week 20 reaches 24 hours at about 9:37 a.m. Eastern on December 21 and NFL weeks 15 and 16 at about 10:52 a.m.

## Show football schedule deadlines before kickoff · December 21, 2026

The selected matchup now shows when its board or weekly schedule will reach 24 hours before kickoff. Each source follows its own clock. The list keeps its shorter warnings and the detail updates in place.

At 8:49 a.m. Eastern all 32 upcoming seven-day starts matched the board. Without another update, all 32 weekly listings and 29 board listings would be over 24 hours old by kickoff. The original 67 matchups and frozen digests checked out with 26 grades, 29 pending and 12 overdue NFL starts awaiting weekly confirmation. No changes to models, exclusions or adverse results.

The build and 281 tests passed, including public-file checks. Node exercised the combined script and synthetic timing transitions. Independent deadline calculations agreed for every displayed football game. Normalized data and coverage matched the parent. Chromium was unavailable, so viewport, keyboard and screen-reader checks remain open.

Next, recheck college week 20 before about 9:37 a.m. Eastern on December 21 and NFL weeks 15 and 16 before about 10:52 a.m. Compare a fresh week 15 file against the 12 archive records before grading.

## Find football games needing newer schedules · December 21, 2026

Matchups now filters by schedule age at kickoff across all dates. Source-specific groups may overlap. The combined filter counts each card once. Age works with search, date and source filters and stays fixed while a note is open.

At 9:50 a.m. Eastern the new college week 20 file preserved all 47 IDs, kickoff times, ordered codes and score states. All 32 upcoming seven-day starts matched the board. Independent calculations agreed with the filter on all 52 football cards. Without further updates, 50 would have at least one source over 24 hours old at kickoff.

The build and 284 tests passed, including public-file checks and Node tests of filter combinations, focus recovery and draft protection. Chromium was unavailable for browser checks. Coverage and normalized data matched the parent. Both frozen digests and all 67 matchups checked out with 26 grades, 29 pending and 12 unverified. Models, exclusions and adverse results were unchanged.

Next, check NFL weeks 15 and 16 before the files reach 24 hours at about 10:52 a.m. Eastern on December 21. The 12 overdue starts still need weekly confirmation against the archive.

## Weekly file age for missing football scores · December 21, 2026

The private coverage summary now shows the 24-hour limit for every week awaiting scores, even after its last kickoff. It checks schedule and result timestamps against the same weekly inventory and separates overdue games from starts under six hours old.

At 10:52 a.m. Eastern, all 32 seven-day starts matched the board. NFL weeks 15 and 16 had passed 24 hours, affecting all 16 upcoming NFL starts. The 12 overdue week 15 games still lacked weekly scores. All 211 previously reported NFL weekly finals were unchanged.

The build and 287 tests passed, including public-file checks. At the same review time the private page and normalized data matched the parent. Both frozen digests and all 67 original matchups checked out with 26 graded, 29 pending and 12 unverified. Models, exclusions and adverse results were unchanged. Browser checks remain open because the Chromium executable is missing.

Next, recheck NFL weeks 15 and 16 when newer files arrive. Reconcile week 15 scores against the original archive and flag any changes to previously reported finals before accepting new grades.

## Reconciled the 12 overdue NFL games · December 21, 2026

At 10:54 a.m. Eastern, refreshed NFL weeks 15 through 18 were available. All 211 prior weekly finals were unchanged. Each of the 12 newly reported week 15 scores matched its original archive entry, kickoff and ordered teams. Eleven became binary grades and one was a tie. All 32 upcoming seven-day starts still matched, with no stale weekly files in that window.

The private summary now checks every frozen grade and tie against the verified weekly index and file time, including when no overdue games remain. Both frozen digests and all 67 original matchups were verified. The cohort has 37 graded games, 29 pending, one tie excluded from binary scoring and zero unverified. No models, previous exclusions or adverse results changed.

The build and 289 tests passed, including the public-file checks and a synthetic swap of a tie and a grade. The private page, normalized data and coverage matched the parent on the same inputs. Chromium remains unavailable.

Next, reconcile the remaining week 15 start once both sources report a final. Recheck college week 20 and NFL week 16 freshness before their next starts.

## Pending forecasts across the full schedule · December 21, 2026

The private coverage summary checks missing listings and weekly file age for every pending original forecast. It shows the next kickoff and the first later kickoff needing a recheck when applicable. It also checks changed matchups by kickoff and ordered teams.

At 11:48 a.m. Eastern all 31 upcoming seven-day football starts matched the board. Independent checks of the weekly files confirmed all 28 pending matchups. No pending file was stale. Without a refresh, 26 college starts would exceed the file age limit, beginning December 22 at 1:30 p.m. Eastern.

Both frozen digests and all 67 matchups checked out. There were 37 grades, 28 pending, one excluded tie and one unverified college start under six hours old. The build and 294 tests passed, including public-file checks. The private page, normalized data and existing summary lines matched the parent. Chromium remains unavailable for browser checks. No model, exclusion or adverse result changed.

Next, check both sources for the college final, due for a six-hour recheck at 5 p.m. Eastern on December 21. Recheck college week 20 before its file reaches 24 hours around 9:36 a.m. Eastern on December 22.

## Team identity across weekly refreshes · December 21, 2026

The two-snapshot preflight now flags changed NFL team names and college team keys even when game IDs and ordered team codes stay the same. It reports the affected sides and weeks. A conflicting listing cannot close an earlier score gap or count as an unchanged final.

The build and 296 tests passed, including synthetic identity changes and public-file checks. Independent comparison of two weekly snapshots per league found unchanged mappings for 272 NFL and 949 college listings. The replay retained 12 newly reported NFL scores, 211 unchanged NFL finals and 911 unchanged college finals. The private page, normalized data and earlier comparison fields matched the parent. Chromium remains unavailable for browser tests.

At 12:46 p.m. Eastern all 31 seven-day starts matched. Both frozen digests and all 67 original matchups checked out with 37 graded, 28 pending, one excluded tie and one unverified college start. Models, exclusions and adverse results were unchanged.

Next, recheck college week 20 and the archive for the unverified start. Its six-hour check falls at 5 p.m. Eastern on December 21. A weekly candidate still needs archive agreement.

## Preserve flagged forecast builds across refreshes · December 25, 2026

A current 2026 refresh checks the original exclusion file before rendering. Removing or reassigning a flagged league and UTC minute now stops the refresh. Additional exclusions still apply. The check covers the December 13 baseline and leaves pinned replays and scoring rules unchanged.

At 6:54 p.m. Eastern, all 33 seven-day football starts matched. Independent checks against the original roster, weekly listings and archive confirmed 47 grades, 18 pending games, one excluded tie and one changed college kickoff across the 67 games. Both frozen digests matched. The revised kickoff remains outside grading. No model or adverse result changed.

The build and 300 tests passed, including public-file safety checks. Replaying the same GitHub football inputs through refresh at a fixed time produced identical HTML and coverage to the parent. The original and current exclusion files matched. Browser testing remains open because Chromium is missing.

Next, recheck the two NFL week 16 starts missing both scores at the 6:54 p.m. review. The first reaches six hours at 7 p.m. Eastern on December 25. Verify weekly and archive agreement before accepting either result.

## Archive evidence for changed kickoffs · December 25, 2026

Compare schedules now shows the archive matchup beside the original forecast and revised weekly evidence when an identified result gap supports it. The dialog checks ordered teams and exact UTC kickoff. It withholds the extra section for incomplete or contradictory records. No scores or new source fields were added.

At 7:50 p.m. Eastern, all 33 seven-day starts matched. The revised college game's archive schedule matched the original kickoff and differed from the weekly listing. Both original digests and all 67 matchups checked out with 47 grades, 18 pending, one excluded tie and one changed kickoff. Neither the models nor the existing grades and exclusions changed.

The build and 304 tests passed, including public-file checks. Node verified both current rosters and the linked archive conflict. Normalized data and coverage matched the parent. Browser layout and keyboard checks remain open because Chromium is missing.

Next, recheck both sources for the two NFL week 16 starts without scores. One had reached six hours and the other reaches six hours at 10:30 p.m. Eastern on December 25.

## Next football score check · December 25, 2026

In Data health, **First six hours** can now show just the games due at the next check. The heading counts every game sharing that instant. The selection advances with the device clock and keeps any search or evidence filters in place. It changes no build-time gaps, grades, exclusions, models or frozen records.

At 8:54 p.m. Eastern, three NFL week 16 starts lacked both weekly scores and none had a corresponding archive result. One had passed six hours. Recheck both sources at 10:30 p.m. Eastern on December 25 and 2:15 a.m. on December 26. Confirm teams, kickoff and scores before accepting a final.

The workspace was unavailable. V8 ran 11 synthetic JavaScript cases from the matchup freshness and schedule evidence tests with 119 assertions using a local assertion shim. Combined script syntax and the public-file scan passed. The public page matched its inputs using the existing script hash. Run the Python build, full suite and keyboard checks when the workspace is available.

## Withdrawn football scores by week · December 25, 2026

The private preflight comparison now links withdrawn weekly scores to their original and current weeks. It shows whether the file timestamp advanced, stayed fixed or went backward and separates the first six hours from overdue games. Changed matchups and missing listings remain separate. The comparison leaves the frozen cohort, exclusions, grades and models untouched.

The standalone build and 307 tests passed, including public-file checks and the previous score reminder tests. The 37 recheck tests include synthetic withdrawals for both leagues. A comparison of December 24 and 25 NFL snapshots across 18 weeks matched the parent on every existing field. Those snapshots had no withdrawals. Browser checks remain open because the Chromium executable is missing.

At 9:49 p.m. Eastern, both weekly files covering the next seven days were under 24 hours old. Fifteen other NFL files exceeded 24 hours. Three NFL week 16 starts still lacked weekly scores and matching archive results, including one overdue game. Recheck both sources at 10:30 p.m. Eastern on December 25 and 2:15 a.m. on December 26. Confirm identity, kickoff and score agreement before accepting a result.

## NFL playoff coverage before matchups are listed · December 25, 2026

Preflight and Data health now compare pending playoff files even when there are no changed game IDs. The private review retains the validated UTC update time for each empty round. Reviewers can distinguish the first listings in an existing file from a newly indexed week and see when an empty file disappears or its timestamp regresses. Empty rounds contribute no games, reminders or grades. No changes to models, the frozen cohort or exclusions.

The build and 309 tests passed, including public-file checks and synthetic NFL playoff comparisons in Python and Node. The NFL weekly inputs at the two checks were identical. Replaying the 18 weeks at both review times preserved every existing comparison field against the parent. No pending playoff files were present in those inputs. Browser checks remain open because Chromium is unavailable.

At 10:57 p.m. Eastern, three NFL week 16 starts lacked weekly scores and matching archive results. Two had reached six hours. Recheck both sources when they advance and at 2:15 a.m. Eastern on December 26 for the remaining start. Require matching teams, kickoff and scores before accepting a final.

## Reconcile football evidence on every refresh · December 25, 2026

Both refresh modes now check schedule coverage, weekly results and frozen outcomes before rendering the private page. Unverified frozen games with weekly listings also require a matching week inventory timestamp. An inconsistent second league leaves no partial summary or new review.

At 11:48 p.m. Eastern, all 13 NFL and 20 college weekly starts in the next seven days matched the board. Both original digests and the baseline exclusions checked out. An independent replay confirmed 47 grades, 18 pending games, one excluded tie and one changed kickoff across the original 67 games. The private football HTML and coverage matched the parent byte for byte at the same build time. No models or scoring rules changed.

The standalone build and 312 tests passed, including public-file checks. Chromium is unavailable for browser checks. Three NFL week 16 starts still lacked both weekly scores and archive results. Two were overdue. Recheck both sources when they advance and at 2:15 a.m. Eastern on December 26 for the third start. Require matching teams, kickoff and scores before accepting any final.

## Reconcile every weekly result gap · December 26, 2026

The private builder now checks the ordered teams and exact kickoff on every football result gap, including games outside the frozen cohort. Unverified finals must match the notebook evidence, archive label and weekly file clock. An inconsistent record stops the build without assigning or changing a grade.

At 12:56 a.m. Eastern, the replay matched 85 NFL and 521 college gaps to their weekly listings. These included 604 unverified finals and two overdue starts. All 33 timed weekly starts in the seven-day window matched the board. HTML and coverage matched the parent byte for byte. The original cohort retained 47 grades, 18 pending games, one excluded tie and one changed kickoff. No model changed.

The build and 314 tests passed, including public-file checks. Chromium remains unavailable. The three NFL week 16 starts still need matching weekly and archive results. Recheck when the sources advance and at 2:15 a.m. Eastern on December 26 for the remaining six-hour check.

## Check every visible football matchup · December 26, 2026

The private builder now checks every football matchup card against weekly evidence before rendering. It rejects duplicate IDs across the board and schedule-only list, incorrect team order, conflicting kickoffs or file times and inconsistent visibility. College board-only cards stay separate from all weekly IDs. Later matchups are checked without increasing the seven-day count.

At 1:52 a.m. Eastern, the replay checked 26 NFL and 24 college cards. All 33 weekly starts through seven days matched the board, with 17 additional cards beyond that window. The private HTML and coverage matched the parent byte for byte. Both frozen digests matched. The 67 games retained 47 grades, 18 pending games, one excluded tie and one changed kickoff. Models and exclusions were unchanged.

The build and 318 tests passed, including public-file checks. Chromium remains unavailable for browser testing. Three NFL week 16 starts lacked weekly scores and matching archive results at 1:53 a.m. Eastern. Two were overdue. Check the third at 2:15 a.m. Eastern and reconcile both sources when they advance.

## Trace weekly updates for overdue scores · December 26, 2026

Preflight and coverage now distinguish weekly files generated before kickoff, exactly at kickoff, during the next six hours and at least six hours afterward. For games still overdue, the two-snapshot comparison shows how the file timestamp changed and which week to inspect now. Changes in team identity or kickoff remain separate.

At 2:54 a.m. Eastern, all three NFL week 16 starts awaiting results were overdue. The weekly file predated all three kickoffs and the archive lacked matching results. Replaying the same inputs at the earlier 1:52 a.m. check and again at 2:54 showed two continuing gaps and one newly overdue game. All 13 NFL and 20 college weekly starts in the seven-day window matched the board. Existing preflight metrics, coverage and private HTML matched the parent on these inputs. Both frozen digests matched, preserving 47 grades, 18 pending games, one excluded tie and one changed kickoff across 67 games. No models or grades changed.

The build and 320 tests passed, including public-file checks. Chromium was unavailable for browser testing. Recheck week 16 when the weekly file or archive advances. Verify the exact matchup and agreement of both results before grading.

## Verify team histories and notebook outcomes · December 26, 2026

Every football refresh now checks verified finals against archive confirmation, the weekly listing, the notebook and both teams' logs before rendering. The coverage summary shows how many verified finals mapped to both teams and lists affected weeks when mappings are unavailable.

At 3:52 a.m. Eastern, all 142 verified NFL and 401 verified college finals matched 543 notebook outcomes and 1,086 team log entries. A temporary one-point change to a notebook outcome blocked rendering. With unchanged inputs the private page matched the parent byte for byte. All 33 seven-day starts matched the board. Original exclusion flags and both frozen digests were preserved. The 67 games retained 47 grades, 18 pending games, one excluded tie and one changed kickoff. No model changed.

The build and 324 tests passed, including public-file checks. The local Chromium launcher lacks its browser executable. At 3:54 a.m. Eastern, three overdue NFL week 16 games still had no weekly scores or corresponding archive results. Recheck when either source advances and require agreement before accepting results.

## Preview the next day of schedule entries · December 26, 2026

Preflight and the private coverage summary now preview weekly games entering the seven-day window in the next 24 hours. Each week shows its first entry and how many starts would rely on older weekly files at entry. Coverage also reports matching and excluded board cards and checks the board clock separately.

At 4:49 a.m. Eastern, 13 NFL and 20 college starts in the current window matched the board. Two more NFL and four more college starts would enter within 24 hours. All six matched at review time. Their weekly files were within 24 hours but would exceed that limit at entry if unchanged. One of those NFL starts would also have an older board. Recheck both sources before entry. Three overdue NFL week 16 starts still await weekly and archive results.

The build and 327 tests passed, including public-file checks. Chromium lacked a runnable executable. The private HTML and existing coverage and preflight metrics matched the parent. The replay preserved the original exclusion flags, both frozen digests and all 67 dispositions, including 47 grades, 18 pending games, one excluded tie and one changed kickoff. No model changed.

## Inspect upcoming window entries in Matchups and Data health · December 26, 2026

The private football review now links directly to weekly starts entering the seven-day window in the next 24 hours. The rolling filter shows exact UTC and Eastern entry times and flags files that would be over 24 hours old at entry. It keeps board age warnings limited to matching cards. Keyboard focus follows the shortcut and returns to a visible control as the list changes.

At 5:54 a.m. Eastern, the generated script and preflight agreed on two NFL and four college entries. All six matched the board. If unchanged, all six weekly listings and one matching board listing would exceed 24 hours at entry. The original 33 starts still matched the board. The private data and coverage summary matched the parent. Both frozen digests and original exclusion flags were preserved. The 67 dispositions remained 47 graded, 18 pending, one excluded tie and one changed kickoff. No model changed.

The build and 331 tests passed, including public-file checks and Node tests of the generated script. Chromium was unavailable for browser checks. Recheck file age before entry and reconcile the three overdue NFL week 16 starts when weekly and archive results arrive. Neither source had those results at 5:55 a.m. Eastern.

## Flag kickoffs first observed late or without a newer weekly file · December 26, 2026

Football schedule comparisons now show where previously untimed games gained a start and how many were already underway, overdue, scored or upcoming. Both weeks need review when the first timed observation is at or after kickoff or when the original or destination file timestamp failed to advance. Synthetic tests reproduced both missed warnings.

The 6:52 a.m. Eastern replay had no untimed games among 272 NFL and 949 college listings. The private page, coverage and existing comparison metrics matched the parent. All 13 NFL and 20 college starts in the seven-day window matched the board. Both frozen digests and original exclusion flags were preserved. The original 67 games remained 47 graded, 18 pending, one excluded tie and one changed kickoff. No model changed.

The build and 335 tests passed, including public-file checks. Chromium was unavailable for browser checks. At 6:53 a.m. Eastern, three overdue NFL week 16 games still lacked results in both the weekly file and archive. Recheck when either source advances and require matching results before grading.

## Prioritize aging weekly files after kickoff · December 26, 2026

The football preflight recheck queue now prioritizes stale weekly files even when the last game has started and no score is overdue yet. Each week shows how long its file can remain current while awaiting finals and how many games would reach six hours on a stale file. The queue uses the earlier of the file and score deadlines. Synthetic tests reproduced both ordering errors.

At 7:49 a.m. Eastern, all three overdue NFL week 16 games had scores in unique original archive entries matching the scheduled teams and kickoff. The weekly file still predated those starts. It reaches 24 hours at 10:51 a.m. Eastern if unchanged. Recheck the weekly file when it advances and require exact score agreement before verification. No archive-only game received a grade.

The replay covered 272 NFL and 949 college listings. All 13 NFL and 20 college starts in the next seven days matched the board. The private page and coverage matched the parent with the same inputs. Original exclusion flags and both frozen digests passed. The 67 dispositions remained 47 graded, 18 pending, one excluded tie and one changed kickoff. No model changed.

The build and 338 tests passed, including public-file checks. Chromium was unavailable for browser tests.

## Show weekly file deadlines for outstanding scores · December 26, 2026

In the private Data health view, the first six hours filter now separates files already over 24 hours old from recent files that would exceed 24 hours by the score check. Overdue weeks show their file age and 24-hour deadline in Eastern time and UTC. Age labels continue updating while result filters are open.

At 8:55 a.m. Eastern, all 13 NFL and 20 college starts in the next seven days matched the board. With the same files held fixed, the generated script and preflight agreed on counts at 17 NFL and 41 college review times covering the build, scheduled starts and six-hour deadlines. The original flags and both frozen digests passed verification. The 67 games remained 47 graded, 18 pending, one excluded tie and one changed kickoff. No model changed.

Three overdue NFL week 16 games had matching archive entries with scores but still lacked weekly finals. The weekly file reaches 24 hours at 10:51 a.m. Eastern if unchanged. Recheck when it advances and require exact agreement before verifying a result.

The build and 341 tests passed, including synthetic Node checks and public-file checks. Chromium was unavailable, so browser layout and keyboard checks remain open.

## Check weekly file updates when games move · December 26, 2026

Preflight comparisons now check each weekly file against its own previous timestamp when an event ID moves. Synthetic fixtures reproduced a missed warning for a new final on an unchanged destination file. The command now flags unchanged or older files and removed origins, including swaps that leave weekly counts unchanged.

At 9:56 a.m. Eastern, the comparison against the 8:55 a.m. snapshots found no moves among 272 NFL and 949 college listings. All 13 NFL and 20 college starts in the seven-day window matched the board. The private page, coverage and existing comparison fields matched the parent. Both frozen digests and original exclusions passed verification. The 67 dispositions remained 47 graded, 18 pending, one excluded tie and one changed kickoff. No model changed.

The build and 344 tests passed, including public-file checks. Chromium remained unavailable. Three overdue NFL week 16 games still had archive scores without weekly finals. Recheck the weekly file when it advances and require exact agreement before verification.

## Distinguish matching schedules from recent files · December 26, 2026

The private coverage summary now counts each matched seven-day start once by the age of both files at build and at kickoff. Data health shows the projected age group on each matched row and supports filtering by the source needing an update.

At 10:52 a.m. Eastern, all 13 NFL starts matched the board, but their weekly files were over 24 hours old. All 20 college starts matched with both files within 24 hours. Without updates, no NFL matches and five college matches would still have both files within 24 hours at kickoff. Refresh the NFL weekly files before relying on those schedules. Three overdue week 16 games had archive scores and still need matching weekly finals.

The build and 346 tests passed, including public-file checks. Independent card counts agreed with the terminal summary and generated script for all 33 matches. Existing coverage lines and private data matched the parent. Both frozen digests and original exclusions passed. The 67 games remained 47 graded, 18 pending, one excluded tie and one changed kickoff. No model changed. Chromium was unavailable for keyboard and layout checks.

### NFL weekly refresh · December 26, 2026

A newer NFL revision became available during verification. At 10:55 a.m. Eastern, the three outstanding week 16 games had weekly finals that agreed with unique original archive entries on identity, ordered teams, kickoff and exact scores. All three mapped to team histories and notebook outcomes. No NFL games remained overdue. The frozen NFL sample stayed at 29 grades and one excluded tie.

All 13 NFL starts in the seven-day window now had two files within 24 hours. The coverage summary and generated script agreed that two would meet the limit at kickoff without updates. The other 11 need both sources refreshed before kickoff. Continue checking freshness and reconcile the next finals as the two sources advance.

## Compare verified games against common opponents · December 26, 2026

Football matchup details, Research lab and later weekly comparisons now group both teams’ results against shared opponents. The Eastern cutoff applies before grouping. The score minimum changes each mean independently and leaves excluded scores visible. Repeat games, losses and ties remain identifiable.

At 11:55 a.m. Eastern, all 13 NFL and 20 college weekly starts in the next seven days matched the board. No scores were overdue. Reconstructing the comparison independently from verified outcomes matched the generated script for all 33 games without changing the league data. Eleven NFL and one college matchup had a shared verified opponent. Empty comparisons can reflect incomplete histories.

The build and 350 tests passed, including public-file checks. Both frozen digests and the original exclusion check passed. The 67 games remained 47 graded, 18 pending, one excluded tie and one changed kickoff. No model changed.

Next, verify keyboard use and narrow-screen scrolling when Chromium is available. Recheck weekly and board freshness before kickoff and reconcile newly posted finals as both sources advance.

## Follow a football matchup through kickoff · December 26, 2026

Selected football cards with exact weekly evidence now show the six-hour score check after scheduled kickoff. The shortcut opens the current Data health list with the exact event selected. The device clock changes reminders only.

At 12:50 p.m. Eastern, all 13 NFL and 20 college weekly starts in the next seven days matched the board with both sources within 24 hours. Without updates, 11 NFL and 16 college starts would exceed that limit for both files at kickoff. No weekly scores were overdue. Independent deadline calculations matched the generated script for all 28 NFL and 23 college cards across the full board. Simulated clock changes left both league snapshots unchanged.

Both frozen digests and the original exclusion check passed. The 67 games comprised 47 graded, 17 pending, one unverified college game within six hours of kickoff, one excluded tie and one changed kickoff. No model changed. Check the weekly and archive sources again for that college game by the 6 p.m. Eastern reminder. Require both to agree before grading.

The build and 352 tests passed, including public-file checks. Chromium was unavailable for keyboard, focus and layout verification.

## Identify the games at the next frozen score check · December 26, 2026

The private coverage summary now reports the original cohort’s next six-hour check, the number of games due together and how many weekly files would exceed 24 hours at that time. Performance filters to those games and advances with the device clock, even when consecutive groups have the same size.

At 1:51 p.m. Eastern, all 13 NFL and 20 college starts in the seven-day window matched the board. Both files were within 24 hours for every match. No scores were overdue. Independent calculations from weekly listings agreed with the generated page at all 18 remaining college check times. The NFL panel had no remaining checks. Clock simulation left the league data unchanged.

Both frozen digests and the original exclusions passed. The 67 games remained 47 graded, 17 pending, one unverified, one excluded tie and one changed kickoff. No model changed. The next check is December 26 at 6 p.m. Eastern. The college game still needs agreement between the weekly and archive sources. Recheck both before grading.

The build and 354 tests passed, including public-file checks. Chromium remained unavailable for browser keyboard and layout verification.

## Audit recorded point forecast timing · December 26, 2026

Performance now shows when the included point forecasts were recorded relative to verified kickoff. The two columns reconcile to the one-hour error sample and the 24-hour comparison sample. Existing schedule exclusions are split into team differences, kickoff differences or both. An old entry can appear in both columns when the log records no later change.

At 2:51 p.m. Eastern, independent selection from both football logs agreed with the timing counts. The rendered tables reconciled to the existing coverage totals. Removing only the new aggregate counts left both normalized leagues and coverage summaries identical to the parent. Both frozen digests and original exclusions passed. No model or grading rule changed.

All 13 NFL and 19 college starts in the seven-day window matched the board with both files within 24 hours. No weekly scores were overdue. The 67 games comprised 47 graded, 16 pending, two unverified college games within six hours of kickoff, one excluded tie and one changed kickoff. Check both weekly and archive sources at the next 6 p.m. Eastern reminder and require agreement before grading.

The build and 358 tests passed, including public-file safety checks. Chromium remained unavailable for keyboard and mobile layout checks.

## Find older weekly files for games without kickoffs · December 26, 2026

Private coverage now reconciles untimed games by week and lists each affected file’s 24-hour limit, oldest first. Data health can filter those games by file age alongside week and team or event search. Times remain unknown and the games stay outside timed coverage and overdue score totals.

At 3:55 p.m. Eastern the private replay found no untimed weekly games. All 13 NFL and 19 college starts in the seven-day window matched the board with both files within 24 hours. Both normalized leagues and coverage reports matched the parent. The original exclusions and frozen cohort checks passed. The 67 games included 47 graded, 15 pending, three unverified, one excluded tie and one changed kickoff. No models or grading rules changed.

No weekly scores were overdue. All three unverified college games were within six hours of kickoff and needed both sources. Recheck the first at 6 p.m. Eastern and require weekly and archive agreement before grading.

The build and 360 tests passed, including public-file checks. Synthetic cases exercised the age boundary, count mismatches, filtering and focus recovery. The browser test was extended but Chromium was unavailable for keyboard and narrow-screen verification.

## Plan frozen score checks over the next 24 hours · December 26, 2026

Performance now lists the next day of six-hour score checks in order with Eastern and UTC times and projected weekly file ages. Private coverage groups simultaneous deadlines at build time. An independent comparison of weekly listings with the frozen roster matched the terminal and generated page for both leagues. The normalized snapshots and all prior coverage lines matched the parent. The frozen digests and original exclusions passed. No model or grading rule changed.

At 4:51 p.m. Eastern all 13 NFL and 20 college starts in the seven-day window matched the board with both files within 24 hours. No weekly scores were overdue. Of the 67 frozen games, 47 were graded, 15 pending and three unverified within six hours of kickoff. One tie and one changed kickoff remained excluded.

Five college checks fell within the next day. The first is December 26 at 6 p.m. Eastern. Recheck the weekly and archive sources together before grading. The build and 362 tests passed, including public-file checks. Node exercised the generated page. Chromium was unavailable for the extended browser test.

## Check unverified football records against their sources · December 26, 2026

The build now verifies the weekly index, notebook evidence and result gaps against the underlying weekly listings and archive records for every game outside the verified set. It rejects unsupported scores, mismatched file times, incorrect archive labels and missing or duplicate gaps. A team mapping problem can still explain a notebook exclusion while the gap preserves its separate result reason.

At 6 p.m. Eastern both normalized leagues and their coverage reports matched the parent. Independent counts reconciled 83 NFL and 522 college result gaps across the season. Changing the same archive label in both derived views in memory stopped the build. All 13 NFL and 19 college starts in the seven-day window matched the board with both files within 24 hours.

The original exclusions and frozen digests passed. The 67 games comprised 47 graded, 14 pending, four unverified, one excluded tie and one changed kickoff. One college game reached six hours with an archive score but no weekly final. It remains ungraded. Check for a matching weekly final on the next refresh. The other three still need both sources. The next six-hour check is December 26 at 8 p.m. Eastern.

The build and 365 tests passed, including public-file checks. Chromium remained unavailable. No models, grades or selection rules changed in the replay.

## Trace current overdue games across weekly reviews · December 26, 2026

The private preflight comparison now explains each overdue game by its earlier status and current week. It distinguishes continuing gaps from games that crossed six hours, withdrawn finals, newly listed games and identity or schedule changes. Each affected week shows whether its own file advanced and whether it is over 24 hours old.

The 6:53 p.m. Eastern replay against the 6 p.m. review matched the overdue counts in both leagues. All existing preflight fields matched the parent. The same college game remained overdue with an archive score and no weekly final. The original 67 games remained 47 graded, 14 pending, four unverified, one excluded tie and one changed kickoff. The frozen digests and original exclusions passed. No model or grade changed.

All 19 college starts and 12 of 13 NFL starts in the seven-day window matched the board. One previously matched Week 17 NFL listing remained visible as schedule only, outside the frozen sample. Recheck that listing on the next board refresh and require weekly and archive agreement for the overdue college game. The next frozen six-hour check is December 26 at 8 p.m. Eastern.

The build and 369 tests passed, including public-file checks and synthetic cases with equal totals but different overdue games. Chromium remained unavailable.

## Trace lost and withheld football board matches · December 26, 2026

The private comparison now separates losses that remain visible as schedule only from games unavailable in Matchups. Filter changes by current coverage, weekly file age, timestamp direction and frozen matchup. Two consistent exclusions can show a revised board kickoff or opponent even when the reason stayed the same. Games entering the window remain separate.

At 8 p.m. Eastern the private replay against the 6 p.m. review showed 12 of 13 NFL starts and 19 of 19 college starts matched in the next seven days. All matches had both files within 24 hours. The Week 17 NFL loss remained visible as schedule only, outside the frozen sample. The board timestamp advanced while the weekly timestamp stayed the same. Recheck on the next board refresh.

Preflight and the season review agreed on two overdue college games. The continuing gap needs a matching weekly final. The game that just reached six hours still needs both sources. Require weekly and archive agreement before grading. The next frozen six-hour check is December 26 at 9:30 p.m. Eastern.

The original 67 games comprise 47 graded, 13 pending, five unverified, one excluded tie and one changed kickoff. The frozen digests and original exclusion checks passed. Previously graded outcomes were unchanged. No model or grading rule changed. The generated comparison left both league snapshots unchanged.

The build and 372 tests passed, including public-file checks, simulated keyboard focus through exact ID lookup and conflicting board times beyond seven days. Chromium was unavailable for browser testing.

## Follow overdue games through late finals · December 26, 2026

The weekly comparison now shows whether an overdue game still needs a weekly final, archive confirmation, both sources or a correction to conflicting scores. Filter by the current frozen matchup for unchanged weekly listings. A separate warning identifies an archive score no longer shown while a game remains overdue. Changed or unresolved listings require review before comparing results.

At 8:58 p.m. Eastern the preflight and generated review agreed on two college games still overdue since 8 p.m. Both matched the frozen roster. Each filter opened the correct group of one game with a link to current evidence and no grade action. One needs a weekly final and the other needs both sources. The comparison left the snapshots unchanged. The next frozen six-hour check is December 26 at 9:30 p.m. Eastern.

The seven-day window had 19 of 19 college starts and 12 of 13 NFL starts matched. The same NFL listing remained schedule only outside the sample. Recheck it on the next board update. The original 67 games remained 47 graded, 13 pending, five unverified, one excluded tie and one changed kickoff. Frozen digests, original exclusions and prior aggregate results checked out. No model or grading changes.

The build and 373 tests passed, including public-file checks. Chromium was unavailable, so the new browser interactions still need an end-to-end run.

## Recheck frozen scores against the original files · December 26, 2026

Both private refresh modes now reopen the pinned files and check the entire original roster before rendering. The check rebuilds the paired sample from the verified weekly index and reconciles Brier scores, log loss and calibration bins for each source. A substituted game, a missing file or stale metrics after a score withdrawal stop the build.

The 9:49 p.m. Eastern replay matched the parent page and coverage at the same clock. Swapping source summaries in memory stopped both modes before rendering for each league. The original 67 games remained 47 graded, 13 pending, five unverified, one excluded tie and one changed kickoff. The original exclusions, prior outcomes and aggregate scores were preserved. No model or grading rule changed.

Three college games were overdue, including one newly past six hours. One needs a weekly final and two need both sources. Require agreement before grading. The next frozen six-hour check is December 26 at 11:30 p.m. Eastern. All 19 college starts and 12 of 13 NFL starts matched in the seven-day window. Recheck the same schedule-only NFL listing on the next board update.

The build and 376 tests passed, including public-file checks. Chromium was unavailable for browser testing.

## Find the next unmatched football kickoffs · December 26, 2026

The private coverage report and Data health now identify the next unmatched kickoff and count unmatched starts in the next 24 hours. The page can filter all remaining gaps, the next group or the next 24 hours. Tied kickoffs advance together. Schedule-only, hidden and board-only games remain distinct.

At 10:52 p.m. Eastern, the page and report agreed on zero unmatched starts in the next 24 hours. The seven-day window still had 12 of 13 NFL and all 19 college starts matched. Recheck the same Week 17 schedule-only listing on the next board refresh. The parent and revised builds had identical league data and prior coverage lines at the same clock.

One Week 16 NFL game outside the cohort crossed six hours and needs both sources. Three frozen college games remain overdue. One needs a weekly final and two need both sources. Recheck the weekly files and archive for agreement. The next frozen six-hour check is December 26 at 11:30 p.m. Eastern.

The original 67 games remain 47 graded, 13 pending, five unverified, one excluded tie and one changed kickoff. Exclusions, prior outcomes, aggregate scores and models are unchanged. The build and 379 tests passed, including public-file checks. Node exercised the filters and keyboard focus logic. The Chromium executable was unavailable for browser checks.

## Reconcile weekly scores after a delay · December 26, 2026

Football preflight now groups newly observed weekly finals by prior status, original and current week, file direction and file timing relative to kickoff. A moved game can appear in a newer file even when the destination week did not advance. The comparison checks both timestamps and reconciles counts before printing.

In a historical replay, an independent count matched all six arrivals from previously overdue listings across the two leagues. At 11:50 p.m. Eastern, replaying the unchanged revisions from the 10:52 p.m. check produced no new weekly scores. The private page, coverage and previous comparison fields matched the parent at the same clock. All 19 college starts and 12 of 13 NFL starts matched. Recheck the Week 17 schedule-only game on the next board update.

Four frozen college games are now overdue. One needs a weekly final and three need both sources. One NFL game outside the cohort also needs both sources. Check for weekly and archive agreement on refresh. The next frozen six-hour check is December 27 at 1:30 a.m. Eastern. The original 67 games remain 47 graded, 13 pending, five unverified, one excluded tie and one changed kickoff. Models, exclusions and prior outcomes are unchanged.

The build and 381 tests passed, including public-file checks. Chromium was unavailable for browser testing.

## Check live schedule agreement at the probability freeze · December 27, 2026

Performance now groups scored retrospective forecasts by time before kickoff and shows whether the last eligible live entry matched the archived teams and kickoff. An earlier match still qualifies under the existing rule when the latest entry differs. The new table reports counts only.

An independent replay of the two leagues matched every timing group. At the same clock, removing the new field left all prior review data and coverage lines identical to the parent. The original 67 games remain 47 graded, 13 pending, five unverified, one excluded tie and one changed kickoff. No model, exclusion, prior outcome or scoring rule changed.

At 12:50 a.m. Eastern the refreshed college archive supplied evidence for two more overdue games. Three of the four now need a matching weekly final. One still needs both sources, as does one overdue NFL game outside the cohort. Require agreement before grading. The next frozen six-hour check is December 27 at 1:30 a.m. Eastern. All 19 college starts and 12 of 13 NFL starts matched. Recheck the same Week 17 schedule-only listing on the next NFL board update.

The build and 385 tests passed, including public-file checks. Node checked the generated private review for both leagues. Chromium was unavailable for browser checks.

## Surface earlier excluded board times · December 27, 2026

The private coverage report and Data health now show the next excluded board kickoff, simultaneous starts, the count within 24 hours and projected board age. The page can narrow exclusions by board time and search. Refresh rejects inconsistent copies of withheld schedule conflicts.

The 2:55 a.m. Eastern replay had no excluded board entries. Synthetic tests covered the conflict paths. The league data and coverage lines matched the parent at the same clock. All 19 college starts and 12 of 13 NFL starts matched. Recheck the Week 17 schedule-only game on the next board update.

All five unverified frozen college games have now crossed six hours. Three need matching weekly finals and two need both sources. Two NFL games outside the cohort also need both sources. Recheck weekly files and archives for agreement before grading. The next scheduled frozen six-hour check is December 28 at 11 p.m. Eastern. The original 67 games remain 47 graded, 13 pending, five unverified, one excluded tie and one changed kickoff. Models, exclusions and prior outcomes are unchanged.

The build and 388 tests passed, including public-file checks. Node verified the timing filters and focus reset. Chromium was unavailable for browser testing.

## Reconcile weekly football files before saving · December 27, 2026

Both private refresh modes now recount games and result categories by week, check the next and latest kickoffs and oldest overdue start, and validate empty NFL playoff file timestamps. A synthetic swap between two completed weeks previously passed with unchanged season totals. Both modes now reject it before rendering or printing.

At 3:50 a.m. Eastern, all 19 college starts and 12 of 13 NFL starts matched in the seven-day window. The Week 17 schedule-only game remains. Recheck it on the next board update. The weekly files and archives still need to agree for five overdue frozen college games. Three need weekly finals and two need both sources. Two overdue NFL games outside the cohort need both sources. The next scheduled frozen six-hour check is December 28 at 11 p.m. Eastern.

The original 67 games remain 47 graded, 13 pending, five unverified, one excluded tie and one changed kickoff. Models, exclusions and earlier outcomes stayed intact. At the same clock, both leagues’ data, coverage lines and private HTML matched the parent. The build and 393 tests passed, including public-file checks. The Chromium executable was unavailable.

## Trace weekly score revisions to both files · December 27, 2026

The local football comparison now groups revisions by original and current week. It distinguishes winner reversals, same-winner changes and three kinds of tie changes. Each group compares the current timestamp with the earlier listing and the earlier copy of the destination week. A second count rejects misplaced revisions even when season totals balance.

Compared December 25 and 26 weekly sources using 72 GitHub files checked against their blob hashes. The 1,147 comparable weekly final candidates had no score revisions. Three newly observed NFL candidates stayed separate. All existing comparison fields matched the parent. A separate synthetic replay checked 10,000 pairs, including 5,550 revisions, against independent outcome categories.

The December 27 check still found five overdue college games and two overdue NFL games. Recheck the weekly files against the archives when the sources advance, and check the Week 17 schedule-only game on the next board update. No forecast was graded here. The original 67-game cohort, exclusions, adverse results and models are unchanged.

The build and 395 tests passed, including public-file safety checks. Chromium was unavailable for browser testing.

## Check unmatched schedule freshness before kickoff · December 27, 2026

Data health now filters unmatched starts by file age and shows each source’s exact 24-hour limit. The private coverage report separates schedule-only, hidden and board-only counts across the full seven-day window. Withheld starts use the weekly clock.

At 5:55 a.m. Eastern, all 19 college starts and 12 of 13 NFL starts matched. The Week 17 schedule-only listing relied on a recent file that would exceed 24 hours by kickoff. Recheck the weekly file and board on their next updates. Three overdue frozen college games still need weekly finals and two need both sources. Two overdue NFL games outside the cohort also need both sources.

The replay matched the parent’s league data and all existing coverage lines. The 67-game cohort remains 47 graded, 13 pending, five unverified, one excluded tie and one changed kickoff. Models, exclusions and earlier outcomes are unchanged.

The build and 396 tests passed, including public-file checks. Node verified the generated review and synthetic filter cases. Chromium was unavailable, so the browser interaction check remains open.

## Find unverified forecasts by weekly file · December 27, 2026

The private refresh summary now groups unverified forecasts by weekly file and shows file age, overdue counts and the evidence each group needs. In Performance, combine the weekly file with result checks or an exact event search. Missing listings stay separate.

At 6:57 a.m. Eastern, the Week 20 college file was within 24 hours but predated kickoff for all five overdue frozen games. Three need weekly finals and two need both sources. Recheck Week 20 and the matching archives for agreement. Both overdue NFL games outside the sample still need both sources. Recheck the unmatched NFL Week 17 listing when the board or schedule changes.

The replay matched the parent’s league data and all previous coverage lines. The original 67 games remain 47 graded, 13 pending, five unverified, one excluded tie and one changed kickoff. Models, exclusions and adverse results are unchanged.

The build and 398 tests passed, including public-file checks. Node verified the generated review and the synthetic browser fixture’s weekly filter. Chromium was unavailable, so keyboard and layout checks remain open.

## Recheck schedules and overdue scores together · December 27, 2026

The private coverage summary now flags weekly files shared by overdue games and upcoming starts. Data health links each such file to the remaining scheduled games and counts which kickoffs would use a file over 24 hours old. The return button restores focus to the same week.

At 7:58 a.m. Eastern, the board matched 13 of 13 NFL and 19 of 19 college starts in the seven-day window, including the previously unmatched Week 17 listing. Both overdue NFL games outside the frozen sample now have archive scores. They still need weekly finals. Three overdue frozen college games need weekly finals and two need both sources.

Recheck the college Week 20 and NFL Week 16 files when they update. If unchanged, those files would exceed 24 hours at all 19 and 10 respective kickoffs in the window. Reconcile any finals against the archives before grading. The original 67 games remain 47 graded, 13 pending, five unverified, one excluded tie and one changed kickoff. Models, exclusions and adverse results are unchanged.

The replay matched the parent’s league data and previous coverage lines. The build and 400 tests passed, including public-file checks. Node verified the generated review and synthetic navigation. Chromium was unavailable for browser checks.

## Reconcile score arrivals and withdrawals by weekly file · December 27, 2026

Preflight now compares a withdrawn score’s current file against both the previous listing and the destination week’s earlier file. It separates the file’s timing relative to kickoff from the wait at review time. Independent counts by week pair and timing catch missing or misplaced transitions even when season totals balance.

Comparing the December 25 and 27 NFL snapshots found 225 unchanged weekly score candidates, three arrivals and no withdrawals. A separate simulated rollback flagged all three as withdrawals from a file that predated kickoff. The existing comparison fields and football review matched the parent.

At 8:54 a.m. Eastern, all 13 NFL and 19 college starts in the seven-day window matched. All five overdue frozen college games now have archive scores, as do two overdue NFL games outside the cohort. Recheck college Week 20 and NFL Week 16 when the weekly files update. Require matching weekly finals before grading. The original 67 games remain 47 graded, 13 pending, five unverified, one excluded tie and one changed kickoff. Models, exclusions and adverse results are unchanged.

The build and 402 tests passed, including public-file checks. Chromium was unavailable for browser testing.

## Follow previously overdue frozen forecasts · December 27, 2026

Performance now follows every frozen game that was overdue in the earlier review, including games still waiting. Filter by current status and earlier archive evidence, search by event ID and open the current evidence when available. The comparison leaves the original grades and notebook untouched.

Between the 8:54 and 10:00 a.m. Eastern reviews, all five overdue college forecasts gained matching weekly finals and archive confirmations. The original 67 games now comprise 52 graded, 13 pending, one excluded tie and one changed kickoff. No other grade or winner changed. Models, exclusions and adverse evidence are unchanged.

The seven-day window matched 13 of 13 NFL and 19 of 19 college starts. Two overdue NFL games outside the cohort still have only archive scores. Recheck Week 16 when its weekly file advances and require agreement before treating those results as verified.

The build and 403 tests passed, including public-file checks. The current league data and coverage matched the parent. Node verified all five evidence links and exact event searches across both private reviews. Chromium was unavailable for the browser interaction and layout checks.

## Track frozen games across weekly files · December 27, 2026

Performance now shows games that kept their original ID, ordered teams and kickoff but moved weeks. The comparison identifies score changes even when the winner stays the same. It checks the current file against the earlier listing and the destination week’s previous timestamp. These moves stay separate from same-week warnings and do not change grades.

Between the 10:51 and 10:53 a.m. Eastern checks, both overdue NFL Week 16 games gained weekly finals that agreed with the archive. Both were outside the frozen sample. All 228 previous NFL weekly finals were unchanged. Neither league had an overdue weekly score at the second check. Seven-day coverage matched 13 of 13 NFL and 19 of 19 college starts.

The original 67 games still comprise 52 graded, 13 pending, one excluded tie and one changed kickoff. No frozen game moved weeks in these reviews. Models, exclusions and adverse evidence are unchanged. Recheck the college Week 20 file before the next frozen kickoff at 5 p.m. Eastern on December 28. Its current timestamp will be over 24 hours old by then.

The build and 404 tests passed, including public-file checks. Synthetic tests covered week moves and timestamp rollbacks. Node compared both private reviews across all 67 games. Current data and coverage matched the parent. Chromium was unavailable for keyboard and viewport testing.

## Flag possible duplicate college listings · December 27, 2026

Matchups warns when a board-only card and a weekly listing have different event IDs but identical ordered team codes and kickoff. Data health shows the IDs and file times, including hidden and later weekly starts. The build checks the groups against the weekly index before saving. No listings, grades or notes are combined.

At 11:53 a.m. Eastern, seven-day coverage matched 13 of 13 NFL and 19 of 19 college starts. Neither league had an overdue score or a detected ID overlap. The 67 frozen games still include 52 graded, 13 pending, one excluded tie and one changed kickoff. Models and adverse evidence are unchanged.

The build and 406 tests passed, including public-file checks. Synthetic cases exercised overlaps and filters. Current league data and coverage matched the parent. Chromium was unavailable and the browser download returned HTTP 403, so keyboard and layout checks remain open.

The next frozen kickoff is December 28 at 5 p.m. Eastern. Recheck the college Week 20 file and board before then. Both will exceed 24 hours at kickoff without updates.

## Check both schedules before frozen kickoffs · December 27, 2026

Performance now groups every pending forecast at the next kickoff and shows separate weekly and board deadlines. The filter advances at kickoff, including when consecutive groups have the same size. The coverage report separates missing listings from files that would exceed 24 hours at kickoff.

At 1:51 p.m. Eastern, all 15 upcoming NFL starts were visible. Four matched the board and 11 Week 17 starts were schedule only. All 19 college starts matched. Six NFL games were inside the first six hours after kickoff without weekly finals. Neither league had overdue scores. The next six-hour check is December 27 at 7 p.m. Eastern.

The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. No models, exclusions or adverse evidence changed. Recheck both college sources before December 28 at 5 p.m. Eastern. Both would exceed 24 hours at that kickoff without updates.

The build and 408 tests passed, including public-file checks. Independent calculations matched the generated page for all 13 pending kickoffs, both file deadlines and exact ID searches. League data and existing coverage lines matched the parent. Chromium was unavailable for browser checks.

## Football checks without basketball or a saved page · December 27, 2026

Use `python refresh.py --check-football` for an aggregate schedule and score check or `python refresh.py --football-only --coverage` for a private football page. Both retain the original exclusions and validate both leagues before returning coverage. The default refresh still requires all five sources.

At 2:47 p.m. Eastern, four of 15 upcoming NFL starts matched the board. The other 11 were schedule only. All 19 upcoming college starts matched. Six NFL games awaited weekly finals and none were overdue in either league. Recheck the NFL weekly file at 7 p.m. Eastern on December 27. Refresh both college sources before the next frozen kickoff at 5 p.m. Eastern on December 28.

The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. Models and adverse evidence are unchanged. Replaying GitHub files locally at the same clock reproduced all 43 coverage lines in both modes and the parent football page byte for byte. The build and 413 tests passed, including public-file checks. The replay substituted local reads for Git transport. Chromium was unavailable for browser checks.

## Weekly file coverage in football checks · December 27, 2026

The refresh now checks the season index against the Git tree before reading weekly games. It skips unlisted file contents, preserves their names in Data health and reports them separately from numbering gaps in both terminal modes. Missing required files stop collection.

At 3:54 p.m. Eastern, all 19 upcoming college starts matched, but the college index and weekly files skipped numbers 16 through 19. This does not establish missing games. Four of 15 upcoming NFL starts matched. The other 11 were Week 17 schedule listings. Six NFL games awaited both sources and none were overdue. Recheck Week 16 and the archive by 7 p.m. Eastern on December 27. Refresh the college board and Week 20 file before December 28 at 5 p.m. Eastern.

The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. No models or adverse evidence changed. A fixed-clock replay of GitHub files with local transport preserved all 43 previous coverage lines and the exact private page. Only the college numbering warning was added to the summary. The build and 416 tests passed, including public-file checks. The Chromium executable was unavailable.

## Recent football results by kickoff · December 27, 2026

Both terminal coverage modes now group the past 24 hours of weekly starts by exact kickoff and week. Each group shows verified results, reasons for unverified finals and which sources are still needed. The six-hour deadline remains visible for every group awaiting weekly scores. Older gaps stay in the season totals.

At 4:50 p.m. Eastern the rolling window contained nine NFL starts and two college starts. One NFL and both college results were verified. Eight NFL games still needed both sources. Check Week 16 and the archive on December 27 at 7 p.m. Eastern for six games, then at 10:05 and 10:25 p.m. for one each. No weekly scores were overdue. Two of 16 upcoming NFL starts and all 19 college starts matched the board. The remaining 14 Week 17 starts were schedule only.

The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. No models or adverse evidence changed. A local replay of GitHub files reproduced all 44 previous coverage lines and the exact private page. Both commands agreed on all 52 lines and independent weekly counts matched. The build and 421 tests passed, including public-file checks. Chromium was unavailable for browser testing.

## Compare team histories without leaving a weekly listing · December 27, 2026

Schedule-only football cards now offer Compare histories for exact weekly matches. The dialog shows verified meetings, common opponents and game logs. It preserves the selected game and filters, keeps kickoff and possible duplicate warnings visible and returns focus on close. Open Research lab remains available for custom filters.

At 5:51 p.m. Eastern, the archive had scores for six NFL starts that still lacked Week 16 finals. Two later starts needed both sources. None were overdue. Check the weekly file for agreement by 7 p.m. Eastern on December 27, then recheck both sources at 10:05 and 10:25 p.m. All 19 upcoming college starts and two of 16 NFL starts matched the board. The other 14 NFL games had weekly listings only.

The build and 422 tests passed, including public-file checks. A local JavaScript replay exercised all 14 schedule-only cards at all three sample sizes. League data and coverage matched the parent. Chromium was unavailable, so native keyboard behavior and layout remain unverified. The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. No models or adverse evidence changed.

## First kickoff affected by schedule file age · December 27, 2026

Data health and both football coverage commands now identify the next kickoff needing a refresh. The table can also show affected starts in the next 24 hours. It includes matched games and distinguishes the weekly file, board and games needing both.

At 6:54 p.m. Eastern on December 27, all 19 upcoming college games matched. Refresh Week 20 before the December 28 kickoff at 2 p.m. Eastern. The next frozen kickoff follows at 5 p.m. The board would still be within 24 hours at both starts. Two of 16 NFL games matched and 14 had weekly listings only. Both NFL files need refreshing before the December 28 game at 8:15 p.m. Eastern.

Six NFL archive scores still lacked Week 16 confirmation. Recheck at 7 p.m. Eastern on December 27 and check both sources for the later games at 10:05 and 10:25 p.m. No score was overdue at review time. The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. Models, exclusions and adverse evidence are unchanged.

The build and 425 tests passed, including public-file checks. Local replay of GitHub files produced identical summaries in both modes. Independent calculations agreed with the page filters across 35 starts at 49 league and clock combinations. The embedded league data matched the parent at fixed revisions and time. Chromium was unavailable for native keyboard and layout checks.

## Recent football results in Data health · December 27, 2026

The private review now groups the past 24 hours of weekly starts by exact kickoff and week. Expand a group for the weekly update, event IDs, verification status, archive evidence and any six-hour check. The list stays fixed at build time and omits score values.

At 8 p.m. Eastern on December 27, all 16 upcoming NFL starts and all 19 college starts matched the board. The 14 previously schedule-only NFL games now had board matches. Six games had archive scores but were overdue for Week 16 finals. The weekly file still predated kickoff. Check for a newer file and require agreement before verification. Two later games needed both sources, with checks at 10:05 and 10:25 p.m. Eastern. Refresh college Week 20 before December 28 at 2 p.m. Eastern.

The build and 427 tests passed, including public-file checks. In a local replay of GitHub files, the page matched the weekly index before and after a kickoff left the 24-hour window. At fixed revisions and time, the embedded data and terminal summary matched the parent. Chromium was unavailable for native keyboard and layout checks. The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. Models and adverse evidence are unchanged.

## Retrospective forecast integrity · December 27, 2026

The football evaluator now rechecks probability metrics, calibration and the range obtained by leaving out each UTC week before returning verification evidence. A synthetic replay reproduced a week assignment error when a Sunday kickoff appeared as Monday in another time zone. Converting to UTC before assigning calendar days fixed it.

At 8:50 p.m. Eastern on December 27, all 16 upcoming NFL starts and all 19 college starts matched the board. Eight NFL games had archive scores awaiting Week 16 confirmation, including six overdue games. Check for a newer weekly file and require agreement. The next checks are December 27 at 10:05 and 10:25 p.m. Eastern. The latest kickoff still needed both sources, with a check on December 28 at 2:20 a.m. Eastern. Refresh college Week 20 before December 28 at 2 p.m. Eastern.

The build and 431 tests passed, including public-file checks. Local replay of GitHub files reproduced the parent’s private football page and coverage byte for byte at fixed revisions and time. The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. No models, exclusions or adverse evidence changed.

## Current football gap alerts · December 27, 2026

The optional `--check-football --fail-on-gaps` check now returns 3 for actionable schedule and result gaps after validating both leagues. It distinguishes overdue games with archive scores from games needing both sources and retains unresolved frozen games when weekly listings disappear. It saves no page.

At 9:54 p.m. Eastern, a local replay of GitHub files matched all 16 upcoming NFL and 19 college starts. One NFL and two college starts in the next day needed a newer weekly file before kickoff. Six overdue NFL games had archive scores awaiting Week 16 confirmation. Check the next two at 10:05 and 10:25 p.m. Eastern and the game needing both sources at 2:20 a.m. Eastern on December 28. Require agreement before verification. Refresh college Week 20 before the 2 p.m. Eastern kickoff on December 28. College weeks 16 through 19 remain absent from the index and files, so coverage outside listed games is unknown.

The build and 437 tests passed, including public-file checks. The replay returned 3 and the default coverage and private page matched the parent byte for byte at the same revisions and time. The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. Models and adverse evidence are unchanged.

## Confirm football point errors and forecast changes · December 27, 2026

The evaluator now checks the selected log entries at both cutoffs and recalculates margin and total errors from the named fields before returning verification evidence. Synthetic tests reproduced swapped columns and stale 24-hour values that passed the earlier count checks. A withdrawn weekly score now has a regression test covering both the paired comparison and the remaining verified tie. Forecasts, exclusions and adverse evidence are unchanged.

At 10:55 p.m. Eastern on December 27, a local replay of GitHub files matched all 16 upcoming NFL and 19 college starts. Eight overdue Week 16 games had archive scores awaiting weekly confirmation. The weekly file still predated kickoff. Recheck Week 16 and require score agreement. The remaining game needed both sources with a six-hour check at 2:20 a.m. Eastern on December 28. Refresh college Week 20 before 2 p.m. and NFL Week 16 before 8:15 p.m. Eastern on December 28.

The build and 442 tests passed, including public-file checks. At fixed revisions and time the private football page and coverage output matched the parent byte for byte. The gap check returned 3. The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. Chromium was unavailable for browser checks.

## Score disagreements and overdue game shortcuts · December 28, 2026

A synthetic replay reproduced an unresolved score disagreement falling out of the optional football gap check after 24 hours. The check now keeps conflicting recorded finals visible regardless of age and counts each once. Private score alerts open the corresponding Data health filter across all weeks. Keyboard users can return to the alert.

At 1:55 a.m. Eastern on December 28, all 16 upcoming NFL starts and all 19 college starts matched the board. The weekly file still predated eight overdue Week 16 starts with archive scores. A local Node replay selected exactly those eight games via Weekly final needed. The ninth game still needed both sources. Recheck it at 2:20 a.m. Eastern and require score agreement. Refresh college Week 20 before 2 p.m. and NFL Week 16 before 8:15 p.m. Eastern on December 28.

The build and 445 tests passed, including public-file checks. Coverage output and embedded data matched the parent at fixed revisions and time. Chromium was unavailable for native keyboard and layout checks. The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. Models and adverse evidence are unchanged.

## Prevent simultaneous NFL assignments across weeks · December 28, 2026

Synthetic schedules reproduced a club playing twice at the same instant under different weekly IDs. Season preflight and private refresh now stop before grading when that occurs. The check includes playoff games and compares earlier snapshots independently. Updated synthetic roster, playoff and score revision fixtures that had reused one kickoff for separate games.

At 2:49 a.m. Eastern on December 28, the ninth Week 16 start had reached six hours and gained an archive score. All nine overdue games still needed weekly confirmation. The file predated their kickoffs. Recheck Week 16 and require score agreement before verification. All 16 upcoming NFL and 19 college starts matched the board. Refresh college Week 20 before 2 p.m. and NFL Week 16 before 8:15 p.m. Eastern on December 28.

The build and 451 tests passed, including public-file checks. At fixed GitHub revisions and time, the private page and coverage output matched the parent byte for byte. The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. No models, exclusions or adverse evidence changed.

## Football refresh deadlines by file · December 28, 2026

Both football coverage commands and Data health now show when to replace each affected weekly file or board in the next 24 hours. The first affected kickoff sets the deadline. The last sets the minimum generation time for a replacement to cover the group. The private page advances these reminders independently of search filters.

At 3:52 a.m. Eastern on December 28, all 16 listed NFL and 19 listed college starts in the next seven days matched. College weeks 16 through 19 remain absent from both the index and files. Recheck college Week 20 before 2 p.m. Eastern for two starts and NFL Week 16 before 8:15 p.m. for one. Week 16 still predates nine overdue starts with archive scores. Check for a newer file and require agreement before verification.

The build and 454 tests passed, including public-file checks. At fixed GitHub revisions and time, the coverage commands agreed and the embedded league data and prior coverage lines were unchanged. An independent calculation matched the private page logic in Node across 143 league and clock combinations. Chromium was unavailable for native layout and keyboard checks. The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. Models, exclusions and adverse evidence are unchanged.

## Reject simultaneous college football assignments · December 28, 2026

Synthetic games reproduced one team appearing in two finals under different event IDs. Single-week checks, season comparisons and private refresh now reject the same team key at one confirmed instant, even across files or on opposite sides. Both refresh modes stopped before rendering, saving or printing partial coverage when tested with conflicting college weeks.

At 4:48 a.m. Eastern on December 28, a replay of GitHub files matched all 16 listed NFL and 19 listed college starts in the next seven days. No college team key collision appeared. College weeks 16 through 19 still lack index entries and files. Recheck college Week 20 before 2 p.m. Eastern and NFL Week 16 before 8:15 p.m. Eastern. Nine overdue NFL games still need weekly confirmation of archive scores. Require agreement before grading.

The build and 458 tests passed, including public-file checks. The private football page and coverage matched the parent byte for byte at fixed revisions and time. Chromium was unavailable for native browser checks. The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. No models, exclusions or adverse evidence changed.

## Recheck retrospective football forecast selection · December 28, 2026

The evaluator now checks each verified non-tied game against the archived matchup and accepted live log before pooling probabilities. Synthetic tests reproduced swapped timing labels with unchanged totals, incorrect exclusion reasons and reordered forecast columns. The new checks rejected those errors and preserved prior evidence. Neither refresh mode printed partial coverage or saved a page when given a timing fault.

At 5:55 a.m. Eastern on December 28, a GitHub replay matched all 16 listed NFL and 19 listed college starts in the next seven days. College weeks 16 through 19 still lack index entries and files. Recheck college Week 20 before 2 p.m. Eastern and NFL Week 16 before 8:15 p.m. Eastern. Nine overdue NFL games have archive scores but the weekly file predates kickoff. Require a newer weekly final and agreement before verification.

The build and 461 tests passed, including public-file checks. At fixed revisions and time, the private football page and coverage matched the parent byte for byte. Chromium was unavailable for native browser checks. The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. No models, exclusions or adverse evidence changed.

## Find the oldest overdue football scores · December 28, 2026

Football coverage now splits the earliest overdue kickoff by evidence needed and counts games still missing a weekly score at least 24 hours after kickoff. The private review filters both groups across weeks. The device clock cannot move games between them.

At 7:56 a.m. Eastern on December 28, the GitHub replay matched all 16 listed NFL and 19 listed college starts in the next seven days. Six of nine overdue NFL games shared the earliest kickoff. All nine had archive scores and a weekly file generated before kickoff. None had reached 24 hours. Recheck college Week 20 before 2 p.m. Eastern and NFL Week 16 before 8:15 p.m. Eastern. Require matching weekly finals before verification.

The build and 463 tests passed, including public-file checks. Both filters matched an independent selection from weekly listings. At fixed revisions and time, the embedded data and all prior coverage lines matched the parent byte for byte. Native browser checks remain blocked by the missing Chromium executable. The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. Models, exclusions and adverse evidence are unchanged.

## Catch duplicate NFL listings after rescheduling · December 28, 2026

The weekly validator now rejects a repeated NFL provider event reference even if the listing ID, week and kickoff changed. Local comparisons flag references that move between listings or disappear from retained games. The checks expose only aggregate counts and affected weeks. Both refresh modes rejected a synthetic duplicate before evaluation or output.

At 8:55 a.m. Eastern on December 28, all 272 NFL listings had unique references and the comparison against the pinned NFL revision found no reassigned or changed links. All 16 listed NFL and 19 listed college starts matched in the seven-day window. College weeks 16 through 19 still lack index entries and files. Nine overdue NFL games still need weekly confirmation of archive scores. Recheck college Week 20 before 2 p.m. Eastern and NFL Week 16 before 8:15 p.m. Eastern.

The build and 469 tests passed, including public-file checks. The private football page and coverage matched the parent byte for byte at fixed revisions and time. Native browser checks could not run because the Chromium executable was missing. The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. Models, exclusions and adverse evidence are unchanged.

## Find upcoming frozen games that need a schedule recheck · December 28, 2026

Performance now filters the first affected kickoff and all affected starts in the next 24 hours. Football coverage reports which games at the first affected start need weekly evidence, board evidence or both. A replay caught a single-game count displaying a boolean. The corrected output preserves every prior coverage line and all embedded review data.

At 9:52 a.m. Eastern on December 28, all 16 listed NFL and 19 listed college starts matched in the next seven days. College weeks 16 through 19 still have no index entries or files. The next frozen college start was covered. If unchanged, both college sources need refreshing before 2 p.m. Eastern on December 29. Recheck NFL Week 16 before 8:15 p.m. Eastern on December 28. Nine overdue NFL games still require weekly finals and archive agreement.

The build and 471 tests passed, including public-file checks. Both JavaScript selections matched an independent check at 169 hourly instants per league. Native browser checks remain blocked by the missing Chromium executable. The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. Models, exclusions and adverse evidence are unchanged.

## Separate stale matches from upcoming deadlines and reconcile NFL Week 16 · December 28, 2026

Data health now separates upcoming matches with stale files from still-recent matches that need a refresh by kickoff in the next 24 hours. The summary distinguishes weekly, board and combined staleness before search. Both filters advance with the review clock.

At 10:53 a.m. Eastern, all 16 NFL matches had stale weekly files and nine Week 16 games had only archive scores. At 10:57 a.m. Eastern, the updated NFL weekly files cleared all 16 alerts. The same nine games had weekly finals agreeing with the archive. Their week, teams and kickoff were unchanged. No other NFL result changed in the weekly index. Neither league had an overdue weekly final.

All 16 listed NFL and 19 listed college starts matched in the seven-day window. College weeks 16 through 19 still lack index entries and files, so their game counts remain unknown. Recheck the next frozen college start at 5 p.m. Eastern on December 28 and verify the result when both sources report it. If unchanged, refresh the college Week 20 file and board before 2 p.m. Eastern on December 29.

The build and 472 tests passed, including public-file checks. On both snapshots the filter IDs matched an independent calculation at 169 hourly instants per league. Coverage and embedded data matched the parent at each fixed time and revision. Native browser checks remain blocked by the missing Chromium executable. The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. Models, exclusions and adverse evidence are unchanged.

## Follow recent board starts missing from every weekly file · December 28, 2026

Data health and football coverage now retain IDs still on the board for 24 hours after scheduled kickoff when the weekly files lack the ID. The terminal gives the next six-hour check and counts only. The private review lists all distinct times. A later scheduled copy takes precedence, and the gap check avoids a second alert for an ID already flagged in the frozen review.

At 1:51 p.m. Eastern on December 28, all 16 listed NFL and 19 listed college starts matched in the seven-day window. Neither league had a recent board ID missing from weekly files or an overdue weekly final. College weeks 16 through 19 still have no index entries or files, so coverage there is unknown. Next, check the frozen college start at 5 p.m. Eastern on December 28 and await weekly and archive agreement. If unchanged, refresh both college sources before 2 p.m. Eastern on December 29.

The build and 477 tests passed, including public-file checks. An additional 480 synthetic clock and input order checks passed. Coverage and embedded review data matched the parent at two fixed snapshots, including after a college board and archive update. Chromium could not launch because its executable was missing. The 67 original games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. Models, exclusions and adverse evidence are unchanged.

## Follow frozen games without weekly listings · December 28, 2026

Performance now separates due and upcoming six-hour listing checks from score checks. The coverage summary reports the count due and the next group. The original kickoff supplies the deadline even when both current schedules omit an ID. A returned listing with changed teams or kickoff stays outside the missing group and cannot grade the original forecast.

At 2:55 p.m. Eastern on December 28, all 16 listed NFL and 18 listed college starts matched in the seven-day window. Neither league had overdue weekly finals. College weeks 16 through 19 remain absent from the index and files. One college game outside the cohort awaits its weekly final with a check at 8 p.m. Eastern. Recheck the 5 p.m. frozen college start and look for weekly and archive agreement at 11 p.m. Eastern. If unchanged, refresh the college Week 20 file and board before 2 p.m. Eastern on December 29.

The build and 479 tests passed, including public-file checks. Synthetic filter IDs and terminal deadlines matched an independent calculation at 228 clock instants. No frozen ID lacked a weekly listing in the current replay. Coverage and embedded data matched the parent at fixed revisions and time. Chromium could not launch because the executable was missing. The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. Models, exclusions and adverse evidence are unchanged.

## Protect football forecast history through the original cutoff · December 28, 2026

Current 2026 refreshes now compare both football logs with the December 13 board revision before reporting coverage or writing a review. The check includes excluded rows. The replay found college week renumbering with otherwise identical histories. The check reports an aggregate count for unique whole-game moves and supplies no replacement IDs for grading.

The build and 483 tests passed, including public-file checks. A separate synthetic check covered 1,024 week assignments across two games. All seven valid assignments passed and the other 1,017 failed as expected. Coverage and the private page matched the parent byte for byte at fixed revisions and time. Chromium could not launch because its executable was missing. The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. Models, exclusions and adverse evidence are unchanged. The comparison cannot detect edits limited to entries after the cutoff.

At 3:49 p.m. Eastern on December 28, all 16 listed NFL and 18 listed college starts matched in the seven-day window. Neither league had overdue weekly finals. College weeks 16 through 19 still lack index entries and files, so coverage there remains unknown. Recheck the 5 p.m. frozen college kickoff, the outstanding weekly final outside the cohort at 8 p.m. and weekly and archive agreement for the frozen game at 11 p.m. Eastern. If unchanged, the college Week 20 file and board need refreshing before 2 p.m. Eastern on December 29.

## Compare forecasts and exclusions with the last reviewed board · December 28, 2026

Current 2026 checks and saved reviews accept `--since-board SHA` to compare both football logs and shared exclusions through a previous board commit minute. The December 13 comparison still runs first. Carry the full board ID from the latest successful check into the next review. Without the option, changes confined to later history remain outside the fixed comparison.

The build and 490 tests passed, including public-file checks. A local Git fixture accepted an append and rejected three history changes. Replaying two GitHub board revisions with verified source files passed both comparisons. The coverage summaries and private page matched the parent byte for byte at the same clock. Chromium could not start because its executable was missing. The original 67 games remain 52 graded, 13 pending, one excluded tie and one changed kickoff. Models, exclusions and adverse evidence are unchanged.

At 4:54 p.m. Eastern on December 28, all 16 listed NFL and 18 listed college starts matched over seven days with no overdue weekly finals. The college board update cleared its prior refresh warning. Week 20 still needs a schedule update before 2 p.m. Eastern on December 29. Weeks 16 through 19 still have neither index entries nor files. Check the outstanding college weekly final at 8 p.m. and weekly and archive agreement for the 5 p.m. frozen kickoff at 11 p.m. Eastern.

## Find earlier board IDs missing from both schedules · December 28, 2026

With `--since-board`, Data health and coverage now flag earlier timed IDs missing from both the current board and every indexed week. The comparison spans the past 24 hours and next seven days. The gap check counts each disappearance once and preserves existing frozen alerts. Retain the earlier revision for unresolved IDs because a later comparison can only see the supplied board.

The build and 494 tests passed, including public-file checks. The two verified board snapshots showed no such disappearance. Coverage and embedded review data matched the parent at a fixed clock. Adding two synthetic IDs only to the earlier board produced one elapsed and one upcoming warning, with all other review data unchanged. Chromium could not start because its executable was missing.

At 5:57 p.m. Eastern on December 28, all 16 listed NFL and 17 listed college starts matched in the seven-day window. College weeks 16 through 19 still have no index entries or files. Two weekly finals were outstanding, neither overdue. Recheck at 8 p.m. and 11 p.m. Eastern. The 5 p.m. frozen start is unverified. The original 67 games remain 52 graded, 12 pending, one unverified, one excluded tie and one changed kickoff. Models, exclusions and adverse evidence are unchanged.

For December 29, recheck the college Week 20 file before 2 p.m. Eastern and both that file and the board before 5:30 p.m. Eastern. Confirm weekly and archive agreement before grading.

## Check current football forecasts before saving a checkpoint · December 28, 2026

Current 2026 refreshes now reject forecast minutes after the board commit and inconsistent new game keys on first read. The board clock must fall between the original cutoff and the review. These checks run before coverage or page creation with or without `--since-board`. The original 67 games, models, exclusions, scoring and adverse evidence are unchanged.

The build and 498 tests passed, including the public-file checks. Both logs and shared flags from December 28 at 6:41 p.m. Eastern passed comparison with the December 13 snapshot. All 14,316 current rows passed the timestamp and key checks. The comparison retained 38 college week-only ID changes without transferring grades. Source file hashes matched GitHub. Chromium was unavailable for the browser test.

At 6:48 p.m. Eastern the college Week 20 file still lacked two weekly finals. Both starts followed the file update. Recheck at 8 p.m. and 11 p.m. Eastern and require archive agreement before grading. This was a single-week check. No new results were graded. Next, compare current board generation times by league with the previous review to catch older schedules in newer commits.

## Detect older schedules in newer football board commits · December 28, 2026

The current 2026 refresh checks each league against the original board and the optional previous board. It stops before producing coverage or saving a review if a generation time moves backward or exceeds its own commit minute. No extra source downloads are needed. Equal minutes remain valid. The original 67 games, exclusions, adverse evidence, models and grading are unchanged.

The build and 504 tests passed, including the public-file checks. An independent comparison matched all 1,458 synthetic timestamp combinations, accepting 110 and rejecting 1,348. Verified copies of the December 13 and two December 28 snapshots passed. Between the 6:41 and 7:37 p.m. Eastern commits the NFL generation time advanced 162 minutes and the college time advanced 45 minutes. Chromium could not launch because the executable was missing.

At 7:51 p.m. Eastern, the college Week 20 check found two outstanding weekly finals, neither overdue. Recheck at 8 p.m. and 11 p.m. Eastern and require archive agreement before grading. No new results were graded. The next schedule issue is identifying changes to event IDs or kickoff times when two boards carry an identical generation minute.

## Review schedule changes at identical board timestamps · December 28, 2026

With `--since-board`, a change to the schedule at the same generation minute now produces one warning per affected league. Data health shows unmatched rows from each board. Coverage prints counts only. The gap check returns exit 3 while ordinary reviews remain available for investigation. No changes to models, scoring, the original 67 games, exclusions or adverse evidence.

The build and 508 tests passed, including public-file checks and Node tests for the private table. Chromium could not launch because its executable was missing. The 7:37 and 7:59 p.m. Eastern board commits shared the college generation minute. All 19 college rows matched. In temporary copies, 95 individual changes to IDs, kickoff times, team order and row counts produced the expected differences. The NFL board advanced 38 minutes.

At 8:52 p.m. Eastern, all 17 upcoming college Week 20 listings in the seven-day window matched the board by ID, kickoff and team codes. The weekly file and Week 20 archive both lacked scores for two starts. One weekly check was overdue and the next is due at 11 p.m. Eastern. Neither game was graded. Next, compare the next weekly update with the archive, checking for duplicate IDs across archive weeks before accepting results. Review the impact of schedule differences on saved matchups.

## Find saved events affected by board warnings · December 28, 2026

Notebook now filters saved football IDs missing from both schedules or affected by conflicting listings at one generation minute. Expand the entry for earlier kickoff times or previous and current rows. The comparison works alongside search, results and weekly rechecks. It requires an earlier board supplied at refresh. Warnings never update saved entries or scores. The original 67 games, exclusions, models and adverse evidence remain unchanged.

The build and 510 tests passed, including Node checks of the generated script and public-file checks. In a separate 5,000-entry synthetic notebook, the rendered HTML matched every expected ID and warning. The combined filter counted 1,104 distinct entries, with 64 in both groups. Chromium was unavailable, so keyboard and visual browser checks remain open.

At 9:49 p.m. Eastern on December 28, all 17 upcoming college Week 20 starts matched the board by ID, kickoff and team codes. The weekly file and Week 20 archive still lacked two scores. One check was overdue and the next is due at 11 p.m. Eastern. No new results were graded. Next, recheck both sources, screen the full archive for duplicate IDs before grading, and check whether schedule changes affect any saved research reminders.

## Preserve the original matchup when editing a note · December 28, 2026

Text edits and navigation now preserve the teams and kickoff of a note without an estimate. The matchup card offers an explicit move when the schedule differs or the original identity is unknown. Notebook can compare a note with the weekly or result schedule while keeping it ungraded. Older entries without saved teams no longer borrow current team names. The original 67 games, exclusions, adverse evidence, models and grades are unchanged.

The build and 515 tests passed, including public-file checks. All 64 additional synthetic NFL and college import, editor, autosave and reimport cases passed. A moved start received a reminder only after explicit reassignment. Chromium was unavailable for visual and keyboard checks.

At 10:53 p.m. Eastern on December 28 all 17 upcoming college Week 20 starts in the seven-day window matched by ID, team order and kickoff. The weekly file and Week 20 archive still lacked two scores, one past its six-hour check and the other due at 11 p.m. Eastern. No new grades were assigned. Next, check both sources after that deadline and check for duplicate IDs across all archive weeks before accepting any final.

## Reject weekly updates dated after their schedule commit · December 28, 2026

Current and pinned refreshes now reject an indexed NFL or college week generated beyond the second of its schedule commit. A synthetic pregame commit with a purported postgame final demonstrated why checking only the later review clock was insufficient. The original 67-game cohort, exclusions, adverse evidence, models and grades are unchanged.

The build and 518 tests passed, including public-file checks. The weekly timestamp and schedule checks passed on 18 current and 18 pinned NFL files, plus 16 current and 15 pinned college files, using GitHub revision timestamps. These were file checks. A full private refresh was not run. Chromium was unavailable for browser checks.

At 11:52 p.m. Eastern all 17 upcoming Week 20 college starts in the seven-day window matched by event ID, team order and kickoff. Both six-hour deadlines had passed. Each overdue ID appeared once across the 16 indexed college archive files, with no score there or in the weekly file. No new grades were assigned. Next, recheck when either source updates, scan the full archive for duplicate identities and require matching weekly and original archive evidence before accepting a final.

## Check archive scores against the selected board commit · December 29, 2026

Current and pinned football refreshes now reject a complete score in a unique original archive entry when the selected board commit is dated at or before its recorded kickoff. This also protects the missing-result queue before a weekly final arrives. Older local inputs without a commit time cannot perform this check. The original 67 games, exclusions, adverse evidence and models remain unchanged.

The build and 523 tests passed, including public-file checks. Chromium was unavailable. A separate timestamp check passed on 16 college and 11 NFL archive files at board revision `090bd216e7`. NFL archive paths for weeks 1 through 5 returned 404. This was a targeted source check. No full private refresh or new grading was performed.

At 12:54 a.m. Eastern, all 17 upcoming college Week 20 and 16 NFL Week 17 starts within seven days matched the board by ID, ordered teams and kickoff. Both overdue college starts still lacked weekly and archive scores. Next, recheck those sources when they change and verify identities across the full archive before grading. A later archive commit alone cannot establish when a score first appeared.

## Find changed archive scores by week · December 29, 2026

With `--since-board SHA`, Data health and coverage now count added, lost and revised archive scores and changes in matchup by file week. The gap check flags each week with a loss, revision or different matchup once. No prior score is used for verification. The original 67 games, exclusions, adverse evidence and models remain unchanged.

The build and 529 tests passed, including synthetic review integration, Node rendering and public-file checks. A synthetic review with an archive warning preserved the verified result and every other review field. Chromium was unavailable for visual and keyboard checks.

At 1:48 a.m. Eastern, all 17 upcoming Week 20 college starts in the next seven days matched. Both overdue games lacked weekly and archive scores. The college Week 20 and NFL Week 16 archive files were unchanged between board revisions `090bd216e7` and `90be038a93`. This was a targeted comparison. No full private refresh or new grading was performed. Next, check the first revision with new score evidence against the earlier archive, scan the full current archive for duplicates and require weekly agreement.

## Guard against weekly schedule rollbacks · December 29, 2026

Added independent `--since-nfl` and `--since-cfb` checks. A dropped week or an older weekly update stops the refresh. Schedule or result changes at identical update times appear in Data health, coverage and the gap alert. Earlier results cannot supply current grades. The original 67 games, exclusions, adverse evidence and models remain unchanged.

The build and 534 tests passed, including public-file checks and synthetic comparisons. Chromium was unavailable. Replayed GitHub files locally with the source revisions and times supplied to the comparison. All 18 NFL file times were unchanged from `b7238e0d90` to `3f75d51669` with no differing event evidence. College revision `c26fe5ddcf` had 15 newer weeks and one added week against the December 13 pinned revision. All 34 current weekly files passed schedule validation. This was a targeted replay without a full private refresh.

At 2:54 a.m. Eastern, all 17 upcoming college Week 20 and 16 NFL Week 17 starts checked matched by ID, ordered teams and kickoff. Two college starts and one NFL Week 16 start were overdue with no score in the weekly or corresponding archive file. Next, compare new weekly revisions with these checkpoints and require unique original archive agreement before grading. No new grades were assigned.

## Find missing listings and changed scores in newer weekly files · December 29, 2026

The NFL and college checkpoint checks now compare event IDs across every indexed week, including newly added files. Data health and command-line coverage show missing listings, moves and score changes even when totals stay level. Missing listings, uncertain scored matchups and withdrawn or revised scores trigger a review warning once per affected week. The comparison keeps counts only. Models, the original 67-game cohort, exclusions and adverse evidence remain unchanged.

The build and all 538 tests passed, including synthetic comparisons, table markup and public-file checks. Chromium was unavailable for browser testing. Local comparisons of GitHub files found no changes in weekly timestamps, listings or score evidence across 18 NFL weeks from `b7238e0d90` to `3f75d51669` and 16 college weeks from `c26fe5ddcf` to `058078dde0`. All 34 current weekly files passed validation.

At 3:55 a.m. Eastern, the 17 upcoming college Week 20 and 16 NFL Week 17 starts checked for the next seven days matched the board by ID, ordered teams and kickoff. Two college games and one NFL Week 16 game still lacked a score in both the weekly and corresponding archive files at board revision `90be038a93`. This was a targeted check without a full private refresh or new grading. Next, compare the first changed files against these checkpoints, check the full archive for duplicate originals and require matching current scores before grading.

## Flag football IDs that lose every kickoff time · December 29, 2026

With `--since-board SHA`, the review now flags earlier starts whose IDs remain on one or both schedules without a current kickoff. Data health identifies the source and earlier times. The notebook filters affected saved IDs and the gap check counts each once, preserving frozen alert precedence. No earlier time is reused to establish a result. The original 67 games, exclusions, adverse evidence and models remain unchanged.

The build and all 543 tests passed, including public-file checks. A synthetic private review retained its verified result and all other fields when the warning appeared. Node tests covered the table, saved entries and overlapping warnings. Chromium was unavailable for visual and keyboard checks.

At 4:59 a.m. Eastern, all 18 NFL and 16 college weekly files passed validation. Comparing board `90be038a93` with `4d228b2fe3` found no lost kickoffs or vanished IDs in the review window. All 16 NFL and 17 college upcoming starts matched by ID, ordered teams and kickoff. Two college Week 20 games and one NFL Week 16 game still lacked scores in the weekly and corresponding archive files. This targeted replay did not refresh the entire private build or assign grades.

Next, recheck college Week 20 before the December 29 kickoff at 2 p.m. Eastern. The weekly file reaches 24 hours at 9:36 a.m. Eastern, ahead of all three starts in the next day. Check new result evidence against unique original entries across the full archive before grading.

## Check archived forecasts separately from scores · December 29, 2026

With `--since-board SHA`, Data health and coverage now distinguish probability revisions, freeze changes, changed matchups, losses and additions by archive file week. The gap check flags additions since a checkpoint at or after kickoff separately from ordinary additions. Only counts leave the comparison. The original 67-game panel, exclusions, adverse evidence, models and scoring rules are unchanged.

The build and all 547 tests passed, including synthetic archive comparisons, Node rendering and public-file checks. A synthetic private review retained every field outside the warning counts. Chromium was unavailable for browser checks.

At 5:58 a.m. Eastern, the college Week 20 and NFL Week 16 archives matched byte for byte between board revisions `090bd216e7` and `4d228b2fe3`. Both file paths returned 404 at the original December 13 checkpoint, so that earlier pair could not be compared directly. All 17 upcoming college Week 20 and 16 NFL Week 17 starts checked matched the board by ID, team order and kickoff. Two college starts and one NFL start were overdue with no score in the weekly or corresponding archive file. This was a targeted check without a full private refresh or new grading.

Next, check for a newer college Week 20 file before the first 2 p.m. Eastern kickoff. The current file reaches 24 hours at 9:36 a.m. Eastern. When results arrive, check for duplicate IDs across the full archive and require matching weekly evidence before grading.

## Review matched games at the next file age limit · December 29, 2026

Matchups now links directly to games at the next 24-hour schedule limit and to already stale matches. The Data health filter advances as the clock moves. Command-line coverage reports the first limit, affected matches by source and earliest affected kickoff. This leaves the original 67 games, exclusions, adverse results, models and gap exit rules unchanged.

The build and all 551 tests passed, including public-file checks and synthetic navigation tests. An independent calculation matched the command-line deadlines and browser filter groups in 200 synthetic scenarios. Chromium was unavailable for visual and keyboard verification.

At 6:57 a.m. Eastern, a targeted replay against board `0b8b6cbeba` matched 17 college Week 20 and 16 NFL Week 17 starts by ID, team order and kickoff. The weekly file reaches 24 hours first for each group, at 9:36 a.m. and 10:51 a.m. Eastern respectively. The two overdue college games and one NFL Week 16 game still lacked scores in the weekly and corresponding archive files. No full private refresh or new grading was performed.

Next, check for newer files at those limits and recheck the college board and Week 20 before the first 2 p.m. Eastern kickoff. For new results, verify unique original archive evidence and matching weekly scores before grading.

## Recheck elapsed board starts with no weekly kickoff · December 29, 2026

Data health and command-line coverage now distinguish a missing weekly kickoff from a missing listing. Six hours after the latest elapsed board time the gap check flags the ID unless an existing frozen alert takes precedence. A future board replacement clears the reminder. The board time never supplies a weekly start or a result. The original 67 games, exclusions, adverse evidence and models are unchanged.

The build and all 556 tests passed, including public-file checks and synthetic Node rendering. A synthetic review with an archive score and a pending weekly kickoff matched its baseline after removing only the reminder. A separate check of 2,940 board order and timing combinations matched the expected reminders. Chromium was unavailable for browser verification.

At 7:57 a.m. Eastern, 17 college Week 20 and 16 NFL Week 17 starts matched board revision `76ce07e281` by ID, team order and kickoff. The NFL Week 16 archive gained one score since `0b8b6cbeba` with no forecast changes in that file. The 12 NFL archive files checked for Weeks 6 through 17 had no duplicate IDs. The overdue NFL game still lacked a weekly score. Two overdue college games lacked scores in both Week 20 files. This was a targeted comparison without a full private refresh or new grading.

Next, recheck NFL Week 16 for a matching weekly final and confirm unique original evidence across the full archive before grading. Check for new weekly files at the 9:36 a.m. college and 10:51 a.m. NFL Eastern freshness limits and confirm college schedule coverage before the first 2 p.m. Eastern kickoff.

## Check football archive timestamps at both revisions · December 29, 2026

Refresh now rejects a pregame freeze minute later than its board commit. With `--since-board`, the earlier archive also receives the score and freeze checks, including unchanged and deleted weeks. Coverage and Data health group edits to matching forecasts by the two commit times relative to kickoff. All review alerts, the original 67 games, exclusions, adverse evidence and models remain intact.

The build and all 561 tests passed, including synthetic timestamp, exclusion, rendering and public-file checks. Chromium was unavailable for browser checks.

At 8:58 a.m. Eastern, a targeted replay compared 12 NFL and 16 college archive files between `0b8b6cbeba` and `b7d7c9d515`. Both revisions passed the timestamp checks. All 16 NFL Week 17 and 17 college Week 20 forecast edits were between pregame commits. The 33 upcoming starts checked matched the board by ID, team order and kickoff. One NFL Week 16 archive score still lacked a weekly final. Two college Week 20 games still lacked both scores. No full private refresh or new grading was performed.

Next, recheck the college Week 20 file at its 9:36 a.m. Eastern freshness limit and before the first 2 p.m. kickoff. Check NFL Weeks 16 and 17 at 10:51 a.m. Eastern. Require matching weekly and unique original archive evidence before grading.

## Follow overdue scores through weekly updates · December 29, 2026

With a schedule checkpoint, coverage and Data health now distinguish a missing score when only the newer file reached six hours after kickoff, a score missing in both updates past that mark and a late weekly score arrival. Review all opens the current week's gaps with updates at least six hours after kickoff. The original 67 games, exclusions, adverse results, models and alert counts remain unchanged.

The build and all 565 tests passed, including public-file checks and synthetic filter and focus tests. A separate comparison matched expectations in 392 combinations of timestamps, score availability and week moves. Chromium was unavailable for visual browser checks.

At 9:57 a.m. Eastern, a replay of all 16 indexed college weeks from `058078dde0` to `6d7982b1c2` found one newer weekly file. Week 20 was generated about 21 seconds after the earlier file reached 24 hours. Two previously unscored starts still lacked scores after the update passed six hours from kickoff. The corresponding archive also lacked both scores. All 17 college Week 20 and 16 NFL Week 17 upcoming starts checked matched board `2e73751ba5` by ID, team order and kickoff. One NFL Week 16 archive score still lacked weekly confirmation. This was a targeted replay without a full private refresh or new grading.

Next, check NFL Weeks 16 and 17 at the 10:51 a.m. Eastern file limit and check college coverage again before the first 2 p.m. Eastern kickoff. For any arriving final, confirm identity and agreement with a unique original archive entry before grading.

## Reconcile added weekly scores with the archive · December 29, 2026

Schedule comparisons now report verified additions, scores needing archive confirmation and conflicting scores by current week. Data health links to all current gaps for that week and evidence type. With a schedule checkpoint, an unconfirmed addition at least 24 hours past kickoff still triggers exit 3 under `--fail-on-gaps`. The check counts each unresolved result once. The comparison retains only aggregate counts and leaves models, exclusions and grading unchanged.

The build and all 568 automated tests passed, including public-file checks, synthetic checkpoint comparisons, alert boundaries and keyboard focus tests. Chromium was unavailable for visual checks.

At 10:57 a.m. Eastern, a private replay checked 18 indexed NFL weeks, 16 indexed college weeks, 12 NFL and 16 college archive files, forecast history, original exclusions and both frozen panels (30 NFL and 37 college games). The review rendered in memory. NFL revision `92bda82d38` updated Weeks 16–18 since `3f75d51669`. The previously missing Week 16 score matched its unique original archive entry on board `d299de4021`. All 16 Week 16 scores agreed. Later NFL revision `42fb7399b9` left the selected data files unchanged. All 16 upcoming NFL Week 17 and 17 college Week 20 starts checked matched by ID, team order and kickoff. Two overdue college games still lacked both scores at college revision `6d7982b1c2`.

Next, recheck the college schedule and board before the first 2 p.m. Eastern kickoff and compare the next Week 20 update with `6d7982b1c2`. Verify any new weekly score against a unique original archive result. Run browser checks when Chromium is available.

## Find the games behind each refresh deadline · December 29, 2026

Matchups now opens all starts in the next 24 hours that would use a file over 24 hours old at kickoff. In Data health, Kickoff priority can narrow this list to the board or a specific weekly file. The filters and deadlines use the same games. The shortcut counts each game once, including hidden starts. Models, the original 67 games, exclusions and adverse results are unchanged.

The build and all 570 tests passed, including public-file checks and keyboard focus tests. A separate check compared the filters and shortcut with 2,400 synthetic combinations of source age, status, kickoff and clock movement. Chromium was unavailable for visual checks.

At 11:52 a.m. Eastern, a private replay of NFL `42fb7399b9`, college `6d7982b1c2` and board `153c425ccf` checked forecast history, exclusions and both frozen panels. All 16 NFL and 17 college upcoming starts matched. The rendered JavaScript and coverage report agreed that one college start needed both files refreshed before its December 30 kickoff at 11:30 a.m. Eastern. The other three college starts in the next day had recent enough files. Two overdue college games still lacked both scores.

Next, recheck college Week 20 and the board before the December 29 games begin at 2 p.m. Eastern. For the December 30 morning start, verify that both replacement files were generated at or after 11:30 a.m. Eastern on December 29. Check the two missing results against original archive evidence and run visual checks when Chromium is available.

## Check forecast additions and losses around kickoff · December 29, 2026

With `--since-board`, a forecast absent in a pregame snapshot and present at or after kickoff now triggers a file review warning. Coverage and Data health separate additions and losses by commit timing. No publication time is inferred. The build and all 573 automated tests passed, including public-file checks. Another 420 synthetic timing cases passed. Chromium was unavailable for visual checks.

At 12:54 p.m. Eastern, the private review compared boards `153c425ccf` and `b6d9150f00` with NFL `665c056be8` and college `6d7982b1c2`. The only changed archive file was college Week 20. All 17 forecast edits were between pregame commits. There were no additions, losses or score changes. Both league reviews were identical after removing the new timing details. Forecast history, exclusions and the original 30 NFL and 37 college games passed validation.

All 33 upcoming starts matched. The newer board covers the December 30 morning kickoff under the 24-hour rule. Week 20 still needs an update generated at or after December 29 at 11:30 a.m. Eastern. Two college games still lacked both scores. Next, recheck the weekly file and archive for those results, and verify schedule coverage as the December 29 games begin at 2 p.m. Eastern.

## Follow unresolved games from recent kickoffs · December 29, 2026

Data health now links an unresolved game in the past 24 hours to its exact result gap or six-hour check. The score check follows the device clock. The return control reopens the original kickoff and restores focus to that game. The build, 575 tests and public-file checks passed. Another 270 synthetic cases checked clock boundaries, score states and rejection of noncanonical timestamps. Chromium was unavailable for visual checks.

At 1:57 p.m. Eastern, board `4eca85f750` matched all 33 upcoming football starts. At 2 p.m., a private replay of board `6686c100bc`, NFL `435537ebf2` and college `538c492d21` matched all 32 remaining starts. The rendered recent college list now had one early check and one overdue gap. A second overdue game left the 24-hour window and remained in the season gaps. Both overdue games still lacked weekly and archive scores. The comparison found 16 NFL freeze changes between pregame commits and no score changes. Forecast history, exclusions and the original 30 NFL and 37 college games passed validation. No model or grading change.

Next, check Week 20 for both missing results and an update generated at or after December 29 at 11:30 a.m. Eastern for the December 30 morning kickoff. Recheck the 2 p.m. listing at 8 p.m. Eastern if still unscored. Confirm the current schedule and unique original archive evidence before treating a score as verified.

## Track weekly file age after the six-hour score check · December 29, 2026

Data health now separates due reminders by whether the weekly file was over 24 hours old at the check, passed the limit later or is still recent. It shows the exact limit, keeps the selection on return from Performance and preserves keyboard focus as files age. No changes to forecasts, the original 67 games, exclusions or grading. The build, 577 tests and public-file checks passed. Another 168 synthetic clock comparisons passed across both Eastern clock changes and New Year. Chromium remained unavailable for visual testing.

At 3:57 p.m. Eastern, a targeted comparison of college Week 20 at `f735514fc8` and the Week 20 archive at board `698426e819` found two overdue games and one game in its first six hours without scores in either file. Each had one original entry within that archive file matching the ID, kickoff and ordered teams. No final was inferred. The weekly file was generated at 9:36 a.m. Eastern. Of four starts listed for the next 24 hours, the December 30 starts at 11:30 a.m. and 3 p.m. would exceed the file age limit if unchanged.

Next, recheck Week 20 and board coverage before the December 29 5:30 p.m. Eastern kickoff. Look for a weekly update generated at or after 3 p.m. Eastern on December 29 to cover both afternoon and morning listings on December 30. Recheck the 2 p.m. game at 8 p.m. if still unscored. Require full archive identity and weekly verification before accepting a result.

## Review forecast freezes across schedule changes · December 29, 2026

With `--since-board`, coverage and Data health now separate changed event IDs or teams from earlier and later kickoffs. For the same event and ordered teams, the review counts freezes at or after the other snapshot’s kickoff. These counts explain existing warnings. Grading, exclusions, adverse results and the original 67 games are unchanged. The build, 580 tests, public-file checks and 1,156 additional synthetic comparisons passed. Chromium was unavailable for visual checks.

At 4:50 p.m. Eastern, targeted checks of NFL Weeks 17 and 18 at `75bf278519` and college Week 20 at `64c88198de` matched 16 NFL and 16 college starts to board `2faa29f9cb` by ID, ordered codes and kickoff in the next seven days. Compared with `698426e819`, the college Week 20 archive had 16 forecast edits between pregame commits, no changed matchups and no score changes. Two overdue games and the 2 p.m. start lacked scores in both Week 20 files. No result was inferred.

The weekly file was identical to the one at `f735514fc8`. The board covers all four college starts in the next day under the 24-hour rule. The weekly file still needs an update generated at or after 3 p.m. Eastern on December 29 to cover both December 30 starts in that window. Next, check the 5:30 p.m. kickoff transition and recheck the 2 p.m. game at 8 p.m. if still unscored. Require current weekly and unique original archive evidence before confirming a final.

## Preview the next games entering the refresh plan · December 29, 2026

Coverage and Data health now show when the next group of kickoffs will enter the 24-hour refresh plan, which files they need and how many games are affected. The Kickoff priority filter advances at the exact entry time. Current deadlines, grades, exclusions, adverse results and the original 67 games remain unchanged.

The build, 582 tests and public-file checks passed. The command-line and JavaScript previews agreed in 360 synthetic cases and two private Week 20 checks. Chromium was unavailable for visual testing.

At 5:53 p.m. Eastern, board `e3d7e2ce4e` matched 16 NFL starts in Weeks 17 and 18 at `75bf278519` and 15 college starts in Week 20 at `64c88198de`. A replay at the 5:30 p.m. kickoff reduced the college count from 16 to 15. Two overdue games and two in their first six hours still lacked scores in both Week 20 files. Compared with board `2faa29f9cb`, the Week 20 archive showed 16 forecast edits between pregame commits and no score changes.

Next, recheck coverage at 7:30 p.m. Eastern on December 29. Two December 30 games already need a newer weekly file. The 7:30 p.m. December 30 game will enter the plan needing both files if unchanged. Copies generated at or after entry would meet the age limit for that start. Recheck the 2 p.m. game at 8 p.m. and the 5:30 p.m. game at 11:30 p.m. if still unscored. Require matching weekly and unique original archive evidence before confirming a result.

## Plan weekly score checks for the next 24 hours · December 29, 2026

Coverage and Data health now group six-hour score checks by deadline and weekly file. The plan distinguishes upcoming kickoffs from starts already reached and flags files that would be over 24 hours old at check time. It leaves forecasts, the original 67 games, exclusions, grades and adverse results unchanged.

The build, 584 tests and public-file checks passed. Both views agreed with independent calculations for 300 synthetic cases and two Week 20 snapshots. Chromium was unavailable for browser testing.

At 6:56 p.m. Eastern, board `d07eca553c` matched 16 NFL starts in Weeks 17 and 18 at `b7863b73e8` and 15 college starts in Week 20 at `64c88198de`. Two overdue games and two within six hours of kickoff still lacked scores in both Week 20 sources. Four checks fell in the next 24 hours. Only the December 30 check at 5:30 p.m. would use a weekly file over 24 hours old if unchanged. Replaying 8 p.m. on December 29 moved one check to recheck and left three ahead.

Next, recheck the two December 30 starts needing a weekly refresh. At 7:30 p.m. Eastern on December 29, the next start enters the refresh plan needing both files if unchanged. Check for scores at 8 p.m. and 11:30 p.m. Eastern. Require matching weekly and unique original archive evidence before confirming any result.

## Check file times when football games move between weeks · December 29, 2026

The local comparison, football coverage check and Data health now flag a retained game ID that moves into an older weekly file, even when each file advanced independently. At equal file times, a changed matchup or score also triggers review. The warning identifies both weeks and counts affected games. The refresh gap check returns exit code 3. Verification, grades, models, the original 67 games, exclusions and adverse results are unchanged.

The build, 589 tests and public-file checks passed. An independent comparison covered 864 synthetic combinations of file times, week changes, matchups and scores. Chromium was unavailable for browser testing.

At 7:55 p.m. Eastern, board `8da12494b5` matched 16 NFL starts in Weeks 17 and 18 at `b7863b73e8` and 15 college starts in Week 20 at `64c88198de` by ID, ordered teams and kickoff. The Week 20 archive was identical to the copy at `d07eca553c`. Three December 30 college starts in the next 24 hours need a newer weekly file if unchanged. The 7:30 p.m. start also needs a newer board.

At 8 p.m. Eastern the source revisions were unchanged. The 2 p.m. start reached six hours, bringing Week 20 to three overdue games without scores in either source. The 5:30 p.m. start also lacked a score. Next, check for newer weekly and board files, review the 9 p.m. kickoff transition and recheck the 5:30 p.m. game at 11:30 p.m. Require matching weekly and unique original archive evidence before confirming any final.

## Check added archive scores against weekly evidence · December 29, 2026

With a previous board, coverage and Data health now explain every added archive score by file week. The review separates agreement, conflicts, missing weekly finals and identity problems after normal evaluation. Missing listings, mismatches and ambiguous IDs flag each file once. Existing alerts handle overdue matches and conflicting scores. No models, grades, exclusions, adverse results or original cohort records changed.

The build, 594 tests and public-file checks passed. Both coverage and saved reviews were tested with synthetic data. Chromium was unavailable for visual testing.

At 8:58 p.m. Eastern, board `2845d7770c` matched 16 NFL starts in Weeks 17 and 18 at `b7863b73e8` and 15 college starts in Week 20 at `38bcac0695` by ID, ordered teams and kickoff. Week 20 had no weekly listing or score changes since `64c88198de`. Compared with `8da12494b5`, the Week 20 archive added one score and had 15 forecast edits between pregame commits. The added score still lacked a weekly final. This targeted comparison cannot verify a result across the full archive.

At 9 p.m. Eastern the same revisions matched 14 upcoming college starts and 16 NFL starts. Three Week 20 games were overdue without weekly finals and two were within six hours of kickoff. The newer board covers all three December 30 starts in the next day under the 24-hour rule. All three still need a newer weekly file. Next, check for weekly finals and unique original archive agreement, and recheck the 5:30 p.m. game at 11:30 p.m. Eastern.

## Keep archive scores visible without a weekly start · December 29, 2026

Coverage and Data health now check the current season for scores on unique original archive records with a missing weekly listing or unconfirmed weekly kickoff. This works without a previous board and beyond 24 hours. At six hours the gap check flags IDs without an existing game alert. No archive score fills a missing result. Models, grades, the original 67 games, exclusions and adverse evidence remain unchanged.

The build, 598 tests, public-file checks and 300 independent synthetic comparisons passed. Chromium was unavailable for browser testing.

At 9:58 p.m. Eastern, all 18 indexed NFL files at `b7863b73e8` and 16 college files at `38bcac0695` matched board `a8a5bc1ecb` on the next seven days of starts by ID, ordered teams and kickoff. The window contained 16 NFL and 14 college starts. All 44 college Week 20 archive records had timed weekly listings. The archive comparison with `74a7c49075` found 14 forecast edits between pregame commits and no Week 20 score changes. This archive check covered Week 20 only.

Three weekly finals were overdue, all in college Week 20. One had a score in that archive file and two did not. Next, check for a newer Week 20 file covering the three December 30 starts in the next day, recheck the 5:30 p.m. game at 11:30 p.m. Eastern and require unique original archive agreement for each weekly final.

## Flag archive score conflicts before weekly results are due · December 30, 2026

Football matchup cards and Data health now warn when an elapsed, scored original archive record shares an ID with a different weekly kickoff or different ordered team codes. The warning works without a prior board. A weekly final or six hours from the weekly start returns the case to the regular result checks. Coverage reports aggregate counts only. Models, grades, exclusions, adverse evidence and the original 67 games are unchanged.

The build, 601 tests, public-file checks and 2,016 additional synthetic cases passed. The full suite caught a JavaScript name collision during development and passed after the helper was renamed. Chromium's executable was missing, so layout checks remain open.

At 3 a.m. Eastern, board `6c7acc4490` agreed with all 16 NFL and 14 college starts in the next seven days by ID, ordered teams and kickoff. Checked 18 indexed NFL files at `00cb9a2b6e` and 16 college files at `e6f7abe04b`. All three December 30 college starts need a newer Week 20 file to stay within 24 hours at kickoff. The board meets that threshold for all three.

Five college weekly finals were overdue. Two had scores in the Week 20 archive file and three lacked scores there. Compared with `a8a5bc1ecb`, that file gained one score and had 14 freeze time changes between pregame commits. One older listing had a ten-minute kickoff discrepancy. This archive check covered Week 20 only and cannot confirm results across files.

Next, check the weekly refresh before 11:30 a.m. Eastern, reconcile the five missing finals against unique original archive records across all weeks and keep the differing kickoff separate.

## Explain changes to recorded forecast times · December 30, 2026

Coverage and Data health now show whether a forecast time moved earlier or later for the same matchup. Later times are split at the previous board commit minute. Separate counts identify edits that also changed probabilities. All existing warnings, models, grades, the 67-game cohort, exclusions and adverse evidence remain unchanged.

The build, 604 tests, public-file checks and 1,632 additional synthetic comparisons passed. Chromium could not launch because its executable was missing.

At 3:52 a.m. Eastern, an independent comparison of college Week 20 at boards `a8a5bc1ecb` and `6c7acc4490` confirmed all 14 changed freeze times moved later, beyond the earlier commit minute. Both snapshots preceded those kickoffs and the three recorded probabilities were unchanged for each edit. This does not establish first publication.

Week 20 at `e6f7abe04b` matched all 14 upcoming college board starts in the seven-day window. The three December 30 kickoffs still need a fresher weekly file. Five weekly finals were overdue. Two had a score in the Week 20 archive and three did not. This targeted check cannot verify a result across all archive files.

Next, check for a newer weekly file before the 11:30 a.m. Eastern kickoff and reconcile missing finals against unique original entries across weeks. Keep the earlier kickoff discrepancy separate.

## Combine schedule refresh and overdue score checks · December 30, 2026

Coverage and Data health now give a combined generation time when a weekly file needs a refresh for an upcoming start and also has overdue scores. The schedule minimum stays visible. The new target includes every six-hour check already due in that week at build time. This changes no results, models, grades, exclusions, adverse evidence or original cohort records.

The build, 606 tests and public-file checks passed. Python and JavaScript agreed on 2,304 additional synthetic targets. Chromium could not launch because the browser executable was missing.

At 4:49 a.m. Eastern, board `c64364f372` matched 16 NFL starts in Weeks 17 and 18 at `00cb9a2b6e` and 14 college starts in Week 20 at `e6f7abe04b` by ID, kickoff and ordered teams over seven days. No comparable score or forecast changes appeared in the Week 20 archive since board `6c7acc4490`. Five weekly finals remained overdue. Two had scores in that archive file and three did not. This targeted check cannot establish archive uniqueness across weeks.

For the three December 30 college starts, the schedule minimum alone was December 29 at 7:30 p.m. Eastern. The combined target is December 30 at 3 a.m. Eastern. Next, check for a Week 20 file generated at or after that time before the 11:30 a.m. kickoff. Require unique original archive agreement for each final and keep the earlier kickoff discrepancy separate.

## Retain scored archive matchup conflicts beyond 24 hours · December 30, 2026

Data health now distinguishes scores attached to different kickoffs or team listings from score disagreements on the same matchup. Coverage shows counts by weekly week. Older unverified finals with these conflicts keep an alert without a previous board. Existing frozen and unmatched alerts take priority. No scores were substituted. The original 67 games, exclusions, adverse evidence, models and grading rules are unchanged.

The build, 608 tests and public-file checks passed. The synthetic two-league check returned exit 3 for the older mismatch alone. Chromium could not launch because its executable was missing.

At 5:58 a.m. Eastern, board `8f03c1fe7d` matched 16 NFL starts in Weeks 17 and 18 at `00cb9a2b6e` and 14 college starts in Week 20 at `e6f7abe04b` over seven days by ID, ordered teams and kickoff. An isolated Week 20 comparison flagged one older scored entry with a ten-minute kickoff difference. The file showed no comparable forecast or score changes since board `c64364f372`. Five weekly finals remained overdue, two with scores in that archive file and three without. Week 20 alone cannot establish uniqueness across the archive.

Next, check for a Week 20 update generated at or after 3 a.m. Eastern before the 11:30 a.m. kickoff. All three December 30 college starts still need a weekly refresh. Reconcile each missing final against unique original archive evidence and leave the disputed kickoff excluded.

## Open exact weekly gaps from added archive scores · December 30, 2026

Data health now links overdue and disputed additions to the affected weekly games, including games that moved weeks. Coverage reconciles counts by archive and schedule week. Older reviews retain the general evidence filters. The original 67 games, exclusions, adverse evidence, models and grades are unchanged.

The build, 610 tests and public-file checks passed. Synthetic tests covered exact ID filtering, keyboard focus return and invalid links. The local Chromium launcher could not find its browser executable.

At 8:53 a.m. Eastern, board `392bb84a25` matched 16 NFL starts in Weeks 17 and 18 at `00cb9a2b6e` and 14 college starts in Week 20 at `e6f7abe04b` over seven days by ID, team order and kickoff. The targeted Week 20 replay isolated three scores added since `8f03c1fe7d` among five overdue games with archive scores. All five still lacked weekly finals. No duplicate Week 20 IDs appeared in the college archive files checked for Weeks 1–15 and 20. This was a schedule and evidence check only.

Next, recheck Week 20 before the 11:30 a.m. Eastern kickoff. The weekly file still predates the freshness window for all three December 30 starts. Reconcile the five missing finals when the weekly source updates. Keep the separate ten-minute kickoff conflict excluded.

## Reconcile weekly additions with six-hour rechecks · December 30, 2026

Data health and coverage now group added weekly scores by the earlier file’s generation time and current verification status. Counts must agree with both the added totals and the six-hour recheck subset. Same-time and older updates stay separate, including across week moves. The original 67 games, exclusions, adverse evidence, models and grading rules are unchanged.

The build, 612 tests and public-file checks passed. Node exercised the review table. Chromium could not launch because the executable was missing.

At 9:55 a.m. Eastern, college Week 20 at `1a3ee018ff` had five new finals since `e6f7abe04b`. All five matched the Week 20 archive at `c333f32b24` by event ID, team order, kickoff and score. Three earlier listings came from a pregame file and two from a file generated at least six hours after kickoff. No Week 20 weekly scores remained overdue. The separate ten-minute kickoff conflict remained excluded. This targeted comparison did not recalculate forecast grades.

The same board matched 14 college and 16 NFL starts in the seven-day window against Week 20 and NFL Weeks 17–18 at `00cb9a2b6e`. Both sources met the 24-hour freshness limit at all three December 30 college kickoffs. Next, check the first 11:30 a.m. Eastern start at 5:30 p.m. Eastern if still missing, reconcile any new finals and retain the disputed kickoff exclusion until the sources agree.

## Flag changes between reconstructed and original archive records · December 30, 2026

Data health and coverage now show both directions of origin changes by archive file week, separating matching schedules from changed or incomplete ones. With an earlier board, the check can trigger exit 3 even when neither snapshot has a usable score or forecast. No extra file fetches are needed. The original 67 games, exclusions, adverse evidence, models and grading rules remain intact.

The build, 616 tests and public-file checks passed. Synthetic fixtures verified the alert independently of score and forecast changes. Node checked the table. The Chromium launcher could not find its browser executable.

At 10:57 a.m. Eastern, the two changed football archive files between boards `c333f32b24` and `7856e295ef` showed no origin or score changes. The Week 17 NFL and Week 20 college forecast edits were between pregame commits. The seven-day check matched 16 NFL starts in Weeks 17–18 at `ad396ad62f` and 14 college starts at `1a3ee018ff`. Both sources met the 24-hour freshness limit for the three December 30 college starts. Week 20 had no overdue weekly finals. One older ten-minute kickoff difference remains excluded.

Next, check the first December 30 college start against both sources at the 5:30 p.m. Eastern six-hour mark if still missing. Compare the next board with the pregame checkpoint to identify any forecast edits spanning kickoff.

## Separate forecast edits by commit timing · December 30, 2026

Data health and coverage now distinguish probability edits, freeze time edits and changes to both for comparisons reaching scheduled kickoff. Counts reconcile by edit type and commit interval before rendering. Earlier reports retain the totals they support. The original 67 games, exclusions, adverse evidence, models and grades are unchanged.

The build, 618 tests and public-file checks passed. Synthetic testing covered both leagues, exact kickoff boundaries and inconsistent counts. Node checked the table. The local Chromium launcher could not find its browser executable.

At 11:58 a.m. Eastern, board `d5a399d0cd` matched 16 NFL starts in Weeks 17–18 at `ad396ad62f` and 13 college starts in Week 20 at `1a3ee018ff` over seven days. Both remaining December 30 college starts met the 24-hour freshness limit. There were no overdue Week 20 finals. The separate ten-minute kickoff discrepancy remains excluded.

The comparison from `7856e295ef` to `d5a399d0cd` spanned the 11:30 a.m. college kickoff and showed a change to both the freeze minute and probabilities for that matchup. The same archived values as the 11:34 a.m. commit were already present at 11:12 a.m. in `29ea3ce3e3`. These snapshots do not establish publication time.

Next, check for a weekly final and a matching original archive score at 5:30 p.m. Eastern if still missing. Use a pregame checkpoint for the 3 p.m. start and compare the nearest commits across kickoff.

## Show score checks before each weekly refresh deadline · December 30, 2026

Coverage and Data health now show six-hour score checks due after the build and before the first affected kickoff in each weekly file. The page tracks reminders reached since the build and shows the next check even with all starts filtered out. A check at kickoff stays separate. No change to models, the original 67 games, exclusions, adverse evidence or grades.

The build and 620 tests passed, including public-file checks, synthetic tests for both leagues and Node checks for clock changes. Chromium could not launch because the browser executable was missing.

At 12:56 p.m. Eastern, board `b8bbee765c` matched all 16 NFL starts from Weeks 17–18 at `24eea2d30a` and 13 college starts from Week 20 at `1a3ee018ff` in the next seven days by ID, team order and kickoff. Both remaining December 30 college starts met the freshness limit. Week 20 had no overdue weekly scores and no comparable forecast or score changes since `d5a399d0cd`. The 11:30 a.m. game lacked a weekly final and an exact original score in that archive file. The older kickoff discrepancy remains excluded.

Next, compare the closest board commits around the 3 p.m. Eastern kickoff. Recheck missing results at 5:30 p.m. and 9 p.m. December 30 and 1:30 a.m. December 31 Eastern. Before the December 31 noon start, verify that both board and Week 20 files were generated at or after noon December 30 Eastern. Keep the schedule deadline even if a final remains missing.

## Surface newly flagged forecast minutes · December 30, 2026

Board comparisons now report new exclusions by league and show how many match live rows from the previous board. The gap check can return exit 3 on these additions alone. The original 67 games, exclusions, adverse evidence, models and grading rules remain unchanged.

The build, 624 tests and public-file checks passed. Synthetic tests covered both leagues, the commit boundary, duplicate flags, backfills, multiple games and the Data health warning in Node. The local Chromium executable was missing.

At 1:50 p.m. Eastern, board `71a49ec8b7` matched 16 NFL starts in Weeks 17–18 at `24eea2d30a` and 13 college starts in Week 20 at `1a3ee018ff` over seven days. Exclusion pairs matched both `b8bbee765c` and the original December 13 checkpoint. The Week 20 archive showed no comparable score or forecast changes since that previous board. The 11:30 a.m. start still lacked a weekly final and matching original score in that file. No weekly finals were overdue in the checked weeks.

Next, use the closest board commits around the December 30 3 p.m. Eastern kickoff to check for forecast edits. Recheck the first missing result at 5:30 p.m. Eastern. The December 31 noon game still needs a newer board and weekly file. Keep the earlier kickoff discrepancy excluded.

## Open a pending weekly check from an added archive score · December 30, 2026

Data health now links an added original archive score to the exact weekly reminder during the first six hours after kickoff. The link follows the reminder as the clock advances. Coverage reconciles the archive week, schedule week and six-hour check time. A new review is required to change result status. The original 67 games, exclusions, adverse evidence, models and grades remain unchanged.

The build, 626 tests and public-file checks passed. Synthetic tests included leading-zero IDs, week moves, inconsistent links, the exact six-hour boundary and keyboard focus in Node. The Chromium launcher could not find its browser executable.

At 2:46 p.m. Eastern, board `ba839ad6ca` matched 16 NFL starts in Weeks 17–18 at `24eea2d30a` and 13 college starts in Week 20 at `1a3ee018ff` in the seven-day window. The 3 p.m. start had one matching pregame forecast in the Week 20 file. All 13 comparable forecast edits since `71a49ec8b7` were between pregame commits. The 11:30 a.m. game still lacked a weekly final and a matching original score in that file. No weekly finals were overdue in the checked weeks.

Next, compare the closest commits across the 3 p.m. kickoff. Recheck the missing result at 5:30 p.m. Eastern and retain the earlier kickoff exclusion. The board now meets the 24-hour limit for the December 31 noon and 2 p.m. starts. Week 20 needs a file generated at or after 2 p.m. Eastern December 30 to cover both, obtained before noon December 31.

## Compare forecast availability across kickoff · December 30, 2026

Private football reviews with `--since-board` now count matching original records in both changed and unchanged archive files. Data health and the coverage report separate unchanged forecasts, edits, one-sided availability and missing forecasts on both sides. The build and 630 tests passed, including synthetic boundary, mixed-week, accessibility markup and public-file checks. The Chromium launcher lacked its browser executable. Models, the 67-game cohort, exclusions, adverse evidence and grades remain unchanged.

The Week 20 comparison from `ba839ad6ca` to `aec04f1cdf` showed one freeze-only change spanning the 3 p.m. Eastern start. The changed minute was already present at 2:59:44 p.m. The closest first-parent snapshots, `5977f89f80` and `85a51ea7f4` at 3:02:22 p.m., showed one unchanged forecast and no edits across kickoff. This cannot establish publication time.

At 3:58 p.m. Eastern, board `aec04f1cdf` matched 16 NFL starts in Weeks 17–18 at `0f78d13375` and 12 college starts in Week 20 at `43916c84c4` over seven days. The 11:30 a.m. and 3 p.m. college games still lacked weekly finals and matching original scores in the Week 20 archive. Neither was overdue. Both sources met the freshness limit for the 7:30 p.m. start.

Next, recheck those missing results at 5:30 and 9 p.m. Eastern respectively. For December 31, refresh Week 20 before noon and the board before 3:45 p.m. Files generated at or after 3:45 p.m. Eastern December 30 cover the noon, 2 p.m. and 3:45 p.m. starts under the 24-hour rule. Retain the earlier kickoff discrepancy exclusion.

## Plan updates across the seven-day schedule · December 30, 2026

Data health and football coverage now group affected starts by the file and time window that can cover them. The later windows show the overlap with the daily plan. When a shared window is short, the split option keeps the first kickoff and its ties together and gives a separate deadline for the rest.

The build, 632 tests and public-file checks passed. Both implementations agreed with an independent calculation on 240 synthetic schedules. The Chromium launcher still lacked its browser executable. The 67-game cohort, exclusions, adverse evidence, models and grades remain unchanged.

At 4:58 p.m. Eastern, board `aec04f1cdf` matched all 16 upcoming NFL starts in Weeks 17–18 at `0f78d13375` and all 12 upcoming college starts in Week 20 at `43916c84c4` in the seven-day window. The 11:30 a.m. and 3 p.m. college starts still lacked weekly finals and matching original Week 20 scores. Neither was overdue. For 13 NFL starts, each file would have only five minutes on January 2 to cover the group in one update. Check the first game separately before 4:30 p.m. Eastern and obtain both files generated at or after 4:25 p.m. before 8 p.m. for the other 12.

Next, recheck the missing results at 5:30 and 9 p.m. Eastern December 30. Obtain Week 20 before noon December 31. A file generated at or after 7:30 p.m. December 30 can cover all four December 31 starts. Refresh the college board before 3:45 p.m. December 31. Keep the earlier kickoff discrepancy excluded.

## Identify overdue games still using earlier evidence · December 30, 2026

Coverage and Data health now show whether the weekly file and board commit reached each overdue game’s six-hour check. With `--since-board`, an additional filter identifies matching unscored originals in identical archive files on either side of the check. The original 67 games, exclusions, adverse evidence, models, grades and gap alerts remain unchanged.

The build and 636 tests passed, including synthetic clock boundaries, archive comparisons, combined filters, cohort and public-file checks. The Chromium launcher still lacked its executable.

At 5:51 p.m. Eastern, the 11:30 a.m. college game was overdue. The Week 20 weekly file at `43916c84c4` was generated before kickoff. Board `3d5aeb41a3` was committed at 5:44 p.m., after the 5:30 p.m. check, but its Week 20 archive was byte-for-byte identical to `aec04f1cdf`. Neither the weekly file nor the matching original record supplied a final. The 3 p.m. game also lacked both scores and reaches six hours at 9 p.m. The board matched all 16 upcoming NFL starts in Weeks 17–18 at `0f78d13375` and 12 college starts in Week 20 over seven days.

Next, recheck both sources as new files arrive. Use the nearest revisions around the 7:30 p.m. college kickoff to compare its recorded pregame forecast. For December 31, obtain Week 20 before noon and refresh the college board before 3:45 p.m. Eastern. Keep the earlier kickoff discrepancy excluded.

## Check original forecasts before weekly scores arrive · December 30, 2026

The private recent kickoff review checks the archive freeze against unflagged live entries for matching original NFL and college games awaiting a weekly final. The page shows each game's status and the command line groups counts by kickoff and week. No forecast values enter the new field. This leaves the 67-game cohort, existing exclusions, adverse results, model outputs and grading rules unchanged.

At 8:01 p.m. Eastern, the seven-day board at `ad2bec658e` matched the checked weekly listings on ID, kickoff and ordered teams for 16 NFL starts (Weeks 17–18 at `6fc9fc5cb5`) and 11 college starts (Week 20 at `43916c84c4`). A limited Week 20 archive replay with the college log and exclusions found no usable score in either source for the three December 30 starts. The first two had earlier live matches and the 7:30 p.m. start had a same-minute match. This checks timing and identity only. The 7:26 p.m. and 7:37 p.m. revisions (`37c498ee4b` and `160f7e5205`) showed the same recorded forecast across that kickoff. The revision seen over the wider interval was already present before kickoff.

The build and 640 tests passed, including synthetic Python and Node checks for both window boundaries, changed schedules, flagged entries, malformed evidence and later score agreement. The Chromium launcher could not find its executable, so browser acceptance remains open.

Next, recheck the overdue 11:30 a.m. start with each source update. The other six-hour checks fall at 9 p.m. and 1:30 a.m. Eastern. For December 31, the college board covers all four starts within 24 hours. Week 20 still needs a file generated at or after 7:30 p.m. December 30 and before noon December 31 to cover all four. The NFL board and Week 17 file each need an update from 8:15 p.m. December 30 until before the December 31 kickoff at 8:15 p.m. Eastern.

## Identify recent commits that still contain older football files · December 30, 2026

The private daily plan now flags board and weekly files generated before the required time even when the selected repository commit has reached it. The overdue review groups and filters games where the schedule commit reached six hours but the weekly file did not. Older reviews still work without these clocks. File ages, score agreement, forecast exclusions, adverse results and the original 67-game cohort remain unchanged.

At 8:56 p.m. Eastern, board `33715ace95` matched all 16 upcoming NFL listings in Weeks 17–18 at `6fc9fc5cb5` and 11 college listings in Week 20 at `6f9793605f` over seven days by ID, kickoff and ordered teams. Both boards met the 24-hour requirement for December 31. The college schedule commit at 8:09 p.m. retained the identical Week 20 file from `43916c84c4`, generated at 9:49 a.m. It missed both the 5:30 p.m. score check and the 7:30 p.m. schedule minimum. A limited Week 20 replay still found no final in either source for the three December 30 starts. Compared with `ad2bec658e`, the archive comparison found 11 pregame freeze time changes and no score or probability changes.

The build and 643 tests passed. Chromium browser acceptance remains open because the installed launcher lacks its executable. No current source files or private reviews were added to the repository.

Next, recheck the overdue 11:30 a.m. game and the 3 p.m. and 7:30 p.m. starts as their checks arrive at 9 p.m. and 1:30 a.m. Eastern. A Week 20 file generated from 1:30 a.m. and obtained before noon December 31 could cover all three checks and all four upcoming college starts. Verify each result separately. The NFL Week 17 file still needs generation at or after 8:15 p.m. December 30 and before the December 31 kickoff at 8:15 p.m. Eastern.

## Trace newly flagged minutes to earlier archived forecasts · December 30, 2026

With `--since-board`, private coverage and Data health now show how many newly excluded minutes matched previous original pregame freezes, how many appeared in both the archive and live log, and how many forecasts also matched the live board ID, ordered teams and kickoff at that minute. Repeated event IDs are counted separately after checking all previous archive weeks. Only aggregate counts enter the new summary. No models, grades, exclusions, adverse results or original 67-game cohort records changed.

The build and 645 tests passed, including 15 focused synthetic tests for previous revisions, new exclusions and archive clocks. Browser acceptance remains open because the Chromium launcher lacks its executable.

At 9:52 p.m. Eastern, board `ee8019f2d3` matched 16 upcoming NFL starts in Weeks 17–18 at `6fc9fc5cb5` and 11 college starts in Week 20 at `6f9793605f` over seven days. Both boards met the 24-hour rule for December 31, but both weekly sources still needed updates. No exclusion minutes were added or removed compared with `ad2bec658e`. The Week 20 archive was byte-identical to `33715ace95` across the 9 p.m. check. The limited Week 20 replay still lacked both scores for all three December 30 games. Two were overdue.

Next, recheck weekly and archive evidence for both overdue starts and the third game at its 1:30 a.m. Eastern check on December 31. A Week 20 file generated from that point and obtained before noon could cover all three checks and four upcoming starts. Week 17 still needs a file generated from 8:15 p.m. December 30 and obtained before 8:15 p.m. December 31. Keep the earlier kickoff discrepancy excluded.

## Review newly reported football scores directly · December 30, 2026

Private reviews built with `--since-nfl` or `--since-cfb` now open only newly scored games that lack archive confirmation or have conflicting scores. Reviewers can narrow by earlier weekly file timing, include older gaps, reveal an exact event and return to the originating control. Coverage validates the private links and keeps command output aggregate. The build and 646 tests passed, including 11 focused synthetic checks. Browser acceptance remains open because the Chromium launcher lacks its executable. Models, exclusions, adverse results and the original 67-game prospective cohort are unchanged.

At 10:57 p.m. Eastern, board `ee8019f2d3` matched all 16 upcoming NFL listings across Weeks 17–18 at `6fc9fc5cb5` and 11 college Week 20 listings at `6f9793605f` over seven days by ID, ordered teams and kickoff. Both boards met the 24-hour requirement for December 31. Both weekly files still needed refreshes. A limited Week 20 replay found no weekly or archive score for any of the three December 30 starts. Two were overdue. No new final was verified.

Next, recheck both sources for the two overdue games and the third at its 1:30 a.m. Eastern check on December 31. A Week 20 file generated from then and obtained before noon could cover all three checks and four upcoming starts. NFL Week 17 needs a file generated from 8:15 p.m. December 30 and obtained before 8:15 p.m. December 31. Preserve the earlier kickoff exclusion.

## Check revised weekly scores against current archive evidence · December 30, 2026

With `--since-nfl` or `--since-cfb`, private coverage and Data health now distinguish reported winner reversals, changes involving ties and point changes that preserve the winner. Each group follows the game from the earlier week to its current week and separates archive agreement, missing confirmation and disagreement. The comparison preserves weekly review alerts, models, the original 67-game cohort, exclusions and adverse results.

The build and 649 tests passed, including 19 focused synthetic checks. Browser acceptance remains open because the Chromium launcher lacks its executable.

At 11:50 p.m. Eastern, board `ee8019f2d3` matched all 16 upcoming NFL starts across Weeks 17–18 at `6fc9fc5cb5` and 11 college starts in Week 20 at `6f9793605f` by ID, ordered teams and kickoff over seven days. Both boards met the December 31 age requirement. The weekly files still needed updates. The three December 30 college games lacked scores in the weekly listing and matching Week 20 archive. Two checks were overdue. No new final was verified.

Next, recheck those two games and the third at its 1:30 a.m. Eastern check December 31. A Week 20 file generated from then and obtained before noon could cover all three checks and the four December 31 starts. Week 17 still needs a file generated from 8:15 p.m. December 30 and obtained before 8:15 p.m. December 31. Keep the earlier kickoff discrepancy excluded.

## Show when a weekly score needs a separate refresh · December 31, 2026

Private coverage and Data health now show when one weekly file can meet the schedule minimum and all checks strictly before the first affected kickoff. They count separate checks at or after that deadline through the end of the next 24 hours. The score list marks each group against its weekly deadline, including hidden starts, and updates as deadlines enter or leave the daily plan.

The build and 652 tests passed, including 17 focused synthetic checks. Browser acceptance remains open because the Chromium launcher lacks its executable. No models, grades, exclusions, adverse results or original 67-game cohort records changed.

At 12:57 a.m. Eastern on December 31, board `ee8019f2d3` matched 16 NFL starts across Weeks 17–18 at `6fc9fc5cb5` and 11 college Week 20 starts at `6f9793605f` by ID, ordered teams and kickoff over seven days. Both boards met today's age requirement. Both weekly files still needed updates. The three December 30 college games had no score in the weekly file or matching Week 20 archive. Two checks were overdue.

Next, check both sources for all three games at 1:30 a.m. Eastern. The new plan identified a Week 20 file generated at or after 1:30 a.m. and obtained before noon as sufficient for the timing of these checks and four upcoming starts. Three more checks in the rolling day need a separate review beginning at 6 p.m. NFL Week 17 still needs a file generated from 8:15 p.m. December 30 and obtained before 8:15 p.m. December 31. Preserve the earlier kickoff exclusion.

## Retain ungraded forecast checks for overdue results · December 31, 2026

An exact original football archive match now keeps its ungraded forecast check available after the weekly kickoff leaves the past-day list. Data health can filter overdue games by live log or freeze check, including flagged freezes. Private coverage groups older checks by week and missing evidence without IDs. The recent window, models, grading, original 67-game cohort, exclusions and adverse results are unchanged.

The build and 654 tests passed, including 14 focused synthetic checks. Browser acceptance remains open because the Chromium launcher lacks its executable.

At 1:54 a.m. Eastern on December 31, board `ee8019f2d3` matched 16 NFL and 11 college starts over seven days by ID, ordered teams and kickoff. The newer NFL revision `a5a71a8d17` retained byte-identical Week 17 and 18 files from `6fc9fc5cb5`. The college Week 20 file at `6f9793605f` still predated the three December 30 kickoffs. All three had reached six hours without a score in either source. A limited Week 20 replay retained all three forecast checks and verified no new result.

Next, recheck each missing score against the original archive when the weekly file or board changes. Week 20 needs a file generated from 1:30 a.m. Eastern and obtained before noon to cover all three checks and four upcoming starts. The next separate check is at 6 p.m. Week 17 needs a file generated from 8:15 p.m. December 30 and obtained before 8:15 p.m. December 31. Keep the earlier kickoff discrepancy excluded.

## Follow withdrawn weekly scores to the exact game · December 31, 2026

Private football comparisons now link withdrawn weekly scores to the current reminder or overdue gap. Data health shows the earlier and current weeks, the six-hour deadline and whether the archive has a matching score. Coverage reports grouped counts without IDs. The prior score never enters grading. The models, original 67-game cohort, exclusions and adverse results are unchanged.

The standalone build and 656 tests passed, including 18 focused synthetic checks and 47 public release and forward checks. Browser acceptance remains open because the Chromium executable is missing.

At 2:57 a.m. Eastern the NFL, college and board revisions were unchanged from the previous review. No new result was verified. Next, check for a fresh college Week 20 file before noon and reconcile the three outstanding December 30 games against the original archive. Keep the earlier kickoff discrepancy excluded. NFL Week 17 still needs a fresh file before the 8:15 p.m. kickoff.

## Identify weekly files unchanged at two commits · December 31, 2026

Schedule comparisons now distinguish identical weekly files from files with only matching timestamps. Private Data health filters separate score checks already due at the earlier commit from checks that became due by the later commit. The daily refresh plan flags identical files that still miss the pregame minimum. No extra source reads, grades or gap alerts were added. The original 67-game cohort, exclusions, adverse results and models are unchanged.

The standalone build and 661 tests passed, including 25 focused synthetic checks and 47 release and forward checks. Browser acceptance remains open because the Chromium launcher lacks its executable.

At 3:48 a.m. Eastern, the seven-day board matched 16 NFL and 11 college starts by ID, ordered teams and kickoff in the checked weeks. A limited Week 20 replay compared college revisions `6f9793605f` and `78a1ddc9c2`. The weekly file was byte-identical. One December 30 score check was already due and two became due between commits. The weekly file and corresponding archive at board `ee8019f2d3` still lacked all three scores. No new result was verified.

Next, check Week 20 for a file generated at or after 1:30 a.m. Eastern and obtained before noon to cover all three checks and four December 31 starts. Confirm any scores against the original archive across weeks. Keep the earlier kickoff discrepancy excluded. NFL Week 17 still needs a fresh file before 8:15 p.m. Eastern.

## Trace missing results through changed archive files · December 31, 2026

Private football reviews using `--since-board` now identify exact games still missing scores in both versions of a changed archive file. Data health separates checks already due from newly due checks and shows both board commit times. Coverage reports only grouped counts. Current verification, alerts, models, the original 67-game cohort, exclusions and adverse evidence are unchanged.

The standalone build and 665 tests passed, including 13 focused synthetic tests and 47 release and forward checks. Browser acceptance remains open because the Chromium executable is missing.

At 4:53 a.m. Eastern the seven-day board at `821f1e9cde` matched 16 NFL and 11 college starts by ID, ordered teams and kickoff in the checked weeks. A limited Week 20 replay against `ee8019f2d3` found three December 30 games without scores in either archive version or the weekly file. Two checks were already due by the earlier board commit and one became due afterward. This replay did not establish uniqueness across all weeks or verify any new result.

Next, look for a Week 20 file generated at or after 1:30 a.m. Eastern and obtained before noon. Reconcile any scores against original archives across weeks and preserve the earlier kickoff exclusion. Week 17 still needs an updated NFL file before the 8:15 p.m. kickoff.

## Review nearby kickoff spacing and unresolved results · December 31, 2026

Nearby weekly starts now shows elapsed time from the selected kickoff. For earlier games, readers can open weekly and archive evidence for a missing score or an unverified final without leaving the matchup or saving a draft. Evidence is checked again at click time. Intervals do not establish rest. No model, grade, original 67-game cohort, exclusion or adverse result changed.

At 7:00 a.m. Eastern, board `0a2cfb434b` matched all 16 NFL and 11 college starts in the next seven days by ID, ordered teams and kickoff in NFL Weeks 17–18 and college Week 20. Compared with `821f1e9cde`, the Week 20 archive now records scores for the three December 30 games. The weekly file still lacks all three. This limited check did not establish uniqueness across weeks or verify a result.

The standalone build and 667 tests passed, including four focused checks and 47 release and forward checks. The browser suites could not launch because the Chromium executable is missing. Keyboard return and responsive layout still need browser verification.

Next, check for a college Week 20 file generated at or after 1:30 a.m. Eastern and obtained before noon to cover the three overdue checks and four December 31 starts. Compare any weekly finals against unique original archive entries across weeks and retain the earlier kickoff exclusion. NFL Week 17 needs a file generated at or after 8:15 p.m. Eastern December 30 and obtained before the December 31 kickoff at 8:15 p.m.

## Weekly schedule and result checks from Rankings · December 31, 2026

NFL and college Rankings now group one team's scheduled games, pending kickoff times and unresolved results. The view shows weekly file age now and at kickoff, withheld games and links to matching seven-day cards and result evidence. It excludes board-only listings, games without two mapped teams and verified finals. No model, grade, exclusion, adverse result or membership in the original 67-game cohort changed.

The standalone build and 670 automated tests passed, including three focused schedule tests and 47 release and forward checks. A simulated dialog check covered focus return and retained filters. Both browser suites stopped before launch because Chromium was missing. Responsive layout and keyboard checks in a browser remain open.

At 7:57 a.m. Eastern, board `b6663355c7` matched all 16 NFL and 11 college starts in the next seven days against NFL Weeks 17–18 and college Week 20 by ID, kickoff and team order. The four college games and one NFL game today still need newer weekly files to stay within 24 hours at kickoff. Three December 30 archive scores still lacked weekly confirmation. This check did not verify a new result or establish archive uniqueness across weeks.

Next, look for a Week 20 file generated at or after 1:30 a.m. Eastern and obtained before noon. Check weekly finals against unique original archive entries across weeks and preserve the earlier kickoff exclusion. Week 17 needs an NFL file generated at or after 8:15 p.m. Eastern December 30 and obtained before the December 31 kickoff at 8:15 p.m.

## Full football board comparison in team schedules · December 31, 2026

Rankings now separates board-only college cards, flags overlapping event IDs and compares later weekly starts with matching, withheld or missing board entries. Each source shows its own age now and at kickoff. Weekly listings remain available when the board comparison fails. No changes to models, the original 67-game cohort, exclusions, adverse evidence or grading.

The standalone build and 672 automated tests passed, including five focused schedule tests. The synthetic browser fixture produced the expected schedule markup in Node. Both browser suites stopped before launch because the Chromium executable was missing. Browser layout and keyboard checks remain open.

At 8:53 p.m. Eastern, the pinned board `6dda027791` matched all 15 NFL and seven college starts in the next seven days by event ID, ordered teams and kickoff against NFL `b73cc2b52a` and college `7bf3769b60`. Source clock checks passed. The private snapshot review retained 30 NFL and 37 college cohort entries. Team schedules rendered in Node for 32 NFL and 138 college teams. This snapshot check did not replay repository history.

The evaluator confirmed all three December 30 college scores against unique original archive entries across 16 available weeks. Week 20 had 32 confirmed results and one earlier kickoff or identity conflict still excluded. These counts describe score agreement only. Neither source reported scores for the four December 31 college games or the NFL game. Two college results were over six hours past kickoff.

Next, check for newer original archives and weekly files. The remaining six-hour checks fall at 9:45 p.m. Eastern tonight, 1:30 a.m. January 1 for college and 2:15 a.m. for the NFL. Look for a Week 20 update generated at or after 1:30 a.m. and obtained before noon Eastern to cover all three January 1 starts within 24 hours. The evening game also needs a newer board. Keep missing and conflicting results out of grading.

## Six-hour score reminders in open team schedules · December 31, 2026

At kickoff, a timed weekly game in Rankings now shows its six-hour score check in Eastern time and UTC with the projected weekly file age. When the device clock reaches the check, the team schedule and open early evidence dialog prompt a refresh while retaining the original result status. No model, grade, cohort, exclusion or adverse evidence changed.

The standalone build and 673 automated tests passed, including eight focused schedule and nearby game checks. The browser fixture's schedule and evidence markup and clock transition passed in Node. Both browser suites stopped before launch because Chromium was missing. Layout and keyboard checks remain open.

At 9:47 p.m. Eastern, board `95d346963b` matched all 15 NFL and seven college starts in the next seven days by event ID, ordered teams and kickoff in NFL Weeks 17–18 (`b73cc2b52a`) and college Week 20 (`7bf3769b60`). The checked weekly files and corresponding Week 17 and Week 20 archives still lacked all five December 31 scores. Three college games had reached six hours. This was a targeted file check, not a season evaluation.

Next, check newer weekly and original archive files. The final December 31 college and NFL games reach six hours at 1:30 and 2:15 a.m. Eastern on January 1, respectively. A college Week 20 file generated at or after 1:30 a.m. and obtained before noon could cover all three January 1 starts within 24 hours. The 8 p.m. game also needs a newer board. Verify unique original archive matches across weeks before accepting results.

## Football replay timestamp checks · December 31, 2026

Local replays with a recorded board commit now reject later board generation times and later forecast log entries, including excluded rows. The check runs even when all weekly finals are confirmed. Folder replays without a commit time cannot check this boundary. The original 67 games, exclusions, adverse results, models and grading rules are unchanged.

The standalone build and 677 automated tests passed, including 21 focused timestamp checks. The browser suite could not launch because Chromium was missing. Both NFL and college board generation times and all log entry times fell within the selected commits for the current board `95d346963b` and pinned board `c73f94d855`. These were source clock checks only.

At 10:52 p.m. Eastern, NFL `8c8d86e2eb` still had the identical Week 17 file as `b73cc2b52a`. NFL Weeks 17–18 and college Week 20 (`7bf3769b60`) matched all 15 NFL and seven college board starts in the next seven days by ID, team order and kickoff. The checked weekly files and corresponding archives still lacked five December 31 results. Three college games had reached six hours.

Next, check newer weekly and archive files at the January 1 six-hour marks of 1:30 a.m. Eastern for college and 2:15 a.m. for the NFL. Verify scores against unique originals across weeks. For the three January 1 college starts, look for Week 20 generated at or after 1:30 a.m. and obtained before noon. The 8 p.m. game also needs a newer board.

## Detect changed football files before replay · December 31, 2026

New football collections record checksums in private revision metadata. The review checks weekly files, board data, forecasts, exclusions, ratings, NFL injury reports and the archive inventory. A mismatch stops the review even if file timestamps agree. Older folders without this mapping retain their earlier checks. No model, cohort, exclusion, adverse evidence or grading rule changed.

The standalone build and 680 automated tests passed, including nine focused checks. Chromium was missing, so the browser suite could not launch. At 11:52 p.m. Eastern, a private replay of 74 GitHub files produced identical snapshots and coverage at the same instant with and without the new checks. An offline collection using locally staged GitHub bytes passed the original log history and exclusion checks, reproduced all 74 checksums and rendered without exposing the new mapping.

NFL `75fb529ef1`, college `7bf3769b60` and board `95d346963b` retained the 30 NFL and 37 college cohort entries. All 15 NFL and seven college weekly starts in the next seven days matched the board. Five December 31 games still lacked both scores, with three college checks overdue.

Next, check for updated files at the remaining January 1 six-hour marks of 1:30 a.m. Eastern for college and 2:15 a.m. for the NFL. Reconcile new scores with unique original archive entries across weeks. College Week 20 needs an update before noon and the 8 p.m. start also needs a newer board.

## Reproduce schedule coverage on offline review · January 1, 2027

Offline football reviews now preserve warnings about weekly files outside the season index. The private collection records numeric filenames only for excluded files. Reviews reject conflicting inventories and ratings or NFL injury reports generated after the league commit. Models, grading, exclusions and the original cohort are unchanged.

The standalone build, 683 automated tests and ten focused checks passed. The Chromium launcher could not find its executable. A private collection using 74 GitHub files produced identical snapshots and coverage with saved names, supplied names and the legacy format at the same instant. The original forecast history and exclusion checks passed. The page omitted the private file mappings.

At 2:53 a.m. Eastern, NFL `9e78cd1683`, college `7bf3769b60` and board `81b68ad944` retained 30 NFL and 37 college cohort entries. All 15 NFL and seven college starts in the next seven days matched the board. Four college games and one NFL game from December 31 still lacked both scores after six hours.

Next, check newer weekly and archive files for those five games and reconcile against unique original entries across weeks. For the January 1 college schedule, look for Week 20 generated at or after 1:30 a.m. Eastern and collected before noon. The 8 p.m. start still needs a board generated at or after 8 p.m. Eastern on December 31.

## Compare weekly gaps and excluded files · January 1, 2027

Data health now compares weekly file warnings in two private reviews, including when no events changed. The table groups filenames by week and distinguishes missing files inside the indexed range, excluded aliases, indexed weeks and pending NFL rounds. Older reviews without either list retain the event comparison. No change to models, grading, exclusions or adverse evidence.

The standalone build and 686 automated tests passed, including three new checks using synthetic reviews. Both browser suites stopped at launch because the Chromium executable was missing. A private Node check on the rendered page confirmed four unchanged college index gaps in Weeks 16–19. These gaps do not establish missing games.

At 3:52 a.m. Eastern, college `81971faf3c` had the same index and all 16 weekly files were byte-identical to `7bf3769b60`. The 74-file review with NFL `9e78cd1683` and board `81b68ad944` passed original forecast history and exclusion checks, retained all 30 NFL and 37 college cohort entries and matched all 22 weekly starts in the next seven days. Four December 31 college games and one NFL game still lacked both scores.

Next, check for a Week 20 update generated at or after 1:30 a.m. Eastern and obtained before noon on January 1. The 8 p.m. start still needs a newer board. Reconcile incoming scores against unique original archive entries across weeks.

## Check games since the football ratings update · January 1, 2027

Football Rankings and rated matchup cards now show the ratings timestamp alongside weekly starts since that update. Team search narrows the list. Verified results stay separate from first-six-hour checks, overdue scores and unverified finals. The result dialog checks the team order, kickoff and evidence before opening. No model, ranking, grading, exclusion or cohort changes.

The standalone build and 689 automated tests passed, including three new synthetic tests. The release and context browser suites could not launch because Chromium was missing. A Node check of the private page matched the evidence links against mapped starts for both leagues and every board matchup without changing the snapshot.

At 4:59 a.m. Eastern, a 74-file replay using NFL `9e78cd1683`, college `81971faf3c` and board `a4e9c535af` passed the original forecast history and exclusion checks. It retained the 30 NFL and 37 college cohort entries. All 22 weekly starts in the next seven days matched the board. The new panel linked all five unresolved December 31 games. Both sources still lacked scores.

Next, reconcile incoming weekly and archive results against unique original entries across weeks. Check for a January 1 college Week 20 file generated at or after 1:30 a.m. Eastern and collected before noon. The 8 p.m. start also needs a newer board.

## Compare ungraded football checks across saved reviews · January 1, 2027

Data health now shows changes to live log and freeze checks even when weekly listings and archive score labels stay fixed. The comparison covers identical elapsed matchups still awaiting a weekly final in both reviews. It separates one-sided records, supports exact event lookup and filters by current warning or change. Grading, models, exclusions, adverse results and the original 67-game cohort are unchanged.

The standalone build and 692 automated tests passed, including three new synthetic tests. Both the release and weekly browser suites stopped before running because the Chromium executable was missing. The NFL, college and board revisions still match the 4:59 a.m. Eastern replay. No new scores were verified.

Next, reconcile the five outstanding December 31 results when the weekly files and unique original archive entries across weeks are available. Check college Week 20 for a January 1 update generated at or after 1:30 a.m. Eastern and collected before noon. The 8 p.m. college kickoff also needs a newer board.

## Isolate college placeholder keys · January 1, 2027

College preflight and season review now count placeholder team identifiers as missing. They cannot make a valid abbreviation ambiguous in another game. Affected starts remain in the weekly totals, and missing keys cannot assign a verified score to a team or notebook entry. Raw edits still trigger revision checks. The models, exclusions, adverse results and original 67-game cohort are unchanged.

The standalone build and 696 automated tests passed, including four new synthetic tests. The release and weekly browser checks could not launch because Chromium was missing. At 6:54 a.m. Eastern, a private replay of the college index and all 16 weekly files at `81971faf3c` matched the parent commit on the preflight report, team mappings, key availability and all 949 weekly listings. Four college scores remained overdue. No new results were verified.

Next, check for a fresher Week 20 file before the first January 1 kickoff at noon Eastern. The current file exceeds the 24-hour limit at all three January 1 college starts. The evening game also needs a newer board. Reconcile the four college and one NFL December 31 games against unique original archive entries across weeks when the sources update.

## Flag weekly listings that lose kickoff times · January 1, 2027

Weekly revision checks now warn when an ID stays listed without its earlier kickoff, including after a newer file or a move between weeks. The private review links directly to the current untimed listing. The command reports counts by week pair and `--fail-on-gaps` returns 3. The old kickoff never starts a result deadline. No model, grading, exclusion or cohort changes.

The standalone build, 698 automated tests and 18 focused checks passed. The release and weekly browser suites stopped at launch because the Chromium executable was missing. Synthetic tests covered the warning, exact lookup and filter reset.

At 7:51 a.m. Eastern, a private 74-file replay using NFL `9e78cd1683`, college `81971faf3c` and board `2b3dae5bd0` passed original history and exclusion checks. It retained the 30 NFL and 37 college cohort entries. All 15 NFL and seven college weekly starts in the next seven days matched the board. The December 31 NFL archive now has a score but the weekly file still lacks one. Four college games still lack both scores. None of those five results was verified.

Next, check for the NFL weekly final and compare it with the unique original archive entry across weeks. Check college Week 20 before noon Eastern. The weekly file would be over 24 hours old at all three January 1 college kickoffs, and the evening start also needs a fresher board.

## Flag changed weekly kickoff times · January 1, 2027

Schedule comparisons now flag retained IDs that shift earlier or later, including moves across weeks and outside the upcoming window. Data health shows both starts and the current file time. The command reports counts by week pair, direction and file timing, and `--fail-on-gaps` returns 3. Current listings still govern result checks. Models, exclusions, adverse results and the original cohort are unchanged.

The standalone build, 701 automated tests and 20 focused checks passed. The release and weekly browser suites could not launch because Chromium was missing.

At 8:56 a.m. Eastern, a private 74-file replay using NFL `9e78cd1683`, college `81971faf3c` and board `ca7c4340a1` passed original history and exclusion checks. All 30 NFL and 37 college cohort entries remained intact. All 22 weekly starts in the next seven days matched the board. All five overdue December 31 games now have matching archive score records. Each still needs a weekly final and remains unverified.

Next, check for newer weekly files and reconcile the five scores against unique original archive entries across weeks. The updated college board is within 24 hours of all three January 1 starts. Week 20 still needs a fresher file before noon Eastern.

## Inspect verified additions to weekly scores · January 1, 2027

The private weekly comparison now lists each newly added score that agrees with the unique original archive entry. It shows the current final, kickoff, previous and current weeks and file times. It checks the rows against both sets of verified counts. The command still reports aggregates only. Models, grading rules, exclusions and adverse evidence are unchanged.

At 9:53 a.m. Eastern a private 74-file replay used NFL `9e78cd1683`, college `6a49110156` and board `13254d729f`. The comparison with college `81971faf3c` verified all four December 31 college additions. The new table showed exactly four rows in Node. The December 31 NFL game still lacks a weekly final and remains unverified. History and exclusion checks passed and the original cohort retained 30 NFL and 37 college entries. All 22 weekly starts in the next seven days matched the board. Both sources are within 24 hours of all three January 1 college kickoffs.

The standalone build and 703 automated tests passed, including 12 focused checks. The release and weekly browser suites could not launch because Chromium was missing.

Next, check the NFL weekly file for the outstanding final and reconcile it against the unique original archive entry across weeks. The current NFL weekly file reaches 24 hours at about 10:52 a.m. Eastern on January 1. Recheck both sources ahead of the January 2 starts.

## Trace missing weekly IDs across all weeks · January 1, 2027

Private weekly comparisons now show which earlier IDs disappeared, whether they had a weekly score and where the ID stands on the current board. The review flags other weekly IDs with the same ordered team codes and exact kickoff. The command reports counts by week. These checks cannot transfer a result, change a deadline or reinstate an exclusion. Models and grading remain unchanged.

At 10:58 a.m. Eastern a private 74-file replay used NFL `f18cc12781`, college `a14b57d551` and board `21a887d6f6`. The first NFL revision checked had left Week 17 unchanged. The newer file added one December 31 final compared with `9e78cd1683`. That score agreed with the unique original archive entry across weeks. Node showed one verified addition. All five December 31 results were verified, with no overdue weekly scores. Original forecast history and exclusion checks passed. The 30 NFL and 37 college cohort entries and adverse evidence are intact.

All 22 weekly starts in the next seven days matched the board, with both files within 24 hours at review time. Only the three January 1 college starts meet that limit at kickoff without updates. The standalone build, 707 automated tests and 25 focused checks passed. The release and weekly browser suites could not launch because Chromium was unavailable.

Next, check January 1 college results against the original archive as weekly finals arrive. For the four January 2 college starts, check both sources generated at or after 7:30 p.m. Eastern January 1 and obtained before noon January 2. Recheck the NFL board and Week 17 before the first January 2 NFL start at 4:30 p.m. Eastern.

## Keep forecast checks visible until score verification · January 1, 2027

The private review now retains the live log or freeze check when the weekly file has a final but the matching original archive score is missing, incomplete, invalid or different. Reviewers can filter these games separately from overdue scores and compare checks across weekly score arrivals and withdrawals. The command groups them by week and archive issue without event IDs. Synthetic fixtures exercised the new cases.

At 12:53 p.m. Eastern, a private 74-file replay used NFL `19237266a7`, college `47a63a4353` and board `f3700c6bb8`. Before and after this change, both leagues had identical weekly records, outcomes, forecast history, evaluations and prospective panels. The original 30 NFL and 37 college games, exclusions and adverse results are intact. No models changed.

All 15 NFL and six college starts in the next seven days matched the board. Both sources were within 24 hours for each at review time. Only the two remaining January 1 starts meet that limit at kickoff without updates. No weekly scores were overdue. The standalone build and all 710 automated tests passed, including 16 focused checks. The release and weekly browser suites could not launch because Chromium was unavailable.

Next, check the January 1 noon college start at 6 p.m. Eastern and reconcile any weekly finals with the original archive. For January 2, recheck both college sources generated at or after 7:30 p.m. Eastern January 1 before the first noon start. Refresh the NFL board and Week 17 before the first 4:30 p.m. Eastern start.

## Coordinate later weekly refreshes with score checks · January 1, 2027

The seven-day planner now identifies score checks that a file generated at the earliest schedule time would miss. It gives a combined generation time and keeps the pregame deadline. Checks due exactly at the deadline require a separate review.

At 1:57 p.m. Eastern a private 74-file replay used NFL `19237266a7`, college `47a63a4353` and board `f3700c6bb8`. All 15 NFL and six college starts in the next seven days matched the board. No weekly scores were overdue. Both normalized league snapshots matched the prior code at the same instant, preserving the 30 NFL and 37 college entries, exclusions, adverse results and grading. The standalone build, 713 automated tests and 26 focused checks passed. The release and weekly browser suites could not launch because Chromium was unavailable.

Next, check the noon college start at 6 p.m. Eastern January 1. For the four January 2 college starts, both schedule sources need generation times at or after 7:30 p.m. January 1 and collection before noon January 2. The command and Node page check also identified Week 20 score checks at 10 p.m. January 1 and 2 a.m. January 2. A weekly file generated at or after 2 a.m. and obtained before noon covers all those timing requirements. Verify each final against the original archive. Check the first January 2 NFL start separately before 4:30 p.m. All times are Eastern.

## Check archive timing for unverified finals · January 1, 2027

The private results review now compares the board commit with kickoff and the weekly update. The filter works even when no scores are overdue. Each row and evidence dialog shows exact UTC times when available. Command summaries separate missing corroboration from conflicting scores for the same matchup. Timing cannot verify a final.

At 2:53 p.m. Eastern, the private 76-file replay used NFL `19237266a7`, college `47a63a4353` and board `1e579d85d9` against `f3700c6bb8`. The board commit was at or after the weekly updates for every unverified final. Six older scored archive entries still differed from the weekly matchups. No same-matchup score disagreements or overdue weekly scores appeared. Both source revisions preceded kickoff for all observed same-matchup forecast edits in the comparison.

Node confirmed the timing groups covered every unverified final in both leagues. Replaying the same files at the same instant reproduced both complete normalized snapshots from the previous code. Models, grading, the 30 NFL and 37 college cohort entries, exclusions and adverse evidence remain unchanged. The standalone build, 715 automated tests and 18 focused checks passed. Chromium was unavailable for the release and weekly browser suites.

Next, recheck the January 1 noon college start at 6 p.m. Eastern and require exact archive agreement. All 21 upcoming weekly starts matched the board, but the January 2 noon college start still needs a newer weekly file. To cover all four January 2 college starts and the two later score checks, look for a board generated at or after 7:30 p.m. January 1 and a Week 20 file generated at or after 2 a.m. January 2, both obtained before noon Eastern.

## Forecast timing across disputed kickoffs · January 1, 2027

The private review now compares the archive freeze with both scheduled starts when a scored original archive and the weekly file agree on team order but disagree on kickoff. The Archive status filter, expanded matchup and weekly command counts distinguish early, late, flagged and unavailable freeze times.

At 3:53 p.m. Eastern, a private 74-file replay used NFL `ee7e47ad83`, college `47a63a4353` and board `9bfb23a02c`. All 15 NFL and six college weekly starts in the seven-day window matched the board. One college start awaited a weekly final. No weekly scores were overdue. The recorded freezes preceded both starts for two older NFL and four older college conflicts. All six finals remain unverified pending exact schedule and score agreement.

After removing the new timing labels, both normalized snapshots matched the previous code at the same instant, including the original 30 NFL and 37 college entries, exclusions and adverse results. Models and grading remain unchanged. The standalone build, 718 automated tests, 24 focused checks and Node checks on both private reviews passed. The release and weekly browser suites could not launch without Chromium.

Next, recheck the noon college start at 6 p.m. Eastern January 1. For the four January 2 college starts and the two later January 1 games’ score checks, look for a board generated at or after 7:30 p.m. January 1 and a Week 20 file generated at or after 2 a.m. January 2. Obtain both before noon Eastern January 2 and verify results separately.

## Give tight schedule updates more time · January 1, 2027

The football coverage command and Data health now compare all possible two-update splits for each later refresh window. Both show generation times and collection deadlines, keep simultaneous games together and distinguish weekly checks that can use the second file from checks due at its deadline.

At 4:54 p.m. Eastern, the private 74-file replay used NFL `ee7e47ad83`, college `90e3b23f67` and board `b84476b5d9`. All 15 NFL and five college starts in the next seven days matched the board. Two college starts awaited weekly finals and none were overdue. Six older kickoff conflicts remain unverified.

The first 13 affected NFL starts had a five-minute shared refresh window. Splitting after the two Saturday starts gives the first group 20 hours 30 minutes and the remaining 11 starts 20 hours 35 minutes for schedule updates. This assumes timely source generation. Both league snapshots matched the prior code at the same instant, preserving all 67 prospective entries, exclusions, adverse results and grading.

The standalone build, 720 automated tests and 26 focused tests passed. Python and Node matched an independent calculation across 6,107 synthetic schedule and clock combinations. Node also checked the private replay. Chromium was unavailable for the release and weekly browser suites.

Next, recheck the January 1 noon college start at 6 p.m. Eastern and require exact archive agreement. For January 2, obtain a college Week 20 file generated at or after 2 a.m. and a board generated at or after 7:30 p.m. January 1 before noon. For both Saturday NFL games, look for a board and Week 17 file generated at or after 8 p.m. January 1 and obtained before 4:30 p.m. January 2. All times are Eastern.

## Follow an ungraded forecast into score reminders · January 1, 2027

Data health now keeps validated forecast checks with games as they reach six hours in an open review. Both lists filter by forecast finding and count visible games by the evidence still needed at build time. An exact event search can follow a game into reminders without replacing the other search until the reader chooses the shortcut. Missing or inconsistent evidence leaves score search available.

At 6 p.m. Eastern, a fresh 74-file replay found no source changes. The board still matched all 15 NFL and five college starts in the next seven days. The noon college start reached six hours without either score. The 4 p.m. start also lacked both scores. Six older kickoff conflicts remain unverified. Replays before and after the deadline each matched the prior code at the same instant, preserving the original 30 NFL and 37 college entries, exclusions, adverse results and grades.

The standalone build and 723 automated tests passed. Node also checked clock changes on the private reviews. The release, context and weekly browser suites could not launch because Chromium was unavailable.

Next, recheck the noon game against a newer Week 20 file and the original board archive. Require the same event, ordered teams, kickoff and final score before verification. Check the 4 p.m. start at 10 p.m. January 1 and the 8 p.m. start at 2 a.m. January 2. The January 2 schedule refresh windows above still apply. All times are Eastern.

## Show board commit timing in score reminders · January 1, 2027

Score reminders now show and filter the board review commit relative to kickoff. A pre-kickoff commit remains distinguishable from a snapshot committed at or after kickoff, which may contain live forecast changes while the weekly score is still missing. Missing commit metadata is labeled unavailable and cannot pass the filter as pregame evidence. The timing is descriptive only and does not verify a score, change a forecast, or alter grading.

The latest read-only source check used NFL `5bc2be1613a6d25afaa6b9bbd0aa2d6e95a6b286`, college `90e3b23f67dfffc9141c7382654f0a22a6e2b834` and board `b84476b5d9fa63dbbec48bbe70059719babc572f`. NFL Week 17 and Week 18 weekly bytes were identical to the prior NFL revision, and the board matched 15 NFL and seven college starts in the next seven days by event ID, ordered teams and kickoff. College Week 20 still has no weekly final for Iowa–Notre Dame at the six-hour check. BYU–Georgia remains within its first six hours. The archive score for Baylor–Missouri agrees with its weekly final. No new result was promoted to the 67-game cohort.

The standalone build, 724 automated tests and 582 release, forward, refresh, coverage, evaluation and freshness checks passed. Browser suites remain blocked because Chromium is unavailable in the environment.

Next, recheck the Iowa–Notre Dame final against a newer Week 20 file and the original archive. Check BYU–Georgia at its 3 a.m. Eastern six-hour deadline. For January 2, obtain a board generated at or after 7:30 p.m. January 1 and a Week 20 file generated at or after 2 a.m. before noon, then verify each final by exact event, ordered teams, kickoff and score.

## Separate post-kickoff commit timing at the score deadline · January 1, 2027

Score reminders now distinguish board commits before kickoff, after kickoff but before the six-hour score check, and at or after that check. This makes a post-check snapshot visible without treating it as a result or changing forecast eligibility. Missing commit timestamps remain unavailable. The filter and row label are independent of device-clock movement.

At the latest read-only source check, board `39a012c2f58e5cc965b20e1c7b7a56001d0ef377` generated the college file at 00:44 UTC January 2 and still matched all seven college starts in the next seven days. Iowa–Notre Dame had no weekly or archive score after its 23:00 UTC check. BYU–Georgia had no score and remains before its 03:00 UTC check. The board update was after Iowa’s check and before BYU’s check, so the new categories preserve that distinction. Baylor–Missouri still agrees between weekly and archive sources. NFL Week 17 and Week 18 weekly bytes remain identical across the latest NFL source commit. No score or model result was promoted.

Next, recheck Iowa–Notre Dame against a newer Week 20 file and archive. Check BYU–Georgia at 10 p.m. Eastern January 1, then verify any result only after exact event ID, ordered teams, kickoff and score agree. For January 2 starts, use board generated at or after 7:30 p.m. Eastern January 1 and Week 20 at or after 2 a.m. Eastern January 2 before noon.

## Preserve the exact kickoff boundary in board timing · January 1, 2027

Review commit timing now has a separate **At kickoff** state. A commit exactly matching the scheduled kickoff is not treated as pregame evidence and is not lumped into later post-kickoff commits. The six-hour score-check category remains distinct. Timing remains descriptive only and cannot verify a result or change grading.

The latest read-only CFB source refresh added CFP availability reports at 01:17 UTC January 2 and rebuilt matchup packets at 01:19 UTC. Week 20 still reported Iowa–Notre Dame, BYU–Georgia and the January 2 slate as scheduled with no scores. The board data remained generated at 00:44 UTC. No result or forecast was promoted, and the 67-game cohort remains unchanged.

Next, recheck Iowa–Notre Dame after a newer Week 20 result file appears. Require exact event ID, ordered teams, kickoff and score agreement with the original archive before any grading review. Keep availability updates separate from result evidence.

## Separate forecast snapshot timing from later board commits · January 2, 2027

Score reminders now expose `boardDataGeneratedAt` independently from `boardCommittedAt`. A later board commit can update market lines or availability without making the forecast snapshot newer. The reminders show and filter the data snapshot as before kickoff, at kickoff, after kickoff and before the six-hour check, at or after the check, or unavailable. This is descriptive freshness evidence only and cannot verify a result, alter forecast eligibility or change grading.

The implementation adds a synthetic reminder test for a board commit after the score check with data generated exactly at kickoff. The standalone build and all 727 automated tests passed, including the four focused score-reminder tests. Browser suites remain blocked because Chromium is unavailable.

Next, review the next CFB board refresh and compare the data snapshot timing with the commit timing for Iowa–Notre Dame and BYU–Georgia. Keep any missing result unverified until the event ID, ordered teams, kickoff and score agree in the weekly file and original archive.

## Label board freshness controls for assistive technology · January 2, 2027

The new Board data timing control now references dedicated help text explaining that it dates the forecast snapshot rather than later market-line or availability commits. This keeps the distinction usable by keyboard and screen-reader users while preserving the descriptive-only rule.

The latest read-only source check found board commit `439e00c05158ca3b86ed63304286f7a34a372136` with the college data snapshot generated at 03:16 UTC. Iowa–Notre Dame, BYU–Georgia and the January 2 college slate remained scheduled without scores in the selected CFB Week 20 source. No result or forecast was promoted. The build and all 727 automated tests passed, including 4 focused reminder tests and 19 filter tests. Browser suites remain blocked because Chromium is unavailable.

Next, recheck the Iowa–Notre Dame and BYU–Georgia score paths against a newer weekly source and original archive. Treat availability reports and later market-line commits as context only, and require exact event identity, ordered teams, kickoff and score agreement before reconciliation.

## Fail closed on impossible board snapshot clocks · January 2, 2027

Score reminders now withhold Board data timing when the recorded forecast snapshot is later than the build or later than the board commit that contains it. The row remains searchable under **Timing unavailable**, preserving the distinction between invalid provenance and a legitimately late snapshot.

The synthetic reminder suite now covers an after-build snapshot and the focused score-reminder checks pass. No result, forecast, cohort entry, exclusion, adverse result or grading rule changed. Browser suites remain blocked because Chromium is unavailable.

Next, recheck the Iowa–Notre Dame and BYU–Georgia score paths against a newer weekly source and original archive. Keep malformed timestamp relationships unavailable and require exact event identity, ordered teams, kickoff and score agreement before reconciliation.

## Show board snapshot timing in coverage output · January 2, 2027

Private `--coverage` output now names `audit.boardDataGeneratedAt` separately from the later board commit clock. It validates that the snapshot matches the built board and precedes any recorded commit, so source freshness remains descriptive and cannot establish a score or change grading.

The coverage suite now exercises both the new line and an inconsistent snapshot clock. No source result was promoted, and the original 67-game cohort, exclusions and adverse results remain unchanged.

Next, recheck the newly reported CFB Week 20 finals against the original archive. Require exact event identity, ordered teams, kickoff and final score agreement before reconciliation, and keep board-only timing context separate from result evidence.

## Withhold timing for malformed audit clocks · January 2, 2027

Board data timing now fails closed when an included build or board-commit timestamp cannot be parsed. A valid snapshot cannot receive a freshness category alongside malformed provenance metadata.

Synthetic reminder coverage now exercises malformed build and commit clocks. No result or forecast was promoted, and the original 67-game cohort remains unchanged.

Next, recheck the CFB Week 20 finals against the original archive and retain them as unverified until exact event identity, ordered teams, kickoff and score agreement is available.

## Keep commit timing behind valid snapshot provenance · January 2, 2027

Browser score reminders now withhold **Review commit timing** when the recorded forecast snapshot is malformed, after the normalized board build, after the board commit, or different from the normalized board timestamp. Commit timing therefore cannot look valid while the adjacent snapshot evidence is internally impossible. The new synthetic reminder test covers a valid relation, a commit before the snapshot, a snapshot after build and a normalized timestamp mismatch. No result, forecast, cohort entry, exclusion, adverse result or grading rule changed.

Next, recheck the CFB Week 20 finals against the original archive and retain them as unverified until exact event identity, ordered teams, kickoff and score agreement is available.

## Separate archive identity conflict counts · January 2, 2027

Private coverage output now distinguishes kickoff-only archive conflicts from team-code or order conflicts while retaining aggregate-only reporting. This gives the next reconciliation step a safe schedule diagnostic without exposing event IDs, scores or treating an archive record as a verified result. Synthetic coverage now asserts the new aggregate line. No result, forecast, cohort entry, exclusion, adverse result or grading rule changed.

Next, recheck the CFB Week 20 finals against the original archive and retain them as unverified until exact event identity, ordered teams, kickoff and score agreement is available.

## Label review commit timing accessibly · January 2, 2027

The score-reminder **Review commit timing** control now points to dedicated help text describing the review commit clock separately from the forecast snapshot clock. The explanation is available to assistive technology and states that commit timing cannot verify a score or change grading. Synthetic markup coverage now checks the new reference. No result, forecast, cohort entry, exclusion, adverse result or grading rule changed.

Next, recheck the CFB Week 20 finals against the original archive and retain them as unverified until exact event identity, ordered teams, kickoff and score agreement is available.

## Withhold timing when build provenance is missing · January 2, 2027

Board data timing now requires a valid build timestamp in addition to the snapshot timestamp. Missing build provenance can no longer receive a freshness category, while malformed build and commit clocks continue to fail closed.

Synthetic reminder coverage now exercises missing and malformed build metadata. No result or forecast was promoted, and the original 67-game cohort remains unchanged.

Next, recheck the CFB Week 20 finals against the original archive and retain them as unverified until exact event identity, ordered teams, kickoff and score agreement is available.

## Tie browser snapshot timing to normalized board data · January 2, 2027

Board data timing now requires the audit snapshot clock to equal the league's normalized board `generated` timestamp before a freshness label is shown. An edited or incomplete review with a valid but different snapshot clock remains searchable under **Timing unavailable**, matching the server's invariant without exposing unverified freshness.

Synthetic reminder coverage now exercises a valid timestamp mismatch in addition to malformed and missing clocks. No result, forecast, cohort entry, exclusion, adverse result or grading rule changed, and Chromium remains unavailable in this environment.

Next, recheck the CFB Week 20 finals against the original archive and retain them as unverified until exact event identity, ordered teams, kickoff and score agreement is available.
