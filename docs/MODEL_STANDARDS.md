# Forecast gates

Freeze event ID, cutoff, model and feature versions, market time, availability, weather, uncertainty, output, coverage and lineage. Enforce latest input availability ≤ forecast time < kickoff. Corrections append. Exclude invalid builds with counts. Segregate reconstructed rows. Handle ties explicitly before defining targets.

Use walk-forward training, an untouched final holdout, simple and same-time market benchmarks and a full schedule denominator. For binary outcomes check finite probabilities in [0,1], mean squared probability error (Brier), log loss and reliability bins with uncertainty. For scores report MAE, RMSE and interval coverage. Publish negative results, drift, exceptions and sample sizes. No claims based on selected flags. See [Gneiting and Raftery](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf).

## Implemented retrospective validation

Only archived games with a matching final in the weekly schedule, consistent side codes, exact kickoff time and matching scores can enter. Reject duplicate college event IDs across the archive, backfilled games, known-bad timestamps and unavailable outcomes. IDs and scores from two pipelines may depend on shared upstream sources.

- Probability cohort uses the recorded freeze strictly before kickoff and requires a valid live log at or before that freeze. Exclude ties and any non-finite or out-of-range probability. Score the same rows for raw, adjusted and market. Report binary Brier, natural log loss with a 1e-15 floor on the realized probability, and five equal-width calibration bins. Home denotes the designated side even at neutral venues.
- Point cohort uses the last valid live row at least one hour before kickoff. Home margin equals home points minus away points. Positive market spreads in these logs mean a home advantage. Use identical rows for raw, projected and market margin and total. Reject partial fields. The change study compares adjusted margin errors on the same subset at both cutoffs. This subset requires a matching entry at least 24 hours out with a finite adjusted margin. The one-hour and 24-hour selections may be the same entry. Retain these games with zero movement and disclose the count. Check identity and required values after selecting each cutoff row. Never substitute an older row when the selection fails.
- Calendar sensitivity omits each UTC ISO week in turn and reports the range of adjusted minus market mean Brier errors. Few weeks, correlated teams, coverage gaps, changing versions and shared market information rule out strong claims. Revisions need not correspond to every build because the source records changes.
- No refit or tuning took place. This is output replay. An independent walk-forward training audit still needs versioned raw features with actual availability times, model versions, reproducible preprocessing and an untouched holdout. Keep operational probabilities off the public page.

## First prospective panel · 2026-12-13

The review fixes upstream board commit 3b362739ef50d66232cc650d01b57ead6c01eb13 and SHA-256 digests of its two published board files. At 14:07:16 UTC on December 13, 2026, 30 NFL and 37 college football board games had kickoffs after the observation cutoff. Every qualifying event stays in the denominator. The earlier, completed college game is out of scope. Markets are taken from the same frozen rows as their forecasts. Generation times vary by league. Lead time varies by event. Do not combine this panel with the retrospective score.

Primary comparison is adjusted home-win Brier versus the market on identical non-tied outcomes, by league. Raw Brier, log loss and calibration are secondary diagnostics. Lower values are better. Scores require the original event ID, same kickoff and team order and an outcome independently matched across the weekly and board files. Those sources can share providers. Ambiguous IDs, schedule changes, ties, missing reports and unverifiable finals are reported outside scoring. College postseason games may remain unverifiable if the weekly source never adds those events. Do not substitute a convenient source or a newer forecast. Never treat missing results as zero errors.

The normal local refresh fetches the frozen pair and rechecks digests. Modified source bytes fail the build. An older pinned replay without the frozen files has no forward result. Local refresh requires no hosted scheduler. This is an output-level holdout, with no assertion about training code, chain of custody before publication or unverifiable timestamps. Preserve the protocol and label future cohorts separately.

### Reviewing individual outcomes

The private Performance view lists each frozen matchup once with its original kickoff, status and reason. Search by team code or reason and filter by status. Before kickoff, a missing weekly listing is flagged within Pending. After kickoff it becomes Unverified until the required sources agree. A changed kickoff or team order takes precedence over Pending. Archive scores must be finite numbers. Boolean values cannot stand in for 0 or 1. A tie remains in the panel and outside binary scoring. Filters affect only the visible rows.

### Weekly report clocks in the frozen review

Performance shows the weekly file's generation time separately from the scheduled kickoff and the original forecast time. After kickoff, an unscored matching listing distinguishes a file generated before, exactly at or after kickoff. A missing listing has no weekly timestamp. The evaluator also enforces the schedule adapter's existing requirement that a score must come from a weekly file generated strictly after kickoff and no later than the build.

At build time, flag a missing weekly score once six hours have elapsed since scheduled kickoff. This flag applies only to a matching weekly listing. Changed schedules, absent listings, invalid future timestamps and scores awaiting archive agreement remain separate. A flag cannot establish game completion. It never changes eligibility, replaces an outcome or adds an error to the scoring sample. Status and reason filters intersect with the text search and leave the full panel intact.

### Comparing dispositions

The private review carries the checked snapshot digest and original event IDs. Compare only earlier builds with the same league, season, digest, cutoff, forecast generation time and complete membership. Check each disposition against that build's weekly fixtures and verified outcomes, then reconcile graded and excluded counts. Each changed event appears once. Entering or leaving the binary sample takes priority, followed by a change in the verified winner, status, reason or delay flag. A switch to a tie withdraws a binary grade. A changed score with the same winner leaves the binary grade intact.

The earlier review is user-supplied evidence for inspection only. Structural checks cannot certify its provenance. No imported probability, score or metric is used to recompute the current evaluation. The comparison runs in memory and disappears when leaving the view.

### Retrospective probability exclusions by game

For each verified final, check ties first. A missing freeze, a freeze at or after kickoff and a flagged freeze all retain the archive category Invalid freeze. If the freeze qualifies, check the same archive game ID for eligible live log entries. Distinguish none, entries without a matching kickoff and ordered teams, and matching entries that all came after the freeze. Each retains the archive category No prior live log. One matching entry at or before the freeze suffices. Check the three probabilities last. These counts explain the existing sample and leave point scoring and the original prospective cohort independent.

### Forecast source checks

Validate the shared known-bad file before choosing a league. Each exclusion needs a valid UTC minute and an exact `nfl` or `cfb` label. Apply the exclusion only to its league. The forecast log distinguishes `live` and `backfill`. Only live rows can qualify. Reconstructed rows still count toward the log exclusions. Unknown values stop refresh because skipping a later row could change the forecast selected at a cutoff.

For a current 2026 refresh, read the shared exclusion file at the same fixed board revision as the first prospective panel. Every distinct league and UTC minute in that file must still be excluded in the current file. Order, descriptions, duplicate rows and the optional UTC suffix do not affect membership. Extra flags remain effective. This protects the original retrospective exclusions without changing prospective grades. It cannot detect removal of a flag first added after the baseline revision. A pinned replay keeps its own exclusions.

At the same revision, compare both football forecast logs through the cutoff minute, including reconstructed and flagged entries. Preserve every cell and row count per game, ignoring row and column order and the optional UTC suffix on the recording minute. Validate each game ID against the season, numeric week and ordered teams. An existing ID must retain its entire history. Only college IDs may move to a different week, with a unique one-to-one match of all other fields across the entire history. Report only the number of moved IDs. This check supplies no mapping for grading. It cannot detect changes confined to later entries or prove when a forecast was first published.

With `--since-board`, apply the same history and exclusion checks a second time against the supplied board commit. Its Git committer time must be at or after the original cutoff and no later than the current board commit or the review clock. Reject a comparison log containing entries after its own commit time. The current log may add entries starting in the following UTC minute. Keep every previous exclusion even when its reason changes. Use a previously reviewed full revision ID. Commit times alone cannot establish ancestry, publication time or the absence of intervening edits that were later reversed. These checks never transfer a forecast or grade between IDs.

Check the archive origin flags across all weeks before accepting a final. College entries require a boolean `backfilled` field. NFL originals may omit it. In either league, an explicit true marks a reconstructed entry and false marks an original. A malformed flag stops the review. Duplicate event identities retain the existing ambiguity exclusion even when one occurrence is reconstructed. Original status alone cannot verify a result.

College archive event IDs must be JSON integers or strings of one to 40 ASCII digits. Validate the type before matching to weekly IDs. Decimal and exponent notation can render as an integer string and cannot establish identity.

For current and pinned Git refreshes, use the selected board revision’s committer time as an upper bound for the presence of an archive score. A unique original entry with a complete valid score and parseable kickoff requires a commit strictly after that kickoff and no later than review. Apply this check even when the weekly score is missing. The commit time cannot establish when the score first appeared, whether it is final or whether it is correct. Continue to require schedule, identity and weekly score agreement.

Require exact whole archive scores within the supported range before comparing either side to the weekly final. Check the three retrospective probabilities against the inclusive range from zero to one before conversion to floating point. A missing or malformed probability group receives the existing Invalid probability exclusion if the game passes the earlier checks. Preserve any verified final and independent point evaluation.

### Point forecast arithmetic

Use the same paired games and metrics for all six one-hour fields. When the mean of squared errors overflows or falls below the normal floating-point range, divide the errors by their largest absolute value before squaring, then multiply the root mean square by that scale. All-zero errors yield zero. This preserves finite adverse errors without clipping. If subtracting the selected margins yields a nonfinite change, record one invalid 24-hour comparison. Keep the one-hour errors, verified outcome and independent probability checks.

## Retrospective football identity checks

After excluding reconstructed, flagged and late rows, require the exact season text and a valid board game ID before grouping live entries. The key contains the season, a two-digit week and two uppercase team codes separated by underscores. College codes also permit internal hyphens and ampersands. The maximum key length is 40 characters. Preserve the key exactly. Review any new source format before extending the accepted syntax.

Archive seasons must be matching JSON integers. Each board key must match its embedded ID and be unique across files. Check all keys before verification and require each archive file to match its first-pass digest on replay. A mismatch stops the review. This check detects changes during evaluation and cannot establish the authenticity of the upstream data.

The board key does not establish a weekly matchup. Continue to check ordered team fields and exact kickoff, retain ambiguous college event IDs as exclusions and keep week differences visible. The original prospective selection and scoring rules are unchanged.

### Evidence from repeated evaluations

Each successful `evaluate` call replaces the supplied verification set, per-event checks, archive entries and week diagnostics with evidence from that call. Use a separate dictionary for checks and archive entries. If source validation, replay or metric calculation fails, the caller retains the prior state. Treat it only as evidence for the earlier inputs. Never grade the new weekly file after a failed call.

A disagreement or missing score on a later successful review removes the earlier verification. Reinstatement requires matching evidence again. Historical reviews keep their original counts. This behavior does not change the scoring protocol, exclusions or frozen membership.

## Verification between evaluation and prospective review

The weekly score must contain two integers from 0 through 150. Before grading or excluding a tie, the season review checks the verified ID, the agreement decision, the original archive matchup and the exact pair confirmed by evaluation. The pair stays in memory and adds no fields to the exported review. A correction needs a fresh evaluation even if the winner is unchanged. Missing scores, schedule changes, pending games and ineligible timestamps keep their existing dispositions.

Direct calls to the review helper without the optional evidence maps rely on caller-supplied verified IDs. Only the season path with both maps checks the full chain.

## Replay input requirements

For every nonmissing weekly score, provide the kickoff in `time` and the weekly update in `generated` as timezone-aware datetimes. The update must be strictly after kickoff and at or before the evaluation clock. This applies even to candidates missing from the archive. A valid weekly timestamp alone cannot verify a result.

From the observation cutoff, the normal 2026 refresh requires both original panels, 30 NFL games and 37 college games. For local season builds supplying a `forward` directory, include both frozen files. A partial pair stops the build before the page or coverage summary is produced. Historical inputs with no frozen directory can still be reviewed without a prospective result. The requirement does not extend the cohort to other seasons.

### Recorded lead times for point forecasts

Apply each cutoff to the kickoff in the live log. Check the selected entry against the verified kickoff and ordered teams before using any values. Count selected schedule mismatches once per stage under teams only, kickoff only or both. These categories partition the existing matchup exclusions.

For included entries, measure elapsed UTC time from the selected log minute to the verified kickoff. Group lead times at 1, 6, 24 and 48 hours, including the lower boundary of each range. Only the last two groups can occur at the 24-hour cutoff. An entry selected at the one-hour cutoff with at least 24 hours of lead time must also be the selected 24-hour entry. Reconcile that count with reused entries. These groups describe the timing of recorded changes and impose no new eligibility limits.

### Frozen forecast checks before saving

After checking the weekly results and individual dispositions, the private build reads both original files again and verifies their digests. It matches every post-cutoff game to one audit row by event ID, ordered opponents and kickoff. A replacement game cannot fill a missing slot even if it has a verified score.

The check rebuilds the paired sample from the original matchups and the verified weekly index, independently of the reported grade flags. It checks each source in order against the unrounded Brier score, log loss and five calibration groups, including group membership counts and the means of probabilities and outcomes. An empty sample must have no metrics. The check cannot change grades, restore withdrawn scores or establish forecast quality.

### Retrospective probability report reconciliation

Before replacing result evidence, compare each unrounded Brier score, log loss and calibration group with a separate calculation over the immutable paired sample. Verify the raw, adjusted and market columns in display order. An empty sample must have no metrics. Check that every included game has one UTC date and that the date agrees with the archive kickoff.

For at least two UTC calendar weeks, check the number of weeks, full adjusted minus market Brier difference and both ends of the range after dropping each week in turn. Use Monday dates to verify the ISO week calculation across year boundaries. Retain each game's weight when weeks have different numbers of games. Fewer than two weeks must yield no sensitivity estimate. This checks the reported arithmetic on the selected games. It cannot establish input provenance, independent training or predictive advantage.

## Archive forecast comparisons

The optional board comparison checks original retrospective probability records before any requirement for a verified final. Require a resolved team pair, known kickoff, strictly earlier recorded freeze minute and valid raw, adjusted and market probabilities. Compare the exact recorded numbers within each file and game key. A changed event ID, kickoff or team order prevents a direct forecast comparison. A new comparable record counts separately if the earlier commit was already at or past kickoff.

This diagnostic checks records, including those that may fail the live log, uniqueness or exclusion checks for grading. It cannot prove when a forecast became available, establish a prediction history between commits or authorize any grade. Never insert a previous probability into the current evaluation. The original prospective cohort remains independent.

### Archive evidence at each board revision

For each unique original event with a known kickoff, reject a pregame freeze minute later than the containing commit. Accept the same UTC minute. Check this even without a weekly listing or a final. Keep existing checks for missing, malformed, flagged and late freezes. The score rule remains strict even at exact kickoff.

With `--since-board`, apply both clock checks independently to each revision. Include deleted weeks on the earlier side and added weeks on the later side. Reuse unchanged files at both times. Resolve duplicate event IDs across the whole revision, counting reconstructed copies toward ambiguity. Reject repeated board keys. No previous score or forecast supplies evidence for a current grade.

For edits to the same matchup, compare both commit times with the shared kickoff. If the earlier commit precedes kickoff and the later one does not, the actual time of the edit relative to kickoff is unknown. Keep every existing review warning.
