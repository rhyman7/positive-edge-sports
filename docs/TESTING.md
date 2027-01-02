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

Use CFB for college. A rejected file exits nonzero without printing the records. A valid file prints aggregate counts and exits nonzero for unresolved teams, unknown times, file age over 24 hours or a score overdue by the six-hour rule. The season review can still show these coverage gaps. A pass does not authorize data release. Require manual keyboard and screen-reader checks, Safari and Firefox tests and source reconciliation before launch.

## Private season path

    python refresh.py --pinned --output ../review.html
    python tests/season_browser.py ../review.html

Choose a fresh output filename for each run. The 50 KB budget above applies only to the fixed archive. The reviewed season build was under 500 KiB. Use the same clock when reproducing an exact future slate. Compare the normalized leagues object, excluding build time, between repeated runs. No refresh needs to occur during browser testing.

Unit tests cover hand-calculated errors, paired horizons, exclusions and repository hygiene. Browser tests cover all available leagues, rankings to lab navigation, cutoff controls, saving and restoring filters, inert note markup, invalid probabilities, pause, storage failure, no page errors, no network and viewport overflow. Axe-core was run separately on default desktop routes. Windows launcher, Firefox, Safari, assistive technology and live scheduled refreshes have not been verified.

## Forward test, notebook and Pages packaging

Run `python tests/research_browser.py /path/to/private-review.html` with Playwright and Chromium. The local test origin serves just the four Pages assets and emulates their response headers. Check the calculator at equal and asymmetric prices, invalid input, American and decimal conversion, notebook export, restore, duplicate handling, malformed backups, inert user text, early and late estimates and unknown outcomes. Run the full discovery suite for prospective exclusions, corruption failures and packaging rules. A local origin cannot establish production response behavior.

The expanded private file contains verified score lookup data and may exceed the earlier 500 KiB observation. The public archive retains its 50 KB limit.

## Weekly result review

In each football Data health view, verify that unverified weekly finals plus overdue starts equal the unfiltered review count. Filter by reason and team code together, clear the query and check the count again. Synthetic tests include absent and ambiguous archives, a verified scoreless tie, the six-hour boundary and a weekly update before kickoff. Compare the same inputs and build clock against the previous revision to check scoring stability.

Use synthetic starts tied across weeks and a start one microsecond later. Confirm **Oldest overdue kickoff** finds every tied game beyond the first 50 rows and combines with the evidence filter. A new weekly final without corroboration leaves this group and remains unverified. Check the 24-hour cutoff at equality and one microsecond later. Advancing the device clock must leave both groups unchanged.

In the context suite, put frozen IDs beyond the first 50 gaps. Check reversed teams, a one-microsecond kickoff change, an overdue game and an unverified final. Combine frozen matchup, timing, week, reason, archive and exact event search. Close the evidence dialog with Escape. Check focus and selection, clear by keyboard and open a week from the inventory. Verify missing IDs, duplicate IDs in each source and a missing roster leave the full list usable without matchup classifications.

Use the context browser suite to open a revised schedule from the second range. Check both teams in order and the UTC timestamps. Test an original code that appears only in the frozen row, an exact ID query with the same text and a mixed-case change description. Check Escape and Close, focus, range, query and timing selection. A changed gap after rendering must invalidate its button. Exact and unrelated games must have no schedule comparison in the gap table.

In a private replay, independently compare each gap to the original forecast by ID, ordered teams and exact kickoff. Check the complete ordered ID lists for all three groups and combine the selections with week, archive and timing when available. Confirm the underlying data, notes and grades remain unchanged.

## Comparing two reviews

Run `python tests/weekly_browser.py /path/to/private-review.html` with the same Chromium setup. This suite uses synthetic events in disposable tabs. It covers multiple changes per event, distinct added and missing IDs, a verified tie, withdrawn scores, lost verification, duplicate IDs, incorrect counts, incompatible seasons, timestamps and inert markup. Also compare two freshly built files in both football leagues. Confirm that a same-file selection fails and no evaluation or notebook data changes.

## Seven-day freshness

The season browser suite simulates shown, absent, withheld and board-only starts. Check the exact 24-hour boundary and one millisecond later, simultaneous board and weekly warnings, inert team labels, empty weekly coverage and elapsed kickoffs. The table row count must equal the weekly denominator plus displayed board-only games. Confirm that changing the clock leaves unsaved text and open details intact.

Run `python tests/context_browser.py` at all three widths. Combine weekly file age with missing games, team search, Eastern date and board status. Check the full window counts and filtered row count separately. At exactly 24 hours a file stays recent. Test a file one microsecond older and a board entry with no weekly listing. Let a focused game age out during the timer tick and another while its matchup is open. Both should return focus to the age filter. Confirm that unchanged result counts stay quiet and clearing filters restores every start.

In the context suite, wait for the schedule panel’s toggle event and confirm the button is visible before mutating a listing to test a stale action. Filter the seven-day schedule to revised matchups. Find a reversed weekly listing with the missing-games checkbox selected. Confirm it opens a schedule comparison without offering a Matchups card. Search for an original code on a schedule-only game and check the replacement team and one-microsecond kickoff change. Confirm Close and Escape restore focus, including when the weekly file crosses 24 hours with the dialog open.

After rendering, change the original or weekly teams, duplicate an ID, change the weekly timestamp or remove the roster. A stale button must not open a comparison. A revised board-only card and an unresolved opponent must never offer a weekly comparison. Repeat the later schedule tests and check the filtered table and dialogs with axe-core at 360, 768 and 1280 pixels.

## Expiring matchup context

Run `python tests/context_browser.py` with Playwright and Chromium. The suite builds a temporary synthetic review and advances the browser clock. It checks six-hour wind and 24-hour injury boundaries, the seven-day kickoff limit, kickoff itself, unknown reports, missing teams, zero values and independent source ages. Verify keyboard focus when the table disappears and preservation of draft text, selection and estimated probability. No provider files are needed.

## Weekly-only navigation

Run the coverage tests and `python tests/context_browser.py`. Synthetic cases include the seven-day endpoint, ambiguous and missing team keys, conflicting IDs, a weekly-only date, lookup by code, an empty board and an elapsed start. Check that the schedule-only card has no estimate editor or game context, both team histories have distinct accessible names, and navigation leaves the notebook unchanged. Compare existing normalized fields with the previous revision using identical source files and build clock.

## Missing matchup explanations

Use the coverage suite for kickoff and team mismatches, missing keys, ambiguous mappings, duplicate team identities, missing ratings and older copies of a board ID. Check the mixed college case with numeric board IDs and a board-only game. In the season browser suite, filter the seven-day table to missing Matchups, check the displayed reason and weekly age, then restore all rows. The filter should be absent when every timed weekly start is available.

## Frozen report timing

Run the forward and coverage tests through unit discovery. Check source generation one second before kickoff, at kickoff and one second later. Check the six-hour warning at 21,599 and 21,600 seconds and verify that an ungraded row cannot dilute an adverse score. The season browser suite exercises team search, exact reason and status together, restores the full count and distinguishes a delayed score from a missing listing. Verify that keyboard filtering leaves the original scoring summary unchanged.

## Frozen grade comparisons

Run `python tests/weekly_browser.py /path/to/private-review.html` for synthetic grade changes, including a withdrawal offset by a new grade, a winner reversal, a tie, reordered rows and an unchanged winner. Check that malformed IDs, wrong cohorts, altered counts and unsupported dispositions fail without retaining earlier rows. In both leagues, compare two current builds in Performance, then select the current file itself and confirm rejection. The normalized league data must remain unchanged after each selection.

## Pending file age across frozen reviews

Run the weekly Chromium suite. With no grade changes, compare pending games on either side of 24 hours at kickoff. Include an update one microsecond short, an update exactly at the limit, a rollback and an unchanged timestamp. Intersect the age and timestamp filters with an exact event search. Verify the empty count, expanded UTC details, keyboard navigation and unchanged notes and grades. Exclude moved weeks, revised teams, missing listings and kickoffs at the current build. An invalid weekly timestamp must clear prior results. A compatible review without an inventory should retain the ordinary grade comparison.

Choose **Review current forecast** by keyboard with a conflicting audit query and status. Check that ID 1 opens alone even if ID 10 is present. Advance past the file age threshold and kickoff. Verify that the warnings update and the table retains focus. Change the audit search before returning. Check both sets of filters, original audit open state and focus on the originating button. Hide that game with a manual comparison search and check the fallback focus. Change a weekly opponent to invalidate a shortcut and replace the comparison while a visit is active.

For a private replay, independently match the frozen IDs, team order, weeks and kickoffs. Compare each kickoff with both file timestamps plus 24 hours. Verify the ordered rows, exact ID searches, unchanged counts as device time advances, focus and page width at 360, 768 and 1280 pixels. Open each pending forecast and return at each width. Check focus and restoration of any previously expanded unverified file evidence. Reject a same-build upload without leaving earlier results visible.

## Independent archive checks

Use unit discovery for absent weekly listings, overdue games, scoreless ties, partial and malformed results, equivalent kickoff offsets, changed teams, reconstruction and repeated college IDs. Run the season and weekly browser suites. Combine archive status with the reason and team filters in Data health and Performance. Check that an archive change alone affects the comparison count without changing grades. Earlier compatible files without this label must still compare. Replay the parent revision with the same files and clock and compare every normalized field after removing only the new archive labels.

## Notebook result review

Run the coverage tests and the context and research browser suites. Use synthetic estimates to check a moved start, reversed sides, no listing, a delayed weekly file with an archive score, a conflict, a tie and a cutoff exclusion. Filter by each result, then restore all rows. Verify that the keyboard focus, draft, saved notes and mean including the adverse grade survive filtering. For both football leagues check that outcomes and notebookChecks partition the weekly event IDs. Compare all previously existing fields against a parent build with identical inputs and clock.

Change both the kickoff and side order for a saved zero-percent estimate. Verify that the editor warns and starts blank. Check a manual note save and a navigation autosave against local storage. Reject an invalid percentage, then explicitly enter zero and confirm the new matchup and timestamp replace the prior ones.

## Backup conflict review

Run the context and research browser suites. Mix a new key, two conflicts and an equivalent entry across leagues. Check that additions plus retained entries equal the batch size, and matches plus conflicts equal the retained count. Test zero versus no estimate, equivalent time offsets, a missing estimate timestamp, a changed note and a reversed matchup. Switch conflicts by keyboard. Verify that local storage and the adverse personal grade retain the existing values. Reject a batch with a repeated key and ignore an import completed after leaving the notebook.

With storage writes blocked, import synthetic records with long names and escaped markup. Check the session warning, horizontal fit and accessibility of the expanded review. Download the notebook and compare its entries to the expected retained and added values.

## Large notebook backups

Run `python tests/notebook_browser.py` with the Chromium setup above. The synthetic suite exports 5,001 entries using the keyboard, downloads both parts, selects them in reverse order and compares all restored entries. Repeat the import and check for matches. Verify that an incomplete set, duplicate part number, different export ID, incorrect count and repeated key leave the notebook unchanged. Test multibyte notes at exactly 10 MiB and one byte over. The original single-file export and conflict checks remain in the research and context suites.

## Private refresh failure handling

Run `python -m unittest discover -s tests -p test_refresh.py` for offline synthetic failures. Check bounded retries on the same revision, immediate permanent errors, redacted diagnostics, a missing weekly blob within a batch, empty or duplicated week lists, input cleanup, rendering failure, a disk sync error, interruption and a competing writer. On POSIX, also check directory aliases, dangling destination links and owner-only report permissions.

For a private replay, compare the entire HTML against the parent using the same source files, source revisions and build clock. Verify that choosing an occupied filename aborts before collection. Test native Windows behavior separately.

## Weekly file coverage

Run the context browser suite at 360, 768 and 1280 pixels. The synthetic week zero spans both schedule windows and contains an untimed game. Check the 24-hour boundary and one millisecond later. Include a completed week, a board-only card, a withheld opponent and two kickoffs one microsecond apart across the cutoff. Use both shortcuts with Enter. Check the week and age filters after returning from Matchups and clear both lists. When the last kickoff behind a focused shortcut passes, focus must return to the inventory summary.

Check the earliest affected kickoff with the inventory closed. Advance past a kickoff while another file crosses 24 hours so the total stays constant. Check exact UTC times on opposite sides of the seven-day cutoff. Two games starting together in different weeks must share one line with both week numbers. Clear the line when its last kickoff passes.

Check the separate list of recent files to recheck. For each validated week, find the earliest future timed listing without a score across both windows. Show the week only when its update plus 24 hours is at or after the review clock and strictly before that kickoff. Include a kickoff exactly at 24 hours followed by one a microsecond later, an untimed game, a withheld opponent, equal deadlines and an invalid inventory count. Check the transition into observed older counts without reopening Data health.

Open the recheck for week zero by keyboard and verify the exact IDs in kickoff order. Include an unresolved opponent and separate the last start in the seven-day window from the first later start one microsecond away. Exclude untimed games and games exactly at the file deadline. Test Escape and Close. Move the clock past expiry with the dialog open and again with focus on the reminder. Check that the list retains elapsed rows, updates the upcoming count and returns focus to the inventory summary. Invalidate the inventory after rendering and check that the shortcut cannot open stale evidence.

For the advance notice, use two weeks with the same file deadline but different last starts at or before that deadline. Count only later timed games. At each of those earlier starts, check that exactly one week moves to the next-kickoff list and the older-file total stays unchanged. Test a direct jump past expiry, clock rollback and a dialog open across the transition. Verify that focus follows the same week or returns to the inventory summary after expiry. Wait for the previous dialog to leave the DOM before reopening.

For a private replay, independently group future timed starts by source week and original window. Recompute the list in deadline and week order directly from weekly timestamps at each simulated time. Check both UTC timestamps and separation from observed counts. Compare the earliest instant, simultaneous game count and affected weeks against both summaries. Use the file timestamp and simulated device times to compare the inventory total, each count and the exact IDs reached through every visible shortcut. Check for horizontal page overflow, changes to notes or storage, and accessibility violations with the inventory open.

Run coverage unit tests and the season browser suite. Synthetic fixtures include an unreadable extra file, a padded duplicate name, a number gap, a missing required file, an untimed week and a next start beyond seven days. Verify the exact 24-hour file age boundary and one millisecond later. Check that week totals reconcile to the season and each review button count equals that week's unresolved result rows. Activate with Enter, check focus and combine the week with another filter before restoring all rows. Compare normalized football fields with the parent at the same build time, excluding only audit.inventory.

## Changes in weekly coverage

Run the weekly browser suite at all three widths. Include a missing first and last week, week zero, a game moved into a new week, a replacement that leaves the weekly count unchanged and a vanished verified tie. Check both week filters for the move and clear the filter to verify the unique total. Test a file timestamp moving backward without game changes, reordered entries, missing inventory, duplicate week numbers, inconsistent counts and invalid timestamps. Failed imports must clear both tables and the filter. Compare compatible private builds and verify that choosing the current file itself fails without changing the league data.

## Score delays between builds

In the weekly browser suite, check an exact six-hour delay and one microsecond short, a pending kickoff time, unchanged and newer weekly timestamps, a reschedule, a verified tie, an unverified score, a withdrawal and listings entering or leaving the comparison. Filter by keyboard and confirm that events crossing six hours alone leave the source change count unchanged. Test a file without weekly timestamps and reject inconsistent season or week delay totals. Check that failed imports leave no stale comparison and the frozen panel retains the earlier review date.

## Verified football game logs

Run the coverage unit tests and context browser suite. Include a verified scoreless tie, a shutout loss, a conflicting final, a missing score and ambiguous, unsupported or unresolved teams. Check both opponents' perspectives. In Research lab, place two excluded starts on opposite sides of Eastern midnight. Raising the minimum score to remove all visible results must leave the exclusion count intact. Recent results should count all mapped exclusions before taking five games.

Replay the same inputs at the same build time. Check that each retained team log row matches a verified outcome in the correct orientation. For the transition from unverifiedStarts, compare each team’s prior kickoff list against the mapped unverified finals, including duplicate times. Remove only unverifiedStarts from the parent and pair from each new gap row before comparing all other fields. Confirm that basketball logs have no football archive language.

## Team result gaps

Run the coverage unit and context browser suites with simultaneous kickoffs, an unresolved copy, similar names and both weekly result states. In Research lab expand each team with Enter. Check that a missing score appears separately from excluded finals and a date change removes only later starts. Confirm that the same gap reasons appear in Recent results. In Data health combine a mixed-case name search with a reason, search an unresolved code and confirm that markup renders as inert text. Check the scrollable tables at all three widths.

## Archive checks for overdue games

Run the weekly Chromium suite in both leagues. Pair a game crossing six hours with persistent delays, a moved game and a recovered weekly score. Check recorded and missing archive scores, a reconstructed entry, legacy reviews and invalid labels. Combine timestamp, timing, archive and exact ID filters. Use Enter to reach the archive filter when the others match. Confirm that newly overdue games show only the current archive label and that an archive score alone leaves weekly verification unchanged.

In a private replay, compare the actual overdue ID against both source files. Simulate a recorded archive score by changing only the status labels in a disposable copy. Check that the same ID is still overdue with zero verification gains. Check accessibility, offline behavior, storage, data and overflow at all three widths.

## Weekly score withdrawals

In both football leagues, remove verified and unverified finals while keeping a persistent delay and a revised kickoff. Check earlier exclusions against shuffled gap rows, invalid text and legacy rows without IDs. Combine withdrawal reason, file timing, archive status and event lookup. Confirm that only the current review supplies evidence links.

In a private replay, simulate an earlier unverified final in memory. Compare with a current overdue weekly file generated before kickoff. Check the timestamp warning, original exclusion, current gap dialog, keyboard return and unchanged frozen metrics. Compare identical inputs as a control.

## Late unverified finals

Run the weekly browser suite in both leagues. Compare overdue listings with late finals excluded for missing archive scores, conflicting scores, absent entries and reconstructed records. Include a one-microsecond kickoff change, a continuing delay, shuffled gaps, unsupported reason text and legacy metadata. Check exact ID navigation, earlier and current timestamps, gap dialog focus and unchanged verification totals.

For private replay, supply a synthetic final and a post-kickoff weekly timestamp in memory while leaving the original archive unchanged. Confirm the delay clears with no grade, no notebook outcome and identical frozen metrics. Check the exclusion and earlier evidence against the source files. Verify keyboard return, accessibility, viewport overflow, offline behavior and unchanged data, notes and storage at all three widths.

## Archive status changes between private reviews

Run the weekly browser suite at all three widths. Test simultaneous kickoffs and reversed input order with no weekly changes. Check gains, losses and other status changes, an unchanged unverified final and a verified tie. Exercise keyboard filtering, independent weekly totals, a legacy file without the index and changes to week, kickoff or team. Reject inconsistent clocks, delay flags, unsupported labels, missing event checks and truncated, duplicated or conflicting gap rows. Ensure the comparison clears without executing markup or mutating the current data.

Independently compare the intersection of eligible weekly IDs for both leagues on the same listings. Check every displayed ID, both archive labels and the total against the private indexes. Keep both files outside the repository.

## Pending football kickoffs

Use the coverage tests to exercise explicit pending flags, NFL TBD and TBA markers, future and elapsed placeholders, a conflicting timed board row, invalid flags, missing unflagged starts and attempts to report finals without a kickoff. Verify that no timed matchup, seven-day start or overdue row is created.

The season browser suite checks both direct expansion and keyboard navigation from week zero, team name and event ID filters, unresolved teams, inert markup and the file age boundary. Verify the empty search state and changing weeks after a search. In the weekly browser suite check a newly supplied kickoff, a removed kickoff and a rescheduled time. Reject mismatched week or season totals while retaining older reviews that omit the totals.

## College opponent changes

Run the weekly browser suite. Fill either side, both slots or one of two pending slots and reverse the change. Check missing keys, missing earlier key metadata, week zero, unchanged timestamps and exact ID focus. Keep a conflicting named side, side swap, missing or repeated codes, changed week, unknown kickoff and a one-microsecond move under ordinary revisions. A newly verified result must retain the revised listing warning. Confirm that reloading identical schedules clears the listing filter.

For private replay, derive the pending sides directly from weekly files. Simulate team code changes in copies and compare exact IDs in both directions. Keep the original build clock and coverage window together for each review. Check accessibility, storage, notes, offline behavior and viewport overflow at all three widths.

## Later weekly file comparison

Run the weekly browser suite for both football leagues. Test a start at 168 hours and one microsecond later. Pair exact 24-hour files with stale files in both directions. Check newer files that remain stale, unchanged files aging across the threshold, reversed timestamps, simultaneous starts, week zero and multiple games per week. Verify exclusions for missing times, revised matchups, unresolved teams and missing earlier listings. Check event lookup, keyboard focus, empty filters and unchanged data, notes and storage.

For private replay, compute eligible IDs and stale weeks directly from weekly sources. Compare the full and filtered ID order in both leagues. Check accessibility, requests and overflow at all three widths. Compare normalized leagues with the parent at the same build time.

## Later football schedule

Run the season browser suite at all three widths. Check the exact seven-day endpoint, one microsecond later, week zero, untimed games, simultaneous starts in reversed input order, unmapped teams and starts either side of Eastern midnight. Carry a search from an empty Matchups view by keyboard. Combine date, week and ID filters and verify the week shortcut clears conflicting filters. Advance the clock and check that elapsed labels and file ages update without changing membership or underlying data.

Combine weekly file age with the moving seven-day cutoff. Include two games from one old file, an unmapped opponent and a different file exactly 24 hours old. Confirm the approaching-game alert counts both old starts even when search hides one. Advance one millisecond while comparing histories and check focus on the age filter after Escape. Repeat with the table itself focused. Confirm that timing changes still return focus to the timing filter. Check keyboard reset and both the week and approaching-game shortcuts.

In `tests/context_browser.py`, the synthetic later schedule places one game at the cutoff and another one microsecond beyond it. Check team reversal, a one-microsecond kickoff change, an unresolved opponent and an unrelated event. Combine the frozen selection with week zero, Eastern date, search, file age and timing. Advance the clock through the 24-hour threshold and check that the frozen counts stay fixed. Verify keyboard return from history, clearing and week shortcuts. Duplicate IDs, an inconsistent weekly timestamp or a missing roster must leave the games browsable without frozen labels.

For revised later games, search by original code and change reason. Open both comparisons with Enter and check away-first team order, exact UTC kickoffs, week zero and the ungraded explanation. Only revised games with resolved teams should offer the comparison. Close with Escape and the Close button. Verify focus returns to the trigger, or to the age filter if the row has aged out. After rendering, substitute a different event ID, change either team or kickoff, alter file timestamps together or separately, duplicate a listing and remove the roster. Each case must prevent opening stale evidence. Check the expanded panel and both dialogs with axe-core at all three widths.

For each later group in the private review, independently compare ordered IDs against the original roster by exact kickoff and ordered team codes. Repeat with each weekly age filter and simulate later review dates for all three kickoff filters. Check focus, unchanged local storage, mobile overflow and accessibility in the open panel.

For a private replay, compute the cutoff independently from the build time plus 168 hours. Check every displayed event ID, order, week and Eastern date count. Verify that a league without later starts has neither a shortcut nor an empty panel. Compare all normalized football fields against the parent using the same inputs and clock.

## Verified football meetings

Run the season and context browser suites. Open the comparison from a filtered later game with Enter. Check losses, ties, missing histories, older meetings outside the recent sample, disputed results, stale files and elapsed starts. Close with Escape and the Close button. Verify focus, filters, notes and underlying data survive. Missing or duplicate identities and changed kickoffs must prevent comparison.

In Research lab, reverse the teams and verify that score columns follow the selected order. Check the inclusive Eastern date and minimum score boundaries, a single team and an empty sample. In a private review, match each eligible later game to its team logs and compare meeting scores in order without exporting them.

## Nearby weekly starts

Run the coverage unit tests and the context and season browser suites. Test reversed input order, equal starts, a one-microsecond difference, ambiguous identities, pending times, week zero, unverified finals, missing earlier or later games and board-only games. Expand by keyboard. Check for inert markup, file ages crossing 24 hours, elapsed starts, intact draft notes and preserved later-listing filters.

For private replay, independently search all mapped weekly rows for each team's nearest strictly earlier and later timestamps. Compare IDs and opponents, including ties, across matched, schedule-only and later games. Check narrow screens, fresh and stale labels and the unavailable state. Compare all previous normalized fields to the parent with identical inputs and clock after removing only the new adjacent field.

## Seven-day coverage filters

Use the coverage unit tests and season browser suite. Start from an empty Matchups search and open the audit by keyboard. Check simultaneous kickoffs with different IDs, names containing markup, a mapping with a different kickoff, board-only abbreviations, an Eastern midnight boundary and a date outside the window. Combine missing-only and board status filters, then clear all filters and verify focus. Ensure the first two columns fit at 360 pixels, the weekly denominator stays fixed and age labels remain attached to the correct games.

Run the context suite with a shuffled frozen roster. Check identical kickoffs with overlapping IDs, reversed teams on a withheld listing, a schedule-only game shifted by one microsecond, unresolved teams and a board-only game whose display names differ from its codes. Combine the frozen filter with the other filters. Return from a game, let the file age out, then clear the selection. Invalid roster or schedule IDs and mismatched team codes must remove classifications while leaving the schedule usable.

In a private replay, independently match the ordered start IDs, team codes and kickoffs to the frozen sources. Check the full option counts and every filtered ID at all three widths. Open a game from each group where available and verify return focus, search, age, board status and frozen selection. Check that notes, storage and normalized data are unchanged.

In a private build, compare the visible event IDs with independent name, code, ID and status lookups across both football leagues. Replay the parent at the same clock, stripping only the added audit IDs and new code fields before comparing the normalized data.

## College postseason placeholders and frozen weekly evidence

Use the coverage tests for one and two pending opponents, an unknown kickoff, conflicting board teams, duplicate real names, inconsistent placeholder fields and attempted scores. Confirm the full indexed week survives and placeholders have no matchup, history or grade.

Run the weekly browser suite. Reject a scored college placeholder, contradictory archive labels, a report time differing by one microsecond and conflicting timestamps within a legacy week. Accept consistent older reviews without inventory and distinguish a moved matchup's archive evidence. Add and remove an ungraded weekly listing and verify that neither operation changes the grade totals.

For private replay, compare the parent with the earlier college index against the current review. Check each frozen ID, ordered team codes and kickoff. Confirm that new pending listings change coverage without creating a grade. Verify that selecting the current file clears both comparison views and that neither import changes stored research.

## Football event tracing

Run the forward unit tests, context, season and weekly browser suites. Test home and away shutouts, a scoreless tie, missing verification, moved teams and invalid report clocks. Compare an older review without outcome labels. Reject contradictory labels and clear stale comparisons. Search by event ID and intersect outcome and status filters. Verify adverse grades remain in the full scores and that expanded calibration and score regions have unique accessible names.

Open simultaneous games by keyboard from the seven-day audit, including matched, schedule-only and board-only cards. Reject duplicate IDs, hidden rows, different kickoff times and reversed codes. Return to the same row and filters. Verify that an invalid estimate blocks navigation and a valid note saves against the selected game only.

For private verification, match the frozen roster to weekly files and unique, original archive entries by ID, ordered teams and kickoff. Require a report generated after kickoff and matching scores. Independently recompute paired Brier scores and log losses on non-tied verified games. Keep files and per-game evidence outside the repository.

## Weekly evidence for frozen games

Run the coverage, season and weekly suites. Use simultaneous games with matching teams and overlapping ID prefixes. Check overdue scores, missing archive scores, conflicting scores and a withdrawn grade. Confirm that moved games, absent listings, duplicate IDs and inconsistent clocks cannot open a gap. Verify that Escape and Close preserve filters, focus, grades and notes.

Compare earlier files with all gap IDs present and all absent. Reject a mixed collection, swapped evidence, duplicate IDs and non-string IDs. Check both weekly and frozen comparisons and verify that rejected files clear the prior output. For a private replay, confirm every gap against the weekly index and compare both league objects at one build time after removing only the added IDs.

## Changed frozen schedules

Run the forward, season and weekly suites. Test a reversed pairing, a replacement team, pending kickoff, week zero, a one-microsecond move and an absent listing. Search by changed team and reason. Open the comparison by keyboard, check file age and focus on return, and verify that duplicate IDs and inconsistent file times prevent linking.

Compare two successive moves with identical exclusion reasons. Check that a repeated file produces no changes, a withdrawal remains counted, and an outcome attributed to a different matchup invalidates the import. Test markup in team codes as inert text. Compare private builds at one clock to verify unchanged cohort data and grades.

## Football source update comparisons

Run the weekly Chromium suite with both NFL and college fixtures. Check an older board alongside newer weekly files, the reverse combination, ratings moving backward, an absent injury report and an advancing board that remains stale. Test exactly 24 hours and one microsecond over. Check the weekly report column for changed kickoffs without a newer file and moves between weeks. Missing legacy fields must not imply an update. Reject malformed times or times after the corresponding build and clear the previous view.

Compare two private files with the same inputs in each league. Match the displayed source times against the normalized timestamps. Check keyboard expansion, mobile scrolling and rejection of the current file. Confirm unchanged event counts, research notes and grades.

## Overlapping seven-day windows

Run the weekly Chromium suite. Use simultaneous kickoffs, reordered rows, an elapsed game, both window boundaries, one microsecond beyond the earlier endpoint and windows that just touch. Verify lost and gained matches, schedule-only changes, hidden reasons, a pending opponent and an excluded board-only card. Confirm zero weekly changes can coexist with board losses. Check the filter and keyboard expansion at all three widths.

Change a week, team or kickoff without changing the event ID. Exclude that event from the shared count. Test legacy IDs, missing or duplicate rows, mismatched cards, invalid file times, inconsistent counts and inert reason text. Failed comparisons must clear the previous output. Compare private builds using the same weekly inputs and verify game counts independently.

## College board-only transitions

Run the weekly browser suite. Compare simultaneous college games, one at the seven-day endpoint and one beyond it. Include an exact weekly match, the reverse transition, a new ID, reversed teams, a one-microsecond move, a placeholder and an untimed listing. Intersect week and change filters and check the count, inert markup and unchanged research state.

Reject conflicting card and audit codes, duplicate IDs across windows, invalid timestamps and board-only cards already present in the weekly index. Check that legacy reviews without coverage IDs still compare weekly changes. For private verification, hold the board fixed and replay a prior college index. Independently join added IDs to original cards and verify the order and kickoff. Check other weekly updates separately and confirm unchanged frozen grades.

## Unverified weekly changes

In the weekly browser suite, compare simultaneous events with similar IDs and shuffled gaps. Include a lost verification, an added score, new listings, a recovered result and an unchanged unverified game. Check the counts for all unverified changes and each reason. Combine filters to get an empty result. Use Enter on a reason and verify the current archive status and next check. Confirm that filters leave research and grades intact.

Check that imported explanations, unexpected markup and unconfirmed score values stay out of the table. Remove gap IDs to exercise the fallback. An invalid or unchanged comparison must clear the filter. For private replay, hold the board fixed and verify ambiguous IDs independently against archive membership.

## College team key changes

Run the coverage tests and weekly browser suite. Check both missing sides, a side switch, a partial restoration and a restoration with a verified result. Verify week zero, timestamp warnings, exact ID navigation and empty filter intersections. Exclude changed weeks, reversed teams, a one-microsecond kickoff shift, pending opponents and untimed games. Check legacy reviews without the index and reject malformed or contradictory indexes.

In private, compare every status with the weekly source. Simulate losses and restorations in a disposable earlier copy, hold scores and weekly timestamps fixed and check the exact IDs in each filter. Confirm no new verified results or changes to notes and storage.

Verify that two identical schedules can show persistent missing keys with zero weekly changes. Check one or both sides, partial restoration, a newly missing second side, a switch, repeated codes and missing times. Filter by shared side and file direction. Search by exact ID, follow a filtered link by keyboard and inspect both UTC file times. In a private replay compare the ID set with the raw weekly listings and check that legacy files clear the panel.

In the persistent key table, intersect current result with side, timestamp and exact ID. Check keyboard focus when the result filter hides a match. Include a verified score, a future start, the six-hour boundary and one microsecond before it. Reverse the gap order, supply an invalid reason and change a kickoff. Confirm missing current evidence stays unavailable even when the earlier review has it. Check that overdue file timing still works independently in its own table.

## Weekly verification changes

In the weekly browser suite, reconcile earlier verified IDs plus gains minus losses with the current total. Test a scoreless tie after an unverified final, a missing score, a new listing, missing and repeated team codes, reversed teams, a week move and a one-microsecond kickoff change. Check loss categories and distinguish corrections from differing scores on revised listings. Intersect filters, including an empty result, then confirm invalid and unchanged comparisons clear prior controls.

For a private replay, hold the board fixed and compare earlier weekly files. Check matching event IDs, ordered teams, kickoffs and scores directly against unique original archive entries. Check frozen listing changes separately from grades. Repeat with a different board revision while holding weekly files fixed.

## Earlier review and weekly file clocks

Run the weekly browser suite for both football leagues. Test kickoff, the six-hour boundary and instants one microsecond to either side. Confirm the three timing groups sum to Verified after no score. Exclude revised listings, unresolved opponents and previously unverified finals. Intersect with week, open Earlier review by keyboard and compare UTC timestamps. Repeat without an inventory and reject an inconsistent overdue count.

Compare frozen snapshots that straddle kickoff and six hours while the weekly source remains unchanged. Check both the direct transition from Pending to overdue and the later delay flag on an ungraded game. Confirm no grades change. For private replay, recompute timing from the source files and fixed review timestamps independently.

## Outstanding scores by weekly file time

Run the season browser suite for both football leagues. A single week-zero file spans starts exactly at kickoff and six hours earlier, plus one microsecond on either side of both boundaries. Check the four groups, combined post-kickoff count and separate unverified final. Open exact times by keyboard. Intersect all filters, then use the weekly shortcut to clear them. Check that grades and notes survive and the timing control disappears without overdue scores.

For a private replay, independently select timed games without a score at least six hours after kickoff at build time. Compare the IDs in each filter with the weekly files and confirm that the parent produces identical normalized data at the same clock time.

## Newly overdue games by file timing

Run the weekly Chromium suite in both football leagues. Compare unchanged games crossing six hours with newer files updated one microsecond before kickoff, at kickoff, one microsecond later and exactly six hours later. Check each filter, week zero, the count of still overdue games and the absence of changed events. Remove current timestamps and verify that the unknown group has no gap shortcut.

Use exact event search with a conflicting filter, then select the matching timing group. Open both UTC timestamps and follow the matching gap by keyboard. Escape must restore focus, event lookup and the timing selection. In a private replay, use the same source files on both sides of the six-hour threshold. Verify that elapsed time alone cannot change a grade or create a weekly event change.

## Persistent score delays

Run the weekly browser suite for both football leagues. Compare reordered games in week zero, simultaneous starts, a file advancing by one microsecond before kickoff, identical and older updates, an unresolved pairing and a kickoff revision. Check the parent count, individual IDs and exact UTC details by keyboard. Repeat without an earlier inventory and with zero listing changes. Reject a future file time and clear prior output.

Combine the timestamp direction with the current file timing. Test two kickoffs one microsecond apart in the same week with the update exactly at the earlier start. Confirm both timing labels before expanding the timestamps. Test a conflicting exact ID and restore the matching timing by keyboard. Keep the current timing available without the earlier timestamp. A missing current time must remain unknown.

Mix new and persistent delays with changed listings and verified results. Timing totals should count only unchanged overdue matchups, independently of search and reason. Clear timing to recover the other reasons. Check that an invalid upload removes both filters.

For a private replay, independently match unchanged unscored games in two historical weekly files at fixed review times. Compare each filter’s event IDs with the source intersection. Repeat with the same file in both reviews. Check keyboard expansion, narrow-screen layout and accessibility with timing details open.

## Changes without a newer weekly timestamp

Run the weekly browser suite with synthetic NFL and college schedules. Include an equal timestamp, a one-microsecond advance and rollback, week zero, a move between flagged weeks, a new and missing week, listing replacements, a verified tie, a score correction and an unverified score withdrawal. Exclude verification-only changes. Check keyboard filtering, opposite week and timestamp selections, verified gains, legacy inventories and clearing on failure.

For a private replay, compare two weekly revisions in both directions using controlled review times. Independently match event IDs and score availability. Verify the older file triggers the expected warnings only when read as the later review. Confirm grades and notes remain intact during each comparison.

## Frozen games in weekly changes

Run the weekly Chromium suite in both football leagues. Include simultaneous starts, overlapping IDs, reversed teams, a one-microsecond move, a week-only move, a missing listing, a newly listed tie and a lost verification. Check the ID counts and combine the frozen, timestamp and result filters. Open both evidence dialogs by keyboard, dismiss with Escape and verify focus and filter retention.

Check a missing or duplicated current roster, a conflicting imported roster, markup in an earlier team code, an unchanged comparison and an invalid import. Verify grades and notes remain intact. For a private replay, independently intersect changed IDs with the original slate after its cutoff and check ordered team codes and kickoff against the current files at each width.

## Searching frozen grade changes

Run the weekly browser suite at all three widths. Combine a withdrawal, a new grade and a reversed winner with unchanged total grades. Check both winning sides on a legacy review, a tie, a schedule revision and overlapping IDs. Intersect the type filter with text search and an exact ID. Check the empty state, summary retention, keyboard reset, focus after closing evidence, inert markup and rejection of raw score searches. Replacing the file with an invalid or unchanged review must clear stale controls.

For new grades, compare a shuffled earlier roster with a current review containing additions, a withdrawal and a reversed winner. Include a pending game at exactly kickoff, a pending game without a listing, a one-microsecond revision, a verified tie and both missing and unverified finals. Supply a misleading reason on an unverified final and check that the weekly record determines the label. Check the ordered IDs, outcome, search, group counts and totals. The season suite checks keyboard focus and exact ID retention after closing current grade evidence from **Earlier tie**.

For withdrawals, combine a missing listing, a one-microsecond schedule change, a missing weekly score with an archive gap, a verified tie, missing or ambiguous archive evidence, a confirmed disagreement and incomplete legacy evidence. Check the seven groups against exact IDs and prior winners. A reason from the imported file alone must never establish a current score conflict. Verify that a reversal is excluded from all groups and a comparison with no withdrawals omits the group menu. Check keyboard reset, literal reason search and return focus after opening a weekly gap under a reason filter.

For private replay, compare an earlier weekly index against the current one at controlled build times. Independently match the original schedule, a post-kickoff weekly result and a unique original archive score for each new grade. Verify every visible ID and winning side. Check pending additions separately and confirm the full summary and notebook remain intact.

## Personal estimate precision

Run the context, notebook and research Chromium suites. Test a one-microsecond schedule revision with identical teams, a zero-percent adverse estimate, equality at kickoff and estimates one nanosecond on either side. Check UTC day rollover, equivalent offsets, padded fractions, a valid leap day, an invalid calendar date, a missing zone, an invalid offset and excess precision.

Check manual note saving against local storage, exact UTC detail text, conflicts in the saved start and forecast time, and rejection of an invalid entry following a valid one. Confirm the saved notebook and full mean survive filtering and failed imports. Compare UTC conversions against an independent clock and replay both builds with identical inputs and review time.

## Offline score reminders and exact source ages

Run the context and season browser suites. Place the build a few microseconds ahead of the device. Test exact expiry and one microsecond beyond for the six-hour wind and 24-hour source limits. Check a kickoff just short of seven days and exactly seven days after the injury report. Confirm chronological order when a schedule-only game precedes a board game within the same millisecond.

Use a weekly score check exactly at build time, one microsecond later and one hour later. Check the next time, timer and page return updates, keyboard focus, inert team text and league switching. Unknown starts, unverified finals and a verified tie must stay out. Verify that the overdue count, notebook and source fields stay fixed. Compare a build immediately before the threshold with a new one at the threshold using identical inputs.

In the context suite, compare simultaneous six-hour reminders with distinct IDs, a team reversal and a one-microsecond kickoff change. Test exact, revised and outside-sample filters. Keep focus and the selection when a new reminder arrives. Roll the clock back and check focus on the next check time. A duplicate ID in either source must suppress classifications and retain all weekly reminders. A review without a frozen sample needs no filter.

For a private replay, derive the check time from each scoreless weekly kickoff plus six hours. Exclude checks already due at build time. Match the remaining games independently against the frozen source using ID, ordered teams and kickoff. Compare the IDs in chronological order as the clock advances and retreats. Verify that the build-time overdue count and all grades remain unchanged.

## Expiring coverage and upcoming weekly games

Run the context and season Chromium suites. Check expiry independently of the last original kickoff, even with an empty original window. Use a game exactly at the original endpoint, one microsecond beyond it, simultaneous starts at the moving seven-day boundary, an unmapped team and an unknown kickoff. Confirm each timed game leaves the upcoming selection at kickoff. Check the alert before filtering and combine timing with team search, week and Eastern date.

Use both keyboard shortcuts. Preserve the original coverage filters across expiry. Check focus after a history dialog's trigger leaves the selection and when the last visible row disappears. Confirm that the data, notebook and original denominators remain intact. Independently compare the visible event IDs with UTC calculations for both leagues at earlier and later device times.

## Weekly games entering a new window

Run the weekly Chromium suite. Compare the exact earlier endpoint, one microsecond later, the current endpoint and one microsecond beyond. Include a game already shown beyond the earlier audit, simultaneous games, windows that just touch, a pending time, placeholders and an unmapped team. Check that a changed week, kickoff, team order or new ID stays in ordinary weekly changes.

Filter each current coverage category and the combined unavailable group. Confirm keyboard expansion, literal markup, 24-hour equality and an older file one microsecond past the limit. Verify that a legacy audit leaves weekly comparison available and a bad upload clears stale rows. For a private replay, advance only the build clock, independently compare event IDs and coverage categories, and verify the weekly change count remains zero.

## Earlier starts and later evidence

Run the weekly Chromium suite at all three widths. Include a scoreless tie, a verified decision, an unverified score, simultaneous kickoffs, a missing ID, a week change, reversed teams and a one-microsecond revision. Check kickoff equality, the exact six-hour limit, one microsecond short of that limit and a start just after the newer build. Confirm that a revised matchup cannot display its score as evidence for the earlier game.

Check all filters and both combined groups, the weekly file timing details, legacy audit handling and cleanup after invalid input. Replay a pre-kickoff private snapshot against a later build. Check eligible IDs against both weekly sources and the original archive. For an exact frozen gap, use the keyboard to open and close the dialog and verify focus returns to the trigger.

## Earlier college board-only starts

Run the weekly Chromium suite. Check simultaneous starts, exact kickoff, a one-microsecond change, reversed teams, missing or pending opponents, an untimed listing, a verified tie, an unverified final and the exact six-hour delay boundary. Filter both match groups and every reason. Check that a different matchup cannot supply a score. Reject duplicate and oversized IDs, render team markup as text and clear stale comparisons.

Advance only the build clock for an earlier board-only game beyond the original audit. Confirm it can appear with zero weekly changes and that a later board card cannot establish a result. For private replay, hold the board fixed and substitute an older college index. Independently compare each eligible ID, ordered codes, kickoff and status against current weekly files at controlled build times.

## Upcoming college board changes

Run the weekly Chromium suite with both weekly indexes fixed. Check simultaneous kickoffs, distinct IDs, reversed teams, unresolved codes, a one-microsecond revision beyond seven days and an elapsed game rescheduled into the future. Verify all filters, timestamp directions, keyboard expansion, inert markup and cleanup after incompatible uploads.

For private replay, hold an earlier college index fixed and compare two board revisions. Independently derive changed IDs and reasons from the source cards. Check zero weekly changes and unchanged normalized data. Keep both reviews outside the repository.

When Node.js is available, unit discovery also syntax-checks the assembled season script using an empty synthetic snapshot. This catches conflicting declarations before browser testing.

## Exact event lookup across football comparisons

Run the weekly Chromium suite. Check IDs 1, 10 and 01, lowercase NFL IDs, pasted Event labels, markup, moved weeks and comparisons with zero weekly changes. Exercise all comparison tables, including persistent team keys. Combine ID lookup with week, frozen matchup, verification and follow-up filters. Check that totals stay fixed and a local filter leaves other tables’ open evidence intact.

Use Enter to reach a closed table or a filter hiding a match. Check dialog focus return, clearing the ID without resetting local filters, a replacement review and an invalid upload. For private replay, follow a known unresolved game across its scheduled kickoff and check displayed IDs against both weekly indexes and the original frozen evidence.

## Team history filter impact

Run the context and season browser suites. The synthetic history spans Eastern midnight. Through the cutoff, eight games include three losses and a total margin of −28. A minimum combined score of 10 removes one eight-point loss. The five most recent qualifying games have one loss and total margin +16. Check the reversed team perspective, a tie, a single result, an empty selection and an empty baseline. Keep unverified finals and overdue scores outside each comparison.

Expand the details by keyboard. Save filters, show all through the date and restore the saved selection. Verify focus, teams, date, head-to-head scope, unchanged source order and no viewport overflow. For private checks, independently recompute retained games, losses and mean margins from each league's normalized histories at a fixed cutoff. Compare the same inputs and build clock against the parent.

## Games left out by each history filter

Run the context and season browser suites. In the eight-game synthetic sample, verify the below-minimum loss and both older qualifying games, including the shutout loss. Reverse the teams and check the signed margins. Test repeated dates, inert opponent markup, ties, an empty selection, a date before the first game and a weekly gap. Use Enter to open each group and check focus and viewport width. Reset filters or increase the sample and confirm stale groups disappear.

For private replay, independently partition each normalized team history by date, minimum score and sample size. Compare every omitted row in order. When a pending or unverified game gains a grade, verify the frozen identity, weekly timestamp and unique original archive final before checking both comparison views.

## Archive matchup discrepancies

Run coverage unit tests and the season and weekly Chromium suites. Check the combined archive status and each subgroup, reversed teams, one microsecond in both directions, missing times, placeholder and malformed codes, inert markup, overdue games and older reviews without details. Combine the filter with week, file timing, reason and ID. Check the week shortcut clears filters. Open the archive details by keyboard in the gap table, the frozen gap dialog and the changed weekly final. Confirm that imported schedule details cannot replace current evidence.

For private replay, independently match each affected ID to the weekly file and exactly one original archive entry. Compare codes and exact UTC kickoffs in the expanded rows. Confirm no disputed score enters outcomes. Remove only archiveMatchup from gaps and compare all normalized data with the parent at the same build clock.

## Persistent archive conflicts

Run the weekly Chromium suite. Check a one-microsecond kickoff change, equivalent fractional representations, reversed team order, changes to both teams and timing, simultaneous starts and shuffled gap rows. Include legacy files without IDs or matchup details and a changed weekly identity. Verify an independent weekly score withdrawal, all reason filters, exact ID lookup, keyboard focus, inert team markup and cleanup after invalid input.

For private replay, compare the same archive at two build clocks, then omit the earlier schedule details to simulate an older file. Independently check weekly and original archive IDs, team codes and exact UTC kickoffs. Verify that unresolved scores remain hidden, archive status counts stay fixed and the normalized data matches the parent at the same clock.

## Archive week coverage for missing IDs

Run unit discovery and the season browser suite. Test week zero, absent files, duplicate identities, reconstructed and mixed files, mismatched headers, cross-week IDs and legacy rows. Check that No entry still includes all subsets and that overdue games retain weekly follow-up guidance. Confirm that a week difference alone does not change event verification.

For private replay, inventory filenames, headers and game weeks. Join all archive IDs to weekly listings across the season before checking individual week files. For each missing ID compare the label against the inventory, including disagreements. Remove only archiveWeek and compare normalized leagues with the parent at the same clock. Check the expanded result gaps with keyboard navigation, narrow screens and axe-core.

Run the weekly browser suite. In both weekly changes and persistent team keys, check absent, present, reconstructed and uncertain weeks. Include a game that appears only in persistent keys. Verify option counts, exact ID focus, week zero, shuffled gaps and empty intersections. Exclude overdue scores, mismatched reasons, other archive statuses and unrecognized week labels. Removing current week metadata must remove the group and preserve the broader filter.

In both leagues, use two unverified finals in week zero and one each in later weeks. Change only archive week states and verify affected game and week counts with zero weekly or event archive status changes. Exercise both directions of file and reconstruction changes, uncertainty, conflicting labels within one week, inert markup, legacy gaps without IDs, overdue scores and a one-microsecond kickoff revision. Test exact ID navigation with a conflicting filter. Compare unchanged files to clear old controls.

In the notebook elapsed-time test, simulate a suspended page by moving the system clock to the exact six-hour boundary without firing timers. Confirm the visible count changes only after the page resumes.

Test newly listed archive entries in both football leagues. Compare earlier week availability with missing results, invalid scores, conflicts and reconstructed records. Include a scoreless overdue listing and an unchanged gap. Exercise exact ID navigation, keyboard focus, malformed markup and legacy gaps without IDs. Confirm no new verification gains or changes to saved notes.

Reverse the archive comparison. Check earlier exclusion reasons and expand the current guidance for an absent, present, reconstructed or uncertain week. Mix additions and disappearances in one comparison. Include a conflicting file state in the same week, a kickoff moved by one microsecond and an older review without gap IDs. Verify that unavailable evidence cannot produce a specific reason or file recommendation. Check the coverage filter with exact ID lookup and keyboard navigation.

In the evaluation tests, put a valid archived game beside a game with a weekly final and an unusable archive result. Exercise absent, null and non-object result collections, malformed individual rows, oversized integers and invalid kickoff metadata. Only the valid game should enter either metric sample. Keep both weekly finals in the denominator.

## Archive week differences

Run unit discovery and the season browser suite. Include an exact ID and a similar ID, week zero, a unique verified event, duplicate archive entries spanning the expected and another week, reconstructed entries, malformed game weeks and conflicting headers. Confirm inert markup, keyboard navigation to uncertain gaps, removal of stale filters and unchanged data.

For private replay, independently group all archive occurrences by weekly ID. Compare the complete file list for each discrepancy and confirm duplicate exclusions. Remove only archiveWeekDifferences before comparing normalized leagues against the parent with identical inputs and clock. Check both expanded panels with axe-core.

## Duplicate archive schedules

Run unit discovery and the season browser suite. Include duplicates within one file and across files, similar IDs, reconstructed entries, reversed teams, unknown kickoffs, placeholder codes, invalid headers, microsecond differences and inert markup. Confirm that identical schedules remain excluded and that no result or forecast field enters the comparison.

Group archive entries independently by the league-specific ID and compare every repeated ID to the weekly listing. Check visible team order, exact UTC timestamps, keyboard access and axe-core in the expanded table. Remove only archiveDuplicates before comparing normalized data with the parent at the same clock.

When replacing a league with a partial weekly comparison fixture, detach the old schedule inventory first. Its age labels refer to the previous week indexes. Keep the comparison controls and exercise updateTimes explicitly so a fast test also covers the 30-second refresh. The season suite covers the complete inventory.

## Duplicate schedule links

Run the season browser suite. Filter ambiguous gaps and open Compare duplicates by keyboard. Cover IDs with a common prefix, shuffled groups, unverified finals, overdue starts, week zero, inert markup and one-microsecond discrepancies. Reject absent, repeated and inconsistent links or a verified weekly result. Close with Escape and the Close button. Check keyboard focus, including both levels of a nested weekly gap review, and preserve filters, notes and grades.

In the private replay, independently group archive occurrences by weekly ID and compare the rows with each dialog. Check team order, exact UTC kickoff, entry count, accessible name, keyboard scrolling and axe-core at all three widths. Compare normalized data with the same inputs and build clock at the parent revision.

## Large football result filters

Run the context and season Chromium suites. The 520-row synthetic case checks Eastern midnight, both daylight saving transitions, date-only cutoffs, equivalent filters, two different weeks with equal counts, no matches and full reset. Instrument the locale calls after initialization to catch formatter construction in the row loop. The season timing fixture keeps an expanded detail open when only search case or whitespace changes.

To profile locally, use the synthetic gaps in large_gap_filters at 360 pixels with a running device clock. Measure performance.now() around filterGaps plus a read of the result panel’s offsetHeight. Select week 2, reset to all weeks and repeat the unchanged selection. Discard the first cycle and take medians of five more. Alternate build order and use the same browser. These are local observations, without a hardware-specific pass threshold. Verify all week subsets, event order, kickoff labels, full reset and unchanged review data separately.

## Weekly team keys in result gaps

Run the coverage unit tests and the context browser suite. Check away, home and both missing keys, a pending opponent, a malformed key beside a missing one and a named team without a key beside a placeholder. Reuse a code that resolves in another week. Confirm a verified score still requires a resolved weekly pair and two distinct rated teams to enter notebook outcomes. Preserve archive verification and the original gap reason.

In the 56-game fixture, page through the missing-key subset, check side labels and counts, then combine week zero, timing, frozen matchup, team keys, archive status, reason and exact ID. Confirm that a zero-match selection clears by keyboard, the week shortcut resets the key filter, and reviews without flags omit the control.

In the context suite, open the week zero **Missing team keys** shortcut by keyboard after applying conflicting filters. Verify 52 affected games within the 56 reviewable games. Count both missing keys on one game only once. Check focus on Weekly team keys, the second range and return to the original shortcut after collapsing the inventory. Reopen with Space to reset the range. Confirm the ordinary Review button still shows all 56. Move one final to another week and flag it. Verify the singular label, separate week totals, updated return target and absence of shortcuts when the flags are removed.

For a private replay, independently identify named weekly sides with null or empty keys. Follow every inventory shortcut and compare exact event IDs by week and in Show all. Check keyboard return, the full-week Review count and the complementary selection. Confirm no affected event acquires a notebook outcome. Compare normalized league data at the same clock with the parent and investigate any changes beyond the new flags.

## Clear result filters

Run the context and season browser suites. In the 520-row synthetic review, use Tab from search and Space to clear an all-matching query. Verify that the active filter count changes and the table stays mounted. Clear a zero-match search and week with Enter, Tab to Result range, choose Show all, check all IDs in order and Tab to the table. In the overdue fixture, combine all five controls including week zero, then click Clear result filters. Verify the optional timing control, week shortcuts, comparison state, notebook and grades.

In a private replay, load an earlier compatible review in Data health for each football league. Check that an open weekly comparison and its results survive clearing a zero-match search. Verify keyboard focus, full counts, order and axe-core on the expanded result panel at all three widths.

## Football result ranges

Run the context and season suites. In the 520-game synthetic case, concatenate the eleven ranges and compare all IDs in order. Test exactly 50 matches, 51 with a single last row, a search for the final event from another range and a reset from the second range. Verify that EVENT_5 matches 31 games, Event EVENT_5 matches only one and an incompatible week hides that game. Check the active filter count, range announcement, keyboard focus and Show all. Repeat with private reviews outside the repository and compare the concatenated IDs with the original gap sequence.

For opening cost, use the 360-pixel synthetic case with a running clock. Mount a fresh collapsed result summary and read its height. Time opening the panel, calling filterGaps and reading the resulting table container’s offsetHeight together. Discard the first run and take the median of five more. Reverse build order and repeat in the same browser. Record the initial row count alongside local times.

## Exact lookup in the frozen forecast table

Run the season, weekly and context Chromium suites. Under Performance, compare the partial search 1 with Event 1 among revised schedules with overlapping IDs. Search for a replacement code with and without the prefix. Check the result gap dialog and focus return. In the outcome fixture, hide a tie with outcome, status, reason and archive filters. Compare the live status with an unknown ID, then clear filters by keyboard. Verify the retained query, Tab to the table, tie exclusion, unchanged aggregate scores and restored rows.

Verify that the overdue option disappears without flagged rows. When a weekly report lacks a score after six hours and another game lacks a listing, only the first belongs in the overdue subset. Keep both under Unverified. Use Space to clear the subset while searching for a different game and Enter to open its gap dialog.

For a private replay, look up every frozen ID in each league using the displayed Event label. Compare each visible row with its original text and position in the unfiltered list. Apply a conflicting outcome when available and clear it. Compare the complete ordered table, underlying league and notes after removing the search. Check the expanded panel with axe-core at all three widths.

## Weekly file timing on score reminders

Run the context browser suite at all three widths. In week zero, compare a file time with kickoffs one microsecond earlier, equal and one microsecond later. Check the displayed UTC values. Select a group with no reminders and keep keyboard focus as the first matching game becomes due. Compare the file age at exactly 24 hours and one millisecond later. Combine the timing filter with a conflicting ID and check that menu counts still cover all reminders. Return from Performance with both filters and the search intact.

Keep reminders available without a frozen roster. Hide timing and age labels for duplicate weekly IDs, mismatched inventory counts, updates after the review build and missing inventory. In a private replay, advance the device clock only and compare every due reminder with its own weekly file and listed kickoff. Check that grades, notes and storage stay unchanged.

## Search six-hour score reminders

Run the context browser suite at 360, 768 and 1280 pixels. Compare a partial search for 1 with an exact search for Event 1 when event 10 is also due. Check mixed case and whitespace, an ID hidden by the group, an absent ID and full group counts. Open Performance, change the audit search and return. Check the original reminder search, filter and button focus.

Search by either team code or the change description for a revised game. Clear the search by keyboard without changing the group. Keep focus in the search field as the clock adds and removes matching reminders. Test a weekly list without forecasts, inert markup and duplicate IDs. An invalid roster must keep its warning and allow searches of every weekly row.

## Compare revised schedules from a score reminder

Run the context browser suite at all three widths. Under **Revised matchup**, compare reversed teams and kickoffs one microsecond apart. Check week zero, exact UTC timestamps, the warning about grading and the absence of forecast links. Verify that an outside game and a review without weekly inventory have no shortcut.

Advance the clock while the dialog is open to add a reminder. Escape should restore focus to the replacement button in the same group. Check Close too. Roll back until no reminders remain and confirm focus returns to the next check. Change either the frozen or weekly team after rendering and verify that the stale comparison stays closed. Data, notes and storage must remain unchanged.

## Open a frozen forecast from a score reminder

Run the context browser suite at 360, 768 and 1280 pixels. With **Exact matchup** selected, focus the first shortcut and advance the clock until another check arrives. Open event 1 by keyboard and verify that event 10 stays out of the audit. Change the search, then return and check the original filter and button focus. Repeat from **All reminders** with a pending game.

Confirm that revised and outside reminders have no forecast shortcut. Change a weekly team after rendering and verify that the old button cannot open Performance. Roll the clock back during review and check focus on the filter when the selected event expires, then on the next check when all reminders expire. Verify unchanged data, notes and search state.

## Six-hour score checks in Performance

Run the context and season browser suites. In the synthetic review, select **Six-hour checks since build** before the first reminder. Advance to two checks a microsecond apart. Keep the first weekly timing detail open and focused. Test an exact ID hidden until the next check, a missing listing, a changed opponent, a previously overdue game and a weekly final without verification. Remove all pending forecasts and repeat with only unverified games eligible. Roll back the clock and reject duplicate weekly IDs.

For a private replay, independently match the original roster against weekly listings by event ID, ordered teams and exact kickoff. For each eligible scoreless game add six hours to kickoff in UTC and exclude checks already due at build time. Compare the filter count and full set of visible event IDs one millisecond before and exactly at every representable threshold. Check the audit with axe-core, roll the device clock behind the build and confirm the data, notes and storage remain unchanged.

## Pending forecast reminders

Run the forward unit tests and season Chromium suite. Check mixed grades, ties, pending and unverified rows at kickoff and one microsecond later. In the browser, start behind the build clock. Compare a missing listing, a weekly file exactly 24 hours old and one a microsecond older. Advance to a scheduled kickoff with an exact event search active. Check keyboard focus, overlapping reminders, clock rollback and unchanged notes and grades. Without pending games the current reminders and the advance option should be absent.

In the context Chromium suite, test **Pending · Recheck before kickoff** separately from the current warning total. Compare a kickoff at the 24-hour mark with one a microsecond later in the same week. Include a missing listing, a changed team and a revised time. With an exact event search active, advance past the first file’s threshold. Confirm that the next threshold changes and the game appears in the older group. Advance until the filtered table empties and verify keyboard focus. Roll back before the build and check that the original groups return. Reject duplicate weekly IDs, missing inventory and inconsistent file timestamps.

For a private replay, independently match original IDs, ordered teams and kickoff times to weekly files. At each clock, compare the ordered IDs in the advance list with pending games where the clock is at or before the file’s 24-hour mark and that mark precedes kickoff. Compare both UTC timestamps in each row. Verify that the current warning group stays disjoint.

Select each reminder separately. Let the kickoff group grow while every pending game already has a reminder. Confirm the visible rows and option counts change while the overall count stays fixed. Combine the status with a conflicting build reason and an exact ID search. Reset by keyboard and check that the search survives. Roll the clock back with the table focused and verify focus returns to the status control when no rows remain.

On a private replay, count each rendered disposition and compare with the audit totals. Report Pending directly from that count. Independently collect pending IDs needing rechecks at build time and after 12, 24, 48 and 168 hours. Compare the ordered union with the status filter at each clock. Confirm that both underlying leagues and notebook entries stay unchanged.

## Weekly timing in the frozen forecast table

Run the season Chromium suite. Check files one microsecond before and after kickoff, an equal instant in another offset, a missing listing, an invalid timestamp and both sides of the review build cutoff. Exclude revised schedules. Check option counts, expand the UTC timestamps by keyboard and combine the timing, overdue and archive filters with an exact ID search. Clearing filters should preserve the query and all underlying data.

For private replay, match each unverified ID, team order and kickoff to the frozen schedule, weekly listing and unique original archive entry when present. Confirm the weekly file time against the source. Check the ordered IDs, exact UTC labels and keyboard expansion at all three widths. Verify the filter is absent in a league with no unverified games.

## Compare weekly files across frozen reviews

Run the weekly Chromium suite. Compare identical unverified matchups with earlier audit rows in reverse order. Check one-microsecond advances and regressions, an exact kickoff timestamp and several games sharing one file. Expand each game by keyboard and verify both UTC times. Confirm timing alone leaves all game and grade change counts at zero.

Keep both weekly scores missing. Move one file from just before kickoff and one from kickoff to one microsecond after kickoff. Expect two advances past kickoff. A newer file still before kickoff, one landing at kickoff, a rollback to kickoff and two files already after kickoff must fall into separate groups. Combine the timing and direction filters, check the empty count, then restore the selection and confirm expanded details stay open. Exclude games with an unverified final in either review from these groups.

Reverse the earlier audit and vary archive labels independently of the file clocks. Check a newly recorded score, a missing legacy label and an ambiguous identity. Filter by current archive status, timestamp direction and file timing together. Confirm the visible count reaches zero and expanded details survive clearing filters. Test unverified finals without a timing selector. Reject unknown labels and clear all previous rows. Verify that archive labels alone never add a grade.

Exclude missing listings, week changes, placeholders, revised schedules and grade transitions. Reject a future clock and clear the previous results. Replay the same files across the six-hour threshold and check that the overdue change appears alongside an unchanged weekly timestamp. Confirm neither league data nor notebook entries change. Open a matching current gap by keyboard. Check that Escape returns focus to the button without clearing the timestamp filter. An earlier review alone must never supply a gap link.

## Unverified final transitions in Performance

Run the weekly browser suite. Reverse the earlier audit order and keep reasons identical. Check a newly reported final at an unchanged file time and a missing final in an older file. Confirm that a week reassignment stays outside these counts and a newly overdue missing score retains its own label.

Filter by each transition and search the earlier and current weekly statuses. Check that filtering leaves summary counts and notes intact. The timing list should distinguish persistent missing scores from persistent unverified finals even when no games changed. Confirm zero grade changes and unchanged source data.

## Weekly result warnings for frozen games

Run the weekly Chromium suite. Compare three verified corrections that preserve the winner with the same timestamp, a one-microsecond rollback and a one-microsecond advance. Expect three score differences, two timestamp warnings and zero frozen grade changes. Filter the two lists independently. Check each side label, the winner and the exact UTC file times. Replacing the comparison with an invalid file must clear both lists.

Test a changed tie, a week reassignment, an unchanged score and a winner reversal. None belongs in the list of score changes with the same winner. In the season suite, open current grade evidence from a score difference, then check keyboard focus and the selected timestamp filter after Escape. Legacy reviews without archive evidence must still support comparing verified weekly results without offering a grade dialog for an incomplete current record.

Cover final additions and removals with and without grade changes, a winner reversal and a change in verification alone. Exclude moved games, revised kickoffs even when identical across the two weekly files, missing listings and elapsed time alone. Check that warning filters operate independently of change searches and unverified game filters. Validate the source data and notebook are unchanged.

## Saved notebook search

Run the context and notebook Chromium suites. Verify overlapping IDs, mixed case, extra spaces, missing team names, inert markup and a note mentioning another team. Search for the full Event label and ID. Check the difference between a filtered entry and an ID saved only in another league or season. Clear each control by keyboard and verify that the other selection survives and focus returns to search.

Confirm an expanded note survives filtering. Check the draft, dirty flag, storage, notebook records and overall Brier score before navigating. Redraw the current board and then switch leagues to check retention and reset. After a multipart restore, find the final entry by exact ID and clear the search to recover all 5,001 rows.

In an isolated private replay, add synthetic notes in memory only. Match each football cohort ID to exactly one visible entry. Repeat with basketball samples and verify that the league data, storage and notes stay unchanged.

## Weekly evidence from the notebook

Run the context suite with upcoming estimates and notes. Check a kickoff at the 24-hour mark and another one microsecond later. Accept an equivalent offset. Exclude changed team order, unresolved teams, a missing pair, duplicate weekly IDs, an inconsistent file time and a one-nanosecond change to the saved start. Combine the schedule and result filters with exact event search. Advance the clock through the file deadline and kickoff, roll it back and confirm focus, open notes, draft text, storage and a graded loss remain intact.

Include a saved game whose file would still be recent at kickoff. At kickoff verify it enters **First six hours** without a pregame warning. Set two other kickoffs one microsecond later. Check the due count and next UTC check at the first six-hour boundary and once all three are due. Combine exact search with the reminder and result filters. Verify note-only entries, keyboard focus, unchanged build results, a retained graded loss and no new evidence buttons. Roll the clock back and confirm the original groups return.

Build a review during the first six hours after scheduled kickoff. Include weekly files generated before, exactly at and after kickoff without a result. Exclude conflicting file timing, existing gaps, games already six hours old at build and unverified finals from the first-six-hours group. Confirm the earliest check stays tied to kickoff to the microsecond. Leave Weekly evidence open across that check with the first-six-hours filter selected. Verify the build evidence stays visible and Escape returns to the filter. Switch to the due group, reopen the dialog and press Close. Check the visible return target, unsaved draft, dirty flag, notebook records, storage and grades after both paths.

Select **Overdue at build** at the exact six-hour boundary and combine it with result and exact ID search. Open weekly evidence by keyboard. Verify focus after Escape and keep the group fixed when the device clock advances or rolls back. Check a note without an estimate as the only overdue entry. Reject missing, duplicate or conflicting gap records and a reason inconsistent with the weekly timestamp. Confirm there is no next deadline for that group.

In a private replay, advance only the build clock to six hours after a scheduled start. Use temporary synthetic entries and compare overdue IDs with independently computed deadlines. Advance the device clock past later deadlines and roll it back. Ensure only the later checks move into **Score check due** and no grades change.

For private verification, use temporary synthetic entries for upcoming football listings with confirmed team mappings. Independently compute the pregame groups from weekly generation times and score checks from scheduled kickoffs. Compare every visible ID and count at build time, kickoff, just before and at the first score check, after all checks and on rollback. Check each UTC deadline and confirm a board redraw preserves same-league filters.

Run the context Chromium suite. Check a missing score exactly six hours after kickoff, another one microsecond short and an unverified final with a score conflict. Verify UTC timestamps, file age, follow-up text and return focus after Escape. Preserve the exact ID search, result filter, draft, notes and storage.

Accept an equivalent kickoff offset. Reject a one-nanosecond mismatch, an unresolved or reordered team pair, an estimate at kickoff, a note without a probability, duplicate weekly listings, duplicate gap rows, duplicate weeks and inconsistent evidence. Remove the underlying gap after rendering and verify that opening the stale button cannot show the previous evidence.

For a private replay, use synthetic estimates in memory. Compare every linked ID with the independent list of gaps having confirmed team mappings. Check representative dialogs against the weekly files and run accessibility checks at all three widths.

## Unverified finals in the notebook

Run the context suite at all three widths. Combine archive conflicts, missing entries, incomplete scores and reconstructed records. Select **All unverified finals** and compare the exact event IDs and individual reasons. Exclude a duplicate gap, an archive label inconsistent with its reason, notes without estimates, a cutoff-time estimate, a one-nanosecond schedule mismatch, an overdue game and a graded loss. The original reason filters must remain available.

Combine exact ID search with a schedule filter and check the recovery instructions. Open weekly evidence by keyboard, close it and check focus, the draft, storage and the existing loss. Advance the clock, redraw the board and then remove all gap evidence. Confirm the group disappears and the result filter returns to all entries.

For private checks, independently reconcile weekly team codes, kickoff and original archive entries. Use temporary synthetic estimates for every final with unique team mappings, including verified games. Compare the group IDs and reasons with the independently identified unverified subset. Inspect one dialog per reason and league at each width. Verify accessibility, focus, no external requests and unchanged totals.

## Saved and revised matchup comparison

Run the context Chromium suite. Use the Schedule changed filter and an exact ID to compare a result with reversed teams and a weekly listing with a new opponent. Include missing team or time information, equivalent offsets, a one-nanosecond change and estimates before, at and after the revised start. Confirm that an original cutoff exclusion and a graded loss have no comparison button.

Check both columns, escaped team text, the original zero-percent estimate and the absence of scores and note text. Use Escape and verify focus, filters, draft, storage, data and the overall Brier score. Remove the weekly check before opening an existing button and verify that it cannot display stale information.

For a private replay, create synthetic estimates in memory with reversed teams and later starts. Compare the set of available buttons with the expected result and weekly IDs. Inspect sample dialogs at 360, 768 and 1280 pixels.

For the saved schedule comparison, wait for the dialog element to leave the DOM after Escape before testing the stale button. A closed dialog can already be absent from the accessibility tree while its close handler is still pending.

## Current football grade evidence

In the season browser suite, check a home win and an away win by exact event ID and outcome. Confirm the week, team order and UTC timeline. A weekly update one microsecond after kickoff can qualify when the scores agree. An update at kickoff cannot. Check a late forecast, absent inventory, duplicate IDs, a revised kickoff, reversed teams, a tie, conflicting winner and missing confirmation. Invalidate the archive evidence after rendering and confirm the existing button cannot open a dialog.

Compare with a synthetic earlier file containing a different winner, a tie and a withdrawn grade. Only the current grades should offer evidence. Check Escape and Close, keyboard focus, filters and unchanged source data.

In a private replay, verify every eligible ID, original matchup, post-kickoff weekly final and unique matching archive score independently. Compare both leagues’ dialogs with the source timelines at 360, 768 and 1280 pixels. Check overflow, accessibility, offline requests and unchanged grades, notes and storage. Keep all replay inputs and generated files outside the checkout.

## Weekly updates inside both seven-day windows

Run the weekly browser suite for both leagues. Keep board coverage fixed and check the current build instant, one microsecond later, the inclusive earlier cutoff and one microsecond beyond. Test exact 24-hour ages, a stale week with multiple games, simultaneous kickoffs, changed listings, unresolved teams, absent audits and missing inventories. Combine age, timestamp direction, current coverage and exact ID. Use the keyboard to reach the filter hiding a match. Confirm entering games have separate filters and retain coverage when an earlier file time is missing.

In a private replay, independently compare weekly starts with board IDs, ordered codes and UTC kickoffs. Check displayed order and ages, unchanged grades, offline requests, storage, keyboard focus and accessibility at 360, 768 and 1280 pixels. Keep source files and reviews outside the repository.

## Frozen matchups in weekly freshness tables

Run the weekly browser suite for both leagues with zero listing changes. In each time window, include an exact match, a revision and a game outside the sample. Check a one-microsecond move, reversed teams, inert opponent markup, exactly 24 hours and an older file. Combine the frozen filter with age, direction and event lookup. Verify keyboard focus reaches the blocking control. Duplicate a current roster ID and then remove the roster. Neither case should let the uploaded file classify the games.

For private replay, verify both snapshot digests and independently join original IDs, ordered teams and kickoffs to weekly files. Check table order, each available membership filter, the stale subset and keyboard focus at all three widths. Compare the normalized leagues with the parent at the same build instant. Keep all real inputs and event-level checks outside the public repository.

## Frozen evidence for earlier starts

Run the weekly and season Chromium suites. Include simultaneous games, a tie, an overdue score, an excluded final, kickoff equality, a one-microsecond move, reversed teams, a week change, an unresolved opponent, an absent listing and an outside ID. Exercise weekly starts in both leagues and earlier college board cards. Keep the current game identical to the forecast while changing only the earlier schedule. Check that the earlier start offers no grade.

Combine event search and status filters. Follow the keyboard shortcut to a blocking filter and open grade evidence with Enter. Escape must restore focus. Move both the weekly and frozen kickoff after rendering and check that the stale button fails. Duplicate a roster ID and verify the weekly follow-up remains available.

For a private replay, simulate an earlier pregame schedule and check the resulting ID sets against independent weekly and original archive evidence. Check each dialog and return focus at 360, 768 and 1280 pixels. Use an unchanged-source control and keep real fixtures outside the checkout.

## Verified finals after a delay

Run the weekly and season browser suites. Include home and away wins, a tie, an unchanged timestamp, a one-microsecond kickoff revision, reversed college teams, an unrelated ID, incomplete evidence and a continuing delay. Distinguish disagreement between weekly schedules from disagreement with the frozen forecast. Check counts, exact ID lookup, earlier archive filtering, keyboard focus and the two weekly times. Invalidate the current roster after rendering and verify the grade button fails closed. Repeat without a current roster and without earlier archive labels.

In a private replay, verify grades independently against the original archive and weekly sources. Remove the graded weekly scores only in a simulated earlier review and retain their archive checks. Compare the recovered IDs, winners and evidence dialogs at all three widths. Repeat with unchanged inputs to check that actual pending and unverified games remain ungraded. Keep the simulated history outside the repository.

## Archive updates and weekly clocks after a delay

Run the weekly browser suite for both football leagues. Check that an archive score arriving first flags only a continuing delay with a known earlier archive status. Exclude changed schedules, newly overdue games and missing earlier checks. Intersect both archive filters with the weekly timestamp and verify the event lookup focuses a blocking filter.

For late finals, test equal clocks and a one-microsecond difference in either direction. Include a conflict, a tie and missing earlier file times. Check that Same and Older warn without changing the grade evidence. With a private pair of reviews, follow the gap to a matching weekly final, check the winner in the grade dialog and verify Escape returns focus. Keep all reviews outside the repository.

## Weekly finals missing from the archive

Use the season browser suite in both leagues. Include week zero, unordered gaps, an overdue game and a different exclusion in the same week. Verify the denominator, unavailable and conflicting file evidence, inert markup, exact subset after stale filters, keyboard focus in both directions and clearing the return button. Confirm no panel appears without qualifying finals.

For private replay, compare weekly final IDs against all archive files before grouping absent IDs by schedule week. Inspect file headers, cross-week IDs and reconstruction flags. Verify the exact set of games behind every shortcut, including at mobile width. Check the expanded summary and filtered results with axe-core. Keep all source material outside the checkout.

## Frozen evidence in the first six hours

In both football leagues run the season browser suite with a build one microsecond before a six-hour check, another game exactly six hours old, a game at kickoff and a reversed matchup. Filter by weekly file timing before, at and after kickoff. Combine with exact ID search. Check that a recorded archive score cannot provide a grade. Exercise Escape and Close as a reminder becomes due and the table changes. Move the device clock back and verify focus returns to the filter if the row disappears.

Reject missing checks, a mismatched archive label, a changed start, inconsistent gaps and an absent inventory. Change the reason after rendering to check that stale controls cannot open evidence. For private replay compare each displayed timestamp with the weekly file, kickoff and build. Check for external requests, page overflow and changes to the roster, notes or storage. Keep the review outside version control.

## Unverified games across frozen reviews

Run both season and weekly browser suites. Include unchanged games, a changed archive label, an unconfirmed final and a score crossing the six-hour threshold by one microsecond. Combine current result, weekly timestamp, file timing, archive and team or exact ID filters. Confirm the status names every blocking filter for a hidden exact ID. Check IDs outside the comparison, changed schedules and missing archive metadata. Open early evidence from both the changes table and the unverified list. Verify Escape restores focus and preserves the search.

For a private replay, compare two builds with unchanged evidence. Then advance only the simulated build clock to the six-hour threshold. Check that the same event opens the overdue dialog without changing grades. Check keyboard return, narrow layouts, local storage and scoped axe results. Keep private reviews outside version control.

## Weekly games before the score reminder

Run the context browser suite. At scheduled kickoff, check the early list even when the due count stays constant. At six hours, check that the game moves exactly once and a simultaneous new start replaces it. Include fractional kickoffs, unavailable files, inconsistent archive evidence, unverified finals, games already overdue at build and revised or absent frozen matchups. Verify keyboard focus as the last early game leaves, clock rollback, narrow layouts and unchanged grades and notes.

## Point forecast coverage

Run the evaluation unit tests and season browser suite. Test one entry at exactly 24 hours, a later equal margin, a changed margin, a flagged update and a row inside the final hour. At each selection, verify mismatches and invalid fields exclude only that stage without falling back. Include a tie and a disputed score. Check the two columns by keyboard, missing counter keys, zero coverage and a legacy review.

For a private replay, count confirmed finals from the weekly index. Select eligible live records independently by archive ID and cutoff. Check the three entry categories and both sets of exclusions. Compare the normalized parent and candidate reviews at a fixed time after removing only the new coverage counts. Keep records and private reviews outside the checkout.

## Weekly result preflight

Run the preflight and coverage unit tests. Exercise boolean and malformed college completion flags, interim scores, a tied zero score, incomplete NFL pairs, unknown kickoffs, duplicate manifest IDs and weekly files generated at or before kickoff. Verify the five counts sum to the event count. Check the CLI exit status on a recent week with an overdue start and confirm records stay out of both output streams.

For a private replay, independently count each weekly category and compare it with the season review at a fixed clock. Advance only the simulated clock to one microsecond before and exactly six hours after an unreported kickoff. Verify the overdue gap appears at the boundary with no new grade.

## Exact event lookup in result gaps

Run the context browser suite with simultaneous filters, week zero, an ID beyond the first range and overlapping ID prefixes. Confirm that Show this event clears only the blocking controls, keeps the exact query and focuses the table. Check consecutive empty results for a verified tie, early and future starts, unknown kickoff and absent ID. Cover a duplicate weekly ID, harmless markup, a fractional deadline and a device clock change.

In a private review, search all frozen IDs across both football leagues. Check weekly status independently of forecast grades. For an overdue game, hide it with multiple filters, restore it by keyboard and open its evidence. Verify focus after Escape and compare the review and notebook before and after.

## Withheld football starts

Use the synthetic cases in test_coverage.py and context_browser.py. Check that an upcoming board copy beyond seven days leaves the in-window weekly row withheld and carries only the two codes and kickoff. Combine the missing and withheld filters, search for reversed teams or a board-only code and expand the comparison with Enter. Check microseconds, earlier and later kickoffs, equal and unequal file times, weekly date filtering, focus after refresh and literal rendering of markup. Inconsistent inventory or weekly identity should hide the comparison. Confirm no game opens and notes, storage and review data stay unchanged.

## Season preflight

Run `python preflight.py NFL /path/to/season.json` or substitute `CFB`. Place indexed files under `weeks/<number>.json` beside the manifest. Append one week path to check only that file against the full index.

Expect a nonzero exit with counts for stale weeks, unresolved teams, unconfirmed times, overdue scores, unlisted files or internal gaps. Missing indexed files and invalid input must fail without totals or record details. Test unsorted weeks including zero, duplicate college IDs across weeks, boolean and fractional week numbers, missing files and a swapped week header. Check the 24-hour and seven-day endpoints and weekly updates one microsecond before and after an overdue kickoff. Compare the counts with an independent tally at the same clock.

## Archive filters on weekly score reminders

Run the context browser suite at all three widths. In the first six hours combine an exact event query with file timing and archive status. Test a recorded score, a missing score and an inconsistent update time. Cross the six-hour boundary as another kickoff enters the list. Verify the selected zero count, keyboard focus, search guidance and independent reminder totals. Remove the inventory and check that search still works without timing or archive filters.

In a private review, advance only the device clock from one millisecond before the check to the deadline. Follow an exact frozen game into Performance, return to reminders and verify the query, archive status and focus. Compare grades, notes and storage with their initial state.

## Missing football cards

In the context browser suite, use overlapping IDs on cards, withheld games, later listings, untimed games and result gaps. Check that clearing a date preserves the query. Use Enter on the shortcut and assert one visible match and focus in the destination search. Advance the device clock across the six-hour boundary before activation. Check verified ties, unknown IDs, duplicate weekly rows and inert markup.

In a private review, look up the entire frozen roster at all three widths. Verify each card against the review, check verified weekly finals separately from grades and follow unverified games to their own evidence. Compare the review, notes and storage before and after.

## Ambiguous source fields

Run the unit suite with synthetic repeated manifest counts, weekly completion flags, archive IDs, game IDs and scores. Check both preflight commands for nonzero exit, empty stdout and a redacted diagnostic. A rejected refresh must leave no new review.

Repeat with duplicate source and exclusion columns, missing headers, short and long records and an unterminated quote. Check that no event is verified. Confirm that a quoted multiline reason still excludes its forecast and an empty projection never selects an older forecast. Replay valid files at identical revisions and build time and compare the standalone reviews byte for byte.

## Football board exclusions

Check the synthetic schedule tests for a missing NFL listing, a later weekly date, a pending time, an accepted college board-only card and a withheld weekly start. Reconcile the full count with the excluded IDs while keeping weekly counts fixed. Verify elapsed copies and untimed board rows stay out.

Run the context browser suite at all three widths. Use the keyboard to open an exact exclusion from Matchups. Search by team code and reason, clear a zero count and check focus. Verify overlapping IDs, a microsecond difference, inert markup and a duplicate weekly row. Removing the exclusion list must leave ordinary weekly search intact. On a private replay, compare all future board IDs with the union of cards and exclusions, counting each ID once.

## Probability coverage by weekly final

Run the unit tests for ties, absent and conflicting archive results, missing, late and flagged freezes, reconstructed entries, wrong teams, mixed timestamps, equality at the freeze and invalid probabilities. Verify the archive exclusions still use the original categories. Check that verified exclusions plus scored games equal the verified total.

In the context browser suite, check a repeated archive ID, an absent entry and an overdue game without a final. Use the keyboard to open each final reason in Data health and return to the same button. Exercise inconsistent totals, repeated weekly IDs, no scored games and a review without the new field. In a private replay, compare normalized data at one clock, independently tally both leagues and confirm that each shortcut lists only the expected unverified finals.

## Frozen evidence groups

In the private season browser suite, exercise all four groups with synthetic events. Include an invalid score and a genuine disagreement, a reconstructed entry, a missing listing, an early score check and overdue games. Verify exact group membership and keyboard focus. Combine the group with reason, file timing and status. Clear filters and check that the search survives. Cross the six-hour deadline and verify the original review, notes and storage remain unchanged.

Remove the weekly inventory or notebook checks, repeat a gap, change a kickoff or supply contradictory reasons or labels. No partial grouping should remain. For a private replay compare each unresolved ID against the frozen schedule, weekly result and matching original archive entry without copying individual scores into the repository.

## File age in weekly result gaps

Run the context browser suite at all three widths. Check an update exactly 24 hours old, one a microsecond older, multiple games per file and a recent update before kickoff. Advance and rewind the device clock. Confirm that counts cover the full list and a valid range survives aging. With a hidden exact ID, use the keyboard to remove only the blocking filter. When the last matching game expires, check focus, the zero count and reset.

For a private replay, compare each gap timestamp with its original weekly file. Combine age with overdue status and exact frozen matchup. Confirm that moving the clock changes the visible age group without changing the source data, grades or notebook.

## Exact source timestamps

Run unit discovery with the synthetic preflight, coverage, evaluation and forward fixtures. Check the seven-day endpoint and prospective cutoff with extra zero padding, a one-microsecond difference and a nonzero digit beyond microseconds. Confirm equivalent offsets match, malformed offsets cannot verify scores and unrelated archive games remain eligible. Test malformed forecast minutes and a flagged entry with the optional UTC suffix.

Repeat a private build with the parent’s clock and inputs. Compare the entire HTML byte for byte and independently check the original identities, grades and outstanding evidence. Never publish either review.

## Forecast exclusion and origin checks

Run the evaluation fixtures with mistyped league labels, headers differing only by case or surrounding spaces, a later unknown source after an eligible live entry and a legitimate backfill. Verify that a valid exclusion for another league leaves the current league eligible. Check omitted and malformed flags separately for each league. Put a malformed flag in the last archive week and confirm that no earlier game was marked verified.

Replay both current and pinned inputs at the same instant as their respective parent builds. Compare complete HTML files and independently count reconstructed rows, flagged or late log rows, duplicate event identities and reconstructed archive exclusions. Keep source records and generated reviews outside Git.

## Advance weekly file and result checks

Run the synthetic preflight tests with a single week and a season. Check file age exactly 24 hours at kickoff and a microsecond later, the inclusive seven-day endpoint and a file already stale at check time. Confirm that the three early file timing counts sum to games awaiting a weekly final in the first six hours. Test equality and either side of five and six hours, college running scores, a valid final and unknown kickoff. Check that the advisory counts alone preserve successful exit status without printing game records.

In a private replay, independently compare generation time plus 24 hours with each upcoming kickoff. Add six hours to each recent start without a weekly final and count checks strictly after the build through one hour later. Compare the parent and new review at a fixed clock, retaining all original forecast identities and exclusions.

## Next-hour score checks in Data health

Run the synthetic early score checks in `tests/context_browser.py` at 360, 768 and 1280 pixels. Confirm that two simultaneous checks enter the one-hour window at exactly five elapsed hours while a third one microsecond later stays outside. Advance again, retaining focus and a zero-count selection. Combine archive, file timing and exact ID filters and confirm that a game reaching six hours moves to reminders. Check keyboard focus when the list empties and confirm that the review, notes and storage remain unchanged.

## Exact archive values · December 19, 2026

Run `python -m unittest discover -s tests -p test_evaluation.py`. Use raw synthetic JSON number tokens so the test writer cannot round the input. Check both leagues with fractions on either side of a whole score, tiny values near zero, the upper bound and exact integers in decimal or exponent notation. Verify that unrelated games still grade. Check that an out-of-range probability or missing probability group leaves the verified final and point sample intact. Reject a college ID written in exponent notation even when its numeric value is a valid ID.

Compare the complete private reviews from the parent and revised code at the same input revisions and clock. Independently reconcile the original cohort with the weekly and archive sources. Keep these files outside Git.

## Matchups source filters · December 19, 2026

Use the synthetic coverage navigation and exact event tests in `tests/context_browser.py`. Select each source by keyboard, verify counts exclude withheld games and combine the selection with date and exact ID. Confirm that clearing filters preserves the search and any compatible date or source. A blocked autosave must keep the prior selection, game and draft. Open a schedule-only card, follow its coverage link and return to the same event. Reverse its team codes and verify the exact link disappears. Confirm the notebook hides and resets the source control.

In a private review with weekly listings missing from the board, check every schedule-only card against the weekly ID, team order and kickoff. Confirm that estimate and forecast controls stay absent. Check the filters and filtered view with axe at 360, 768 and 1280 pixels and confirm the basketball boards hide the control.

## Board coverage beyond seven days · December 19, 2026

Run the synthetic frozen_later case in tests/context_browser.py. Open the list by keyboard and wait for its controls. Check each group and combine it with frozen status and search. A weekly start one microsecond past the endpoint must show both UTC times when the board lists it exactly at the endpoint. Check that exclusion text renders literally. Verify resets, stable counts during clock changes and continued weekly browsing after conflicting IDs, changed timestamps, reversed teams or missing exclusion data.

In a private review, compare each filtered set of IDs against the weekly schedules and all upcoming timed board entries. Check the expanded list with axe, confirm it fits each viewport and verify that browsing leaves notes and stored data unchanged.

## Board changes beyond seven days · December 20, 2026

The synthetic compare_later_board case in tests/weekly_browser.py swaps a lost and gained match while keeping the match count constant. Check all six status groups, keyboard focus, exact ID filtering and inert exclusion text. Exclude a revised opponent and a pending opponent. A game on the current seven-day endpoint should show earlier coverage in the entry table. A game one microsecond later stays in the later table. Corrupt the earlier codes, kickoff or exclusion list and confirm that weekly ages remain available without board comparisons.

For a private pair, check the later table against independently matched source IDs. Combine board and timestamp filters, check the expanded section with axe and confirm no page overflow, network requests or storage changes at all three widths.

## Distinct football team codes · December 20, 2026

Use the synthetic cases in tests/test_evaluation.py and tests/test_coverage.py. Match the kickoff, event ID, codes and scores in both sources, then supply a null, blank, placeholder or repeated code in both. Confirm no verification, board card, point sample or probability sample. Check that a valid neighboring result remains eligible, reconstructed entries retain their original exclusion and malformed weekly code types fail before mapping.

In tests/weekly_browser.py, filter changes by Unresolved team codes. Open the explanation using the keyboard and confirm the requested follow-up identifies the two codes without showing a score. Compare reviews built from identical inputs and clocks before and after the fix to check for changes to the frozen cohort.

## Overdue scores by week · December 20, 2026

Run overdue_weeks in tests/context_browser.py. Check week zero, oldest kickoff first, all four evidence groups and a score conflict with an invalid archive value. From the second page, use a weekly count to reset the range and review that group. Return by keyboard, combine evidence with file age, reveal a hidden exact event and clear the filters. Aging the file must leave the overdue total unchanged. Check that inconsistent weekly timestamps hide the shortcut without losing the gaps.

In a private review compare group membership against the weekly files and original archive entries by ID, kickoff, team order and score availability. Verify both leagues with axe and keyboard navigation in the expanded sections at 360, 768 and 1280 pixels.

## Football preflight team codes · December 20, 2026

Run the preflight, coverage and evaluation unit tests. Check the CLI exit status and aggregate output with a missing college abbreviation and a repeated NFL code. Check two pending sides at exactly seven days and one microsecond later. Confirm a missing abbreviation preserves the weekly start without creating a matchup or verifying a score. Check counts again at six hours and with a weekly final candidate.

For private checks, count unusable pairs independently from the weekly files. Compare the complete football HTML against the parent with the same sources and fixed UTC build time, including both frozen panels.

## Local season rechecks · December 20, 2026

Run `python -m unittest discover -s tests -p test_rechecks.py`. Check week zero, tied deadlines, microsecond ordering, unchanged default counts, simultaneous schedule and score warnings, the exact 24-hour and seven-day limits, an untimed game and a reported tie. Verify advisory success and review-required JSON output. A malformed later week must produce no partial report.

On a private season, independently group weekly games by file age at the check and kickoff, then count overdue games and those reaching six hours within the next hour. Compare every row and the four season totals. Compare private football HTML with the parent at a fixed clock.

## Point forecast numeric checks · December 20, 2026

Run `python -m unittest discover -s tests -p test_evaluation.py`. At each cutoff, test digit separators, non-ASCII digits, overflow and a nonzero value that converts to zero. Check signed decimals, exponents and explicit zero. With two paired games, one error of 1e200 and one zero, expect mean absolute error 5e199 and root mean square error 1e200 divided by the square root of two. Check tiny errors and an unrepresentable difference between two finite margins. Require finite JSON and unchanged independent probability eligibility.

Compare the complete private football HTML against the parent using the same source revisions and clock. Reconcile each cutoff against verified finals and compare the frozen roster and outcomes with the previous review.

## College completion status · December 20, 2026

Run the preflight, coverage, recheck and refresh suites. Set a synthetic game to completed while scheduled, in progress, postponed or canceled. Also test an unrecognized status, blank or non-string status, a final status with a false flag and a missing flag. Confirm that contradictory input cannot create a weekly result or print a partial season, single-week or recheck report. The fixed error must omit the supplied status.

With consistent fields, confirm a running score stays hidden and a completed game still needs valid scores and archive agreement. Retain coverage for omitted status. Compare all current college completion flags with their statuses and compare both football reviews against the parent at the same clock.

## Comparing overdue games · December 20, 2026

Run `python -m unittest discover -s tests -p test_rechecks.py`. Check both leagues at the previous six-hour boundary. Include a moved week, replaced ID, reversed teams, omitted code, equivalent UTC offset, one-microsecond change, scoreless tie and unchanged or regressing file times. Confirm each original gap appears once and the current queue is identical without comparison.

Run the CLI with a future check time, an earlier check predating a file, a different season and a malformed last week. Require no partial output or input details. On two private snapshots, independently compare previous gaps against all listed current games. Check the original cohort and archive scores separately and compare normalized football output against the parent at a fixed clock.

## Seven-day schedule comparison · December 20, 2026

Run `python -m unittest discover -s tests -p test_rechecks.py`. Exercise all four file age transitions, including a newer file already stale and a timestamp regression within 24 hours. Check both seven-day boundaries, exact kickoff, equivalent UTC offsets, different week numbers, reversed teams, a changed microsecond, unknown times, missing codes and a replacement ID with equal totals. Confirm CLI warnings omit source details and the default queue stays unchanged.

On private snapshots independently count both windows and stale starts. Reconcile each shared age group with its file timestamp directions. Verify frozen identities, result evidence and board coverage separately. Compare normalized football output at a fixed clock against the parent.

## Weekly final comparison · December 20, 2026

Run `python -m unittest discover -s tests -p test_rechecks.py`. Offset one withdrawal with one addition. Check scoreless and revised ties, both transitions between tie and decisive score, a different winner and a changed score with the same winner. Check a moved week, changed ID, reversed sides, missing abbreviation, offset-equivalent kickoff and a one-microsecond change. Require the original and current counts to reconcile independently.

Check CLI exit status for unchanged scores, timestamp regression and an in-progress college game replacing a final before six hours. Confirm an empty recheck queue cannot suppress a warning and no team, ID, score or path appears. On private inputs, independently compare every earlier weekly score with the new snapshot. Verify frozen results separately against original archive entries and compare normalized football output with the parent at a fixed clock.

## Retrospective football keys and replay · December 20, 2026

Run `python -m unittest discover -s tests -p test_evaluation.py`. At both cutoffs supply an earlier valid row followed by a malformed key. Check both leagues, season spelling, padding, embedded newlines, non-ASCII characters, week zero and college punctuation. Confirm excluded rows retain their counts. A later archive with a mismatched season, conflicting embedded ID or repeated board key must fail before any verification. Change the file between reads and require rejection even if only the score changes.

Independently check source keys and compare both normalized football reviews with the parent using the same revisions and clock. Reconcile frozen identities, archive agreement, pending counts, seven-day board coverage and weekly file ages separately.

## Score reminders from kickoff · December 20, 2026

Run `python -m unittest discover -s tests -p test_rechecks.py`. Check an NFL start just before kickoff, at kickoff, at five and six hours and one microsecond before each boundary. Confirm a weekly tie removes the reminder. Include simultaneous college starts and one a microsecond later, a file deadline competing with the score check, a running score replacing a final and an early-only advisory CLI run. Reconcile all timing groups with season totals and check the default report remains unchanged.

On private weekly files, independently group unscored starts by week and exact kickoff. Compare earliest check, number due together and file timing. Confirm normalized football output still matches the parent at a fixed clock.

## Earlier unscored starts · December 20, 2026

Run `python -m unittest discover -s tests -p test_rechecks.py`. Compare two seasons at kickoff and six hours with microsecond offsets on both sides. Reconcile the original week totals, including week zero and a moved game. Test a replaced ID with unchanged total, reversed teams, absent code, changed time, equivalent offset, running score, scoreless tie and unchanged or regressing timestamps. Check CLI warnings and absence of input details.

For private inputs independently group games still awaiting scores at the earlier check. Compare IDs, ordered teams, kickoffs and file timestamps against the new weekly sources. Confirm both football reviews match the parent at the same clock and verify the original cohort separately.

## Football board labels · December 20, 2026

Run `python -m unittest discover -s tests -p test_coverage.py`. Exercise nested school names on both sides, exact and partial words, mascot suffixes, repeated whitespace, missing or nontext labels and a longer weekly name outside the ratings. Reverse the input order and include a conflicting board-only game. Check the weekly denominator, conflict reason, valid cards and weekly fallback independently. Never expose the rejected label.

On private sources, independently remove trailing words until each displayed board label matches a rated name. Compare that name with the card. Reconcile board absences with weekly listings, compare normalized reviews with the parent at a fixed clock and check the frozen cohort separately.

## Football coverage summary · December 20, 2026

Run the coverage and refresh suites. Exercise a mixed seven-day window, week zero, both 24-hour boundaries, an empty window, board-only and hidden entries, untimed games, exact kickoff, the six-hour threshold and an unverified weekly final. Check archive-only counts as a subset. Verify the summary contains no source records and a failed save emits no summary.

Run `python season.py /path/to/inputs /path/to/new-review.html --coverage` outside the public output tree. Count visible weekly fallbacks and board matches by week independently. With a fixed build clock and identical inputs, compare the HTML byte for byte with the parent.

## Football board identity and kickoff precedence · December 20, 2026

Run the coverage, preflight and evaluation suites. Try placeholder IDs, non-ASCII digits, oversized IDs, booleans, decimals and invalid kickoff values. Verify that an invalid supplied ID stops even an elapsed or untimed row. Check integer and string duplicates, leading zeroes, null and omitted times, and both orders of elapsed and undated copies with and without an upcoming row. Check the hidden reason, undated count and weekly fallback.

Replay valid private football inputs against the parent at the same clock. Compare normalized leagues and rendered HTML, then independently reconcile the seven-day weekly starts and frozen cohort against board and archive evidence. Keep inputs and HTML outside the repository.

## Football result coverage at save time · December 20, 2026

Run the coverage, forward and refresh suites. Check simultaneous six-hour deadlines, a one-microsecond offset, the exact threshold and the next group after it. Separate overdue games from weekly finals missing corroboration. Exercise all four archive week states, reconstruction, duplicates, invalid scores, missing scores, score disagreement, team codes and schedule conflicts. Reverse gap order and change an ID, week or final flag without changing the total. Confirm that inconsistent evidence fails and no event identifiers, source text, scores or forecast values are printed.

Include a verified tie, changed matchup, missing listing, both delay groups, a weekly final without archive agreement and a pending kickoff in a synthetic frozen panel. Check duplicate membership, count discrepancies and a replay without the frozen files. Independently compare the summary against private weekly and archive files. Verify the HTML against the parent at the same clock, and keep temporary reviews outside the checkout.

## Weekly file changes at the seven-day boundaries · December 20, 2026

Run `python -m unittest discover -s tests -p test_rechecks.py`. Compare recent weekly files at both edges with older, identical and newer timestamps. A regression alone must return nonzero and identify affected weeks without printing records. Exercise week zero, a file reassignment and a one-microsecond regression. Keep missing IDs, reversed teams, unresolved codes and changed kickoffs outside the timestamp groups.

Reconcile the earlier window's elapsed count to newly reported weekly finals and games still without scores on either side of six hours. Include running college scores and a completed tie. Check both seven-day endpoints and exact kickoff. Compare a private fixed-input replay with independent set differences at the same two clocks. Confirm identical review HTML against the parent.

## Retrying football evaluations · December 20, 2026

Run `python -m unittest discover -s tests -p test_evaluation.py`. Reuse all four evidence outputs. Withdraw a matching score through a conflict and an incomplete archive result, then restore it. Verify that prospective membership stays fixed, the unverified game has no outcome or scored results, and counts agree after each call. Remove a duplicate week and check that old archive IDs, duplicate evidence and week disputes disappear.

Change a later file during replay, reject a later freeze timestamp and simulate a failure computing the final summary. Check that fresh outputs remain empty and a previously completed review remains unchanged after failure. Retry with valid inputs. Check that the two dictionary destinations cannot alias. Compare private normalized leagues, coverage summary and HTML with the parent at a fixed clock.

## NFL kickoff consistency · December 20, 2026

Run `python -m unittest discover -s tests -p test_preflight.py` and the coverage suite. Check Eastern dates across UTC midnight, daylight and standard time, the nonexistent spring hour and both instances of the repeated autumn hour. Retain sub-minute precision. Check each optional field alone, malformed and conflicting fields with and without scores, missing time zone data, unsupported dates, pending markers and college isolation. For a rejected week and season check, require a nonzero exit with no records or partial counts.

For private current and pinned snapshots, reconstruct the NFL instants independently from Eastern dates and times and compare against the weekly timestamps. Verify unchanged coverage output, normalized leagues and HTML against the parent at the same build time.

## Weekly score follow-up in the refresh summary · December 20, 2026

Run the coverage and refresh suites. Include simultaneous starts, week zero, one file spanning multiple kickoff times, a one-microsecond difference in each direction, and the exact six-hour transition. Reverse input order. Verify that only matching original scores count as needing the weekly file alone. Check that a weekly candidate awaiting corroboration leaves the missing-score groups. Reject duplicate IDs, invalid weeks, inconsistent file times and conflicting overdue evidence before saving.

On private inputs, count missing weekly scores directly from the weekly files and check archive identity, origin, time, teams and score completeness independently. Confirm the summary adds only aggregate counts and that normalized data and HTML match the parent at a fixed clock.

## Schedule freshness at save time

Run `python -m unittest discover -s tests -p test_coverage.py`. Check a kickoff exactly at the board limit, two limits one microsecond apart, stale files, a board-only window, hidden starts and week zero. Duplicate starts, differing update times within a week, future updates and disagreement with the weekly kickoff must stop the summary. For a fixed private replay, compare each file's timestamp plus one day with its own upcoming kickoffs. Confirm that removing the new freshness lines reproduces the previous summary and that the HTML is identical.

## Verification between evaluation and prospective review

Run the evaluation and forward suites. Mutate the weekly score in place after evaluation to reverse a winner, change a margin or create a tie. Require the same fixed error for each. Repeat from a verified tie. Rerun evaluation on a disagreement and check that the confirmation clears and the event stays unverified. Restore agreement and compare the entire original panel. Check that a recorded archive label alone, conflicting decisions, unresolved sides, booleans and malformed weekly pairs cannot create a grade. Replay unchanged private sources at the same clock and compare the complete normalized data, HTML and coverage lines.

## Later and untimed schedule comparison

Run `python -m unittest discover -s tests -p test_rechecks.py`. Remove the last week from the current files and manifest together. Require a clean standalone check and a comparison warning with both later and untimed losses by original week. Replace an NFL ID without changing game counts. Check week zero, the exact seven-day boundary and one microsecond beyond it, UTC offsets, changed sides, revised or withdrawn times, a newly assigned time in an older file and a review interval longer than seven days. Verify that an omitted earlier category stops output. Keep paths, teams, IDs and source records out of diagnostics.

On private inputs, compare the earlier and current weekly file identities before reusing unchanged bytes. Independently count later and untimed games from the earlier files and check the IDs and ordered teams against current listings. Compare normalized leagues, coverage lines and private HTML at a fixed clock.

## Score availability and frozen sample completeness

Run the evaluation, preflight, forward and refresh tests. In both leagues, check weekly timestamps at kickoff, one microsecond later, at the review instant and one microsecond beyond it. Include explicit offsets, missing and naive times, a candidate without archive evidence and an earlier replay following a score conflict. A rejected replay must preserve prior evidence.

For a normal 2026 refresh at the observation cutoff, omit each league in turn and then both. With coverage on and off, require a fixed error before rendering or writing. Check historical inputs without a frozen directory, an empty directory, a complete pair, a pre-cutoff clock and a different season. On private inputs compare the complete review at a fixed clock with its parent and separately confirm that a partial pair produces no coverage lines.

## NFL playoff schedule transition

Run `python -m unittest discover -s tests -p test_playoff_schedule.py`. Check four explicit empty rounds, a first matchup and its subsequent withdrawal. Reject missing files, mismatched headers, future updates, nonempty byes, invalid date bounds, zero-game college or regular-season weeks and an entirely empty season. Check the Node rendering test for the pending message and weekly comparison with and without the optional field.

In a disposable local copy add synthetic empty rounds to the NFL schedule. Confirm that only the pending week list changes in normalized football data and that the coverage summary and Data health show the same weeks. Compare preflight and inventory for unchanged current and pinned NFL schedules against the parent at a fixed clock.

## NFL weekly team assignments

Run `python -m unittest discover -s tests -p test_nfl_assignments.py`. Verify double bookings, conflicting or malformed byes, roster changes, swapped names and conflicting codes fail before any counts or private records print. Check both week orders, an invalid prior snapshot, omitted bye lists, rotating byes, unresolved codes and smaller playoff rounds.

Independently compare the union of playing and idle clubs in each complete regular-season week. Check both directions of the team code mapping. Replay current and pinned schedules against the parent at one review time and compare preflight counts, normalized league data and private HTML.

## First observations in schedule comparisons

Run the `test_rechecks.py` and `test_playoff_schedule.py` suites. Exercise additions at kickoff, six hours and seven days and one microsecond to either side of the relevant cutoffs. Confirm stale and untimed additions, replacement IDs, a week move and first listings after empty playoff files. Check that late additions and unchanged or older file times require review while a fresh future addition passes. Verify sanitized CLI output and reject totals inconsistent with the ID difference, seven-day window or weekly finals.

## Excluded board coverage

Run `python -m unittest discover -s tests -p test_coverage.py`. Check a fully matched weekly window with an extra rejected NFL board row, both directions of a kickoff disagreement across seven days and an exact boundary. Include elapsed and unknown weekly times. Confirm the withheld overlap reconciles and the output contains no source names, IDs or free-text reasons. Reject duplicate or visible exclusions, elapsed board times, missing index rows and mismatched counts.

At a fixed clock compare the original inputs with the parent. In a temporary replay add one synthetic future NFL board row without a weekly listing. Only the exclusion line should change in the coverage output.

## Weekly date ranges

Run the `test_preflight.py` and `test_playoff_schedule.py` suites. Exercise Eastern midnight with different UTC offsets, reversed and impossible dates, missing fields, a weekly score outside the range and a pending start with one or two endpoints unaccounted for. Confirm that a contradictory previous manifest stops the CLI without counts or source details.

Compare current and pinned NFL and college preflight reports to the parent at one clock. Reproduce the private review with unchanged inputs, then change one college date bound in memory and verify that neither league renders or prints coverage.

## Frozen result follow-up

Run `python -m unittest discover -s tests -p test_forward.py`. Verify all four evidence groups, including a missing listing with an archive score, an invalid archive value and two complete scores that disagree. Keep games outside the cohort out of the totals. Cross six hours with only one source, then supply agreement and confirm the follow-up disappears. Reject duplicate weekly IDs and mismatches in ordered teams, exact kickoff, file timestamp, archive status, gap evidence or overdue state.

Compare normalized league data and private HTML with the parent at one clock. Only the new aggregate lines should differ in the summary. Independently check archive uniqueness, original matchup and score completeness for each overdue frozen game.

## Selected matchup refresh deadlines

Run `python -m unittest discover -s tests -p test_matchup_freshness.py` with Node available. The tests exercise the combined private script with synthetic cards. Check both clocks, each single source, the fall clock change, a microsecond past the deadline, missing time evidence and the transition through kickoff. Check that only the selected detail has a timing status and unchanged ticks leave it alone.

For browser acceptance, review an upcoming football game at all three viewport widths. Check wrapping, Eastern and UTC times, and independent warnings as each deadline passes. Leave a note in progress, switch tabs and return. Confirm focus and draft text survive and a screen reader announces changed timing without repeating unchanged deadlines.

## Schedule age at kickoff filter

Run `python -m unittest discover -s tests -p test_matchup_freshness.py` with Node. Check the exact 24-hour boundary, one microsecond beyond it, single-source games, overlapping source counts, missing timestamps and a clock change. Combine age, date, exact event and source filters. Verify recovery clears only blocking filters, restores focus and keeps an invalid draft estimate in place.

Run the coverage navigation case in `tests/context_browser.py` at all three widths. Check the age counts, keyboard recovery for an empty intersection, retained schedule source and viewport fit. On private inputs independently compare every displayed game's kickoff with its applicable file times and compare normalized data and coverage against the parent.

## Weekly file age after kickoff

Run the coverage suite with a synthetic week that has no future games. Check one microsecond before, at and after the 24-hour file limit. Only the last case should show **stale since**. Sum the two delay groups across files and compare them with **Awaiting weekly finals**. Exclude untimed games and weekly score candidates even when unverified. Reject duplicate or missing inventory entries, conflicting file times and mismatched overdue counts. Check that a file exactly 24 hours old at an upcoming kickoff stays within the schedule limit.

## Frozen result reconciliation

Use synthetic games with a verified win and a scoreless tie. Swap their labels, reasons and outcomes together while preserving both aggregate counts. The coverage check must reject the swap. Also test a reversed winner, an unresolved weekly score, a score containing a boolean, inconsistent archive evidence, an open result gap and a weekly timestamp that differs from the inventory. Valid grades and ties must retain their existing dispositions.

## Pending frozen schedule coverage

Run the forward tests. Combine simultaneous kickoffs and a start one microsecond later, missing listings, exact 24-hour boundaries at build and kickoff, and games beyond seven days. Check that the first affected group still appears after a covered start. Reverse the audit order. Move a missing listing one microsecond past kickoff and verify it becomes unverified without earning a grade. Distinguish an unknown kickoff, reversed teams and both changes. Reject inconsistent file times, results and gaps on pending rows. Compare the private page and normalized data with the parent at a fixed time.

## Team mappings across weekly files

Run the recheck suite. Hold IDs, ordered codes and kickoffs constant. Replace a supplied college key on either side, swap both keys, move the week and change an NFL team name. Check current and previous schedule counts, both score delay groups, later listings and weekly finals. Count a two-sided change once and list both weeks. Restoring a missing key or editing a college display name alone should add no mapping conflict. Check that the CLI exits nonzero for a conflict and emits no source names, IDs, paths or key values.

## Original forecast exclusions

Run the refresh and evaluation suites. Use synthetic flags for both leagues at the same minute. Remove a flag, duplicate the other league, shift a minute, omit the file and break its encoding. Reject each before rendering or saving. Check that added flags, reordered rows, changed descriptions and equivalent UTC formats pass. A pinned replay must avoid the later baseline. Replay identical approved football inputs at a fixed time and compare the full private page and coverage with the parent.

## Archive schedule in the changed forecast dialog

Run the schedule evidence tests with Node enabled. Check a one-microsecond kickoff difference, an archive matching neither listing, an overdue weekly game, duplicate gaps, mismatched clocks, unresolved codes and markup in team names. Only current linked evidence should appear. Compare the private page's normalized data and coverage with the parent.

At each browser width, open Compare schedules with Enter from Performance and from the revised weekly gap. Confirm that the archive section follows the weekly update when available, contains no score, fits the dialog and leaves the exclusion visible. Escape should restore focus to the trigger without resetting filters.

## Next six-hour check

Run `python -m unittest discover -s tests -p test_matchup_freshness.py` with Node available. The synthetic schedule includes equivalent times with different offsets and another deadline one microsecond later. Check that a future kickoff can be announced without appearing early and that a reported score or a game already overdue at build stays out of the queue.

In Data health, expand **First six hours** and use the keyboard to choose **Next check**. Check the time and count against the heading. Search for a later event and confirm the hidden-match message. Advance to the first deadline. The tied games should move to Recheck together, the later match should appear and the selector should keep focus if it was focused. Confirm that the selector resets when the early list empties.

## Withdrawn weekly scores

Run `python -m unittest discover -s tests -p test_rechecks.py`. Compare synthetic NFL and college files with a prior final and a current unscored listing. Check a moved week, older and newer timestamps, equivalent offsets and a start one microsecond short of six hours. Exactly six hours belongs in overdue. Sum both delay counts across `final_changes.withdrawals` and compare with `previous_only.withdrawn`. Exclude replacement IDs, revised kickoffs and changed team mappings. The CLI should require review even before the deadline and omit team names, scores, IDs and paths.

## NFL playoff coverage across reviews

Run `python -m unittest discover -s tests -p test_playoff_schedule.py` with Node available. Remove the trailing pending week from both manifest and folder, regress another update by one microsecond and compare the result with an unchanged set of games. Check that the CLI requires review, lists only affected weeks and discloses no source rows.

In Data health, compare schedules before and after the first listing, its withdrawal and removal of an empty round. Confirm that the coverage table shows each transition even with zero changed games. An existing pending file gaining games should not count as a new week. Check an earlier review without pending timestamps and confirm that no update direction is inferred. Verify that reminders and changed-event filters contain only real listings.

## Football checks on every refresh

Run the refresh and forward tests with `python -m unittest discover -s tests -p test_refresh.py` and `python -m unittest discover -s tests -p test_forward.py`. In the second league, change the schedule or verified count, reverse a winner, turn a grade into a tie or duplicate an audit row. Both refresh modes should reject the review before rendering, leave the destination absent and emit no partial summary. For unverified frozen games, test a missing week and a file timestamp off by one microsecond before and at the six-hour deadline and with an unverified final.

Replay the same approved football inputs and build clock with and without coverage. Compare the page and requested summary with the parent. Check both original snapshot digests, all original matchups, exclusions and verified outcomes. Keep inputs and private output outside the checkout.

## Weekly result gap identity

Run `python -m unittest discover -s tests -p test_coverage.py`. Hold IDs and totals fixed while changing team order, kickoff by one microsecond, archive status or update time. Check a kickoff changed in both the gap and notebook, a boolean week, a numeric final flag, missing evidence, a missing inventory week and a weekly final dated at kickoff or after the review. Confirm rejection for mismatches and identical output when valid rows are reordered. Replay the same private inputs at a fixed time against the parent and compare the complete HTML and coverage.

## Visible football cards and schedule coverage

Run `python -m unittest discover -s tests -p test_coverage.py`. Replace one card with a duplicate while keeping totals fixed. Swap the team codes, move kickoff by a microsecond and change the file timestamp, visibility or source. Check that a schedule-only listing can appear at seven days but cannot extend past that endpoint. A later board game still needs matching weekly evidence unless it is a college board-only card. Check a board-only ID against later and untimed weekly listings.

Replay the same football inputs and clock with and without coverage. Independently compare the visible IDs with the nonhidden audit rows through seven days. Verify later cards separately and compare HTML and summary with the parent.

## Weekly updates for overdue scores

Run the recheck, preflight and coverage tests with synthetic weekly files. Move the file time one microsecond either side of kickoff and of the six-hour mark. Exactly six hours belongs to the latest group. The four timing counts must sum to the overdue count by week and season, even for stale files.

Compare older, unchanged and newer files, including a move to a different week. Only matching overdue games still missing a weekly score belong in `still_overdue`. Check changed teams, remapped keys, shifted kickoffs, missing IDs and new scores separately. Confirm the coverage summary preserves the counts needing weekly scores alone and both sources.

## Verified football results in personal research

Run `python -m unittest discover -s tests -p test_coverage.py`. Include simultaneous synthetic games, a scoreless tie, a loss, a missing team key, a team outside the ratings and a conflicting score. Verify that only mapped, confirmed finals produce notebook outcomes and two opposing team log entries. Check the summary for the number of unmapped finals by week.

Reorder the logs, then replace one entry with a duplicate. Only the first change should pass. Change a score without changing the winner, substitute a boolean for one point, swap teams or shift kickoff by one microsecond. Check that missing or conflicting archive evidence also blocks a verified result, even without a team mapping. Compare the private page with the parent at a fixed clock and confirm that an inconsistent notebook outcome stops the refresh before rendering.

## Next day of seven-day window entries

Run the recheck and coverage tests. Include kickoffs at seven and eight days and one microsecond after each. The seven-day endpoint belongs only to current coverage. The eight-day endpoint belongs to the preview. Advance the clock to the first entry and verify the transfer. Test simultaneous starts and distinct instants in the same displayed minute, including a weekly file exactly 24 hours old at the first entry.

Check that preflight prints no game IDs, team names, paths or dates and that preview warnings alone leave its exit status unchanged. Compare weekly and board clocks independently using a matched card, an excluded board row with a different kickoff, an absent card and a college board-only game. At a fixed clock, compare the page and existing coverage lines against the parent with the new preview lines removed.

## Rolling schedule preview

Run `python -m unittest discover -s tests -p test_matchup_freshness.py` with Node available. Test the generated private script with synthetic timestamps on either side of seven and eight days. Include simultaneous entries, Eastern daylight-saving changes and a one-microsecond difference at the 24-hour file age limit. Compare board matches with withheld and absent entries. Confirm the shortcut count includes games hidden by other filters.

In a browser, open the preview with Enter from Matchups and Data health. Check timing focus, search, board coverage and file age together. Advance the clock until a focused row leaves the preview and then until the shortcut disappears. Check focus recovery, narrow-screen wrapping and that the original coverage totals stay fixed.

## Assigned kickoff comparisons

Run `python -m unittest discover -s tests -p test_rechecks.py`. Synthetic NFL and college games cover a placeholder time, exact kickoff, six hours, seven days and adjacent instants. Check the aggregate counts against `untimed.time_assigned` and verify that replaced IDs, changed teams and unresolved codes stay separate.

Move a game into a week with a file newer than the original listing. Hold the destination timestamp fixed or move it backward and expect both weeks to need review. Check that the comparison command returns a warning for a late assignment even on a newer file. A plain recheck should still succeed on the same otherwise valid input.

## Weekly file age while waiting for results

Run `python -m unittest discover -s tests -p test_rechecks.py`. Include a week with no remaining starts, a stale file during the first six hours and a week with both early and overdue games. Check that file and score deadlines sort before rounding. Move simultaneous starts one microsecond either side of the point where their six-hour checks coincide with the file's 24-hour limit. Confirm stale files still trigger review without making games overdue early.

On a private replay, group unscored starts by week and compare their six-hour checks to the inventory update plus 24 hours. Verify both stale counts against season totals and check the remaining minutes against Result freshness in the coverage summary.

## File age while waiting for football results

Run `python -m unittest discover -s tests -p test_matchup_freshness.py`. Test the generated script with games sharing a weekly update but reaching the six-hour check a microsecond apart. Check both sides of the file age limit, a missing inventory, an archive filter and a clock tick while result gaps are open. Compare projected age counts with the preflight recheck rows using identical inputs and clocks.

In Data health, use the keyboard to select a recent file that will be over 24 hours old at the check. Move the clock past the file limit while keeping the list open. Check that the selected filter keeps focus, the count changes and the game appears under **Over 24 hours now**. Open the overdue weeks and result gaps together. Verify that a file aging out changes its label without moving focus from a review button or changing the build-time totals.

## Weekly moves during result reconciliation

Run `python -m unittest discover -s tests -p test_rechecks.py`. Move an overdue college game into a newer file with a final. Hold the destination timestamp fixed against its own earlier copy, then move it backward by a microsecond. Repeat on the origin. Verify the command flags exactly the affected weeks even if the game comparison reports a new weekly score. Advance both files and check that the warning clears.

Swap equal numbers of IDs between weeks, move listings into a new week and remove an origin. Verify the current states sum to the moved ID count and replacement IDs stay separate. Check that no event IDs, team names, timestamps or paths appear in the comparison output.

## Matched schedule freshness

Run the coverage and matchup freshness suites. Use synthetic games with both files recent, one old in either direction and both old. Test equality at the 24-hour limit and a microsecond beyond. Include schedule-only, hidden and board-only rows and a window without matches. Verify that each breakdown sums to the match count and never counts a game twice.

In the generated script, combine the kickoff groups with an exact event search and current weekly age. Advance the clock and confirm the kickoff groups stay fixed. In a browser, navigate the Board status menu by keyboard, open a game and return to the selected group. Compare the groups against the private coverage summary at the same build time.

## Verified common opponents

Run `python -m unittest discover -s tests -p test_common_opponents.py` with Node available. Synthetic histories cover repeated identical games, ties, losses, reversed teams, exact names, escaped markup, the Eastern date boundary and empty samples. Compare the generated matchup and later listing against the same build date.

On a narrow screen, open **Verified common opponents** by keyboard. Tab into the named table region and scroll horizontally. In Research lab, change the minimum score and check that the section stays open and labels each excluded game. Compare Last 5 with Season. Only team logs should change. Verify the empty state for two teams with no shared verified opponent.

## Score checks from selected matchups

Run `python -m unittest discover -s tests -p test_matchup_freshness.py`. Check the fall daylight saving transition, one microsecond before and exactly at each boundary, duplicate IDs, reversed teams, inconsistent timestamps, missing inventory and unverified finals. Confirm navigation preserves an invalid draft and distinguishes synthetic event 10 from 101.

In a browser, keep a football matchup open through kickoff. Tab to **Review score check in Data health** and press Enter. Check that focus reaches the exact event search in **First six hours**. Repeat after the six-hour mark and verify the score reminder opens instead. Check a schedule-only card and confirm a board-only game has no shortcut. Rolling the clock back before kickoff should return focus from a disappearing button to the matchup.

## Upcoming score checks for the frozen sample

Run the forward and matchup freshness suites. Use simultaneous starts with one weekly file exactly 24 hours old at the check and one older by a microsecond. Add an earlier game outside the cohort, a changed schedule, a missing listing and an unverified weekly final. Verify the private coverage line and Performance select only the exact eligible games. Reverse the audit order and check that the deadline stays the same.

In Performance, select **Next six-hour check** by keyboard. Keep two successive groups the same size. At the deadline, confirm that the IDs change, an exact search stays in place and the previous games appear under **Six-hour checks since build**. Confirm the final group empties without changing any grades.

## Point forecast lead times and schedule differences

Run the evaluation suite with Node available. Cover exact 1, 6, 24 and 48 hour boundaries, equivalent offsets, a one-microsecond kickoff difference, reversed teams, both mismatches, ties, disputed results and flagged or reconstructed entries. Require the two lead-time totals to equal the one-hour and paired samples respectively. Confirm an unrepresentable change stays outside the paired table. Check that each mismatch breakdown sums to the existing matchup exclusions.

For a private replay, select entries independently in descending time order. Reconcile the generated tables and compare both normalized leagues against the parent after removing only the new pointTiming counts. In a browser, tab through the coverage tables at narrow width. Check the dash for impossible time ranges and zero for eligible ranges with no entries.

## Weekly games without confirmed kickoffs

Run the coverage and matchup freshness suites with Node available. Check an empty timed window, week zero, a mixed week and separate board totals. Swap two weekly counts while keeping the season total fixed. Require rejection for that swap, a missing week, a future file clock or a score without a kickoff. At exactly 24 hours the file is still recent.

In the private browser suite, filter by week, team and file age. Focus the scrolling region and advance the clock until the final visible row ages out. Check that focus moves to the age filter and that selecting older files restores the result. Open a different week from the inventory, clear the filters by keyboard and verify the original data stays unchanged.

## Rolling 24-hour score checks

Run the forward and matchup freshness suites and the synthetic context browser test. Cover simultaneous deadlines, one microsecond past the window, an empty day with a more distant next check, a daylight saving transition and a clock moving backward. Change membership without changing the count. Verify deadline order, exact event searches and that later file ages do not inflate the first deadline’s count.

For a private replay, join the original roster to unscored weekly listings by ID, ordered team codes and kickoff. Add six hours to each kickoff and compare the next day of deadlines and projected ages with both the terminal and generated Performance view. Require identical normalized snapshots and unchanged prior coverage lines.

## Unverified football records across views

Run the coverage, evaluation, forward and refresh suites. Change the same label, kickoff, team order or file clock in multiple derived records while keeping totals fixed. The build must reject disagreement with the underlying event or archive. Add a score field to either view and require rejection. Cover missing mappings, ambiguous IDs, reconstructed archives, a changed archive kickoff, untimed listings and the exact six-hour boundary.

For a private replay, compare normalized snapshots and coverage lines to the parent at the same clock. Count overdue starts and unverified weekly finals independently. Change one matching archive label in both the notebook and result gaps in memory and require a generic failure before rendering. Keep all records outside the repository.

## Origins of overdue games

Run the recheck suite. Replace a previously overdue game with another at exactly six hours and verify the CLI still requests review. Cover an unchanged total, a missing earlier kickoff, a withdrawn final, changed team keys, a moved week, a replacement ID and a long interval spanning the seven-day boundary. Swap origins between two weeks while preserving both totals and require rejection. Check the output for source names, IDs, paths, timestamps and scores.

On private inputs, compare the current weekly counts with overdue gaps in the season review and match repeated listings to the earlier evidence. Remove only the new comparison section and check the rest against the parent at the same clocks.

## Board changes inside both seven-day windows

Run `python -m unittest discover -s tests -p test_schedule_evidence.py`. Compare visible and unavailable losses with a gain, a changed weekly kickoff and a game entering the window. Check the 24-hour boundary to the microsecond. Combine exact ID lookup with coverage, weekly age, timestamp and frozen matchup filters. A filtered jump should focus the first control hiding the event. Repeat with the keyboard in the weekly browser suite.

Keep the weekly game fixed and change only the withheld board kickoff beyond the window by one microsecond. Expect a board revision with both times, zero gains and zero losses. Try different opponents, escaped markup, repeated IDs and missing or inconsistent exclusion evidence. Never infer a revision from one schedule alone.

## Follow-up after a football score delay

Run `python -m unittest discover -s tests -p test_schedule_evidence.py`. Keep one game overdue while its archive score disappears and another while a score appears. Check invalid and conflicting scores, a withdrawn weekly score, a verified tie, missing evidence, a changed kickoff by one microsecond, and new and missing listings. A legacy review without archive checks must trigger neither archive change warning.

In the weekly browser suite, combine the follow-up and frozen matchup controls with exact event ID lookup. Use the keyboard to return to the control hiding the game. Verify that an excluded tie and a revised matchup have no grade action. In a private comparison, check the current follow-up groups against the frozen audit and confirm that filtering leaves both snapshots unchanged.

## Frozen membership and score reconciliation

Run `python -m unittest discover -s tests -p test_forward.py` and the refresh suite. Reorder simultaneous starts and include opposite winners, probabilities of zero and one, a tie, a moved start, an absent listing and an overdue game. Check stale results after withdrawal, source swaps, altered roster identities, wrong bins and boolean fields equal to numeric values.

In both refresh modes, replace an ID in all derived views while keeping the counts and winner fixed. Also change or remove the second source after loading. Require a generic rejection without rendering, saving a page or printing a partial summary. On approved private inputs, compare the page and coverage with the parent at a fixed clock. Swap the first and last source summaries in memory and require rejection for each league.

## Unmatched kickoffs in the seven-day review

Run `PYTHONPATH=tests python -m unittest test_coverage test_matchup_freshness` from the repository root with Node available. Synthetic cases cover unsorted rows, simultaneous starts with different offsets, an earlier matched game, a hidden weekly game, a board-only game, the exact 24-hour boundary and one microsecond later. The page tests also cross the fall clock change, combine event search and age filters, restore focus after a card visit and clear the filter after kickoff.

For a browser check, open Data health in a private review with unmatched games. Select **Next unmatched kickoff** with the keyboard. Confirm every visible row shares the displayed UTC time. Open an available card and return. Check the selection and focus, then clear filters and verify the original row count. The coverage report and page should agree at the same build clock.

## Weekly scores observed after a missing result

Run `python -m unittest discover -s tests -p test_rechecks.py`. In the synthetic comparisons check the six-hour boundary independently at the previous review and at current file generation. Cover equal, regressing and advancing timestamps, games moving into existing and new weeks, later starts, ties, revised team mappings and changed kickoffs. Confirm that omitted or misclassified arrivals and incorrect file directions stop the comparison.

With two local snapshots compare `final_changes.arrivals` against the earlier unscored listings and current weekly finals by original week, current week and prior status. Expect empty arrivals when only the review clock advances. A newly observed weekly score still needs independent archive agreement.

## Retrospective probability freeze timing

Run `python -m unittest discover -s tests -p test_evaluation.py` with Node available. Synthetic tests cover exact one-, six- and 24-hour boundaries, equivalent offsets, reversed log order, backfills, flagged minutes, entries after the freeze and a one-microsecond schedule change. Keep ties and excluded games out of timing counts. Confirm that a later schedule mismatch leaves the original scoring sample and metrics intact.

In Performance, expand Probability coverage. Check that the timing table totals the scored games and has a labeled, keyboard-focusable scroll region. Missing timing data in an older review should leave the existing coverage table intact. Invalid or inconsistent counts should display a warning without interpolating supplied labels or values.

## Excluded board kickoffs

Run `PYTHONPATH=tests python -m unittest test_coverage test_matchup_freshness`. Cover a board time earlier than the weekly listing, absent and untimed weekly IDs, and conflicting copies of a rejected entry. Test simultaneous kickoffs with different UTC offsets, the fall clock change and the exact 24-hour limits for board age and the upcoming window.

For a keyboard check, open Excluded board games in Data health. Choose Next excluded kickoff, search for an event in a later group and verify zero matches. Clear the search and check tied starts. At kickoff the next group should advance while the original rows remain under Kickoff reached. Open an exclusion from Matchups and confirm focus returns to the search field with the timing filter reset.

## Weekly file reconciliation · December 27, 2026

Run the coverage, playoff schedule and refresh suites. Swap counts between completed weeks in the second league while keeping season totals fixed. Both refresh modes must stop before rendering, saving or printing. Confirm the same inputs pass before the swap.

Include a verified tie, an unverified final, an untimed week, the build instant and the next microsecond. Check the six-hour boundary and one microsecond before it. Reject changed ranges, boolean counts, extra or missing weeks, conflicting generation times, a final at its file time and missing, future or overlapping NFL playoff file clocks. Compare valid private league data, coverage lines and HTML with the parent at one fixed clock.

## Weekly score revisions · December 27, 2026

Run `PYTHONPATH=tests python -m unittest test_rechecks test_preflight test_playoff_schedule test_forward`. In synthetic comparisons, cover all five change categories, a replacement ID, changed team mapping, revised kickoff, score withdrawal and simultaneous arrival. For a moved final, keep the earlier listing older while shifting the destination clock one microsecond in either direction. Include equivalent UTC offsets and a new destination week.

Swap the change categories between two NFL weeks while preserving clocks and totals. The comparison must reject the swap, missing or duplicated groups, omitted review weeks and false timestamp directions. Check the CLI still requests review for a reversal with an unchanged timestamp and prints no raw scores, IDs, names or paths. For unchanged snapshots expect an empty revisions list.

## Unmatched schedule freshness · December 27, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage test_matchup_freshness`. Mix schedule-only, hidden and board-only games at the same instant. Test exactly 24 hours at build and kickoff and one microsecond beyond each limit. Move only the board clock and confirm the weekly groups stay fixed. Check that a missing weekly clock cannot inherit the board age.

With Chromium, run `python tests/context_browser.py`. In Data health, combine Expires before kickoff with No weekly listing, then check recent weekly files and hidden starts. Clear the filters. Check keyboard return from a card while Next unmatched kickoff is active, including when kickoff passes while away.

## Frozen results by weekly file · December 27, 2026

Run `PYTHONPATH=tests python -m unittest test_forward test_matchup_freshness`. Check week zero, missing listings, scores in conflict, an invalid archive score, and files at and one microsecond past 24 hours. Confirm changed matchups and games outside the cohort do not enter the file counts. Inconsistent weekly evidence must suppress the menu.

With Chromium, run the season browser test on a private review. Combine Weekly final needed with Week 1 and No weekly listing in turn. Choose Archive confirmation needed with Enter and verify the file filter clears. Check that clearing the filters keeps an exact event search.

## Weekly files shared by overdue games and upcoming starts · December 27, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage test_matchup_freshness -k overdue_file`. Check week zero, hidden games, board-only starts, the inclusive seven-day endpoint, and two files with the same timestamp. Only kickoffs strictly past the 24-hour file limit count as affected. Corrupt a listing timestamp and a gap ID separately and confirm the shortcut disappears.

With Chromium run `python tests/context_browser.py`. From Overdue scores by week, use Enter to review upcoming starts. Check the weekly filter receives focus, the count and rows update at kickoff, and the return button restores focus even as the last game starts. Confirm grades and notebook storage stay unchanged.

## Score changes and weekly file timing · December 27, 2026

Run `PYTHONPATH=tests python -m unittest test_rechecks`. For a moved withdrawal, advance the game’s listing timestamp while the destination file is unchanged or older than its own prior copy. Check a new destination week separately. Use synthetic kickoffs at and one microsecond either side of the file and six-hour boundaries. Keep the review clock fixed.

Swap arrival timing between earlier wait groups without changing the totals. Drop or duplicate a withdrawal, remove a review week, alter one file direction and misstate a delay count. Each inconsistent comparison must fail. A controlled reverse replay of two weekly snapshots tests a rollback only. Keep it separate from the chronological result.

## Previously overdue frozen games · December 27, 2026

Run `PYTHONPATH=tests python -m unittest test_matchup_freshness -k follow_earlier`. Compare kickoffs exactly six hours and one microsecond short of six hours before the earlier build. Cover all six current statuses, unchanged delays, a moved week, missing archive labels and an inconsistent earlier delay flag. Keep imported reason text and raw scores out of the new panel.

With Chromium, run `python tests/weekly_browser.py /path/to/private-review.html`. In Performance, combine current status and earlier archive evidence with exact event search. Clear filters with Enter and check search focus, main comparison totals, unchanged notebook data and viewport width.

## Frozen games moved between weekly files · December 27, 2026

Run `PYTHONPATH=tests python -m unittest test_matchup_freshness -k frozen_week_moves`. Check a destination file that advanced past the earlier listing but trails its own prior timestamp by a microsecond. Test equal timestamps, an absent week, a legacy review without an inventory and inconsistent clocks. Include score changes with unchanged winners, reversals, ties, new and lost grades, unchanged scores, unresolved teams and a revised kickoff.

With Chromium, run `python tests/weekly_browser.py /path/to/private-review.html`. Expand the moved game by keyboard, check that the same-week warning stays separate, then compare another review and confirm the old group clears.

## Board and weekly listings with different IDs · December 27, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage test_matchup_freshness`. Check multiple board and weekly IDs at the seven-day boundary, an equivalent offset, a one-microsecond difference, reversed teams, missing times, hidden rows and later starts. Drop a group or substitute another weekly ID and require the coverage check to fail.

In a synthetic college review, search Matchups for each ID and switch schedule sources. Both cards should retain the warning and the full list of IDs. The weekly card must have no estimate editor. In Data health, expand Possible duplicate listings by keyboard and check file times and table scrolling at 360, 768 and 1280 pixels.

## Next frozen kickoff · December 27, 2026

Run `PYTHONPATH=tests python -m unittest test_forward test_matchup_freshness -k next_pregame`. Cover equal-size groups a microsecond apart, a file exactly 24 hours old at kickoff, missing weekly evidence, a schedule-only card, a board-only card, revised teams or kickoff, starts beyond seven days and a malformed board. Verify that search leaves the full group count unchanged and that grades and notes stay fixed.

With Chromium, open Performance and select Next frozen kickoff. Check keyboard focus and horizontal scrolling at 360, 768 and 1280 pixels. Advance through the last kickoff and confirm that no earlier game remains in the filter.

## Football refresh without basketball · December 27, 2026

Run `python -m unittest discover -s tests -p test_refresh.py`. Synthetic tests cover repository selection, basketball failure during a full refresh, original exclusions, malformed revisions, pinned replay, missing or changed frozen evidence and agreement between saved and terminal summaries. Conflicting output options must stop before collection. A failure in the second league must suppress both summaries.

For a private comparison, use the same source revisions and UTC clock for `--check-football` and `--football-only --coverage`. Compare the coverage lines after the source counts, omitting the check timestamp and saved path. Only the second command should create a page. Keep all files and logs outside the checkout.

## Weekly file coverage at refresh · December 27, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_coverage test_playoff_schedule`. Verify with synthetic Git responses that collection reads the index first, skips unlisted contents and stops before weekly reads if an indexed file is missing. A padded filename cannot replace the required canonical name. Compare both terminal modes and the saved inventory with an alias, an unlisted internal week, a numbering gap and an extra file beyond the last entry. Check that malformed names and inconsistent gap counts stop the review.

## Recent football kickoffs · December 27, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage.RecentResults test_coverage.TeamResults test_coverage.RefreshCoverage`. Cover simultaneous games in different weeks, starts one microsecond apart, exact kickoff, six hours and 24 hours. Confirm an older missing result still appears in season warnings. Test archive-only evidence, a disputed weekly final alongside a missing score, unmapped verified results, ties, malformed evidence and redaction.

For a private replay, compare the recent lines from `--check-football` and `--football-only --coverage` at the same instant and revisions. Count timed weekly starts independently and verify each remaining deadline is six hours after kickoff. Keep reports and source records out of the checkout.

## Compare histories on schedule-only cards · December 27, 2026

Run `PYTHONPATH=tests python -m unittest test_matchup_freshness test_common_opponents`. The synthetic interaction checks all three sample sizes, escaped opponent text, overlapping IDs, the kickoff warning, focus restoration and unchanged filters and notes. Check rejection of stale selections, mismatched times, codes, team order, duplicate listings and missing histories.

With Chromium at 360, 768 and 1280 pixels, filter Matchups to a schedule-only game. Open Compare histories with Enter, change Games per team and review the common opponents table. Check scrolling and the Close button. Press Escape and verify focus returns to the same button with the game, date, source, age and search intact. Confirm Open Research lab still selects both teams.

## Kickoffs needing a schedule refresh · December 27, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage test_matchup_freshness` with Node available. Include an earlier unaffected match, a fully matched window, tied starts with different sources, hidden weekly games and an isolated board time. Check the exact 24-hour age and lookahead boundaries, microsecond differences, a daylight saving transition and a search that hides the next group.

In Data health, choose Next kickoff needing refresh under Kickoff priority. Compare the UTC instant and breakdown to the terminal summary at build time. Open a card and return by keyboard before and after kickoff. Focus should return to the link while it is visible and to the priority selector once the game leaves the group. Check Affected kickoffs in next 24h and Clear filters on narrow screens.

## Recent weekly results in Data health · December 27, 2026

Run `PYTHONPATH=tests python -m unittest test_matchup_freshness -k recent_results` with Node. Synthetic NFL and college schedules cover the exact kickoff, six-hour and 24-hour boundaries, games one microsecond apart, week zero, simultaneous weeks, a tie, a conflicting score, missing weekly and archive evidence and a fully verified group. Inconsistent IDs, file times or counts must suppress the breakdown.

For private replay, compare each entry with the weekly index and compare the group totals and deadlines with `--check-football` at the same build time. Open the recent list and each kickoff by keyboard at 360, 768 and 1280 pixels. Check long codes and IDs for wrapping. Advance the device clock through a deadline. The reminders should advance and the recent list should stay fixed.

## Retrospective probability report checks · December 27, 2026

Run `PYTHONPATH=tests python -m unittest test_evaluation test_forward`. With synthetic games, corrupt each source's metrics, reorder columns, change a calibration count, withdraw a result and replay into the same evidence containers. An inconsistent report must fail without replacing the last completed evidence. Test unequal week sizes across New Year, Sunday UTC represented locally as Monday, an unpaired date, a single week and reversed or missing sensitivity bounds.

For local comparison, use the same allowed source revisions and UTC build time with both football commands. Compare the terminal coverage and private page with the parent byte for byte. Keep all inputs and reports outside the checkout.

## Football check exit status · December 27, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh`. Compare one microsecond before the six-hour deadline with the deadline itself. A recorded archive score still needs weekly confirmation. Test the inclusive seven-day window, duplicate rejected IDs, both files stale, exactly 24 hours of age at kickoff and games leaving the recent results window. Confirm missing frozen listings and older unresolved frozen results remain visible. A failed second league must suppress coverage and alerts.

Replay the same approved revisions at a fixed UTC instant with `--check-football`, with `--check-football --fail-on-gaps` and with `--football-only --coverage` outside the checkout. Compare the shared coverage and the saved page against the parent. Only the current check with the extra flag should append attention counts and exit 3 when gaps qualify. Verify a clean pair exits 0 and pinned or saving combinations with the flag exit 2 before collection.

## Point forecast review · December 27, 2026

Run `PYTHONPATH=tests python -m unittest test_evaluation test_forward`. Synthetic cases swap sources, substitute an earlier entry, change the 24-hour value and corrupt root mean square error while preserving the game count. A failed replay must leave the previous checks, archive, week evidence and verified IDs intact.

With two games, give only one a 24-hour entry and make the other a tie. Withdraw the first weekly result. The paired comparison should empty while the tie remains in the point table. For private replay, fix the approved input revisions and clock and compare the saved football review and gap check output byte for byte against the parent.

## Score alerts and result filters · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness`. Check disagreements just before, at and after the 24-hour boundary and after a corrected weekly result. Include a frozen game, an invalid archive score and an overdue game with only an archive score. A disagreement alone must keep the optional gap check at exit 3 until reconciled. Check that no event IDs or scores enter that alert.

With a private football review, use the score alerts to open Data health from Matchups. Verify the evidence selector receives focus, earlier filters clear and the selected games match the weekly index. Use Back to score alert after changing evidence. Check the first result range, week zero, keyboard focus and wrapping at 360, 768 and 1280 pixels. Confirm a failed notebook save blocks navigation.

## Simultaneous NFL assignments · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_nfl_assignments test_playoff_schedule test_preflight test_rechecks`. Test both manifest orders, equivalent UTC offsets, a change of sides, repeated club names with unresolved codes, an earlier snapshot with a collision and a playoff listing. The command must stop without exposing team names, times, IDs or a partial summary.

Check that separate clubs can play simultaneously, a one-microsecond difference stays distinct and unconfirmed times or unnamed opponents create no collision. Replay both football commands at the same approved revisions and instant as the parent, keeping the temporary data and page outside the checkout.

## Football refresh times by file · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage test_matchup_freshness test_refresh` with Node available. Reverse the start order, include simultaneous starts in separate weeks and test a file that ages out between games. Include the exact 24-hour boundary and one microsecond later. Check that a file dated exactly 24 hours before the last affected kickoff clears the reminder for that source.

Compare **Refresh in next 24h** in both coverage commands with **Files to refresh in the next 24 hours** in Data health at the build instant. Check the order, counts, first affected kickoff and minimum update time. Hide matches using search, advance across a daylight saving change and pass each kickoff. Check that the list disappears when empty and that no focused control is removed. Verify narrow-screen wrapping and keyboard navigation in Chromium when available.

## College kickoff collisions · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_rechecks test_preflight test_nfl_assignments test_coverage test_refresh`. Include two finals with different IDs, equivalent timestamps in different zones, a school changing sides, a pending opponent and a collision confined to an earlier snapshot. Check both manifest orders and single-week preflight. The error must omit identifiers, times, scores and partial summaries.

Keep simultaneous games with distinct keys even when abbreviations and labels repeat. Confirm pending times and unknown keys create no collision, and a one-microsecond difference stays distinct. Compare both football coverage modes and the private page against the parent at the same GitHub revisions and instant.

## Retrospective forecast selection · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_evaluation test_forward test_refresh`. Use synthetic games to swap two timing labels while preserving the totals, exchange raw and market columns, drop a valid probability group and admit or relabel a flagged freeze. Replaying a corrected weekly score with a selection fault must leave the previous verification evidence intact. Repeat without the fault to check recovery.

Compare the private football page and coverage output with the parent at fixed revisions and time. Inject a timing mismatch in both refresh modes and check for the fixed error without rendering, saving or printing a partial summary.

## NFL event references · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_nfl_assignments test_rechecks test_preflight test_playoff_schedule test_refresh`. Test a duplicate within one week, across weeks after a kickoff change, with a pending time and in the previous snapshot only. Both refresh modes must reject duplicates before evaluation, coverage output or page creation. Check malformed values and files without references.

Compare a reassigned reference, a swap, removal and replacement. Verify the affected weeks, both directions of the swap and a nonzero comparison exit for changed links. Confirm equivalent integer and string IDs compare cleanly. Check that the report contains no reference values and that a former final stays separate from a new overdue listing.

## Frozen schedule rechecks · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_forward test_matchup_freshness test_coverage test_refresh`. Start with a single fully covered game and check that the terminal prints numeric zeros. Follow it with simultaneous starts needing the weekly file, the board or both. Include a changed matchup, an absent card, a missing weekly listing and files exactly 24 hours old at kickoff. Test the day endpoint and a start one microsecond later.

Compare both Performance selections with the coverage summary at build time. Advance across the autumn clock change so that a game leaves at kickoff as another enters the day. Check that the displayed IDs change even with equal counts. Keep the next affected start visible beyond the rolling day and verify that the underlying roster, grades and notes remain unchanged.

## Matched schedule alerts · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage test_matchup_freshness test_refresh`. Compare the two matched Kickoff priority counts in Data health with the football gap check at the build instant. Test one stale file, both stale, a stale game beyond the rolling day, an exactly 24-hour-old file and a start one microsecond beyond the day. Advance the clock through expiry and kickoff. Check the event IDs, the current source counts and the effect of a search on visible rows. The combined affected list must still include unmatched games.

## Elapsed board starts without weekly listings · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage test_refresh test_matchup_freshness test_forward`. Test the kickoff instant, one microsecond before the six-hour reminder, the exact deadline and the open 24-hour boundary. Include repeated and offset-equivalent times, distinct college IDs with leading zeroes and both input orders for an upcoming replacement. Check a rejected replacement too.

Confirm that the private review lists distinct times and escapes event IDs. The terminal should print aggregate counts and the next deadline only. Verify exit 3 at the deadline, a single alert for an unresolved frozen game, and unchanged weekly counts and grades.

## Frozen listing deadlines · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_forward test_matchup_freshness test_coverage test_refresh`. Test a missing ID with an archive score, simultaneous missing IDs and a second group one microsecond later with the same count. At each deadline the first group must move to due and the next filter must show the new IDs. Verify the next distant check, exact ID search, a pending start across the autumn clock change and a malformed weekly inventory.

Restore a matching listing, a different kickoff and reversed teams. All three leave the missing-ID group. Only the exact match may enter weekly score checks. Verify that weekly overdue counts and grades remain independent of the reminders.

## Original football forecast history · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh`. Check both league logs against synthetic checkpoint data in current refreshes and verify pinned runs skip the checkpoint. Reorder rows and columns, add an equivalent UTC suffix, append a later minute and move a complete college history to another week. Expect one reported ID change. Delete, duplicate or edit a flagged row, insert a backdated row, change the source, split or merge histories, attempt an ambiguous move or change an NFL ID. Each must stop before rendering without printing row content. Missing, malformed and unreadable files must also stop refresh.

## Comparing two board revisions · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh -k since_board`. Supply synthetic post-cutoff entries and flags in both leagues. Allow a next-minute append. Reject a backdated insertion during a quiet period, a change in the checkpoint minute, a deletion, a lost flag and a prior log extending past its own commit. Check wrong revision, invalid clocks, same revision, invalid CLI arguments and failure before output in every current mode. Confirm that matching later snapshots cannot conceal a change to the original history.

## Earlier starts missing from both schedules · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_coverage test_matchup_freshness`. Check the exclusive 24-hour lower boundary, exact kickoff, inclusive seven-day upper boundary, duplicate times and a later copy beyond the window in both input orders. Exercise leading-zero college IDs, untimed and out-of-window current listings, wrong seasons and invalid timestamps. A missing ID must trigger exit 3 once, with no identifiers in the terminal and no new result. Check overlap with frozen reminders and escaping in the private table.

## First review of a football board commit · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh -k current_checkpoint`. Accept the commit minute at second zero with later kickoffs. Reject the next minute at second 59 even if the review clock is later. Exercise both logs, flagged backfills, inconsistent week keys, an unreadable commit clock and times outside the original cutoff and review bounds. Confirm rejection before rendering or saving and check that no row details appear. Run the full refresh tests for pinned replay, original exclusions, week changes and the optional second checkpoint.

## Football board generation order · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh -k board_clocks`. Start with both schedules empty and valid logs. Move just one league backward at either comparison, including a current schedule that still improves on the original. Move each snapshot one minute past its own commit while keeping the review clock later. Require a fixed diagnostic before rendering or saving. Accept equal UTC minutes and different update times by league. Check malformed or repeated metadata, wrong seasons, identical revisions and pinned replay.

## Schedule changes with the same generation minute · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k same_minute`. Compare reordered games, equivalent UTC instants, additional copies, reversed teams, missing IDs and times, a microsecond change and college IDs with leading zeroes. Verify that unrelated fields stay out of the comparison. Check that the command prints only counts and returns exit 3 with `--fail-on-gaps` for a conflict alone. Verify the private table escapes values, handles unavailable fields, separates earlier and current records and leaves its inputs unchanged.

## Board comparison in Notebook · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_matchup_freshness -k notebook_board`. Cover duplicate rows, overlapping alerts, missing times, escaped team codes, leading-zero event IDs and entries from other seasons and leagues. Verify one count per saved ID, unchanged grades and no mutations. Exercise the change handler with exact ID search, result and weekly recheck filters. For browser review, expand a warning by keyboard, remove a flagged entry and check that a vanished selection returns to All entries. Switch leagues and confirm comparison selections stay local.

## Note edits on revised matchups · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_matchup_freshness -k note_only`. Cover navigation, a one-microsecond move, reversed teams, equivalent offsets, missing identity in an older backup, invalid probability input and a zero estimate. Verify that editing text alone cannot activate a reminder for a changed kickoff. Select the move option and check the reminder again. Compare the saved schedule with a revised weekly listing and a result. Expect no grade or estimate time for a note.

In a browser, tab to the checkbox on a changed note, toggle it with Space and save. Check the label at 360, 768 and 1280 pixels. Verify that the warning clears and the saved teams and time survive export and import. Existing estimates must never show the move checkbox.

## Weekly schedule commit times · December 28, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh -k weekly_commit`. Use a synthetic weekly final that passes standalone inspection at a later review time. A schedule commit before kickoff must reject that file. Check both leagues in coverage, football-only, full and pinned refreshes. An equivalent offset with fractional seconds within the commit second must pass. The next second must stop the refresh before evaluation or output.

Check a pending NFL playoff round, missing and duplicate timestamps, an invalid Git clock and a commit one microsecond ahead of the review. Error messages must omit source values. The existing collection tests also verify that unlisted weekly files remain unread.

## Archive scores and board commit time · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_evaluation -k archive_commit` and `PYTHONPATH=tests python -m unittest test_refresh`. Confirm both current and pinned collection use the selected board commit. With synthetic NFL and college archives, reject scores in commits before or exactly at kickoff, including equivalent offsets. A later commit can proceed to normal verification. Check a missing weekly score, duplicate event IDs, a reconstructed entry, incomplete and invalid scores, a null timestamp and a future commit.

Give a second week a zero-zero score and a kickoff one microsecond after the commit. A failure must preserve the earlier review’s conflict even if the first week now agrees. Check that errors omit event IDs and scores.

## Archive score changes across board revisions · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k archive_score_changes`. Use synthetic added, changed and deleted files. Check exact allowlisted reads, offsetting gains and losses, a zero-zero score, a same-winner revision, a fractional score near an integer, a changed college event ID, swapped teams, equivalent offsets and a one-microsecond kickoff change. Reject malformed earlier archives without printing their contents.

For distinct board revisions, compare the file-week counts in Data health with `--check-football --since-board SHA`. Add `--fail-on-gaps` and expect exit 3 for a loss, revised score or changed matchup. Additions alone leave this alert clear. Verify the table opens for warnings, labels each row and omits scores. With no changes, expect no table. Confirm current grading and the existing schedule checks remain independent.

## Weekly schedule checkpoints · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k schedule_checkpoint`. Check both league options separately and together with the board option. Reject malformed IDs, pinned comparisons, mismatched source revisions, a later prior commit, different seasons, dropped weeks and rollbacks of one microsecond. Include an empty NFL playoff round. Confirm reuse of the current commit needs no earlier fetch.

With equal file timestamps, change a kickoff, weekly score, NFL provider reference or college mapping. Confirm the coverage and Data health warnings identify only the affected weeks. An equivalent offset must stay clear. Check exit 3 with `--fail-on-gaps` and confirm current verification remains unchanged with the comparison present. Test the disclosure with a keyboard on desktop and mobile when Chromium is available.

Also advance each league’s weekly timestamp and revise a score. Expect a revision count even with no timestamp conflict. Balance a missing ID against a new one and a withdrawn score against an arrival. Move a college game from Week 0 into a newly indexed week, then introduce an overlapping kickoff. The move should count once under Week 0 and the overlap should stop the comparison.

Check that multiple warnings in a week trigger one affected week and exit 3 with `--fail-on-gaps`. New listings, moves, unscored schedule changes and score arrivals alone should leave this alert clear. Confirm the labeled table escapes values, expands for each warning and contains only counts and week numbers. Reject unexpected fields, duplicate week rows and invalid counts.

## Earlier board games that lose their kickoff · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k lost_kickoffs -k previous_board -k missing_previous -k notebook_board`. Cover board-only, weekly-only and shared untimed IDs, a Week 0 file, leading zeros, duplicate copies and a superseding time outside the window. Check the exact 24-hour and seven-day limits and adjacent microseconds. Reject inconsistent week references and duplicate warning IDs.

Check exit 3 with `--check-football --since-board SHA --fail-on-gaps`, aggregate output, frozen alert precedence and an unchanged synthetic verified result. In Data health, check the source labels and earlier times. In the notebook, select **Kickoff no longer listed** and check the same ID with a timestamp conflict counts once under **Any board warning**. Verify estimates and grades stay unchanged. Repeat with a keyboard when browser testing is available.

## Football archive forecast changes · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k archive_forecast_changes -k archive_score_changes -k since_board`. Use synthetic archives without scores. Compare exact decimal changes, equivalent offsets and freeze minute labels, changes to either or both fields, missing probabilities, reconstructed entries and changed matchup identities. Check additions one microsecond before, at and after the earlier commit time. Count simultaneous additions and losses separately.

Require exit 3 with `--check-football --fail-on-gaps --since-board SHA` for affected file weeks. Ordinary additions alone should leave this alert clear. Check that aggregate output excludes raw values and that the private table opens for warnings. Reject extra fields, duplicate weeks and invalid counts. Confirm the full synthetic review matches the baseline after removing only the warning counts.

## Matched football schedule limits · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage test_matchup_freshness -k matched_limit -k matched_alerts -k kickoff_priority_returns`. Include tied board and weekly limits, an earlier kickoff that stays fresh, a later kickoff outside the next day and an already stale game. Check exact 24-hour boundaries and microseconds across the Eastern time change. Exclude hidden, single-source and elapsed starts.

Use both Matchups shortcuts with a search and date applied. Check the Data health priority selection, cleared filters, row counts and keyboard focus. Let a file pass its limit between timer ticks, then reach kickoff. Verify focus stays on a visible control and an unsaved invalid estimate blocks navigation. Repeat in a browser when available.

## Recent board starts with unconfirmed weekly kickoffs · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage test_refresh test_matchup_freshness -k recent_board -k lost_kickoffs`. Include a pending Week 0 ID, a different missing ID with a leading zero, conflicting elapsed times and a later withheld replacement in both orders. Check the exact six-hour and 24-hour boundaries. Require a matching untimed weekly ID and week. Reject duplicate reminders and extra fields.

In Data health, verify the two schedule groups have separate counts, UTC times and deadlines. The pending group shows the week. Coverage must omit event IDs. Check exit 3 when due and a single alert when a frozen game already requires attention. With an original archive score and an untimed weekly listing, verify the entire review matches the baseline after removing the new reminder.

## Archive timestamps and forecast edits across kickoff · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_evaluation test_refresh test_matchup_freshness -k archive_commit -k previous_archive_clock -k archive_forecast_changes -k archive_score_changes -k since_board`. Use synthetic NFL and college records. Check a freeze one microsecond after the commit, the same UTC minute, an equivalent offset and a missing weekly listing. Include an earlier zero-zero score, unchanged and deleted files, a newly added file, duplicate board keys and a reconstructed copy in another week. Unchanged files must require no earlier Git read.

Check all three edit types with kickoff on either commit and one microsecond to each side. Timing counts must partition same-matchup changes. Reject inconsistent totals and partial fields. Confirm the private table escapes counts, omits timing for legacy comparisons and preserves warnings. Verify CLI output contains only aggregate changes.

## Weekly score rechecks · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k score_rechecks -k schedule_checkpoint -k overdue_kickoff`. Include two snapshots with identical listings but different generation times, a six-hour boundary within one microsecond, a repeated gap, a late zero-zero candidate, changed provider references, unavailable team keys, week moves and different IDs. Reject extra fields, duplicate weeks and counts exceeding current evidence. Confirm the private review matches its baseline after removing the comparison. Require just one existing overdue alert per affected ID.

Check **Review all** in Week 0 with existing filters and a current gap outside the comparison. Verify the displayed count matches the filtered rows, search and other filters clear, focus moves to the file timing filter and the return button restores focus to the original week. Clear the timing filter and confirm the return button hides. A week with only late arrivals should have no shortcut.

## Verification of added weekly scores · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k score_arrivals -k score_rechecks -k schedule_checkpoint`. Compare verified, missing, invalid and conflicting archive scores. Confirm a moved game is counted in its current week, while the event change stays under its earlier week. At 24 hours and one microsecond before it, require one result alert per unresolved game, including frozen games. Check exit 3 with an older arrival alone. Reject changed join keys and inconsistent counts. Remove the comparison and compare the remaining review to the baseline.

With no overdue games, use each **Added weekly scores** shortcut in Week 0. Include a previously unverified game in the same week and another in a different week. Check row counts, focus on the evidence filter, return to the original button and dismissal of the return action after a week change.

## Next-day refresh filters · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_matchup_freshness -k refresh -k matched_limit -k matched_alerts`. Include board-only, schedule-only, withheld and matched games across the autumn clock change. A kickoff exactly 24 hours away qualifies for the rolling day. A file exactly 24 hours old at kickoff still covers it. Check a game requiring both files, Week 0, a mismatched weekly listing and a file that enters the day one microsecond later.

Check that **Refresh needed for kickoffs in next 24h** respects unsaved edits, clears unrelated filters and focuses Kickoff priority. Compare board and week option counts with their deadlines before applying a search. At kickoff, check that a focused row leaving the selection returns focus to the filter. When the last affected game starts, a focused shortcut should return focus to **Check 7-day coverage**.

## Archive additions and losses around kickoff · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k archive_forecast -k archive_score`. In both leagues, compare an absent or incomplete record with a complete forecast, then reverse the revisions. Put kickoff exactly at each commit and one microsecond to either side. Give the incomplete record a different kickoff. Check the timing groups against the complete side, including missing files, Week 0 and unchanged score counts.

An addition crossing kickoff alone must trigger exit 3 with `--fail-on-gaps`. An addition between two pregame commits alone must stay quiet. Retain one warning per file week even with several losses. Check malformed counts, incomplete timing groups, legacy rows, escaped text and the separation of score and forecast warnings.

## Recent kickoff links · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_matchup_freshness -k recent_results -k early -k score -k gap`. Check simultaneous starts with IDs 2, 02 and 20, including Week 0. Verify an exact search clears an incompatible evidence filter while retaining the correct week. Confirm verified scores, ties and invalid reviews offer no result links.

Open an early check one microsecond before the deadline, then at the deadline without an intervening timer update. Confirm the appropriate list opens, a similar ID stays hidden, and keyboard focus reaches the search field. Test the return action with both kickoff sections closed. When a focused panel loses its last early game, verify that focus returns to the game without replacing another reminder search. Confirm the review data remains unchanged.

## Weekly file age for reminders · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_matchup_freshness -k reminder -k score -k early`. Use three files reaching 24 hours just before, exactly at and just after the six-hour check. Advance and rewind the clock without changing the list. Verify whole-list counts, row identity, focus when a game disappears, combined archive filtering and restoration after a forecast review. Opening an exact game clears incompatible filters. Missing weekly evidence must still allow search.

In a browser, select **Within 24 hours now** and focus a forecast button. Advance one microsecond past the file limit with the same games due. Check focus on **Weekly file age for reminders** and find the game under **Recent at check, over 24 hours now**. Confirm the build-time gaps and grades are unchanged.

## Freeze checks across kickoff changes · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k archive_forecast -k archive_score`. Move a kickoff earlier and later in both leagues. Put the opposite kickoff one microsecond before, exactly at and one microsecond after the freeze. Equality requires review. Check a reversed pair, a changed team, college IDs 02 and 2, a reconstructed record and a file containing both score and forecast changes.

In Data health, compare **Review changed kickoffs and identities** with the coverage lines. Identity changes plus the two directions must total Different matchup. Each freeze count must fit its direction. Reject partial groups, invalid counts and extra fields. Check Week 0, older summaries, escaped text and one forecast warning per affected file. Confirm that score counts and the frozen sample are unchanged.

## Next entry into the refresh plan · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage test_matchup_freshness -k refresh -k weekly_visibility`. Check unsorted ties across the board, Week 0 and another weekly file. Include a withheld start, an equivalent offset timestamp, a game exactly 24 hours away and one a microsecond beyond it. Verify each game counts once overall. Check that a duplicate listing hides uncertain file assignments.

In Data health, select **Next to enter 24h refresh plan**, search for an exact event and advance through entry. Check the total before search, keyboard focus as the selected row leaves, the next group and the new active file counts. Rewind and repeat across the autumn clock change. Confirm the coverage lines agree at build time and neither view changes the underlying records.

## Weekly score checks in the next 24 hours · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage test_matchup_freshness -k weekly_score_plan`. Compare the coverage output with Data health at build time. Test simultaneous checks in different weeks with one file exactly 24 hours old and another older by a microsecond. Verify that untimed games and weekly finals are absent, including unverified finals. Reject duplicate listings and suppress the panel for inconsistent inventory.

Advance across the autumn clock change, a new entry, scheduled kickoff and the exact six-hour deadline. Confirm that the last check leaving the focused panel moves keyboard focus to the recheck summary. Rewind to the build time and confirm the original groups return without changing any records.

## Week moves and timestamp regressions · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_rechecks test_matchup_freshness -k move -k schedule_checkpoint`. Advance both weekly files and move an untimed ID, a game with a new score and a rescheduled game to a destination one microsecond older than the original listing. Expect three warnings counted in one row. At equal times expect only the two edits. At one microsecond newer expect no cross-week warning.

Check both week numbers in preflight, exit code 3 with `--fail-on-gaps` for an isolated regression, and the expanded Data health table with escaped cells. Reject duplicate pairs, unknown weeks, extra fields and impossible counts. Confirm that fixtures, IDs and scores stay out of the aggregate warning.

## Verify added archive scores · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k archive_addition -k archive_score -k added_archive`. Check both saved reviews and coverage with a previous board. Compare agreement, disagreement and an overdue missing weekly score against a baseline without the comparison. All other evidence and grades must match.

Include duplicate college IDs, an incomplete score, a reconstructed entry, a missing listing and a team reversal. Check one microsecond before and exactly six hours after kickoff. Count ambiguous keys separately and flag each affected file once. The Data health table should open for overdue, conflicting or unmatched evidence. Verify no matchup keys or score values enter the comparison summary.

## Archive scores without weekly starts · December 29, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_evaluation test_matchup_freshness -k archive_schedule_gap -k recent_board`. Include a missing ID older than a day and an untimed Week 0 listing. Check the exact six-hour boundary, a deadline one microsecond later, an uncertain archive week and overlapping frozen and board reminders. The coverage text must omit game IDs and scores.

In the private review, check the table with and without a previous board. A duplicate college ID across files remains excluded even when one copy was reconstructed. Remove the duplicate, restore the weekly ID, then restore kickoff alone. Verify the warning clears without confirming a final. Reject inconsistent or duplicate rows and extra fields.

## Archive score identity conflicts · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k archive_start -k archive_schedule_gap`. Use a synthetic scored archive ID with a different future kickoff on both schedules, then reverse the teams at the same kickoff. Check kickoff itself, one microsecond before six hours, exactly six hours and a weekly final arriving early. Only the regular result gap should remain after either transition. Confirm no double alert on unmatched schedules, no change to verified outcomes and no score or ID in the aggregate.

Check the private page with matching, weekly-only and board-only cards. Verify the warning matches the full event ID, Data health shows both UTC times for timed conflicts, text is escaped and basketball is unaffected.

## Forecast freeze direction · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k archive_forecast`. Test both leagues with earlier and later times, a checkpoint one microsecond on either side of a freeze minute and exact decimal changes below float precision. Check the two totals separately and reject incomplete, negative, boolean or impossible counts. Confirm the private table escapes values, omits unavailable groups and leaves the existing alert active once per file week.

## Shared weekly refresh timing · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage test_matchup_freshness -k shared_refresh -k overdue_file -k refresh_by_file`. Test Week 0, multiple overdue games, a hidden start, exact six hours, a start just outside 24 hours and a schedule minimum one microsecond either side of the latest overdue check. Advance the device clock across the daylight saving change with filters hiding all rows. Verify the schedule target advances, the overdue set stays fixed and a mismatched ID prevents combined guidance.

## Scored archive matchup conflicts · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_coverage test_matchup_freshness -k scored_archive_mismatch -k archive_start -k missing_score_source_links`. Check one microsecond before and exactly 24 hours after kickoff, the six-hour transition, frozen result priority, weekly arrivals, exit 3 without a checkpoint and restoration of full agreement. Reject numeric flags and exclude reconstructed, unresolved, future or unscored archive listings. Check that the archive filter combines with evidence and week filters without revealing disputed scores.

## Added archive scores and weekly gaps · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k archive_arrival_gaps -k added_archive_scores -k archive_additions`. Include archive Week 0, moved games, lookalike IDs, older gaps, a score disagreement and the exact six-hour boundary. Reject duplicate or missing links, invalid file weeks and mismatched totals. Check that coverage omits event IDs. In Data health, use the keyboard to open each Review count, narrow by schedule week and return to the original count. A review without links retains its aggregate table.

## Weekly additions by earlier file time · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k score_arrival -k score_recheck -k scored_archive_mismatch`. Exercise Week 0 moves, one microsecond before kickoff, kickoff itself, one microsecond before six hours, exactly six hours and nonadvancing file times. Reconcile each verification category and the six-hour count. Reject injected results, duplicate groups, missing rows and invalid counts. Check older reviews without the table and confirm the breakdown adds no grading controls.

## Archive origin changes · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k archive_origin -k archive_forecast -k archive_score`. Check both directions, including offsetting changes, equivalent offsets, a one-microsecond kickoff change, a changed college ID, reversed teams, unresolved schedules and missing flags. Ensure incomplete rows can trigger exit 3 by themselves. Verify that compared and uncompared builds use identical current grading evidence, and that the accessible table contains only week numbers and counts.

## Forecast edits by commit timing · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k archive_forecast -k archive_score -k archive_origin`. Mix probability, freeze and combined edits in a single week for each league. Test equality with either commit and one microsecond on either side. Reject missing, negative or boolean cells, inconsistent row or column totals and impossible freeze movements even when both totals agree. Check that reports without the breakdown still render, pregame-only weeks omit the extra table and no probability values or event identifiers reach the output.

## Score checks before a schedule refresh · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage test_matchup_freshness -k refresh_score_checks -k shared_refresh`. Compare both leagues with tied checks, Week 0, an unrelated file, an untimed game and an overdue score. Put checks one microsecond before, at and after the first affected kickoff. Only the earlier check belongs in the preview. Advance and rewind the device clock with all rows filtered out. Verify the next deadline, missing inventory safeguards and unchanged results.

## New forecast exclusions · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k since_board -k new_exclusions`. Test the checkpoint minute, the next minute, duplicate UTC suffix variants, multiple games at one minute and backfills. Confirm separate counts for each league, exit 3 on additions alone, and rejection of a removed flag. Check that current appends cannot contribute to previous live counts. Reject inconsistent counts or extra fields before rendering. Compare the same review with and without the comparison metadata and verify identical grading evidence.

## Early archive score reminders · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k archive_waiting -k archive_arrival -k archive_additions_preserve -k added_archive -k recent_results`. Test a moved college listing with a leading-zero ID, a second score at the same kickoff, and an NFL listing one microsecond before and exactly at the six-hour boundary. Check mismatched counts, unavailable evidence, stale links, exact filtering and keyboard return. Confirm that only a rebuild can turn a pending check into an overdue gap and the log shows no event IDs.

## Forecasts across kickoff · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k archive_kickoffs`. Check the open lower and closed upper time boundaries, original listings in both leagues, exact decimal edits, incomplete forecasts, mismatched identities and unchanged files. Mixed file weeks should sort together with no extra Git reads. Reject inconsistent change totals, duplicate weeks and unexpected fields. Confirm unchanged gap status and an escaped, labelled table with counts only. Older reviews should omit the section.

## Seven-day refresh windows · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage test_matchup_freshness -k refresh_window -k next_refresh_entry -k weekly_visibility_age`. Exercise both football leagues, week zero, matched and hidden listings, simultaneous kickoffs, an exact 24-hour separation, a one-microsecond window, the seventh day and the autumn clock change. Check the separate deadline after the first tied starts. A search must preserve the full plan. As the clock advances, groups covered entirely by the daily plan should disappear. An ambiguous weekly assignment should suppress the proposed windows.

## Overdue result timestamps · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage test_refresh test_matchup_freshness -k overdue_snapshot -k overdue_kickoff -k weekly_score_follow_up`. Cover all four timestamp combinations, equality, microsecond boundaries, legacy reviews and invalid clocks. Check identical and changed files, mismatched teams, reconstructed records, inconsistent links and unchanged alerts. Confirm the timing filter combines with evidence needed and stays fixed as the device clock advances. Exclude unverified finals and games still inside six hours.

## Pending football forecasts · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_evaluation test_coverage test_refresh test_matchup_freshness -k pending_forecast -k recent_results -k probability_exclusion`. Check kickoff and the exclusive 24-hour boundary for both leagues, archive versus weekly keys, reconstructed and ambiguous records, excluded minutes, invalid probability fields and later schedule changes. Confirm the command line aggregates labels without event IDs and the page accepts every generated label, rejects mismatched evidence and supports older reviews. Supply the missing weekly final and check that the pending label clears while the existing exclusion still applies.

## Repository updates with older football files · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage test_refresh test_matchup_freshness -k schedule_commit -k overdue_snapshot -k shared_refresh -k football_collection -k refresh_by_file -k refresh_files_follow -k score_arrivals_reconcile`. Check both leagues and the board separately. Verify whole-second Git clocks against fractional file times and exact refresh thresholds. Exercise older reviews, future or invalid clocks, rolling daily windows, hidden games, simultaneous score checks and the combined overdue and evidence filters. Confirm that added revision metadata leaves score alerts and evaluation unchanged.

## New exclusions against earlier archive freezes · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k new_exclusions -k previous_archive_clock -k since_board`. Cover both leagues, shared minutes, exact matchups, reversed sides, changed board keys, fractional kickoff differences, reconstructed duplicates across weeks and games without finals. Check deleted, modified and unchanged prior files and ignore newly added records. Confirm older summaries remain readable, contradictory counts fail validation, and no individual timestamps, IDs or forecast values appear in the exclusion summary. Check that grades and gap totals stay unchanged.

## Review only newly reported weekly scores · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness test_coverage -k score_arrival -k weekly_addition -k archive_arrival -k scored_archive_mismatch`. Mix new scores and older gaps across pages in week zero. Check that the two evidence buttons open separate subsets, file timing narrows those subsets and the return button restores focus. Reveal an older event and keep its compatible filters. Check missing, duplicate, inconsistent and unknown links, including a moved game, and retain full-week navigation for older reviews. Verify the command summary contains no event IDs.

## Revised weekly scores and current archive evidence · December 30, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_rechecks test_matchup_freshness -k score_revisions -k score_arrival -k schedule_checkpoint`. Check all five changes, week zero, moved games, mismatched references, withdrawals, conflicting and missing archive results, and disjoint counts for additions and corrections. Verify the command and saved review paths, rejection of supplied outcomes and inconsistent groups, older summaries and escaped table cells. Changing the comparison alone must leave evaluations and gap alerts intact.

## Weekly refresh windows and separate checks · December 31, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage test_matchup_freshness -k refresh_score -k shared_refresh -k refresh_by_file -k weekly_score_plan -k refresh_files_follow -k next_refresh_entry -k schedule_commit -k weekly_visibility_age`. Check a score reminder one microsecond before, exactly at and one microsecond after the first affected kickoff. Keep ties, week zero, hidden games and the exact 24-hour endpoint. Exclude board-only games and unrelated weeks. Advance and reverse the clock across a deadline, a new entry into the rolling day and daylight saving time. Check invalid assignments and unchanged review data.

## Ungraded forecasts after the first day · December 31, 2026

Run `PYTHONPATH=tests python -m unittest test_evaluation test_coverage test_refresh test_matchup_freshness -k pending_forecast -k recent_results -k probability_exclusion -k gap_filter -k weekly_additions`. Check both leagues immediately before kickoff, at kickoff, on either side of the recent cutoff and after 30 days. Confirm the older counts exclude reconstructed records and separate missing weekly scores from cases missing both sources. Test exact ID reveal, combined age and forecast filters, clearing filters, invalid labels and mismatched IDs. Supply matching weekly and archive scores and check that the pending label clears while exclusions still apply.

## Withdrawn weekly scores · December 31, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k score_withdrawals -k score_revisions -k recent_results -k schedule_checkpoint`. Remove a weekly score while keeping the exact listing. Check matching and retimed archives before and at six hours and beyond one day. Compare grades, alerts and outcomes with a build without the comparison links. Cover Week 0 moves shared with score revisions, similar IDs, invalid counts, mismatched gaps, keyboard return and older reviews.

## Weekly files unchanged at two commits · December 31, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage test_refresh test_matchup_freshness -k identical_weekly -k schedule_commit -k overdue_snapshot -k shared_refresh -k schedule_checkpoint -k refresh_by_file`. Compare identical bytes, equivalent JSON with a whitespace change and equal commit times for both leagues. Check Week 0, a fractional generation time within a Git second, both six-hour boundaries and the rolling pregame minimum. Remove the board clock, try malformed or conflicting file evidence and verify that evaluations and alerts remain unchanged.

## Changed archives with missing scores · December 31, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k changed_archive_gaps -k archive_arrival -k archive_additions -k previous_archive_clock -k overdue_snapshot`. Check the two commit boundaries, Week 0, previous duplicates in unchanged files, differing keys and kickoffs, absent and partial results, reconstruction, and exact ID filtering with leading zeroes. Exercise both coverage and saved review output. Confirm the comparison cannot change evaluation or add alerts.

## Nearby kickoffs and unresolved results · December 31, 2026

Run `PYTHONPATH=tests python -m unittest test_coverage.AdjacentStarts test_matchup_freshness -k nearby -k AdjacentStarts`. Check the fall clock change, a microsecond interval, simultaneous starts, similar IDs, team order and conflicting or duplicated evidence. Confirm that an archive score without a weekly final stays unverified on both sides of six hours. Run `python tests/context_browser.py` with Chromium. In Nearby weekly starts, open the result evidence with Enter, dismiss it with Escape and check focus, draft contents and file ages.

## Weekly games from football Rankings · December 31, 2026

Run `PYTHONPATH=tests python -m unittest test_matchup_freshness -k ranking_schedule`. Check overlapping team names, week zero, simultaneous games, the 24-hour freshness and seven-day coverage limits, hidden games, pending times and the six-hour result boundary. Try duplicate IDs, mismatched clocks and stale card or evidence links. Verify that basketball rankings stay unchanged.

Run `python tests/context_browser.py` with Chromium. In Rankings, narrow a team search, change the sort, open Schedule and inspect an overdue result. Press Escape twice and check both focus returns and unchanged controls. Open the schedule again and launch a different matchup. Check the selected ID and keyboard focus at each width.

## Full board coverage from Rankings · December 31, 2026

Run `PYTHONPATH=tests python -m unittest test_matchup_freshness -k ranking_schedule`. Check both directions of the source age difference at 24 hours and one microsecond over. Verify the seven-day cutoff, board-only college cards on both sides, overlapping IDs, reordered teams, withheld starts, absent entries and invalid evidence at click time. The weekly rows should survive missing board comparisons.

In `python tests/context_browser.py`, check that the extra college card opens separately from weekly games and carries no weekly update. Verify the later withheld and missing entry labels and test focus return at each viewport.

## Open football schedules and weekly evidence · December 31, 2026

Run `PYTHONPATH=tests python -m unittest test_matchup_freshness -k ranking_schedule -k nearby`. Check kickoff, six hours and the weekly file age at the deadline, including a one-microsecond difference and the Eastern fall clock change. Moving the clock back should clear the prompt without changing evidence, notes or grades. Exclude board-only games, unverified finals, conflicting gaps and games already overdue at build.

Run `python tests/context_browser.py` with Chromium. Open Schedule from Rankings, then the early result's evidence. Check that both show the due reminder alongside the original status and Escape returns focus without horizontal overflow.

## Board and forecast times on local replay · December 31, 2026

Run `PYTHONPATH=tests python -m unittest test_evaluation test_refresh -k replay_commit -k current_checkpoint -k board_clocks -k archive_commit`. Exercise both leagues at the commit minute, with an equivalent UTC offset and after the cutoff. Include flagged, reconstructed and post-kickoff rows. Confirm failure leaves earlier verification evidence intact and reveals no row contents. Rebuild a complete schedule with a newer board generation minute and no result gaps. It must fail even without a coverage report. Restore the original files and compare the replay with the original review.

## Football input files on replay · December 31, 2026

Run `PYTHONPATH=tests python -m unittest test_refresh test_evaluation -k replay_files -k football_collection -k archive_replay -k replay_commit`. Check pinned and current collections. Edit a weekly final, archive score or log entry without advancing the clock. Remove a college exclusion, change an optional file or add an empty archive week. Each replay must stop before replacing earlier evidence or rendering a partial report. Restore the bytes and compare with a legacy replay at the same build time.

On private inputs, check the collected file checksums independently. Compare both normalized snapshots and the coverage lines at one instant with and without the new mapping. Keep the mapping out of HTML and logs. The existing frozen snapshot digests remain part of the cohort checks.

## Replay schedule coverage and source times · January 1, 2027

Run `PYTHONPATH=tests python -m unittest test_refresh -k replay_week_files -k remote_week_gaps -k collection_reads_only -k football_collection -k schedule_commit -k identical_weekly_file -k score_arrivals_reconcile`. Compare coverage from a refresh, a legacy folder with supplied names and a replay with only the recorded names. Include zero-padded aliases, an excluded file inside the index range and a genuine gap. Confirm that no excluded content is fetched. Check missing leagues, duplicates, invalid names, extra local weeks and conflicting lists. A failure must leave prior coverage intact.

Use equivalent UTC offsets for the ratings and NFL report clocks. Keep fractions in the commit second and reject a timestamp one second later, even when the other league has a later commit. Compare grades and score arrival counts with the baseline.

## Weekly file warnings in private comparisons · January 1, 2027

Run `PYTHONPATH=tests python -m unittest test_matchup_freshness -k week_file_warnings`. Check two snapshots with identical events and changes to gaps, padded aliases and files outside the indexed range. Test Week 0, pending NFL rounds, duplicate filenames, an alias alongside its canonical file, missing legacy metadata and a malformed second upload after a valid comparison. Verify the original notebook and verified counts remain intact.

In a browser, open Data health → Compare weekly schedules and results. Check that changed warnings expand automatically and that unchanged warnings can be opened with the keyboard. Verify each affected week has a row heading and that the table scrolls inside its labeled region on a narrow display.

## Football ratings and subsequent starts · January 1, 2027

Run `PYTHONPATH=tests python -m unittest test_matchup_freshness -k rating_starts`. Cover the microsecond before generation, the generation instant with an equivalent time offset, simultaneous starts, the six-hour reminder boundary, the build instant and missing kickoff times. Verify scores in away–home order, including a loss and a tie. Check that a changed score or mismatched gap prevents an unsupported result or link.

In Rankings, narrow the team search and expand **Weekly starts since ratings update**. Verify that a shared game appears once. In a rated matchup with an unsaved draft, open **Review result evidence** with Enter. Escape should return to the trigger without changing the draft. Confirm that other teams’ games stay out of the matchup and that basketball is unaffected.

## Ungraded forecast comparison · January 1, 2027

Run `PYTHONPATH=tests python -m unittest test_matchup_freshness -k ungraded_forecast`. Synthetic reviews cover a changing warning with zero weekly changes, checks recorded on one side, exact kickoff and six-hour boundaries, reversed teams, score arrivals and withdrawals, unresolved codes and malformed checks.

In Data health, compare two saved football reviews with the same elapsed, unscored game. Open **Ungraded forecast checks**, filter by the current warning and enter its event ID. Confirm the jump button identifies a hidden match when the filter excludes it. Clear the filter and confirm both checks and the current score status appear.

## College placeholder keys · January 1, 2027

Run `PYTHONPATH=tests python -m unittest test_coverage.PendingOpponents test_rechecks.Rechecks -k placeholder -k missing_key`. Verify that a school with a placeholder key cannot disrupt a valid listing sharing its abbreviation. Check both missing sides on a verified score, a pending opponent, a malformed key, a restored key beside a genuine team change, and a placeholder edit without a newer file timestamp.

For a private replay, compare the preflight summary, weekly listings, team mappings and key availability index at the same clock and source revision. Keep source files and mappings outside the repository.

## Removed weekly kickoff times · January 1, 2027

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k lost_kickoff -k schedule_checkpoint_move -k unknown_kickoffs`. Check the newer-file alert, a move from Week 0, duplicate or inconsistent metadata, precision of earlier starts and continued exclusion from overdue totals. Confirm exit 3 and no IDs in command output.

In Data health, check that **Weekly schedule since revision** opens on a removed time. Use **Review week** with a conflicting team search and file age filter. Confirm that only the current ID appears, the age filter resets and focus moves to the week selector. The ordinary week link should clear the ID search.

## Changed weekly kickoff times · January 1, 2027

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k shifted -k lost_kickoff -k schedule_checkpoint`. Verify that equivalent offsets cause no warning and a one-microsecond change does. Include moves to Week 0, an updated listing beyond the seven-day window, scored records, duplicate IDs, mismatched current times and combined totals with removed kickoffs. Check exit 3 and aggregate-only output.

In the private weekly revision panel, compare both UTC times and the destination file timestamp. Check equality at each kickoff in both shift directions. Confirm that the warning opens automatically and that a prior review without the new rows still renders.

## Verified additions to weekly scores · January 1, 2027

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k verified_arrivals -k score_arrival -k added_weekly -k score_revisions -k score_withdrawals`. Include ties, an away loss, a move from Week 0, file clocks one microsecond apart at six hours, a missing team mapping, duplicate IDs and a reversed score. Confirm the command omits IDs and the comparison cannot inject results through revision metadata.

In a private comparison, open Data health → Weekly schedule since revision → Verified additions. Check keyboard access to the table and horizontal scrolling at 360 px. Compare the away and home scores with the current weekly results and both timestamps with the files. Confirm that conflicting scores remain under result gaps and that an older review without detail rows still shows totals.

## Missing weekly IDs · January 1, 2027

Run `PYTHONPATH=tests python -m unittest test_refresh test_matchup_freshness -k missing_listings -k schedule_checkpoint -k lost_kickoff -k shifted`. Test an equal number of additions and removals, Week 0, leading zeroes, reversed teams, unknown times, a one-microsecond difference and a previously scored game. Reject repeated IDs, IDs still in another week, incorrect weekly totals and injected evidence. Check that grades, result gaps and command privacy remain unchanged.

In Data health → Weekly schedule since revision, inspect Missing weekly IDs with keyboard navigation at 360 px. Confirm that the earlier file shows score presence only and each coincident ID stays in its own week. Compare the board status with elapsed, untimed and upcoming copies of the same ID.

## Forecast checks for unverified finals · January 1, 2027

Run `PYTHONPATH=tests python -m unittest test_evaluation test_refresh test_coverage test_matchup_freshness -k unverified_forecast -k pending_forecast -k ungraded_forecast -k recent_result`. Use synthetic weekly finals with absent, incomplete, invalid and conflicting archive scores. Check that the warning remains visible past 24 hours and that no outcome, grade or probability exclusion is counted before agreement. After agreement, verify the result and retain any applicable forecast exclusion.

Compare two private reviews through a weekly score arrival and withdrawal. Verify that the overdue and unverified filters remain separate and that older reviews missing the new field show only the recorded side. Reject extra IDs, unknown labels, partial sets and checks assigned to the wrong score status. Check that command output contains only aggregate counts.

## Score checks in later refresh windows · January 1, 2027

Run `PYTHONPATH=tests python -m unittest test_coverage test_matchup_freshness -k refresh -k weekly_score_plan`. Exercise Week 0, tied checks, an untimed game, a different week and both sources. Check reminders exactly at the schedule minimum and one microsecond before, at and after the first affected kickoff. The latest eligible check sets the combined minimum. Checks tied with the deadline require separate review.

In Data health, open the later windows with a search that hides all games. Verify that the plan still covers the full schedule. Advance across a daylight saving change and the instant the last kickoff enters the rolling day. The daily plan should take over without losing the combined time. An inconsistent weekly inventory must suppress score advice.

## Unverified final timing · January 1, 2027

Run `PYTHONPATH=tests python -m unittest test_coverage test_matchup_freshness test_refresh -k snapshot -k gap_filter -k overdue_kickoff -k changed_archive_gaps -k unverified_forecast -k score_shortcuts -k score_file`. Synthetic cases cover equality at kickoff and at the weekly update, microsecond differences, missing metadata, contradictory timestamps, invalid scores and recorded disagreements. Confirm the command contains aggregate counts only and the input review stays unchanged.

In Data health, open a review with unverified finals and no overdue games. Combine the board commit timing filter with **Scores disagree**, expand the UTC evidence in Status and check that advancing the device clock leaves the same games selected. Check the weekly evidence dialog from Performance. Repeat with both overdue and unverified results and confirm the six-hour timing choices still apply only to overdue games.

## Disputed kickoff freeze timing · January 1, 2027

Run `PYTHONPATH=tests python -m unittest test_coverage test_evaluation test_refresh test_matchup_freshness -k archive_mismatch -k scored_kickoff -k forecast_survives -k freeze -k missing_score_source_links -k archive_conflict`.

In a synthetic review with differing kickoffs and identical teams, filter **Archive status** by the freeze timing and expand **Kickoff only**. Check both kickoff orders, exact equality and a one-microsecond difference. Check that reversed teams, ambiguous IDs, reconstructed scores and old reviews without timing evidence never gain a timing label. Verify the weekly summaries omit raw freeze minutes and the games remain ungraded.

## Split schedule windows · January 1, 2027

Run `PYTHONPATH=tests python -m unittest test_coverage test_matchup_freshness -k refresh -k later_score -k next_refresh_entry -k weekly_visibility_age`.

Check both the command summary and the seven-day Data health plan. Include a tight group with several distinct starts, all-tied games, a tied best split, a one-microsecond change and a clock advance that changes the preferred split. Confirm that tied starts never separate. A weekly reminder at the first deadline counts toward the second update, one at the second deadline stays separate and another week’s reminders never enter the plan. Confirm no score reminders appear on board files.

## Forecast checks in score reminders · January 1, 2027

Run `PYTHONPATH=tests python -m unittest test_matchup_freshness test_coverage test_evaluation test_refresh -k reminder -k pending_forecast -k unverified_forecast -k score_link -k next_score -k early_file -k recent_result -k weekly_score_plan`.

Check exact IDs with leading zeros, distinct checks a microsecond apart, archive and forecast filters together, missing or damaged evidence, direct event links and a round trip through Performance. Advance the device clock across six hours and then reverse it. Confirm the filter follows the saved labels, count changes reflect only the displayed evidence and the snapshot never changes. Test the last exact search moving to reminders with another search already active. Keyboard focus should reach the destination search on activation or return to the check heading when the shortcut expires.

Also set board commits before kickoff, exactly at kickoff, between kickoff and the six-hour check, and at or after the check. Confirm **Review commit timing** counts and filters both lists, missing commit metadata produces **Timing unavailable**, and clock movement does not alter the labels or the underlying review.

## Board data snapshot timing

Run `PYTHONPATH=tests python -m unittest test_matchup_freshness -k score_reminder`. Include a board commit after the six-hour check with `boardDataGeneratedAt` exactly at kickoff. Confirm the row and **Board data timing** filter say **At kickoff** even though **Review commit timing** says **At or after score check**. Confirm an older review without `boardDataGeneratedAt` says **Timing unavailable** and remains searchable. Supply a snapshot after the build or after the board commit, then missing or malformed build or commit metadata, and confirm the UI withholds the category as **Timing unavailable**. Confirm the board-data select references its help text for keyboard and assistive-technology users. Run the full build and test suite after changes to the audit schema.

For `--coverage`, confirm a review with `audit.boardDataGeneratedAt` prints a separate **Board data snapshot** line and rejects a value that differs from the built board timestamp. A later **board commit** remains a Git-tree clock only.

Also set the browser's normalized board `generated` timestamp to a different valid instant from `boardDataGeneratedAt`. The **Board data timing** select and row must say **Timing unavailable**, remain searchable, and never expose the stale category. Restore equality and confirm the existing kickoff boundary labels return.

For the same reminder fixtures, keep a valid snapshot and commit relation, then move the commit before the snapshot, move the snapshot after the build, and make the normalized board timestamp differ from `boardDataGeneratedAt`. Confirm both **Review commit timing** and **Board data timing** say **Timing unavailable** and the reminder remains searchable. Restore the clocks and confirm the commit timing categories return.

For archive identity conflicts, include kickoff-only and team-code/order differences in synthetic reviews. Confirm `--coverage` reports both aggregate categories without event IDs, team names or scores. Keep the games unverified until the weekly event ID, ordered teams, kickoff and score agree with the original archive.

Confirm the **Review commit timing** select in both reminder lists has an `aria-describedby` reference to its dedicated help text. The text must explain the commit-versus-snapshot distinction and state that it cannot verify a score or change grading.

For commit-timing provenance, cover both a legacy review with no `boardDataGeneratedAt` property and a review that explicitly sets the property to `null`. The former keeps compatibility; the latter must remain **Timing unavailable** and searchable rather than receiving a commit timing category. Restore a valid snapshot and confirm the existing kickoff and six-hour boundary labels return.

Confirm archive-status selects in score reminders, result gaps and audit comparisons reference their dedicated help paragraphs with `aria-describedby`. The text must explain that archive status compares the original archive with the weekly matchup and that an archive score alone cannot verify a final or change grading. Keyboard and screen-reader users should receive the same evidence boundary as the surrounding prose.

For a later CFB weekly snapshot, compare finals with the original archive by exact event ID, ordered teams, kickoff and score. Verify that exact agreement is reported as source reconciliation only: no weekly score is imported into the build, no grade or cohort count changes, and result promotion still requires the normal review pipeline. Also retain a synthetic missing-archive-score case to verify that a non-match remains an unverified result gap.
