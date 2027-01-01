"""Paired, retrospective checks of existing board outputs. No model fitting."""

import csv
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from io import StringIO
from statistics import mean
from sys import float_info

from preflight import (
    CHANGED_INPUT, SourceFormatError, resolved_codes, source_bytes, source_json, utc, valid_college_id,
    validate_weekly_final,
)


FORECAST_TIME = re.compile(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}(?: UTC)?", re.ASCII)


def stamp(value):
    """Board freezes, live entries and exclusion keys use whole UTC minutes."""
    if isinstance(value, str) and FORECAST_TIME.fullmatch(value):
        try:
            minute = datetime.fromisoformat(value.removesuffix(" UTC"))
            return minute.replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    raise SourceFormatError("Invalid forecast timestamp")


def finite(x):
    return type(x) in (int, float) and math.isfinite(x)


def missing_score_reason(event):
    """Describe the weekly source clock without inferring game completion."""
    if event["generated"] < event["time"]:
        return "Weekly file predates kickoff"
    if event["generated"] == event["time"]:
        return "Kickoff-time file missing score"
    return "Post-kickoff file missing score"


def summarize(rows):
    """Each row is (home outcome, raw, adjusted, market), with identical samples."""
    if not rows:
        return []
    if any(
        y not in (0, 1)
        or len(ps) != 3
        or any(not finite(p) or not 0 <= p <= 1 for p in ps)
        for y, *ps in rows
    ):
        raise ValueError("Invalid probability or outcome")
    report = []
    for i in range(1, 4):
        pairs = [(r[0], r[i]) for r in rows]
        bins = []
        for j in range(5):
            group = [(y, p) for y, p in pairs if min(int(p * 5), 4) == j]
            if group:
                bins.append(
                    [
                        j,
                        len(group),
                        mean(p for y, p in group),
                        mean(y for y, p in group),
                    ]
                )
        report.append(
            dict(
                brier=mean((p - y) ** 2 for y, p in pairs),
                loss=mean(-math.log(max(1e-15, p if y else 1 - p)) for y, p in pairs),
                bins=bins,
            )
        )
    return report


def _require_probability(condition):
    if not condition:
        raise SourceFormatError("Inconsistent probability report")


def _check_summary(report, pairs):
    """Reconcile one displayed source independently of the scoring accumulator."""
    _require_probability(isinstance(report, dict) and set(report) == {"brier", "loss", "bins"})
    errors, losses = [], []
    groups = defaultdict(list)
    for probability, home_win in pairs:
        _require_probability(finite(probability) and 0 <= probability <= 1)
        errors.append((probability - home_win) ** 2)
        actual = probability if home_win else 1 - probability
        losses.append(-math.log(max(actual, 1e-15)))
        groups[min(4, int(5 * probability))].append((probability, home_win))
    _require_probability(finite(report["brier"]) and report["brier"] == mean(errors))
    _require_probability(finite(report["loss"]) and report["loss"] == mean(losses))
    bins = report["bins"]
    _require_probability(isinstance(bins, list) and len(bins) == len(groups))
    for bucket, row in zip(sorted(groups), bins, strict=True):
        _require_probability(isinstance(row, list) and len(row) == 4)
        index, count, prediction, frequency = row
        probabilities, outcomes = zip(*groups[bucket])
        _require_probability(type(index) is int and index == bucket)
        _require_probability(type(count) is int and count == len(outcomes))
        _require_probability(finite(prediction) and prediction == mean(probabilities))
        _require_probability(finite(frequency) and frequency == mean(outcomes))


def check_probability_reports(reports, rows):
    """Validate all sources in display order against the same paired outcomes."""
    _require_probability(all(len(row) == 4 and type(row[0]) is int and row[0] in (0, 1) for row in rows))
    _require_probability(isinstance(reports, list) and len(reports) == (3 if rows else 0))
    for column, report in enumerate(reports, 1):
        _check_summary(report, ((row[column], row[0]) for row in rows))


def _check_retrospective(report, rows, days):
    """Check the displayed dates and leave-one-week-out results before returning evidence."""
    _require_probability(type(report["n"]) is int and report["n"] == len(rows) == len(days))
    _require_probability(report["start"] == min(days, default=None))
    _require_probability(report["end"] == max(days, default=None))
    check_probability_reports(report["evaluations"], rows)

    # Group by Monday's date independently of sensitivity's ISO week numbers.
    # Each retained game has equal weight, even across weeks of different sizes.
    by_week = defaultdict(list)
    for day, (outcome, _, adjusted, market) in zip(days, rows, strict=True):
        kickoff = date.fromisoformat(day)
        monday = kickoff - timedelta(days=kickoff.weekday())
        by_week[monday].append((adjusted - outcome) ** 2 - (market - outcome) ** 2)
    result = report["sensitivity"]
    if len(by_week) < 2:
        _require_probability(result is None)
        return

    def average_without(omit=None):
        return mean(value for week, values in by_week.items() if week != omit for value in values)

    _require_probability(isinstance(result, list) and len(result) == 4)
    count, delta, low, high = result
    _require_probability(type(count) is int and count == len(by_week))
    _require_probability(all(finite(value) for value in (delta, low, high)))
    omitted = [average_without(week) for week in by_week]
    _require_probability((delta, low, high) == (average_without(), min(omitted), max(omitted)))


def sensitivity(rows, days):
    """Range of paired Brier differences after dropping one UTC calendar week."""
    _require_probability(len(rows) == len(days))
    weeks = [datetime.fromisoformat(d).isocalendar()[:2] for d in days]
    groups = set(weeks)
    if len(groups) < 2:
        return None
    delta = [(r[2] - r[0]) ** 2 - (r[3] - r[0]) ** 2 for r in rows]
    diffs = [mean(x for x, w in zip(delta, weeks) if w != omit) for omit in groups]
    return [len(groups), mean(delta), min(diffs), max(diffs)]


@dataclass(frozen=True)
class ArchiveEntry:
    label: str
    kickoff: datetime | None = None
    away: str | None = None
    home: str | None = None
    # Only populated after agreement. Never retain an unverified archive score.
    confirmed: tuple[int, int] | None = field(default=None, repr=False)
    pending_forecast: str | None = field(default=None, repr=False)
    freeze_timing: str | None = field(default=None, repr=False)


def _archive_decimal(token):
    # A binary float could turn a fractional score into a matching integer
    # or an out-of-range probability into an endpoint.
    try:
        return Decimal(token)
    except InvalidOperation:
        # An exponent outside Decimal's limits cannot establish a valid value.
        return math.nan


def _archive_week(file, digests, file_hashes=None):
    """Replay only the bytes used to establish archive identity and counts."""
    raw = source_bytes(file, file_hashes)
    if file_hashes is None:
        # Older folders can only compare the two reads with each other.
        digest = sha256(raw).digest()
        if digests.setdefault(file, digest) != digest:
            raise SourceFormatError("Archive changed during evaluation")
    return source_json(raw, parse_float=_archive_decimal)


def _archive_in_range(value, upper):
    return type(value) in (int, float, Decimal) and 0 <= value <= upper


def _archive_probabilities(win):
    if not isinstance(win, dict):
        return None
    values = [win.get(k) for k in ("raw", "adj", "market")]
    if not all(_archive_in_range(p, 1) for p in values):
        return None
    return tuple(map(float, values))


def archive_entry(game, results):
    """Keep only availability and matching keys, even without a weekly final."""
    try:
        kickoff = utc(game.get("kickoff"))
    except (TypeError, ValueError, OverflowError):
        kickoff = None
    result = results.get(game["id"], {}) if isinstance(results, dict) else None
    if not isinstance(results, dict):
        label = "Results unavailable"
    elif not isinstance(result, dict):
        label = "Invalid score"
    else:
        scores = [result.get("away_score"), result.get("home_score")]
        if scores == [None, None]:
            label = "No score"
        elif None in scores:
            label = "Incomplete score"
        elif all(
            _archive_in_range(v, 150) and int(v) == v for v in scores
        ):
            label = "Score recorded"
        else:
            label = "Invalid score"
    return ArchiveEntry(label, kickoff, game.get("away"), game.get("home"))


def _archive_clock_issue(game, entry, committed):
    """Check evidence against its own revision, before any weekly score join."""
    if entry.kickoff is None:
        return None
    if entry.label == "Score recorded" and committed <= entry.kickoff:
        return "score at or before kickoff"
    if game.get("frozen_at"):
        try:
            frozen = stamp(game["frozen_at"])
        except SourceFormatError:
            # Leave malformed and post-kickoff freezes to the existing checks.
            return None
        if committed < frozen < entry.kickoff:
            return "freeze after board commit"
    return None


class ArchiveCheckpoint:
    """Resolve identity across the earlier revision without retaining scores."""

    def __init__(self, league, season, committed, *, flagged_rows=None):
        self.league = league
        self.season = season
        self.committed = committed
        self.keys = set()
        self.issues = {}
        self.flagged_rows = flagged_rows or {}
        self._duplicates = set()
        self._matches = []

    def observe(self, gid, event_id, game, entry):
        if gid in self.keys:
            raise SourceFormatError("Duplicate archive game ID")
        self.keys.add(gid)
        # Even a reconstructed copy makes the event ID ambiguous across weeks.
        if event_id in self.issues:
            self._duplicates.add(event_id)
        if entry is None or event_id in self.issues:
            self.issues[event_id] = None
        else:
            self.issues[event_id] = _archive_clock_issue(game, entry, self.committed)

    def unique_event(self, event_id):
        """Use only after all earlier files, including unchanged ones, were scanned."""
        return event_id in self.issues and event_id not in self._duplicates

    def observe_freeze(self, gid, event_id, entry, frozen):
        # A later archive file may still invalidate this event's identity.
        if frozen <= self.committed and frozen in self.flagged_rows:
            key = (gid, entry.kickoff, entry.away, entry.home)
            self._matches.append((event_id, frozen, key in self.flagged_rows[frozen]))

    def exclusion_summary(self):
        """Summarize only earlier evidence after resolving duplicates across weeks."""
        live = {minute for minute, rows in self.flagged_rows.items() if rows}
        freezes = Counter()
        exact = 0
        for event, minute, matched in self._matches:
            if event not in self._duplicates:
                freezes[minute] += 1
                exact += matched
        through = sum(minute <= self.committed for minute in self.flagged_rows)
        return dict(
            through=through, later=len(self.flagged_rows) - through,
            liveMinutes=len(live), liveRows=sum(rows.total() for rows in self.flagged_rows.values()),
            freezeMinutes=len(freezes), freezeRecords=freezes.total(),
            sharedMinutes=len(live.intersection(freezes)), sameMatchup=exact,
            ambiguousRecords=len(self._matches) - freezes.total(),
        )

    def unchanged(self, raw, current_time=None):
        _, forecasts, origins = _archive_records(raw, self.league, self.season, checkpoint=self,
                                                  compare=current_time is not None or bool(self.flagged_rows))
        if current_time is not None:
            return _kickoff_coverage(origins, origins, forecasts, forecasts, self.committed, current_time)

    def verify(self):
        for issue in self.issues.values():
            if issue:
                raise SourceFormatError(f"Previous {self.league.upper()} archive {issue}")


@dataclass(frozen=True, repr=False)
class _ArchiveRecord:
    matchup: tuple
    values: tuple
    frozen: datetime | None = None


def _archive_records(raw, league, season, *, checkpoint=None, compare=True, unscored=None):
    """Collect comparable original records in memory, independent of grading."""
    scores, forecasts, origins = {}, {}, {}
    if raw is None:
        return scores, forecasts, origins
    week = source_json(raw, parse_float=_archive_decimal)
    results = week.get("results")
    for gid, event_id, game in archive_games(week, league, season):
        entry = None if game.get("backfilled") else archive_entry(game, results)
        if checkpoint is not None:
            checkpoint.observe(gid, event_id, game, entry)
        if not compare:
            continue
        # Keep the source flag even when no forecast or result qualifies.
        # Reconstructed rows contribute schedule keys only.
        listing = entry if entry is not None else archive_entry(game, None)
        identity = None
        if listing.kickoff is not None and resolved_codes(listing.away, listing.home):
            identity = event_id, listing.kickoff, listing.away, listing.home
        origins[gid] = (entry is None, identity)
        if entry is None or identity is None:
            continue
        if unscored is not None and entry.label == "No score":
            unscored[gid] = identity
        if entry.label == "Score recorded":
            result = results[gid]
            scores[gid] = _ArchiveRecord(identity, (result["away_score"], result["home_score"]))

        # A final need not be available for a forecast to have changed.
        win = game.get("win")
        if _archive_probabilities(win) is None or not game.get("frozen_at"):
            continue
        try:
            frozen = stamp(game["frozen_at"])
        except SourceFormatError:
            continue
        if frozen < entry.kickoff:
            if checkpoint is not None:
                checkpoint.observe_freeze(gid, event_id, entry, frozen)
            # Compare exact recorded decimals before conversion for scoring.
            forecasts[gid] = _ArchiveRecord(identity, (win["raw"], win["adj"], win["market"]), frozen)
    return scores, forecasts, origins


def _kickoff_coverage(old_origins, origins, old_forecasts, forecasts, previous_time, current_time):
    """Count shared original listings whose scheduled kickoff falls between commits."""
    counts = dict(records=0, unchanged=0, edited=0, earlierOnly=0, laterOnly=0, neither=0)
    for gid in old_origins.keys() & origins.keys():
        rebuilt, matchup = origins[gid]
        if rebuilt or matchup is None or old_origins[gid] != origins[gid]:
            continue
        if not previous_time < matchup[1] <= current_time:
            continue
        old, new = old_forecasts.get(gid), forecasts.get(gid)
        if old is None:
            kind = "neither" if new is None else "laterOnly"
        elif new is None:
            kind = "earlierOnly"
        else:
            kind = "unchanged" if old == new else "edited"
        counts[kind] += 1
        counts["records"] += 1
    return counts if counts["records"] else None


def _origin_changes(before, after):
    """Follow only shared file keys. Two unknown schedules cannot establish a match."""
    counts = dict(toOriginal=0, toReconstructed=0, unmatchedToOriginal=0, unmatchedToReconstructed=0)
    for gid in before.keys() & after.keys():
        old_flag, old_match = before[gid]
        new_flag, new_match = after[gid]
        if old_flag == new_flag:
            continue
        if new_match is not None and old_match == new_match:
            counts["toReconstructed" if new_flag else "toOriginal"] += 1
        else:
            counts["unmatchedToReconstructed" if new_flag else "unmatchedToOriginal"] += 1
    return counts


FORECAST_MATCHUP_FIELDS = frozenset({
    "changedIdentity", "kickoffEarlier", "kickoffLater",
    "oldFreezeAtOrAfterNewStart", "newFreezeAtOrAfterOldStart",
})


# Same-matchup edits only. A later freeze can still be in the earlier
# checkpoint minute, since the archive only records whole UTC minutes.
FREEZE_MOVES = {
    "retimed": ("freezeEarlier", "freezeLaterThrough", "freezeLaterAfter"),
    "retimedAndRevised": ("revisedEarlier", "revisedLaterThrough", "revisedLaterAfter"),
}

# Keep both margins of the same-matchup comparison. Week totals alone
# cannot identify which type of edit spanned a scheduled kickoff.
FORECAST_EDIT_TIMING = {
    kind: dict(bothBefore=prefix + "Before", crossedKickoff=prefix + "Crossed",
               bothAtOrAfter=prefix + "AtOrAfter")
    for kind, prefix in (("revised", "revised"), ("retimed", "retimed"), ("retimedAndRevised", "bothEdited"))
}


def _compare_forecast_starts(counts, old, new):
    """Compare freezes across schedules only for the same event and ordered teams."""
    old_id, old_start, old_away, old_home = old.matchup
    new_id, new_start, new_away, new_home = new.matchup
    if (old_id, old_away, old_home) != (new_id, new_away, new_home):
        counts["changedIdentity"] += 1
    elif new_start < old_start:
        counts["kickoffEarlier"] += 1
        if old.frozen >= new_start:
            counts["oldFreezeAtOrAfterNewStart"] += 1
    else:
        counts["kickoffLater"] += 1
        if new.frozen >= old_start:
            counts["newFreezeAtOrAfterOldStart"] += 1


def _archive_changes(before, after, *, previous_time=None, current_time=None):
    """Count differences within one archive file, never across game keys."""
    added = after.keys() - before.keys()
    lost = before.keys() - after.keys()
    counts = dict(added=len(added), lost=len(lost), revised=0, differentMatchup=0)

    def timing(kickoff):
        if current_time < kickoff:
            return "bothBefore"
        return "crossedKickoff" if previous_time < kickoff else "bothAtOrAfter"

    if previous_time is not None:
        # A checkpoint can establish absence without dating first publication.
        late = sum(after[gid].matchup[1] <= previous_time for gid in added)
        counts.update(added=len(added) - late, addedAfterStart=late, retimed=0, retimedAndRevised=0)
        if current_time is not None:
            # Use the kickoff from the side with a comparable forecast. An
            # incomplete replacement may carry a different scheduled start.
            gains = Counter(timing(after[gid].matchup[1]) for gid in added)
            losses = Counter(timing(before[gid].matchup[1]) for gid in lost)
            counts.update(addedBefore=gains["bothBefore"], addedCrossedKickoff=gains["crossedKickoff"],
                          lostBefore=losses["bothBefore"], lostCrossedKickoff=losses["crossedKickoff"],
                          lostAtOrAfter=losses["bothAtOrAfter"])
            counts.update(bothBefore=0, crossedKickoff=0, bothAtOrAfter=0)
            counts.update(dict.fromkeys(sorted(FORECAST_MATCHUP_FIELDS), 0))
            for fields in FREEZE_MOVES.values():
                counts.update(dict.fromkeys(fields, 0))
            for fields in FORECAST_EDIT_TIMING.values():
                counts.update(dict.fromkeys(fields.values(), 0))
    for gid in before.keys() & after.keys():
        old, new = before[gid], after[gid]
        if old.matchup != new.matchup:
            counts["differentMatchup"] += 1
            if current_time is not None:
                _compare_forecast_starts(counts, old, new)
            continue
        if old.frozen != new.frozen:
            change = "retimed" if old.values == new.values else "retimedAndRevised"
            if current_time is not None:
                earlier, through, after_checkpoint = FREEZE_MOVES[change]
                if new.frozen < old.frozen:
                    counts[earlier] += 1
                elif new.frozen <= previous_time:
                    counts[through] += 1
                else:
                    counts[after_checkpoint] += 1
        elif old.values != new.values:
            change = "revised"
        else:
            continue
        counts[change] += 1
        if current_time is not None:
            phase = timing(new.matchup[1])
            counts[phase] += 1
            counts[FORECAST_EDIT_TIMING[change][phase]] += 1
    return counts


def archive_changes(previous, current, league, season, previous_time, *, current_time=None, checkpoint=None,
                    added_matchups=None, pending_matchups=None):
    """Compare records once. Optionally keep current join keys in memory, never scores."""
    if not isinstance(previous_time, datetime) or previous_time.utcoffset() is None:
        raise SourceFormatError("Invalid previous archive clock")
    if current_time is not None and (
        not isinstance(current_time, datetime) or current_time.utcoffset() is None or current_time < previous_time
    ):
        raise SourceFormatError("Invalid current archive clock")
    compare_pending = (pending_matchups is not None and previous is not None
                       and current is not None and previous != current)
    before, after = ({}, {}) if compare_pending else (None, None)
    old_scores, old_forecasts, old_origins = _archive_records(
        previous, league, season, checkpoint=checkpoint, unscored=before
    )
    scores, forecasts, origins = _archive_records(current, league, season, unscored=after)
    if compare_pending:
        # Require both the same archive key and the full weekly identity.
        pending_matchups.extend(match for gid, match in after.items() if before.get(gid) == match)
    if added_matchups is not None:
        # Keep one entry per added board key, including duplicate college event IDs.
        added_matchups.extend(scores[key].matchup for key in sorted(scores.keys() - old_scores.keys()))
    changes = dict(
        archiveScoreChanges=_archive_changes(old_scores, scores),
        archiveForecastChanges=_archive_changes(old_forecasts, forecasts, previous_time=previous_time,
                                                current_time=current_time),
    )
    if current_time is not None:
        coverage = _kickoff_coverage(old_origins, origins, old_forecasts, forecasts, previous_time, current_time)
        if coverage:
            changes["archiveKickoffs"] = coverage
    flags = _origin_changes(old_origins, origins)
    if any(flags.values()):
        changes["archiveOriginChanges"] = flags
    return changes


def archive_match_issue(entry, kickoff, codes):
    if not kickoff or entry.kickoff != kickoff or [entry.away, entry.home] != codes:
        return "Different kickoff or teams"
    if not resolved_codes(*codes):
        return "Unresolved team codes"
    return None


def archive_status(archive, gid, kickoff, codes):
    """Compare against either the frozen or weekly matchup without grading it."""
    if archive is None:
        return "Not checked"
    entry = archive.get(gid)
    if entry is None:
        return "No entry"
    if entry.label in ("Ambiguous event identity", "Reconstructed archive"):
        return entry.label
    return archive_match_issue(entry, kickoff, codes) or entry.label


class ArchiveWeeks:
    """Week diagnostics only. Never select an archive entry or change a grade."""

    def __init__(self):
        self.files = set()
        self.aligned = set()
        self.rebuilt = set()
        self.originals = set()
        self.original_files = {}
        self.disputed = set()
        self.invalid = False
        self.links = {}
        self.duplicates = {}

    def replace_from(self, completed):
        """Adopt the complete index, including empty diagnostics from a retry."""
        self.files = completed.files
        self.aligned = completed.aligned
        self.rebuilt = completed.rebuilt
        self.originals = completed.originals
        self.original_files = completed.original_files
        self.disputed = completed.disputed
        self.invalid = completed.invalid
        self.links = completed.links
        self.duplicates = completed.duplicates

    def register(self, file, season, header):
        match = re.fullmatch(rf"{season}_w([0-9]{{2}})\.json", file.name)
        if not match or type(header) is not int or int(match[1]) != header:
            # An unidentified file makes claims of absence unsafe.
            self.invalid = True
        else:
            self.files.add(header)

    def observe(self, week, game, linked, *, unique, event_id=None):
        rebuilt = game.get("backfilled", False)
        if not rebuilt:
            self.originals.add(week)
            if unique and event_id is not None:
                self.original_files[event_id] = week
        number = game.get("week")
        if type(number) is not int or number != week:
            self.disputed.add(week)
            if type(number) is int:
                self.disputed.add(number)
        if type(linked) is int:
            # Preserve order and multiplicity, even for repeats in the same file.
            # Do not consult the results dictionary for an ambiguous identity.
            if event_id is not None and not unique:
                self.duplicates.setdefault(event_id, []).append(
                    (week, rebuilt, archive_entry(game, None))
                )
            # Keep every duplicate occurrence, including an aligned one.
            if event_id is not None and (linked != week or not unique):
                row = self.links.setdefault(
                    event_id, dict(id=event_id, week=linked, files=[])
                )
                valid = type(number) is int and 0 <= number <= 99
                row["files"].append(dict(
                    week=week,
                    gameWeek=number if valid else None,
                    reconstructed=rebuilt,
                ))
            if linked != week:
                self.disputed.update((week, linked))
            elif unique:
                if rebuilt:
                    self.rebuilt.add(week)
                else:
                    self.aligned.add(week)

    def differences(self):
        """One row per shared ID with a different archive file week."""
        if self.invalid:
            return None
        return sorted(
            (row for row in self.links.values()
             if any(f["week"] != row["week"] for f in row["files"])),
            key=lambda row: (row["week"], row["id"]),
        )

    def status(self, week):
        if self.invalid or type(week) is not int or week in self.disputed:
            return "uncertain"
        if week in self.files:
            if week in self.rebuilt and week not in self.originals:
                return "reconstructed"
            return "present" if week in self.aligned else "uncertain"
        return "absent" if self.aligned - self.disputed else "uncertain"


POINT_FIELDS = (
    "model_margin", "proj_margin", "market_spread",
    "model_total", "proj_total", "market_total",
)


POINT_NUMBER = re.compile(
    r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?"
)


def _point_number(cell):
    """Do not let float() accept digit separators or silently erase a value."""
    if not isinstance(cell, str):
        raise ValueError("Missing point number")
    token = cell.strip()
    if not POINT_NUMBER.fullmatch(token):
        raise ValueError("Invalid point number")
    value = float(token)
    if not math.isfinite(value) or (value == 0 and not Decimal(token).is_zero()):
        raise ValueError("Unrepresentable point number")
    return value


def _rmse(errors):
    """Keep ordinary rounding and rescale when direct squaring loses range."""
    square_mean = mean(e * e for e in errors)
    if math.isfinite(square_mean) and square_mean >= float_info.min:
        return math.sqrt(square_mean)
    scale = max(map(abs, errors))
    if not scale:
        return 0.0
    return scale * math.sqrt(mean((e / scale) ** 2 for e in errors))


def _point_lead(kickoff, at):
    """Elapsed time from a selected live log entry to the verified kickoff."""
    lead = kickoff - at
    if lead < timedelta(hours=1):
        raise ValueError("Point forecast inside one-hour cutoff")
    for hours in (6, 24, 48):
        if lead < timedelta(hours=hours):
            return f"under{hours}"
    return "atLeast48"


def point_values(selected, event, fields, exclusions, mismatches):
    """Check only the selected log entry. Never substitute an older forecast."""
    if selected is None:
        exclusions["missing"] += 1
        return None
    _, row = selected
    moved = utc(row["kickoff"]) != event["time"]
    changed = [row["away"], row["home"]] != event["codes"]
    if moved or changed:
        reason = "both" if moved and changed else ("kickoff" if moved else "teams")
        mismatches[reason] += 1
        exclusions["matchup"] += 1
        return None
    try:
        return [_point_number(row[key]) for key in fields]
    except (InvalidOperation, ValueError):
        exclusions["invalid"] += 1
        return None


def _require_point(condition):
    if not condition:
        raise SourceFormatError("Inconsistent point report")


def _point_selection(gid, entries, selected, hours, event, fields):
    """Check the logged cutoff before matching teams. Never search past a mismatch."""
    cutoff = timedelta(hours=hours)
    latest = max((at for start, at, _, _ in entries if start - at >= cutoff), default=None)
    if latest is None:
        _require_point(selected is None)
        return None
    _require_point(selected is not None and selected[0] == latest)
    row = selected[1]
    start = utc(row["kickoff"])
    sides = row["away"], row["home"]
    _require_point(row["game_id"] == gid and stamp(row["at"]) == latest)
    _require_point((start, latest, *sides) in entries)
    if start != event["time"] or list(sides) != event["codes"]:
        return None
    try:
        return {field: _point_number(row[field]) for field in fields}
    except (InvalidOperation, ValueError):
        return None


def _check_points(report, verified, events, native, by_id, early):
    """Rebuild the displayed columns from named log fields and confirmed scores."""
    margins = ("model_margin", "proj_margin", "market_spread")
    totals = ("model_total", "proj_total", "market_total")
    columns = {field: [] for field in (*margins, *totals)}
    day_errors, hour_errors, changes = [], [], []
    pairs = Counter()
    for event_id, gid in verified.items():
        event = events[event_id]
        entries = native.get(gid, ())
        hourly = _point_selection(gid, entries, by_id.get(gid), 1, event, columns)
        if hourly is None:
            continue
        away, home = event["score"]
        margin = home - away
        for field in columns:
            actual = margin if field in margins else home + away
            columns[field].append(abs(actual - hourly[field]))

        day = _point_selection(gid, entries, early.get(gid), 24, event, ("proj_margin",))
        if day is None:
            continue
        change = abs(day["proj_margin"] - hourly["proj_margin"])
        if not math.isfinite(change):
            continue
        day_errors.append(abs(margin - day["proj_margin"]))
        hour_errors.append(columns["proj_margin"][-1])
        changes.append(change)
        if by_id[gid][0] == early[gid][0]:
            pairs["reused"] += 1
        else:
            pairs["changed" if change else "unchanged"] += 1

    n = len(columns["model_margin"])
    _require_point(type(report["nPoint"]) is int and report["nPoint"] == n)
    metrics = report["point"]
    _require_point(isinstance(metrics, list) and len(metrics) == (len(columns) if n else 0))
    for row, errors in zip(metrics, columns.values()):
        _require_point(isinstance(row, list) and len(row) == 2 and all(map(finite, row)))
        mae, rmse = row
        _require_point(mae == mean(errors))
        # Preserve ordinary rounding. Normalize only if squaring loses range.
        squares = mean(value * value for value in errors)
        scale = 1
        if not float_info.min <= squares <= float_info.max:
            scale = max(errors) or 1
            squares = mean((value / scale) ** 2 for value in errors)
        _require_point(rmse == scale * math.sqrt(squares))

    revisions = report["revisions"]
    _require_point(isinstance(revisions, list) and len(revisions) == (4 if changes else 1))
    _require_point(type(revisions[0]) is int and revisions[0] == len(changes))
    if changes:
        _require_point(all(map(finite, revisions[1:])))
        _require_point(revisions[1:] == [mean(day_errors), mean(hour_errors), mean(changes)])
    coverage = report["pointCoverage"]
    _require_point(type(coverage["verified"]) is int and coverage["verified"] == len(verified))
    _require_point(coverage["pairs"] == dict(pairs))
    _require_point(all(type(count) is int for count in coverage["pairs"].values()))


def forecast_rows(stream, required):
    """Preserve empty cells, but reject ambiguous columns and shifted rows."""
    try:
        reader = csv.DictReader(stream, strict=True)
        names = reader.fieldnames or []
        if (
            not required.issubset(names)
            or len({name.strip().casefold() for name in names}) != len(names)
            or any(not name.strip() for name in names)
        ):
            raise SourceFormatError("Invalid forecast CSV header")
        for row in reader:
            if None in row or None in row.values():
                raise SourceFormatError("Invalid forecast CSV row width")
            yield row
    except csv.Error:
        raise SourceFormatError("Invalid forecast CSV syntax") from None


def forecast_entry_time(value, committed):
    """Bound the recorded minute by its own board revision, independent of kickoff."""
    at = stamp(value)
    if committed is not None and at > committed:
        raise SourceFormatError("Forecast entry after board commit")
    return at


def flagged_builds(stream):
    """Validate the shared file and retain each distinct league and UTC minute."""
    bad = set()
    for row in forecast_rows(stream, {"league", "at"}):
        if row["league"] not in ("nfl", "cfb"):
            raise SourceFormatError("Invalid exclusion league")
        bad.add((row["league"], stamp(row["at"])))
    return bad


def flagged_minutes(stream, league):
    """Apply only the selected league's flags after validating both leagues."""
    return {minute for sport, minute in flagged_builds(stream) if sport == league}


def _check_forecast_id(gid, league, season):
    """Validate the board key without rewriting it or inferring a matchup."""
    code = r"[A-Z]+(?:[&-][A-Z]+)*" if league == "cfb" else r"[A-Z]+"
    if len(gid) > 40 or not re.fullmatch(rf"{season}_[0-9]{{2}}_{code}_{code}", gid):
        raise SourceFormatError("Invalid forecast game ID")


def archive_games(week, league, season):
    """Validate origin and identity during the full scan and again on replay."""
    if type(week.get("season")) is not int or week["season"] != season:
        raise SourceFormatError("Invalid archive season")
    # NFL originals omit the flag. College files explicitly mark both origins.
    default = False if league == "nfl" else None
    for gid, game in week["games"].items():
        _check_forecast_id(gid, league, season)
        if gid != game.get("id"):
            raise SourceFormatError("Inconsistent archive game ID")
        if type(game.get("backfilled", default)) is not bool:
            raise SourceFormatError("Invalid archive backfill flag")
        event_id = gid
        if league == "cfb":
            # Decimal notation can stringify as digits. Check the original
            # JSON type before matching an ID to the weekly manifest.
            key = game.get("game_id")
            if not valid_college_id(key):
                raise SourceFormatError("Invalid archive event ID")
            event_id = str(key)
        yield gid, event_id, game


def probability_exclusion(frozen, kickoff, bad, entries, codes):
    """Return the existing archive category and the first failed timing check."""
    if not frozen:
        return "Invalid freeze", "Missing freeze"
    if frozen >= kickoff:
        return "Invalid freeze", "Freeze at or after kickoff"
    if frozen in bad:
        return "Invalid freeze", "Flagged freeze"
    if not entries:
        return "No prior live log", "No eligible live entry"
    matches = [
        t for k, t, a, h in entries if k == kickoff and [a, h] == codes
    ]
    if not matches:
        return "No prior live log", "Live teams or kickoff differ"
    if min(matches) > frozen:
        return "No prior live log", "First matching live entry after freeze"
    return None


def _probability_timing(frozen, kickoff, entries, codes):
    """Describe already included games without selecting a different forecast."""
    lead = kickoff - frozen
    band = next((f"under{hours}" for hours in (1, 6, 24) if lead < timedelta(hours=hours)),
                "atLeast24")
    # Eligibility requires at least one matching entry by the freeze. The
    # most recent eligible live row for that ID may describe another schedule.
    start, at, away, home = max(
        (entry for entry in entries if entry[1] <= frozen), key=lambda entry: entry[1]
    )
    if start != kickoff or [away, home] != codes:
        return band, "latestDiffers"
    return band, "sameMinute" if at == frozen else "earlier"


def _check_freeze(game, native, bad, exclusion):
    """Check the weekly selection using the archive's own ID, sides and clock."""
    entries = native.get(game["id"], ())
    kickoff = utc(game["kickoff"])
    frozen = stamp(game["frozen_at"]) if game.get("frozen_at") else None
    # Each accepted live minute is unique within a game. Any matching
    # minute by the freeze qualifies, even when the latest one differs.
    matching = set()
    latest = None
    for start, at, away, home in entries:
        if (start, away, home) == (kickoff, game["away"], game["home"]):
            matching.add(at)
        if frozen is not None and at <= frozen and (latest is None or at > latest):
            latest = at

    expected = None
    if frozen is None:
        expected = "Invalid freeze", "Missing freeze"
    elif frozen >= kickoff:
        expected = "Invalid freeze", "Freeze at or after kickoff"
    elif frozen in bad:
        expected = "Invalid freeze", "Flagged freeze"
    elif not entries:
        expected = "No prior live log", "No eligible live entry"
    elif not matching:
        expected = "No prior live log", "Live teams or kickoff differ"
    elif not any(at <= frozen for at in matching):
        expected = "No prior live log", "First matching live entry after freeze"
    _require_probability(exclusion == expected)
    if expected is not None:
        return None

    lead = kickoff - frozen
    boundaries = sum(lead >= timedelta(hours=h) for h in (1, 6, 24))
    band = ("under1", "under6", "under24", "atLeast24")[boundaries]
    if latest not in matching:
        return band, "latestDiffers"
    return band, "sameMinute" if latest == frozen else "earlier"


def _check_probability_columns(win, selected):
    """Check the archive fields in display order before calculating metrics."""
    fields = ("raw", "adj", "market")
    if not isinstance(win, dict) or any(not _archive_in_range(win.get(k), 1) for k in fields):
        _require_probability(selected is None)
        return
    _require_probability(selected == tuple(float(win[k]) for k in fields))
    _require_probability(all(finite(value) for value in selected))


_LIVE_MATCH = {
    "earlier": "Earlier live match",
    "sameMinute": "Same-minute live match",
    "latestDiffers": "Latest live matchup differs",
}
PENDING_FORECAST_LABELS = frozenset({
    *_LIVE_MATCH.values(), "Invalid freeze time", "Missing freeze", "Freeze at or after kickoff",
    "Flagged freeze", "No eligible live entry", "Live teams or kickoff differ",
    "First matching live entry after freeze", "Invalid probability",
})


def _forecast_evidence(game, event, bad, native, *, pending=False):
    """Check the original probability record independently of any score."""
    try:
        frozen = stamp(game["frozen_at"]) if game.get("frozen_at") else None
    except SourceFormatError:
        if pending:
            return ("Invalid freeze", "Invalid freeze time"), None, None
        raise
    ko, codes = event["time"], event["codes"]
    entries = native.get(game["id"], ())
    exclusion = probability_exclusion(frozen, ko, bad, entries, codes)
    expected = _check_freeze(game, native, bad, exclusion)
    if exclusion:
        return exclusion, None, None
    ps = _archive_probabilities(game.get("win"))
    _check_probability_columns(game.get("win"), ps)
    if ps is None:
        return ("Invalid probability", "Invalid probability"), None, None
    timing = _probability_timing(frozen, ko, entries, codes)
    _require_probability(timing == expected)
    return None, ps, timing


def _conflict_freeze(game, weekly, archived, bad):
    """Compare a recorded UTC minute only. Never select a forecast across kickoffs."""
    try:
        frozen = stamp(game.get("frozen_at"))
    except SourceFormatError:
        return "Freeze time unavailable"
    if frozen in bad:
        return "Flagged freeze"
    if frozen < min(weekly, archived):
        return "Before both kickoffs"
    if frozen >= max(weekly, archived):
        return "At or after both kickoffs"
    return "At or after weekly kickoff only" if weekly < archived else "At or after archive kickoff only"


def _pending_forecast(entry, game, event, bad, native):
    """Retain only the pregame check until the two scores agree."""
    exclusion, _, timing = _forecast_evidence(game, event, bad, native, pending=True)
    label = exclusion[1] if exclusion else _LIVE_MATCH[timing[1]]
    return replace(entry, pending_forecast=label)


def _log_stream(path, file_hashes):
    if file_hashes is None:
        return path.open(encoding="utf-8", newline="")
    return StringIO(source_bytes(path, file_hashes).decode("utf-8"), newline="")


def evaluate(
    league, root, docs, season, events, now, verified=None, checks=None, archive=None,
    *, archive_weeks=None, archive_commit=None, file_hashes=None,
):
    """Replace optional evidence outputs only after the whole review succeeds."""
    if checks is not None and checks is archive:
        raise ValueError("Use separate outputs for checks and archive entries")
    if archive_commit is not None and (
        not isinstance(archive_commit, datetime) or archive_commit.utcoffset() is None
        or archive_commit > now
    ):
        raise SourceFormatError("Invalid archive commit time")
    current_checks = {}
    current_archive = {} if archive is not None else None
    current_weeks = ArchiveWeeks() if archive_weeks is not None else None
    report, used = _evaluate(
        league, root, docs, season, events, now, current_checks, current_archive, current_weeks,
        archive_commit, file_hashes,
    )
    # A corrected or withdrawn score must lose its earlier verification.
    for target, current in ((verified, used), (checks, current_checks), (archive, current_archive)):
        if target is not None:
            target.clear()
            target.update(current)
    if archive_weeks is not None:
        archive_weeks.replace_from(current_weeks)
    return report


def _evaluate(league, root, docs, season, events, now, checks, archive, archive_weeks, archive_commit, file_hashes):
    # Direct replays can use an earlier clock than the schedule adapter.
    # Check every candidate, including those absent from the archive.
    finals = 0
    for event in events.values():
        if event["score"] is not None:
            validate_weekly_final(event["score"], event.get("time"), event.get("generated"), now)
            finals += 1

    log = root / "data/forecast_log"
    with _log_stream(log / "known_bad.csv", file_hashes) as f:
        bad = flagged_minutes(f, league)
    samples = set()
    early = {}
    movement = []
    one_hour_exclusions, day_exclusions, pairs = Counter(), Counter(), Counter()
    hour_leads, day_leads = Counter(), Counter()
    hour_mismatches, day_mismatches = Counter(), Counter()
    by_id = {}
    native = {}
    excluded = Counter()
    with _log_stream(log / f"{league}_{season}.csv", file_hashes) as f:
        required = {"season", "source", "at", "kickoff", "game_id", "away", "home", *POINT_FIELDS}
        for r in forecast_rows(f, required):
            if r["source"] == "backfill":
                # Excluded rows still belong to the selected revision. Legacy
                # replays without a commit time need no reconstructed clock.
                if archive_commit is not None:
                    forecast_entry_time(r["at"], archive_commit)
                excluded["Reconstructed log rows"] += 1
                continue
            if r["source"] != "live":
                raise SourceFormatError("Invalid forecast source")
            at = forecast_entry_time(r["at"], archive_commit)
            kickoff = utc(r["kickoff"])
            if at in bad or at >= min(now, kickoff):
                excluded["Invalid or flagged log rows"] += 1
                continue
            gid = r["game_id"]
            if r["season"] != str(season):
                raise SourceFormatError("Invalid forecast season")
            _check_forecast_id(gid, league, season)
            if (gid, at) in samples:
                raise SourceFormatError("Duplicate forecast timestamp")
            samples.add((gid, at))
            native.setdefault(gid, set()).add((kickoff, at, r["away"], r["home"]))
            if at <= kickoff - timedelta(hours=24):
                if gid not in early or early[gid][0] < at:
                    early[gid] = at, r
            if at <= kickoff - timedelta(hours=1):
                if gid not in by_id or by_id[gid][0] < at:
                    by_id[gid] = at, r

    probabilities, errors, days = [], [], []
    used, seen = {}, set()
    reasons = Counter()
    probability_exclusions = Counter()
    probability_timing = {}
    files = sorted((docs / "archive").glob(f"{season}_w*.json"))
    if file_hashes is not None:
        expected = {path for path in file_hashes if path.parent == docs / "archive"}
        if set(files) != expected:
            raise SourceFormatError(CHANGED_INPUT)
    if not files:
        raise ValueError("Missing weekly archives")
    # Reject duplicate board keys before writing any verification evidence.
    # Multiple college board keys for one weekly event remain counted exclusions.
    counts = Counter()
    digests = {}
    for file in files:
        for gid, event_id, _ in archive_games(_archive_week(file, digests, file_hashes), league, season):
            if gid in seen:
                raise SourceFormatError("Duplicate archive game ID")
            seen.add(gid)
            counts[event_id] += 1
    for file in files:
        w = _archive_week(file, digests, file_hashes)
        if archive_weeks is not None:
            archive_weeks.register(file, season, w.get("week"))
        for gid, event_id, g in archive_games(w, league, season):
            if archive_weeks is not None and not archive_weeks.invalid:
                archive_weeks.observe(
                    w["week"], g, events.get(event_id, {}).get("week"),
                    unique=counts[event_id] == 1, event_id=event_id,
                )
            if counts[event_id] > 1 or g.get("backfilled"):
                checks[event_id] = (
                    "Ambiguous event identity"
                    if counts[event_id] > 1
                    else "Reconstructed archive"
                )
                if archive is not None:
                    archive[event_id] = ArchiveEntry(checks[event_id])
                reasons[checks[event_id]] += 1
                continue
            entry = archive_entry(g, w.get("results"))
            if archive_commit is not None:
                issue = _archive_clock_issue(g, entry, archive_commit)
                if issue:
                    raise SourceFormatError(f"{league.upper()} archive {issue}")
            event = events.get(event_id)
            if archive is not None:
                # A missing weekly final stays ungraded even after the
                # kickoff leaves the recent-results panel.
                if event and event["time"] is not None and event["time"] <= now:
                    start, codes = event["time"], event["codes"]
                    if event["score"] is None and not archive_match_issue(entry, start, codes):
                        entry = _pending_forecast(entry, g, event, bad, native)
                    elif (entry.label == "Score recorded" and entry.kickoff is not None
                          and entry.kickoff < now and start != entry.kickoff
                          and codes == [entry.away, entry.home] and resolved_codes(*codes)):
                        timing = _conflict_freeze(g, start, entry.kickoff, bad)
                        entry = replace(entry, freeze_timing=timing)
                archive[event_id] = entry
            if not event or event["score"] is None:
                checks[event_id] = "No verified final"
                reasons["No verified final"] += 1
                continue
            ko = event["time"]
            issue = archive_match_issue(entry, ko, event["codes"])
            if issue:
                reason = (
                    "Kickoff or identity conflict"
                    if issue == "Different kickoff or teams" else issue
                )
                checks[event_id] = reason
                reasons[reason] += 1
                continue
            away, home = event["score"]
            if entry.label == "Score recorded":
                result = w["results"][gid]
                recorded = [result["away_score"], result["home_score"]]
            else:
                recorded = None
            if recorded != [away, home]:
                if archive is not None:
                    archive[event_id] = _pending_forecast(entry, g, event, bad, native)
                checks[event_id] = (
                    "Archive score missing"
                    if entry.label in ("Results unavailable", "No score", "Incomplete score")
                    else "Score conflict"
                )
                reasons["Score disagreement or absent grade"] += 1
                continue
            if event_id in used:
                raise ValueError("Repeated final")
            if archive is not None:
                archive[event_id] = replace(entry, confirmed=(away, home))
            used[event_id] = gid
            checks[event_id] = "Scores agree"
            latest = by_id.get(gid)
            values = point_values(latest, event, POINT_FIELDS, one_hour_exclusions, hour_mismatches)
            if values is not None:
                hour_leads[_point_lead(ko, latest[0])] += 1
                errors.append([
                    value - (home - away if i < 3 else home + away)
                    for i, value in enumerate(values)
                ])
                first = early.get(gid)
                day = point_values(first, event, ("proj_margin",), day_exclusions, day_mismatches)
                if day is not None and not math.isfinite(values[1] - day[0]):
                    # Only the change is unrepresentable. Retain the one-hour
                    # errors and run the independent probability checks below.
                    day_exclusions["invalid"] += 1
                elif day is not None:
                    day_leads[_point_lead(ko, first[0])] += 1
                    initial, revised = day[0], values[1]
                    # A change-only log may reuse one entry for both cutoffs.
                    if first[0] == latest[0]:
                        pairs["reused"] += 1
                    elif initial == revised:
                        pairs["unchanged"] += 1
                    else:
                        pairs["changed"] += 1
                    movement.append([
                        abs(initial - (home - away)),
                        abs(revised - (home - away)),
                        abs(revised - initial),
                    ])
            if home == away:
                reasons["Tie"] += 1
                probability_exclusions["Tie"] += 1
                continue
            exclusion, ps, timing = _forecast_evidence(g, event, bad, native)
            if exclusion:
                category, detail = exclusion
                reasons[category] += 1
                probability_exclusions[detail] += 1
                continue
            band, status = timing
            probability_timing.setdefault(band, Counter())[status] += 1
            probabilities.append((int(home > away), *ps))
            # Direct replays may supply the same kickoff with a non-UTC offset.
            day = ko.astimezone(timezone.utc).date()
            _require_probability(day == entry.kickoff.date())
            days.append(day.isoformat())
    if (
        len(probabilities) + probability_exclusions.total() != len(used)
        or sum(group.total() for group in probability_timing.values()) != len(probabilities)
    ):
        raise ValueError("Incomplete probability coverage")
    if (
        len(errors) + one_hour_exclusions.total() != len(used)
        or len(movement) + day_exclusions.total() != len(errors)
        or pairs.total() != len(movement)
    ):
        raise ValueError("Incomplete point coverage")
    # A one-hour selection already at least a day old must be the same
    # entry chosen at 24 hours. The earlier search is a subset of the later one.
    if (
        hour_leads.total() != len(errors)
        or day_leads.total() != len(movement)
        or day_leads["under6"]
        or day_leads["under24"]
        or hour_leads["under48"] + hour_leads["atLeast48"] != pairs["reused"]
        or hour_mismatches.total() != one_hour_exclusions["matchup"]
        or day_mismatches.total() != day_exclusions["matchup"]
    ):
        raise ValueError("Inconsistent point forecast timing")
    metrics = [
        [mean(abs(e) for e in col), _rmse(col)]
        for col in zip(*errors)
    ]
    # Both computations see the same immutable paired sample and UTC dates.
    probabilities, days = tuple(probabilities), tuple(days)
    report = dict(
        revisions=[len(movement), *[mean(c) for c in zip(*movement)]],
        sensitivity=sensitivity(probabilities, days),
        n=len(probabilities),
        evaluations=summarize(probabilities),
        start=min(days, default=None),
        end=max(days, default=None),
        finals=finals,
        archived=len(seen),
        omitted=dict(reasons),
        probabilityExclusions=dict(probability_exclusions),
        probabilityTiming={key: dict(group) for key, group in probability_timing.items()},
        logChecks=dict(excluded),
        pointCoverage=dict(
            verified=len(used),
            oneHour=dict(one_hour_exclusions),
            day=dict(day_exclusions),
            pairs=dict(pairs),
        ),
        pointTiming=dict(
            oneHour=dict(lead=dict(hour_leads), mismatch=dict(hour_mismatches)),
            day=dict(lead=dict(day_leads), mismatch=dict(day_mismatches)),
        ),
        nPoint=len(errors),
        point=metrics,
    )
    _check_retrospective(report, probabilities, days)
    _check_points(report, used, events, native, by_id, early)
    return report, set(used)
