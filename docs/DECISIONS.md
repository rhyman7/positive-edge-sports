# 2026-12-13

Use a portable Python-built page to match the existing static ecosystem and avoid a hosted runtime. Start with the completed 2024 playoffs in both sports because the entire bracket can be checked manually. Keep outcomes collapsed in matchup views. Use separate full-bracket statistics. Preserve owner branding. Use a provisional 24-hour schedule review threshold only in preflight. It is not a freshness guarantee for other feeds.

## Season implementation

Use the existing rating engines through validated adapters. No model coefficients or source changes. Keep a current private build separate from the public historical example because publication rights vary by field. Use last valid recorded forecast at or before each point horizon and a separate frozen probability cohort. Exclude both ambiguous copies of an event. Treat 24 hours for schedule warnings, six hours for displayed wind and seven days for injury entry recency as operational defaults subject to review.

Include basketball alongside football because the existing static team feeds support reuse. Keep efficiency scales sport-specific. Limit round-trip storage to the browser, with one restorable filter selection per league. No paid data access, signup, tracking, push notifications or hosted backend.

## Schedule checks

Use a rolling seven-day window at build time rather than assuming the board should contain all remaining weeks. Surface college board-only events with their uncertainty. Use a six-hour lag flag for investigation only. Keep retrospective comparisons and forward scoring gates unchanged.

## Weekly result reconciliation

Start with weekly events so missing archive entries remain visible. Count each weekly ID once even if multiple archive rows claim it. Show overdue starts separately from reported finals and include the weekly update time to distinguish stale files from missing scores. Reuse the existing verification decisions. Keep archive exclusion counts and the frozen panel independent of these filters.

## Comparing private snapshots

Compare two user-selected builds in memory by league, season and weekly event ID. A new ID and a missing ID remain separate even when the teams look alike. The browser reads only the embedded JSON as data and never opens the selected HTML as a document. Check the earlier build clock, duplicate IDs, row format and aggregate counts. These checks cannot authenticate a user-edited file. Keep all comparisons outside grading, notebook storage and the public archive.

## Schedule freshness

Use all timed weekly starts in the build window as the denominator for weekly age warnings. Restricting this count to visible matches would hide stale sources when validation withholds a game. Keep board age, weekly age and elapsed kickoff separate. Refresh labels in place to preserve unsaved notes, focus and open details. An empty weekly window supplies no freshness evidence.

## Expiring pregame context

Use the same clock as the schedule warnings and retain independent limits for wind and injury listings. Suppress both at the scheduled start because the private snapshot cannot establish whether a game is underway or postponed. Change only the relevant text and table. If the expiring table held keyboard focus, return focus to Game context. Leave the editor and other controls in place.

## Weekly games missing from the board

Keep schedule-only listings outside the board dataset so that an incomplete board stays measurable. Allow direct navigation to the two teams' historical results using their validated names. Label each history region by team for keyboard and screen reader navigation. A reference to a weekly event in the frozen panel keeps its existing disposition independently of this display.

## Explaining missing matchups

Keep the comparison with the timed board separate from visibility in Matchups. Record the first failed check during validation so the explanation and the decision use the same evidence. An upcoming timed board entry takes precedence over an older or undated copy of the same ID. A missing weekly counterpart cannot establish a cancellation. The filter changes only visible rows.

## Result timing in the prospective review

Use the same missing-score explanations and six-hour threshold in Data health and Performance. Keep both tied to build time so reopening an old file cannot imply that a refresh occurred. A file generated exactly at kickoff provides no post-kickoff evidence. Distinguish report generation from the time a provider observed a result, which is unknown.

## Frozen grade comparisons

Match by the original event ID within the same digest-checked cohort. Require identical kickoff and side order per event and reconcile the reported statuses against each file's weekly index. Never align games by array position or team name alone. Reject the entire comparison when the files disagree on cohort membership. Preserve both files and the current evaluation. The original digest identifies the frozen source but cannot authenticate an imported HTML file.

## Independent archive checks

Check archive availability even if the weekly file predates kickoff or has no listing. Match Performance against the original frozen event and Data health against the current weekly event. Keep ambiguous and reconstructed entries separate. A matching archive score alone cannot establish finality or supply a missing weekly score. Only compare archive labels when both snapshots contain them.

## Notebook result explanations

Keep the existing outcome lookup as the only source of personal scores. Consult weekly diagnostics only after an eligible estimate lacks an outcome. Match the saved start and team order against the weekly event, using resolved names instead of abbreviations. Keep missing or ambiguous identity explicit. Freeze delay explanations at build time. Filter the displayed rows without recomputing the overall mean or writing to notebook storage.

For an existing personal estimate, compare the scheduled instant and ordered teams before prefilling the editor. A different or missing identity leaves the probability field blank. A note-only save keeps the prior estimate and timestamp. Entering a new probability in this blank field replaces the prior estimate, even if the number is the same. A saved zero is a valid probability.

## Notebook import conflicts

Keep the existing league, season and event ID as the key. Add new keys only after validating the whole file. Never select a winner based on an editable device timestamp. Compare ordered teams, scheduled start, numeric probability, estimate time and exact note text. Equivalent instants and percentage formatting match. Ignore the last edit time and ignore estimate time when neither record has an estimate. A blank probability differs from zero.

Display one conflict at a time in the current view. Keep the original backup for later review. The comparison does not write incoming differences into the notebook, evaluation or future exports. Discard the comparison on a new import or view rebuild and ignore a file read that finishes after its input was removed.

## Large notebook backups

Use the same limits on export and import. Measure the serialized JSON in UTF-8 bytes, including separators and metadata. Keep the original single-file format whenever possible. Above either limit, prepare a fixed set of numbered downloads, each triggered by the user so the browser need not allow automatic multiple downloads. A new export includes later edits.

Validate every selected part and key before adding anything. Match parts by a random export identifier, never by filename. The identifier guards against accidental mixing and provides no authentication. Accept a complete set in any order. Preserve existing entries under the same conflict policy. Browser storage quotas still apply, so keep the downloaded files even after importing.

## Refresh failure handling

Retry only selected transient Git fetch and file-read errors. Keep each blob read tied to the selected commit. Never substitute a previous week, change the frozen source or fall back to partial data. Suppress raw Git diagnostics and identify the repository and operation on failure. Reject empty week lists and duplicate or invalid week numbers before reading weekly files.

Render the private report in memory and finish cleaning up downloaded inputs before writing the requested output. Flush and sync a temporary file in the destination folder and install its final name without replacing any existing file. The final name remains unavailable during writing. A competing writer keeps its file. Normal exceptions and keyboard interrupts clean up staging. This does not guarantee recovery from a machine crash.

## Weekly file coverage

Use only validated games from the season index for schedule and result counts. Compare the index with one- and two-digit JSON filenames in the weekly directory. Flag unlisted files by name without reading their contents into the review. Reject a missing indexed file even when an alternate spelling exists. Report skipped numbers only between the smallest and largest indexed weeks. No assumption about league season length, bye weeks or postseason completeness is required.

Show the next and latest listed starts at build time even when the seven-day window has no timed starts. Keep the weekly update clock independent of the board. A file can age after the build while its counts remain fixed.

## Comparing week membership

Compare explicit event IDs and week numbers across snapshots. A stable league total can hide a missing week, a replacement listing or a move. Keep moved events visible under either week filter, even when a week disappears entirely. Avoid inferring cancellation, schedule completeness or result validity from these changes.

Use the optional inventory only for checking report times. Reconcile each week's game and result counts against event rows and reject duplicate weeks, impossible clocks and mismatched counts. Older reviews without an inventory still support membership checks. These consistency checks cannot authenticate an imported file. No comparison writes to the notebook or grades.

## Score delays between builds

Compute each delay from that review's build time and scheduled kickoff, independently of the device clock. Retain microseconds so that the browser agrees with the Python cutoff. Check supplied week and season delay counts against the event rows. Show each affected ID once, with separate earlier and current states, including when the source comparison is empty. A changed matchup or kickoff takes priority over attributing a transition to a score.

## Football team history eligibility

Apply the existing archive verification set before constructing team game logs for Recent results and the Research lab. A conflict can otherwise affect both opponents' averages, ranges and sensitivity to removing a game. Keep verified losses and ties. Require both identities in the weekly event and distinct, unambiguous mappings into the rated pool. Leave unconfirmed scores in the reconciliation workflow. A team exclusion count uses only kickoff times so a score filter cannot reveal an unconfirmed value.

This rule governs descriptive history. It leaves notebook outcomes, prospective grading, model evaluation, ratings and basketball log eligibility unchanged.

## Linking result gaps to team histories

Associate weekly gaps with resolved team pairs by event ID during the private build. Kickoff times can coincide, and partial code matches can select unrelated games. Use exact team membership for the history view and reserve substring search for Data health. Keep unresolved rows in the league review. Use the same gap table in both views so researchers can inspect the reason and archive status without losing their filters. Only confirmed results contribute to history statistics.

## Separate archive and weekly changes

A weekly file can stay unchanged while the archive gains or loses a matching score. Compare availability labels for the same unresolved games independently of weekly event counts. Reuse the private event index without reading saved notebook entries or adding score fields. A change in archive status never authorizes a grade.

Check the indexed labels against the complete Data health gap list, including duplicate counts, and reconcile update times with the weekly inventory when present. Missing legacy indexes disable only the archive comparison. Inconsistent evidence in a supplied index invalidates the comparison and clears old rows. These checks cannot establish the authenticity of a user-supplied file.

## Handling unconfirmed kickoff times

Use the same kickoff check during preflight and season compilation. A placeholder timestamp can otherwise make an explicitly untimed game appear scheduled or overdue. Keep these games available for inspection through the existing weekly index, team mapping checks and file inventory. Only the weekly source can supply their missing time. A timed board row cannot fill it in.

Separate changes to a known time from adding or removing a time. The comparison also verifies supplied counts of unknown times against game rows, both by week and across the season. It does not infer a postponement or cancellation.

## Searching later football starts

Use the private weekly index and existing identity checks to browse later games without expanding the coverage window or creating forecast records. Retain a listing when team mapping fails and show the reason in place of inferred names. The Matchups shortcut carries over the search text and clears the date because the later schedule has its own dates. A week shortcut resets the other filters to show the full count.

## Comparing football histories from a schedule

Open a read-only dialog in the later schedule so the search, keyboard focus and saved research survive the round trip. Require two distinct mapped teams and a matching kickoff. Keep the weekly update and any elapsed-start warning visible. Use the existing archive-confirmed histories and display each meeting from the first team's perspective once. Limiting each team's recent games independently could hide an older meeting or include it for only one team, so the meetings table uses the entire eligible season.

## Nearby weekly starts

Choose each team's closest strictly earlier and later kickoffs from the season index, including weekly games absent from the board. The build groups equal UTC timestamps before selecting neighbors so simultaneous games remain visible and rescheduled games follow kickoff order. A board game without a matching weekly identity gets no inferred neighbors. A scheduled kickoff cannot establish that a team played, had a bye or rested for a particular number of days. This context remains independent of grades, forecasts and sample selection.

## Seven-day audit search

Preserve weekly team codes when the board disagrees. Look up names using the weekly event ID and matching kickoff, including for hidden starts. A shared kickoff cannot identify an event. Board-only games use their own validated names and codes. Keep row positions stable while filtering so the clock can update every file age and elapsed label. The displayed count includes board-only rows. The weekly coverage denominator still excludes them.

## College opponents pending and frozen schedule comparisons

A postseason bracket can reserve both sides of a game before the participants are known. Accept duplicate display names only for two explicit, unscored college placeholders. Keep the event in coverage and leave the pairing unresolved. A matching board ID cannot fill in a missing weekly identity.

Compare weekly listing presence by frozen event ID separately from grading. Validate the weekly report clock against the week inventory when available and require a consistent clock within each week even in older reviews. A moved game may have different archive evidence at its original kickoff. Check its weekly report independently without treating the newer matchup as evidence for the frozen one.

## Trace football games by event ID

The seven-day audit opens a card only when one visible game matches its event ID, kickoff, ordered codes and names, source type and weekly timestamp. A shared kickoff or similar name is insufficient. Keep the return location in memory for the current league and use the existing note validation and save behavior when leaving the card.

The private prospective audit derives the winning side or tie only inside the existing verified branch. It adds no forecast inputs or score values. Keep filters separate from grading and use distinct accessible names for retrospective scores, prospective scores and each calibration table.

## Connect frozen games to weekly evidence

A weekly gap can explain a frozen exclusion only when one unverified event, one gap and one weekly listing agree on ID, ordered codes and kickoff. Check the week, update time, reason, archive status and result state before offering the action. Use the current review for the dialog even when a comparison starts from an earlier file.

When any imported gap has an ID, require all gap IDs to match their weekly evidence exactly once. Older files without gap IDs retain the previous comparison by row values and multiplicity. Never construct links from that fallback.

## Repeated changes to a frozen schedule

Use the existing weekly index to explain the exclusion. Keep the original event and its archive check intact. Show exact UTC alongside Eastern clock time so a repeated local hour or a sub-minute difference remains visible. Keep an unknown time distinct from an absent game.

When comparing reviews, show the weekly identity for each changed schedule. Repeated moves can leave the exclusion reason unchanged. Report them once per game and preserve grade withdrawals, new grades and reversals as the primary labels when applicable. Only the current review can open the interactive schedule comparison.

## Compare football sources independently

A later review can contain an earlier board while the weekly files advance. Show both source updates even if no listing changed. Keep each age anchored to that review’s build so replaying the comparison later reproduces the same finding. Retain device-clock warnings for the current schedule. An explicit absence of an NFL injury report differs from an older file without the field. Neither establishes that any player is available.

## Comparing moving schedule windows

A drop in the total number of board matches can result from time passing. Intersect the validated windows and compare each unchanged weekly matchup by event ID. Cross-check the two audits separately against their weekly indexes, report timestamps, board cards, schedule-only listings and totals. Require a consistent identity throughout each audit. Keep older weekly comparisons available when the coverage rows lack IDs. Never infer cancellations from missing coverage.

## Distinguish weekly confirmation from a new listing

Use the entire timed college board for weekly additions and removals, including later games. Keep these transitions separate from the seven-day overlap, which requires weekly membership in both reviews. Validate card IDs across the full slate and reconcile in-window cards with the audit. Use ordered team codes and exact kickoff for identity. Never infer agreement from display names. A schedule confirmation supplies no result or forecast grade. Keep the ordinary weekly comparison available for older audits without event IDs.

## Explain unverified changes from the current review

Use the current result gap for an exact event ID after validating the weekly listing and archive status. Simultaneous kickoffs can share team codes. Earlier comments and notebook mapping failures cannot explain the current result. Show a reason only when it agrees with the known archive status. Keep the score hidden and use a neutral fallback for missing or inconsistent explanations. Show the next check inline so researchers can keep their filters without assuming the game belongs to the frozen sample.

## Reconcile weekly verification by event ID

Compare verified ID sets to account for changes in weekly totals. Two snapshots can establish what changed between them, but cannot establish a game's entire verification history. Require an unchanged week, distinct ordered team codes and exact kickoff before describing a missing or unverified result as resolved. Keep revised listings visible and show exact UTC times when a kickoff moves. Preserve the separate grade comparison for the original sample.

## Use the earlier review to classify missing scores

An old weekly file can still lack a score when the review is built hours later. Use the review build time for the six-hour threshold and show the file generation time separately. Neither clock establishes game completion or result arrival. Restrict the timing breakdown to verified results with a matching earlier listing and no prior score. Retain separate comparisons for unverified finals, unresolved teams and changed schedules.

## Separate overdue games by weekly file time

A missing score six hours after kickoff can come from a file written before the scheduled start. Keep the build-time overdue flag fixed and use the weekly timestamp to show which files could contain later evidence. Distinguish an update exactly at kickoff from a later update. Keep unverified finals outside every overdue count.

## Compare file times for persistent score delays

Keep the existing Still overdue group and add narrower choices within the reason filter. Compare the weekly file times independently of the review clocks. A new timestamp alone gives no evidence of an event change or a completed game. Keep schedule changes, unresolved identities, withdrawals and newly overdue games outside the group. Retain the available timestamp when a legacy review lacks the other one.

## Separate file changes from archive verification

Archive evidence can change while the weekly file remains identical. Exclude verification-only gains and losses from weekly timestamp warnings. A newly reported or withdrawn score is observable even if the final lacks verification. Keep unverified score values hidden. A timestamp warning prompts review and has no effect on the frozen sample or grades.

## Anchor weekly comparisons to the current frozen roster

Use the current review’s validated audit to identify frozen games. An earlier file can supply weekly listings without a frozen roster. Ignore its forecast panel in Data health. If the current roster fails validation, keep the weekly comparison available and suppress frozen links. Performance separately requires matching cohorts for grade comparisons. Neither view changes stored grades or notes.

## Show the direction of a frozen winner reversal

Use the outcome already checked against each review’s weekly result for both the reversal test and the displayed winning side. This also covers older files that omit explicit outcome labels. Keep changed schedules, ties and missing results outside binary grades. Compute totals before filtering and discard controls with the previous comparison when another file is selected.

## Preserve submillisecond differences in paper estimates

Browser date parsing can collapse two different kickoffs into one millisecond. Convert calendar seconds and offsets to UTC, then compare the supplied fractions without rounding. Use the same rule for kickoff labels, the estimate editor, personal scoring, weekly checks and backup conflicts. Reject ambiguous backup times before inserting records. Personal timestamps remain self-reported and independent of the prospective model evaluation.

## Distinguish score reminders from recorded gaps

A saved file can age past a score check without receiving new evidence. Give readers a list of weekly games to recheck and the next check time. Keep the recorded gaps, research samples and frozen grades tied to the build. Reuse the existing local timer and page return events. Add elapsed hours in UTC before restoring the fractional seconds so offsets, daylight saving changes and browser millisecond truncation cannot move a boundary.

## Separate elapsed coverage from newly approaching games

The board comparison used the available files at build time. Moving its endpoints would give a misleading impression of current coverage. Keep its original filters and counts, warn at the recorded endpoint and offer a separate view of later weekly listings. Use elapsed UTC hours and the existing page timer and return events. Update the visibility of existing rows so the timer leaves the search, open history and keyboard focus intact. If a focused row leaves the selection, return focus to the timing control.

## Separate entry into coverage from changes to board matches

Advancing the build clock can move a game into the audited window while every weekly listing stays unchanged. Compare the earlier weekly index with the newer validated audit, even when the windows do not overlap. A missing earlier audit row for a later kickoff says nothing about earlier board visibility. Use the earlier endpoint and preserve the shared window for gains and losses. Apply the same checks for unresolved teams to both groups.

## Reconcile from the earlier weekly schedule

Starting with changed events misses unchanged games that passed kickoff without a weekly update. Starting with the current schedule drops missing IDs. Use the earlier validated coverage rows and classify each against the newer index. Show schedule differences before considering results. Reuse exact weekly file timing and the existing frozen gap checks. Earlier files without identifiable coverage rows cannot establish this list.

## Keep board-only result checks separate

College games can appear on the board before they enter the weekly schedule. Follow the earlier timed cards through the newer build even when neither weekly index lists the game. Reuse the weekly confirmation checks before displaying any result evidence. Show a later board card separately when the weekly listing is still absent. Never infer a score, cancellation or new forecast from the passage of time.

## Compare college boards independently of weekly listings

A new board can revise a game without updating either weekly index. Use the event ID across the full board so that entering the seven-day window alone never creates a change. Reserve weekly transitions and elapsed starts for their existing reviews. Show timestamp direction even when the board clock is unchanged, older or unavailable. Card presence describes coverage only.

## Share one event lookup across comparison tables

A game can appear in several tables for different reasons. Count matching tables once each before local filters, identify hidden matches and give keyboard users a direct path to the table or its first active filter. Preserve week totals, independent filters and open evidence in other tables when a local filter changes. Keep the search local to one file comparison.

## Keep the team history cutoff fixed

A minimum combined score selects on the outcome. A recent sample can hide older losses even when no score threshold applies. Compare each team with its own available history through the same date, showing the score threshold before the sample limit. Show the same comparison in recent matchup results and later football history dialogs. Keep unresolved football results outside every stage. The comparison is descriptive and assigns no reliability score.

## Explain sample exclusions one game at a time

Count a below-minimum result once, even if it would also fall outside a recent sample. Take older games from the qualifying list after the sample ends. Grouping by the first filter that removed a result lets researchers reconcile the counts without hiding losses or inferring a score for a gap. Keep repeated dates and opponents as separate observations.

## Preserve the archive exclusion while explaining the mismatch

Use the original archive identity already checked during evaluation. Compare it only with the current weekly listing for the same event ID. A changed kickoff can reflect a schedule revision or a source error. Do not choose a winner between sources, infer a score, or attach evidence from ambiguous or reconstructed entries. Keep the existing archive label for compatibility and ignore schedule details from uploaded comparisons. Frozen and notebook checks retain their own status.

## Compare unresolved archive schedules separately

An archive can revise a kickoff and still disagree with the weekly listing. Count that revision separately from a status change. Use the earlier file only for a local comparison after validating its weekly identity, gap membership and archive schedule fields. Never use an imported schedule to establish current evidence or to verify a score. Keep incomplete comparisons visible so lack of evidence cannot look like an unchanged schedule.

## December 15, 2026 · Archive weeks are diagnostic

Look up the event across the entire season first. A college event can appear in different weeks in the two schedules. Mark both weeks uncertain for missing IDs when that happens. A file with only reconstructed entries provides evidence of file availability but cannot establish a grade or prove another week is absent. Keep the original archive status and exclusion reason so comparisons against older reviews do not report status changes from a new label alone.

## December 15, 2026 · Show all archive occurrences for a week difference

Compare indexed weekly IDs with every archive file in the season. If one file disagrees with the weekly number, retain all occurrences for that ID, including any in the expected week. Choosing the expected week could hide a duplicate and suggest an unjustified grade. File numbers do not establish why schedules differ. Keep scores and forecast fields out of this diagnostic.

## December 15, 2026 · Duplicate schedule evidence

Retain every archive occurrence for an exact weekly ID appearing more than once. Include repeats within one file even when there is no week disagreement. Compare each occurrence with the weekly listing independently. A matching schedule cannot break a tie between records. Preserve the ambiguity exclusion and keep scores, forecast fields and entry ranking out of the comparison.

## December 15, 2026 · Link ambiguous results to one duplicate group

Use the active review's exact event ID to require one gap, one weekly listing and one group containing at least two archive entries. Check week, team order, kickoff and weekly result status at display time and again when opening. Missing or conflicting links stay unavailable. Earlier uploads cannot provide evidence for the dialog. Reuse the schedule table so each occurrence stays visible without choosing an entry or exposing a score.

## December 15, 2026 · Reuse Eastern date and time formatters

A synthetic large-list profile showed repeated locale formatting cost more than event lookup. Create the three Eastern formatters once per review and keep passing each original instant to them. This preserves daylight saving behavior and does not store formatted data per event.

Keep the last ordered row references for each mounted result panel in a WeakMap. If the same rows still match, leave the table, expanded details and live count alone. Equal counts alone cannot establish identical results. A new view creates a new panel. Filter changes still search every gap and the table has no sample cap.

## December 15, 2026 · Clear only the weekly result filters

Reset the timing, week, archive status, reason and search controls together. Use the same defaults when entering from a week shortcut, then apply the requested week and any archive restriction. The button stays in the tab order after clearing so keyboard users can continue to the results table. Keep the weekly comparison and other Data health panels intact.

Count active filters separately from matching games. The count can change even when a search matches every game. Preserve the existing table and its expanded details in that case.

## December 15, 2026 · Limit the initial football result table

Search and count the full list before rendering groups of 50. Treat a pasted Event label as an exact ID as in grade comparisons. Keep unprefixed searches partial so a reviewer can still find related listings. A native range selector lets reviewers jump straight to the last group. Browser Find can only see rendered rows, so keep Show all available for a continuous table. Showing all still incurs the full rendering cost.

Keep the selected range for identical ordered matches. Start at the first range when matches change, when clearing filters or when following a week shortcut. The range belongs to the open panel and has no effect on the comparison, notebook, exclusions or grading.

## December 15, 2026 · Find a frozen event through active filters

Use the same Event prefix for the frozen table, result gaps and grade changes. Keep partial searches available for team codes, ID fragments, reasons and schedule changes. For a pasted label, match only the original ID. A replacement team cannot establish identity.

Check the full frozen list before applying outcome, status, reason and archive filters. Announce whether a zero-match exact search found a hidden game or an ID outside this league’s sample. Leave filters in place until the reviewer clears them. Clearing keeps the search and keyboard focus. The table only reads existing grades and exclusions.

Offer the overdue subset when at least one frozen game carries the existing six-hour flag. Keep those games under Unverified too. A missing weekly listing has no such flag. Device time and filter changes cannot move a game into this subset.

## December 15, 2026 · Pending games in an aging review

Use the later of the build and device clocks. A listed file becomes stale strictly after 24 hours. Scheduled kickoff triggers a reminder at the instant it is reached. Keep a missing listing distinct from an old file. Show both reasons when a kickoff and a file check apply, counting the game once.

Restrict reminders to the original Pending rows. Keep the full pending count separate from filtered matches. The review can prompt another check while offline. Only a new build can move an event to Unverified or award a grade. Count each status from the audit rows before reporting, since the ungraded total can include ties, revised schedules and unverified games.

## December 15, 2026 · Distinguish weekly timing from score verification

Use the frozen scheduled kickoff and the weekly file timestamp recorded in the review. Compare the full timestamps in UTC because two updates in the same displayed minute can fall on opposite sides of kickoff. Keep an update exactly at kickoff separate from later evidence.

Limit timing categories to unverified games. Keep missing listings, unusable times and files dated after the build separate. A later device clock cannot make a future file valid. Keep the six-hour delay flag independent so a reviewer can combine it with timing and archive status. No timing label awards a grade.

## December 15, 2026 · Compare file times independently of frozen grade changes

A weekly file can cover several games. Count each matching unverified game once and compare its validated file times at full precision. Require the same event ID, week, known team order and kickoff in both reviews. Omit games missing either weekly listing.

The timestamp filter operates independently of the change table. A clock alone cannot establish whether a score changed. Preserve existing grade, schedule, reason and overdue checks even when the timestamps agree. Only the current review can supply a link to a uniquely matched result gap.

## December 16, 2026 · Compare unverified finals independently of reason text

Two reviews can give the same reason for withholding a grade while only one reports a final. Compare the validated weekly result markers for games that remain unverified on the same known matchup and week. A missing listing cannot establish that a final disappeared.

Count a weekly final transition once, ahead of any concurrent reason, archive or delay change. Show the supporting statuses and timestamp direction alongside it. A current review can use an older weekly file, so removal describes the difference between snapshots. It does not confirm a scoring correction. Preserve separate grade counts and keep unverified scores out of search and display.

## December 16, 2026 · Separate result freshness warnings from frozen audit changes

Use the same weekly content check as Data health after confirming the original matchup, event ID, week, team order and kickoff in both reviews. An added or missing final is observable even without a confirmed score. For two reported finals, require two verified scores before calling a difference. A change in archive verification alone is insufficient.

Count a warning per affected game when the current weekly timestamp equals or predates the earlier one. Keep the list independent of status changes so corrections that preserve the winner remain visible without inflating grade totals. Use the current review alone for any link to a result gap.

## December 16, 2026 · Search saved entries independently of the board

Use the saved league, season and event ID as the notebook identity. Prefer saved team names when available and retain an ID label for entries without a matchup. Search only those displayed names and IDs. A private note can mention an unrelated team or game.

Check exact ID membership before applying the result filter. Hide rows in place so the search preserves open entries, draft text and the full scoring sample. Keep the query and any still-available result selection when the board redraws in the same league and season. Keep search state out of storage and backups.

## December 16, 2026 · Keep personal evidence separate from frozen grades

A saved estimate may concern a game outside the original cohort. Match the active league, season, event ID, ordered team identities and precise kickoff. Require one weekly listing and one corresponding week file. Recheck the match when the reviewer opens the dialog. Neither a backup nor an event ID alone can supply evidence.

Use the review build time for the six-hour boundary. Before that boundary a missing score has no gap row. At or after the boundary, or for an unverified final, require one matching result gap with consistent times, teams, reason and archive status. Share the archive details and follow-up guidance with the frozen review while keeping personal estimates outside its counts. No unconfirmed score enters the dialog or Brier calculation.

## December 16, 2026 · Explain notebook schedule exclusions

Use the schedule that triggered the exclusion. When a result exists, take only its start and ordered teams. Otherwise use the football weekly check. Leave missing fields unavailable. Substituting a current board matchup could conceal the reason for the exclusion.

Compare the original start, estimate and revised start as precise UTC instants. Keep the original cutoff and probability attached to the saved matchup. Even an estimate made before both starts stays ungraded if the matchup changed. Recheck the exclusion when opening the dialog and keep scores and private notes out of it.

## December 16, 2026 · Weekly age in seven-day coverage

Classify each start once per update using the existing review clock. The summary, menu, labels and row visibility share the same cutoff. Count games even when several use the same weekly file. Keep board-only entries in their own group outside the weekly denominator.

Keep menu totals stable across search, date and status changes so reviewers can see what lies outside the filters. Update the visible count only when it changes. If the clock removes the focused game or its return link from view, focus the age control so keyboard users can recover the game.

## December 16, 2026 · File ages for later football games

Classify each indexed week once per clock update. Use that age for labels, filters and warnings. The alert counts only future games that moved within seven days. The menu covers all timed games in the original later list, including starts that have since passed. Search and filtering leave both counts intact.

When a game drops out of the selection, remember which control hid it so closing a history dialog returns focus there. If both criteria fail, prioritize kickoff timing. Opening the list from an alert or a week clears the age selection to show the entire requested set.

## December 16, 2026 · Pending forecast reminders by reason

Keep the build reason unchanged. A pending game can reach its scheduled kickoff on the device while its weekly file is stale or missing. Use the same reason codes for the row warnings and the status choices. Count each game once in the overall reminder and once in each applicable group.

Watch the selected group when the clock changes. The kickoff group can grow while the overall total stays fixed. Keep unrelated rows and dialogs mounted, and return keyboard focus to the status control if the focused table becomes empty. Only a new review can establish a result.

## December 16, 2026 · Match score reminders to the frozen sample

Use the current review’s validated roster and the same matchup rules as weekly comparisons. An ID identifies a candidate. Only matching ordered teams and an exact kickoff establish the original matchup. Keep a revised listing separate even if it differs by just one microsecond. With an invalid roster, suppress all classifications and retain the full weekly list.

The device clock controls which reminders appear. The filter narrows only that list. A game already overdue at build time stays in the result gaps. A later reminder cannot update the build, confirm a final or enter the scoring sample.

## December 16, 2026 · Frozen matchups in weekly result gaps

Use one matchup rule for reminders and build-time gaps. Validate the roster and the complete weekly index the first time the gap panel opens. Keep the resulting groups with that panel so searching across the season does not repeat validation or carry classifications across leagues.

Classify before pagination. The menu counts all gaps, while the result count includes every active filter. Keep gaps without reliable IDs available for review without assigning a group. An exact matchup identifies the original forecast. It cannot supply an archive score or change a grade.

## December 16, 2026 · Compare revised schedules from result gaps

Reuse the Performance comparison for revised weekly games. Include original team codes and the schedule differences in ordinary gap searches. Keep exact event lookup restricted to the event ID. Store the original row with its classification for the life of the open panel and recheck the roster, weekly index and gap evidence before opening the dialog.

Leave the table mounted while the dialog is open. Closing it returns focus to the same button without repeating the search or moving to the first range. The dialog shows schedules and file timing only. Revised games stay excluded from scoring.

## December 16, 2026 · Explain the current grade

Use the existing frozen roster and weekly index checks. Require a dated week inventory, a forecast generated by the cutoff, explicit archive confirmation and a stored winner that agrees with a verified non-tie. Validate once when opening Performance and again when opening the evidence. Filtering can reuse the validated rows.

The review records the archive check made at build time. It cannot establish when the archive received its score. Keep the dialog limited to the current matchup, outcome and timeline. An earlier review can identify a change but cannot supply evidence for a current grade. Missing evidence leaves the existing audit and scoring intact.

## December 16, 2026 · Separate score differences from grade changes

A changed score can leave a binary forecast’s outcome intact. Compare scores only for two graded results with the same winner, event ID, week, ordered teams and exact frozen kickoff. Use the winner derived from each validated weekly result so earlier files without explicit winner labels remain comparable.

Count these events separately from added grades, withdrawals and reversals. Keep the existing warning when the file timestamp stayed the same or moved backward. A difference between files cannot establish which score is correct. Show which side changed and both file times. Only the current review can supply grade evidence.

## December 16, 2026 · Explain withdrawn grades from current evidence

Keep one change per event. Only a previously graded game that no longer qualifies can enter a withdrawal group. Use the validated current listing to distinguish an absent game, a schedule revision, a verified tie and a missing weekly final before considering archive evidence. This keeps simultaneous gaps from counting twice.

For an unverified weekly final, require an explicit current conflict and a recorded archive score before reporting disagreement. Separate unusable archive entries from cases with insufficient detail. An earlier file supplies the prior winner but cannot establish why the current grade was withdrawn. Preserve all original status and reason fields.

## December 16, 2026 · Describe the earlier state of a newly graded game

Use the earlier review’s validated weekly listing and frozen status for each new grade. Free-text reasons remain visible and searchable but cannot determine the group. Classify an absent listing first, even for a pending game. Keep a revised schedule separate from a matching game whose result was missing. Only a verified tie qualifies for the earlier tie group.

Give each new grade one label in the earlier status column. Keep withdrawal reasons in the current column and reversals outside both groups. These comparisons describe what the files contained. They cannot date a score correction or establish which source changed first.

## December 16, 2026 · Match seven-day starts to frozen games

Validate the full seven-day window against the weekly index, file inventory and visible cards when preparing the frozen schedule filter. Reuse the same weekly index for roster validation. Keep this window check local to the schedule audit so an unusable coverage list does not disable other research tools. If validation fails, leave the schedule available without classifications.

Use ordered weekly codes even for withheld games. For board-only starts, compare the card’s codes instead of display names. Keep unresolved teams separate when the ID is in the frozen sample. Matching a forecast cannot confirm a weekly listing or award a grade. Keep group membership fixed while device time updates weekly file ages.

## December 16, 2026 · Keep later matchup counts tied to the review

Use the same roster and schedule validation for both sides of the seven-day cutoff. Classify later starts by event ID, ordered team codes and full kickoff precision when the panel first opens. Keep the groups with that panel so searches and clock updates reuse the validated list. A new render gets a new classification. An invalid roster or schedule leaves the ordinary listing filters available.

Keep membership independent of device time, file age, board coverage and grading. A later kickoff can move into the next seven days on the device while remaining outside the original coverage window.

## December 16, 2026 · Recheck both schedules before opening a later game

Keep a copy of the original and weekly matchup for each revised later start when validating the panel. Search the original codes and change reasons alongside the current listing. On activation, validate the roster and coverage window again. Require the rendered event ID, ordered teams on each side, exact kickoffs, week and weekly timestamp to agree with the saved evidence. A matching ID by itself cannot establish that the same schedules are still on screen.

Reuse the Performance schedule dialog and its keyboard return behavior. Keep team history separate so an unmapped display name cannot hide a comparison of resolved team codes. No revised listing can supply a grade for a different matchup.

## December 16, 2026 · Compare weekly starts across both schedule windows

Use the same validated weekly event and frozen record to explain revisions in both tables. A withheld game can have enough weekly evidence to compare schedules even when a conflicting board entry prevents opening a matchup. A board-only card can differ from the frozen forecast but cannot establish a weekly revision. Keep unresolved teams separate.

Keep copies of each revised pair with its schedule filters. Validate the window and both schedules again on activation. The clock may move the triggering row out of the selected file age while a dialog is open. In that case return keyboard focus to the age filter. Neither a comparison nor a change in file age can award a grade.

## December 16, 2026 · Count future kickoffs by source week

Keep the original coverage window fixed while the device clock advances. A week can span the cutoff, so give each group its own shortcut into the existing schedule filters. Use the full list before search and filtering. Count only files older than 24 hours and scheduled starts strictly after the review clock. Exclude undated games, elapsed kickoffs and board-only entries.

For the seven-day table, require a unique weekly ID, ordered teams, exact kickoff and matching file timestamp before assigning a week. Withheld starts can still have a valid weekly listing. Preserve the upcoming week on return from Matchups. When a focused shortcut expires, move focus to the inventory summary. Leave historical coverage, pending results and grading tied to the build.

## December 16, 2026 · Separate six-hour reminders from recorded delays

Use the same six-hour threshold in Data health and Performance. In Performance, start with the validated frozen roster and require a matching weekly listing with no score. Exclude missing listings, changed schedules and finals without verification. A check already due at build time belongs to the existing overdue filter.

Use the later of the build and device clocks. Count newly due games across the full cohort before applying search and evidence filters. Keep this check available even when no pending games remain. Preserve open weekly timing details and keyboard focus when the selected group grows. Only a new build can update the recorded evidence.

## December 16, 2026 · Recheck the matchup before opening a forecast

Offer a shortcut only when Performance confirms the same six-hour check as Data health. On activation, validate the roster again and compare the week, teams, kickoff, weekly file timestamp and due time with the original reminder. A revised listing can reuse an event ID.

Use the exact event search in Performance. Keep the return target and group local to this visit. If the clock moves back and the reminder disappears, focus the group selector or the next check. Keep all grading tied to the saved review.

## December 16, 2026 · Use the weekly kickoff for revised reminders

A reminder follows the listed weekly game. The forecast belongs to the original matchup. When these differ, offer the existing schedule comparison and keep the forecast ungraded. Require a validated inventory, an unchanged weekly timestamp, both original and weekly listings as displayed, and a six-hour check still due for a game with no weekly score.

The reminder list can rebuild while the dialog is open. Find the current button by event ID on close. If the clock moved back, use the same focus fallback as the exact forecast review.

## December 16, 2026 · Search the full due list before filtering by matchup

Use the result gap search rules for reminders. A bare query matches part of a team code or ID. The Event prefix restricts the search to a full ID. Match only the weekly fields and validated comparison evidence so that a date, week number or button label cannot create a match.

Keep each weekly reminder separate even when duplicate IDs prevent roster validation. Count search matches before applying the matchup group. Keep group totals independent of the search. Store the search only for the current view and its return from Performance.

## December 17, 2026 · Compare the weekly file with its own listing

Validate the weekly index and inventory independently of the frozen roster. This keeps timing available for games outside the cohort. Use the listed kickoff even if the forecast has a different start. Compare times to the microsecond and use the device clock only to determine when reminders become due and files age.

When inventory validation fails, keep the reminders searchable and omit the timing filter and age labels. A file update alone cannot confirm a score or change the original grade.

## December 17, 2026 · Separate elapsed time from weekly file changes

Classify newly overdue games by the current weekly timestamp relative to the unchanged kickoff. Keep timestamp direction visible independently. A file can advance and still predate kickoff. If the current timestamp is absent, keep the game in the unknown group. Count persistent delays separately.

Offer gap review only for a matching overdue event in the validated current roster. The earlier review supplies comparison context and cannot supply a grade.

## December 17, 2026 · Keep current file timing independent of timestamp direction

Comparing two updates requires both timestamps. Comparing the current update with kickoff requires only the current timestamp. Show that distinction even when the earlier review has no file times. Keep an absent current timestamp unknown.

Limit timing groups to unchanged, identified matchups without a score in both reviews that are overdue in the newer one. Keep the totals independent of event search and reason. Any file timing restores access to other reasons, including changed schedules and completed games.

## December 17, 2026 · Keep the next affected kickoff aligned with weekly shortcuts

Use the same future listings for each shortcut and the summary above it. Preserve each listing’s original seven-day window assignment so reviewers can find it as the device clock moves. Compare exact UTC instants before grouping simultaneous starts. Eastern display times can round different instants to the same minute.

Refresh both summaries even if the total stays fixed. One game can start as a different weekly file crosses 24 hours. File age alone cannot establish a schedule change or a final score.

## December 17, 2026 · Separate planned rechecks from observed file age

A weekly file can be recent now and too old at the next kickoff. Check its earliest future timed listing across both windows, including withheld opponents. Require a validated weekly index and inventory. Leave out untimed games and entries with scores.

Compute each file’s display interval once per review. Wait for all kickoffs through the 24-hour mark to pass before showing the first later kickoff. A file is still recent at exactly 24 hours. After that instant the existing age counts apply. The offline clock cannot establish whether a newer file exists.

## December 17, 2026 · Check file age at each frozen kickoff

A weekly file can cover games on both sides of its 24-hour mark. In Performance, compare that mark with each pending forecast’s own kickoff. Data health continues to use the next timed kickoff per week.

Use the validated frozen roster and weekly inventory. Require the same ID, ordered teams and kickoff with no weekly score. Exclude kickoffs exactly at the 24-hour mark. The advance list lasts through that mark and then yields to the existing older-file warning. Keep current counts, build dispositions and scoring independent of the advance list.

## December 17, 2026 · Compare file ages at one fixed kickoff

For a pending game in two validated reviews, compare each weekly update plus 24 hours with the same kickoff. Equality stays within the limit. An update can advance and still fall short. Keep timestamp direction independent of the age comparison and keep both out of grade change counts.

Require weekly inventories, identical event ID, week, ordered teams and kickoff, and a start after the newer build. Keep this historical view fixed as device time advances. The current Performance warnings continue to use the device clock.

## December 17, 2026 · Keep the comparison in place during a forecast check

Use the current audit’s exact event search to show clock warnings. Revalidate the original matchup, weekly listing and file time before opening it. The imported review cannot supply current forecast evidence.

Keep the comparison open while temporarily clearing conflicting audit filters. Restore the earlier audit search, selections, open state and visible timestamp details on return or replacement upload. Focus the originating button on return, or the search field if the reviewer filtered out that game.

## December 17, 2026 · Compare missing scores at the scheduled kickoff

Use the two weekly generation times for an unchanged, unverified matchup with no weekly score in either review. Count an advance only when the earlier file was generated at or before kickoff and the current file strictly after it. Group a return to kickoff or earlier separately so a regression stays visible. The comparison describes the two selected snapshots and cannot establish when the game ended or whether an intervening file had a score.

Keep the timing count separate from audit changes, final transitions and grades. Apply the timestamp direction and timing filters together without changing the underlying counts or closing expanded evidence.

## December 17, 2026 · Keep archive evidence separate from weekly timing

For unchanged frozen matchups still unverified in both reviews, display the validated archive label from each audit. Keep an absent legacy label distinct from an explicit missing score. Weekly generation times cannot establish when archive evidence changed.

Filter on the current archive status to support follow-up. Leave the earlier status visible for comparison and keep any gap action tied to the current review. Grade eligibility still requires matching result evidence.

## December 17, 2026 · Keep both schedule windows in the weekly recheck

A single weekly file can cover starts on either side of the seven-day cutoff. Open a read-only dialog to show both groups without replacing the reviewer’s filters. Use only validated weekly listings with timed starts strictly after the file’s 24-hour mark. Preserve unknown opponents and exclude untimed rows from this time-based list.

Recheck the inventory, deadline and next kickoff on activation. Keep the original windows fixed to the build. Update age and kickoff labels without removing rows or implying a result. If the shortcut expires, return focus to the inventory summary where older-file counts are available.

## December 17, 2026 · Separate later kickoffs from next-game reminders

Use the last scheduled start at or before a file’s 24-hour mark to decide when the next kickoff needs a refresh. Until then, count starts strictly after the deadline in a separate advance notice. Both views use the same validated games. Each week appears in at most one visible group, and neither group adds to the count of files already over 24 hours old.

Keep the week as the keyboard return target across clock changes. Return to the inventory summary when neither shortcut is available. Opening either list rechecks the source inventory, deadline, first affected start and game count.

## December 17, 2026 · Keep schedule freshness independent of notebook grading

Match a saved football entry by event ID, ordered team names and precise kickoff. Require a validated weekly inventory, matching file timestamp, resolved team codes and a pending weekly listing without a result. Missing identity evidence cannot establish freshness. Notes without a probability qualify for the same reminders as estimates.

Use a strict 24-hour boundary. Classify a file as old only after that instant, and remove the reminder at scheduled kickoff. The device clock can change this display without writing to the notebook or deciding results. Keep search and result filters independent and return focus to the schedule filter when the focused entry leaves its group.

## December 17, 2026 · Keep notebook score checks separate from results

Use the same validated pending matchup for pregame and post-kickoff reminders. A weekly file can still be recent at kickoff, so include those matches in score checks even when no pregame reminder applies.

Use six elapsed hours from scheduled kickoff, consistent with Data health and Performance. Count checks across the selected league and season independently of search. Keep the original result text, exclusions and grade. A review built before kickoff needs newer evidence to confirm a score.

## December 17, 2026 · Preserve the original score-check deadline

Use scheduled kickoff plus six elapsed hours even if a new review was built partway through that interval. For an elapsed start, require a missing weekly score, consistent file timing and no existing result gap. Keep already overdue games and unverified finals in the build evidence. Advancing the clock cannot add a grade.

Keep the evidence dialog tied to the build. A timer can hide its originating row, so return focus to the schedule filter in that case. Handle the Close action inside the dialog to prevent the page navigation handler from saving an unfinished draft.

## December 17, 2026 · Distinguish missing results at build time from later reminders

Use the review timestamp to identify weekly scores already missing six hours after scheduled kickoff. Require the same unique matchup, weekly record and gap used by the evidence dialog, with a reason consistent with the weekly timestamp. Keep this group fixed when the device clock changes. It also covers notes without estimates, which remain ineligible for grading. Only a newer review can establish a result.

## December 17, 2026 · Group unverified weekly finals by evidence

Include a saved pregame estimate in the combined result filter only when the weekly evidence dialog can link it to one unverified final. Use the same archive status and reason mapping as weekly comparisons. Matching text alone cannot establish a link. Keep individual result labels and exclusions intact. A weekly final cannot also be a missing-score reminder.

## December 17, 2026 · Separate team identification from archive verification

Report the affected side from the weekly record itself. A missing mapped pair alone could reflect ambiguous codes or missing ratings. Keep pending opponents separate and validate each supplied key even if the other is missing. Preserve the archive reason and the full league gap count.

Require the same resolved team identity for notebook outcomes as for football history. This closes a path where another week could supply a name for an unresolved team code. The original prospective evaluation and archive checks remain independent.

## December 17, 2026 · Count games with missing team keys once

The weekly inventory uses the same missing-key test as the result table. Count affected games within each week’s unverified finals and overdue starts. A game with two missing identifiers contributes once. Keep the ordinary Review total intact and offer a separate shortcut only for an affected week. Returning to the inventory preserves the result range. Reopening the shortcut starts at the first range.

## Compare college identifier availability separately from results

A game can leave the gap list for several reasons. Record key availability for every college weekly listing so a disappearing gap cannot imply a restored key. Compare only unchanged, timed matchups when both reviews have explicit evidence. Keep the weekly timestamp warning even for a change in keys alone. A supplied key cannot establish identity, verify a score or change a frozen grade by itself.

## Keep persistent missing keys separate from weekly changes

An unchanged weekly file can turn up in two successive reviews. Show missing identifiers common to both on a separate follow-up table and allow filtering by the direction of the weekly timestamp. Require the same side and an unchanged timed matchup. A partial restoration can appear in both tables because the remaining gap and the restored key concern different teams. No imported evidence changes a grade.

## Separate missing identifiers from missing result evidence

A missing college team key explains why the notebook cannot resolve a matchup. It does not explain why a weekly final lacks confirmation. Use the current weekly status and the validated current gap for that explanation. Keep early score checks separate from overdue scores and never borrow an archive reason from an imported file. Changing a result filter leaves the comparison totals and grades intact.

## Filter missing archive entries within each comparison table

A weekly final without an archive record can require a file refresh, an event lookup or a check of week numbering. Reuse the current review’s archive week labels after validating each gap. Count IDs separately in weekly changes and persistent college team keys. An unchanged game can appear only in the latter. A missing weekly score takes priority over archive follow-up. The earlier file cannot supply a missing week label or establish a result.

## Track changes in week coverage separately from event recovery

The same unverified final can stay missing in both archives while a whole week arrives or disappears. Count distinct affected weeks alongside games and keep these changes outside verification, archive event status and weekly listing totals. Only explicit, consistent file states support a comparison. An uncertain mapping cannot establish that a file arrived or disappeared.

## Keep unusable archive results isolated

Classify the archive schedule and score before reading score fields. A missing results collection leaves the score unavailable. An invalid record remains excluded as a score conflict, with separate guidance to obtain a usable score. Preserve identity checks, duplicate exclusions and reconstruction exclusions before scoring. A new archive ID is evidence of coverage only. Pair its earlier week status with the current verification reason without promoting the game to a grade.

## Preserve the exclusion when an archive entry disappears

Show the earlier reason only when the gap matches the earlier weekly final by ID and the reason agrees with the checked archive label. Keep disclosures and follow-up actions tied to the current review. A missing game can reflect an absent file, a gap within an available file or uncertain week numbering. Do not infer which occurred from the disappearance alone.

## Measure later schedule freshness at each saved build

Compare weekly timestamps independently of board coverage and frozen membership. Games outside the prospective sample also need reliable schedules. A file can move forward and still be stale, or cross the age limit while its timestamp stays fixed. Keep both filters available and report excluded listings so missing evidence cannot imply freshness. Count affected weeks separately because one file can cover many games.

## Track pending college opponents separately from key changes

A named team can lack a weekly identifier. Use the existing listing filter for explicit TBD changes, show each available key status beside its own listing and preserve the independent result and timestamp warnings. A changed kickoff or a different known opponent prevents attributing the revision to a pending slot alone.

## Keep overdue archive evidence separate from weekly results

Use each review’s validated gap labels to explain unchanged weekly matchups with overdue scores. A game crossing six hours has no earlier overdue gap. Leave that earlier cell free of archive claims. Keep missing metadata distinct from a checked archive with no score. Allow archive status and file timing to narrow the same set independently. Exact ID navigation should focus the filter that removes the matching row.

## Preserve evidence when a late final remains unverified

A weekly final ends the wait for a score even if the archive cannot confirm it. Keep these games in the earlier delay comparison under Unverified score and group them by the current exclusion reason. Keep file timing and archive filters scoped to games still missing weekly scores. Show the earlier archive check independently and use only current validated evidence for follow-up actions.

## Keep withdrawn scores separate from persistent delays

A missing score can reflect a return to an older weekly file. Compare both timestamps and retain the earlier exclusion when an unchanged matchup becomes overdue again. Count the current missing score in the timing and archive filters. Keep previously verified withdrawals distinct from unverified finals, and never use the imported review for current evidence links.

## Compare weekly freshness independently of board changes

The same board match can persist after its weekly file ages past 24 hours. Use the two saved build times to compare the same scheduled game even when neither listing changed. Keep current coverage optional for overlapping games so a missing board audit cannot hide valid weekly timing evidence. Reuse the entry table for games crossing into the window. This keeps each kickoff in one freshness group and preserves listing changes, exclusions and grades.

## Separate agreement across reviews from agreement with the original forecast

Two weekly files can agree on a rescheduled game. Validate the current roster once for both changed listings and freshness comparisons, even if no weekly listings changed. Keep the imported file out of membership decisions. Show the original schedule beside a revision and exclude it from the exact count. A stale file is a prompt to recheck the schedule and has no effect on grading.

## Require agreement with the earlier start before linking a grade

A current listing can return to the original forecast schedule after an intervening revision. Showing the grade beside the intervening start could attribute a result to the wrong game. Check both schedules against the frozen forecast. Keep the current weekly result check separate. Only the current review can supply grade or gap evidence.

Keep grade references local to each schedule comparison so a previous Performance view cannot supply a grade. Recheck the roster, week, original team order, kickoff, weekly timestamp and outcome before opening the dialog.

## Retain both checks when a delayed score becomes verified

An earlier archive score can explain which source was missing. Preserve that earlier label for follow-up and use the current validated roster and grade evidence for the outcome. Compare the weekly schedules first. If they agree but the forecast had a different kickoff or team order, show the original schedule without assigning the weekly result to that forecast. Keep timestamp warnings independent of score verification.

## Keep late result verification separate from file timing

A weekly file can stay unchanged while its archive gains a score. Show the remaining weekly check even when the listing and score comparison has zero changes. A later review can also contain a final under the same or an older file time. Flag this for inspection while retaining the existing identity, score agreement, exclusion and frozen grade checks. Never infer a clock change or archive transition from missing metadata.

## Separate missing archive entries from overdue weekly results

Start the weekly breakdown from the existing season-wide ID check. An absent week file calls for a different follow-up than an available file missing one ID. Neither week numbering nor a similar matchup can establish a result. Keep the general No entry filter inclusive of overdue games. Combine it with the missing-entry reason and week for the finals shortcut. Use the same follow-up guidance as the individual gap review and withhold specific file advice when evidence conflicts.

## Explain the interval before a frozen score becomes overdue

A frozen forecast can be unverified after kickoff while Data health correctly reports no overdue score. Reuse the validated weekly listing and archive check to explain the interval in Performance without creating a result gap. Revalidate when the evidence button opens. If the device clock causes the active filter to rebuild the table, return focus to the same event or to the status filter when that event is no longer visible.

## Keep unchanged unverified games searchable

A weekly file can remain unchanged while a game crosses six hours after scheduled kickoff. Show both build statuses separately from the weekly file timestamps. Search all games still unverified in both reviews, including unchanged games. Distinguish an exact ID hidden by filters from an ID outside that comparison. Only the current review supplies an evidence dialog. An earlier file cannot award a grade.

## Keep the early score list independent of the frozen sample

A weekly game can need a score check even if it has no frozen forecast or saved estimate. Use the weekly kickoff for its reminder and label frozen membership only when the roster validates. Keep the early list separate from due reminders so an upcoming check cannot inflate the due count. Neither the passage of time nor an archive entry can confirm a weekly final.

## Distinguish reused forecasts from later observations

The forecast log records changes. A single entry can qualify at both cutoffs. Calling these two snapshots implied an update we could not establish. Keep every existing comparison, including zero movement and adverse results. Show how many comparisons have a later entry and account for each exclusion from the verified finals. Point validation stays independent of result verification and binary scoring.

## Share weekly result validation with preflight

A fresh weekly file can still lack a score after six hours. Use one validation pass to produce both printable counts and the private events used for reconciliation. Reject ambiguous completion flags instead of interpreting a nonempty string as true. Treat overdue games as a reason to review the source while keeping them visible and ungraded in a valid season build. The six-hour threshold and archive verification rules are unchanged.

## Distinguish hidden result gaps from games without gaps

A reviewer following an event across snapshots needs to know why a search returned zero rows. Check full IDs across the whole gap list before applying dropdown filters. Clear a blocking filter only on request and only for a unique exact match. Keep a partial search unchanged. For games outside the list, explain the original weekly evidence using the build clock. Device reminders can advance separately.

## Keep board discrepancies separate from frozen schedule changes

A weekly listing can still match the frozen forecast when the current board disagrees. Show both current listings inline on the withheld row so readers can check the discrepancy without opening a game card. Keep the weekly date and count the start once, even if the board places it beyond seven days. File order helps identify what to recheck but cannot resolve the conflict or change a grade.

## Check weekly coverage before building a review

Use the same manifest validation, weekly reader, inventory rules and seven-day window for local preflight and the season build. Validate college event ownership across the manifest even when checking one file. Reject invalid input before printing totals so a partial season cannot look complete. Report file age and timing relative to kickoff separately because a recent file can still predate an overdue game. Preflight reads no forecasts or archive results and cannot award grades.

## Review archive evidence on either side of six hours

The device clock moves games between two independently filtered lists. Both use the same validated weekly identity, inventory and archive labels. A recorded archive score prompts a check for a weekly final. Unavailable evidence stays distinct from a confirmed absence of scores. Keep the selected status at zero when its last game moves and other games remain, so a clock update cannot silently widen a search. Only a rebuilt review can change a grade or an overdue count.

## Follow exact IDs from Matchups

Use the same Event syntax across football cards and weekly lists. A partial match can identify several games, so only exact IDs offer a shortcut. Validate the weekly index, week counts and gap evidence before explaining an absent card. For hidden seven-day starts, also check the board window. Recheck the destination on activation because the device clock can move a game into score reminders. Keep the build-time status, coverage and scoring unchanged.

## Reject ambiguous fields before scoring

Standard JSON and CSV readers can silently retain the last value for a repeated name. A second score can mask a conflict and a second league column can hide an exclusion. Reject duplicate names within each decoded JSON object, including equivalent escape sequences. Separate objects can reuse names.

Require the columns used by each football log, unique nonblank headers and one cell per column. A missing delimiter can shift values between forecasts. An explicit empty cell stays in place for the existing missing-value checks. Report the type of structural error without including any source record. Keep earlier reviews intact.

## Trace excluded games from the football board

The weekly seven-day count cannot explain every rejected board game. A board ID can be missing from the weekly schedule or have a weekly kickoff outside the window. Keep an independent list for the full timed board and derive its exclusion count from the list. The two views may share IDs, so their totals must never be added. Reuse the validated weekly index to compare schedules. Keep result review available separately for the same ID.

## Count reported finals once for retrospective probability coverage

An archive can omit an event, repeat it or include future games. Its exclusion counts cannot explain the difference between weekly finals and scored games. Use the weekly result gaps for unverified finals and count the first failed probability check for each verified game. Keep the original archive and log counts for source diagnostics. The review withholds the breakdown if the totals disagree or a final gap repeats an ID.

## Route unverified frozen games by missing evidence

A single exclusion reason cannot tell a reviewer which source to check. A missing weekly final can coexist with a missing archive score. The legacy Score conflict reason also includes invalid archive values. Use the validated frozen roster, current weekly listing, archive label and matching gap or early evidence to distinguish these cases. Withhold the whole breakdown if any unverified event cannot be classified consistently. Keep the original exclusion reasons and scoring unchanged.

## Separate weekly file age from score evidence

A weekly update can be recent and still precede an overdue kickoff. Show its current age independently of the fixed kickoff comparison. Count games so reviewers can reconcile the totals with the full gap list. Preserve an active age filter even when its last match expires. A clock change cannot supply new evidence or change a grade.

## Keep source timestamps exact before reconciliation

The standard parser can normalize an offset with 60 minutes or discard fractional digits after microseconds. Either can make a different kickoff appear to match a weekly final. Require exact conversion before schedule matching, freshness checks and grading. Accept equivalent offsets and zero padding that preserve the instant. Reject ambiguous forecast minutes consistently across the live log, freezes and exclusions.

Keep the existing archive conflict path for a malformed kickoff so an unrelated game can still be verified. Never round a timestamp, replace a frozen game or substitute a forecast to obtain a match.

## Reject ambiguous evidence of forecast origin

A misspelled league can leave a flagged build eligible. A blank source can silently remove a later forecast from consideration. An explicit null or numeric zero in an archive can be mistaken for the boolean false. Treat these as structural errors and stop before grading the affected league. Report the field category without repeating input values. Check for duplicate CSV headers after trimming and ignoring case, while still requiring the exact column names and values.

The reviewed current and pinned college archives explicitly distinguish reconstructed entries from originals. The NFL archives omit that marker. Preserve this distinction and validate it during the existing event count pass so a malformed later week cannot leave partial verification behind.

## Warn before weekly files age out and score checks become due

A current file can cover an early kickoff yet be too old for a later game in the same week. Count individual games against their scheduled kickoffs and keep already stale starts separate. Compute these counts once in weekly validation so the single-week and season commands agree.

A pregame file can still be recent after kickoff. Partition games without a final in the first six hours by the weekly update relative to kickoff. Count checks due within an hour separately for follow-up. These advisories disclose no game identifiers or scores and do not change exit status or scoring.

## Use one clock for the early score list and its filters · December 19, 2026

A game can enter the last hour before a score check without any change in list membership. Refresh the cutoff on every clock update and reuse that cutoff during searches. Keep the selected window even when its count drops to zero while other games remain. This keeps keyboard focus and prevents unrelated games from appearing when a check moves to reminders. Only a newer review can change the underlying result evidence.

## Check football archive numbers before rounding · December 19, 2026

Binary floating point can round a fractional score to the same integer as a weekly final, or an out-of-range probability to zero or one. Read archive decimals exactly in both the event scan and the scoring pass. Validate each score and probability in that representation. Convert eligible probabilities for the existing metrics only after validation. Other feeds retain their existing number handling.

A malformed score affects that game. An unusable probability leaves verified results and point checks intact. A malformed college event ID stops refresh because it could hide a duplicate across weeks.

## Keep schedule-only games discoverable from Matchups · December 19, 2026

A board update can drop a previously matched event even when its weekly kickoff and teams remain unchanged. Filter the existing cards by source without carrying an older forecast forward. Reuse the seven-day coverage checks for the reverse link from a schedule-only card. Require a unique event, matching timing, ordered teams, codes and weekly timestamp. If the match fails, offer the full coverage view.

Keep the date and search when clearing a source restriction. For an exact event hidden by both filters, clear both together. Reset source selection when switching sections or leagues so the previous view cannot hide a requested game.

## Use weekly kickoff to group later games · December 19, 2026

A disagreement over kickoff can put a board entry inside seven days while its weekly counterpart falls outside. Select later games by weekly time and look up each ID across all future timed board entries, including exclusions. Show both exact times for withheld games. Keep absence distinct from cancellation and leave the existing seven-day card rules and frozen audit unchanged.

## Compare board coverage for unchanged later matchups · December 20, 2026

A stable match count can hide one game leaving the board while another returns. Report each direction separately within the existing weekly age comparison. Require the same event ID, week, exact kickoff and ordered, resolved teams before comparing. A revised schedule might explain a board difference and belongs in the weekly changes table. Show the earlier board status for games crossing the seven-day boundary without counting the passage of time as a gain. Missing exclusion details in an older review make the board comparison unavailable, leaving weekly ages intact.

## Require two distinct opponents for football verification · December 20, 2026

A matching event ID, kickoff and score cannot establish which side won when both feeds repeat the same missing or ambiguous codes. Use the same identity check for archive availability, final verification and matchup cards. Trim and ignore case only to detect placeholders and collisions. Keep source comparisons exact and preserve the original exclusions for reconstruction, duplicates and schedule differences.

Keep unresolved weekly listings in the schedule audit and unresolved weekly finals in the gap count. A missing rating or college team key remains a separate mapping issue. Neither the original forecasts nor the criteria for selecting forecast timestamps changed.

## Separate overdue checks from disputed results · December 20, 2026

A researcher can recheck one weekly file for several games. Group overdue starts by week and separate games with an archive score from those still needing both sources. Preserve the distinction between an invalid archive value and a conflict between two recorded scores. Use the saved review clock for the groups so a reminder appearing later on the device cannot change the counts. Reuse the result table to retain event lookup, schedule comparisons and exclusions.

## Share team code checks across football preflight and review · December 20, 2026

Preflight previously accepted an omitted college abbreviation that the season builder then tried to read as a required field. Pass the original ordered codes from weekly validation to the builder, representing an absent abbreviation as null. Require review but retain the event. Continue rejecting malformed types and inconsistent placeholders. Keep the college key count independent because a team can have a key without a usable abbreviation.

## Prioritize weekly follow-up in local preflight · December 20, 2026

Season totals alone cannot identify which file needs attention. Offer an optional JSON summary using the same validated weekly counts and clock. Group by file so one update can address both upcoming starts and missing scores. Keep only counts, week numbers and relative minutes in the queue. Finish validating the season before printing anything. Leave default callers, advisory exit rules and grading unchanged.

## Protect football point comparisons from numeric conversion errors · December 20, 2026

Python accepts some separators and non-ASCII digits in numeric strings. It can also turn a nonzero decimal into zero or overflow when squaring a finite error. Check the selected CSV cells before scoring and rescale the root mean square calculation when needed. Do not impose a sport-specific cap or replace a failed row with an earlier forecast. Require counted exclusions and retained games to reconcile at both cutoffs.

## Require agreement on college completion · December 20, 2026

A synthetic in-progress game with two scores and a true completion flag entered the weekly final count. A matching archive cannot resolve conflicting evidence about whether play ended. Reject inconsistent weekly input before any partial report or replacement snapshot is written. The diagnostic omits source values.

Keep status optional for file compatibility. Recognize only the exact final token observed in the checked college files when status is present. Review any new terminal token against the source before accepting it. The NFL adapter and archive eligibility rules stay unchanged.

## Follow previously overdue football games across weekly updates · December 20, 2026

A smaller overdue count can hide a removed listing, a revised kickoff or a different group of late scores. Use the previous check time to fix membership and the previous week to group results. Look across every listed current week for the original ID and require the same ordered team codes and exact kickoff. Flag scores from unchanged or older timestamps for review. Keep the comparison optional, local and aggregate only. It cannot affect forecast selection, archive checks or grading.

## Compare seven-day schedules at both review times · December 20, 2026

An unchanged weekly file can pass 24 hours between checks. A newer one can also age past the limit. For each freshness change, count the direction of the file timestamp separately. Restrict the comparison to exact matchups in both windows and account for the remaining starts on each side. A replacement game must never hide a lost listing. Reuse the validated season inputs and the overdue comparison's identity checks. Keep this local diagnostic independent of board matching, forecasts and scoring.

## Detect changes to weekly football finals before grading · December 20, 2026

Two files can have the same number of weekly finals while disagreeing on a winner. A newly posted score can also hide a withdrawal, including one before the six-hour overdue check. Compare all weekly candidates using exact matchup identity and preserve both sides of an identity change. Include affected weeks for local investigation. Keep records and score values out of the diagnostic. Archive verification and the frozen cohort remain independent.

## Check football forecast keys before selection · December 20, 2026

A trailing space in a synthetic live ID separated a newer entry from its history. The evaluator then selected an older forecast. Integer conversion also accepted season fields containing separators and non-ASCII digits. Reject malformed keys and seasons before selecting either cutoff. Trimming an ID could combine unrelated records.

Check archive identity across all weeks before recording verified outcomes. Compare each file's digest when reopening it so the second pass cannot grade different data from the first. Keep distinct college board keys that share a weekly event ID in the existing ambiguity counts.

## Show the next weekly score check from kickoff · December 20, 2026

A week's next six-hour score check can be earlier than its file age deadline even when no score check falls in the next hour. Include every started game still awaiting a weekly final during those six hours. Count simultaneous checks using exact timestamps so rounding cannot merge distinct kickoffs. Retain the one-hour count for urgency. Early reminders alone do not change the exit status, establish completion or affect grading.

## Follow unscored games through the six-hour mark · December 20, 2026

A synthetic listing disappeared after kickoff while another ID took its place. The current total stayed constant and the previous comparison passed. Track each early unscored game against all current weeks. Use the earlier clock for membership and the current clock for overdue status. Keep missing and revised listings visible without assuming that a game ended or that a new score is verified.

## Check overlapping football team names · December 20, 2026

A synthetic board label for Visitors State confirmed a matchup for Visitors. Both names were in the ratings. Keep mascot suffixes when the label supports the mapped team and no longer known name fits. Withhold a conflicting card without assigning it to another team. Missing or malformed labels should affect only their own games. Keep the existing reason and leave score verification, grade membership and weekly team history unchanged.

## Show board coverage after saving a review · December 20, 2026

A recent board can omit a whole week of timed starts. Give the local refresh command an optional coverage summary using the same validated matchups, timestamps and weekly result states as the saved page. Count schedule-only cards separately from hidden games so a missing board entry does not imply the game disappeared from Matchups. Print only aggregate coverage after the write succeeds. Keep default command output and HTML unchanged.

## Validate football board IDs before reconciling starts · December 20, 2026

A placeholder college ID could create a board-only card despite being invalid in the weekly manifest and archive. Use the same digit and type checks before a board row can contribute a card or suppress a weekly listing. Reject malformed timestamps instead of counting them as unknown. When elapsed and undated copies coexist, show the elapsed kickoff reason regardless of input order. A single upcoming copy still decides the matchup.

## Separate weekly score delays from archive verification · December 20, 2026

The refresh summary could show zero missing weekly scores even when hundreds of finals lacked corroboration. Keep both measures. Show the next six-hour deadline for started games without weekly scores. For weekly finals, use the existing audit to group missing or conflicting evidence by week. Cross-check event IDs, weeks and final flags before saving. Keep the original prospective counts separate because a verified season result can still be a tie or a changed matchup in the frozen panel. No new source, grade, metric or report field is needed.

## Keep weekly freshness checks through kickoff · December 20, 2026

Preflight accepted a weekly file that moved backward from two to three hours old when a game reached kickoff or entered the seven-day window. Both files were still recent. Compare timestamps for exact matchups whenever either window includes the game. Flag both week numbers on a regression so a week reassignment does not hide the earlier file. Keep ordinary window movement advisory and preserve separate warnings for changed identities. This comparison cannot award or withdraw a grade.

## Keep football evaluation evidence together · December 20, 2026

A synthetic repeat evaluation reported zero verified finals after a score conflict while the caller's reused set still held the old verification. A failed replay could also leave the first week visible to a caller. Build the evidence in local containers and replace the caller's outputs only after the full report succeeds. Use the same verified IDs that determine the report's coverage count. The normal season builder already uses fresh containers and stops on errors.

## Cross-check NFL kickoff dates and times · December 20, 2026

The NFL source builds its UTC start from an Eastern date and clock. A conflicting timestamp could previously put a game in the wrong coverage window or make a weekly score appear eligible early. Check the supplied Eastern fields before using the timestamp for schedules, score checks or archive matching. Convert from the explicit instant to avoid guessing which offset applies during the repeated autumn hour. Preserve pending markers and fail with a fixed diagnostic if the time zone is unavailable. See the [source adapter](https://github.com/rhyman7/nfl/blob/3376c9d4076e58dc5911fede98569284950ab847/scripts/build_from_nflverse.py).

## Identify missing score sources by week · December 20, 2026

A source repository can advance while the weekly schedule stays unchanged. The league total for archive-only scores did not identify which starts had corroboration available or whether their weekly files predated kickoff. Show both facts together for overdue and earlier starts in the optional local summary. Cross-check the timing and archive labels against the result gaps before printing. Keep the existing grading rules and offline review unchanged.

## Show the 24-hour limit for each football schedule source · December 20, 2026

The board and weekly files can age out at different times. A recent board at build time can still be too old for some kickoffs. Show each source that would exceed 24 hours by a seven-day start, ordered by its own limit. Include weekly starts even when hidden. Count only visible board cards for board freshness. Keep these counts separate because a matched game can need both updates. No change to card eligibility, forecast scoring or refresh frequency.

## Bind prospective verification to the checked score pair · December 20, 2026

An event ID survived an in-place change to a synthetic weekly score after evaluation. The prospective review could then report a different winner using the earlier verification. Keep an immutable copy of the two weekly integers only after both sources agree. Check it before classifying a win or tie. Conflicting internal evidence stops the review so the caller can rerun evaluation. A real disagreement between files still produces the existing unverified disposition. The normal season path always supplies the evaluator's checks and archive entries.

## Follow the full earlier football schedule · December 21, 2026

A synthetic season lost its final week and still passed comparison. The remaining files matched their manifest and left no internal week gap. Follow earlier IDs beyond seven days and those without a kickoff, including when another ID replaces them. Report losses by the original week. Check timestamp direction when ordered teams agree, even for a newly assigned kickoff. Reconcile all earlier categories against the earlier manifest before printing. Keep the seven-day window, result checks and grades independent.

## Check score availability and the complete frozen sample before reporting · December 21, 2026

The season adapter already checks weekly timestamps. A direct retrospective replay with an earlier review clock could nevertheless count an outcome from a later file. Apply the same final check in both places, before considering archive coverage. Reject the replay on inconsistent timing so it cannot silently remove games from the denominator.

A local build with only the NFL frozen file could render a 30-game review. Keep both existing per-league digest and size checks and require the pair together before rendering. A normal refresh requires both panels for the applicable season. Preserve the earlier pinned replay with neither panel. No changes to forecast selection, outcomes or exclusion rules.

## Allow explicit NFL playoff rounds awaiting listings · December 21, 2026

The [NFL schedule builder](https://github.com/rhyman7/nfl/blob/425a6a18e27440037a6abe4d92cf834542d41a47/scripts/build_from_nflverse.py) starts writing empty playoff weeks when its current week reaches 18. The previous positive game count rule would reject the entire season. Accept only the producer's explicit empty round format. Require the corresponding file, validate its clock and keep it separate from weeks with games. This preserves the weekly comparison's one-to-one relationship between indexed game weeks and events. Continue to flag a previously listed game that disappears.

## Check NFL team assignments before reconciling scores · December 21, 2026

A correct game count can hide a double booking or a reversal of the team names attached to an event ID. The [NFL builder](https://github.com/rhyman7/nfl/blob/425a6a18e27440037a6abe4d92cf834542d41a47/scripts/build_from_nflverse.py) lists idle clubs during the regular season. Use that information to compare weekly rosters and check each resolved code against its named side within a snapshot. Reject contradictions before grading. Keep each comparison snapshot independent so a corrected name in a later release does not contaminate the earlier check.

This detects changes in membership. A club missing throughout a season or a consistently incorrect mapping still requires independent source reconciliation. Keep the existing treatment of uncertain codes and playoff rounds.

## Review games first seen after kickoff · December 21, 2026

An unscored start absent from the earlier snapshot could miss both seven-day windows and pass comparison until six hours elapsed. Check all new IDs across the two seasons immediately. Compare timestamps by week even when the earlier file contained no games. An addition alone cannot establish when the source first published a game, whether it replaced another ID or whether any forecast was available before kickoff. Keep the comparison separate from grading.

## Surface board exclusions separately at refresh · December 21, 2026

A full seven-day match rate can coexist with rejected future board games. For example, a board start with no NFL weekly listing cannot enter the weekly denominator. A disagreement in kickoff times can also place the same ID in different windows. Reconcile all timed future board IDs to displayed games or exclusions. Summarize exclusions by board kickoff and weekly status while preserving the original coverage counts. Only fixed labels and counts reach the terminal.

## Check the first and last game dates before using a week · December 21, 2026

A rescheduled kickoff can leave game counts and IDs unchanged. The [NFL builder](https://github.com/rhyman7/nfl/blob/425a6a18e27440037a6abe4d92cf834542d41a47/scripts/build_from_nflverse.py) indexes the first and last game days. The [college builder](https://github.com/rhyman7/cfb/blob/fe472f601600eca30b11bfca889cd7d370d23cbe/scripts/build_data.py) converts starts to Eastern time before taking those bounds. Check both feeds on the Eastern calendar, including evening games after midnight UTC.

Reject contradictions before using a week in a comparison or evaluation. Preserve older files without date fields and leave explicitly pending starts unresolved. Matching endpoints alone cannot detect a move within the same range or prove that a schedule is current.

## Identify the evidence still needed for the frozen sample · December 21, 2026

The season-wide count of missing scores can include games outside the frozen sample and omit original games whose listings disappeared. Give the frozen sample its own follow-up counts in the optional coverage summary. Reconcile the frozen audit with the weekly index, notebook evidence and result gaps at the same build time. Distinguish two valid scores that disagree from an archive value that failed validation. Keep the existing grading rules and never carry a score from one source to the other.

## Show upcoming refresh deadlines on the selected matchup · December 21, 2026

A football schedule can be recent at review time and over 24 hours old by kickoff. Show the applicable board and weekly deadlines together on the selected game. Keep the list compact and retain existing warnings about single sources, old files and elapsed kickoffs. Use the existing clock and update the status text only when it changes so an open note remains editable. No network request or change in forecast eligibility follows from this reminder.

## Filter Matchups by schedule age at kickoff · December 21, 2026

The selected game already shows approaching deadlines. Let readers find affected games across the board without opening each detail. Use the same source limits for both views. Keep membership fixed to scheduled kickoff so a clock tick never changes the selected game during note editing. Show separate counts for the board and weekly file, with one combined count for games needing either update. Preserve the existing single-source warnings and age labels.

## Keep weekly file age visible after kickoff · December 21, 2026

The seven-day schedule drops a game at kickoff. A weekly file can then disappear from schedule reminders while scores are still missing. Keep a separate file deadline for each week with started games awaiting weekly scores. Check both views against the inventory so they cannot report conflicting file times. File age directs the next refresh. Grading still requires agreement between sources.

## Check each frozen grade and tie against its weekly result · December 21, 2026

A tie and a graded game can trade labels without changing any totals. Check each disposition against the verified weekly index before showing cohort counts. Keep ties in the original cohort and exclude them from binary scoring. Leave the evaluator, forecast inputs and scoring rules unchanged.

## Check pending frozen forecasts beyond the schedule window · December 21, 2026

Seven-day board coverage cannot establish whether all remaining original forecasts have matching weekly listings. Check each pending and changed row against the weekly index and inventory. Group pending games by file age and highlight the first kickoff needing a recheck even when the next kickoff is covered. Use the original kickoff for planning and leave every forecast disposition and exclusion intact.

## Detect changes behind stable team codes · December 21, 2026

When comparing two local weekly sources, check whether each supplied NFL team name or college team key still maps to the same ordered code. Even a spelling change deserves review before linking a new result to the earlier listing. Keep these values local to preflight. Report only aggregate counts and weeks. This comparison does not change the archive verifier, frozen forecasts or single-snapshot grading rules.

## Retain original forecast exclusions on refresh · December 25, 2026

A syntactically valid exclusion file can lose an entry and silently return a flagged build to retrospective scoring. Compare league and UTC minute pairs against the file at the existing frozen revision before rendering. A row count alone could hide a deletion behind a duplicate or a new flag. Reject missing pairs and keep the earlier review available. Keep source rows and reasons out of diagnostics.

## Show archive conflicts alongside changed schedules · December 25, 2026

A changed forecast can have a recorded archive score for the original kickoff and a weekly result for a different start. Show the three schedules together when the current review links them unambiguously. Reuse the existing archive conflict checks and show only team codes and times. Missing or inconsistent evidence leaves the original two schedules available. No result transfers between matchups.

## Group weekly score checks by exact time · December 25, 2026

Use the earliest upcoming six-hour check across the selected league. Count all games at that UTC instant before applying search and evidence filters. This keeps the heading and the time filter consistent even when a search hides the earliest game. Preserve fractional seconds so games displayed in the same minute can have separate checks. Moving into Recheck is a prompt to inspect newer evidence and leaves the build-time evaluation intact.

## Trace withdrawn weekly scores to the current queue · December 25, 2026

A weekly file can lose a score while another game gains one. Group withdrawals by previous and current week so reviewers can find both files after a week change. Compare their update times separately from the six-hour deadline, which uses the current review clock. Require the existing matchup checks before linking a withdrawal. Keep the review warning for every withdrawal, including those in newer files. This comparison cannot establish an official result or change a grade.

## Compare empty NFL playoff files · December 25, 2026

An indexed playoff file can lose coverage before it lists a single game. Compare explicit pending rounds by week and UTC file time. Keep empty files out of matchup and score counts. A missing pending file, an older update, a return to pending or first listings without a newer update require review. An absent week alone establishes no expected playoff schedule. Older reviews can supply round numbers without times, so compare only the evidence they contain.

## Check football evidence before rendering · December 25, 2026

Default refreshes and refreshes with coverage output now run the same reconciliation at the build clock. This catches inconsistent weekly totals, missing result gaps and conflicting frozen outcomes before the private page is created. For an unverified frozen matchup with a weekly listing, its file time must also match the week inventory. Genuine missing results, ties and schedule changes retain their existing dispositions. Keep the summary local until both leagues and the page succeed.

## Match result gaps to weekly evidence · December 26, 2026

The weekly list establishes which matchups need a result check. Each overdue game or unverified final must have one gap with the same ID, week, ordered teams, exact kickoff and result status. Compare its archive label and file time with the notebook evidence. A reported final needs a weekly file updated after kickoff and no later than the review, even when the archive cannot verify it. Agreement among these records establishes consistent reporting only. It cannot award a grade.

## Verify displayed matchups against schedule coverage · December 26, 2026

One missing matchup can offset a duplicate in a count. Check each visible football card by ID across both the board and the weekly fallback list. Require ordered codes, kickoff and file time to match weekly evidence, including for later board games. A college board-only card cannot claim a weekly timestamp or reuse any weekly ID. Compare the seven-day audit with exactly the cards in that window, allowing hidden starts only with a reason for withholding them. Keep later board cards outside the seven-day totals.

## Distinguish overdue scores from late file updates · December 26, 2026

Use the review clock to decide when a missing weekly score is overdue. Use the weekly file timestamp to tell whether an update reached that same six-hour mark. Neither clock establishes that a game ended. Keep the 24-hour file age warning independent. Link file times across checks only for the same ID, ordered teams, mapping and kickoff with no score at either check. Group by original and current week so a week reassignment still points to the correct file.

## Match verified finals to team histories and the notebook · December 26, 2026

Agreement between the weekly and archive scores verifies the result. A team history or notebook outcome also requires two distinct, uniquely mapped teams in the ratings. Preserve verified finals with missing mappings in the evaluation and show their week counts separately. Never infer a missing college key from another listing.

Check each outcome against its original event ID, ordered teams, kickoff and exact score. Team logs omit the event ID, so compare both teams' entries as a multiset. This retains repeated rows while allowing a different display order. The check covers the season independently of the frozen sample.

## Preview starts entering the seven-day window · December 26, 2026

A week can have full coverage now and need another file before the next game enters the window. Preview the next 24 hours of entries separately from current deadlines. Use weekly kickoffs for membership even when an excluded board row has a different kickoff. Count board age only for matched cards. Compare both files against each individual entry instant. A file exactly 24 hours old is still within the limit.

Use the same window calculation in preflight and the private refresh. Order weeks by their first entry before rounding. Preflight keeps relative minutes and counts. The private coverage summary can give the first UTC entry for each week. Neither assumes the schedule will remain unchanged.

## Preview weekly entries from the offline review · December 26, 2026

Use the review clock to show the next 24 hours of entries into the seven-day window. Keep build-time coverage fixed. Calculate entry by subtracting 168 elapsed hours from kickoff in UTC so the Eastern clock change cannot shift membership. Keep the weekly file age filter tied to the present and label projected age separately. Only a validated board match can supply a board age warning.

The shortcut shows all preview games and moves focus to the timing filter. Selecting the same filter directly preserves the other filters. When a row leaves the preview, return focus to the relevant filter if needed. When the shortcut disappears, prefer the control for games now inside the window.

## Check both weekly timestamps when a kickoff becomes known · December 26, 2026

A game can move into a file newer than its original week even though the destination file's timestamp never advanced. Compare against both earlier files where available. Flag both weeks for review if either timestamp failed to advance. Also flag kickoffs first seen at or after the scheduled start, even on newer files. Two observations cannot establish the exact publication time.

Require the same game ID and compatible team identities before counting an assignment. Reconcile the status breakdown to the earlier untimed count that gained a start. Keep weekly results subject to the existing archive checks.

## Keep weekly file deadlines visible after kickoff · December 26, 2026

A file can pass the 24-hour limit while a game is still in its first six hours. Include the file deadline when ordering rechecks even if no upcoming starts remain. Prioritize stale files immediately and preserve the game's separate six-hour deadline. Use a separate result field so consumers of the upcoming kickoff countdown keep its original meaning. A stale file cannot establish that a game ended.

## Separate current file age from age at the score check · December 26, 2026

A recent weekly file can become stale before the next score check. Compare the same validated update with the device clock and each game's six-hour deadline. Use elapsed UTC hours and keep equality at 24 hours in the recent group. Recalculate counts even if the list of games stays fixed. Hide the age filter when the weekly inventory fails validation.

Show the weekly deadline alongside overdue games even when the result filters are open. Only file age changes with the clock. The snapshot still determines which games were overdue and which sources were missing.

## Check both weekly files when an event ID moves · December 26, 2026

Following a game across weeks compares two different files. That comparison cannot tell whether either file advanced when its membership changed. Keep the game-level comparisons and check the departure and arrival against each week's own prior timestamp. A missing origin needs review even when all of its IDs still exist elsewhere. Count moves by ID without inferring team continuity or accepting a score.

## Count matches by the age of both schedule sources · December 26, 2026

Weekly files and the board can agree even when both are stale. Source totals can also overlap, and some cards rely on just one file. Partition only the validated matches in the seven-day window. Count each game once at build and once at its scheduled kickoff using the same timestamps. Keep the existing source totals for planning file refreshes. The Data health filter uses the fixed kickoff calculation so it remains stable as the device clock advances.

## Compare football histories by shared opponent · December 26, 2026

Use the two verified logs through the same Eastern date. Group games by exact opponent before the score filter so an excluded loss cannot erase a shared opponent. Keep each team’s games separate to avoid multiplying repeat meetings. Show both sample sizes, individual scores and mean margins. Leave the mean undefined when no games qualify. Differences in timing, venue and coverage limit interpretation, so the comparison supplies no forecast or rating adjustment.

## Connect a football matchup to its weekly score check · December 26, 2026

A private review can stay open past kickoff. Use the full weekly index because a card can start beyond the seven-day coverage window. Require a unique weekly ID, ordered codes and mapped teams, unchanged kickoff and matching file time. Withhold the shortcut for board-only games, inconsistent evidence or a recorded result.

Reuse the exact event search after opening Data health so the current clock determines which list contains the game. Keep the card list compact and announce timing changes only on the selected matchup. The device clock cannot add a result gap or change a grade.

## Group upcoming frozen score checks by exact deadline · December 26, 2026

The first season-wide score check may concern a game outside the original cohort. Derive the next cohort check from reconciled pending and unverified games with matching weekly listings and no weekly score. Skip scheduled changes, missing listings and games already due. Include every game at the earliest remaining instant. Count files over 24 hours old at that instant by affected game, assuming no updates.

Keep the terminal summary fixed at build time. In Performance, compare the selected deadline as well as the count when the device clock advances. Two successive checks can have identical counts and different games. The filter changes visible rows only.

## Distinguish forecast cutoffs from recorded lead time · December 26, 2026

A change-only log may carry a forecast forward for days. Show the distribution of actual lead times alongside the one-hour error sample and the 24-hour comparison sample. Count an entry only after all checks for that stage pass. Split existing schedule exclusions by the fields that differed without falling back to a previous entry. Keep only aggregate counts in the private review. The selection rule, paired errors, probability checks and prospective grades stay unchanged.

## Keep untimed weekly games visible outside the schedule window · December 26, 2026

A complete seven-day match count can coexist with listings that have no kickoff. Reconcile those listings to each weekly file before reporting its age. Count games so a file covering several games shows its full impact. Keep the board count separate because the same game can occur in both sources. The terminal uses the build clock. The private page updates file ages on the device without assigning a time, requesting a score or changing a forecast.

## Plan the next day of frozen score checks · December 26, 2026

Several games can reach the six-hour mark between reviews. Use the same validated listings as the next-check reminder. Include deadlines strictly after the review clock through exactly 24 elapsed hours ahead, even across a daylight saving change. Keep a more distant next check visible separately. Count file age at each game’s own deadline. In the browser, track the earliest deadline as well as the number of games so a simultaneous arrival and departure updates the list. Only a new review can establish score agreement.

## Reconcile unverified football evidence before rendering · December 26, 2026

The notebook and result gaps can repeat the same incorrect archive label. Check each against the weekly event and the archive entry for that exact ID, kickoff and ordered pair. Preserve the evaluator’s exclusion separately from the archive status. A malformed archive score and two differing scores share an exclusion but require different follow-up.

An unresolved team blocks notebook grading. Its result gap still needs the original score explanation. Require exactly one gap per overdue listing or unverified weekly final, including the source of any missing key and the archive week or schedule when applicable. Reject unexpected score fields. Keep these checks independent of forecast selection and grading.

## Explain current overdue games by destination week · December 26, 2026

An unchanged count can hide a score arriving for one game as another reaches six hours. Keep the original-week follow-up and independently classify the current overdue listings. Require compatible team identities and the same kickoff before carrying forward an earlier score status. Compare the current week’s clock with its own prior file. Reconcile the breakdown against current weekly totals and existing transitions, including withdrawals and newly assigned kickoffs. Continue to require review for any overdue game.

## Follow lost board matches across reviews · December 26, 2026

A weekly game can lose its board match while retaining a schedule-only card. Count visible and unavailable losses separately. Use the weekly event ID, week, ordered teams and kickoff to define the overlap. Keep new window entries separate and derive frozen membership only from the current validated roster. A newer board timestamp says nothing about the age of that week's file.

A second change to a conflicting board kickoff can leave the exclusion reason unchanged. Compare timed exclusions across the entire board, since the conflicting kickoff can lie beyond seven days. Require agreement with the window reason and any recorded board matchup. Missing or inconsistent evidence cannot establish a revision. A board revision changes neither the weekly event count nor grading.

## Separate a late final from result verification · December 26, 2026

A weekly score can end a delay while the result still needs archive confirmation. Use the same evidence categories as Data health. Require the current archive check and a matching identified exclusion reason before classifying an unverified final. A malformed score cannot establish a disagreement. Report a lost archive score only for an unchanged overdue matchup with explicit checks in both reviews.

Keep changed listings separate even when the event ID survives. The weekly reviews must agree on the week, kickoff and ordered opponents before comparing the current listing with the frozen roster. Roster membership and verification remain separate from grade eligibility.

## Check the original roster and paired scores before rendering · December 26, 2026

Checking the denominator and each reported winner can miss a substituted event or metrics retained after a result was withdrawn. Reopen the digest-checked files after both football reviews pass coverage checks. Compare the entire original roster, including every exclusion, then independently check all three probability summaries from the verified weekly index. Reject disagreement before rendering or emitting coverage. Keep the original scoring path and its full precision. No new per-game probabilities or score records enter the report.

## Group unmatched football starts by kickoff · December 26, 2026

A weekly start can be visible as a schedule-only card or hidden from Matchups. Board-only games lack a weekly listing and stay outside the weekly denominator. Use the weekly kickoff for withheld games and the board kickoff only for board-only games. Keep rejected board entries in the separate exclusions review.

Find the earliest unmatched instant across the whole seven-day snapshot before applying table filters. Include every game tied at that instant. A filtered view can then show zero rows without silently promoting a later game. Move the 24-hour cutoff with elapsed time, including through daylight saving changes. At kickoff remove a game from the upcoming choices and leave it in the original audit. Only a new build can establish a match or verify a result.

## Separate earlier score delays from weekly file timing · December 26, 2026

When comparing seasons, count an arrival only if the earlier listing lacked a score and the current weekly final matches its ID, team codes and kickoff with no known mapping change. Group by original and destination weeks, prior status and both file comparisons. A score can appear in an older or unchanged file. Keep the review warnings for these cases.

The earlier check determines how long the game had been waiting. The current file timestamp determines the timing bucket for the newly observed score. These are different clocks. Reconcile the groups against the earlier queues, seven-day transitions and current additions before printing. Keep archive checks and grading independent.

## Show schedule agreement at the probability freeze · December 27, 2026

The retrospective comparison already requires a matching live entry by the recorded freeze. A later entry for the same game ID can carry another kickoff or team order. Retain the original eligibility rule and show how often the last eligible entry by the freeze differs. Separate matches in the freeze minute from earlier matches. A minute label cannot establish the order of actions within that minute.

Count only scored games after all existing exclusions. Group by elapsed time from freeze to verified kickoff. Keep individual timestamps, identities and forecast values out of this table. The original prospective cohort and point forecast cutoffs use their existing independent checks.

## Track excluded board times separately · December 27, 2026

A rejected board entry can precede its weekly listing, lack a weekly time or fall outside the seven-day window. Use its own clock for the next excluded kickoff and the rolling 24-hour count. Keep the existing weekly clock for withheld games. The same event can appear in both views, so their totals cannot be added.

Check that the rejection reason agrees across both views. For a schedule conflict, verify that the board time and team order shown alongside the weekly start match the excluded entry. Reject inconsistencies before rendering. Neither the clock nor a rejected entry can confirm a game or result.

## Recount weekly files before saving · December 27, 2026

Swapping two weeks’ counts can leave the season totals intact. Use the private game index to check each week separately before either refresh mode renders a page. Include completed weeks and starts outside the seven-day window. Count a reported final without archive agreement as unverified. Keep overdue games within the missing-score total.

A file with games has one generation time. Every reported final requires a later file time than kickoff. Empty NFL playoff files need their own timestamps and cannot also have listed games. Check the next and latest timed starts and the oldest overdue kickoff at the same instant used to build the review.

## Locate revisions to weekly football scores · December 27, 2026

A season count of reversed winners can hide which files need attention. Group changed weekly scores by the original and current week. Compare the current file to both earlier files because a move can hide a revision under an unchanged destination timestamp. A newer file still requires review.

Recount revisions from matching weekly events before returning the comparison. Reject a mismatch even if the total number of each change type is correct across the season. Keep the report aggregate and separate from archive verification and forecast grading.

## Use the listing source for unmatched kickoff age · December 27, 2026

A recent board update cannot refresh a conflicting weekly listing. Use the weekly timestamp and kickoff for all hidden and schedule-only starts. Use the board timestamp and kickoff for board-only starts. Continue to review rejected board entries separately. File age never resolves an identity conflict.

Keep these age groups fixed to the original build, like the matched groups. Use the existing Board status menu so a researcher can combine a projected age with rolling kickoff filters, current weekly file age and search.

## Group frozen result checks by weekly file · December 27, 2026

Use the week in the validated listing even when an event ID suggests another week. Keep games without a listing together so a reviewer can look for them without guessing a file. Use the file timestamp at build for the 24-hour check and the original kickoff for the six-hour score check. A fresh file can still omit an overdue final. Neither clock establishes a result.

## Connect overdue scores to upcoming starts · December 27, 2026

One weekly update can affect both missing finals and upcoming kickoffs. Show the overlap by validated week, even when multiple files share an update time. Include hidden weekly starts because a schedule correction can affect their visibility. Use the weekly clock alone for this check.

Keep the seven-day window fixed to the build. Remove elapsed starts from the shortcut on the device clock while preserving the original overdue counts. Keep the button focusable when the last start passes so the return path still works. Suppress the shortcut if the schedule, file inventory or result evidence cannot be reconciled.

## Distinguish a withdrawn score from an older file · December 27, 2026

An exact matchup can lose its reported final when it moves to another week or an older file reappears. Compare the destination update against both the prior listing and the destination week’s own history. Show whether the file predates kickoff separately from how long the game has been waiting at review time. Keep every withdrawal flagged for review regardless of file age.

Recount arrivals and withdrawals from the individual listings by week pair and timing. Check the two season totals independently. An arrival can offset a withdrawal, and swapping two timing groups can preserve both totals. Neither transition authorizes a forecast grade.

## Follow previously overdue frozen games · December 27, 2026

Start with the earlier review’s validated overdue games. A comparison limited to changed games would drop persistent delays. A comparison limited to current delays would lose new grades, ties, revised matchups and missing listings. Keep the full earlier group and its filters separate from the main changes. Use the current review for evidence links and derive dispositions from validated weekly results and schedules. Never infer a grade from an earlier archive label.

## Compare frozen games across week moves · December 27, 2026

A file reassignment can hide a score correction when the winner stays the same. Display moves separately in Performance so the weekly comparison retains its same-file rule. Require the frozen identity in both reviews, keep changed kickoffs excluded and link only to current evidence. Compare both available clocks independently. File timing alone cannot verify a score.

## Keep schedule overlaps separate by event ID · December 27, 2026

The college board can list a game without its weekly ID. If another ID has the same ordered codes and kickoff, warn on both cards even when a filter hides one. Include hidden and later weekly starts in Data health. Group the IDs by exact kickoff and ordered codes to avoid multiplying the count when several IDs coincide.

The evidence cannot distinguish a duplicate listing from a code ambiguity or reassignment. Preserve every listing, source clock and exclusion. Never use the overlap to join scores, transfer a note or change a forecast.

## Check both schedules at the next frozen kickoff · December 27, 2026

A weekly file can still be within its age limit after the board has expired. Show each clock separately and count missing listings apart from old files. Retain all simultaneous starts before applying search filters. Advance the group on the exact kickoff instant, even when the next group has the same number of games. Keep weekly reminders available when the board cannot be validated. No date or file age can establish a result.

## Independent football refresh · December 27, 2026

A basketball outage should leave football checks available. Require an explicit choice to omit basketball so a failed full refresh cannot silently produce a smaller review. Both football commands share the same source allowlist, build clock and reconciliation checks as the full review. The terminal check skips page generation and waits for temporary file cleanup before printing coverage. A successful run establishes internal consistency. It cannot establish that a source is complete or up to date.

## Read the season index before weekly games · December 27, 2026

A successful match count covers only the listed starts. Check the canonical filename for every indexed week before requesting weekly contents. Use the numeric filenames from the same Git tree to retain warnings for excluded files without reading their contents. Keep leading zeros in those warnings. Treat empty indexed NFL playoff rounds as present. Report internal numbering gaps separately and make no assumption about games in those weeks or beyond the index boundaries.

## Follow recent weekly results by kickoff · December 27, 2026

Several groups of games can share a weekly file while reaching six hours at different times. Group the past 24 hours of scheduled starts by exact UTC instant and week. Show the deadline only while at least one game in a group lacks a weekly final. Keep verified results, unverified finals and missing weekly scores distinct. The rolling view overlaps the season totals and leaves the original forecast sample and grading rules unchanged.

## Keep the selected weekly matchup during research · December 27, 2026

A game can have a usable weekly listing before it appears on the board. Reuse the history comparison from later listings when the selected card agrees with a unique weekly start, ordered team codes, team mapping, kickoff and weekly file time. Check the mapping again when the comparison opens. Keep nearby starts on the underlying card and repeat schedule and duplicate ID warnings inside the dialog. The comparison uses the same verified history and build date as the Research lab. It cannot supply a forecast or save an estimate.

## Identify the first kickoff affected by file age · December 27, 2026

The first file to reach 24 hours may cover a later game. Order affected starts by their scheduled kickoff and include every tie before applying search or date filters. Use the weekly clock for hidden and schedule-only games, the board for board-only games and both clocks for matches. Count a match once even when both files need refreshing. Exactly 24 hours is within the limit. Excluded board times stay in their separate review. The device clock advances the filters within the original window without changing source evidence or grades.

## Keep recent result checks tied to the review time · December 27, 2026

Group weekly starts by exact UTC kickoff and week in the private Data health view. A kickoff enters at its scheduled instant and leaves after exactly 24 hours. Validate the weekly inventory, gap identities and archive evidence before showing the breakdown. Keep all games in a group visible together, including verified ties and games outside the frozen sample. Show the six-hour deadline only for groups still awaiting weekly finals. Device reminders can advance independently. Neither an elapsed deadline nor an archive score alone verifies a final.

## Recheck retrospective football probabilities before returning evidence · December 27, 2026

A correct sample count can conceal reordered sources or stale scores. Use the same independent metric check for both probability reports while keeping their samples separate. A retrospective failure must leave the caller’s last successful evidence intact. Normalize kickoffs to UTC before assigning days, including direct replays that supply an offset. Check ISO week membership by grouping on the Monday date and retain equal weight per game. Keep eligibility, forecasts, exclusions and displayed fields unchanged.

## Separate current football gaps from refresh failures · December 27, 2026

Keep the default check usable for historical review. With `--check-football --fail-on-gaps`, return 3 only after validating both leagues and removing temporary inputs. Derive counts from that review at its original UTC instant. Count each unmatched ID once across weekly, rejected board and missing frozen listings. Use the older file for each matched start so two stale files cause one warning. Limit projected age warnings to kickoffs in the next day.

Keep all overdue weekly results in scope. Limit ordinary unverified finals to kickoffs in the past day so old archive gaps do not mask new problems. Continue flagging unresolved frozen games after six hours even if a listing disappears or the kickoff leaves the past day. Preserve all historical evidence in the full summary and leave grading unchanged.

## Reconcile football point errors against confirmed games · December 27, 2026

A correct sample size can conceal a swapped source column or a stale comparison after a weekly score disappears. Keep the weekly ID and board ID paired until validation finishes. Recheck the latest eligible timestamp for each cutoff against the live log entries remaining after exclusions. Apply matchup checks after selection so an older entry cannot replace a mismatched one.

Rebuild the six error columns by field name and verify the adjusted margin comparison on its own paired sample. Preserve ties for point errors and keep the existing handling of changes outside numeric range. Return verification evidence only after the probability and point reports both pass. The temporary ID mapping stays out of the rendered data.

## Keep unresolved score disagreements visible · December 28, 2026

A rolling day works for checking recent finals but can hide a disagreement after a delayed weekly update. Keep a conflict in the current football check whenever the weekly final and a usable archive score disagree for the same matchup. Count it once, even when it also belongs to the frozen cohort or the past day. An invalid archive score cannot establish a disagreement.

Use the same evidence categories for the private page shortcuts and the result filter. Keep overdue counts separate from conflicting finals. Navigation must respect unsaved work and use only evidence available when the review was built. A device reminder cannot change a grade.

## Check simultaneous NFL assignments across weeks · December 28, 2026

Week-specific event IDs cannot detect a game left in two schedule files. Check named clubs at each confirmed UTC instant across the whole NFL snapshot, including playoff listings. Use case and spacing normalization only to detect a collision. Keep original team identities for matchup and score checks. Byes, unconfirmed times and TBD or TBA opponent labels cannot establish a concurrent assignment.

Reject a conflict before grading or printing totals. Neither file takes precedence. Keep the current and previous snapshots independent so a corrected schedule can be reviewed on its own. This check makes no assumptions about minimum rest or the order of week numbers.

## One refresh per football file for the next day · December 28, 2026

A newer file can meet the age limit for the first game and expire before a later game on the same day. Pair the first affected kickoff with the minimum file timestamp for the last affected kickoff in the next 24 hours. Keep game counts separate from file counts because a match can need both sources. Use the validated weekly listing for hidden starts and the board alone for board-only starts. A timestamp only measures freshness. Continue to require agreement before grading.

## Simultaneous college assignments · December 28, 2026

Separate event IDs can describe impossible simultaneous games for one school. Reject a repeated weekly team key at the same instant before evaluating either result. Keep the comparison local to one snapshot so the same listing can appear in consecutive reviews. A shared abbreviation or display label cannot establish a collision. Different kickoff times remain distinct even within one week.

## Check retrospective forecast selection before scoring · December 28, 2026

Swapping timing labels between games preserves totals. Swapping two probability columns before computing metrics can produce internally consistent scores for the wrong sources. Recheck the archive’s schedule against the accepted log minutes and compare the selected probabilities with the named fields for each eligible game. Reject discrepancies before replacing prior verification evidence. Retain the existing exclusion order, timing boundaries and separate prospective review.

## Follow overdue starts beyond the past day · December 28, 2026

Weekly file groups can combine several kickoffs. Keep the earliest outstanding kickoff selectable across weeks, including every game tied at that instant. Include the exact 24-hour boundary in the older group so starts leaving the past-day list stay easy to find. Use the same build time for both groups. File age changes on the device and cannot supply a missing result.

## Check NFL event references independently of week numbers · December 28, 2026

A move can change the week-based listing ID and kickoff together. A second copy can then pass roster and simultaneous kickoff checks. Reject a repeated provider event reference inside one snapshot before scoring. Across snapshots, flag moved or replaced references for review while keeping the original missing and new listing counts intact. A reference alone cannot establish the matchup, move a forecast or confirm a score. Keep references out of output.

## Separate the next frozen start from the next schedule problem · December 28, 2026

A current weekly file can cover the next game while the board expires before a later kickoff. Keep the full next kickoff group and show a separate first affected group across the entire pending cohort. Count each game once even when both sources need attention. The rolling day filter uses elapsed UTC hours and refreshes membership when the earliest affected kickoff changes, even if its count stays the same.

## Distinguish stale matches from upcoming refresh deadlines · December 28, 2026

A weekly file can already be stale while the board will age out later. A single classification at kickoff cannot tell the reviewer which file needs attention now. Show current source counts separately and keep games with stale files out of the rolling list of still-recent matches. Reuse the validated kickoff groups so that an unmatched listing cannot enter either selection.

## Keep missing weekly listings visible after kickoff · December 28, 2026

An elapsed board start leaves the upcoming list. Without a weekly ID it also falls outside the weekly results review. Retain a separate 24-hour check while the board still lists that ID. Keep conflicting times visible and use the latest for the reminder so an older copy cannot trigger early follow-up. Give existing frozen alerts priority and keep all scoring rules unchanged.

## Follow frozen IDs when the weekly listing is absent · December 28, 2026

Weekly score checks require an exact listing. If the listing never arrives or disappears, use the original scheduled kickoff to prompt a schedule check after six hours, even when the current board omits the ID. Do not assign a week or count a missing weekly score. Keep archive agreement, forecast eligibility and the prospective roster independent of the reminder clock.

## Preserve the original football logs during refresh · December 28, 2026

Keeping every exclusion flag still allows the rows underneath it to disappear or change. Compare the current 2026 logs with the original board commit before building a page or reporting coverage. College week changes can replace a game ID even when the same forecasts remain intact. Accept only uniquely matched complete histories for those moves. Reject ambiguous moves, splits, merges and NFL ID changes. Keep the prospective sample and all joins to results independent of this comparison.

## Compare forecast history between current reviews · December 28, 2026

Keep the December 13 checkpoint mandatory. Allow an additional full board commit ID from a previous review so that the later history and new exclusions can also be checked. Use the previous commit minute as the inclusive boundary because a newly inserted row could otherwise fall between the last recorded forecast and the commit. Avoid saving logs or a mutable local checkpoint. The option reads only the same two league logs and shared flags at the supplied revision and leaves pinned replay independent.

## Retain a warning when a board ID disappears · December 28, 2026

When comparing distinct board commits, read both earlier slates from the same approved paths as the original forecast snapshots. Check for IDs absent from the entire current board and all indexed weeks, including untimed listings. Use the latest earlier kickoff to classify each missing ID once. Keep only the ID and relevant UTC times in the private warning. Never infer a replacement identity, add to weekly totals, restart a frozen result clock or transfer a grade. A comparison against a board that already lacks the ID cannot recover it.

## Validate new football entries on first read · December 28, 2026

A post-cutoff row could pass refresh yet fail when the same board became the next comparison point. Apply the same timestamp and game key checks to all current rows, including backfills and flagged entries. Compare row histories only through the applicable earlier cutoff. Use the current commit time once for both leagues and both comparisons. The commit bounds what a file can claim about its own contents. It cannot establish when a prediction first became available or rule out edits between snapshots.

## Detect football schedule rollbacks before accepting a refresh · December 28, 2026

Git orders board revisions but each league has its own generation time. Validate the original, optional previous and current files independently for each league before producing coverage or a private page. Use the files already collected for the forecast review. Reject a backward step even if both schedules are less than 24 hours old. Equal minutes are possible when only one league updates or two builds share the same minute. This check cannot establish that schedules with equal timestamps contain identical games.

## Compare schedules with identical generation minutes · December 28, 2026

Two different board commits can legitimately share the same UTC minute. When the owner supplies the previous board, compare each league’s complete schedule if both generation times match. Remove matching occurrences in pairs, retaining extra copies, missing times and the original order of the teams. Show only the unmatched rows in the private review. Count one timestamp conflict per league because an ID change can affect both sides. Keep this separate from weekly gaps and frozen alerts. No matching rule can infer a cancellation, transfer a grade or decide which schedule is correct from the minute alone.

## Keep board warnings separate from Notebook results · December 28, 2026

Index the two prior-board warnings by exact event ID within the active league and season. Include notes without estimates. One saved entry can have both warnings and multiple unmatched source rows. Keep each source row visible and count the entry only once in the combined filter. Show the warning independently of the grading verdict and weekly reminders. The current review supplies all comparisons. No warnings go into saved notes or backups.

## Keep a note with its saved schedule · December 28, 2026

Editing text on a revised card used to assign the card’s teams and kickoff to a note without an estimate. That could activate a weekly reminder for a different matchup. Preserve saved identity through text edits and navigation, including absent fields in older backups. Allow an explicit move for notes without estimates. Entering a new probability creates a new estimate for the current card. A text edit alone cannot transfer or redate a forecast.

Compare notes with a known saved matchup against the result schedule when present, otherwise the football weekly listing. Show changes without quoting the note, result or an estimate time. Keep the Note only classification and use the existing strict checks for reminders.

## Check weekly football files against their own Git revision · December 28, 2026

A review run after kickoff could previously accept a weekly file claiming a postgame update even if its source commit preceded kickoff. On current and pinned refreshes, read each schedule repository’s committer time once from the exact commit used to collect its files. Reject a future commit or any indexed week generated beyond that UTC second, including an empty NFL playoff round. Stop before building coverage or saving a page.

Git stores whole seconds. Ignore fractions only for this upper bound. Keep exact instants for kickoff, age and final eligibility. A consistent clock cannot prove when a score was observed or authenticate a commit. Standalone preflight on local files has no Git evidence and keeps its existing checks.

## Reject scores in pregame archive revisions · December 29, 2026

A weekly final can arrive after the football board snapshot. Agreement could otherwise let a score already present at kickoff confirm that later final. Carry the selected board committer time in the temporary revisions mapping as `boardCommittedAt`. Check it during archive replay before recording score availability. A timing conflict stops the review and preserves the caller’s previous evidence. Existing duplicate and reconstruction exclusions run first.

The check uses the selected revision, even when comparing against an earlier board. An older local folder without this metadata retains its existing replay behavior. A supplied timestamp must parse with a UTC offset. The board generation minute and the weekly file update cannot date an archive result.

## Compare archived scores without carrying forward results · December 29, 2026

A weekly final can stay fixed while the archive changes. Comparing total scores can also hide an addition and a withdrawal in the same file. For two distinct board commits, use Git’s changed paths with rename detection disabled. Fetch earlier bytes only for changed archive files on the existing allowlist. Compare the same file and game key, checking event ID, exact kickoff and ordered team codes before comparing scores. Preserve decimal precision and the existing score validity rules.

Only aggregate counts by file week enter the temporary revision metadata and private review. A difference in identity takes precedence over a revised score. A key or week move stays separate on each side. No prior score supplies a missing result. The evaluation still checks identities across the current archive and requires weekly agreement. A warning counts each affected file once, separately from game alerts.

## Compare each league’s weekly schedule against its own checkpoint · December 29, 2026

A new commit can reuse old weekly files. Accept an optional full commit ID from each schedule repository, independently of the board checkpoint. Require the same season, a verified earlier or equal commit time and all previously indexed weeks. Reject a weekly update that moves backward, even by one microsecond. Apply the existing whole-second Git upper bound to each earlier file, including empty NFL playoff rounds.

For matching update instants compare validated weekly events by ID, ignoring order, equivalent time offsets and unrelated fields. A change merits a warning and an affected week count. The current snapshot still supplies all evidence for evaluation. Earlier scores, event keys and provider references stay out of the comparison output. Only the earlier revision prefix, counts and affected week numbers enter the private page. A newer file time alone says nothing about the correctness of a score.

## Check weekly listings and scores even after a newer update · December 29, 2026

An updated schedule can lose a game while adding another, or withdraw a score as a new one arrives. Compare exact listing IDs across the entire indexed season, including newly added files. Apply cross-week assignment checks separately to each revision. A shared ID moving between weeks stays linked. A different ID requires separate counts even when an external reference matches.

Count a score change only when both revisions agree on the ordered teams, their mappings, any NFL provider reference and kickoff. Flag a change involving a score and uncertain identity for review. Count affected earlier weeks once for this alert, independently of timestamp conflicts. Keep only aggregate counts by week. Grading still requires current evidence.

## Distinguish missing kickoffs from missing football IDs · December 29, 2026

An ID can remain on the board or weekly schedule after its last known kickoff disappears. Keep that case separate from a missing ID. Compare the earlier board's past day and next seven days with both complete current schedules. One timed copy anywhere on either schedule clears this specific warning. The usual team, kickoff and score checks still apply.

Use the latest earlier time only to describe the previous listing at build time. Never fill a current kickoff, infer a cancellation or change a forecast, saved estimate or grade. Count a retained ID once across sources, yield to existing frozen alerts and show only aggregate counts in command-line output.

## Detect changed archived forecasts independently of results · December 29, 2026

A score and live log can stay unchanged while an archive revision changes the recorded probability or freeze time. Read each changed archive once per revision for both comparisons. Report only counts by file week. Distinguish probability edits, freeze edits and simultaneous edits on matching events. Check for an addition against the earlier commit clock because the new record's claimed freeze time alone cannot establish earlier availability.

A gap warning calls for review. Keep the existing retrospective selection rules, exclusions, verified scores and frozen prospective panel intact.

## Show the next freshness limit for matched football games · December 29, 2026

The first kickoff that needs an update and the first file to reach 24 hours can belong to different games. Use the older of the two source timestamps for each matched game in the original seven-day window. Group all games at the earliest remaining limit before kickoff. Include the exact limit while the file is still recent. Count each game once when both files reach it together.

Keep already stale matches separate. Apply searches after selecting the group so filters do not redefine the next limit. Advance the private page using the review clock and keep command-line coverage fixed at build time. This comparison does not change gap exit codes, schedules or result eligibility.

## Retain elapsed board times when a weekly kickoff is unknown · December 29, 2026

A weekly ID can still be present after its time becomes unconfirmed. The listing prevents a missing-ID alert, and the weekly file supplies no clock for a score check. Use the latest elapsed board time to schedule a separate reminder after six hours. Retire it after 24 hours or on a replacement time. Keep the weekly kickoff unknown until that source confirms it. Existing frozen alerts take priority and keep their original clock.

## Check archive evidence at both board commits · December 29, 2026

A later commit can make a pregame score or future freeze look plausible even when the file never changed. Check each revision against its own clock and resolve ambiguous identities separately. Use the already downloaded bytes for unchanged weeks. Fetch earlier blobs only for allowed paths that changed or disappeared.

Report when the two snapshots fall relative to kickoff for edits to the same matchup. This gives reviewers context while retaining every forecast warning. A comparison that spans kickoff cannot date the edit precisely.

## Follow missing scores across newer weekly files · December 29, 2026

A fresh file can omit scores long after kickoff. Compare the two generation times with the scheduled start so a missing score can surface even if all event fields are unchanged. Require the same identity checks as a weekly score revision. Count a late arrival only if the earlier file itself reached six hours without a score. Use current week numbers to direct follow-up.

Preserve the aggregate comparison boundary. The shortcut opens all current gaps for the week with updates at least six hours after kickoff and displays their actual count. Keep existing alerts, archive verification and grading independent of this comparison.

## Check new weekly scores against current archive evidence · December 29, 2026

An overdue alert used to disappear when a weekly final arrived at least 24 hours after kickoff, even when the archive still lacked a matching result. During a schedule comparison, keep a result alert for that case. Give existing conflict, recent and frozen result alerts priority. Keep the checkpoint fixed to track older unresolved arrivals across updates.

Join the comparison to validated current outcomes in memory. Check the earlier week totals and current listing, file time and result status. Retain only counts by current week. The comparison cannot supply scores, change an exclusion or qualify a forecast for grading.

## Link refresh deadlines to affected games · December 29, 2026

Several games can share a file limit even when only one starts in the next day. Show a rolling count on Matchups and use the same set of scheduled starts for file deadlines and filters in Data health. Count a game once in the shortcut and once per file it needs. A withheld game uses its weekly listing. A board-only game uses the board.

Keep file choices stable across clock updates so the selection cannot silently switch to a different source after kickoff. Require an exact weekly listing and update time for a week filter. Keep unknown assignments out of the named weeks and show a warning when they affect the plan. Compute these groups locally from the existing review.

## Flag new archive forecasts when the comparison spans kickoff · December 29, 2026

A pregame checkpoint can lack an eligible forecast while a later snapshot contains one with a pregame freeze minute. If the later commit reached kickoff, these two snapshots alone cannot confirm pregame availability. Flag that file week for review and distinguish it from a forecast already absent at a checkpoint after kickoff. Preserve every existing warning and count each file week once.

Use the kickoff on the side that contains the comparable forecast. An incomplete replacement can carry a different kickoff. Keep addition and loss timing separate from edits to comparable records on both sides. These diagnostics leave forecast selection, exclusions and grades unchanged.

## Follow unresolved games from recent kickoffs · December 29, 2026

Use the validated weekly ID for navigation, including leading zeros. Teams and start times alone cannot distinguish every listing. Only unresolved games get a link. Keep the recent kickoff list on the build clock and recheck the device clock before opening a six-hour reminder. An offline reminder cannot change the saved result status.

Reuse the exact event filters. Reveal a result gap by clearing only incompatible filters. For score checks, reset the destination list’s filters so an earlier selection cannot hide the game. If the last early check leaves while that panel has focus, return to its linked kickoff without overwriting an independent reminder search.

## Keep weekly file age visible after the six-hour check · December 29, 2026

Compare each reminder with the generation time of its weekly file. A newer repository commit can contain an unchanged weekly file. Separate files already over 24 hours old at the check from those that passed the limit later. Use strict comparisons so equality remains recent. The device clock can change which reminders appear without changing the evidence captured at build time.

Count games across the full list. Reapply the reminder filters when the next file passes its limit or the clock moves back. Keep the rows in place and move keyboard focus to the age filter if it hides the focused game. Hide and clear the age filter when the weekly inventory cannot be validated.

## Check forecast freezes against both listed kickoffs · December 29, 2026

Two archive records can each show a pregame freeze while one freeze reaches or passes the other record’s kickoff. Compare these times only within the same file and game key, and only when event ID and ordered teams still match. Count identity changes separately even if the scheduled time also changes.

Use exact kickoff instants and recorded UTC freeze minutes. Keep the direction counts inside the existing Different matchup total. Each freeze warning is a subset of one direction. A revised schedule cannot establish actual start time or forecast availability. Keep the existing file warning, score comparison, model, exclusions and grading rules.

## Preview the next group entering the refresh plan · December 29, 2026

Keep starts exactly 24 hours away in the active plan. Preview the first affected kickoff strictly beyond that boundary in the same seven-day window. Use 24 elapsed hours in UTC, preserving fractions through clock changes. A refresh generated too early to cover a later start may still be necessary for an earlier one.

Count each game once in the preview and separately under every file it needs. A withheld game uses its weekly listing. If a weekly assignment cannot be validated, retain the affected games and withhold the file breakdown. The preview does not add alerts or change the current plan, result status or forecast evidence.

## Plan weekly score checks before kickoff · December 29, 2026

Include a timed weekly game without a weekly final when its six-hour deadline is strictly ahead and at most 24 elapsed hours away. Keep simultaneous deadlines together within each week and separate across weeks because their file ages can differ. A file exactly 24 hours old at the deadline remains within the limit.

Use the full weekly inventory independently of forecast eligibility. A clock change can move a game into the recheck list. Only new evidence can establish a result. Keep unverified weekly finals in reconciliation and exclude untimed games from deadline counts.

## Compare file times across week moves · December 29, 2026

Check both the history of each weekly file and the history of each retained ID. When an ID changes weeks, flag a backward timestamp even if both weekly files advanced individually. At equal timestamps flag only changes in matchup or score evidence. Keep the independent file checks in place for silent removals and additions.

Use the same change categories for the listing comparison and the warning. Never pair different IDs for this check. Report counts by origin and destination without saving prior scores or source references. A warning requests evidence review and cannot assign a grade.

## Reconcile new archive scores after evaluation · December 29, 2026

A board can add a score while its weekly source still lacks a final. Compare the added records with current weekly evidence only after the normal full archive identity and score checks. Retain the current matchup keys in memory during refresh and report counts by archive file week. Keep every ambiguous occurrence separate, including appearances under different keys.

An unresolved identity adds the file week to archive score review once. Reuse existing alerts for conflicting scores and overdue weekly finals. An archive addition cannot supply a weekly final, qualify a forecast or change a grade.

## Keep archive schedule gaps visible after a checkpoint advances · December 29, 2026

Weekly result gaps start with a weekly listing and a known kickoff. A score on a unique original archive record can lack either. Scan current archive evidence independently of the recent board window and previous revision. Keep the file reference separate from the weekly week. Suppress uncertain file numbers without dropping the schedule check.

Use the archived time only for a six-hour reminder. Keep duplicate identities, reconstructed entries and incomplete scores out of this queue. Once a timed listing exists, rely on the usual matchup and score checks. Never substitute a result from the archive.

## Check archive identity before weekly results are due · December 30, 2026

A board and weekly file can agree on a future start while the archive already has a score for a different matchup under the same ID. Flag the conflict immediately, even without a previous review. Keep the scheduled game visible for investigation. The earlier archive record cannot confirm that the scheduled game took place or change the forecast.

Use the weekly kickoff for the six-hour transition. A new review with a weekly final or overdue start uses the existing result checks. Keep one identity alert per ID when a frozen result or unmatched listing already needs attention. File age and revision warnings remain independent.

## Distinguish forecast time changes on unchanged matchups · December 30, 2026

A count of changed freeze times can hide an earlier timestamp among later ones. Compare the two UTC minutes only after matching file, game key, event ID, kickoff and ordered teams. Split later freezes at the earlier commit minute because the recorded time lacks seconds. Keep exact probability changes separate.

The comparison cannot establish when a forecast became available. Keep the existing file warning for every edit, including later freezes after the checkpoint. The report uses counts only and leaves the live log, grading rules and prospective cohort intact.

## Combine weekly schedule and overdue score timing · December 30, 2026

One weekly file can cover several future kickoffs and still predate an overdue score check. Keep the schedule minimum visible and give the later of that minimum and the latest six-hour check already due in the same week. Obtain the file before the first affected kickoff. A file meeting the time requirement can still lack a final.

Use validated weekly IDs, file assignments and the build clock for overdue results. Keep the upcoming window on the device clock in Data health. Board-only games have no weekly file. Scores, forecast eligibility and gap alerts remain independent of this guidance.

## Retain archive matchup warnings after a weekly final arrives · December 30, 2026

An unverified final can leave the rolling day while a scored archive record still has a different kickoff or team order. Keep the existing matchup exclusion and record only whether the conflicting archive listing meets the same score and identity checks as the pregame warning.

At six hours, an overdue game still needs both sources for the correct matchup. After a weekly final arrives, keep recent and frozen alerts first. From 24 hours after kickoff, retain an alert for other scored matchup conflicts without requiring a prior snapshot. Suppress the extra weekly arrival alert for the same case. Keep separate file revision warnings.

## Reviewing added archive scores across schedule weeks · December 30, 2026

The weekly file can move while an archive score stays in its original file. Filtering by the archive week as though it were the schedule week can hide the right game and include older gaps. Retain the event ID and archive file week in the private review only after the current matchup passes the existing identity checks. Reconcile totals by evidence type before offering shortcuts. Leave the original gap records, scores and grading path untouched.

## Explain weekly additions and the six-hour subset · December 30, 2026

A user can open a pregame file long after a game was due for a score. Count overdue games at review time and use weekly generation times for evidence of a missing score after six hours. Show the same added scores by verification status and file timing. Keep unchanged and older timestamps separate even for moved games. Reconcile each outcome and the exact six-hour subset before rendering. This comparison cannot establish first publication, confirm a score by itself or change a grade.

## Check archive origin independently of scores and forecasts · December 30, 2026

A change between reconstructed and original can explain an apparent addition or loss. It can also go undetected when both records lack usable scores and forecasts. Compare validated source flags in the existing file scan, using only schedule fields from reconstructed records. Keep opposite directions separate so they cannot cancel out. Report one origin alert per affected file week alongside any score and forecast warnings. Retain the current evaluation rules and all exclusions.

## Relate forecast edits to the kickoff boundary · December 30, 2026

Separate weekly totals for timing and edit type can hide whether a probability changed in a comparison spanning kickoff. Count both dimensions while the two original records are in memory. Verify the counts against both totals before producing coverage or a page. Keep only aggregate counts. Older reports retain the timing totals they can support.

A comparison across kickoff cannot date the edit. Check closer commits before interpreting the change. The recorded freeze minute and the first commit observed with that minute are separate evidence. Neither establishes publication time.

## Preserve pregame deadlines when planning score checks · December 30, 2026

Show post-build reminders separately from overdue scores. A schedule refresh can be needed even when a prior game has no final. Never delay that refresh to wait for a result. Count reminders only for the affected weekly file, using the existing six-hour clock. A check at the deadline cannot be completed before kickoff.

## Review added forecast exclusions · December 30, 2026

A change in the exclusion list can affect historical eligibility without a change in an archive file. Report additions when comparing boards and raise a gap even if no previous live rows match. Freeze minutes may differ from live log minutes. Use the earlier log already read for history verification and retain every original exclusion check. The comparison provides context only and cannot select or regrade a forecast.

## Follow an archive addition before the six-hour check · December 30, 2026

An archive score can arrive first. Link it to the matching weekly reminder only after reconciling the exact matchup, archive file and addition counts. Keep the build classification fixed while the device clock selects the current reminder list. Omit shortcuts if the file mapping or weekly evidence is unavailable. Require a new review to change verification or overdue status.

## Count unchanged forecasts across kickoff · December 30, 2026

An empty edit list can mean identical forecasts or missing evidence. Count shared original listings across kickoff during the existing archive scan, reusing unchanged files locally. Reconcile edits exactly with the timed change log. Use upper bounds for one-sided forecasts because additions and losses can include changed identities or missing keys. Keep these counts separate from alerts, live-log eligibility and grades.

## Plan later schedule updates by file · December 30, 2026

A file covering several kickoffs has to arrive before the first and remain within 24 hours at the last. Starting with each file’s earliest affected kickoff, group the remaining starts strictly less than 24 elapsed hours from that kickoff. Keep simultaneous games together. Show groups extending beyond the daily plan and label the overlap. A short window can be impractical, so show how to check the first kickoff separately and preserve the generation minimum for the rest. Source availability, schedule identity and score verification still require a fresh review.

## Separate board commit timing from score file changes · December 30, 2026

A new board commit can reuse an older archive file while the weekly schedule still predates kickoff. Compare the commit and weekly timestamps independently against each overdue game’s six-hour check. Use the existing Git comparison to identify identical files without another source read. Omit the file comparison for ambiguous, reconstructed or mismatched records and uncertain file numbering. Preserve all result alerts and require the existing independent score checks for grading.

## Check forecast timing while a weekly result is pending · December 30, 2026

A late score can delay discovery of a missing freeze or a change in the recorded matchup. For recent starts, use the same probability record checks before and after score agreement. Keep only a diagnostic label while waiting. Preserve a matching earlier entry even if the latest entry by the freeze describes another schedule. A match says nothing about when the forecast became public. Only the existing verified result path can count a grade or a probability exclusion.

## Separate repository updates from file freshness · December 30, 2026

A schedule revision may update another week, and the two football boards can update independently in the same revision. Preserve the schedule commit time for each league alongside the board commit time. When a commit reaches a required timestamp but its file predates it, show both times in the daily plan or overdue review. Continue using file generation times for freshness and the existing score evidence for verification. Git timestamps have whole-second precision, so a file generated within the same second is possible. Keep the full file precision for comparisons with kickoff and check times.

## Compare new exclusions with the previous archive · December 30, 2026

A flagged minute can contain multiple games, and a freeze can rely on a live row from an earlier minute. Report the overlap in minutes separately from exact matchup counts. Use only the prior revision for both sources. Resolve repeated event IDs after reading changed, deleted and unchanged earlier weeks. Count ambiguous original records separately, including when a reconstructed duplicate caused the ambiguity. Keep identifiers and individual timestamps in memory and export only aggregate counts. Leave forecast selection, score verification, exclusions and the original prospective cohort unchanged.

## Keep new weekly scores separate from older gaps · December 30, 2026

A week can contain many unresolved scores before a new one arrives. Derive the links while comparing exact matchups and file times. A week total or a recent file cannot identify which games gained scores. Keep links inside the private review and validate them against both weekly and timing counts. If the page lacks consistent links, label the broader shortcut **Review all**. The comparison changes navigation only. Verification and forecast eligibility still require their existing evidence.

## Separate changes in weekly winners from verification · December 30, 2026

A weekly correction can reverse the reported winner while the archive still records the earlier score. Classify the edit during the exact matchup comparison. After evaluation, check the current candidate against the reviewed listing and group by current evidence. Only aggregate counts enter the new summary. Keep the existing review alert by earlier week so a correction does not produce a second alert. No previous result can supply a missing score or establish a change in grades.

## Separate pregame refreshes from later score checks · December 31, 2026

A weekly file can satisfy the schedule age limit at several kickoffs and still predate their score checks. Show the optional combined window alongside the existing schedule minimum. Keep the first affected kickoff as the strict deadline, including when a score check is due at the same instant. Group later checks by file and count ties at the first check. Use the same weekly assignments in the score list and the refresh plan. Recomputing a reminder cannot change verification, missingness or grades.

## Keep forecast checks visible while results are overdue · December 31, 2026

The 24-hour cutoff limits the recent kickoff list. A delayed weekly score can remain missing much longer. Recheck the original archive record against the live log on each build and keep only its diagnostic label for exact, unique matchups. Group older checks separately to preserve recent totals. A label can help locate a flagged freeze while waiting for a score. It cannot supply a result, authorize grading or prove publication.

## Follow withdrawn weekly scores without carrying scores forward · December 31, 2026

Use the earlier weekly file only to identify the withdrawal and the original week. Join the current listing after evaluation. An unchanged matchup with a missing weekly score can require a reminder even before six hours. At six hours, link to the existing gap so the same game never creates a second overdue alert. Keep mismatched listings in the separate identity checks.

## Check weekly file bytes independently of repository activity · December 31, 2026

Compare both validated weekly files already read for the selected schedule revisions. Use exact bytes so even a formatting change prevents an identical-file claim. The two commits cannot establish what happened between them. Keep the schedule check independent of the board clock. Split the existing overdue count at the earlier commit and preserve the current alert totals. Git commit times have whole-second precision. Retain fractional seconds when comparing file generation and check deadlines.

## Check individual games inside changed archive files · December 31, 2026

A board update can change other games in the same archive while leaving a missing result unresolved. Compare both original records during the existing file reads, then resolve earlier duplicates across the entire checkpoint before joining current gaps. Keep comparison keys in memory and expose only the linked gaps in the private review. The two commits cannot establish what happened between them. Preserve score eligibility, alert counts and the separate unchanged-file check.

## Check the previous game from the football matchup · December 31, 2026

Show elapsed time between scheduled starts. Local calendar days can conceal a clock change, and a kickoff cannot establish how long a team rested. Keep simultaneous listings separate. Reuse the weekly evidence checks for the earlier game and repeat them when opening the dialog. Explain why the game is absent from verified team history without assuming a saved forecast or membership in the prospective cohort. Keep the original build clock for result status.

## Keep a team's weekly games visible outside Matchups · December 31, 2026

Use the weekly index and its team mapping to group open games in Rankings. Require both names and keep verified results in team history. The seven-day comparison can fail independently of the weekly file. Show the available schedule when that happens and withhold card links. Recheck each destination when the reader selects it. Keep results tied to the build clock even as weekly files age and scheduled starts pass.

## Compare team schedules beyond seven days · December 31, 2026

Reuse the full timed board and exclusion checks in Rankings. Match later weekly games by ID, ordered teams, kickoff and weekly update before linking to a card. Keep the seven-day totals unchanged. A college board card without a weekly listing belongs in its own group and carries no weekly age or result link. Warn about different IDs at the same kickoff. Each source ages independently, so a fresh board cannot clear a stale weekly warning. Preserve weekly rows when the board comparison fails.

## Keep the six-hour deadline separate from a result · December 31, 2026

A team schedule can stay open through kickoff and the next score check. Show a reminder for a timed weekly game from kickoff until the reader refreshes, including in a first-six-hours evidence dialog. Use six elapsed hours from the weekly kickoff across time changes. Keep the original status visible when the device clock passes the deadline. Only a fresh build can establish an overdue result or verify a final. A board-only game has no weekly score deadline in this view.

## Check the board clock before replaying football forecasts · December 31, 2026

A local folder can change after collection. When the selected board commit time is available, reject a board generation minute or forecast log minute later than that commit. Apply the log check before filtering rows or choosing a forecast. Dropping a later row could silently substitute an earlier forecast. Keep the previous verification evidence on failure. A future scheduled kickoff remains valid. Older folders without the commit clock retain their existing checks.

## Compare football inputs with the bytes collected from Git · December 31, 2026

A weekly final or a forecast exclusion can change without a new timestamp. Record SHA-256 checksums from the Git reads in the private revisions file. Check the bytes passed to each parser and compare the archive file list before counting duplicate IDs. Refuse the whole review on a mismatch so a removed exclusion or duplicate cannot restore a grade. Keep the independent frozen roster checks. The checksums detect accidental changes while the original revisions file is intact. They cannot authenticate a replacement folder. Older folders without this metadata retain their existing validation.

## Preserve weekly coverage evidence on replay · January 1, 2027

A folder containing only indexed files cannot distinguish an excluded file from a missing week. Store both leagues’ numeric filenames in private revision metadata. Keep leading zeros and recompute gaps from the original index and filenames. Do not fetch excluded contents. Reject conflicting lists so a replay cannot silently replace the recorded warnings.

Apply the weekly file clock rule to ratings and the NFL injury report from the same commit. Compare UTC seconds because Git records whole seconds. Retain full precision for the displayed source times. Older folders can only use the evidence they contain.

## Compare weekly file warnings independently of games · January 1, 2027

A week can change from a gap to an excluded file without adding a single game. Compare the warnings recorded in each private review. Group numeric filenames by week while retaining leading zeros, count each week once and include empty NFL playoff rounds in the index range. Only call a week a gap between two indexed weeks.

Recompute gaps before displaying imported evidence. Reject contradictory or malformed lists and clear the prior comparison on failure. If an older review lacks both lists, keep the event comparison available. No excluded file supplies teams, scores or forecast evidence.

## Compare scheduled starts with the football ratings clock · January 1, 2027

A board refresh can leave the ratings unchanged. Show games scheduled at or after the rating timestamp and strictly before the build. This is a timing check. Neither source timestamps nor week numbers establish which plays contributed to a rating.

Use one weekly event ID per row, even when both teams are selected. Keep simultaneous meetings separate and omit unresolved team mappings. Require agreement between the verified weekly score and the mapped outcome before showing points. Recheck the exact kickoff, teams and weekly evidence before opening a result dialog. Keep these checks separate from forecasts, ranking order and notebook grading.

## Compare forecast checks while waiting for a weekly score · January 1, 2027

A live log or freeze warning can change independently of a weekly score. Compare the two saved checks only for identical event IDs, weeks, ordered team codes and exact kickoffs at or before both builds. Exclude games with a weekly final in either review, including a withdrawn final.

Validate each review against its own archive evidence. A missing check in an older file cannot establish a change. If a supplied list is inconsistent, suppress the forecast comparison while retaining independently valid weekly evidence. Never use imported labels for grading, proof of publication or cohort selection.

## Keep placeholder keys out of college team mappings · January 1, 2027

Use the same missing-key rule for college kickoff checks, preflight counts, team lookup and local mapping comparisons. Recognize TBA and TBD variants regardless of case or surrounding whitespace. Preserve real key spelling exactly. Continue to reject inconsistent explicit TBD opponent records before processing keys.

A restored key alone cannot identify a school change. Keep raw key edits visible in revision checks so an unchanged file timestamp cannot hide an edit. Count a game missing both keys once. Keep its weekly result evidence separate from team history and personal grading.

## Follow a weekly ID when its kickoff disappears · January 1, 2027

An unscored listing with a removed time can leave the seven-day schedule without losing its event ID. Alert across the full season when the earlier weekly record has a kickoff and the current one has none. Keep week moves, missing IDs, previous board warnings and result checks separate. These counts can overlap.

Use the ID to find the current listing even if teams changed. Show the earlier time only for comparison in the private review. Never copy it to the current schedule or use it to set a score deadline. Keep command output limited to week pairs and counts.

## Compare both kickoff times for a retained weekly ID · January 1, 2027

A kickoff change can move a listing out of the next seven days or move a score check into the future. Keep the warning even if both sources now agree and the weekly file advanced. Count the ID once for this warning even if the week or teams also changed. Use the current week’s file generation time to distinguish changes observed before either time, from the earlier time until the later one, and at or after both. That clock cannot establish the first publication time of an edit.

Require the current week and kickoff to match the weekly index. Check changed and removed times together against the original week’s listing and move totals. Only the current schedule sets deadlines. Earlier evidence cannot supply a result, match a forecast to a different game or revise the frozen cohort.

## Explain newly verified weekly scores · January 1, 2027

Keep the earlier week and file timestamp with each verified addition in the private comparison. Use the ID to read the score from the current verified weekly index. Do not carry forward a score or assume that notebook team mapping succeeded. File timing and agreement with the original archive answer separate questions. Neither establishes eligibility to grade a forecast.

Reject verification metadata supplied in the input revision file. Withhold the detail table if its rows cannot account for the verified totals by current week and file timing. Keep the command output aggregate only.

## Review disappeared weekly IDs without transferring scores · January 1, 2027

Compare complete weekly indexes before identifying a disappearance. A retained ID that moves between weeks stays in the move count. For missing IDs, retain only the prior schedule keys, week and whether a score was present. Check current board membership separately from other weekly IDs with the same ordered codes and kickoff. A change of ID can coincide with a different event or an unresolved mapping. Never use these comparisons to assign results, start score reminders or alter forecast eligibility.

The weekly change alert already counts weeks with missing IDs. Keep that alert and add aggregate detail without another alert for the same loss. Reviews collected without earlier listing details retain the original counts.

## Preserve forecast evidence while a weekly final awaits confirmation · January 1, 2027

A weekly final ends the wait for a weekly score. It can still disagree with the original archive. Keep the pregame check visible for a unique original entry with matching event ID, ordered teams and kickoff. Record only a fixed diagnostic label. A verified score ends the diagnostic and leaves the existing grading and exclusion rules in control.

Keep separate optional fields for missing scores and unverified finals so older reviews retain their original meaning. Validate each supplied set against its weekly status. Compare checks across a score arrival or withdrawal only for the same elapsed listing. A change in score status alone cannot establish a change in the pregame record.

## Keep score checks inside the weekly refresh window · January 1, 2027

For each later group of kickoffs, the schedule minimum is the last kickoff minus 24 elapsed hours. A same-week score reminder strictly after that minimum and before the first kickoff raises the generation time needed to cover both tasks. Show the first such reminder and the latest required time. A check exactly at the minimum is already covered by the timing rule. A check exactly at the first kickoff requires a separate review because the schedule file must arrive earlier.

Keep these notes alongside the original deadlines. They add no alerts, change no scores and never extend a schedule deadline. Use the validated weekly reminders only. The board has no weekly score assignment.

## Compare board and weekly timestamps for unverified finals · January 1, 2027

Use the selected board commit, scheduled kickoff and weekly file update to triage existing result gaps. A board commit at kickoff cannot establish a score for that matchup. A commit after kickoff but earlier than the weekly update may omit later evidence. Even a newer commit can contain an older archive. Do not infer file edits, publication order or verification from these times.

Keep disagreement counts limited to complete recorded scores on the same matchup. Leave reconstructed entries, ambiguous identities and other missing corroboration in the archive review group. Use the build clock throughout, omit the comparison without commit evidence and keep the six-hour reminders and alert counts independent.

## Compare disputed kickoffs without grading · January 1, 2027

A shared event ID and matching opponents can still refer to different starts. Compare the recorded freeze with both kickoffs only for a unique original archive entry with an elapsed start, a complete valid score and identical ordered team codes. Keep flagged minutes separate and treat unreadable times as unavailable. Count equality as late for that listing.

Keep only the timing category in the private result gap. A freeze before both starts cannot establish publication, validate the prediction or resolve which schedule is correct. Require the existing exact agreement for grading.

## Split tight schedule windows by available time · January 1, 2027

The earlier fallback always separated the first kickoff. That leaves little time for the second update when the next game starts soon afterward. For each later refresh window, consider every split between distinct kickoff times in chronological order. A group needs a file generated no earlier than its last kickoff minus 24 elapsed hours and collected strictly before its first kickoff. Measure remaining time from the later of the generation minimum and the review clock. Maximize the smaller of the two durations and break ties in favor of the later second deadline.

Apply this calculation independently to each file. Keep the single-update option and all score reminders. A weekly check at the first deadline can use the second update, while a check at the second deadline needs another review. Schedule windows describe timing only. File availability, score agreement and forecast eligibility require independent checks.

## Keep board data freshness distinct from Git commit freshness · January 2, 2027

Use `audit.boardDataGeneratedAt` for the selected forecast snapshot and retain `audit.boardCommittedAt` for the Git tree. Board commits can advance for market-line or availability files without changing forecast data. Score reminders display and filter both clocks with identical kickoff and six-hour boundaries. Missing data timing remains unavailable. Neither clock can verify a score or change the 67-game cohort, exclusions, adverse results or grading.

The browser also rejects a snapshot timestamp after the build or after its board commit, and rejects missing or malformed build and commit clocks when those fields are required. Those impossible or incomplete relationships are invalid provenance, not a late forecast, so the row remains searchable under **Timing unavailable**.

Private command output now prints the same board data snapshot clock before board-commit timing. This keeps terminal coverage checks and browser reminders on one provenance vocabulary without treating either timestamp as score evidence.

Give the Board data timing select its own accessible help text. The control must explain the snapshot-versus-commit distinction without implying a result, publication proof or grading change.

## Keep browser snapshot clocks tied to the normalized board · January 2, 2027

The browser reminder must compare `audit.boardDataGeneratedAt` with the league's normalized `generated` clock before displaying a freshness category. Server validation already requires these values to match, but a portable review can be edited or partially copied before it reaches the browser. A mismatch is incomplete provenance and stays **Timing unavailable**. This check is descriptive only and cannot verify a result, change a forecast, or alter the 67-game cohort, exclusions, adverse results or grading.

## Keep commit timing dependent on valid snapshot provenance · January 2, 2027

The browser must not show a trustworthy board-commit timing category when the adjacent forecast snapshot clock is malformed, later than the normalized board build, later than the recorded commit, or different from the normalized board timestamp. The commit clock remains useful context only after the snapshot relationship passes the same fail-closed checks used by the snapshot timing control. This prevents an impossible snapshot from appearing acceptable merely because its later commit timestamp is parseable. No result, forecast, cohort entry, exclusion, adverse result or grading rule changes.

## Separate archive kickoff and team identity conflict counts · January 2, 2027

Private coverage output now keeps archive identity conflicts aggregate-only while distinguishing kickoff-only conflicts from team-code or order conflicts. This makes schedule reconciliation actionable without printing event IDs, team names or scores, and it does not verify a result or change grading.

## Label review commit timing for assistive technology · January 2, 2027

The score-reminder **Review commit timing** control now references dedicated help text explaining that the commit clock may be later than the forecast snapshot and cannot verify a score or change grading. This keeps the commit-versus-snapshot distinction available to keyboard and screen-reader users without changing timing categories or evidence rules.

## Treat explicit null snapshot clocks as invalid provenance · January 2, 2027

Keep compatibility for older reviews that omit `audit.boardDataGeneratedAt`, but fail closed when a review explicitly includes that field with a null value. A present-but-null snapshot clock is malformed provenance, not evidence that the commit clock can stand alone. This preserves the descriptive-only timing rule and does not alter grading, results or the prospective cohort.

## Associate archive-status filters with verification guidance · January 2, 2027

Give archive-status controls in score reminders, result gaps and audit comparisons dedicated help text through `aria-describedby`. The text states that archive status compares the original archive with the weekly matchup and that an archive score alone cannot verify a final or change grading. This makes the existing evidence boundary available to assistive technology without changing filters or results.

## Keep weekly finals separate from result promotion · January 2, 2027

When a later weekly CFB source can be reconciled to the original archive, require exact event identity, ordered teams, kickoff and score agreement before treating the source as corroborated. The January 2 Week 20 check found exact agreement for all 39 reported finals, but this source check remains separate from result promotion: do not substitute source bytes into the research build, alter forecast grading, or append a result to the prospective cohort without the normal review pipeline.

## Retain forecast evidence across the six-hour reminder · January 1, 2027

Use the weekly inventory, archive status and validated forecast labels from the same build. Limit this view to games already in their first six hours when the review was built. A device clock can move a listing between lists but cannot create a forecast check, record an overdue result, update an exclusion or change a grade. Withhold inconsistent labels without breaking the score search. Count unknown archive status separately from known missing scores.

Keep independent filters for each list. Preserve selected labels with zero matches when games move. Offer an exact ID shortcut only for indexed listings and change the destination filters only on explicit navigation. Recheck the clock on activation so a clock correction cannot open a stale link.

## Expose review commit timing in score reminders · January 1, 2027

Score reminders now retain the board commit timing relative to kickoff and the six-hour check. A commit before kickoff, exactly at kickoff, after kickoff but before the check, and at or after the check are separate states because each may carry different freshness evidence while the weekly result is still missing. Keep this as a filter and a row label, fail closed when the timestamp is absent, and never use it to verify a score, alter a forecast, or change a grade.
