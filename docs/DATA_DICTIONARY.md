# Postseason v1

teams.csv maps globally unique archive codes to league and display name. playoffs-v1.csv uses league prefix and two digits as immutable event ID. Date is the Eastern calendar date, round runs from 1 to 4. a and b indicate display order, never home advantage. pa and pb are final points including overtime. No ties in this bracket.

For team T, include games involving T strictly earlier than the selected date. Scored and allowed are arithmetic means over those games. Margin averages scored minus allowed before rounding to one decimal. No earlier observation means unavailable. Team statistics use all rounds. No adjustment for strength, home field, possession count or playoff selection. The bracket itself reveals advancement, so this is retrospective research only.

## Season review

Football raw and opponent-adjusted EPA values are expected points per eligible play. Net is adjusted offense less adjusted EPA allowed. Aggregates can differ by 0.001 after source rounding. League rank uses source precision. The NFL fit filters extreme win probabilities. College uses score and period filters. Success uses upstream labels. Weekly injury counts count entries dated in the preceding seven days of a recent report. No confirmed lineup inference. Wind is suppressed for board snapshots older than six hours.

Basketball offense and defense use points per 100 estimated possessions. Net is the difference between adjusted ratings. Equal displayed net ratings share rank. Pace is possessions per game. Five-player workload is computed among reported positive-minute appearances, by total minutes. Compare the average of five individual season minute averages with their last five appearance averages. Missing appearances and rotation changes limit interpretation.

Matchup percentiles count teams below a value plus half those tied, divided by the rated pool. Research lab filters Eastern dates and combined points, then takes the most recent selected games. Leaving one observation out at a time measures influence, not prediction uncertainty. Historical logs use season identity mappings and exclude unsupported opponents. Current ratings are never presented as historical features for the selected lab date.

## Notebook and manual probability calculator

Backup format pes-notes-1 stores league, season and event IDs, matchup labels, original start time, the self-reported second team's win chance from 0 to 100, entry time and free text. Entries without an original timestamp cannot earn a score. Imports preserve existing keys and treat file content as untrusted. Calendar changes, ties and late estimates stay outside the mean squared probability error. Football scores require schedule and archive agreement. Basketball scores require an exact scheduled game, date and two matching team logs in that snapshot. The basketball schedule is a rolling window, so older records may be ungraded. No entries are used for model calibration. Browser time and imported records can be edited.

For two complementary outcomes, decimal price d implies 1/d. Positive American price x implies 100/(100+x). Negative price x implies |x|/(100+|x|). Sum the implied probabilities and subtract 1 for overround. Divide each implied probability by the sum to remove the margin proportionally. This assumption does not estimate asymmetric shading. Restrict inputs to the two outcomes of the same event and horizon with no draw or push.

## Schedule reconciliation

The seven-day interval starts strictly after the build instant and includes the endpoint 168 hours later. Compare timed weekly games without scores to displayed games by event ID. Count weekly events absent from the timed board separately from entries withheld after failed checks. Board-only games have no corroborating weekly record and never enter the weekly denominator. An empty weekly window cannot establish complete coverage. Report undated inputs separately.

When a board-only card shares its kickoff and both ordered team codes with weekly listings, `audit.idOverlaps` groups their distinct IDs by UTC instant and exact codes. The optional field covers all future board cards, including later kickoffs. A weekly ID can be hidden, schedule only or already matched to its own board card. Missing or unresolved codes cannot form groups. Matching codes alone do not confirm team identity.

The build recomputes groups from the weekly index and visible board cards. Coverage reports group counts and separate ID counts inside and beyond seven days. Each ID counts once per source, regardless of how many other IDs share that start. These counts never replace the weekly denominator or supply a result.

Across the weekly season, flag unscored events at least six hours past kickoff. This operational threshold detects possible delays, not finality. The page does not grade a delayed game or assume a score. Weekly files and the board have separate 24-hour age warnings. Start labels update locally every 30 seconds and on visibility changes. The coverage window remains anchored to the build, even if the file is reopened later.

## Weekly comparison v1

Private football snapshots include weeklyV1 rows ordered by event ID. Each row contains ID, week, away code, home code, UTC kickoff or null, and result state. A null result means no weekly score. The string "unverified" withholds the score. Only verified results carry the two integer scores in away/home order. The comparison checks score revisions only when both records have verified results and unchanged side codes. It counts each changed event once and can show multiple reasons. Changes between two unverified scores are invisible. Board-only entries, source-only timestamp changes and forecast revisions are outside the changed-event count.

## Later weekly file ages across reviews

Count every timed current weekly listing strictly beyond 168 hours from the current build. Exclude unresolved teams first, then missing or revised earlier matchups, then pairs lacking update times. Match on event ID, week, ordered teams and exact kickoff. The later cutoff places the same kickoff beyond both windows. No board card or frozen forecast is required.

Use the difference between each build time and its weekly file time. Exactly 24 hours qualifies as recent. Both ages determine the transition, while the two update times alone determine Newer, Same or Older. Currently over 24 hours combines new and persistent warnings. Count each affected week once across matched games. These comparisons add no stored fields and do not change listing or result counts.

When both reviews have valid board details, a gain means a later weekly matchup changed from withheld or without an upcoming entry to matched. A loss is the reverse. Other status change covers transitions between withheld and no upcoming entry. Stable labels describe status only. Two withheld entries can have different reasons. Window entrants show the earlier board status separately and never contribute to these counts.

## Seven-day source ages

The private football review lists one row for each timed weekly start in the build window plus each displayed board-only game in that window. Shown means the weekly game passed the board checks. Absent means its ID was missing from the upcoming timed board. Withheld means its ID was present but the matchup failed validation. Board-only games have no weekly timestamp and stay outside the weekly age count. The table uses weekly team codes where available and board names for board-only games.

Count games by the age of their own weekly file. Multiple games can share an update time. Only ages strictly greater than 24 hours trigger a warning. Use the later of the build and device clocks. The board update has its own warning. Passing kickoff changes a label without moving the window or inferring a result.

## Football context freshness

Wind uses the board update as a proxy for freshness. The weather provider's forecast issue time is unavailable. Hide wind after six hours. Hide NFL injury counts after 24 hours from the injury report or when kickoff is at least seven days after that report. An observed count of zero differs from a missing team, shown with dashes. No table appears if both teams are missing. Counts cannot confirm participation.

Both pregame displays expire at scheduled kickoff. The page checks every 30 seconds, when Game context opens, when visibility changes and on page restoration. Background tabs may throttle timers. The later of device time and build time drives the check. No new observations are fetched.

## Football board team labels

Resolve each team code to a single rated team using the weekly mappings. The board label must match that team exactly or include it as a complete name followed by a space and a suffix such as a mascot. If another known team matches more of the label at a word boundary, withhold the card. Compare against all rated names and weekly team keys, including keys outside the ratings. A label cannot supply a replacement identity.

A missing, nontext or irregularly spaced label fails the same check. The exclusion reason is `Board team name differs`. Keep the weekly start in its original coverage window and block a schedule-only fallback for that ID. A rejected board-only game stays outside the weekly denominator.

## Schedule-only listings

The private Matchups list combines board games with a separate weeklyListings collection in kickoff order. A weekly start qualifies only within the seven-day window, without a score, with unique team mappings to two different rated teams and with no corresponding event ID anywhere on the board. Even an elapsed or undated board entry blocks the fallback. College games require both weekly team keys.

The weekly update time controls the 24-hour warning. The board match count excludes these listings. Absent in the source audit means absent from the upcoming timed board, so an absent row may still be visible in Matchups. Conflicts and ambiguous pairings remain outside the fallback. The weekly listing does not supply a forecast, availability, weather, a notebook estimate or a grade.

## Missing starts in the seven-day review

Every timed weekly start in the window belongs to exactly one group. It either matches the board, appears as schedule only or is unavailable in Matchups. The build checks that these groups sum to the weekly count. Board-only games and undated weekly entries remain outside that denominator.

Each start has a reason and a hidden flag. Withheld starts failed timing, side order or team validation. An absent start can appear as schedule only, or remain unavailable because its board ID occurs on an elapsed or untimed entry, a weekly team key is missing, or a code cannot map uniquely to a distinct rated team. The missing-start filter selects unavailable weekly games and retains their original clock labels.

## Archive availability in private football reviews

The archive field in forward.audit and audit.gaps contains a label only. No entry means no archive game with that event ID. Repeated college identities and reconstructed entries take precedence over score checks. The remaining rows require matching kickoff instants and ordered team codes. Unresolved team codes means those fields agree but a code is missing, blank, a placeholder (TBD or TBA), or indistinguishable from the other side after trimming and ignoring case. Codes must be strings of at most 40 characters. This label concerns the schedule codes, independent of the college team keys used to map names. The weekly final remains in the denominator and its score stays hidden. Results unavailable means a missing or malformed results collection. No score means neither side has a score in that collection. One missing value is incomplete. Score recorded requires two whole numbers from 0 through 150, including zero. Archive checks use the exact decimal value. For example, `17.0` and `1.7e1` qualify, while `17.00000000000000001` is an invalid score. It says nothing about agreement with the weekly file. The primary reason and verification fields still control exclusions and grades.

## Personal result review

The private football notebookChecks object is keyed by weekly event ID for games outside outcomes. Each entry holds the scheduled time, ordered team names when resolved, weekly generation time, missing-result reason, six-hour delay flag and archive status. It contains no score values. An estimate with neither lookup entry has no weekly listing in this snapshot. Basketball retains its rolling coverage and existing result checks. The notebook backup format is unchanged.

## Numbered notebook files

A single pes-notes-1 file holds at most 5,000 entries and 10 MiB (10,485,760 bytes). Larger new exports use the same entry format with a bundle object on every file. Its id is a random 32-character lowercase hexadecimal string. The one-based part number must be unique within the set. The total field counts files and count counts all entries. All files must agree on id, total and count, with no duplicate notebook key across parts. No saved lab filters are included.

## Football weekly file inventory

The private audit.inventory object contains the indexed weeks, unlisted numeric filename stems, internal numbering gaps, next timed kickoff after the build and latest timed kickoff in the index. Missing times remain unknown. For each week, verified games (including ties), unverified weekly finals and games without scores sum to the indexed game count. Overdue is the subset of games without scores at least six hours after kickoff. An unknown start cannot be overdue. The review button count is the sum of overdue games and unverified weekly finals. Verification here concerns result agreement and does not imply a forecast earned a grade.

## Comparing weekly coverage

The private comparison derives each week from its validated weeklyV1 event IDs. A week is added or missing when only one snapshot lists any games in that week. Moves count at both ends in the week table and once in the event list. A previously verified event contributes to the loss count if the current file has no listing, no score or an unverified score for its ID. Verified ties count as verified results here, independent of binary forecast grading.

When both reviews include the weekly inventory, an earlier file generation time in the newer snapshot triggers a separate warning for that week. Display both times in UTC. A clock change alone never creates an event change. Generation time does not establish when a final was observed.

The delay table includes an ID if either build was at least six hours past its timed kickoff with no weekly score. An unverified score is separate from a missing score. Crossed six hours requires the same teams, order, week and kickoff, missing scores in both reviews and a delay flag only in the newer review. Compare weekly timestamps only for the same week with both inventories present. Delay flags alone leave the changed event count unchanged.

## Football team history

Each history row contains kickoff, opponent, points for and points against. Only an archive-confirmed weekly final with two resolved weekly keys and unique, distinct rated teams supplies rows. A verified tie contributes a zero margin.

The private audit.gaps rows carry a pair of rated team names in weekly order, or null when either team cannot be resolved uniquely. This replaces unverifiedStarts. Mapped gaps appear once per team, with unverified finals and overdue starts counted separately. Unmapped games stay in the league list. Adding team counts double counts mapped games and misses unmapped games. Recent results counts exclusions across the snapshot. Research lab counts through the inclusive Eastern date before score and sample filters. The date restricts game starts and does not reconstruct information available on that date.

## Archive comparison for unresolved games

The denominator includes games that are overdue or have an unverified final in both private reviews. The event ID, week, kickoff and ordered team codes must match. Both codes must be present and distinct. A change between the two unresolved states is eligible. Missing listings, new delays without a prior unresolved state and verified results remain outside this comparison.

The private notebookChecks index supplies the archive label by weekly event ID. Now recorded means the label became Score recorded. No longer recorded means it moved away from Score recorded, including when a matchup conflict prevents confirmation. Other status change covers remaining unequal labels. An unchanged label cannot reveal a score correction. The weekly timestamp column refers to the weekly file, not the time of an archive edit.

## Weekly games without a kickoff time

A true timeTbd flag takes precedence over start. The flag must be boolean and is required for college football. In the NFL adapter an explicit gametime string of TBD or TBA also withholds the kickoff, ignoring case and surrounding whitespace. Without a pending indicator, start must parse with a UTC offset. The compiler rejects a reported final without a timed kickoff.

For a timed NFL game, convert the offset-aware start to America/New_York. When supplied, `gameday` must match its Eastern date (YYYY-MM-DD) and `gametime` its Eastern minute (HH:MM). Check each field independently. Missing fields add no constraint. Malformed, null or contradictory fields stop the review before a score can qualify. The exact UTC instant retains its original precision for matching and deadlines. The college adapter does not use these NFL fields.

A null weeklyV1 kickoff contributes to undated and missing, once per event ID. It contributes neither to seven-day coverage nor overdue games. The review shows weekly file time and age, team codes and either the mapped pair or the mapping failure. Board rows without times remain a separate count. Filtering this view does not change the season totals.

## Later football listings

Select weeklyV1 entries with a timed kickoff strictly after audit.end and no result. The endpoint itself belongs to the seven-day window. Untimed entries remain in the separate pending list. Order by UTC kickoff, then event ID for simultaneous games. The Eastern date filter uses the kickoff, independent of the weekly file timestamp. Week and date filters intersect with case-insensitive substring matching on event ID, team codes and mapped names.

Membership stays fixed to the build clock. The device clock updates file age and marks elapsed starts without supplying a result. The later count measures indexed listings and does not establish schedule completeness or board agreement.

## Verified football meetings

A meeting is a row in the first team's football history with the second team as opponent. Points appear in selected team order regardless of venue. Include games on or before the Eastern cutoff with combined points at least the selected minimum. The schedule comparison uses the build date and zero minimum. Research lab uses its date and score controls. The per-team sample limit applies after filtering and only to the individual logs. Excluded finals and overdue games remain separate from both samples.

## Adjacent weekly listings

In a private football snapshot, adjacent.unmapped counts weekly events without two distinct, uniquely mapped, supported teams. adjacent.byGame covers mapped, timed, unscored events strictly after the build clock. Each team has before and after lists of event ID and opponent pairs for the closest distinct kickoff on each side. Equal-time candidates appear together in event ID order. An empty list means no qualifying start is indexed in that direction.

For each team, overlap counts other listings at the selected kickoff and undated counts mapped games without a time. Neither enters the chronological lists. The view reads kickoff and result status from weeklyV1 and update times from the weekly inventory. The index contains no scores. The page subtracts UTC kickoff times at microsecond precision and displays whole elapsed minutes, with a separate label for intervals shorter than a minute. The earlier game's evidence comes from its own weekly row, notebookChecks and, for an overdue score or unverified final, the matching audit gap. No saved note or forecast is required.

## Seven-day search fields

Each football audit.starts row includes its event ID. For a weekly start, away and home hold weekly codes. The interface uses notebookChecks for the same ID and kickoff to show a mapped pair when available. For a board-only row, away and home hold team names and codes holds the board abbreviations in that order. The football games list also carries codes for team searches.

Case-insensitive substring search covers each name, code and ID separately. Eastern kickoff date, board status and missing-from-Matchups filters intersect. A selected date without starts in the window returns zero rows. Filter counts describe starts in the table and never change schedule coverage or grade counts.

## Pending opponents and frozen weekly presence

A pending college opponent has name and abbreviation TBD and a null team key. The completed flag must be false and neither side may supply a score. A one-sided or two-sided placeholder counts as one unresolved event. Kickoff availability is independent. A timed listing remains in its schedule window, while an unknown kickoff remains in the untimed inventory.

In a frozen comparison, a transition between a null weeklyAt and a timestamp adds or removes a weekly listing. This count overlaps any status changes for that event. The event appears once in the change table. An updated timestamp alone does not change a disposition. A verified score requires a weekly report strictly after kickoff and a recorded archive score when the archive label is available.

## Frozen outcome

The private forward.audit outcome is Home win or Away win for a graded game, Tie for a confirmed draw and null otherwise. Unconfirmed is the display filter for null. Team order follows the frozen row with the away team first. Older comparisons may omit outcome. When present it must agree with the disposition and the verified weekly score for the original matchup.

## Weekly result gap identity

Each private audit.gaps row now includes id, the string event ID from weeklyV1 within the same league and season. A final row corresponds to an unverified weekly score. An overdue row corresponds to a null result at least six hours after scheduled kickoff at build time. Neither carries score values. The displayed age uses the weekly file timestamp and continues to update while the dialog is open.

## Frozen and weekly schedules

The frozen audit keeps its original away, home and time. The schedule view reads the corresponding weeklyV1 row by exact event ID. It checks the weekly file time against the inventory. A null weekly kickoff appears as pending. A missing row has no schedule to compare. The view reads no score values.

Weekly schedule revised means both snapshots classify the same frozen event as Schedule changed and the weekly team codes, order, week number or kickoff changed between them. A change in week number alone cannot disqualify a game that matches the frozen teams and kickoff. A file timestamp change alone does not count as a revision.

## Source update times between private reviews

Each football league supplies generated for the schedule board and ratedAt for team ratings. NFL reportTime is the injury file timestamp or null when the report is absent. An omitted field in an older review leaves the update order unknown. Each supplied time must be valid UTC and no later than its own file’s built time.

Compare the same source across files at microsecond precision. Board and injury report ages over 24 hours at the respective build are flagged separately. Ratings have no daily age threshold here. Source times alone do not affect event change counts, weekly coverage or grading.

## Shared seven-day board coverage

Both builds must place the kickoff strictly after their own build time and at or before their respective 168-hour endpoints. The denominator includes only weekly listings with the same event ID, week, ordered team codes and exact kickoff in both windows. Exclude board-only games and codes that are blank, identical, TBD or TBA after trimming and ignoring case. Matching between reviews still requires the exact codes.

A loss means a Shown game became Absent or Withheld. A gain is the reverse. A visible Absent game is schedule only. Changes in schedule-only visibility and exclusion reasons appear separately when neither file showed a board match. Each event contributes at most one row. The weekly change count is independent.

## College weekly listing changes

A board-only card is a timed college game with matched false, weeklyAt null and no event ID in that file’s weeklyV1 index. Compare its ordered codes and UTC kickoff with the other file’s weekly event for the same ID. Weekly confirmation means the weekly event appeared and all three fields match. Now board only means the weekly listing disappeared while the same matchup remains visible on the board.

A missing start, absent team code, placeholder or repeated team leaves identity unresolved. A different team, reversed order or unequal kickoff on a fully specified pair is a board conflict. Each transition counts once in the week containing the weekly listing. New listing means the earlier weekly index lacks the ID and there is no comparable earlier board-only card. It does not establish when a game was first scheduled.

## Changed events currently unverified

Count changed weekly IDs whose current weeklyV1 result is unverified, including new listings, changed schedules and lost verification. Exclude unchanged events, missing listings, overdue starts without a score and newly verified games. This subset adds nothing to the total number of changes.

The reason comes from the current final gap with the same ID, week, ordered teams, kickoff, report time and archive status. No entry means Archive entry missing. Results unavailable, No score and Incomplete score mean Archive score missing. A recorded or invalid score requires a Score conflict reason. Different kickoff or teams requires Kickoff or identity conflict. Ambiguous event identity and Reconstructed archive retain their own labels. A missing ID or unsupported pairing yields Reason unavailable.

## Weekly college team keys

Within one college schedule snapshot, an exact team key may appear only once at a confirmed UTC kickoff, across both sides and all indexed weeks. Check each side independently. Skip missing keys, placeholder keys (TBD or TBA ignoring case and surrounding spaces) and pending times. Compare all other keys exactly, without merging names or abbreviations. The check runs after weekly field validation and adds no keys to the output.

The private college audit can include `weeklyKeysV1`, one [event ID, status] row per weekly listing. The status is `present` for two supplied keys, `away`, `home` or `both` for the missing sides, or `pending` for a TBD opponent. This index omits the keys themselves. An absent index means availability is unknown. Reject incomplete or duplicate indexes and contradictions with reported missing sides, unresolved totals or resolved notebook matches.

Compare only shared IDs with unchanged week, distinct known team codes in the same order and identical known kickoff. A side becoming missing counts as a loss of availability. A side becoming present counts as a restoration. A game can have both changes, or a separate verification change, and contributes once to the changed event total.

For each comparable game, intersect the missing sides in the two reviews. A nonempty intersection contributes one row to the persistent keys table, even if the other side changed. A switch between single sides has no intersection. Persistence alone contributes zero weekly changes. Compare timestamps from the matched week separately. A missing timestamp leaves the direction unknown.

The persistent key table classifies each current listing at build time. A score is verified or an unverified final. Without a score, classify the file by the build clock relative to scheduled kickoff (before kickoff, first six hours, or overdue at six hours). Link a reason only through the current validated gap ID. For a final require the expected archive reason. For an overdue game require the missing score reason to match the weekly timestamp relative to kickoff. Display no score values.

## Weekly verification changes

Earlier verified IDs plus gains minus losses equals current verified IDs. Each ID counts once. Both scores in a verified tie may be zero. A score correction with both files verified leaves these counts unchanged.

- A gain is a currently verified weekly ID that lacked a verified result in the earlier index. No earlier listing, a revised listing and unresolved teams each have their own label. Only unchanged matchups with distinct, known team codes distinguish a previously unverified final from no score.
- A loss is a previously verified ID whose listing disappeared, whose score was withdrawn or whose final is now unverified.
- A verified score change requires matching week, ordered teams and exact kickoff. If codes agree but the matchup cannot be confirmed, differing scores are flagged separately. Never compare scores across different team codes.

Archive week choices are subsets of the current unverified finals in each comparison table. Require an identified gap with archive status No entry, reason Archive entry missing and a recognized archiveWeek value. The changed events table covers both football leagues. Persistent team keys covers comparable college listings only. Unknown metadata contributes to the broader reason count without implying a missing week. Overdue scores cannot enter these subsets.

The verification filter intersects the week, listing and current reason filters. Option counts cover the whole comparison. The visible row count reflects all selected filters.

## Earlier timing for verified results

The three No score filters partition Verified after no score. An unchanged ID, week, distinct ordered team codes and exact kickoff are required. The earlier weekly result must be null and the current result verified. Each qualifying event contributes once to the parent count.

- Before kickoff means the earlier build preceded the scheduled start.
- First six hours includes kickoff and ends immediately before six elapsed hours.
- Overdue begins exactly six hours after scheduled kickoff.

Compare UTC instants at microsecond precision. Show the earlier weekly inventory timestamp against the same boundaries when present. An unavailable file time leaves the review classification intact.

The frozen audit retains its existing Pending status through the scheduled instant. For an unchanged matchup without a score in both files, a later Unverified status can indicate that scheduled kickoff passed. A score can also become overdue while the status stays Unverified. Neither comparison changes a grade or implies a final.

## Weekly file timing for overdue scores

For each non-final result gap, compare updated with time at UTC microsecond precision. Before kickoff, At kickoff and After kickoff partition overdue games. First six hours for a weekly file means strictly after kickoff and strictly before six hours. The remaining post-kickoff files start at six hours inclusive. The earlier review clock still includes kickoff in its first six hours. Filter counts cover the league before any search or week selection.

## Still overdue across two reviews

Both builds must be at least six hours past scheduled kickoff with no weekly score. Match by event ID, week, exact kickoff and distinct ordered team codes. Compare the corresponding weekly timestamps at microsecond precision. Newer, Same, Older and Time unknown partition Still overdue. A missing inventory in either review yields Time unknown. Each game appears once in the table even though the parent filter includes all four groups.

The overdue table uses checked archive labels for Crossed six hours, Still overdue and Score withdrawn. Only Still overdue has an earlier overdue gap. Match archive checks against the weekly ID, kickoff, overdue flag, update time and gap evidence in the corresponding review. A missing check supplies no filter value. The archive filter counts eligible current games before applying reason, timing or exact ID filters. A recorded score cannot supply a missing weekly final.

## Withdrawn weekly scores

An unchanged listing with a previous final and a currently overdue score counts once under Score withdrawn. Its current update time and archive check contribute to the respective filter counts. An earlier verified score has its own subgroup. For an earlier unverified final, show its archive label and use only the reason validated against that label and identified gap. Missing or inconsistent reasons fall under Reason unavailable. These rows do not count as persistent delays.

## Late unverified weekly finals

An earlier overdue listing with no weekly score and a current unverified final qualifies only when the ID, week, distinct ordered teams and known kickoff match. Group these rows by the checked current exclusion reason. The earlier archive label comes from the earlier review alone. A missing earlier check yields Status unavailable. An unidentified current gap or inconsistent reason yields Reason unavailable. Neither fallback implies a missing score in the archive. The late final leaves current overdue counts and stays outside verified results.

## Changes without a newer weekly timestamp

Compare the same week in both inventories at UTC microsecond precision. A matching or earlier timestamp triggers a warning only for an observable change in membership, ordered teams, kickoff, final availability or two verified scores. Missing inventory or an absent week gives no comparable timestamp. An older timestamp alone remains a separate week-level warning.

Count a moved ID once across the season. Each shared week can contribute one warning for that ID. A move between files with different warning types can appear in both filter counts. Combining week and timestamp filters requires the warning on the selected week.

## Frozen IDs in weekly changes

Count each changed weekly ID once if it belongs to the validated frozen roster in the current review. The current listing determines the filter group. Exact matchup requires the original ordered team codes and scheduled kickoff. The week number can change. A different team, reversed order or changed or pending kickoff gives Revised matchup. An absent weekly ID gives No current listing, even when the board has a card.

Each row compares the earlier and current listings separately against the same original matchup. The status and reason come from the current frozen audit. These filters cover changed weekly IDs only. A clock transition alone does not enter this comparison.

## Frozen comparison filters

All grade changes includes New grade, Grade withdrawn and Winner reversed. Each changed ID has one primary change type. The visible count uses all changed games as its denominator. The summary uses the complete frozen cohort. A grade withdrawn and a new grade can offset one another in the total graded count.

Search matches literal text from the event ID, change type, frozen and weekly team codes, status, reason, archive label and validated outcome in either review. Matching ignores case and surrounding spaces. Event followed by a space and an ID requires the full ID. Raw scores and rendered markup are excluded from the search fields.

## Frozen games moved between weekly files

Count each frozen ID once when both weekly listings match the original kickoff and ordered, resolved team codes but the week numbers differ. This group overlaps the grade totals. Same-week corrections and warnings exclude these moves. Only two verified results can establish a score correction. A changed tie stays excluded.

Compare the current weekly timestamp separately with the earlier event’s timestamp and the destination week’s earlier inventory timestamp, at microsecond precision. Flag either comparison that stayed equal or went backward. A week absent from the earlier inventory differs from an earlier review with no inventory. Neither supplies a timestamp.

## Previously overdue frozen games

Membership uses the earlier frozen audit after matching the two original rosters and checking each review against its own weekly index. A game must have been listed under its original event ID with the original ordered teams and kickoff, without a weekly final at least six hours after that kickoff. The device clock has no effect. The denominator includes unchanged games.

Each member appears once under New grade, Excluded tie, Schedule changed, Weekly listing missing, Unverified final or Still overdue. A changed matchup takes precedence over any score on the revised listing. Timestamp direction requires the same week, known ordered teams and kickoff. A move between weeks can still retain the original matchup. Archive labels refer to the frozen game. Status unavailable means the earlier review omitted that field. These counts overlap the main change table and never alter grading.

## Notebook timestamp precision

The pes-notes-1 format is unchanged. The importer checks edited, start and forecastAt when supplied. It requires edited. Use a four-digit calendar year, month and day, T, hours and minutes, optional seconds with up to nine fractional digits, and Z or a signed HH:MM offset. Calendar rollovers and zone-free values are invalid. Original timestamp strings remain in storage and exports.

Compare instants as fixed-width UTC strings with nine fractional digits. Padding for comparison adds no evidence about device precision. A personal estimate must precede its saved start and the entire instant must match the result kickoff. Equivalent offsets compare equal. An edit timestamp alone cannot cause a backup conflict or redate an estimate.

## Source ages and score reminders

Age labels use the later of the device clock and the review build time. Wind expires strictly after six hours. Schedule, board, weekly file and injury report warnings begin strictly after 24 hours. Hide NFL injury counts when kickoff is at least 168 elapsed hours after the report. Kickoff itself still ends pregame context.

A reminder uses a timed weeklyV1 row with a null result. Its check time is scheduled kickoff plus six elapsed hours. Include the row when build time < check time ≤ device time. The earliest future check supplies the next reminder. Rows at or before the build cutoff belong to the existing overdue count. Unknown kickoffs, unverified finals, verified scores and board-only games cannot generate reminders. No reminder is stored in audit.gaps or used to grade a forecast.

## Weekly starts outside the original window

The coverage window expires when the later of device time and build time reaches audit.end. Its original membership and match counts remain fixed. For each weeklyV1 row with a null result and a known kickoff strictly after audit.end, classify the start using that same clock. A kickoff at or before the clock has passed. A future kickoff at most 168 hours away is within seven days. All others are farther away.

The alert counts the within-seven-days group before filtering. Unmapped teams remain eligible. Board-only games, undated rows and reported scores cannot enter the alert. The later games table keeps all eligible later starts as its denominator. No new coverage, cancellation, result or forecast is inferred.

## Weekly games entering seven-day coverage

Use the current audit’s weekly rows, which start strictly after its build time and at or before its endpoint. Count only kickoffs strictly after the earlier endpoint with the same weekly event ID, week, ordered team codes and exact kickoff in both files. Apply the same team exclusions as for shared coverage. Both audits must support event IDs. The windows may be disjoint.

A Shown row is a board match. An Absent row is schedule only when visible, or absent and hidden otherwise. A Withheld row failed a board check. Unavailable in Matchups groups the last two hidden categories without adding a second row. Weekly file ages use each file’s own review build time. Exactly 24 hours is within the limit. When the weekly inventory timestamp is missing, show the time as unavailable.

## Earlier scheduled starts at the newer build

Begin with every validated weekly row in the earlier seven-day audit whose original kickoff is at or before the current build. Include schedule-only and hidden games. Exclude board-only cards and undated games. Membership depends on the two build clocks. Opening a file later cannot change the sample.

Match each earlier event ID once to the current weekly index. Check listing includes a missing ID, a change in week, ordered team codes or exact kickoff, or unresolved team identity. These rows cannot inherit results. The other three groups are verified results including ties, unverified finals and no weekly score. The last group divides at exactly six hours after the original kickoff. A recorded archive score alone does not establish a verified result.

The four groups sum to all eligible earlier starts. They can overlap other weekly comparison panels and must not be added to weekly change counts or frozen grades.

## Earlier college board-only starts

Use all validated college board-only cards from the earlier review whose original scheduled kickoff is at or before the newer build. Include cards beyond the earlier seven-day audit. Count each event ID once. Board IDs follow the builder’s limit of 1 to 40 uppercase letters, digits or underscores. No earlier week number or weekly file time is available for these cards.

An exact weekly match requires the same ID, known and distinct ordered team codes and identical kickoff. Only these rows show weekly result evidence and the later weekly file time relative to kickoff. Missing scores become overdue at six hours. Verified ties remain outside binary grading. A missing weekly listing, unresolved identity or board conflict contributes only to No exact match. A later board card with the same ID can supply schedule context only. This comparison adds no games to the earlier weekly denominator.

## Upcoming board-only changes

Both reviews need validated boards. Compare the union of timed college board-only IDs across the full boards. Exclude IDs listed in either weekly index. If the earlier kickoff is at or before the newer build, the game belongs to earlier board-only starts even if its current kickoff is later.

Count each changed ID once. A card appearing on just one side is added or missing. For shared IDs compare ordered team codes and exact kickoff instants. All revisions combines team changes, kickoff changes and changes to both. Flag unresolved identities. The timestamp comparison uses board generation times, independent of build times. No row contributes to weekly changes or result verification.

## Comparison lookup

Match the full event ID as text, preserving leading zeros and ignoring ASCII letter case, surrounding whitespace and an optional “Event ” prefix. Search weekly changes, board coverage changes, window entries, upcoming board-only changes, earlier weekly and board-only starts, archive changes, archive week coverage, persistent archive conflicts, persistent team keys and overdue games. Hidden matches are a subset of matching tables. These counts describe where to look. A shared ID alone cannot establish that the teams and kickoff agree or that a result is verified.

## Private team history filter impact

Begin with the team's available history through the inclusive date, using Eastern kickoff dates for football and supplied game dates for basketball. Recent matchup results use the entire available season as their baseline. Football eligibility and separate gap counts are unchanged. Apply the minimum combined points inclusively, then take the most recent qualifying games. The season option has no row limit. Head-to-head meetings remain independent of the sample limit.

When the selection removes games, display each applicable stage with its remaining game count, losses and mean margin. A loss means fewer points scored than allowed. A tie contributes a game and zero margin. Divide the sum of signed margins by the game count before rounding to one decimal. An empty stage has no mean. The stages overlap and should never be added together.

## Games left out of a team sample

For one team through the cutoff, the baseline equals the displayed games plus two disjoint groups. The first contains games with combined points strictly below the selected minimum. The second contains qualifying games beyond the most recent requested count. Each group retains newest-first order and lists points for, points against, their sum and their signed difference. Loss counts exclude ties. Games after the cutoff and unresolved football results belong to neither group.

## Archive matchup differences

Only a private football gap with the archive label Different kickoff or teams gets an optional `archiveMatchup` object. It contains the original archive kickoff in UTC and the ordered away and home codes. A missing kickoff or a blank, non-string or oversized code is null. The maximum code length is 40 characters. No archive result accompanies these fields.

The browser compares kickoff instants to the microsecond and compares codes by side. Missing times, unresolved codes or repeated teams take precedence as Incomplete matchup. Otherwise the groups are Kickoff only, Team codes only and Kickoff and team codes. These groups subdivide the existing archive status. They cannot be added to its count. Earlier files lacking the details retain the original status.

## Persistent archive conflicts

Both reviews must flag Different kickoff or teams for an unresolved game with the same weekly ID, week, ordered distinct teams and kickoff. Ignore weekly placeholders. Compare only archive details linked to a validated gap ID in each file. Kickoff differences use UTC instants at microsecond precision. A team order reversal is a team change. A simultaneous kickoff and team change counts once.

Revised, unchanged and unavailable counts partition the eligible IDs. A missing archive matchup, missing gap ID in a legacy file, untimed archive or unresolved team codes leave the comparison unavailable. Malformed schedule fields and a claimed conflict that exactly matches the weekly listing invalidate the comparison. None of these rows adds an archive status change or a weekly change.

## Archive file context

Private football audit.gaps rows with archive equal to No entry can include archiveWeek. The field describes the supplied archive for the weekly listing's week number. It never contains a result.

- present requires a matching file and a unique, non-reconstructed ID shared with that weekly listing set.
- reconstructed requires a file containing only reconstructed entries and at least one unique shared ID.
- absent means no same-numbered file and at least one undisputed week aligned by a unique original ID elsewhere in the season.
- uncertain covers insufficient evidence, conflicting weeks or malformed metadata. A filename and header mismatch prevents classification across the season. Conflicting game and listing weeks affect the implicated numbers.

An omitted field supplies no file evidence. The archive status remains independent of the week label.

## New and missing archive entries

An earlier No entry followed by another archive status qualifies only for an unverified weekly final in both reviews with unchanged ID, week, distinct known team codes in order and exact kickoff. This subset overlaps the archive change categories. Use earlier coverage only from a consistent, identified gap, and current verification reasons only from the current validated gap. A legacy review can establish an archive change without establishing earlier week coverage.

**Entry now missing** applies the same matchup and final checks when the current status becomes No entry. The earlier reason requires an identified gap with the expected reason for its archive status. The week filter names the review missing the entry. Contradictory week states suppress file-specific advice. Neither direction counts as a verification change.

## Archive week coverage across reviews

Compare unverified finals with No entry in both archives by exact event ID, week, distinct known team codes in the same order and kickoff. Require the Archive entry missing reason and recognized archiveWeek on each identified gap. Within a review, conflicting recognized states for one week invalidate that week for this comparison. Unavailable, unchanged and affected game counts partition the matched games. Count the affected weeks separately.

Changes involving uncertain mapping take precedence over file availability. Absent to present or reconstructed counts as newly supplied. The reverse counts as now absent. Between supplied files, distinguish reconstructed-only coverage from the presence of aligned original entries. Neither establishes that the missing event was recovered.

## Archive week differences

Private football audit.archiveWeekDifferences contains one row per weekly id found in a differently numbered archive file. The row's week comes from the weekly listing. Each item in files includes the archive file week, the entry's gameWeek (null if missing or outside integer 0–99) and the reconstructed flag. Repeated file numbers are possible when several entries share an ID. More than one occurrence is ambiguous.

An empty list means no observed cross-week IDs among supplied listings. Null indicates invalid archive filenames or headers. Older reviews omit this field. An ID absent from every archive file belongs in the separate missing-entry review when overdue or reported final.

## Duplicate archive schedules

Private football audit.archiveDuplicates groups repeated archive IDs with an indexed weekly listing. Each row contains id, weekly and entries. Both schedules use week, away, home and UTC time. Each archive entry also carries a reconstructed flag. The archive week is the file week. Missing or invalid codes and kickoffs can be null. The entries array preserves every occurrence, including identical schedules. Its order has no evidentiary priority.

An empty array indicates no linked duplicate IDs. Null means archive week headers or filenames could not be validated. Older reviews omit this field. IDs absent from the weekly index have no weekly schedule to compare and are outside this panel.

## College opponent changes

Compare explicit TBD slots in weeklyV1 by event ID with the same week and exact known kickoff. All changes must go in the same direction. Any named side common to both reviews must retain the same code and position. Exclude blank, ambiguous or repeated codes from these categories. Compare the availability of keys using each review’s own weeklyKeysV1 when present. Naming a team supplies no verification of a score or a key. Each changed ID still counts once, including when a result also changes.

## Weekly team keys in result gaps

Private college football audit.gaps rows may include `missingKeySide` with value `away`, `home` or `both`. A named team has a missing key when its own weekly key is null or empty. Explicit TBD opponents are excluded from this flag. An absent flag gives no assurance that codes resolve uniquely. The flag contains no team identifiers or scores. Archive status, verification and frozen dispositions remain independent.

Football notebook outcomes require a verified final, a resolved weekly pairing and two distinct teams mapped uniquely to the ratings. A different week cannot supply a missing team key.

## Weekly file age in overlapping football schedules

The comparison uses the saved build times and each review’s weekly inventory. For a kickoff in both windows, the current build must precede kickoff and kickoff must be at or before the earlier build plus seven days. The denominator counts all current timed weekly starts in that interval. Exclusions count unresolved teams first, then absent or changed earlier listings, then missing file times. Match on ID, week, distinct ordered team codes and exact kickoff.

An update exactly 24 hours before its build is within the limit. Compare UTC timestamps to the microsecond. Count each affected week once among matched games currently over the limit. Current coverage comes from the validated current board audit when available. Starts after the earlier cutoff through the current cutoff stay in the entry comparison, which requires both board audits. Missing weekly timestamps cannot supply an age transition or update direction.

## Frozen membership in weekly freshness comparisons

Each eligible weekly row in the overlapping, entering and later schedule groups uses the current review’s validated forward audit. An exact matchup shares the original ID, ordered team codes and precise kickoff. A revised matchup shares the ID but differs on team identity, order or kickoff. Outside sample requires an ID absent from a valid roster. A missing or invalid roster disables these classifications without removing the weekly evidence.

The stale count is the subset of exact matchups with a weekly file over 24 hours old at the current build. It counts games, including games sharing one file. Filters leave that total fixed. The three groups exclude changed weekly listings and unresolved opponents, so their sum need not equal the pending forecast count.

## Frozen identity after scheduled kickoff

The earlier weekly audit or college board card determines membership in the earlier starts table. The current validated forecast roster determines frozen membership. For a frozen ID, classify a missing current weekly listing first, then an unresolved kickoff or team pair, then differences from the original team order or exact kickoff on either side. A week change between otherwise matching weekly listings is separate. Earlier board-only cards supply ordered codes and no week.

Only an exact three-way match can show the current frozen disposition and offer evidence. Weekly verification totals retain their own denominator, including games outside the cohort. A verified tie is excluded from grading. An invalid or unavailable current roster leaves weekly follow-up intact without frozen classifications.

## Verified results after a delay

A late verified result requires an earlier missing weekly score at least six hours after kickoff and a verified final in the current review. The weekly ID, week, ordered distinct team codes and kickoff must agree exactly. Verified after delay counts these games even if the file timestamp did not advance. It cannot establish the time of score arrival.

With grade evidence counts the subset accepted by the current review’s pregame roster and grade checks. This count is omitted when the roster cannot be used. Ties, differences from the original forecast, nonmembers and incomplete confirmation cannot supply a grade link. The earlier archive filter uses checked labels for unchanged games overdue in the earlier file, including games still overdue and late unverified finals. Current archive and file timing filters remain limited to games still missing a weekly score.

## Weekly timestamps for earlier delays

An earlier delay qualifies when the current listing retains the event ID, week, ordered teams and exact kickoff, with both teams resolved. Same, Older and Newer compare the two weekly update instants at microsecond precision. A missing instant gives Time unknown. The warning count includes verified and unverified late finals with Same or Older timestamps.

The new archive score count requires a continuing delay, a known earlier archive status other than Score recorded and a current status of Score recorded. It measures a change in observed archive status. It cannot date the score or confirm a final. Both counts cover the full comparison before filtering.

## Missing archive entries by week

The numerator counts weekly finals with archive status No entry and reason Archive entry missing. The denominator counts all unverified finals in that weekly schedule week, including other exclusions. Games awaiting a weekly score contribute to neither count. Only weeks with missing entries appear. The summary counts affected finals and distinct weeks in the active league before filtering.

The archive week label requires consistent recognized file status across No entry gaps in the week. Conflicting, missing or unsupported labels produce Status unavailable. A known disagreement in week numbering retains Week mapping uncertain.

## First six hours at build in Performance

Count a frozen event once when the validated roster marks it Unverified, its unchanged weekly listing has no score and the build is strictly after scheduled kickoff but less than six hours later. Require a consistent inventory time, archive check and missing-score reason. At exact kickoff the frozen event is still Pending. At exactly six hours a continued absence falls under the overdue check. A weekly final awaiting archive confirmation belongs to neither scoreless group.

The six-hour check uses the scheduled kickoff plus six elapsed hours in UTC, retaining fractional seconds. A device reminder can overlap this fixed group. Never add their counts or treat the check as evidence of a final.

## Current weekly result in frozen comparisons

The denominator includes games unverified in both reviews with the same event ID, week, ordered teams and kickoff as each other and a matchup consistent with the original forecast. Each review uses its own build time. First six hours means a weekly score is absent after scheduled kickoff and before the six-hour threshold. Overdue begins at exactly six hours if the score is still missing. An unverified final has a weekly score without confirmation.

Each game contributes once to the current result filter. A result group can span several weekly update times and archive statuses. Changing a filter does not change the number of games with a changed frozen disposition.

## First six hours in Data health

Include weekly games with a known start and a null result from scheduled kickoff inclusive until kickoff plus six hours exclusive. Use the later of build time and device time. At the deadline, games move to the reminder list unless already overdue at build. A weekly final awaiting verification has a result and belongs to neither list.

The next-hour count includes deadlines strictly after the review clock and at most one hour ahead. Games enter at exactly five elapsed hours and leave at six. The summary and time options count the full early list before other filters. Only the visible count reflects all active filters.

Use the weekly inventory for file time and age. Validate the archive label against the event ID, kickoff, weekly timestamp and overdue flag at build. A failed check leaves archive status unavailable. The same event may also appear in Performance or Notebook. Counts across views overlap.

## Retrospective point forecast coverage

In each private football evaluation, `pointCoverage.verified` counts unique weekly finals confirmed by the archive, including ties. Subtract `oneHour` exclusions to reach `nPoint`. Subtract `day` exclusions from that subset to reach `revisions[0]`. Each stage counts a game once. A missing counter means zero.

- `missing` means no eligible live log entry at or before the cutoff.
- `matchup` means the selected entry differs in ordered teams or kickoff.
- `invalid` means a required number is absent, malformed, nonfinite or rounds from nonzero to zero during conversion. The one-hour stage requires all six point fields. The 24-hour stage uses only adjusted margin and also counts an unrepresentable difference between the two margins here. The one-hour error remains in its sample.
- Point fields accept ASCII decimal digits with an optional sign, decimal point and signed or unsigned exponent. Surrounding whitespace is ignored. A separator inside the number or a non-ASCII digit invalidates the selected field. A blank field is missing, and a written zero is valid.

The three `pairs` counts sum to the comparison size. Equal timestamps for the same ID indicate a single entry used twice (`reused`). For distinct entries, compare adjusted margins before rounding (`unchanged` or `changed`). No log rows or individual forecast values are added to the review.

## Weekly preflight counts

Each event contributes once to one of five counts. Their sum equals `events`. Unresolved pairings and file age are independent warnings.

| Count | Meaning |
|---|---|
| `unconfirmed` | Weekly kickoff time is explicitly pending. |
| `upcoming` | Scheduled kickoff is later than the check time. |
| `first_six_hours` | Kickoff has arrived and less than six hours have elapsed without a weekly final. |
| `overdue` | At least six hours have elapsed without a weekly final. |
| `weekly_finals` | A valid weekly score pair awaits separate archive verification. |

A weekly final requires a known kickoff strictly before file generation and two integer scores from 0 through 150. A college completion flag must be boolean. If supplied, the weekly game’s `status` must be a nonblank string. Only the exact token `STATUS_FINAL` agrees with `completed=true`. A final status with `completed=false` also fails validation. When the field is absent, the boolean and existing score and time checks still apply. With `completed=false`, running scores stay out of the result index. The NFL feed uses two null scores for an unreported result. A partial NFL score pair fails validation. College manifest IDs must match the weekly entries exactly once each.

## Exact event lookup in weekly result gaps

The search reads the mounted review only. A gap is an unverified weekly final or an overdue start at build time. Every other weekly event has a verified final, an unknown kickoff, a future kickoff or a start within the first six hours. The last group shows scheduled kickoff plus six hours in UTC, preserving fractional seconds. These labels describe weekly results independently of forecast eligibility.

An ID absent from the checked weekly index is outside that schedule. An inconsistent index, inventory or gap comparison leaves weekly status unavailable. Lookup adds no event, score or grade.

## Board details for withheld football starts

In a private review, a seven-day weekly start withheld for differing teams or kickoff can carry `boardMatchup`. It contains only the future board kickoff (`time`, UTC) and the ordered codes (`away`, `home`, up to 40 characters each, null if invalid). The row retains the weekly values. The comparison uses the league’s `generated` and the row’s `weeklyAt` for file times. Missing or invalid codes, inconsistent times or a missing unique weekly index and inventory match suppress the comparison.

## Season preflight

The five weekly event categories sum to `events` across all listed files at one UTC instant. These additional counts can overlap.

| Count | Meaning |
|---|---|
| `weeks`, `stale_weeks` | Listed weeks and the subset generated more than 24 hours ago, including past weeks. |
| `upcoming_7d`, `stale_upcoming_7d` | Weekly starts strictly after the check through 168 hours inclusive and the subset in stale files. Includes withheld games. |
| `expiring_upcoming_7d` | Seven-day starts with a file at most 24 hours old now but strictly older than 24 hours at scheduled kickoff without an update. Excludes starts in already stale files. |
| `early_file_before_kickoff`, `early_file_at_kickoff`, `early_file_after_kickoff` | Games in the first six hours by weekly file generation time relative to kickoff. These three counts sum to `first_six_hours`. |
| `stale_first_six_hours` | Games in the first six hours whose file is already more than 24 hours old. |
| `score_checks_next_hour` | Games without a weekly final at least five but strictly less than six hours after kickoff. A check exactly one hour away counts. |
| `stale_overdue` | Overdue games in stale files. |
| `overdue_file_before_kickoff` | Overdue games whose weekly file predates kickoff, regardless of file age. |
| `unlisted_files` | Numeric week filenames outside the expected set, including padded aliases. Their contents are ignored. |
| `internal_gaps` | Week numbers between the first and last indexed weeks with no corresponding numeric file. Numbering gaps alone cannot establish missing games. |

Single-week checks use the same game counts. File inventory totals and numbering gaps require the full season check. The early timing and expiry counts are advisory and leave exit status unchanged.

The check validates the season and week numbers as integers. Week numbers range from 0 to 99. College IDs must be unique across the manifest and contain 1 to 40 ASCII digits. NFL IDs must fit the 40-character weekly index limit and encode the season and week.

## Excluded board games

Private football reviews store one row in `audit.excludedBoard` for each rejected board game with kickoff strictly after build time. The row contains the ID, UTC board kickoff, bounded away and home codes and first failed check. Missing or malformed codes display as unknown. Rows sort by kickoff then ID. The count equals `conflicts`. Untimed board entries remain in `undatedBoard`. A missing list in an older review supplies no exclusion evidence.

The weekly column uses the same event ID, even if the teams or times differ. An invalid weekly index cannot establish that a listing is missing. These rows carry no scores or forecast values and cannot add cards, change seven-day coverage or verify outcomes.

## Retrospective probability coverage

The private football review counts reported weekly finals in three mutually exclusive groups.

- Unverified finals come from `audit.gaps` with `final` true, grouped by reason. Overdue games without scores remain outside this denominator.
- Verified exclusions come from `evaluation.probabilityExclusions`. Each game contributes once, without storing a probability, forecast log or individual forecast timestamp.
- Scored games are the existing paired sample `evaluation.n`.

The last two counts sum to `audit.verified`. All three sum to `evaluation.finals`. The separate `omitted` and `logChecks` objects count archive entries and log rows. Older reviews without the new field omit the breakdown.

For each verified non-tie, the retrospective check looks up the archive ID in the accepted live log and compares the archived kickoff and ordered sides. It checks the first exclusion reason, including flagged freezes. An eligible freeze needs a matching entry at or before that minute. The latest entry by that minute determines the timing label even when a different, earlier entry supplied the match. The lead time changes groups at exactly 1, 6 and 24 elapsed hours. Check the three archived probabilities in raw, adjusted and market order before accumulating metrics. These checks add no fields to the report.

## Frozen result checks by source

Performance derives one group per unverified frozen event from the current private review. Only a matching original archive entry labeled Score recorded counts as a usable archive score. A missing weekly listing supplies no final.

| Weekly final | Usable archive score | Check |
|---|---|---|
| Missing | Present | Weekly final needed |
| Present | Missing | Archive confirmation needed |
| Missing | Missing | Both sources needed |
| Present | Present and conflicting | Scores disagree |

An invalid score, reconstructed entry, changed archive matchup or ambiguous ID cannot establish a second score. The detailed archive status remains available. Group membership stays fixed at build time. The six-hour reminder uses the device clock independently. Pending games, changed schedules, ties and grades remain outside these counts.

## Weekly result file age

Each result gap uses its weekly file’s existing `updated` timestamp. Within 24 hours includes equality. Over 24 hours starts strictly after that instant. The review clock uses the later of the build timestamp and device time. Counts cover all gap games in the league before other filters, including multiple games in the same file. Age conveys no information about when the archive last changed.

## Source timestamp formats

- Schedules and source updates use `YYYY-MM-DDTHH:MM` with optional seconds and an explicit `Z` or signed `HH:MM` offset. A decimal fraction can follow seconds. Up to nine digits are accepted when every digit after the sixth is zero. The UTC instant must fit the calendar and microsecond precision of the review.
- Board generation, forecast freezes, live log entries and known-bad build times use `YYYY-MM-DD HH:MM` in UTC. The optional trailing ` UTC` denotes the same minute. All fields use fixed-width ASCII digits.

An unparseable archive kickoff cannot verify a result. A malformed required time in a schedule or live forecast input stops refresh with a fixed diagnostic. An explicitly pending kickoff still uses the existing unknown-time rules.

## Football Matchups source counts

All sources counts every available card across dates, including starts outside the seven-day audit. Board and weekly counts board games matched to a weekly listing. Board only counts displayed board games without weekly confirmation. Schedule only counts additional weekly listings in the seven-day window that resolve to two teams but have no board entry. These three counts partition the cards before search and date filters. Excluded and hidden games remain in Data health. Counts describe the snapshot and stay fixed when the device clock advances.

## Board coverage for later weekly starts

The denominator includes weekly games without a result whose known kickoff falls strictly after the review’s seven-day endpoint. Counts stay fixed as the device clock advances. Each event ID belongs to one group.

- **Matched** requires a matched board card with the same kickoff, ordered team codes and weekly update timestamp.
- **Withheld** links the ID to an excluded future board listing. The row shows the board codes, kickoff and first failed check. The weekly and board times can fall on opposite sides of the endpoint.
- **No upcoming entry** means neither a card nor an excluded future timed board listing had that ID. Earlier and undated board entries fall outside this check.

The comparison leaves weekly listings available if board validation fails. Frozen matchup status and final score verification remain independent.

## Evidence needed in weekly result gaps

A game belongs to one group at build time. The source is the existing result gap row. The grouping adds no score fields.

| Weekly status | Archive check | Evidence filter |
|---|---|---|
| Overdue | Score recorded | Weekly final needed |
| Overdue | Any other status | Both sources needed |
| Unverified final | Score recorded and reason is Score conflict | Scores disagree |
| Unverified final | All other cases | Archive confirmation needed |

The overdue table groups only the first two rows by weekly file number. Earliest kickoff refers to the oldest overdue game in that week. The table stays hidden if the overdue count fails to reconcile or the same week has conflicting update times. The individual gaps remain available.

## Football preflight team codes

`unresolved_codes` counts games with a missing, blank, TBD, TBA or repeated code. Check the two college abbreviations or the NFL event ID suffixes. Ignore case and surrounding whitespace only when detecting placeholders and repeated codes. Exact source values still govern matching. Count each game once, even with two pending opponents. This count may overlap `unresolved_pairings`, which tracks missing college keys.

`unresolved_codes_upcoming_7d`, `unresolved_codes_overdue` and `unresolved_codes_finals` intersect that count with the existing seven-day, overdue and weekly final candidate groups. The three counts omit untimed games, later starts and games in their first six hours without a final. A positive total requires review even when all three subsets are empty. None of these counts establishes a result.

## Season preflight rechecks

With `--recheck`, each row in `rechecks` contains a numeric `week` and that week's `overdue`, `stale_upcoming_7d`, `first_six_hours`, `score_checks_next_hour` and `expiring_upcoming_7d` counts. Omit weeks with all five zero. Each column sums to its corresponding season count. Historical file age alone never adds a row.

- `file_limit_minutes` measures time until the 24-hour mark for a recent file that would be too old at one or more seven-day kickoffs.
- `result_file_limit_minutes` measures time until the same file reaches 24 hours old when any started game lacks a weekly final. It is null for files already over 24 hours old or weeks without outstanding results. A week can show both file limits for the same update.
- `stale_first_six_hours` and `stale_overdue` split missing finals on already stale files by the six-hour boundary. Each sums to the corresponding season count.
- `expiring_first_six_hours` counts starts still in their first six hours on a recent file that would exceed 24 hours at their individual six-hour checks. A file exactly 24 hours old at a check is still recent.
- `next_score_check_minutes` measures time until the earliest six-hour check for any started game without a weekly final. It starts at 360 at kickoff. At six hours the game moves to `overdue` if still unscored.
- `next_score_check_games` counts games sharing that exact earliest deadline before rounding. It is zero when no check is pending. The separate `score_checks_next_hour` includes every check due within an hour, even at different times.
- `early_file_before_kickoff`, `early_file_at_kickoff` and `early_file_after_kickoff` partition `first_six_hours` by the weekly file timestamp relative to each kickoff.

All three minute fields round down to whole minutes and use null when inapplicable. Zero includes times under one minute. An overdue score or a stale file covering a seven-day start or a missing final takes priority. Sort other weeks by their earliest applicable deadline before rounding. Break ties in each group by ascending week number. These are reminders at check time. They never refresh files, confirm game completion or issue grades.

## Weekly team mapping changes

In `--recheck --compare`, `team_mapping_changes.games` counts shared IDs with identical, resolved team codes in the same order but different supplied team mappings. Compare NFL team names and college team keys exactly, including case and spacing. Missing or restored college keys alone do not establish a replacement. College display names are outside this check.

The `sides` counts partition affected games into `away`, `home` and `both`. The sorted `review_weeks` includes both weekly files when a game moves. A nonempty list requires review and a nonzero exit. The report contains no mapping values.

Across schedule, missing score and final comparisons, unresolved codes and changed ordered codes take precedence. A mapping conflict then yields `changed_mapping` before comparing kickoff times or scores. These games cannot count as shared starts, unchanged finals or matching new scores. Each report keeps its own denominator.

## Previous overdue games

With `--recheck --compare`, `previous_overdue.overdue` counts games in the earlier manifest without a weekly score at least six hours after kickoff at the supplied check time. The `changes` object partitions this count. The `weeks` list repeats these counts by previous week, omitting empty weeks and zero categories. Games newly overdue appear only in the current totals and queue.

- `missing_listing` means the previous ID is absent from the current manifest's games.
- `unresolved_codes` means either pair of team codes cannot establish identity.
- `changed_matchup` means the ordered codes or exact kickoff differ, including a newly unknown start.
- `new_weekly_score` and `score_without_newer_file` separate exact matches with a weekly score by whether the file timestamp advanced.
- `missing_score_older_file`, `missing_score_same_file_time` and `missing_score_newer_file` compare file timestamps when the same matchup still lacks a weekly score.

Any prior gap outside `new_weekly_score` requires review and a nonzero exit. Current warnings still apply. Only listed weeks are compared. Neither file time nor a weekly score establishes archive agreement.

## Seven-day schedule comparison

With `--recheck --compare`, `schedule_7d` compares listed weekly games strictly after each check through seven days later, inclusive. All counts measure games. Zero categories are omitted.

- `previous` equals the sum of `shared` and `previous_only` counts. `current` equals the sum of `shared` and `current_only` counts and matches `upcoming_7d`.
- `shared` requires the same ID, exact kickoff and distinct resolved team codes in the same order in both windows. Compare weekly file age at each check. Exactly 24 hours is recent. The groups are `still_recent`, `became_stale`, `still_stale` and `became_recent`.
- `file_times` partitions each shared group into `older`, `unchanged` and `newer` by the current file timestamp relative to the earlier one.
- `previous_only` distinguishes `kickoff_reached` from `missing_listing`. `current_only` distinguishes `entered_window` for an unchanged later game from `new_listing` for an ID absent from the earlier season.
- Both sides can include `changed_mapping`, `changed_matchup` or `unresolved_codes`. Count each affected side in its own window. A revised start in both windows contributes once to each side and never to `shared`.
- `stale_current_only` is the subset of `current_only` older than 24 hours by reason. Add its counts to shared starts that became stale or stayed stale to reconcile `stale_upcoming_7d`.
- `boundary_file_times` compares weekly timestamps for exact matchups in just one window. Each group counts games by `older`, `unchanged` and `newer`. The `entered_window` group reconciles to the same category in `current_only`. The other three groups partition `previous_only.kickoff_reached`. Games without weekly finals count under `first_six_hours` from kickoff or `overdue` from six hours. Games with weekly final candidates count under `new_weekly_score` and also appear in `final_changes`. A weekly score still requires independent verification.
- `older_file_weeks` lists distinct week numbers from both snapshots for exact matchups with regressing timestamps in either or both windows. An event moved between files can flag two weeks. Missing listings, new IDs, changed matchups and unresolved codes cannot establish a timestamp comparison.

A lost listing, changed matchup, unresolved comparison or older timestamp for an exact matchup in either window requires review even if all current files are recent. Ordinary window movement and new IDs alone do not trigger failure. Current season warnings and previous overdue checks still apply.

## Later and untimed listings in the earlier season

With `--recheck --compare`, `previous_outside_7d.later` counts starts strictly more than seven days after the earlier check. The `untimed` group counts listings without a confirmed kickoff at that check. Each group counts one outcome per earlier ID.

- `missing_listing` means the ID is absent across all currently indexed weeks. The `missing_by_week` list counts these losses by original week, including a week removed from the manifest. A replacement ID cannot offset a loss.
- `unresolved_codes` takes precedence over changes to teams or times. `changed_matchup` covers changed team order or codes and changes between two known kickoff instants.
- With matching sides, distinguish `time_assigned`, `time_removed` and `still_untimed`. Exact timed matches are `still_later`, `entered_window` or `kickoff_reached` at the current clock. Reaching kickoff says nothing about completion.
- `older_file_weeks` flags regressing file timestamps for the same ID and resolved ordered teams, including when the kickoff changed or was previously unknown. `review_weeks` includes these weeks and those affected by missing IDs, unresolved codes, changed matchups or removed times. Both lists include earlier and current week numbers where available. A nonempty `review_weeks` requires review and a nonzero exit. Other preflight checks still apply.

The two groups plus `schedule_7d.previous`, `previous_early.first_six_hours`, `previous_overdue.overdue` and `final_changes.previous` must account for the complete earlier manifest. Current-window counts and new weekly scores can overlap those groups. No listing or score is verified by this comparison.

## Weekly final changes

With `--recheck --compare`, `final_changes` reconciles every weekly final candidate in the two listed seasons. A running score on an incomplete college game is never a final. All counts measure games, with empty categories omitted.

- `previous` equals the sum of `shared` and `previous_only` counts. `current` equals the sum of `shared` and `current_only` counts and matches `weekly_finals`.
- `shared` requires both scores and the same event ID, ordered distinct team codes and exact kickoff. A week number can change. Identical scores count as `unchanged`. Other categories are `same_winner`, `winner_reversed`, `became_tie`, `tie_removed` and `tie_score_changed`.
- `previous_only` includes `withdrawn` for an exact matchup without a current weekly final, even before six hours, and `missing_listing` for an absent ID.
- `current_only` includes `new_listing` for a previously absent ID. For an exact matchup gaining a score, distinguish `new_weekly_score` from `score_without_newer_file` by whether the timestamp advanced.
- Each side can include `changed_mapping`, `changed_matchup` or `unresolved_codes`. Count only sides with a weekly final candidate. Never compare their scores.
- `revisions` groups changed scores by `previous_week` and `week`, sorted in that order. Each row’s `counts` splits games by change category. Across rows each category must match `shared` excluding `unchanged`. Both weeks require review. Arrivals and withdrawals stay separate.
- `arrivals` groups newly reported scores by both weeks and the previous listing state. Its six-hour split measures the time from kickoff to the current file update.
- `withdrawals` groups previously scored games now missing a score by both weeks. Its `first_six_hours` and `overdue` counts use the current review time. Exactly six hours after kickoff is overdue.
- Within each withdrawal group, `file_timing` counts those same games using the current weekly file timestamp relative to kickoff. The categories are `before_kickoff`, `at_kickoff`, `first_six_hours` (strictly after kickoff and before six hours) and `six_hours_or_later`. A file can predate kickoff even when the game is already overdue at review. Do not add these counts to the delay counts.
- For revisions, arrivals and withdrawals, `file_time` compares the current file with the earlier file listing the game. `destination_file_time` compares the current file with the earlier copy of that same week. Each can be `older`, `unchanged` or `newer`. Only the destination can be `new_week`. These comparisons do not establish when a source changed a score.
- `older_shared_file` counts shared games with a regressing timestamp, including unchanged scores. This overlaps the shared counts.
- `review_weeks` lists distinct affected week numbers from both files in ascending order. Changes, withdrawals, unmatched finals, older shared files or added scores without a newer file trigger review and a nonzero exit. Other preflight warnings still apply.

These counts can overlap `previous_overdue`. Never add them together or infer an archive match, verified winner or forecast grade from this comparison.

## Tracking the first six hours across reviews

With `--recheck --compare`, `previous_early.first_six_hours` counts games awaiting a weekly score at the earlier check from kickoff up to but excluding six hours later. Games starting since that check stay outside this group. The `changes` counts partition the original group. The `weeks` list repeats those counts by original week, even if a game moved to another file.

- `missing_listing`, `unresolved_codes`, `changed_mapping` and `changed_matchup` take precedence over score checks. Require the original ID, distinct ordered team codes and exact kickoff.
- `still_waiting` and `became_overdue` distinguish unchanged matchups without weekly finals before and from six hours respectively. For each category, `file_times` counts games with newer, unchanged or older file timestamps.
- `new_weekly_score` requires a newer file. `score_without_newer_file` flags a score appearing without a timestamp advance. These counts overlap the current weekly final comparison and cannot verify a grade.

Only a new weekly score or a still-waiting game with a nonregressing file time is advisory in this comparison. Other warnings still apply. Games already overdue at the earlier check appear separately in `previous_overdue`.

## Origins of current overdue games

With `--recheck --compare`, `current_overdue.overdue` equals the current season’s overdue count. The `counts` object classifies each current game missing a weekly final at least six hours after scheduled kickoff once. Zero categories are omitted.

- `new_listing` means the ID was absent from all earlier indexed weeks.
- `unresolved_codes`, `changed_matchup` and `changed_mapping` flag identity or schedule issues. A different kickoff or team order prevents carrying forward a score status.
- `time_assigned` means the earlier listing had no kickoff and passed the team checks.
- For unchanged matchups, `still_overdue` and `first_six_hours` describe earlier games awaiting a score. `upcoming_7d` and `later` describe earlier future starts inside and beyond seven days. `withdrawn` indicates a previously reported weekly final.

The `weeks` array repeats these counts by current week in ascending order. Each row includes `overdue`, `stale` (file age strictly over 24 hours) and `file_time` (`newer`, `unchanged`, `older` or `new_week`). The clock comparison follows the destination week even when a game moved. These counts overlap earlier comparisons and never confirm scores.

## Football coverage at save time

The optional `--coverage` summary in `refresh.py` and `season.py` uses the private review's build clock. It prints after a successful save. No additional source reads or report files are required.

- For each league, matched starts divided by timed weekly starts describes the next seven days. An empty window has no coverage ratio. Board-only cards are outside the denominator.
- Each weekly start is matched, visible as schedule only or hidden. Hidden includes withheld board conflicts and weekly starts that cannot safely appear as cards. Untimed counts are separate and cover the full inputs.
- File age counts measure games, including hidden starts. Stale means over 24 hours at build. Expiring means within 24 hours at build and over 24 hours by kickoff. Board age is independent.
- **Matched at build** and **Matched at kickoff if unchanged** partition the matched starts by age of the weekly file and board at each instant. Both within 24 hours includes equality. The remaining groups count games with only the weekly file, only the board or both over 24 hours. Each line sums to the match count. Omit both lines when no starts match. The kickoff calculation uses each game's own scheduled time and assumes no updates.
- **Unmatched file age** partitions each of three groups across the entire build window. Schedule-only cards and hidden weekly listings use the weekly kickoff and weekly file timestamp, even if the board lists a conflicting start. Board-only cards use the board time and timestamp. Each start belongs to one group and one age category. Exactly 24 hours at kickoff counts as within the limit. The three groups together equal expected weekly starts minus matches plus board-only starts.
- **Schedule freshness** lists the board and weekly files that would be over 24 hours old at one or more kickoffs in the window without another update. Each line counts the starts affected for that source. The board includes shown matches and board-only cards. Weekly files include every timed weekly start in the window. Do not add the counts across sources.
- **Refresh in next 24h** narrows each source’s affected starts to the interval after the review instant through 24 hours later, inclusive at the upper bound. The first affected start is the exclusive deadline for a pregame review. The last affected start minus 24 hours is the inclusive minimum generation time for a single replacement covering the group. Ties count each game. Sort by deadline, then board first and weeks numerically. The page advances the interval with the review clock within its original seven-day window. Filters leave these counts unchanged.
- The UTC limit is the file timestamp plus 24 hours. Exactly at the limit a file is still recent. A later build shows “already stale”. Lines sort by limit, then board first and weeks in numeric order. No line means no affected starts in this window, which may be empty.
- Across the season, started games without weekly finals are split at six hours. Archive score only is a subset of these games with an original, unambiguous matching archive score. Neither a weekly final candidate awaiting corroboration nor an unconfirmed start enters these counts. The summary does not grade forecasts.

## Football board event identity

A college board or archive `game_id` is a nonnegative integer or a string of one to 40 ASCII digits. The same digit limit applies to integers. Manifest IDs remain strings. Integer 1 and string `"1"` refer to the same event, while `"01"` is distinct. NFL board IDs remain strings of one to 40 uppercase ASCII letters, digits or underscores.

Only an omitted or null board kickoff counts as undated. A missing ID is allowed only for an elapsed or undated row, which then cannot block a weekly listing. Invalid supplied IDs or timestamps stop the build. For a shared ID, one upcoming row takes precedence. Without one, an elapsed kickoff takes precedence over an undated copy when explaining a hidden start. All undated rows still count. Multiple upcoming copies fail validation.

## Result checks in the optional football coverage summary

After each league's schedule counts, `--coverage` reports result evidence at the private review's build time.

- **Awaiting weekly finals** includes timed games from kickoff with no weekly score candidate. At exactly six hours they become overdue. The next check shows the earliest remaining six-hour deadline in UTC and the number of games due at that instant. It is omitted if no started game is still inside six hours.
- **Season weekly finals** counts scores verified against an original archive record and candidates still unverified. Each unverified final appears once under an evidence category with counts by weekly schedule week. Missing entry means the ID was absent from all supplied archives. The week file label describes the same numbered week only. An uncertain mapping cannot establish that a file is missing. An invalid score is distinct from two complete scores that disagree.
- **Frozen cohort** counts the original league panel by disposition, retaining ties and changed matchups outside the graded sample. Unverified games are split by missing weekly listing, missing weekly score before or from six hours, and weekly final awaiting archive agreement. A pending game at exact kickoff can already appear in the weekly reminder. An unavailable cohort has no counts.

These views overlap. Do not add their totals together. The six-hour reminder does not establish completion or change any result.

### Recent board IDs without a weekly listing or kickoff

The optional private `audit.recentBoardOnly` contains one row per board ID absent from every indexed week. Each row retains only the ID and distinct UTC kickoff times within the 24 hours ending at build, excluding the lower bound. Omit untimed and unidentified entries. Any future timed board copy supersedes the elapsed copies, including when the future game is withheld. A weekly listing with a pending time also removes the ID from this check.

The separate private `audit.recentBoardUntimed` uses the same time window and replacement rules. It retains the ID, times and integer week for an exact weekly ID with no confirmed kickoff or final. The ID stays in the weekly untimed count. A timed weekly listing anywhere in the schedule removes it from this group. A timed current board row also rules out an earlier board disappearance or lost-time warning for this ID.

Within each group the latest listed time determines the six-hour reminder. Coverage counts each ID once, reports how many had multiple times and gives the next check with its simultaneous ID count. The gap check skips IDs already flagged by the frozen review. The weekly counts, score verification and forecast grading never use these rows.

### Missing weekly scores by source needed

In `--coverage`, the week lines below **Awaiting weekly finals** partition started games without weekly score candidates. Each line groups one schedule week, delay category and weekly update timing. Groups appear in order of earliest kickoff, with lower week numbers first for ties. A single weekly update may precede some kickoffs and follow others.

- **Need weekly only** counts original, unique archive scores with the same ID, kickoff and ordered teams. Their sum equals the league's archive-only count.
- **Both sources** counts the remaining games, including missing, incomplete, reconstructed, ambiguous and mismatched archive evidence. The two columns together equal the number awaiting weekly finals.
- A weekly score moves the game out of these lines even if corroboration is still missing. Check **Season weekly finals** for those unresolved candidates.
- **Oldest overdue kickoff** splits the earliest outstanding start across all weeks by evidence needed. All games at that exact UTC instant count, even across weekly files. The review uses the checked `oldestPending` timestamp.
- **Overdue games 24h+ since kickoff** counts missing weekly scores at or before the build time minus 24 hours. This subset can overlap the oldest group. Both summaries appear only when there are overdue games. The review omits empty filter choices.
- **Result freshness** regroups those same starts by weekly file, ordered by the file's 24-hour limit in UTC and then week number. The file is stale only after the limit. Each row splits missing scores at six hours after kickoff. The schedule and result summaries check update times against the same weekly inventory.

**Shared weekly file** appears in the schedule summary for a week with both overdue games and timed starts in the seven-day window. It repeats the overdue count and combines matched, schedule-only and hidden weekly starts. The last count includes starts strictly more than 24 hours after that file’s update. It excludes board-only listings, unknown kickoffs and games beyond the window. These counts overlap existing totals.

These lines use the existing weekly and archive checks. They never imply that a game has ended.

## NFL playoff weeks awaiting listings

An NFL week from 19 through 22 can have integer `games` equal to zero when the manifest explicitly sets both `from` and `to` to null. Its file must match the season and week, have a valid update time no later than the review, and contain empty lists for both `schedule.games` and `schedule.byes`. A season must contain at least one listed game. College and regular-season weeks still require positive counts.

Preflight includes these files in `weeks` and checks them for `stale_weeks`. When present, `pending_playoff_rounds` counts them. The private review lists their sorted week numbers in `audit.inventory.pendingRounds`. The optional field is absent when no rounds are pending. Only weeks with games enter `audit.inventory.weeks`. Empty rounds supply no event IDs, undated games, score checks or grades. They are distinct from missing files and numbering gaps.

## NFL team assignments

Each team name can appear only once per week across away and home positions, including games with pending times, and the optional `schedule.byes` list of nonblank strings. Case and whitespace differences count as duplicates within a week. The source names remain unchanged. For weeks 1 through 18 with explicit bye lists, the combined set of exact names must match across weeks. Omitted lists skip this roster comparison. Playoff rounds can have fewer clubs.

Within each snapshot, resolved event ID codes in away and home order must map one-to-one to exact team names across all weeks. Unresolved pairs still enter the existing unresolved counts and supply no mapping. A single-file review can check only that week's assignments.

## NFL provider event references

The optional weekly `espnId` is a local consistency check. Missing, null and empty values supply no reference. A positive integer and its decimal string represent the same reference. Require 1–40 ASCII digits without leading zeros. Reject malformed values and duplicates within a snapshot, including untimed games. Keep the weekly listing ID as the key for all schedule, result and forecast comparisons.

In an NFL preflight comparison, `nfl_event_links.previous` and `current` count listings with references. The report contains no reference values.

- `changed` counts retained listing IDs whose earlier reference was removed or replaced, grouped by week.
- `reassigned` groups references now attached to different listing IDs by earlier week, current week and current listing state. A swap appears in both directions. These counts can overlap `changed`.
- `review_weeks` combines the affected weeks. Any affected week triggers a nonzero comparison exit. New references alone do not trigger it. A vanished listing without a reassigned reference remains in the ordinary missing listing checks.

## Event IDs moving between weekly files

With `--recheck --compare`, `week_moves.total` counts each ID present in both snapshots under different week numbers once. This measures membership only. The same ID can also have changed teams, kickoff or score. Replacements with different IDs stay in the missing and new listing checks.

- `moves` groups IDs by `previous_week` and current `week`. Each row's `counts` uses the current states from `new_listings`. Opposite moves do not cancel.
- `origin_file_time` and `destination_file_time` compare each week's timestamp with its own earlier timestamp. Each can be `newer`, `unchanged` or `older`. A dropped origin is `removed_week`. A newly indexed destination is `new_week`.
- Optional `warnings` compares the current destination file with the earlier origin file for the same ID. The refresh comparison calls this list `moveWarnings`. Each week pair reports `file_time` and affected `games`. An `older` file includes every move in the pair. An `unchanged` file includes only moves with changed evidence.
- Within each warning, `matchup` counts changed listings and score edits with unresolved teams. `scores` counts additions, withdrawals and revisions for matching games only. These two counts are disjoint. Any remainder represents unchanged evidence in an older file.
- `review_weeks` includes files with unchanged or older timestamps relative to their own earlier copy, removed origins and both weeks of each warning. A nonempty list triggers a nonzero exit. A new destination has no prior copy of its own but still has the earlier listing for comparison.

## First observations across two weekly snapshots

With `--recheck --compare`, `new_listings.total` counts current IDs absent from every earlier indexed week. A moved ID stays out of this group. A replacement ID enters it even when another listing disappears.

- `counts` and the sorted `weeks` rows split additions into `untimed`, `upcoming_7d`, `later`, `first_six_hours`, `overdue` and `weekly_finals`. Empty categories are omitted. A final candidate takes precedence over the elapsed time. The seven-day and final counts reconcile to the corresponding `current_only.new_listing` values in `schedule_7d` and `final_changes`.
- Each row includes `stale` for a current file older than 24 hours and `file_time` for its timestamp relative to the same week in the previous manifest. Values are `older`, `unchanged`, `newer` or `new_week` when the week was absent. An empty playoff round supplies a comparison timestamp.
- `review_weeks` flags any addition already at or past kickoff, including a weekly final candidate, and any addition to an unchanged or older file timestamp. A nonempty list requires review and a nonzero exit. Other warnings, including stale files and unknown kickoff times, remain independent.

## Excluded board games in the refresh summary

For each nonempty group, `--coverage` prints the number of excluded future board games by board kickoff. **Next 7 days** includes the exact seven-day boundary. **Later** starts strictly after it. Within each group, lookup by event ID places each exclusion in one weekly category.

- **No weekly listing** means the ID is absent from the full weekly index.
- **Weekly time pending** means the ID exists without a confirmed start.
- **Weekly kickoff reached** means the scheduled time is at or before the review clock. This cannot establish that play began or ended.
- **Weekly kickoff beyond 7 days** means the weekly time is later than the window.
- **Hidden in weekly window** counts the overlapping withheld starts already included in the weekly hidden total.

The groups together equal `conflicts`. Visible board-only cards and board rows with no confirmed kickoff remain separate. Exclusions add no starts to the weekly denominator or board freshness reminders.

## Weekly calendar bounds

For a week with games, the manifest may omit both `from` and `to`. If either appears, both must be valid calendar dates in `YYYY-MM-DD` format, earliest first. Every confirmed start must fall within that inclusive range after conversion to America/New_York. When all times are known, the earliest and latest game dates must equal the endpoints.

Each pending start can account for at most one distinct endpoint missing from confirmed dates. An unknown time remains unknown even if its date could be inferred. Explicit empty NFL playoff rounds still require both bounds to be null.

## Frozen follow-up in the refresh summary

When the original panel has unverified games, `--coverage` assigns each one to exactly one evidence category.

- **Need weekly only** means a matching original archive score exists but the weekly listing or final is missing.
- **Archive only** means a weekly final needs a usable matching archive score. This includes invalid or ambiguous archive records.
- **Both sources** means there is neither a weekly final nor a usable matching archive score.
- **Scores disagree** means the weekly final conflicts with a complete matching archive score.

These counts describe evidence needed. The separate unverified line describes timing and weekly availability for the same games. Neither line includes changed matchups, pending games, ties or grades. Reaching six hours changes urgency only.

Each `Frozen file` line groups these same games by their current validated weekly listing. The file is within 24 hours through the exact limit measured at build. Overdue counts only missing weekly finals at least six hours past kickoff. It overlaps the evidence categories. Games with no weekly listing have no assigned week, file age or overdue count. Summing each evidence category across files and missing listings reproduces the frozen total for that category.

## Matchup refresh deadlines

For the selected football matchup, each source reaches its limit 24 elapsed hours after its update. A matched card uses both the board and weekly clocks. A board-only card uses the board clock and a schedule-only card uses the weekly clock. Show a reminder when the review clock is at or before the limit and kickoff is strictly after it. The review clock is the later of build time and device time. At kickoff the elapsed-start label takes precedence.

Deadlines sort by exact instant, with Eastern and UTC labels. Crossing a limit replaces that source's reminder with its existing age warning. Missing or malformed timestamps supply no deadline. The reminder cannot establish a schedule change or confirm a result.

## Football schedule age filter

The filter counts all Matchups cards in the selected league before search, date and source filters. It compares the scheduled kickoff with each applicable update plus 24 elapsed hours. Exactly 24 hours is within the limit. The filter uses the stored timestamps even when a game has since reached kickoff.

- **Any over 24h** includes each card once when at least one applicable source exceeds the limit. The board and weekly subgroups can overlap.
- **All within 24h** requires every applicable source to be within the limit. A single-source card uses just that source.
- **Age unknown** appears only if a kickoff or required timestamp cannot be read. Those cards remain outside the age comparisons.

These counts include visible schedule-only and board-only cards across all dates. They do not change the weekly coverage denominator or indicate that a kickoff was verified.

## Next pregame check

Group all frozen Pending rows at the earliest original kickoff strictly after the review clock, including games beyond seven days. The terminal uses build time. Performance uses the later of build and device time. At kickoff, a game can remain Pending in the snapshot while leaving this pregame group.

Count absent weekly listings and missing exact board cards independently. A schedule-only card supplies no board timestamp. A board-only card can supply a board timestamp if its ID, ordered team codes and kickoff match the frozen game. An excluded board entry cannot. For each source, count only matching files whose age at kickoff would exceed 24 hours. A game may need both checks. The counts are independent of the search and of result eligibility.

### Frozen schedule rechecks

For each future Pending game, flag each source independently when the exact listing is absent or the file would be more than 24 hours old at the original kickoff. Group the first affected kickoff by weekly only, board only and both. Exclude games at that time that need neither source. An unaffected earlier start cannot hide a later recheck.

The day count includes each affected game once for starts strictly after the review clock and at most 24 elapsed hours ahead. The first affected kickoff remains visible even when the day count is zero. The terminal omits the line when no recheck remains. Performance advances both filters before applying search and keeps the frozen grades fixed.

## Pending and changed frozen forecasts in coverage

The pending breakdown counts games across the entire frozen panel for one league at build time. A missing listing has no weekly ID match. For an exact matchup the weekly file is stale after 24 hours, expiring if still recent but over 24 hours old at kickoff, or within limit otherwise. The first three categories require a weekly recheck. Each game counts once even when several share a file.

The next kickoff group includes every pending game at the earliest original instant. If that group needs no recheck, the first later affected group appears when available. Kickoff itself remains pending. A subsequent review after kickoff checks the result evidence.

A changed weekly matchup has the same ID but a different kickoff, different ordered team codes or both. A missing weekly time counts as a kickoff change. A replacement result cannot grade the original matchup. Changes to the week number alone do not count.

## Matched schedule alerts in Data health · December 28, 2026

Only validated Shown starts after the review clock in the original build window qualify. Stale now means the older of the board and weekly timestamps is more than 24 hours behind the clock. Count each game once by which files are stale now. Expiring by kickoff requires both files still within the limit, a kickoff at most 24 elapsed hours away and at least one file over the limit at kickoff. The groups advance before search and exclude each game at its kickoff. Board status retains the file ages projected at kickoff.

## Frozen listing checks · December 28, 2026

Use every original forecast ID absent from the full weekly index, including pending and unverified games. Each deadline is the original scheduled kickoff plus six elapsed hours. Count all deadlines at or before the clock as due, without a 24-hour cutoff. Group all IDs at the earliest later deadline before search. The coverage summary uses the build clock. Performance uses the later of build time and device time.

A missing ID has no weekly file age and cannot contribute to weekly overdue counts. A changed listing still has an ID and stays in schedule review. A recent board alert can concern the same ID and use a different time. Keep those checks separate and retain the existing alert deduplication.

### Timing of archive forecast revisions

In private `audit.archiveForecastChanges` rows, `bothBefore`, `crossedKickoff` and `bothAtOrAfter` partition the sum of `revised`, `retimed` and `retimedAndRevised` by file week. These counts use the two Git committer timestamps and shared scheduled kickoff. Equality with kickoff goes on the at-or-after side. Exclude additions, losses and different matchups from this partition. Older reviews may omit all three fields. Reject incomplete groups, negative or noninteger counts and inconsistent totals.

The optional grid below partitions the same edits by both change type and commit timing. It requires all nine integer counts together. Each row must sum to its change total and each column to its timing total. In each freeze category, a freeze later than the earlier commit can occur only in the first two columns.

| Change total | Both before kickoff | Crossed kickoff | Both at or after kickoff |
| --- | --- | --- | --- |
| `revised` | `revisedBefore` | `revisedCrossed` | `revisedAtOrAfter` |
| `retimed` | `retimedBefore` | `retimedCrossed` | `retimedAtOrAfter` |
| `retimedAndRevised` | `bothEditedBefore` | `bothEditedCrossed` | `bothEditedAtOrAfter` |

When both commit times are available, five additional fields group appearances and disappearances of comparable forecasts. Older reviews can omit this group as a whole.

- `addedBefore` and `addedCrossedKickoff` partition `added` by whether the newer commit preceded kickoff or reached it. The existing `addedAfterStart` count covers additions where even the earlier commit was at or after kickoff. All use the newer forecast’s scheduled start.
- `lostBefore`, `lostCrossedKickoff` and `lostAtOrAfter` partition `lost` using the earlier forecast’s scheduled start. The groups cover both commits before kickoff, only the earlier commit before kickoff, and neither commit before kickoff.

These are overlapping views of the same change totals. The comparison retains no prior forecast values.

### Weekly score rechecks

Optional private `audit.scheduleComparison.scoreRechecks` groups counts by current `week`. Compare the same ID only when ordered team codes and mappings are resolved and agree, the optional provider reference agrees and the same scheduled kickoff is known. Require an earlier listing without a score, a strictly later weekly generation time and a current update at least six hours after kickoff. Compare the generation times of the two listings even when a game moves weeks.

- `crossed` counts missing scores when the earlier update was less than six hours after kickoff, including pregame updates.
- `repeated` counts missing scores when both updates were at least six hours after kickoff.
- `arrived` counts weekly score candidates added after an earlier update at least six hours after kickoff.

The first two groups are subsets of current overdue gaps. Arrivals overlap the ordinary weekly additions, which use the earlier week for moved games. The comparison retains only counts and current week numbers. Review all uses the current gap list independently of earlier membership.

### Revised weekly scores

Optional private `audit.scheduleComparison.scoreRevisions` groups changes to existing weekly scores by `previous_week`, current `week` and `change`. The comparison requires the same ID, ordered teams, team mappings, applicable source references and kickoff. Categories are `winner_reversed`, `same_winner`, `became_tie`, `tie_removed` and `tie_score_changed`. Both ties must have different scores to count as a revision.

Each group splits into `verified`, `unconfirmed` and `conflict` using the current weekly and original archive evidence. Totals by earlier week reproduce `events.revised`. Cross-week edits also count toward `events.moved`. Edits and additions together cannot exceed the available finals in each current week and evidence category. The summary contains no IDs, scores or prior grades. Older comparisons may have only the revised total.

### Withdrawn weekly scores

Optional private `audit.weeklyWithdrawals` maps an event ID to its earlier week. Each ID must still have the same matchup and kickoff under the weekly comparison rules, with a score in the earlier file and none in the current one. Totals reproduce `events.withdrawn` by earlier week. Moves across weeks share the `events.moved` limit with revisions.

The current weekly index supplies the destination week. The notebook check supplies the archive status. Only **Score recorded** leaves the weekly final as the sole missing evidence. At six hours after kickoff the event must have a corresponding overdue gap. Coverage groups by both weeks, check time and evidence needed. Older comparisons can omit the links.

### Verification of added weekly scores

Optional private `audit.scheduleComparison.scoreArrivals` groups `events.arrived` by **current** `week`. The earlier file can predate kickoff. An unchanged generation time still triggers the separate file conflict check. Games with a new ID or changed matchup stay outside this comparison.

- `verified` counts current weekly finals that agree with a unique original archive score for the same matchup.
- `conflict` counts two usable scores that disagree.
- `unconfirmed` counts the remaining arrivals without usable archive confirmation.
- `additional` is the subset of `unconfirmed` at least 24 hours past kickoff without an unresolved frozen result alert or a scored archive matchup conflict.

The first three counts sum across weeks to the number of weekly additions. Within each week they include any `scoreRechecks.arrived` games. Only `additional` contributes a new result alert.

Optional private `audit.scheduleComparison.scoreArrivalTiming` splits the same `verified`, `unconfirmed` and `conflict` counts by current `week` and `timing`. For a newer weekly file, use the earlier listing’s file generation time relative to scheduled kickoff. Categories are `before_kickoff`, `at_kickoff`, `first_six_hours` (strictly between kickoff and six hours) and `six_hours_or_later`. The last category must total exactly `scoreRechecks.arrived` for that week. An unchanged or older timestamp takes precedence as `current_not_newer`, including across week moves. The comparison stores no prior timestamps or event IDs in these rows.

Optional private `audit.weeklyArrivalGaps` maps each newly scored, unresolved event ID already in `audit.gaps` to one of the five timing labels above. The gap supplies the current week and evidence type. Each link must match one weekly final, and the linked totals must reproduce the unconfirmed and conflicting counts for each week and timing. Verified games have no links. Omit the map when no additions need review. Command output retains only aggregate counts.

## Added archive scores and weekly evidence

With a previous board, optional `audit.archiveArrivals` partitions the `added` count of each affected `archiveScoreChanges` file week. The comparison counts records, including separate keys for a duplicate ID. The reference time is the build time.

- `ambiguous` means the full archive scan found more than one occurrence of the event ID. This takes precedence over weekly evidence.
- `missing` means no weekly ID. `different` means kickoff or ordered team codes could not be matched.
- `waiting` and `overdue` count matching games without a weekly final before and from the six-hour deadline respectively.
- `verified` and `conflict` distinguish agreement and disagreement with a matching weekly final. The counts say nothing about forecast eligibility.

Optional private `audit.archiveArrivalGaps` maps exact event ID strings to integer archive file weeks, including zero. It covers only the `overdue` and `conflict` groups above. A link requires a unique original archive score, the same ordered teams and kickoff in the weekly listing, and a known archive file week. The schedule week comes from the linked result gap. Coverage reconciles both groups to the file totals and prints only counts by archive and schedule week. Missing mappings leave the general filters available.

## Archive scores without timed weekly listings

Optional private `audit.archiveScheduleGaps` lists unique original archive records with complete scores, resolved opposing codes and a known elapsed kickoff. Each row contains only the event `id`, archived kickoff `time`, `archiveWeek` and weekly `week`. Rows sort by kickoff and then ID. A null weekly week means no listing. A numbered week, including zero, means the listing lacks a confirmed time. A null archive week means the archive file index failed filename or header validation.

The six-hour check uses the archived time at build. The command line groups counts by archive file week and shows the next deadline including ties. Existing game alerts for the same ID take priority. Separate file review counts still describe revision changes. This check supplies no weekly start, final, or forecast evidence.

## Archive scores conflicting with timed weekly starts

Private `audit.archiveStartConflicts` uses the same archive eligibility rules as `archiveScheduleGaps`. A row requires a timed weekly listing with a different kickoff or ordered team codes, no weekly score and less than six hours elapsed since the weekly kickoff. Future listings qualify. Each row carries `id`, weekly `week` and `time`, and `archiveWeek` and `archiveTime`. The boolean `codesDiffer` compares both team codes in order without retaining archive team names. The archive week can be null if file numbering is uncertain. Rows sort by weekly kickoff and ID. No score enters the rows.

Coverage checks weekly membership, timing and the independent notebook status before counting future starts and starts in the first six hours. The list is absent when empty. A matching ID alone never authorizes a join.

## Direction of archive freeze changes

For a comparison with both board commit times, each private `audit.archiveForecastChanges` row partitions `retimed` into `freezeEarlier`, `freezeLaterThrough` and `freezeLaterAfter`. The corresponding counts for `retimedAndRevised` are `revisedEarlier`, `revisedLaterThrough` and `revisedLaterAfter`.

Earlier means the new freeze minute precedes the old one. Through means a later minute at or before the earlier board commit minute in UTC. After means a later minute beyond that checkpoint. The two After counts together cannot exceed `bothBefore` plus `crossedKickoff`, since both comparable records require a pregame freeze. Older comparisons can omit all six counts. Probability-only edits and changed matchups stay outside this breakdown.

## Combined weekly refresh time

For a weekly file needing a refresh in the next 24 hours, the schedule minimum is the latest affected kickoff in that window minus 24 elapsed hours. If the same week has overdue starts, the combined minimum is the later of the schedule minimum and the latest overdue kickoff plus six elapsed hours. Equality qualifies. The first affected kickoff remains an exclusive deadline.

Use only timed weekly listings with no weekly score that reached six hours by build time. An archive score alone does not remove a listing. Unverified weekly finals already have a score and stay out. The report derives these times from existing review fields.

## Archive scores on different matchups

Optional `audit.gaps[].archiveMatchupScored` is present only as boolean true. It requires a unique original archive entry with a complete score, an elapsed kickoff and resolved opposing codes. The weekly ID matches, but the kickoff or ordered team codes differ. The existing `archiveMatchup` retains schedule fields only. Neither score enters the gap. Absence of the flag in an earlier review says nothing about score availability.

Coverage groups this subset by weekly week and separates overdue starts from unverified weekly finals. The counts overlap the ordinary result gaps. They cannot establish score agreement or disagreement.

## Archive origin changes

Optional private `audit.archiveOriginChanges` compares the validated `backfilled` flag for the same file and game key in both board revisions. A missing NFL flag means original. College records require a boolean. Each affected file `week` carries four disjoint counts.

- `toOriginal` and `toReconstructed` count changes to the indicated label with matching event IDs, ordered team codes and exact kickoff instants.
- `unmatchedToOriginal` and `unmatchedToReconstructed` count the same directions when schedules differ or either one lacks a usable kickoff or two resolved teams.

Counts refer to archive keys. Repeated college event IDs retain their existing ambiguity exclusions. New, removed and moved keys cannot establish a change of origin across files.

## Six-hour checks before the weekly refresh deadline

For each weekly file requiring a refresh in the next 24 hours, count timed listings without a weekly final where build time < kickoff + six hours < first affected start. The count includes ties and starts whose file will still be fresh at kickoff. The board has no weekly score reminders. The page advances the affected starts with the device clock and marks reminders reached since build separately from overdue results at build. This adds no stored fields or grading evidence.

The combined file window includes all overdue checks at build plus those later reminders strictly before the deadline. The minimum generation time is the later of the schedule minimum and the last included check. The upper bound for obtaining the file is exclusive. The schedule minimum can advance as later kickoffs enter the rolling day.

Separate checks use the same weekly file and fall from the first affected kickoff through the end of the next 24 elapsed hours, inclusive at both ends. The first group counts every tie at the exact instant. These checks already appear in the daily score plan. The device clock reclassifies remaining checks when a refresh deadline enters the daily plan or passes. Neither group supplies a result.

## New forecast exclusions

With a previous board, `audit.newExclusions` appears only for a league with newly flagged UTC minutes. `through` counts distinct additions at or before the previous commit and `later` counts the rest. `liveMinutes` counts additions matching at least one live row in the previous league log. `liveRows` counts all such rows, including multiple games at one minute. Backfills and rows appended since that commit do not contribute. No event keys, flag reasons or individual times enter this summary.

Newer comparisons add five aggregate counts. `freezeMinutes` counts distinct newly flagged minutes with complete original pregame probability records in the earlier archive. `freezeRecords` counts those records with unique event IDs across all earlier files, including games without scores. `ambiguousRecords` counts otherwise matching records separately if their event ID repeats, even on a reconstructed row.

`sharedMinutes` is the intersection of live and unique freeze minutes. `sameMatchup` counts unique freeze records with at least one earlier live row at that minute matching the archive game ID, ordered team codes and exact kickoff. The row and freeze can both appear in one minute without describing the same event. These counts never change the number of newly flagged minutes.

## Score reminders for archive additions

In private reviews, `audit.archiveWaiting` maps the weekly event ID to the archive file week for a newly added original score with a matching kickoff and ordered teams but no weekly final. Membership requires kickoff strictly before build time and the six-hour threshold strictly after it. An unresolved game at the threshold belongs to `archiveArrivalGaps`. The schedule week comes from the weekly listing. The coverage log groups counts by check time and both weeks without exposing IDs or scores.

## Forecast availability across kickoff

Private `audit.archiveKickoffs` counts records by archive file `week` when the earlier commit precedes kickoff and the later commit reaches or passes it. Both versions must have an original listing with the same key, event ID, resolved ordered teams and kickoff in that file. Count records even when a weekly event ID repeats. Omit weeks without qualifying records.

`records` sums five mutually exclusive counts. `unchanged` and `edited` compare the three exact decimal probabilities and recorded freeze minute when both forecasts are complete and frozen before kickoff. `earlierOnly`, `laterOnly` and `neither` describe completeness on just one side or on neither. A missing field also covers older reviews and comparisons without both commit times. These counts carry no grading or publication status.

## Overdue result timestamps

Private football reviews with overdue weekly scores and a known board commit include `audit.boardCommittedAt` in UTC. Compare this time and the weekly generation time independently with scheduled kickoff plus six hours. Equality counts as reaching the check. The audit also records `boardDataGeneratedAt`, the selected board snapshot clock, so a later commit that only changes market lines or availability cannot be mistaken for a newer forecast snapshot. Older reviews without these timestamps omit this comparison.

Optional `audit.sameScoreFiles` stores the earlier board commit time in `previous` and maps event IDs to archive file weeks in `files`. Each event has a unique original match on ID, ordered teams and kickoff with **No score**. The file is identical in the two selected revisions and the six-hour check lies strictly after the first commit and at or before the second. This subset overlaps the timing groups. Coverage emits only aggregate counts, weeks and times.

## Ungraded forecasts awaiting a weekly final

Optional private football `audit.pendingForecasts` maps weekly event IDs to fixed labels. When present in new reviews, it covers exactly the starts at or before build time that lack a weekly score and have a unique original archive match on ID, ordered resolved teams and kickoff. An archive score alone leaves the game pending. Look up the live log by the archive game ID, which can differ from the weekly ID.

A label gives the first failed freeze, live log or probability check. Otherwise it describes the latest eligible live entry at or before the freeze as **Earlier live match**, **Same-minute live match** or **Latest live matchup differs**. The last case requires an earlier matching entry. No score, forecast value or publication timestamp is stored in this field.

Recent kickoff counts still exclude starts exactly 24 hours old. At that boundary, separate coverage lines count the checks by weekly week, evidence needed and label. The overdue filter covers matching starts at least six hours old. Earlier builds limited forecast checks to recent kickoffs. Rebuild before interpreting an absent label for an older game.

## Schedule revision time

Private football collection stores `scheduleCommittedAt` by league in local revision metadata. Each league’s `audit.scheduleCommittedAt` contains only its own UTC commit time. Reviews with this metadata also retain `audit.boardCommittedAt` when available even without overdue scores. Older reviews can omit these fields.

For each file in the daily refresh plan, compare generation time and the corresponding commit with the last affected kickoff minus 24 hours. For an overdue weekly score, use the scheduled kickoff plus six hours and the schedule commit. A warning requires generation strictly before the target and a recorded commit at or after it. These comparisons supply no score, grade or evidence of a file change.

### Identical weekly files at two schedule commits

Optional private `audit.scheduleComparison.identicalFiles` records the earlier UTC commit time in `previous` and sorted, unique populated week numbers in `weeks`. It requires two strictly increasing commit times. These weeks are a subset of `same` and exclude timestamp conflicts, new files and pending rounds. Equal file times alone cannot populate this field.

For overdue games, the file must predate kickoff plus six hours and the current schedule commit must reach that instant. The check was already due if the earlier commit also reached it. Otherwise it is newly due. Both groups overlap the existing schedule lag counts. The daily refresh plan compares the same file with the last affected kickoff minus 24 hours. No counts enter grading.

### Games without scores in two versions of a changed archive

Private `audit.changedArchiveGaps` stores the earlier board commit in `previous` and maps current gap IDs to archive file weeks in `files`. It requires two distinct, time-ordered commits, a changed file and the same original archive key, event ID, kickoff and ordered teams in both revisions. Each must have **No score**. A missing results container, incomplete or invalid score, duplicate event ID or reconstruction cannot establish this match.

The current weekly listing must match the archive and remain in result gaps. The six-hour check must fall at or before the later board commit. A check at or before the earlier commit was already due. Coverage groups the rest as newly due and separates missing archive confirmation from games needing both sources. These are subsets of existing gaps. No earlier scores or forecast values enter the field.
