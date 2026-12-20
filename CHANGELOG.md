# 2026-12-13 · Development preview

Introduced the NFL and college playoff archive with matchup comparisons, earlier game logs, saved notes, sortable statistics, source links and schedule checks. No production release.

## Season review

Added a separate private refresh path for current football and basketball schedules, adjusted statistics, research filters, saved estimates, historical validation and source coverage. Left the bundled historical example unchanged.

## Portable research and forward validation

Added notebook backup and restore, personal Brier scoring, an isolated forward cohort, manual two-way probability comparisons and a Cloudflare Pages static package builder. The generated season view stays private.

## Weekly result review

Added a searchable list of unverified football finals and overdue starts to the private Data health view. The public archive is unchanged.

## Private review comparison

Compare two compatible NFL or college football snapshots offline in Data health. Review schedule changes and changes to verified results without replacing earlier evidence.

## Football schedule freshness

Data health now lists seven-day starts with their board status, weekly update and age warning. The header counts stale weekly starts even for games absent from the board or withheld during validation.

## Matchup context freshness

Open football matchups now hide expired forecast wind and injury counts, explain why information is unavailable and preserve unfinished notebook edits. Both pregame displays expire at scheduled kickoff.

## Weekly listings in Matchups

Eligible football games missing from the board now appear as read-only schedule entries for the next seven days. Search by team code or name, filter by date and open both team histories in the Research lab.

## Missing matchup explanations

The private Data health view now explains each seven-day football start and can isolate games unavailable in Matchups. Schedule-only games remain visible even when the timed board omits them.

## Weekly report timing

The private forward review now shows when each weekly file was generated, distinguishes missing scores by update time and flags matching listings still without a score six hours after kickoff. Filter by reason, status or team code.

## Frozen grade comparisons

Performance now compares compatible private reviews by frozen event ID and shows new grades, withdrawals and winner reversals separately, even when the number of graded games stays the same.

## Archive availability

Private football reviews now distinguish a delayed weekly update from a missing archive entry or score. Filter both result reviews by archive status and compare changes across compatible frozen samples.

## Notebook result review

Added result filters for saved research across four leagues and explanations for delayed or missing football grades. The notebook shows the original saved start and retains the full personal scoring sample when filtered. Editing a note after a schedule change now preserves the original estimate until a replacement probability is entered.

## Notebook backup comparison

Private notebook imports now distinguish matching entries from conflicts. Compare the changed fields side by side without replacing your existing notes or estimates.

## Large notebook backups

Large private exports now offer numbered downloads. Download each part and keep them together. In the updated notebook, select every part from one export at once to restore it. Smaller exports still download as one JSON file.

## Private refresh reliability

Temporary Git read failures now get up to two retries. Refresh rejects empty or ambiguous week lists and writes the final report name only after the complete file is synced. Existing reports remain untouched.

## Weekly file coverage

Private football reviews now show the next and latest indexed starts, weekly file ages and unresolved results by week. Data health flags files outside the index and gaps between week numbers. Select a week's Review button to inspect its unverified finals and overdue games.

## Changes in weekly coverage

Data health now flags added and missing football weeks, older weekly file timestamps and previously verified results that lost confirmation. Filter changed events by either their earlier or current week.

## Overdue football scores

Private schedule comparisons now separate games crossing six hours without a score from weekly listing and result changes. Filter the delay table to review new delays, outstanding games and changes in confirmation.

## Verified football team logs

Recent results and the Research lab now use archive-confirmed weekly football finals. Each team shows how many mapped finals lacked confirmation, even when no game qualifies for the selected sample.

## Team result gaps

Expand a football team’s exclusion summary in Recent results or Research lab to review individual unverified finals and overdue games. Data health now searches both codes and mapped team names.

## Archive status changes

Data health now compares archive availability for unresolved football games across two private reviews. Filter newly recorded scores, lost confirmation and other archive changes separately from weekly schedule and result updates.

## Football kickoff times

Data health now lists weekly games awaiting kickoff times, with week and team filters and a direct event ID search. Comparisons distinguish a newly supplied kickoff, a removed time and a reschedule.

## Later football schedule

Private reviews can now search weekly games beyond the seven-day coverage window. Carry a team search from Matchups or open a week in Data health, then filter by Eastern date, code, name or event ID.

## Verified football meetings

Private reviews now let you compare both teams from a later weekly game without losing the schedule search. Research lab also lists verified meetings for two football teams under the selected date and score filters.

## Nearby football starts

Private football reviews show the closest listed kickoff on either side of a game for each team. The view flags missing mappings, pending kickoffs and simultaneous listings and shows the age of each weekly file.

## Searchable seven-day coverage

Football Matchups can carry a team, code, event ID and date into Data health. The seven-day table now shows each event ID and lets researchers narrow results by board status and availability in Matchups.

## College postseason schedule and frozen coverage

Private reviews can now load a college postseason week with one or both opponents still pending. The frozen comparison separates new and removed weekly listings from grade changes and rejects inconsistent weekly timestamps and archive evidence.

## Tracing football events

The private Performance review now identifies verified home wins, away wins and ties by frozen event ID. Filters leave the paired scores intact. In Data health, open an eligible seven-day matchup and return to the same filtered row.

## Weekly evidence for unverified games

Private football reviews link unverified games to the matching weekly report from Performance, frozen grade comparisons and Data health. Earlier reviews without gap IDs still support comparisons.

## Frozen schedule changes

Private football reviews show the original and weekly matchups together. The comparison now detects another schedule change even when the game stays excluded in both reviews.

## Football source timestamps

Data health now flags older board, ratings and NFL injury report updates when comparing private reviews. The comparison also identifies a missing NFL injury report and distinguishes stale sources from timestamps that moved backward.

## Seven-day board comparisons

Private football reviews now identify lost and gained board matches for unchanged weekly games. Data health separates these from games that enter or leave the seven-day window and shows changes in schedule-only availability.

## College schedule confirmation

Data health now separates newly listed weekly games that match earlier board-only cards from other additions. The comparison flags mismatched teams, changed kickoff times and pending identities. Week and listing filters work together.

## Unverified weekly changes

Private football comparisons now explain why a changed weekly final remains unverified. Filter changed games by reason, then open a reason to see the archive status and follow-up check.

## Weekly verification changes

Football reviews now separate finals that lacked confirmation from games that previously had no score. The verification filter also isolates new and revised listings, missing results, withdrawals and changed verified scores. Weekly result totals remain separate from frozen grades.

## Timing of missing football results

Weekly comparisons now separate verified results by whether the earlier review lacked a score before kickoff, in the first six hours or after the overdue threshold. The frozen comparison identifies when scheduled kickoff passed or a missing score became overdue without a grade change.

## Overdue score filters

Private football reviews now show how many overdue games have a weekly file from before, at or after kickoff. Filter by file time and open the exact timestamps in Data health or a team’s result history.

## Scores still missing across reviews

In private football comparisons, filter games that stayed overdue by whether the weekly file time advanced, stayed the same, moved backward or was unavailable. Open a timestamp to see both updates relative to kickoff.

## Weekly timestamp warnings

Private football comparisons now flag listing and score changes when the corresponding weekly file has the same or an older timestamp. Filter by warning and week to check both sides of a move. The comparison leaves grades and saved research intact.

## Frozen games in weekly comparisons

Private football reviews now link weekly changes to the original frozen games. Filter for matching, revised or missing listings and open the current schedule or result evidence without leaving the comparison.

## Searchable frozen grade changes

Performance now shows the winning side for each graded matchup in both reviews. Search changed games or isolate new grades, withdrawals and winner reversals. Filtering preserves the complete summary and the original sample.

## Personal estimate timing

The notebook preserves fractional seconds when grading, reviewing moved starts and checking backups. Expanded entries and schedule warnings show exact UTC times. Imports require a time zone, and a malformed timestamp stops the entire import before any saved entries change.

## Football score reminders and source ages

Private reviews now show the next six-hour score check and identify weekly games that reach that point after the build. Source age warnings, injury cutoffs and mixed board and weekly listings preserve fractional seconds. Recorded results and grades stay fixed.

## Aging football coverage

Private reviews warn when the original seven-day window expires. Matchups and Data health link to weekly starts outside that window that are now within seven days. Filter later games by time remaining without changing the original coverage or grades.

## Football games entering coverage

Compare private snapshots to see which unchanged weekly games entered the newer seven-day window. Filter by board match, schedule-only visibility or exclusion. Each row shows the weekly file ages at both build times. The weekly change and board gain counts stay separate.

## Follow-up for earlier football starts

Data health now checks the earlier seven-day weekly schedule against the newer review after kickoff. Find missing scores, verified results, unverified finals and schedule changes even when the weekly change count is zero. Frozen grades stay separate.

## College board-only follow-up

Data health now follows earlier college board-only games through scheduled kickoff, including games beyond the original seven-day window. Filter exact weekly matches separately from missing listings, conflicts and unresolved identities. The comparison leaves weekly counts and frozen grades unchanged.

## Upcoming college schedule changes

Data health now shows added, missing and revised college board cards even when both weekly schedules are unchanged. Each comparison shows whether the board timestamp advanced. Weekly counts and frozen grades remain separate.

## Trace a game across football comparisons

Search weekly changes and follow-up tables by exact event ID. Jump to a match or its active filters, including when no weekly listing changed. Comparison totals stay visible.

## Team history filter impact

When score or sample filters remove games, team logs show how the selection affects losses and mean margin. Research lab can restore all available games through the selected date without replacing saved filters.

## Inspect games removed by filters

Expand Filter impact in team histories to see the games and losses left out by each filter. Each list shows both teams’ points, the combined score and the margin from the selected team’s perspective.

## Archive matchup discrepancies

Football result gaps now distinguish kickoff differences, team code differences, both and incomplete matchups. Expand the comparison to check exact times and team order. Disputed scores remain excluded.

## Persistent archive conflicts

Compare archived football schedules even when the weekly listing and archive status stay the same. Filter for revisions, unchanged conflicts or unavailable details. Exact event lookup includes the new table.

## Archive week coverage · December 15, 2026

Added filters for missing football event IDs by archive file availability, reconstructed weeks and uncertain week mappings. Existing grades and archive comparison statuses stay unchanged.

## Football week differences · December 15, 2026

Data health lists conflicting week numbers by event ID, flags duplicates and links to missing events with uncertain week mappings.

## Duplicate archive schedules · December 15, 2026

Added a private Data health comparison of each duplicate entry with its weekly teams and kickoff. Duplicate IDs remain excluded even when schedules agree.

## Direct duplicate review · December 15, 2026

Ambiguous football results now open a comparison of the selected event’s archive entries. Closing the dialog restores focus without clearing filters.

## Football result filtering · December 15, 2026

The private review reuses Eastern date and time formatters. Equivalent searches keep expanded result details open. Clearing filters still restores the entire list.

## Football result filter reset · December 15, 2026

Data health now shows active filter counts and a Clear result filters button. Resetting the list keeps the weekly comparison open.

## Football result ranges · December 15, 2026

Large lists of unverified finals and overdue games now open with 50 rows. Search covers all entries and accepts a pasted Event label for an exact match. Keyboard users can select any range or show all matches together.

## Frozen forecast search · December 15, 2026

The private Performance table accepts pasted Event labels. It distinguishes a game hidden by filters from an ID outside the frozen sample. Clearing the four filters keeps the search in place. A new status option isolates weekly listings missing scores six or more hours after scheduled kickoff.

## Pending football forecasts · December 15, 2026

The private Performance view identifies pending games that need a newer review. It flags missing weekly listings, files over 24 hours old and scheduled kickoffs reached while offline. Corrected four progress entries that described all ungraded games as pending.

## Weekly file timing for unverified forecasts · December 15, 2026

The private Performance view now groups unverified games by when the weekly file was issued relative to kickoff. Open a row’s timing to compare the exact kickoff, weekly file and review build times in UTC.

## Weekly updates across frozen reviews · December 15, 2026

Performance now compares weekly timestamps for games still unverified in both private reviews. Reviewers can see when a score became overdue while the weekly file stayed unchanged.

## Unverified finals across reviews · December 16, 2026

The private Performance comparison now identifies weekly finals that appear or disappear while a game stays unverified. Search either weekly status or filter by change type. The current status shows whether the weekly timestamp advanced, stayed the same or moved backward.

## Frozen result freshness warnings · December 16, 2026

Performance now flags weekly finals that appear, disappear or change without a newer file timestamp. Reviewers can isolate unchanged and older timestamps, including score corrections that preserve the winner. The warnings leave grading unchanged.

## Saved research lookup · December 16, 2026

The private notebook now shows event IDs and lets you search saved matchups by team or ID. An exact lookup distinguishes a game hidden by the result filter from one missing in this league and season. Each filter can be cleared separately.

## Weekly evidence for saved estimates · December 16, 2026

The private notebook now explains missing football results in place. Review the weekly timestamp and archive status, see when the six-hour check falls and return to the selected entry without changing the estimate or draft.

## Compare saved and revised matchups · December 16, 2026

The private notebook now shows which teams or start times differ for estimates excluded after a schedule change. The comparison keeps the probability with the original matchup and shows how the estimate time relates to a moved start.

## Weekly file age filter · December 16, 2026

The private seven-day football review can now isolate games with older weekly files or no weekly listing. Counts update offline and the selected age group survives a trip to Matchups.

## Later football schedules · December 16, 2026

When games move within seven days, the private review flags how many rely on weekly files over 24 hours old. Reviewers can combine file age with kickoff timing, week, date and search, or clear all later game filters at once.

## Pending football forecasts · December 16, 2026

Performance now separates pending games by kickoff, stale weekly file and missing listing. Counts update offline. Each game counts once in the total even if it has two reminders.

## Six-hour score reminders · December 16, 2026

In Data health, reviewers can now separate exact frozen matchups, revised listings and other games when checking for missing scores. The filter stays selected as new reminders appear.

## Frozen forecasts in result gaps · December 16, 2026

Data health can now isolate unverified finals and overdue games that match the original forecasts. Reviewers can separate revised schedules and combine the matchup filter with archive status, week, timing, reason and search.

## Compare revised schedules in Data health · December 16, 2026

Weekly result gaps now show how revised games differ from the frozen schedule. Search by either team code or the type of change, then compare both listings without losing the selected filters or range.

## Evidence for graded football games · December 16, 2026

The private Performance audit now explains why a game counted. Check the original matchup, verified winner and UTC timeline from the forecast snapshot through the weekly final. When comparing reviews, open the evidence beside the current grade.

## Football scores that changed without a new winner · December 16, 2026

Performance now lists score differences between graded games even when the weekly file is newer and the winner stayed the same. Reviewers can see which side’s score changed and check the current grade without changing the frozen comparison.

## Withdrawn football grades · December 16, 2026

The private Performance comparison shows why a game stopped counting alongside the earlier winner. Reviewers can filter withdrawals by reason and search for an event without changing the grade totals.

## Earlier evidence for new football grades · December 16, 2026

Performance now shows what the earlier review recorded before a game began counting. Reviewers can filter new grades by six earlier states, search by event and open the current grade evidence.

## Frozen forecasts in the seven-day schedule · December 16, 2026

Data health now distinguishes original matchups, revised schedules, unresolved teams and games outside the frozen sample. Reviewers can combine these groups with board coverage and weekly file age and return from a game with the same filters.

## Frozen forecasts beyond seven days · December 16, 2026

Reviewers can now find later weekly games that still match an original football forecast and isolate changed or unresolved matchups. The selection stays in place while checking file age, kickoff timing and team histories.

## Compare revised games beyond seven days · December 16, 2026

Later football listings now show what changed since the forecast. Reviewers can find a game by its original team code or the reason for the change, then compare both schedules without losing their filters.

## Compare changes in the seven-day schedule · December 16, 2026

Data health now shows which teams or kickoffs changed from the frozen forecast, including on weekly games withheld from Matchups. Search by the original team code or change reason and compare both schedules without losing your place.

## Find upcoming games in older football files · December 16, 2026

The weekly inventory counts future kickoffs from files over 24 hours old. Open a count to review just those games in the seven-day or later schedule. Counts drop as kickoffs pass.

## Six-hour checks for frozen forecasts · December 16, 2026

Performance now shows the next score check and filters games that crossed six hours after kickoff since the review was built. Open weekly timing details stay in place as more games qualify. The original status and grades stay fixed.

## Open a forecast from a score reminder · December 16, 2026

Use **Review forecast** on an exact six-hour reminder in Data health to open just that event in Performance. **Back to score reminders** restores the selected group and keyboard focus.

## Compare changed schedules from score reminders · December 16, 2026

Revised reminders in Data health now identify what changed. Choose **Compare schedules** to see the frozen and weekly listings together. Closing the dialog returns to the reminder even if another check arrived while it was open.

## Search score reminders · December 16, 2026

Search by team code or event ID in Data health. For revised games with a comparison, search by the original code or the change as well. The reminder count identifies matches hidden by the selected group. Returning from Performance keeps your search.

## Weekly file timing on score reminders · December 17, 2026

Compare the weekly update and scheduled kickoff in UTC. Filter reminders by whether the file was updated before, at or after kickoff. The file age updates as the review stays open.

## Review newly overdue scores · December 17, 2026

Filter games crossing six hours by when the current weekly file was updated relative to kickoff. Open the timestamp to compare both files and inspect the current result gap for a matching unverified forecast.

## Filter persistent delays by current file timing · December 17, 2026

Weekly comparisons now show when the latest file was updated relative to kickoff for games still overdue. Combine that timing with the timestamp change to find newer files that still predate kickoff.

## Next kickoffs from older weekly files · December 17, 2026

Data health shows which weekly files to check first in each football schedule window. The next affected kickoff, simultaneous starts and week numbers stay visible with the inventory closed. Each weekly shortcut includes its next start.

## Plan weekly schedule rechecks · December 17, 2026

Data health lists recent football files that would pass 24 hours before their next timed kickoff if unchanged. Each entry shows when the file reaches 24 hours and when the next game starts. The list updates while the review stays open.

## Plan pending forecast rechecks · December 17, 2026

Performance now shows which pending games would have weekly files over 24 hours old at kickoff if unchanged. The new filter shows exact matches only. The summary gives the next 24-hour mark and each row shows its own timing.

## Compare pending file age at kickoff · December 17, 2026

Performance now shows which pending forecasts gained a weekly file recent enough to last through kickoff, which still need a refresh and which lost coverage. Filter by timestamp change and search by team code or exact event ID.

## Open the current forecast from a pending comparison · December 17, 2026

Reviewers can now open one pending game in the current forecast audit and check its latest clock warnings. Returning restores the prior audit filters and keyboard focus in the comparison.

## Find weekly updates that passed kickoff without a score · December 17, 2026

Performance now counts games whose weekly files moved past kickoff while both reviews still lacked a score. Filter by file timing and timestamp direction together, even when no frozen grades changed.

## Compare archive evidence for unverified games · December 17, 2026

Performance shows both archive statuses beside the weekly file times. Reviewers can filter by current archive status, including games with a recorded archive score that still lack a verified weekly result.

## Inspect games behind a weekly schedule reminder · December 17, 2026

Open a pre-kickoff reminder in Data health to see affected games across both windows. The list keeps its order while the file ages and kickoffs pass. Keyboard focus returns to the reminder or to the weekly inventory if the reminder expired.

## Plan a refresh for later games in the same week · December 17, 2026

Data health now counts later kickoffs that would use a file over 24 hours old even when the next game is within that limit. Open the week to see the affected games. Keyboard focus follows the week as it moves to the next-kickoff reminders.

## Check weekly file age for saved football games · December 17, 2026

Notebook now separates games with older weekly files from games that would need a refresh before kickoff. Combine these reminders with event search and result filters. Expand a matchup for the update time and 24-hour deadline.

## Check saved football results after kickoff · December 17, 2026

Notebook shows the next score check and the number due. Filter saved games by the first six hours after scheduled kickoff or by checks already due. The clock leaves results and grades unchanged.

## Keep notebook score checks after kickoff · December 17, 2026

Opening a review in the first six hours after scheduled kickoff preserves the score reminder when the weekly score is still missing. Closing an evidence dialog no longer saves an unfinished draft. Keyboard focus returns to the schedule filter if the original entry moved out of view.

## Find scores already overdue in a review · December 17, 2026

The Notebook weekly schedule filter separates scores already overdue when the review was built from checks that came due afterward. Search by event or team within either group. Both leave grades unchanged.

## Review saved estimates with unverified finals · December 17, 2026

The Notebook result filter now groups unverified football finals across archive reasons. Each entry keeps its own reason and links to weekly evidence. Grades remain unchanged.

## Find missing weekly team identifiers · December 17, 2026

Data health now filters college football result gaps by missing team key and shows the affected side. The notebook requires a resolved weekly matchup before using a verified score for personal grading.

## Open missing-key gaps from the weekly inventory · December 17, 2026

Data health now shows how many result gaps have missing team identifiers. Open an affected week directly and return to its shortcut by keyboard. The full weekly review remains available.

## Compare college team keys · December 17, 2026

Data health can now filter weekly changes by newly missing or restored team identifiers. The earlier and current columns identify the affected side. Reviews without the new information still support the existing comparison.

## Follow up on persistent college team keys · December 17, 2026

Weekly comparisons now show games missing a key on the same side in both reviews, even with zero changed events. Filter by side or weekly timestamp and use exact event search to inspect the matchup and file times.

## Inspect current results alongside persistent college team keys · December 17, 2026

Filter persistent missing identifiers by current result and expand an unverified final or overdue score reason for archive details and follow-up guidance. Exact ID search also works with the result filter.

## Locate missing archive records in weekly comparisons · December 17, 2026

Weekly changes and persistent college team keys now separate unverified finals by archive week availability. Filter for missing files, missing events in available files, reconstructed weeks or uncertain week mappings.

## Compare archive week coverage · December 17, 2026

Football reviews now flag week file changes for unverified finals still missing from both archives. Filter by change or week and inspect the next check for each affected game. The comparison keeps file coverage separate from recovered results.

## Keep football reviews available when archive results are unusable · December 17, 2026

Missing results collections, malformed individual scores and unreadable kickoff times now leave affected games unverified while other valid games can still be checked. Weekly comparisons show earlier week coverage and current verification reasons for newly available archive entries.

## Track missing football archive entries · December 18, 2026

Weekly comparisons now show why a vanished entry was previously excluded and whether the current week file is available. Filter new and missing entries together or separately without changing grades.

## Compare weekly file age beyond seven days · December 18, 2026

Data health now shows which later football games gained recent files, stayed stale or crossed the 24-hour limit between reviews. Filter by update direction, check affected week counts and find a game by event ID.

## Follow pending college opponents · December 18, 2026

Weekly comparisons now distinguish one newly named team, a fully named matchup and a return to TBD. The listing filter works with week, timestamp warning and exact event ID filters.

## Check archive status beside overdue weekly files · December 18, 2026

Filter overdue games by archive status and weekly file timing together. Persistent delays show the earlier and current archive checks. Keyboard lookup can take you directly to the filter hiding a game.

## Explain late football finals that remain unverified · December 18, 2026

The overdue comparison now preserves the earlier archive check when a weekly final arrives without confirmation. Filter by exclusion reason, compare both weekly timestamps and inspect the current evidence for a matching frozen game.

## Investigate withdrawn football scores · December 18, 2026

The overdue comparison separates previously verified scores from excluded finals when a weekly score disappears. Filter by the earlier exclusion, compare timestamps and open the current evidence for a matching frozen game.

## Check weekly updates for upcoming games · December 18, 2026

The private football comparison now shows weekly file age for unchanged matchups in both seven-day windows. Filter by current coverage, file age and timestamp direction even if the board stayed the same. Games entering the window have the same timing filters in their own table.

## Identify original forecasts in weekly freshness checks · December 18, 2026

The private football comparison now counts exact frozen matchups affected by stale weekly files. Reviewers can filter for the original matchup, a revised game or an ID outside the sample. Revised games show the original teams, kickoff and what changed.

## Trace earlier starts to frozen forecast evidence · December 18, 2026

The private football comparison now links matching earlier starts to current grade evidence and missing-result checks. Reviewers can isolate schedule revisions, week changes, unresolved teams, missing listings and events outside the sample. The same checks cover earlier college board cards without a weekly listing.

## Reconcile overdue football games after verification · December 18, 2026

The private overdue comparison now retains the earlier archive check when a final arrives. Reviewers can filter by that check, compare weekly timestamps and open current grade evidence. Verified results and confirmed forecast grades have separate counts.

## Track archive updates and late weekly finals · December 18, 2026

The private football comparison now flags newly recorded archive scores still awaiting weekly finals. Reviewers can filter earlier delays by weekly timestamp and check verified and unverified finals that appeared under the same or an older timestamp.

## Review weekly finals missing from the archive · December 18, 2026

Football Data health now groups missing archive entries by week, shows the next check and opens the affected finals directly. A keyboard return button restores focus to the selected week.

## Check frozen games before a score is overdue · December 18, 2026

Performance now filters frozen football games that still lacked a weekly score during the first six hours after kickoff. Weekly evidence shows the exact UTC timeline, archive status and next score check. The filter preserves the original build status when a reminder comes due.

## Find unverified games across football reviews · December 18, 2026

Performance can now find a frozen game even when its status stayed the same. Filter by current weekly result, search by team code or event ID and open the current evidence without leaving the comparison. Exact searches identify filters hiding the requested game.

## Find football games awaiting scores · December 18, 2026

Data health lists weekly games from scheduled kickoff until their six-hour reminder. Both lists now show checked archive status alongside weekly file timing when evidence is available.

## Football forecast coverage · December 18, 2026

Performance now accounts for verified finals excluded from point errors and the 24-hour comparison. It distinguishes a reused entry from a later forecast with the same margin. An unreadable numeric field excludes that selection while preserving the verified result.

## Weekly football result checks · December 18, 2026

The weekly preflight check now flags overdue scores even in recent files. Preflight and the private review share the same result validation. A text value such as `"false"` can no longer mark a college game complete.

## Locate missing football results · December 18, 2026

An exact event search in Data health now identifies filters hiding a result gap. Show this event keeps compatible filters. For games outside the gap table, the search reports weekly status at build time when the schedule can be validated.

## Compare conflicting football schedules · December 18, 2026

Data health now shows both listings when a team or kickoff disagreement keeps a game out of Matchups. Search by either set of team codes, the difference or which file was updated last.

## Season-wide football preflight · December 18, 2026

Omit the week path to check an entire local season. The report counts upcoming and overdue games affected by older files. Single-week checks now also detect repeated college IDs across the season manifest.

## Find football games awaiting weekly finals · December 18, 2026

Filter the first six hours and later score reminders by archive status. Search both lists by event or team and check whether a newer weekly file is needed. Returning from Performance restores the reminder’s archive selection.

## Locate missing football games from Matchups · December 18, 2026

Search by an exact event label to see why a card is missing. Clear a blocking date or follow the event directly to the relevant Data health list. Partial searches still work.

## Reject ambiguous source fields · December 18, 2026

Private refresh now stops when a JSON object repeats a field or a football forecast or exclusion CSV has ambiguous headers, inconsistent row widths or invalid quoting. Weekly preflight also flags repeated fields. Diagnostics omit record contents.

## Find excluded football games · December 18, 2026

Data health now explains excluded board games across the full future schedule. An exact event search in Matchups can open the board exclusion even when there is no weekly listing.

## Explain retrospective probability coverage · December 19, 2026

Performance counts each reported weekly football final once. Review unverified games by reason in Data health and see why some verified games could not enter the probability comparison.

## Find which football results need another source · December 19, 2026

Performance now groups unverified frozen games by the evidence still needed. Open a group to inspect the weekly and archive checks. The review separates invalid archive values from two conflicting scores.

## Check the age of weekly football results · December 19, 2026

Data health can filter overdue games and unverified finals by the age of their weekly files. Age labels update in the results and team tables as time passes. Kickoff timing and result verification stay fixed for the review.

## Require exact football timestamps · December 19, 2026

Private refresh now rejects timestamps that would silently change a kickoff or forecast cutoff. A malformed archive kickoff leaves its game unverified while other games remain eligible for review.

## Protect football forecast exclusions · December 19, 2026

Private refresh now stops when ambiguous source labels could hide a flagged build, substitute an older forecast or admit a reconstructed result. Earlier reviews stay intact.

## Plan football file updates before kickoff and score checks · December 19, 2026

Single-week and season preflight now distinguish weekly files already stale from those that will age past 24 hours before kickoff. They also count games awaiting weekly finals by update timing and show how many reach the six-hour check within an hour.

## Find score checks due within an hour · December 19, 2026

Data health now shows how many weekly games will reach the six-hour score check within an hour. Filter the list by time remaining alongside the existing evidence filters and search. Offline clock changes leave grades and result evidence unchanged.

## Validate football archive numbers before grading · December 19, 2026

Fractional archive scores can no longer round into agreement with weekly finals. Retrospective probability checks catch values just outside zero and one while retaining independent point evaluations. Refresh rejects ambiguous college archive ID formats before matching games.

## Find games by schedule source · December 19, 2026

Football Matchups now separates games listed by both sources from schedule-only and board-only games. Review a schedule-only game's coverage directly and recover exact search results hidden by the source or date filters.

## Check board coverage beyond seven days · December 19, 2026

Football Data health now separates later weekly games into matched games, withheld listings and games without an upcoming board entry. Search withheld listings by team code or reason and compare exact kickoff times.

## Compare later football coverage · December 20, 2026

The weekly file age comparison now flags board matches lost and gained beyond seven days. Games entering the seven-day window show earlier coverage when available.

## Reject ambiguous football matchups · December 20, 2026

Matching scores can no longer confirm a game when the weekly and archive records repeat missing, placeholder or duplicate team codes. Data health keeps these games visible for follow-up. Matchups with the same issue stay off the board.

## Find missing football results by week · December 20, 2026

Data health groups overdue games by the weekly file to recheck. Filter result gaps by missing evidence or conflicting scores, then return to the selected week by keyboard.

## Football team codes in preflight

Weekly and season checks now flag unusable team codes even when both team keys are present. A missing college abbreviation no longer stops the entire review.

## Football preflight follow-up

Use `--recheck` on a local season to see which weeks have overdue scores, upcoming games in stale files or approaching checks. Default output and exit rules are unchanged.

## Football point forecast checks

Reject malformed numeric cells at the selected cutoff. Keep large finite errors in the comparison when squaring them directly would overflow. Check that both cutoff totals account for every eligible game.

## College football result validation

Preflight and private refresh reject a college game whose supplied status contradicts its completion flag. Running scores cannot become weekly finals through a contradictory flag.
