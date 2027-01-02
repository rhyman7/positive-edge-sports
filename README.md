# Positive Edge Sports

Every game has a line. We find the edge.

## Current season · private research

Use Git and Python 3.11+ with time zone support. Run from the checkout. On Windows, double-click **refresh_windows.cmd** or run the command below in PowerShell.

    py -3 refresh.py

NFL and college football checks compare confirmed starts with each week's published date range in Eastern time. The NFL check also compares each listed day and time with its kickoff timestamp. If a weekly date range fails validation, check that the season index and weekly file came from the same revision. If Python reports that the Eastern time zone is unavailable, install the free IANA time zone data in the same environment with `py -3 -m pip install tzdata` on Windows or `python3 -m pip install tzdata` in a virtual environment on macOS or Linux. A conflicting date or time needs a corrected source file.

If a refresh reports a week **generated after commit**, keep the last successful review. Compare that week’s `generatedAt` in UTC with the committer time of the selected NFL or college schedule revision. A weekly file dated beyond that second can make an old schedule look current or put a final in a pregame snapshot. Retry with a corrected revision. Waiting for the displayed time to pass cannot resolve the inconsistency.

If a refresh reports **archive score at or before kickoff**, keep the last successful review. Compare the archived kickoff with the selected football board commit time in UTC. A complete score was already present in a revision dated at or before that start. Check the game identity, start time and source history before retrying. A later weekly final alone cannot resolve this conflict.

If you see **archive freeze after board commit**, the recorded pregame freeze minute falls after the commit that contains it. Keep the last successful review and check the archived time against the source history in UTC. With `--since-board`, **Previous** identifies a problem in the earlier revision. Both timestamp checks include unchanged weeks. A newer commit alone cannot resolve an impossible earlier timestamp.

If you see **Overlapping NFL kickoffs**, check whether the same club appears in two weekly files at the same instant. A moved game can have different IDs because the NFL ID includes the week. Compare the original and destination weeks from the same revision. Keep the previous review until the source resolves the conflict.

If you see **Overlapping college kickoffs**, check for one school listed in two games at the same instant. Compare the team keys on both sides of each game and check for a rescheduled game left in another week. A missing opponent does not prevent checking the named school. Keep the last good review and wait for corrected weekly files before grading.

On macOS or Linux run `python3 refresh.py`. The builder reads five public repository revisions, validates fields and writes a new standalone HTML file in the PositiveEdge folder under your home directory. Open it locally. A refresh takes multiple network requests. No subscription, account, GitHub write permissions or runtime network calls are needed. Check source terms before use. Keep the generated file outside public repositories and hosting.

- Matchups, team rankings, adjusted statistics and context across NFL, CFB, NBA and men's college basketball
- Research lab with date filters, opponent histories, sample sensitivity and saved filters
- Football performance with paired model and market scores, calibration, changes at two horizons and coverage checks
- Local notebook, personal probabilities and a pause control

Every private refresh checks the football schedule, missing results and frozen forecasts before creating the page. If you see **Inconsistent football review**, keep the previous review. Check for duplicate matchup IDs, swapped teams and conflicting kickoff or file times across the schedule and board, including later games. Compare each week’s game and score counts with its listings, even when the season totals match. Check the next and latest kickoffs, the oldest overdue game and the timestamps on empty NFL playoff files. Check result evidence for both leagues. For a frozen review, confirm both original files are intact. The refresh rechecks the complete roster and each source’s scores against the pinned forecasts and verified weekly results before saving. The `--coverage` option controls whether the summary is printed after a successful save.

To check football without saving a page, run `py -3 refresh.py --check-football` on Windows or `python3 refresh.py --check-football` on macOS or Linux. This reads the NFL, CFB and football board repositories, checks both leagues and prints aggregate coverage after removing the temporary files. The timestamp is in UTC. A successful check can still show unmatched starts, old files or missing scores.

For a script that needs to distinguish current gaps from a failed refresh, run `python3 refresh.py --check-football --fail-on-gaps` (Windows users can substitute `py -3`). This option works only with current files and saves nothing. Exit **3** means both leagues passed validation and one or more checks need attention. Read the last lines for counts by league.

- **Schedule** covers the next seven days. Check unmatched IDs, including rejected board starts and frozen games missing their weekly listing. For matched games, refresh if either file is over 24 hours old now or will exceed that age by a kickoff in the next 24 hours.
- **Recent board IDs still missing weekly listings** flags a separate schedule gap six hours after a board kickoff, until 24 hours have elapsed. An existing frozen alert for the same ID takes precedence.
- **Recent board IDs without weekly kickoff times** uses the same six-hour check when the weekly file still lists the ID but leaves the time unconfirmed. This counts as a schedule gap. The game stays out of overdue score counts.
- **Weeks needing listing or score review** counts weeks with a missing listing, a withdrawn or revised weekly score, or a scored matchup that could no longer be confirmed across revisions. This warning works with either schedule checkpoint, even after a file update. A week can also have a separate timestamp warning.
- **Weekly IDs with changed kickoff times** counts IDs with two different confirmed times across the selected weekly revisions. The alert works with `--since-nfl SHA` or `--since-cfb SHA`, including when the new file is fresher and both schedules agree on the current kickoff.
- **Weekly IDs losing kickoff times** compares the current weekly schedule with `--since-nfl SHA` or `--since-cfb SHA`. It counts IDs that kept a listing but lost a confirmed kickoff, even if the file is newer. This warning can overlap with a board or week move warning.
- **Weekly timestamp conflicts** requires `--since-nfl SHA` or `--since-cfb SHA`. It counts file weeks with schedule or result changes despite an unchanged update time. Check the listed weeks against the earlier revision.
- **New forecast exclusion minutes** requires `--since-board SHA`. It counts distinct UTC minutes newly flagged for that league, even if no archive records changed. Open **Data health → New forecast exclusions since the previous board** to compare the earlier live log and archived forecasts at those minutes.
- **Archive weeks needing forecast review** requires `--since-board SHA`. It flags losses, changed probabilities, changed freeze times, different matchups and additions observed in a newer commit at or after kickoff. This includes comparisons that span kickoff. Each affected file week counts once, independently of the score warning.
- **Archive weeks needing score review** requires `--since-board SHA`. It counts each file week with a lost score, revised score or different matchup once. New scores alone do not trigger this alert. Review weekly evidence separately.
- **Board timestamp conflicts** requires `--since-board SHA`. If two schedules differ despite the same generation minute, the check flags the affected league once. Open **Data health → Different schedules at the same timestamp** to compare the rows.
- **Previous board IDs now without kickoff times** requires `--since-board SHA`. It flags an earlier timed ID that remains listed but has no kickoff on either current schedule. A frozen alert for the same ID takes precedence.
- **Previous board IDs absent from both schedules** requires `--since-board SHA`. It flags an earlier ID immediately if it has vanished from both the current board and every indexed weekly file. Existing frozen alerts take precedence for the same ID.
- **Results** include every weekly score missing six hours after kickoff and every disagreement between recorded scores for the same matchup, regardless of age. The check counts other unverified weekly finals for starts in the past 24 hours and other unresolved frozen games at least six hours past kickoff. Each result appears in one alert category.
- **Older finals with archive matchup conflicts** flags weekly finals at least 24 hours past kickoff when a scored original archive entry has a different kickoff or team listing under the same ID. A frozen result or unmatched schedule alert takes priority. This check works without a previous review.
- **Other added weekly scores needing archive confirmation** uses `--since-nfl` or `--since-cfb`. It flags newly scored matchups at least 24 hours past kickoff that still lack archive confirmation and have no frozen result or scored matchup alert. Keep the earlier checkpoint to follow unresolved additions across refreshes.

Exit **0** means none of these checks fired. Review untimed games, gaps in week numbering and older finals lacking archive confirmation separately. Even an empty upcoming slate can return 0. Exit **1** indicates a read or validation failure and **2** indicates invalid arguments.

In the private football review, choose a score alert near the top of the page to open the matching games across all weeks in **Data health**. **Weekly final needed** means an overdue game has a matching archive score. **Both sources needed** means an overdue game also lacks a usable archive score. **Scores disagree** requires two recorded scores for the same teams and kickoff. Check both files before grading. The shortcut clears earlier result filters and focuses the evidence selector. **Back to score alert** returns to the button for the selected category.

To save a football review when basketball data is unavailable, use `--football-only --coverage` instead of `--check-football`. The default refresh still requires all five repositories. Use `--coverage` alone to print the same football summary after saving the full review. Reserve `--pinned` for historical replay.

The summary shows how many weekly starts match the board over the next seven days. Look at each week for schedule-only cards, hidden games and files that need refreshing. Board-only cards are listed separately.

Check **Outside season index** and **No index entry or file** even when every listed start matches. The first warning lists weekly files the refresh skips. The second shows numbers between indexed weeks for which neither an entry nor a file exists. A numbering gap alone cannot tell you whether games were scheduled. A missing required file stops the refresh, even if a similarly named file exists. Check the season index and weekly filenames at the same revision.

Use **Matched at build** and **Matched at kickoff if unchanged** to see how many matches have two recent files. A game with two stale files counts once under **both**. These lines cover only weekly starts matched to the board in the seven-day window. Matching teams and kickoff do not guarantee fresh data.

Read **Unmatched file age** for the full seven-day window. Each line groups starts by when the file reaches its 24-hour limit. Check files already over the limit first, then those that will cross it before kickoff without an update. Check the weekly file for schedule-only and hidden starts. Check the board for board-only starts.

Look for **Next unmatched kickoff** in the coverage report. It groups games at the same instant and separates schedule-only cards, hidden weekly starts and board-only games. The next line counts those categories across the next 24 hours, including the boundary. Both lines use the build clock.

**Next kickoff needing refresh** gives the earliest affected kickoff if the files stay unchanged. It counts games needing the weekly file alone, the board alone or both files refreshed. The last count covers affected kickoffs in the next 24 hours. Look under **Schedule freshness** for each file’s 24-hour limit.

**Refresh in next 24h** lists each affected file once, in order of the first kickoff that needs it. Get the file before that start. Its generation time must be at least as recent as the timestamp shown to cover the last affected kickoff in the next 24 hours. If the file has only been updated enough for the first game, run the check again to see what still needs attention. The times are in UTC.

If **Commit reached the schedule minimum, file did not** appears, the selected repository update is recent enough but still contains an older weekly file or league board. Check the generation timestamp before using a replacement. A change elsewhere in the repository cannot extend coverage.

The scheduled starts table in **Data health** shows the same guidance under **Files to refresh in the next 24 hours**. The list advances with the device clock and includes games hidden by filters. A game needing both files counts under each. A newer file still needs to pass schedule and score checks.

When a weekly file also has overdue scores, **Schedule and overdue checks** gives one generation time for both tasks. Use a file generated at or after that time and obtain it before the first affected kickoff. The combined target covers the last affected kickoff’s 24-hour freshness requirement and the latest six-hour score check already due at build time. Check each missing final against the archive even if the file meets the target.

**Score checks before refresh deadline** lists six-hour reminders for the same weekly file after the review was built and strictly before the first kickoff needing that file. Data health shows how many reminders have passed and the next check time. Rebuild to confirm each result. Keep the original refresh deadline even if a final is missing. A check due exactly at kickoff requires a separate review.

**Combined file window** shows when one weekly update could cover both the schedule and all six-hour checks before the deadline, including overdue games. If that leaves too little time, get the schedule first and check scores separately. Verify each score against the archive.

**Separate score checks in next 24h** counts games whose six-hour checks fall at or after the first affected kickoff. A pregame file cannot cover those check times. The first time includes the number due together. For example, if the schedule needs an update before noon, a check due at noon needs another review, even if the pregame file is recent.

For the rest of the seven-day schedule, open **Data health → Later refresh windows for the seven-day schedule** or look for **Later refresh window** in coverage. Each line groups kickoffs one replacement file could cover. Get it before the first affected kickoff, with a timestamp at least as recent as the last kickoff minus 24 hours. A game needing both files appears under each. The count in the next 24 hours overlaps the daily plan.

For weekly files, **Later weekly checks** flags six-hour score reminders that fall after the schedule minimum and before the first affected kickoff. To cover both tasks with one update, use a file generated at or after the last of those reminders and obtain it before kickoff. **Later weekly deadline** counts reminders due exactly at kickoff. Review those scores separately. Keep the individual reminders even if you plan a combined update. The timing alone cannot verify a score.

If the shared window is short, use **Split schedule**. The planner tries every break between distinct kickoffs and picks the one that gives the shorter update window the most remaining time. Games starting together stay together. Each group has its own earliest acceptable generation time and strict collection deadline. The page recalculates the split as time passes. Rebuild to check actual file updates.

Keep the original score reminders. The first split file can be older than the single-file minimum, so check its timestamp against each earlier reminder. **Split weekly checks** gives the latest check time from the first deadline up to, but excluding, the second. A second file generated at or after that time can cover those checks. A reminder due exactly at the second deadline needs a separate review. Never delay a pregame refresh to wait for scores.

Look for **Next entry into 24h refresh plan** in coverage or Data health to see the first affected kickoff beyond the current day. The entry time is exactly 24 elapsed hours before kickoff. A replacement generated at that instant still meets the age limit at kickoff. Keep any earlier deadlines for games already in the plan.

Choose **Kickoff priority → Next to enter 24h refresh plan** to find all games tied at that instant. Each game counts once overall and once for each file it needs. At entry, those games move to **Affected kickoffs in next 24h**. The preview advances within the original seven-day window. Rebuild to see schedule or score changes.

On **Matchups**, choose **Refresh needed for kickoffs in next 24h** to open all affected starts in **Data health**. The shortcut shows the first affected kickoff in Eastern time and counts each game once. It covers all dates and searches, including games missing from Matchups. It disappears when no remaining kickoff in the next day needs an update.

Under **Kickoff priority → Files needed in next 24 hours**, choose **Board** or a specific week. Choose **Board** to see only games that need a newer board, even when their weekly files are current. Choose a week to see which games need that weekly file. Each count covers the full day before other filters. A selected file stays selected when its count reaches zero. **Clear filters** returns to the full schedule.

In **Data health**, open the scheduled starts table and choose **Kickoff priority → Next kickoff needing refresh** or **Affected kickoffs in next 24h**. A game counts once even if both files will be over 24 hours old. A withheld game uses the weekly kickoff and file. A board-only game uses the board. Both choices work even when every weekly start matches the board.

On **Matchups**, choose **Next 24-hour limit** to review the matched starts that will lose freshness first. **Review stale matches** opens those already affected. Both shortcuts cover the original seven-day window across all searches and dates. They open Data health with **Kickoff priority** focused and other filters cleared. Times advance with the device clock. The snapshot itself does not refresh.

In **Data health**, select **Matches · Next 24-hour file limit** to follow the earliest remaining limit. The older of the board and weekly files determines the limit. The summary includes all ties and the first affected kickoff. Games starting exactly at the limit stay within 24 hours. After the limit passes, the filter advances and the earlier group moves to **Matches · Stale now** until kickoff. In command-line coverage, **Next matched file limit** reports the same calculation at build time. Each match counts once even if both files reach 24 hours together.

For matched games, choose **Matches · Stale now** to find upcoming starts with either file already over 24 hours old. The summary identifies which sources are stale now. **Matches · Expiring by kickoff in next 24h** shows starts in the next day where both files are recent now but at least one will be too old at kickoff. These two choices correspond to the matched schedule alerts from `--check-football --fail-on-gaps` at build time.

Use the unmatched options under **Kickoff priority** to see the next group, the next 24 hours or all remaining unmatched games. The choices update with the device clock within the original seven days. Other filters narrow the rows after the page finds the next kickoff. Clear filters to review the whole window again, including elapsed starts.

Check **7-day window entries in next 24 hours** even when every current start matches. These games kick off more than seven and at most eight days after the build. Each week shows the first time a game will enter the window in UTC, how many already match the board and how many have an excluded board entry. The remaining starts have no matching or excluded timed future board card. The weekly age count covers every entering start. The board age count covers only matches. Both assume the files stay unchanged until each game enters. Refresh before relying on those listings.

If **Excluded board games** appears, open **Data health → Excluded board games** in the private review. The summary groups rejected games by board kickoff, then shows where the same IDs appear on the weekly schedule. Check this even when all weekly starts match. A board game may have no weekly listing. Games marked **hidden in weekly window** already count toward the weekly hidden total.

Check **Next excluded board kickoff** even if there are no unmatched weekly starts. A rejected board entry can show an earlier kickoff than the weekly listing. The report gives the earliest excluded board time, the number of games at that instant, the count in the next 24 hours and whether the board would be over 24 hours old at that kickoff without an update. These counts can overlap the weekly audit.

In **Data health → Excluded board games**, use **Excluded board kickoff** to review all upcoming entries, the next group, the next 24 hours or kickoffs already reached. The device clock advances these groups. Search narrows the selected group. **Clear filters** restores all entries from the build. Reaching the scheduled time tells you to check a new review for schedule changes or results.

Under **Awaiting weekly finals**, check the oldest starts first. Each week shows whether its file was generated before, at or after kickoff. **Need weekly only** means a matching archive score is available. **Both sources** means the archive also lacks a usable score for that matchup. A recent file can still predate kickoff. Check for a newer weekly file and confirm agreement before grading.

Use **Weekly kickoffs in past 24h** to follow several groups of games in one week. Each row groups the same scheduled kickoff and week. Times are UTC. Check the weekly file at the six-hour deadline for games that still need a weekly score. A weekly final without archive agreement moves to a reason count and stays unverified. A verified final can still be a tie or lack a team mapping. The section counts starts from kickoff until exactly 24 hours later, when older unresolved games remain in the season totals.

For recent starts missing entirely from the weekly files, check **Next weekly listing check** in coverage or open **Board starts without weekly listings in past 24h** in Data health. Compare the event ID and every listed kickoff with a fresh schedule. The latest time sets the six-hour reminder. The check can only see IDs still present on the current board. It cannot establish that a game took place.

If the weekly file lists the ID without a time, look for **Next weekly kickoff check** or open **Board starts without weekly kickoff times in past 24h**. Recheck the indicated week for a confirmed time or postponement. A future board time for the same ID supersedes the reminder, even when the matchup is withheld.

Under **Team histories and notebook**, check how many verified football finals map to two distinct rated teams. If any are missing, the summary lists their weeks and counts. Check those weeks for missing team keys, ambiguous codes or teams outside the ratings. These finals retain their verification status but stay out of team logs and notebook scoring. A mapped result still requires a matching saved matchup and an eligible estimate for personal scoring.

Use **Result freshness** to see which weekly files to recheck first, even after a week's last kickoff. The time shown is when the file reaches 24 hours old. **Stale since** appears once that time has passed. These counts group the same games awaiting weekly finals by file. A score becomes overdue six hours after kickoff regardless of file age.

Use **Pending games by weekly file age** to check the entire original forecast cohort, including dates beyond the seven-day board. **Next frozen kickoff** shows how many games at that time need a weekly recheck. If those games are covered but a later group needs attention, the summary shows the first affected kickoff too. These are scheduled starts in UTC. Refresh before the affected start and check **Performance** for individual games. **Schedule changed** separates changes to kickoff, teams or both.

**Frozen listing checks** covers original forecast IDs missing from every weekly file, even if the current board also omits them. The summary gives the number due and the next check in UTC. Each check falls six hours after the original scheduled kickoff. Check a newer schedule before looking for a final.

**Next frozen score check** shows the first remaining six-hour deadline for original forecasts with matching weekly listings. The count includes every matching game at that instant and shows how many weekly files would be more than 24 hours old then. The season-wide check can fall earlier because it includes games outside the cohort.

Under **Frozen follow-up**, check which source the original unverified games still need. If scores disagree, compare both records before relying on either one. The four counts add up to the unverified total within the frozen cohort. They overlap the season checks.

Use the **Frozen file** lines to decide which weekly files to recheck. Each line shows file age at build, overdue games and the evidence needed for that week. Games without a weekly listing appear separately.

Open **Data health** to investigate individual games. **Season weekly finals** covers reported scores, while **Frozen cohort** tracks the original prospective sample separately. The summary uses the saved review's inputs and build time. It makes no extra data requests.

If a refresh reports **Inconsistent football review**, keep the last valid review and check its date. The build compares each unverified listing, notebook explanation and result gap with the weekly schedule and archive evidence. A missing score alone is allowed. An unsupported result, a mismatched listing or inconsistent evidence stops the build. Do not enter a score to clear the check.

If you see **Inconsistent probability report**, keep the previous review. The build could not reproduce the reported probability metrics or weekly sensitivity from the paired outcomes. Check the UTC kickoff dates, source order and calibration groups. Do not reuse earlier metrics for a changed sample.

If you see **Inconsistent point report**, keep the previous review. Check which live entries qualified at one hour and 24 hours before the logged kickoff, then compare the selected kickoff and teams against the verified final. The build rechecks margin and total errors by source. The forecast change table uses only games eligible at both cutoffs. A verified tie can contribute to point errors even though it cannot enter the binary probability comparison.

If refresh reports a duplicate JSON field, an invalid forecast CSV or an invalid timestamp, keep the previous review and check its date. Retry with corrected source files. Do not round kickoff times or fill missing scores by hand. A malformed archive kickoff leaves that game unverified. See the [timestamp formats](docs/DATA_DICTIONARY.md#source-timestamp-formats).

If a current 2026 refresh reports **Missing original forecast exclusion**, keep the last valid review. Compare the flagged league and UTC minute pairs in the current exclusion file with those at the December 13 forecast cutoff. Retry after the source retains every original pair. Additional flags are allowed. A pinned replay uses only its own source files.

When comparing boards, check new exclusions through the previous commit first. **Minutes in both the log and archive** can include different games. **Same matchup at the freeze minute** counts earlier original forecasts with a live row at that minute matching the board ID, ordered teams and kickoff. A single minute can cover several games. Review ambiguous records separately because the earlier archive repeated an event ID. A freeze can use an earlier live row, and a matching row may have been ineligible for other reasons. These counts alone cannot establish whether a grade changed.

If you see **Original forecast history changed**, keep the previous review. Compare both 2026 football logs with the December 13 checkpoint through the cutoff minute. Check for missing, edited, duplicated or newly backdated entries, including excluded rows. A **CFB forecast history** count means only the week and corresponding game ID changed for that many complete histories. Review the schedule independently before interpreting the results.

If **Football inputs changed after collection** appears, keep the last successful review and collect a fresh set of files from GitHub. A different score, a removed exclusion or even a line-ending change can trigger this warning. Keep each input folder together with its original `revisions.json`. New football collections record file checksums there. Older folders without `footballFiles` cannot detect edits this way.

New collections also keep numeric weekly filenames in `weekFiles`. An offline review can then distinguish a week missing entirely from a file outside the season index. Excluded files never supply games. A folder without that inventory needs the original filename list to reproduce those warnings. If ratings or an NFL injury report were generated after the selected league commit, collect a consistent revision before reviewing it.

Football refreshes and local replays with `boardCommittedAt` in `revisions.json` check the board generation minute and every forecast log minute against that commit. This includes flagged and reconstructed entries, even when no results are missing. Score reminders also expose `boardDataGeneratedAt` separately, so a later commit that only changes market lines or availability cannot be mistaken for a newer forecast snapshot. Older folders without the timestamp cannot verify this cutoff.

If you see **current board generated after commit**, restore the board and revision metadata from the same Git snapshot. If you see **Forecast entry after board commit**, compare the forecast's UTC minute with the commit time. A future kickoff is fine. For **Invalid new forecast identity**, check the season, week, teams and game ID together. For **Invalid current board time**, check your clock and whether the commit falls between the December 13 cutoff and the refresh. Keep the last successful review and its board ID until the check passes.

To check weekly schedules against a previous successful refresh, save the full 40-character commit IDs from the `nfl` and `cfb` input lines. Use either or both options below, replacing each placeholder with the ID from that league’s repository.

    python3 refresh.py --check-football --fail-on-gaps --since-nfl NFL_SHA --since-cfb CFB_SHA

These options also work when saving a review and alongside `--since-board`. Use them for current reviews of the same season. In **Data health → Weekly schedule since revision**, check how many weeks were added, updated or retained the same file time. The comparison includes empty NFL playoff rounds. A new Git commit can leave all weekly files unchanged.

If a week disappears from the season index or its update time moves backward, the refresh stops before saving. Keep the earlier review and check both source revisions. For an unchanged update time, the review flags changes to event IDs, kickoff times, team codes and mappings, NFL provider references and weekly final candidates. The warning compares the two files only. Use the weekly and archive checks for result verification.

For each changed week, compare listing IDs and score counts separately. Check missing IDs even if the total number of games stayed the same. A game that keeps its ID when moving weeks appears under its earlier week. A replacement ID appears as missing and new. A move can coincide with a changed kickoff or score. A new listing appears under its current week.

Under **Missing weekly IDs**, check the earlier week, ordered team codes, kickoff and whether the weekly file had a score. **Current board** looks up that ID across the entire board, including withheld games. An upcoming time takes priority over an elapsed time, then an untimed listing. **Other weekly IDs** lists current IDs with the exact same ordered codes and kickoff in any week. “Cannot compare” indicates an unknown kickoff or unresolved codes. A coincidence cannot transfer a result. Keep the earlier revision for follow-up until the disappearance is explained.

In **Data health → Weekly schedule since revision**, open **Changed weekly kickoff times** to compare the previous and current weeks and times. **First kickoff reached** means the current weekly file was generated at or after the earlier of the two times but before the later one. **Both kickoffs reached** includes a file generated exactly at the later time. Confirm the teams and check the forecast timestamp against both starts. These labels cannot tell you when a game actually started or when the schedule first changed.

Check **Removed weekly kickoff times**. The table shows the earlier week and kickoff for each affected ID. Choose **Review week** to open the exact current listing with the file age filter cleared. Check both teams before linking the records. An old kickoff does not establish a cancellation, supply a current time or start the six-hour result clock.

Check **Week moves needing timestamp review** when a game keeps its ID but changes weeks. For example, the original Week 0 listing was updated at noon. Week 1 was updated from 9 a.m. to 11 a.m. and now lists the game. Week 1 advanced, but the game’s listing went back an hour. The warning also appears when matchup or score evidence changes at the same file time. Compare both weeks before relying on the change. `--fail-on-gaps` counts affected IDs once in this warning.

Matchup checks separate unscored changes from cases with a score in either revision. Only a matching ID, ordered teams, source references and kickoff allow a score change to count as added, withdrawn or revised. These counts cannot supply a missing result. Check the current weekly file against the unique original archive entry before grading.

Under **Withdrawn weekly scores**, find the game whose weekly final disappeared. **Find score check** opens its six-hour reminder. If the check was already due at build time, choose **Review result gap** instead. **Back to withdrawn score** returns to the same game. An archive score can show which source still needs checking. It cannot restore the earlier weekly result.

In **Revised weekly scores**, follow the earlier week to the current week. Check whether the reported winner changed, the game became or stopped being a tie, or only the points changed. The evidence columns show whether the original archive confirms the current weekly score, lacks usable confirmation or disagrees. These counts explain the revised total above. They do not show whether the earlier score was ever verified or graded.

Under **Weekly schedule since revision**, open **Weekly score rechecks** to see what happened when a newer file was generated at least six hours after kickoff. The table separates missing scores where only the newer file reached six hours from missing scores where both files did. It also counts weekly scores added after the earlier file already reached six hours. An update can leave a score missing even when no listing changed.

Choose **Review all** to open the current week's overdue games with weekly files updated six hours or more after kickoff. The button counts all such games, including new or changed matchups outside the comparison. Use **Evidence needed** to check whether the archive has a score. **Back to weekly score rechecks** returns to the week you selected. Rechecks leave existing gap alerts and grades unchanged.

Check **Added weekly scores** for every matching game that went from unscored to scored, including those last seen before kickoff. The table uses the current week and separates verified results, missing archive confirmation and conflicting scores. **Review added** opens only the new cases for that week and evidence type. In **Added weekly scores**, select an earlier file timing to narrow the list or **All result gaps** to include older cases while keeping the other filters. Reviews without exact links offer **Review all** for the full week and evidence type. A verified score still needs an eligible forecast for grading.

Open **Verified additions** to inspect the games behind the verified count. Each row shows the weekly team codes and final in away–home order, the event ID, kickoff and both weekly file times. A move between weeks can leave the current file older than the earlier file. The score comes only from the current review. Older reviews without these links still show the totals.

Expand **File timing for added weekly scores** to see why the number of additions can exceed the number of six-hour rechecks. A game can be overdue when you open a file generated before kickoff. A recheck counts an added score only if the earlier file already lacked a score at least six hours after kickoff and the current file has a newer timestamp. The timing table splits the same additions by verification status. Do not add the two tables together.

To protect entries recorded after December 13, keep the full 40-character ID from the `fb-value-board` input line of a successful current review. On the next refresh, add `--since-board SHA`, replacing `SHA` with that ID. For example, `python3 refresh.py --check-football --fail-on-gaps --since-board SHA` checks both football logs and exclusions without saving a page. Use the same option when saving a review. It works only for current 2026 data.

The comparison includes the previous commit minute, even if neither log had a forecast that minute. If the comparison fails, keep the earlier review and check both revisions before advancing the saved ID. A successful comparison can still return exit 3 for schedule or result gaps. The original December 13 check runs independently, including when you omit the option.

A newer commit can contain an older schedule. Current 2026 refreshes compare each league’s board generation time with its December 13 snapshot. With `--since-board`, the previous snapshot must also fit between the two. Each board must have been generated by its own commit minute. Equal minutes are allowed because one league may update independently. If you see **board generation moved backward** or **board generated after commit**, keep the last successful review and compare the affected league’s UTC generation times with the source commits before retrying. These errors stop the refresh before coverage or a new page is produced.

With `--since-board SHA`, **Data health → Archive origin changes since the previous board** flags changes between original and reconstructed records. Check both revisions and the live log, even when neither version has a complete score or forecast. The table groups changes by file week and separates matching schedules from different or incomplete ones. A change in origin may also appear as a score or forecast addition or loss. Each affected week triggers an origin warning with `--fail-on-gaps`.

With `--since-board SHA`, open **Data health → Archive score changes since the previous board** or read the coverage lines. The table appears when score records change. Each week refers to the archive filename. Check both source revisions for that file, then compare the current weekly schedule and final. A changed score still counts if the winner stays the same.

**Added** and **Lost** track complete scores on original records with known kickoffs and team codes. A score can drop out if it becomes incomplete, the matchup loses a team code or the record becomes reconstructed. A move to another file or game key can appear as both a loss and an addition. **Different matchup** means a shared key with scores on both sides changed event ID, kickoff or team order. It takes precedence over **Revised**. The comparison counts archive records, so duplicate event IDs can appear under multiple keys. It cannot verify a score or change a grade.

Check **Data health → Weekly results across the season → Archive scores without weekly starts** even when you have no earlier board. Each row identifies a scored archive record with either a missing weekly listing or an unconfirmed weekly kickoff. Check the archive file week, event ID and kickoff against the weekly source. The file week can differ from the weekly listing’s week. If the archive file week is uncertain, check filenames and headers first.

The six-hour check uses the archived kickoff. The warning remains available beyond 24 hours while the original archive score remains present and the weekly start is missing. A timed listing returns the game to the normal weekly checks. It still needs matching evidence before grading. The command-line report groups counts by archive file week.

If a football card says **Check archive score**, open **Data health → Weekly results across the season**. Under **Archive score identity conflicts**, compare the weekly and archived kickoffs in UTC. Check both teams and their order even if the times match. A board-only listing may appear under **Archive scores without weekly starts** instead. Verify the ID before using a forecast. Refresh after a weekly final arrives or six hours pass from the weekly kickoff to follow the regular result check.

For a newly added archive score in **First six hours**, choose **Find score check** under **Added archive scores**. The link shows the schedule week, which can differ from the archive week. It opens the exact event in the first-six-hours list or, once six hours have passed, in the reminders. Choose **Back to added archive score** to return. The clock moves the reminder only. Rebuild to check whether a matching weekly final has arrived.

Under **Added archive scores**, check whether each added record has a matching weekly final. Counts use the archive file week, even if the weekly listing moved. **First six hours** and **Overdue** describe games without a weekly final when the review was built. Choose **Review** beside **Overdue** or **Scores disagree** to open just those additions across schedule weeks. Use **Back to added archive scores** to return to that count. If the review lacks links, use **Weekly final needed** or **Scores disagree** in result gaps. Those broader filters also include older records. If the ID is ambiguous, the listing is missing or the matchup differs, compare the source records before relying on the score. Refresh with the same earlier board ID to follow unresolved additions.

Use **Data health → Archive forecast changes since the previous board** to check the recorded forecasts separately from the scores. The comparison needs the original game key, event ID, team order, kickoff, a freeze minute before kickoff and all three probabilities in range. It works even before a result arrives. Check the affected files and live log before interpreting retrospective performance.

Open **Data health → Forecasts across kickoff** with `--since-board` to check games that started between the two board commits. The table includes unchanged files. Each row counts original records with the same key, event ID, team order and scheduled start in both versions of that file. **Unchanged** means the freeze minute and all three probabilities matched. **Earlier only**, **Later only** and **Neither** show where a complete pregame forecast was available. A missing table leaves coverage unconfirmed. Compare the closest commits around kickoff and check the live log before drawing conclusions about publication.

**Same matchup by commit time** groups those edits by when the two snapshots were taken. **Both before** means both commits preceded kickoff. **Crossed kickoff** means only the first did, so the edit could have occurred on either side of kickoff. **Both at or after** means even the earlier snapshot was at or past kickoff. These counts describe the same edits as the preceding column. Every group still requires review.

Open **Forecast edits by commit timing** to see whether a comparison spanning kickoff involved a change to probabilities, the freeze minute or both. The table appears for weeks with at least one same-matchup edit where the newer commit reached kickoff. A change between a morning snapshot and an afternoon snapshot could already be present in a later pregame commit. Compare the last pregame commit with the next one, then check the live log. These counts describe the same edits as the weekly totals.

In **Freeze movement for the same matchup**, check whether the recorded forecast time moved earlier or later. For a later time, **Through checkpoint** means the new minute was at or before the previous board commit minute in UTC. **After checkpoint** means it was later. The table separates time edits from edits that also changed probabilities. Compare the affected archive week with the live log before relying on the forecast. A timestamp alone cannot prove when the forecast first appeared.

**Added** means the earlier board commit preceded kickoff. **Late additions** first appear in this comparison after an earlier checkpoint at or past kickoff. Either count can include a replacement game key or a previously incomplete record. The two commits cannot tell you when a forecast was first published. **Lost** includes a record that no longer meets the requirements. For the same file and key, a change to the event ID, team order or kickoff takes precedence over changes to the freeze or probabilities. No earlier forecast enters grading.

Under **Review changed kickoffs and identities**, check the breakdown of **Different matchup**. The comparison sets aside changes to event IDs or ordered teams first. For a game moved earlier, check whether the previous freeze reached or passed the new kickoff. For a game moved later, check whether the new freeze reached or passed the previous kickoff. Each freeze must still precede its own listed start to enter this comparison.

A freeze at the other kickoff counts for review. Check the schedule history and live log before drawing conclusions about what was available before play. The freeze counts are included in the movement totals. No forecast moves into or out of grading through this comparison.

Use **Additions and losses by commit time** to see whether both snapshots preceded kickoff, the comparison crossed kickoff, or both snapshots were at or after kickoff. The addition rows include late additions. Each addition uses the newer record’s kickoff and each loss uses the earlier record’s kickoff. For a forecast missing before kickoff and present afterward, check for independent pregame evidence. A pregame freeze label alone cannot establish when the archive first contained the forecast. The alert leaves grades unchanged.

When comparing two distinct commits with the same board timestamp, the refresh checks all games, even those outside the seven-day window. It compares event IDs, exact kickoff times and ordered team codes. Reordering the rows or expressing a kickoff in another time zone makes no difference. Extra copies count. A revised matchup can leave one row on each side, so the row counts cannot tell you how many games changed. Check both revisions against the weekly file before relying on a disputed listing.

Open **Data health → Previous board IDs absent from both schedules** to check earlier kickoff times. The latest timed copy determines whether the ID is elapsed or upcoming at build time. The window excludes starts exactly 24 hours ago and includes starts exactly seven days ahead. Any current listing under the same ID, even one without a kickoff, removes it from this list. Check for a new ID or revised schedule before drawing conclusions. This warning cannot establish a cancellation, a result or a match to another ID.

Open **Data health → Previous board IDs now without kickoff times** to find games still listed without a current start. The table shows which sources retain the ID and the earlier times within the same window. A timed copy anywhere on either current schedule clears this warning. Check current team and time agreement separately. The earlier kickoff never supplies a missing start or triggers grading.

Keep the earlier commit ID for follow-up while a disappearance or missing kickoff is unresolved. Comparing only against a newer board that already omits the ID will miss it. Keep checking forecast history against the latest verified board separately when needed.

If a football refresh reports an invalid exclusion league, forecast source, archive event ID or archive backfill flag, keep the earlier review and check the source revision. An unknown label can hide an excluded forecast or change which game qualifies. Retry after the source has been corrected. See [forecast source checks](docs/MODEL_STANDARDS.md#forecast-source-checks).

This is a dated snapshot. It does not update in the background. The browser may isolate saved entries by filename. Saving a new snapshot does not migrate notes.

Check a local football season with `python preflight.py NFL /path/to/season.json` or use `CFB`. The check reads the listed files in the adjacent `weeks` directory. Look at `stale_upcoming_7d` to see how many starts in the next seven days rely on files over 24 hours old. For overdue games, `overdue_file_before_kickoff` counts those whose latest weekly file still predates kickoff, even if it is recent.

If `unresolved_codes` is positive, check the two team codes in the weekly source. Look first at `unresolved_codes_upcoming_7d`, `unresolved_codes_overdue` and `unresolved_codes_finals` to identify affected starts and scores. A later game with a pending opponent can trigger review even when those three counts are zero. Keep the game on the schedule and wait for confirmed codes before matching a result.

Use `expiring_upcoming_7d` to plan refreshes for games whose current weekly file will be more than 24 hours old at kickoff. This count excludes already stale files. Check `early_file_before_kickoff` for recently started games still using a pregame file. The `score_checks_next_hour` count tells you how many games will reach six hours after scheduled kickoff within the next hour. Check a newer file then. These counts are advisory and cannot establish that play ended.

When NFL playoff matchups are still unknown, **Data health → Weekly schedule files** and `--coverage` show which playoff weeks are waiting for listings. Refresh after games are announced. Empty rounds add no games, scores or reminders. If a previously listed game disappears, compare the two schedules before relying on the newer file.

Compare private reviews to see when a pending NFL playoff round gains listings, loses them or disappears from the index. In the preflight comparison, check `playoff_round_changes.review_weeks` even when no games changed. A pending file can revert to an older update. Earlier reviews without pending file timestamps can show listing changes only.

To decide which weekly files to check first, run `python preflight.py NFL /path/to/season.json --recheck` or substitute `CFB`. The JSON report keeps the season totals and adds a `rechecks` list. Start with overdue scores and stale files covering upcoming games or missing finals. Later rows show the next file age limit or six-hour score check in whole minutes. Zero means check now. Run again with updated files to refresh the list. An empty list can still accompany other warnings, so check the totals and exit status.

For an advance check of weekly files, read `window_entries_24h` alongside `rechecks`. Each week shows the number of games entering the seven-day window in the next day, the whole minutes until the first entry and how many enter at that exact instant. Compare `stale_now` with `stale_at_entry` to see how many games depend on a file that is already over 24 hours old or would be by entry. These counts overlap. The preview leaves current coverage and the exit status unchanged.

From kickoff, `first_six_hours` counts starts still awaiting a weekly final. Check `next_score_check_minutes` and `next_score_check_games` to plan the next review for that week. Several games can reach six hours together. A file generated before kickoff can still be recent. The reminder alone does not mean a game is over or a score is overdue.

Check `result_file_limit_minutes` even after the last kickoff of a week. If it is less than `next_score_check_minutes`, refresh the file first. A null limit can mean the file is already stale. Check `stale_first_six_hours` and `stale_overdue` to see how many missing finals rely on an old file. For recent files, `expiring_first_six_hours` counts games whose file would be too old by their six-hour check if it stayed unchanged.

For overdue games, check the four `overdue_file_` counts in the totals and each recheck row. A file generated before or exactly at kickoff could not yet report a final. A file generated during the first six hours may still be too early. If `overdue_file_six_hours_or_later` is positive, the file reached the score check and still lacks a final for those games. The `--coverage` summary separates these groups and shows which sources are missing.

To follow up on started games without weekly finals, use two local season folders and the time of the earlier check. For example, with synthetic paths and a UTC clock, run

    python preflight.py CFB current/season.json --recheck --compare previous/season.json 2026-09-01T12:00Z

Check `team_mapping_changes.review_weeks` first. A game ID and team codes can stay the same while an NFL team name or college team key changes. Compare the original and current weekly files for those weeks. A spelling correction can trigger this warning. Confirm which teams the files refer to before treating the score as an update to the earlier game.

For NFL comparisons, check `nfl_event_links.review_weeks`. A game moved between weeks can receive a new listing ID. Compare the original and destination files under `reassigned`. Look under `changed` for listings that lost or replaced their provider reference. These warnings never transfer scores between listings. If a single snapshot reports **Duplicate NFL provider event**, keep the previous review and check for two copies of a rescheduled game.

Check `week_moves.review_weeks` when an event ID switches weekly files. Compare each flagged week with its own earlier copy. If `week_moves.warnings` is present, also compare the game’s earlier file time with its new one across the two weeks. A game can show `new_weekly_score` because the destination file is newer than the game's original file, even if the destination timestamp never advanced. Check both the removal and the addition before relying on that update. A move alone cannot verify the matchup or score.

Start with `previous_early` for games that were less than six hours past kickoff at the earlier check. Look for missing or changed listings even when the number of games awaiting scores stays the same. `still_waiting` and `became_overdue` separate exact matchups by the six-hour mark. Check `file_times` to see whether their weekly files advanced.

Check `current_overdue` for the games still missing a weekly final six hours or more after kickoff. Compare `still_overdue` with `first_six_hours` to tell which games were already overdue and which crossed the threshold since the previous review. If one game received a score and another became overdue, the total can stay the same. Check `withdrawn` for a prior weekly final that disappeared. Each row uses the current week and compares its update time with that same week's earlier file.

Read `previous_overdue` by original week alongside the current `rechecks`. A game can disappear from the queue because its listing changed or went missing. Only `new_weekly_score` indicates a matching weekly score in a newer file. Check archive agreement separately before grading. Keep both folders outside the repository.

Within each original week, `still_overdue` groups matching games that lacked a weekly score at both checks. Read `previous` and `current` for file timing relative to kickoff, `file_time` for whether the timestamp advanced, and `week` for the current file to inspect. These games are already included in the missing score counts.

Check `schedule_7d` in the same report before relying on a refresh. Under `shared`, `became_stale` counts exact starts that crossed the 24-hour limit. Look at `file_times.became_stale` to see how many had unchanged, newer or older timestamps. Use `previous_only` and `current_only` to check for missing or revised matchups even when the two windows have equal totals. The comparison checks weekly listings only. Check the board separately.

Check `new_listings.review_weeks` for games first seen at or after kickoff or added without a newer timestamp for that week. Look up the week in `new_listings.weeks` to see which starts still need scores. Compare the original source files before treating a new ID as a different matchup. These counts overlap the seven-day and weekly final reports.

Use `previous_outside_7d` to catch losses beyond that window. Check `missing_by_week` for earlier listings that vanished, including games without kickoff times. A replacement ID can leave the season count unchanged. Inspect `review_weeks` for schedule changes, unresolved teams and older weekly files.

When an untimed game gains a kickoff, check `previous_outside_7d.assigned_times`. The counts break down `untimed.time_assigned` by original week, current week and game status at the current review. Compare `file_time` against the game's earlier file and `destination_file_time` against the earlier copy of its current week. A destination marked `new_week` has no prior file for comparison. Review both weeks if either timestamp stayed the same or went backward, or if you first observed the time at or after kickoff. These checks cannot establish when the source first published the time.

Check `final_changes.review_weeks` even when the count of weekly finals stays flat. A new score can offset a withdrawal. For flagged weeks, compare both files and verify any revised result against the original archive before using it. `shared` separates score changes that keep the winner from reversals and changes involving ties. This report compares weekly candidates only.

Use `final_changes.revisions` to find the weeks behind a winner reversal, a tie change or a score change that kept the same winner. Check rows where `file_time` or `destination_file_time` is `unchanged` or `older` first. If a game moved from Week 4 to Week 5, the new listing can be newer than Week 4’s file even when Week 5’s timestamp stayed the same. Compare both weeks and check archive agreement before drawing conclusions.

Use `final_changes.arrivals` to follow games that previously lacked a weekly score. Start with `previous_state` set to `overdue`. Other groups were within six hours of kickoff after starting (`first_six_hours`), scheduled in the next seven days (`upcoming_7d`) or scheduled farther out (`later`). New IDs and changed matchups stay separate.

Compare `file_time` with `destination_file_time`. The first compares the two files listing the game. The second compares the current week with its own earlier file, which matters if the game moved. A value of `new_week` means there was no earlier file for that week. The counts `first_six_hours` and `six_hours_or_later` describe when the current file was generated relative to kickoff. They cannot establish when a score first appeared. Check archive agreement before using a result.

If a weekly score disappears, use `final_changes.withdrawals` to find the original and current week. Compare `file_time` with `destination_file_time` as you would for an added score. Check `file_timing` before interpreting the change. A file from before kickoff can explain why a score disappeared. It cannot establish that the original score was corrected.

Start with `overdue` games and use the current week's recheck queue for games in `first_six_hours`. These games already count toward current gaps. A missing listing or a changed matchup needs a separate identity check.

Append the weekly file path for a [single-week check](docs/TESTING.md). The report separates games in the first six hours from overdue scores, even when the file is recent. A weekly final still needs matching archive evidence before grading.

If a college check reports **Conflicting college completion status**, keep the last valid review and check a newer weekly source. A reported final and the completion flag must agree. Do not change the source fields or substitute an archive score to make the check pass.

## Historical example

Open **index.html** for the separate, fixed 2024 football playoff archive. Rebuild with `python build.py`. Only this historical example is bundled in Git.

[Progress](docs/PROGRESS.md) · [Setup](docs/DEPLOYMENT.md) · [Testing](docs/TESTING.md) · [Evaluation](docs/MODEL_STANDARDS.md) · [Data sources](docs/DATA_SOURCES.md) · [Audit](docs/REPOSITORY_AUDIT.md) · [Backlog](docs/FEATURES.md) · [Release checklist](docs/RELEASE.md)

## Research update

The notebook supports portable JSON backup, import and personal scoring. Export under Notebook → Move notes to another snapshot before switching to another file. A later review can grade your self-reported probabilities when it has matching, verified results. Do not put backups in Git. Both builds include Odds math for two-outcome probability calculations using manual input.

In **Notebook**, use **Search saved teams or event ID** to find an entry even after its game leaves the board. A partial ID can match several games. For one game, paste the displayed **Event** label and full ID together. Search uses team names and IDs only. You can combine it with the result filter. If that filter hides the game, choose **Clear result filter** to keep your search. **Clear notebook search** keeps your result filter. The overall Brier score covers all graded entries for the selected league and season.

For a football review built with `--since-board SHA`, **Board comparison** appears when an earlier schedule warning affects a saved event ID. Choose **Missing from both schedules** for a vanished ID, **Kickoff no longer listed** for a retained ID without a current time, or **Timestamp conflict** for differing rows on boards with the same update minute. Expand an entry to compare the listed times and team codes with your saved matchup. **Any board warning** counts each saved entry once. Select **All entries** to clear this filter while keeping your result, search and weekly recheck selections.

A warning follows the ID within this league and season. It cannot establish that the teams still match or that a game was cancelled. A revised listing under another ID stays separate. The warnings leave notes, estimates and scores unchanged.

Use **Weekly schedule recheck** for saved football games without a weekly score. A reminder requires the same event ID, teams in order and exact kickoff, even for notes without estimates. Missing or uncertain matches cannot establish freshness.

- Before kickoff, **All pregame rechecks** combines **Recheck before kickoff** for files that would pass 24 hours before game time and **File over 24 hours old** for files already past that mark.
- At scheduled kickoff, the game enters **First six hours**, even if its file was fresh. Opening a newer review during that interval keeps the original deadline if the weekly score is still missing. At six hours, the game moves to **Score check due**. Check a newer review for a final or schedule change. The reminder cannot establish that play ended or change a grade.
- **Overdue at build** shows games that already lacked a weekly score at least six hours after scheduled kickoff when the review was built. Each requires one matching weekly gap. Changing your device clock cannot move a game into or out of this group. These games are excluded from the **Score check due** count and next check time.

For football estimates saved before kickoff, choose **All unverified finals** under **Filter saved entries by result** to see weekly finals awaiting confirmation across archive reasons. This option appears only when there is matching evidence. Choose **All entries** under **Weekly schedule recheck** if a schedule filter is active. Each row keeps its specific reason. Open **Review weekly evidence** to see what needs checking. These entries stay out of grading and score reminders.

If a reminder changes groups while **Weekly evidence** is open, the dialog keeps the evidence from build time. Closing it returns focus to the schedule filter if the original row is now hidden. Closing a dialog leaves unfinished notes unsaved.

Expand a matchup to see the weekly file time, 24-hour mark and score check in UTC. The device clock updates the reminders. **Result** still describes the review at build time. Counts and the next score check cover this league and season, even with a search or result filter active. Choose **All entries** to clear the schedule filter.

A **Note only** entry stays with its saved teams and kickoff when you edit text or navigate away. If the weekly listing or verified result differs, choose **Compare schedules** in Notebook to see the two matchups. This comparison leaves the note ungraded.

When the current matchup card differs, review the saved and current teams and UTC starts. To follow the revised game, select **Move this note to the current matchup on save** and save the entry. Navigating away also saves the selection. Entering a new probability uses the current matchup and a new estimate time. Older notes without saved teams or a kickoff remain under their event ID until you choose a matchup. Weekly reminders still require matching teams, kickoff and event ID.

Notebook estimates must be saved strictly before kickoff. Expand an entry to compare its saved times in UTC. A different start, even within the same millisecond, keeps an estimate out of scoring. Leave the probability field blank when editing a note on a revised matchup to preserve the original estimate.

If the notebook marks an estimate **Schedule changed**, choose **Compare schedules** in the Result column. Compare the original team order and UTC start with the result record or football weekly listing that caused the exclusion. For a moved start, check whether you saved the estimate before, at or after the revised time. Press Escape to return to the same entry. The original estimate stays excluded from your Brier score.

For an ungraded football estimate, choose **Review weekly evidence** in the Result column when available. Check the scheduled kickoff, weekly file time, review build time and archive status. A missing score becomes overdue six hours after kickoff. An unverified final still needs confirmation. Press Escape to return to the same entry and filters. The button requires a unique weekly match with the saved teams in order and the same kickoff. It cannot award a grade.

Backups created by the notebook include time zones. If you prepare a backup elsewhere, use ISO timestamps with `Z` or a numeric offset such as `-05:00`. The importer accepts up to nine fractional digits and rejects a batch with an invalid or ambiguous timestamp. Equivalent offsets for the same instant do not create a conflict.

Performance now separates the retrospective evaluation from a fixed prospective test. See [model standards](docs/MODEL_STANDARDS.md) for the cohort exclusions and [Cloudflare preparation](docs/DEPLOYMENT.md) for the isolated historical build. No automated production updates.

In **Performance**, open **Probability coverage** to see how many reported football finals reached the retrospective comparison. Select an unverified reason to inspect those games in Data health. **Back to probability coverage** returns to the same reason. A verified final may still lack a qualifying pregame forecast. The frozen prospective panel has its own accounting.

If a refresh reports **Inconsistent probability report**, keep the last completed review. Check the archived game ID, ordered teams, kickoff, freeze minute and flagged builds against the live log. Confirm that the raw, adjusted and market probabilities appear in that order. The builder checks each game before pooling results, even if the totals look right.

The freeze timing table groups scored games by how long before kickoff the archive froze each forecast. Read across each row to compare the teams and kickoff with the last eligible live log entry at or before the freeze. **Earlier match** means that entry matched in a previous minute. **Latest entry differs** means an older entry matched but the latest one had different teams or a different kickoff. Review those schedule changes before interpreting the comparison. A schedule match cannot establish identical probabilities.

In **Performance**, expand **Point forecast coverage** to trace verified football finals through the one-hour error table and the 24-hour comparison. A game can use one recorded forecast at both cutoffs. The comparison distinguishes those games from later entries with the same adjusted margin or a changed margin. The log alone cannot confirm a fresh update.

The time before kickoff table shows when the log recorded each included entry. For example, a forecast recorded 30 hours before kickoff can qualify for both cutoffs. Read the two columns separately. The log only records changes, so the timestamps cannot establish the age of the source data. If a selected entry fails the schedule check, the breakdown shows whether the kickoff, the teams or both differed. These are part of the existing exclusions.

## Find a missing football game

In **Matchups**, type `Event` followed by a space and the full football ID. For example, `Event 10` excludes `100`. A bare ID still finds partial matches. If a date hides the card, **Show this game on all dates** keeps your exact search.

If the scheduled kickoff passes while a matchup is in your snapshot, select **Review score check in Data health** to open that game’s weekly evidence. The shortcut requires an exact weekly match and works for schedule-only cards too. The selected game shows the six-hour check in Eastern time and UTC. Your device clock drives the reminder. Use a newer review to confirm a schedule change or final.

If the game has no card, **Find this event in Data health** opens its coverage row, later listing, unknown kickoff, score check or result gap when available. The destination search keeps the exact ID. A game in its first six hours at build can move to reminders while the file is open. A verified weekly final alone cannot establish forecast eligibility.

For a missing football card, **Review board exclusion** opens the board entry and its first failed check. In **Data health**, expand **Excluded board games** to search by board team code, reason or event ID. This list covers all future board kickoffs at build time, even when the weekly file has no matching ID or lists a different date. A game may also appear in seven-day coverage.

In football **Matchups**, choose **Schedule source** to find games listed by both sources, **Schedule only** games missing from the board or **Board only** games without a weekly listing. Counts cover all available cards before search and date filters. When a filter hides an exact event, use the offered button to clear just the conflicting filters.

If **Check event IDs** appears, a board-only listing shares the ordered team codes and kickoff of a weekly listing under a different ID. Open **Data health → Possible duplicate listings** to compare the IDs, weeks and file times. Search Matchups for each full event ID separately. A weekly listing can be hidden or outside the seven-day window. Verify the schedules before counting these as separate games.

On a schedule-only football card, choose **Compare histories** to see verified meetings, common opponents and each team’s last five, last ten or full season of verified results. Close the comparison to keep the same game, search, date, source and file age filters. The comparison requires an exact weekly match. Choose **Open Research lab** for date and score filters.

Choose **Check coverage for this game** to inspect the exact weekly listing in Data health. The link requires a unique matching coverage row. If the match cannot be confirmed, use **Check coverage** to inspect the full schedule. A weekly listing alone supplies no game forecast or estimate editor.

In a private review, search Matchups by name, team code or event ID. Select **Check 7-day coverage** to keep your search and Eastern date while opening Data health. You can also open the scheduled starts table directly. Filter by board status or check **Show only starts missing from Matchups**. An absent board entry can still appear in Matchups as a schedule-only game. **Clear filters** restores all rows in the seven-day window.

In **Board status → Unmatched starts by file age**, choose **Expires before kickoff** to find games that rely on a file that was recent at build time but needs another update before kickoff. Each row shows the source and its exact 24-hour limit in UTC. Combine this with **Next unmatched kickoff** to check the earliest group. The file age projection stays fixed while the next group advances on your device.

Under **Board status**, choose a group under **Matched games at kickoff** to see which games would need a board update, a weekly update or both before kickoff. Choose **Both within 24h** to see games where neither file would exceed the limit. These groups stay fixed for the snapshot. **Weekly file age** uses your device clock, so you can combine the two filters to find files already stale.

Use **Frozen matchup in schedule** to check which starts belong to the original forecast sample. **Exact matchup** requires the same event ID, team order and kickoff. **Revised matchup** means the ID matches but the teams or kickoff changed. **Unresolved teams** flags a matching ID with uncertain team codes. **Outside sample** means the ID is absent from the frozen roster.

For revised weekly games, search by the original team code or a change such as “team order reversed” or “kickoff changed”. Choose **Compare schedules** to check both listings in away-first order, including exact UTC kickoffs. This works even if Matchups withheld the game. Board-only starts and unresolved opponents lack the weekly evidence needed for this comparison. Closing the dialog keeps your filters.

If the board lists different teams or a different kickoff, select **Withheld** and open **Compare board and week**. Check the away and home codes, exact UTC kickoffs and when each file was updated. Search either listing’s codes or try “board kickoff later” or “weekly file newer”. The date filter follows the weekly kickoff. The newer file alone cannot settle a disagreement.

Combine the frozen matchup filter with **Board status** or **Weekly file age**. An exact board-only matchup still lacks weekly confirmation. A withheld listing can match a frozen game even if the current board disagrees. The filter covers scheduled starts in this window only. Use **Performance** for the full sample.

Use **Weekly file age** to find games with files **Over 24 hours** old. Select **No weekly listing** to see board entries without weekly confirmation. The menu counts cover the full seven-day window. The count above the table reflects all active filters. If a weekly file crosses the threshold and its row leaves your selection, focus returns to the age filter when you come back from that game.

Choose **Open game** on an eligible row, then **Back to coverage** to restore the audit filters and focus. Schedule-only cards stay read-only. Withheld games cannot open a Matchups card.

A college game can have a scheduled start before either opponent is known. Look for **Opponent pending** in Data health. These listings stay out of Matchups until the teams can be identified. The kickoff may also be pending.

## Check which games started since the ratings update

In football **Rankings** or a rated **Matchup**, expand **Weekly starts since ratings update** when it appears. The list follows the team search in Rankings and covers the two teams on a matchup card. A meeting between two selected teams appears once per event ID. Scores are in away–home order.

Compare the ratings timestamp with the scheduled kickoffs. The list covers starts at or after that timestamp and before the review was built, with both teams identified. It cannot establish which plays the ratings include. Choose **Review result evidence** for a missing or disputed final. Press Escape to return without saving a draft.

## Check one football team's weekly schedule

In **Rankings**, choose **Schedule** beside an NFL or college team. The schedule groups games with known opponents by scheduled starts, college games found only on the board, pending kickoff times and unresolved results. Check **Data health** for gaps and unmapped opponents. A missing listing does not establish a bye.

Compare the board and weekly update times separately. Each age at kickoff assumes that file stays unchanged. **Board only** means the weekly file cannot confirm the game. Check the event IDs before using two listings with the same teams and kickoff.

**Open matchup** takes you to the exact card, including weekly-only cards within seven days and matching board cards beyond seven days. Withheld games show the reason. **No upcoming entry** means the board has no future timed entry with that ID. **Review result evidence** opens weekly and archive checks for an unresolved game. Press Escape to return to the schedule, then Escape again to return to the same ranking and search.

After scheduled kickoff, look for **Six-hour check** in the team's schedule. For a weekly game still in its first six hours at build time, the **Weekly evidence** dialog shows the same deadline. Compare the Eastern and UTC times and check whether the weekly file would be over 24 hours old then. **Score check due** means the device clock reached the deadline. Open a newer review to check for a changed kickoff or a confirmed result. The open review keeps its original status and grades.

## Check the games around a football matchup

Open **Nearby weekly starts** in Matchups or inside a later game's **Compare histories** dialog. Each team has its own earlier and later listings with opponent, Eastern kickoff, event ID and weekly update time. The interval shows elapsed hours and whole minutes from the selected kickoff, including across daylight saving changes. A missing listing does not establish a bye or confirm time off.

For an earlier game with a missing or unverified result, choose **Review result evidence** to compare weekly and archive status without leaving the matchup. The dialog shows the six-hour check for an early delay and explains what to check next. An archive score alone cannot confirm a final. If the records cannot be linked, check Data health.

## Plan a schedule recheck before kickoff

In football **Matchups**, use **All ages at kickoff** to find games that need a newer schedule. **Any over 24h** counts each game once. **Board over 24h** and **Weekly file over 24h** can overlap. **All within 24h** checks only the sources available for that card. These filters use the scheduled start, so the list stays put as time passes. Combine the filter with a date, search or schedule source.

In **Matchups**, select a football game. **Recheck before kickoff** shows which schedule sources will pass 24 hours before that game starts. The earliest deadline comes first, with Eastern time and exact UTC. Run a new private refresh to check for an update. The saved page only updates the clock.

In **Data health → Weekly schedule files**, look for **Weekly files to recheck before kickoff**. It lists recent files that would be over 24 hours old at their next timed start if unchanged. Each week shows when its file reaches 24 hours and when its next game starts, in Eastern time and exact UTC. Rebuild the private review to check for a newer update.

**Plan ahead for later kickoffs** covers weeks where the next game still starts within 24 hours of the file update. It counts only games scheduled after that deadline. For example, if one game starts 12 hours after the update and three start 30 hours after it, the advance notice lists those three. When the first game starts, the week moves to the next-kickoff reminders. Keyboard focus follows the week, including when you close an open game list.

Select **Review games** for a week to see its affected starts in kickoff order. Each listing includes the event ID, team codes, Eastern and UTC times and its original seven-day or later window. The list stays open as time passes. **Kickoff reached** refers to the scheduled time only. Close the list with Escape or **Close** to return to the same button. If the reminder has expired, focus moves to the weekly inventory summary.

A kickoff exactly at 24 hours still counts as recent. When that game starts, the list considers the next timed game in the week. Once the file is over 24 hours old, check the older-file counts below the list in the inventory summary.

## Find upcoming games from older weekly files

In **Data health → Weekly schedule files**, the inventory summary counts future kickoffs from files over 24 hours old. Above the inventory, look for the next affected kickoff in each window. The time appears in Eastern time and exact UTC, with the number of games starting together and their week numbers. As files age or games start, these lines update even if the inventory stays closed.

Expand the inventory and select an upcoming count under **File updated**. Each shortcut includes that week’s next affected start. A week can have two shortcuts if its games fall on both sides of the original seven-day cutoff.

- **7-day window** opens the scheduled starts table with **Weekly kickoffs** set to that week’s upcoming games.
- **Beyond 7 days** opens the later schedule with that week and **All upcoming** selected.

Both shortcuts set **Weekly file age** to **Over 24 hours** and clear other filters in the destination table. Counts use your device clock and exclude unknown or elapsed kickoffs. A withheld weekly listing can still count. Board-only games have no weekly file to check. Rebuild the private review to obtain new source data.

## Find football games beyond seven days

In Matchups or Data health, choose **Preview 7-day window entries in the next 24 hours**. This opens the weekly games scheduled more than seven and at most eight days away. The shortcut clears the later game filters and focuses **Kickoff timing on this device**. You can also choose **Entering 7-day window in next 24h** there to keep your existing search and filters.

Each preview shows when the game enters the window in Eastern time and exact UTC. Check which files would be over 24 hours old at that instant if unchanged. The board clock applies only to a confirmed board match. **Weekly file age** filters on age now. Refresh the review to check for schedule changes.

When later weekly games come within seven days, select **Review these starts** in Matchups or Data health. This opens the full set behind the alert and clears any previous filters on the later games list. **Kickoff timing on this device** lets you narrow that list to upcoming games within seven days, games farther away or starts that have passed. You can combine timing with a week, Eastern date or team search.

In **Data health → Weekly games beyond seven days**, choose **Board coverage in later games**. **Matched** means the board and weekly schedule agreed on the event ID, team order and kickoff when you built the review. Choose **Withheld** to compare the two listings and search by board code or reason, such as “Opponent pending”. **No upcoming entry** means the board had no future game with a known kickoff for that ID. Check a newer review before assuming a game was canceled.

Use **Frozen matchup in later games** to find original forecasts. **Exact matchup** requires the same event ID, team order and kickoff. **Revised matchup** flags a changed team or time for that ID. A pending opponent appears under **Unresolved teams** if the ID is in the sample. All other IDs are **Outside sample**. Only groups with games appear.

For **Revised matchup**, search by the original or current team code, or enter a reason such as “kickoff changed” or “team order reversed”. Choose **Compare schedules** to see the frozen and weekly teams in away-first order, both kickoffs in Eastern time and exact UTC, and the weekly file age. Close the dialog to continue with the same filters. The original forecast remains ungraded.

Combine this filter with week, date, search, kickoff timing or weekly file age. Closing **Compare histories** keeps the selection. Group counts stay fixed until you rebuild the review. If the roster or schedule fails validation, you can still browse the games without frozen labels. A match alone cannot confirm board coverage or a result.

If any of those starts come from weekly files over 24 hours old, the alert includes their count. To see them, select **Review these starts**, then choose **Over 24 hours** under **Weekly file age**. The menu counts include all games beyond the original window. The number above the table reflects your current filters. **Clear later game filters** restores the full list.

The clock updates on this device while the file is open. The original coverage window stays fixed. When it expires, build a new private review to check the latest schedule. A game moving closer on the clock cannot establish that its kickoff is still correct or that the board covers it.

In a private review, choose **Browse beyond 7 days** in Matchups to carry your team search into Data health. You can also open **Weekly games beyond seven days** directly or select a week's **Beyond 7 days** count. Filter by week, Eastern date, team name, code or event ID. These controls appear only when the weekly index lists later starts. The snapshot can omit games. Confirm times before using them.

## Review unknown kickoff times

In a private NFL or college football review, open Data health. When a weekly file contains a game without a confirmed kickoff, open **Weekly games without a kickoff time** or choose **Time unknown** in the weekly file table. Search by team name, code or event ID. Choose **Weekly file age → Over 24 hours** to find games that need a newer file. The age counts cover all untimed weekly games. The count above the table reflects your filters. Choose **Clear unknown kickoff filters** to show all games again.

The private `--coverage` summary lists affected weeks in order of oldest file first. The limit is 24 hours after the weekly update. It says nothing about when a game will start or when a score is due. Board entries without a time have a separate season count.

## Check overdue football scores

Open **Data health → Weekly results across the season** for the next score check. If the status line says **Recheck**, expand the reminder to find the games, IDs and check times. Your device clock drives these reminders. Build a newer private review to check for a postponement or a score. The open file cannot fetch results.

For a quick check of recent games, expand **Weekly kickoffs in past 24h** in the same section. Open a kickoff to see the weekly update, event IDs and the evidence each game still needs. **Weekly final needed** means the archive has a score for that matchup. **Both sources needed** means the archive also lacks a usable score. An unverified weekly final remains separate from a missing score. The list stays fixed at build time. Older unresolved games remain in the season review.

For a game still waiting on a weekly score or archive confirmation, **Ungraded forecast** shows whether an original archive record has a matching live entry by its freeze time. Check **Latest live matchup differs** for a possible schedule change after an earlier match. An absent label can mean there is no unique matching original. These checks establish neither publication time nor a result. For missing weekly scores, the command groups recent checks by week and kickoff and **Ungraded forecasts 24h+** by week and missing evidence. **Unverified final forecasts** groups checks by week and archive issue regardless of age. These summaries omit game IDs.

In **Review** under **Weekly results across the season**, use **Ungraded forecast** to find overdue games and unverified finals by their live log or freeze check. Choose **All overdue forecast checks** and **Overdue · 24h+ since kickoff** to see checks for games that left the past-day list. Use **Evidence needed** to separate games that already have an archive score from those missing both sources. Choose **Unverified final forecast checks** when a weekly score has arrived but the matching archive score is missing, incomplete, invalid or different. The check leaves this list when the scores agree. Forecast exclusions still apply.

Choose **Review result gap** for a game that was overdue or had an unverified final at build time. The exact event search keeps filters that still show that game. For a game in its first six hours at build time, **Find score check** opens the early list or the reminder list according to the device clock. It clears that list’s filters and searches for the full event ID. Neither shortcut fetches a score.

**Back to recent kickoff** reopens the original group and returns keyboard focus to the selected game. Keep the exact Event search to retain this option. If the last early check becomes due while you’re using that panel, focus returns to the linked game. Choose **Find score check** again to open its reminder.

To find the games behind **Oldest overdue kickoff**, open **Review** under **Weekly results across the season** and choose **Oldest overdue kickoff** under **Status and weekly file timing**. This finds every game at that start across all weeks. Choose **Overdue · 24h+ since kickoff** to find missing weekly scores that have left the past-day list. Combine either choice with **Evidence needed**. These groups stay fixed until the next build.

For games already overdue when the review was built, expand **Overdue scores by week**. The earliest outstanding kickoff comes first. Each week shows the current file age and the exact 24-hour limit in Eastern time and UTC. File age updates even while the result filters are open. Choose **Review** under **Weekly final needed** if the archive already has a matching entry with a score. Choose **Both sources needed** if the archive also lacks a usable score. The shortcut resets other result filters and opens the first page for that week. **Back to overdue scores** returns to the corresponding count.

If the same weekly file covers upcoming games, choose its **upcoming** count to review the remaining starts from the seven-day window. The second number shows how many would use a file over 24 hours old at kickoff if it stays unchanged. Use **Back to overdue scores by week** to return. The upcoming count falls as kickoffs pass. The overdue count stays fixed until you rebuild.

In the result gaps, use **Evidence needed in result gaps** across all weeks. **Archive confirmation needed** includes weekly finals with a missing, incomplete or unusable archive record. **Scores disagree** isolates conflicts between two recorded scores for the same matchup. Combine evidence with file age, frozen matchup or event ID. These categories stay fixed until a new review is built.

Expand **Weekly score checks in next 24h** to plan when to check each weekly file. Each row groups games due together in the same week, six hours after scheduled kickoff. **Upcoming kickoff** includes games that have yet to start. **Kickoff reached** means the scheduled time has passed or just arrived. The file age shown is its projected age at the check if unchanged. When that week needs a schedule refresh in the next day, the row also shows whether the check falls before, at or after the deadline. These are the same checks counted in the refresh plan. Rebuild the review to pick up new scores or kickoff changes.

Expand **First six hours** to see weekly games awaiting scores in order of their next check, including games outside the frozen sample. Choose **Time until score check → Next check** to see all games due at the earliest check time. The heading counts games due together, even when another filter hides some. The selection advances at each deadline until the list empties. Choose **Within one hour** to plan a longer round of checks. The summary counts all games in that window. The list also respects your search, file timing, frozen matchup and archive filters. At six hours after scheduled kickoff the game moves into **Recheck**. A recorded archive score alone cannot confirm a final.

Use **Weekly file age in first six hours** to prioritize refreshes. Choose **Over 24 hours now** for stale files or **Recent now, over 24 hours at check** for files that will age out before the scheduled six-hour check. **Within 24 hours at check** includes a file exactly 24 hours old at that instant. The counts assume no updates and cover all games in the list. If the weekly inventory cannot be validated, the age filter stays hidden.

In either list, choose **Score recorded** under **Archive status** to find games that have an archive score and still need a matching weekly final. **No score** means the archive entry lacks a score. **Status unavailable** means the review could not establish the archive status. If the weekly inventory fails validation, both the archive and timing filters are hidden.

Use **Ungraded forecast** in either list to see the checks available when the review was built. Choose **With a forecast check** or a specific finding such as **Flagged freeze**. A game that starts after the build needs a newer review for forecast evidence. The check moves with the game at six hours. Each menu counts its entire list, so a selected finding can fall to zero as games move.

The status below the filters counts the visible games by the evidence they still needed at build time. **Weekly final needed** means the archive already had a matching score record. **Both sources needed** means no usable matching archive score was available. Unknown archive status appears separately. Only a new review with independent agreement can verify a result.

Use **Search first six hours** to find an event by team code or ID. Combine it with the frozen matchup, weekly file timing and archive filters. Each list has its own selections. Counts in each menu cover its full list. If your exact search moves to reminders at six hours, choose **Show reminder for event** to open it. This shortcut needs a validated weekly listing and works even when the last game leaves the early list. It replaces the reminder search and clears its filters only when you use it.

Choose **Weekly file timing for reminders** to see which files were updated before, at or after the listed kickoff. Compare the two UTC times and check whether the file is over 24 hours old. A post-kickoff file can still lack a final score. The menu counts all due reminders, including games outside the frozen sample. If the weekly inventory cannot be validated, the timing filter is unavailable and you can still search the reminders.

Use **Review commit timing for reminders** to separate snapshots committed before kickoff, exactly at kickoff, after kickoff but before the six-hour score check, and at or after that check. A later snapshot may contain live forecast changes while the weekly result is still missing. **Timing unavailable** means the review did not record a board commit and cannot establish these boundaries. Commit timing is evidence only and does not verify a score or change grading.

Use **Weekly file age for reminders** to distinguish a file already over 24 hours old at the six-hour check from one that passed the limit later. **Within 24 hours now** includes the exact limit. Each reminder shows that deadline in Eastern time and UTC when the weekly inventory is valid. The counts cover all reminders. File age alone cannot confirm a score.

Use **Search score reminders** to find a team code or part of an event ID. Type `Event 1` to match ID 1 exactly and leave out ID 10. Where **Compare schedules** is available, you can also search by the original team code or a change such as `kickoff changed`. **Clear reminder search** keeps the filters. Returning from Performance restores the reminder search and filters.

When the review includes a frozen sample, use **Frozen matchup** in the reminder list. **Exact matchup** requires the same event ID, team order and kickoff. **Revised matchup** means the ID matches but the teams or start changed. **Outside sample** shows other weekly games. Each count covers the full reminder list. If the roster fails validation, you can still search all weekly reminders. The matchup filter is unavailable.

In a **Revised matchup** reminder, choose **Compare schedules** to check the original and weekly team order, exact UTC kickoffs and age of the weekly file. The six-hour reminder follows the weekly kickoff. A score from a changed listing cannot grade the original forecast. Closing the comparison returns you to the reminder if it is still due.

For a specific week, expand **Data health → Weekly schedule files**. In the Review column, choose **Missing team keys** to open that week’s affected result gaps. The count is part of the full Review total. A game missing both keys counts once. The shortcut clears previous result filters and opens the first range. Use **Back to week** below the results to return to the same shortcut without losing your place in the results. Choose the regular **Review** button for all gaps in that week.

To find college games with incomplete team identifiers, open **Data health → Weekly results across the season** and expand the result gaps. Choose **Any missing key** under **Weekly team keys**. The matchup shows which side lacks an identifier. If several patterns occur, you can filter by away, home or both. Combine this with Week or Archive status to investigate a specific file. **No missing key flagged** does not guarantee a unique team match or a verified result.

Preflight counts a named college team with a placeholder key such as `TBA` as missing its identifier. The game stays in weekly coverage. Check the affected side in **Weekly team keys**. The placeholder cannot create a second school for the same abbreviation or block other games that have valid keys.

A pending opponent does not count as a missing key. A named team without a weekly identifier stays out of team history and personal grading, even if the same abbreviation appears in another week. Check a newer weekly file for both identifiers.

In **Data health → Weekly results across the season**, open the result gaps and select **Result file age**. Combine **Within 24 hours** with **Before kickoff** under **Status and weekly file timing** to find overdue games whose recent file could not yet report a final. Check a newer weekly file and the matching archive before treating a score as verified. The age labels also appear in team result gaps.

For unverified finals and games already overdue at build time, expand the weekly result gaps. Choose **Exact matchup** under **Frozen matchup in result gaps** to find the original forecasts that still need confirmation. To find weekly finals awaiting an archive score, combine that choice with **No score** under **Archive status** and **Unverified final** under **Status and weekly file timing** when available. Menu counts cover the entire season’s gaps. The table count reflects all active filters. Games missing from the weekly index appear in the Performance audit only if they belong to the frozen sample.

To locate one game, paste its full **Event** label and ID into the result gap search. If filters hide it, **Show this event** clears only the listed filters, keeps your search and moves keyboard focus to the table. If the event has no gap, check the message for its weekly status at build time. During the first six hours, the time shown tells you when to check a newer review. A verified weekly final can still be ineligible for forecast grading.

For a **Revised matchup**, choose **Compare schedules** in the gap row. Check the original and weekly team order, exact UTC kickoffs and weekly update time. You can search by an original or replacement team code, “team order reversed” or “kickoff changed”. Close the comparison to return to the same row, filters and range. A result from the revised game cannot grade the original forecast.

For unverified finals, open **Status and weekly file timing → Unverified finals · Board commit**. Check a newer board if the commit was at or before kickoff, or after kickoff but before the weekly update. A commit at or after the weekly update can still contain an older archive. Open **Board commit timing** in the Status column for all three UTC times. Combine this filter with **Evidence needed** to isolate actual score disagreements. Coverage prints the same split under **Unverified final timing**. Older reviews without a board commit omit this comparison.

For overdue scores, open **Status and weekly file timing → At or past six hours** to see which timestamps reached each game’s six-hour check. **Board commit only** means the weekly file was generated too early for that check. **Weekly file only** means the board revision predates the check. Use **Evidence needed** to see which scores are missing. Expand **File** for exact UTC times. Coverage reports the same groups by schedule week under **Overdue snapshot timing**.

Choose **Schedule commit reached six hours, weekly file did not** to isolate overdue starts where the selected schedule revision reached the check time but the week's file predates it. Open **File** to compare the schedule commit, weekly update and board commit. Combine this filter with **Evidence needed** to see whether the archive also lacks a matching score.

With `--since-nfl` or `--since-cfb`, the **Same weekly file** filters identify overdue games whose weekly file was identical at both selected commits and still predates the six-hour check. **Already due** means the earlier commit had reached the check. **Newly due** means only the later commit had reached it. Combine either filter with **Evidence needed**. The daily refresh plan also flags identical files that miss the pregame generation minimum. A newer repository revision alone cannot resolve these warnings.

With `--since-board`, open **Archive status → Changed archive files** in the result gaps. **No score at either commit** means the same game had no archive score at either endpoint even though the file changed. **Already due** means the six-hour check had arrived by the earlier commit. **Newly due** means it arrived after that commit and by the later one. Open the label in the Archive column for both times. Use **Evidence needed** to distinguish an unconfirmed weekly final from a game missing both scores.

With `--since-board`, choose **Unchanged archive file across six hours** for overdue games with an exact original record marked **No score** in a file identical at both commits. The earlier commit precedes the six-hour mark and the later one reaches or passes it. This comparison cannot establish what happened between commits. Check a newer archive and weekly file before grading.

When scores are overdue, use **Status and weekly file timing** to find files generated before kickoff, at kickoff, during the next six hours or later. Open **File** in the Status column to compare the exact kickoff, file and review times. Combine the filter with an archive status, week, reason or team search. A missing score can reflect a postponement.

If **Archive status** shows **Unresolved team codes**, the two records agree on the kickoff and code fields, but those fields cannot identify two opponents. Check both sources for distinct away and home codes. A matching score stays unverified until the matchup can be confirmed.

When **Archive status** includes **Different kickoff or teams**, select it to see all affected games. Under **Matchup differences**, narrow the list to kickoff, team codes, both or incomplete information. Expand the label in the Archive column to compare the weekly and archived teams in away–home order and the two kickoffs in Eastern time and exact UTC. The comparison cannot establish which schedule was correct. Disputed scores stay hidden.

Select **Score on a different matchup** under **Archive status** to find disputed listings where the archive already contains a complete score. Check both kickoffs and the order of the teams before comparing any scores. The filter includes overdue games and unverified weekly finals. A missing weekly final still needs both sources for the same matchup. Older reviews may lack this filter.

When only kickoff differs, use **Archive freeze when kickoffs differ** in the same menu. Expand **Kickoff only** to compare the recorded freeze with both starts. A freeze exactly at kickoff counts as late for that listing. Flagged or unavailable times appear separately. Even a freeze before both starts cannot prove publication time, settle the kickoff or verify the score.

## Compare private football reviews

Open the newer HTML file and choose NFL or CFB → Data health → Compare weekly schedules and results. Select an earlier review from the same season. Both files must include this feature. The browser reads the earlier file locally and discards the comparison when you leave the view. Keep both originals private.

**Weekly file warnings** compares gaps and excluded filenames by week, even when no games changed. The section opens automatically for changes. Expand it to see warnings that persisted. An indexed `1.json` and an excluded `01.json` can appear together. A gap between indexed weeks says nothing about how many games were scheduled. Older reviews without filename evidence still support event comparisons.

For college football, use **Filter by weekly team key change** when it appears. **Newly missing** and **Restored** show which side lost or regained an identifier on an otherwise unchanged listing. A switch from one side to the other appears in both filters and counts once overall. Check the weekly file timestamps before treating a difference as an update. Older reviews without key information still support schedule and score comparisons.

Open **Team keys missing in both reviews** to follow up even when no events changed. Filter by the side missing a key in both files or choose **Newer weekly timestamp** to see gaps that survived a weekly update. Expand a row’s timestamp to compare the file times against kickoff. A missing away key that becomes a missing home key appears only under changes. If both keys were missing and one returned, the other still appears here.

Under **Current result for persistent team keys**, choose **Unverified final** or **Overdue score** and expand a reason to check the current archive and the next step. Combine the result with a missing side, weekly timestamp or exact ID. **First six hours** means the current review had no score and was built less than six hours after scheduled kickoff. **Verified** refers to the weekly score. A missing identifier still prevents notebook grading.

Use **Exact event ID** to trace a game across weekly changes and follow-up tables. Paste the full ID with or without the word “Event”. Choose a matching table to open it and move focus there. A **(filtered)** button takes you to the first active filter for that table. **Clear event ID** keeps those filters in place. A game can appear in multiple tables, and games with no changes or follow-up can be absent from all of them.

In **Ungraded forecast checks**, choose **Changed check** to find changes to the live log or freeze check while a weekly score or archive confirmation is missing. A weekly score arriving or being withdrawn does not by itself count as a changed forecast check. You can also filter by the current check, such as **Flagged freeze**, and search by exact event ID. These checks can change even when the weekly schedule and archive score status stay the same. **Not recorded** can mean an older review omitted the field. Only games with a check in both reviews count as changed or unchanged.

Open **Source update times** to see whether the board, team ratings or NFL injury report moved backward. The panel opens automatically for warnings, even when zero games changed. Board and injury report ages use each review’s build time. A newer board may still have been over 24 hours old. The live age labels elsewhere in the file continue to advance as you read.

The summary flags whole weeks added or missing and counts previously verified results now missing or unverified. When both reviews include weekly file timestamps, it also flags updates that moved backward. The Weekly report column shows how the file time changed for each event that stayed in the same week. Filter changed games by either their earlier or current week. A game that moved weeks counts once overall. A missing listing alone cannot establish cancellation. The comparison does not change scores, grades or saved research.

Use **Filter by current frozen matchup** when a changed event ID belongs to the current review’s frozen cohort. Choose **Exact matchup**, **Revised matchup** or **No current listing**. Open **Frozen game** in the Change column to compare the earlier and current weekly listings with the original team order and kickoff. Check the current status and follow **Compare schedules** or **Review gap** when available. A matching schedule alone cannot verify a result. Use Performance to compare grades.

Use **Filter by weekly timestamp warning** to find listings or scores that changed without a newer file time. Check the UTC times in the weekly coverage table. For a game that moved, selecting a week limits warnings to that week's file. A change in archive verification alone does not trigger a warning. The comparison cannot detect a score correction if either final is unverified.

Use **Filter by verification change** to see which IDs gained or lost verification. For the same matchup, **Verified after no score** means the earlier file had no final. **Verified after unverified final** means it had a final that lacked confirmation. New and revised listings appear separately. A changed kickoff shows both UTC times. Check **Performance** for changes to the frozen sample.

To narrow **Verified after no score**, choose a **No score** option for the earlier review. It may have been built before kickoff, during the first six hours or when the score was overdue. Open **Earlier review** in the table to compare the scheduled kickoff, review time and weekly file time in UTC. A review can be overdue even with a file from before kickoff. These times cannot establish when a score arrived.

Look for **Unverified finals without an archive entry** under **Current result for persistent team keys** or **Filter by current verification reason**. Choose **Week file absent** to check for a missing file, or **Week file present** to investigate a missing event in an available week. **Reconstructed week file** means only reconstructed records were supplied. **Week mapping uncertain** means the week numbers could not be reliably aligned. Counts apply to each table separately and can overlap. A game with no weekly score still needs a final first.

When a changed game has an unverified final, choose **Filter by current verification reason**. Combine it with the week and listing filters. Open the reason in the **Current** column to see the archive status and what to check next. **Reason unavailable** means the review cannot safely match the explanation. Unconfirmed scores stay hidden.

For college games, use **Filter by listing change** to follow pending opponents. **Both teams now named** means the last TBD slot or both slots gained team codes. **One team now named** means one of two TBD slots filled. **Team back to TBD** means at least one named side became pending again. Compare the weekly timestamps and check for missing team keys before relying on a new code. A change to kickoff, week or an already named opponent needs separate review.

For college games, **Weekly confirmation** means a newly listed weekly event matches an earlier board-only card by ID, ordered team codes and exact kickoff. **Now board only** marks the reverse. Use **Filter by listing change** with the week selector to separate these from new listings, conflicts, unresolved matchups and other weekly changes. A schedule match alone cannot verify a score.

Open **Upcoming board-only changes** to see college games missing from both weekly indexes, including games beyond seven days. Choose **All revisions** for changes to teams or kickoff, or filter for added or missing cards. Check the board timestamp against **Source update times** before relying on a change. A missing card alone cannot establish a cancellation.

For college games that reached scheduled kickoff by the newer build, expand **earlier board-only starts** when available. Choose **Exact weekly match** to check later weekly evidence and file timing. **No exact match** groups missing listings, timing or team conflicts and unresolved identities. A later board card with the same ID may show a revised start. Check the weekly schedule again before drawing conclusions.

In **Compare weekly schedules and results**, open **Weekly file age in both seven-day windows** to check upcoming games even when there are zero schedule changes. Select **Board match**, **Now over 24 hours** and **Same** to find games still on the board whose weekly files aged past the limit without an update. The coverage filter appears when the current review has a validated board audit.

Use **Frozen matchup** in the file age and window entry tables to find games from the original forecast sample. Each summary counts exact matches and how many of those games used a weekly file over 24 hours old at the current build. Choose **Revised matchup** to see the original team order and kickoff beside the weekly listing. The two weekly reviews can agree with each other even after a game has moved from its original kickoff. **Outside sample** means the ID is absent from the validated current roster.

Open **Weekly file age beyond seven days** to compare later games across two football reviews. The summary shows how many current starts matched and how many distinct weeks have old files among those matches. Check the exclusions before relying on the count.

Use **Board change for later games** to find **Board match lost** or **Board match gained**. Check both columns for the actual coverage at each build. For withheld entries, compare the reason and board kickoff with the weekly matchup. A missing entry alone does not confirm cancellation. If either review lacks usable board details, the file age comparison stays available without this filter.

Choose **Currently over 24 hours** and **Newer** to find updates that were still stale at the current build. Choose **Now over 24 hours** and **Same** to find unchanged files that aged past the limit. Paste an exact event ID to locate a game. The comparison uses the two saved build times. For the age on your device now, use **Weekly games beyond seven days**.

Open **Review games entering the seven-day window** for unchanged weekly matchups that were beyond the earlier cutoff. This list can appear even with zero weekly changes. Choose **Unavailable in Matchups** to see all hidden and withheld games. Combine coverage with weekly file age and timestamp direction. **File times unavailable** means the reviews lack enough timing evidence to compare ages. Check **Earlier board** when available to see whether the game already had coverage before it entered the window.

Open **Review board coverage changes** to compare the same weekly matchup inside both seven-day windows. Choose **Board match lost**, then **Schedule only** to find games that still appear in Matchups. **Withheld** and **Absent and hidden** identify unavailable games. Losing a board match does not confirm a cancellation.

Check the board timestamp in the summary separately from the weekly timestamps and file ages at each build. Combine these filters with **Exact matchup**, **Revised matchup** or **Outside sample** when the current frozen roster is available. Choose **Withheld matchup changed** to compare two conflicting board schedules even when the reason stayed the same. The board kickoff can fall outside the weekly window. Older files without board IDs still support weekly comparisons.

Use **Frozen matchup for earlier starts** to follow the original forecasts after kickoff. Choose **Exact matchup** and **Score overdue** to find missing results, then **Review gap** when available. Select **Verified result** to check a grade with **Grade evidence**. A verified tie stays excluded. For a changed game, expand **Frozen game** to compare the earlier and current listings with the original schedule.

The same checks apply to **earlier board-only starts** in college football. The earlier card must identify the teams in order and the precise kickoff. A current weekly listing is required for evidence. Neither an earlier forecast imported with the file nor a later board card can supply a grade.

To check what happened to the earlier seven-day schedule, expand the **earlier starts** summary when it appears. It includes weekly games that reached their original kickoff by the newer build, including hidden games. Choose **No score** for the first six hours and overdue games together. Use **Check listing** for missing events, revised schedules and unresolved teams. A score for a revised matchup cannot settle the earlier listing.

Open a weekly timestamp on an unchanged matchup to compare both update times with kickoff. **Review gap** opens the current evidence when the unresolved game also matches an unverified frozen forecast. A verified weekly tie stays outside binary grading.

When either file has overdue games, open **Overdue at build time**. Choose **Crossed six hours** to see which unchanged matchups passed the delay threshold without a score. Use the options under **Crossed six hours** to see when the current file was updated relative to kickoff. **First six hours** means the update came after kickoff but before the six-hour mark. **Time unknown** means this review lacks the current weekly timestamp.

Open the timestamp in the last column to compare kickoff and both file times in UTC. Even a newer weekly file can predate kickoff. **Review gap** opens the current evidence when the overdue game also matches an unverified frozen forecast. Crossing the threshold alone cannot confirm a result.

Use **Follow-up for overdue games and late finals** to find what still needs checking in the current review. **Weekly final needed** means the archive has a score. **Both sources needed** means the weekly score is missing and the archive has no usable score for this game. If a weekly final arrived, choose **Archive confirmation needed** for missing, incomplete or invalid archive evidence. **Scores disagree** requires two usable but conflicting scores.

Choose **Review listing** for new, missing, revised or unresolved games. **Evidence unavailable** means the comparison cannot establish the next score check from the supplied records. For unchanged weekly matchups, use **Frozen matchup for overdue games and late finals** to find the original games when the current roster is available. A verified result can still be an excluded tie or belong to a different matchup.

Use **Current archive status for overdue games** with **Crossed six hours**, **Still overdue** or **Score withdrawn**. Choose **Score recorded** to find games waiting for a weekly final despite a score in the archive. Combine it with **Before kickoff** to locate weekly files that predate the game. **No score** means the archive check found no score. **Status unavailable** means the review lacks the archive check. Games overdue in both reviews and withdrawn unverified scores show both archive checks.

Choose **Score withdrawn** when a previously listed final is missing and the game is now overdue. Narrow by the earlier exclusion reason or choose **Previously verified**. Open the timestamp to check for an older weekly file. A missing score alone cannot establish a correction. **Review gap** opens current evidence for a matching frozen game.

Use **Earlier archive status for overdue games** to follow a missing score across reviews. For example, choose **Score recorded** to find games that already had an archive score while the weekly final was missing. Clear the current timing and archive filters to include games that have since received a final.

If the summary shows **New archive scores awaiting weekly finals**, choose **Still overdue** and set the current archive status to **Score recorded**. Look for the reminder to check for a matching weekly final. The archive can update while the weekly file still predates kickoff.

To find games that lost archive evidence while still overdue, choose **Still overdue**, **Score recorded** under earlier archive status and **Both sources needed** under follow-up. A missing archive check in an older review cannot establish a loss of evidence.

Use **Weekly timestamp for earlier delays** to check the same games after the weekly file changes. Combine **Same** or **Older** with **Verified result** or **Unverified score** to isolate finals that appeared without a newer timestamp. **Time unknown** means a file time was unavailable. Timing warnings leave the verification and grading rules unchanged.

Under **Overdue at build time**, choose **Verified result** to see which delayed games now have matching weekly and archive scores. Narrow to **Frozen grade** and open **Grade evidence** to check the original forecast and winner. **Excluded tie** stays out of binary scoring. **Revised matchup** means the weekly reviews agree with each other but differ from the original forecast. **Schedule changed** means the weekly listings themselves differ. Open a weekly timestamp to compare file times with kickoff.

If the weekly file now has a final without confirmation, reset the filters and choose **Unverified score** under **Overdue at build time**. Narrow by exclusion reason. Compare the earlier archive check with the current reason and expand it for the next check. Open the weekly timestamp to compare both files against kickoff. **Review gap** opens the current evidence for a matching frozen game. The weekly final ends the delay but the game stays ungraded until verification.

Choose **Still overdue** for games missing a score beyond the threshold in both reviews. The options beneath it separate newer, identical, older and unavailable file times. The table shows when the current file was updated relative to kickoff, even if the earlier timestamp is unavailable.

To find newer files that still predate kickoff, choose **Still overdue · Newer timestamp**, then **Before kickoff** under **Current file timing for overdue games**. Timing counts cover all unchanged matchups in **Still overdue**, **Crossed six hours** and **Score withdrawn**, regardless of event search or reason. Choose **Any file timing** to include other reasons such as a changed schedule or a verified result.

Open **Persistent archive conflicts** when both reviews flag an archive mismatch for the same weekly game. Choose **All revisions** to see archived kickoffs or team codes that changed. The weekly matchup stays alongside both archive schedules. **Details unavailable** means the comparison lacks enough information to tell whether the conflict changed. These games remain excluded.

Open **Archive week coverage** when the same unverified game is missing from both archives but the week file status changed. Filter by week or change, or paste an exact event ID. **File now supplied** can include a reconstructed file. **Mapping changed** means at least one review could not align week numbers. Check the earlier and current labels and follow the suggestion in **Next check**. One week can affect several games. These rows leave weekly change counts and grades alone.

In **Review archive changes**, choose **New entry still unverified** when a previously missing record appears but the weekly final remains unconfirmed. Filter by earlier week coverage and expand the reason in the current column. **Earlier coverage unavailable** means the comparison lacks consistent, identified evidence about that week. A recorded score can still disagree with the weekly final. Missing or malformed archive results leave affected games ungraded.

Choose **Entry now missing** if an archive record disappeared while the weekly final stayed unverified. Check **Earlier reason** to see why the previous entry failed verification. Filter by **Current · Week file absent** to find missing files or **Current · Week file present** to investigate a missing event ID. Expand **Archive entry missing** for the next check. If the earlier review lacked an identified reason or the week evidence conflicts, that information appears as unavailable.

Open **Review archive changes** when it appears to inspect unresolved games whose archive status changed. Filter for a score now recorded, a score no longer recorded or another change in status. An archive score alone cannot confirm a weekly final. Earlier reviews without per-game archive checks still support schedule comparisons.

## Review changes to frozen grades

Open the full sample under **Performance** to find an event ID or filter by verified outcome. A partial ID can match several rows. Paste **Event** followed by a space and the full ID to check one game. If a filter hides it, choose **Clear forecast filters and keep search** to reveal it without retyping. An ID outside this league’s frozen sample gets a separate message.

Choose **Grade evidence** beside a graded outcome to see the away and home teams, winner, pregame cutoff, scheduled kickoff and weekly file time in UTC. The dialog explains the archive check performed when the review was built. In a comparison, use the button under **Current status** to check a new grade or a reversed winner. Escape or Close returns to the same row with your filters intact.

In **Performance**, select **Next frozen kickoff** under **Filter by status** to check the pending games that start next. Read the weekly and board deadlines separately. A file exactly 24 hours old at kickoff is still within the limit. **No exact card** means no current board card matches the original ID, ordered team codes and kickoff. The group advances on your device as each kickoff arrives. Rebuild the private review to check for schedule updates or results.

If the next kickoff is covered, check **Next frozen schedule recheck** for the first pending games that need a newer file or a missing listing. Choose **Frozen rechecks in next 24h** for all affected games starting in the coming day. The first group can fall beyond that day. Read the weekly and board columns to see which source to check before kickoff. The **Frozen rechecks** line in football coverage gives the same breakdown at build time.

Choose **Recheck pending games** under **Filter by status** to find missing weekly listings, files over 24 hours old and scheduled kickoffs reached since the review was built. To narrow the list, choose **Pending · Kickoff reached**, **Pending · File over 24h** or **Pending · No listing**. A game that reaches kickoff with an old weekly file appears in both groups and counts once in the overall total. The menu and summary count the full pending sample even when you search. Build a new review to check for updates. The offline clock cannot confirm a result.

To plan ahead, choose **Pending · Recheck before kickoff** when available. This separate group shows recent weekly files that would be over 24 hours old at the frozen kickoff if unchanged. The event ID, team order and kickoff must all match the weekly listing. Check **Weekly update** for each file’s 24-hour mark and the scheduled start in UTC.

At exactly 24 hours a file is still recent. Once it passes that mark, the game moves from the advance list into **Pending · File over 24h**. The forecast stays pending until a new review checks the evidence.

In **Performance**, use **Unverified games at build time** to see which original forecasts need a weekly final, archive confirmation or both. **Scores disagree** requires two usable scores for the same game. An invalid archive score still needs archive confirmation. Each group opens the forecast review and keeps your search. Use **Result checks for unverified games** inside the review to combine the group with other filters, including overdue status. Missing or inconsistent evidence can prevent the breakdown from appearing.

Choose **Weekly file for unverified games** to narrow the review to one file. The menu counts all unverified games in each file before search and filtering. Open **File** in a row to compare kickoff, the file timestamp, its 24-hour limit and the review build time in UTC. A recent file can still predate kickoff.

For unverified games, choose **Weekly file timing for unverified games** to see which updates came before, at or after kickoff. **No weekly listing** identifies missing games. Under **Weekly update**, open the file timing to compare the scheduled kickoff, file update and review build in UTC. A file from kickoff or earlier cannot verify a final. A later update still needs a matching score in the original archive.

In **Performance**, choose **Filter by status → First six hours at build** to find ungraded frozen games that had passed scheduled kickoff but still lacked a weekly score when the review was built. Open **Weekly evidence** to compare kickoff, weekly update, build time and the six-hour check in UTC. The archive status helps you decide what to check next. Even a recorded archive score needs confirmation from the weekly file. This filter stays fixed when the device clock advances.

In **Performance → Filter by status**, choose **Missing listing · Next check** for the next group of absent IDs or **Missing listing · Check due** for all whose six-hour deadline has passed. The weekly update column gives each deadline. Your device clock advances the reminders. Only a new review can show whether a listing returned.

Choose **Performance → Filter by status → Next six-hour check** to see the games with weekly listings at the next score deadline. This can include games that have yet to start. Read the projected weekly file age beside each game. Once the deadline arrives, the filter advances automatically. The private coverage summary stays at build time.

Choose **Next 24 hours · Score checks** to plan several checks at once. The list shows the next 24 elapsed hours in deadline order, with Eastern and exact UTC times. Each file age assumes no update before that game’s check. At the deadline the game moves to **Six-hour checks since build**. If the list is empty, **Next six-hour check** can still show a later deadline.

The private `--coverage` report groups games due together and counts how many games would rely on a weekly file over 24 hours old at each check. It includes the first deadline even if it falls outside the next day.

If you keep a review open, use **Performance → Filter by status → Six-hour checks since build** to find games that reached six hours after kickoff since the file was built. The summary shows the next check in Eastern time and UTC. Each reminder requires the same event ID, ordered teams and kickoff as the original forecast, with no weekly score at build time. It can appear on a pending or unverified game. Search by event ID or combine the filter with weekly file timing to investigate a specific game.

In **Data health → Weekly results across the season**, expand the score reminders and choose **Review forecast** to open that event in Performance. Only unchanged frozen matchups with a confirmed six-hour check have this button. **Back to score reminders** restores your filter and returns focus to the event if it is still due.

The device clock only tells you when to check again. Build a new private review to look for a weekly final and matching archive score. The reminder cannot change a grade.

When a listed game still lacks a score six hours after scheduled kickoff, choose **Score missing after 6+ hours** under **Filter by status**. The flag reflects the review’s build time. A game without a weekly listing cannot trigger it.

Each matchup lists the away team first. **Unconfirmed** groups pending, unverified and changed schedules. Ties are confirmed but excluded from binary scores. The three paired summaries always use the complete graded subset, regardless of filters.

For **Schedule changed**, choose **Compare schedules** to check the original team order and kickoff against the current weekly file. Search by either team's original or replacement code, or by a change such as “kickoff pending.” Exact UTC times distinguish kickoffs that look the same in Eastern time. Missing listings stay separate. A different matchup cannot supply a grade.

If **Archive schedule** appears in the dialog, compare its UTC kickoff and ordered teams with both listings. The note tells you whether the archive matches the frozen matchup or differs from both. This section requires a weekly result gap with a complete, unambiguous archive schedule. It never shows a score or changes the exclusion.

## Review unverified finals and overdue games

In **Data health**, search by team code, mapped name or event ID. A partial ID finds every game containing that text. Paste **Event** followed by a space and the full ID to find just that event. Filters search every game in the list. The count shows total matches and active filters. Above 50 matches, use **Result range** to move through groups of 50. Choose **Show all** to use your browser’s Find across every match. When the same games match in the same order, your range and expanded details stay open.

Choose **Clear result filters** to return to the first range of the full list without closing your weekly comparison. From the search field, press Tab, then Enter or Space to clear. Tab to the range selector when available, use the arrow keys to change the range and Tab again to reach the table.

For an ambiguous result, choose **Compare duplicates** to see only that event’s archive schedules. Press Tab to reach the table and use the arrow keys to scroll. Escape returns to the same row with your filters intact. If the weekly listing, result gap and duplicate group cannot be linked uniquely, the comparison is unavailable.

In Data health, open **Compare duplicate archive entries** when available. Read across each row to compare team order and kickoff with the weekly listing. The table includes repeated IDs within one week and across weeks. A matching row cannot confirm a result. Entry numbers indicate display order only.

Open **Archive week differences** in Data health when a weekly ID appears in another archive week. Check every listed occurrence, including entries in the expected week. Duplicate IDs stay excluded. Use **Review uncertain gaps** to inspect other events missing from the archive in the selected week.

In Data health, open **Missing archive entries** to see how many of each week’s unverified finals have no matching event ID anywhere in the supplied archive. The next check depends on whether the week file is available, absent, reconstructed or uncertain. Choose **Review** to replace the result filters with that week’s missing entries. Narrow by team or event ID, then use **Back to missing entries** to return to the week. The weekly totals stay fixed as you filter.

In Data health, expand unverified finals and overdue games. Choose **No entry** under Archive status to see all weekly IDs missing from the supplied archive. Narrow the list to **Week file absent**, **Week file present**, **Reconstructed week file** or **Week mapping uncertain**. Check the week numbering before investigating individual IDs when sources disagree. A file can exist without covering every game.

Choose **Review gap** on an unverified game to see which report needs checking. The dialog shows the weekly file time, its age and the archive status. Close it with Escape to keep your filters. You can also search by event ID in Data health under unverified finals and overdue games. Changed schedules and missing listings stay separate.

## Compare frozen grades across reviews

In a current private football review, open Performance → Compare frozen grades with an earlier review. Select an earlier HTML file built with this feature for the same league, season and frozen sample. The comparison identifies new and withdrawn grades, winner reversals, changes in status or reason, and changes in six-hour delay flags. Keep both files private. The comparison never replaces a grade.

Choose **All grade changes** to isolate new grades, withdrawals and reversed winners. Choose a single change type for a narrower view. Search both reviews by team code, outcome, reason or event ID. For an exact ID, type **Event** followed by a space and the full ID. Graded rows show which side won in each review. The summary always covers the full comparison. **Clear comparison filters** restores every changed game.

Open **Frozen games moved between weekly files** to check an event that kept its teams and kickoff but changed weeks. Expand it to see whether the winner, score or grade changed. A file can be newer than the old listing and still be older than the earlier copy of its own week. Check both files if either timestamp failed to advance.

Open **Previously overdue** to follow the frozen games that lacked weekly finals six hours or more after kickoff in the earlier review. The list includes games still waiting, even when nothing else changed. Choose **New grade** under **Current status of earlier delays** to see which games now count. Combine it with **Score recorded** under **Earlier archive evidence** to find games that already had archive scores. The same new grades appear in the main comparison.

Search by team code or enter **Event** and the full ID. Expand a game for both file times and archive checks. When available, use **Grade evidence**, **Review gap** or **Compare schedules** to inspect the current record. Clearing these filters leaves the main comparison unchanged.

Choose **New grade** to see games that started counting in the current review. Under **Earlier evidence for new grades**, narrow the list to games that were pending, had a different schedule, lacked a listing or weekly final, had an unverified final or were tied. A pending game without a weekly listing appears under **No earlier listing**. Its pending status remains visible.

Read **Earlier status** alongside the current winner. **Earlier final unverified** means the earlier weekly file contained a final without confirmation. **Earlier final missing** means the listed matchup had reached kickoff without a weekly final in that review. File times alone cannot tell you when a score arrived. Choose **Grade evidence** to inspect the current confirmation.

Choose **Grade withdrawn** for every game that stopped counting, or use **Reasons for withdrawal** in the same **Change type** menu to narrow the list. Read the prior winner under **Earlier status** and the exclusion under **Current status**. A revised schedule, missing weekly listing, missing weekly final or verified tie each has its own group.

When a weekly final is present, **Archive unconfirmed** means the current archive check found no usable matching score. **Scores disagree** requires both a recorded archive score and an explicit conflict. **Final unverified** means the available evidence cannot narrow the cause further. Each game appears in one withdrawal group. A reversed winner remains graded.

If both files lack a score for the same matchup, the comparison can show that scheduled kickoff passed or that the score became overdue. Neither change awards a grade. A score is overdue at six hours after the scheduled start.

Open **Score changes with the same winner** to see which side’s score changed between two graded finals. Choose **Newer**, **Same** or **Older** to compare weekly file times, then expand a game for exact UTC times. Where available, **Grade evidence** explains the current result. An unchanged winner leaves the binary grade intact. Games with the same or an older timestamp also appear in the warnings below, so the two counts can overlap.

Open **Weekly results changed without a newer timestamp** to check games where a final appeared, disappeared or changed in a file with the same or an older timestamp. Choose **Same** or **Older** and expand a game to compare both UTC times with kickoff. The warning list can include a corrected score even when the winner stayed the same and the frozen audit shows zero changes. Check the source files before interpreting a warning as a correction. A change in archive verification alone cannot establish a weekly score change.

Use **Unverified final added** or **Unverified final removed** under **Change type** to find games that switched between no weekly score and an unconfirmed final. Both reviews must list the same matchup as unverified. Check the current file timestamp before drawing conclusions. An older file can omit a previously reported final. Neither change awards or withdraws a grade.

Open **File age at kickoff for pending forecasts** to compare how old each weekly file would be at kickoff without another update. Both reviews must have weekly inventories and the same pending matchup, week and kickoff. The kickoff must still be ahead at the newer build. The comparison stays fixed as the device clock moves.

Choose **Now within 24 hours** to see which games gained a recent enough file. Combine **Still over 24 hours** with **Newer** to find updates that would still need another refresh. **Now over 24 hours** identifies a file that moved backward across the limit. Exactly 24 hours counts as within the limit. Search by team code or enter **Event** followed by the full ID. Expand a game for the kickoff, both file times and both 24-hour marks in UTC.

Choose **Review current forecast** inside a pending game to see that event alone in the current audit. The comparison uses the two saved file times. The audit updates its warnings as the device clock advances. **Back to pending comparison** restores the earlier audit settings and returns focus to the game. If you changed the comparison filters and hid that game, focus returns to the comparison search.

Open **Weekly files for games still unverified** to see which games have a newer, older or unchanged weekly timestamp. Expand a game to compare both file times with kickoff in UTC. Only games with the same event ID, week, team order and kickoff in both reviews qualify. The list can appear even when zero games changed. A newer timestamp alone cannot verify a result. When **Review gap** appears beside the current file, open it to check the current weekly and archive evidence. Press Escape to return to the same game.

In **Weekly files for games still unverified**, search by team code or partial event ID. Enter **Event** followed by the full ID to find one game. If filters hide it, the count names the options that will reveal it. A game outside this comparison may still belong to the frozen sample.

Use **Current weekly result** to separate games missing a score in the **First six hours** from those **Overdue** and those with an **Unverified final**. Expand a game to see its status at both build times. Choose **Weekly evidence** during the first six hours or **Review gap** for an overdue score or unconfirmed final when supporting records are available. The time of a weekly file update can differ from the time the review was built.

Use **Current archive status** to find games where the archive already has a score or needs investigation. Expand a game to read the earlier and current archive labels beside their weekly timestamps. **Status unavailable** means a review lacked the label. **No score** means the archive check found no score. A recorded archive score alone cannot verify a weekly result. The timestamps describe the weekly files and do not date changes in the archive.

If both weekly files lack a score, use **File timing without a score**. Choose **Advanced past kickoff** to find games where the earlier file was generated at or before kickoff and the current file was generated after it. Choose **Both after kickoff** to find games still missing a score after two post-kickoff snapshots. Combine either with the timestamp filter to narrow the list. A file generated exactly at kickoff does not count as a post-kickoff update.

The summary counts weekly listings added or removed by event ID. A new listing can still have a different kickoff or team order. Check the two status columns for the weekly report times and reasons. **Weekly schedule revised** identifies a game that still differs from the frozen matchup and moved again or changed teams between reviews. A pending game stays outside scoring until the weekly and archive sources confirm an eligible result.

## Check how filters affect team histories

In **Research lab**, expand **Filter impact** under a team when filters remove games. Compare games, losses and average scoring margin through the same date. The minimum combined score applies first, so **Last 5** selects the five most recent qualifying games. Selecting by final score can change the direction of the average margin.

Under **Games left out of this sample**, open either reason to inspect the dates, opponents, scores, totals and margins from the selected team’s perspective. Games below the minimum appear only in the first group. The sample limit leaves out older games that met the minimum. Each group shows its loss count. Unverified football results and overdue scores stay in the separate result gap review.

Choose **Show all through date** to remove the score and sample limits for both teams. The date, teams and saved filters stay in place. To revisit a filtered view, use **Remember these filters** before resetting and **Restore filters** afterward.

## Football team histories

Recent results and the Research lab use weekly finals confirmed by the archive for two uniquely identified teams. The exclusion count covers mapped unverified finals through the chosen date before score and sample filters. Expand the team’s exclusion summary to see the kickoff, update time, reason and archive status for each unverified final or overdue score. Data health also supports team code and name searches and retains games without reliable team mappings.

For a game beyond seven days with two confirmed team mappings, select **Compare histories** under kickoff. Choose the last five, last ten or full season for each team. Close the comparison or press Escape to return to the same row and filters.

In **Research lab**, choose two different football teams to see all verified meetings this season through the selected Eastern date. The minimum combined score applies to meetings and team logs. The sample size limits only the team logs. An empty table can reflect incomplete coverage.

Expand **Verified common opponents** in a football matchup, the Research lab or the **Compare histories** dialog on schedule-only cards and later listings. Each column shows that team’s score first against the opponent in the row. The Research lab uses the selected Eastern date. Matchups and later listings use the build date. Games below the score minimum remain visible and drop out of the mean margin. Changing the sample size affects only the individual team logs.
