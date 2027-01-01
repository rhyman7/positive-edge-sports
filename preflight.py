"""Check a local weekly feed against its manifest. Never emit provider records."""
from collections import Counter, defaultdict
import json
import re
import sys
from datetime import date, datetime, timezone, timedelta
from hashlib import sha256
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


class SourceFormatError(ValueError):
    """A fixed diagnostic safe to display without any source names or values."""


CHANGED_INPUT = "Football inputs changed after collection"


def source_bytes(path, file_hashes=None):
    """Check the exact bytes passed to a parser, including on repeat reads."""
    if file_hashes is None:
        return path.read_bytes()
    if path not in file_hashes:
        raise SourceFormatError(CHANGED_INPUT)
    try:
        raw = path.read_bytes()
    except OSError:
        raise SourceFormatError(CHANGED_INPUT) from None
    if file_hashes[path] != sha256(raw).hexdigest():
        raise SourceFormatError(CHANGED_INPUT)
    return raw


def _unique_object(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise SourceFormatError("Duplicate JSON field")
    return fields


def source_json(raw, *, parse_float=None):
    """Reject repeated names in each object before any evidence can be lost."""
    return json.loads(raw, object_pairs_hook=_unique_object, parse_float=parse_float)


# fromisoformat accepts overflowing offset minutes and silently drops digits
# past microseconds. Neither may turn a different kickoff into an exact match.
SOURCE_TIME = re.compile(
    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d{1,6}0{0,3})?)?"
    r"(?:Z|[+-]\d{2}:[0-5]\d)",
    re.ASCII,
)


def utc(value):
    """Require an explicit offset and an instant exactly representable in UTC."""
    if isinstance(value, str) and SOURCE_TIME.fullmatch(value):
        try:
            return datetime.fromisoformat(value).astimezone(timezone.utc)
        except (ValueError, OverflowError):
            pass
    raise SourceFormatError("Invalid source timestamp")


def _eastern(kickoff, error):
    try:
        return kickoff.astimezone(ZoneInfo("America/New_York"))
    except ZoneInfoNotFoundError:
        raise SourceFormatError("Eastern time zone unavailable. Install tzdata") from None
    except OverflowError:
        raise SourceFormatError(error) from None


def weekly_kickoff(game, college):
    """An explicit pending time takes precedence over a placeholder start."""
    pending = game["timeTbd"] if college else game.get("timeTbd", False)
    if type(pending) is not bool:
        raise ValueError("Invalid kickoff flag")
    clock = game.get("gametime")
    if pending or (
        not college and isinstance(clock, str) and clock.strip().upper() in {"TBD", "TBA"}
    ):
        return None
    kickoff = utc(game["start"])
    if not college and ("gameday" in game or "gametime" in game):
        # The NFL feed lists Eastern wall time. Convert the explicit instant
        # to local time so a repeated autumn hour never needs a guessed offset.
        eastern = _eastern(kickoff, "Invalid NFL kickoff date")
        if "gameday" in game and game["gameday"] != eastern.date().isoformat():
            raise SourceFormatError("Inconsistent NFL kickoff date")
        if "gametime" in game and clock != eastern.time().isoformat(timespec="minutes"):
            raise SourceFormatError("Inconsistent NFL kickoff time")
    return kickoff


def resolved_codes(away, home):
    """Reject ambiguous sides. Never normalize codes to create a match."""
    if not all(isinstance(code, str) and len(code) <= 40 for code in (away, home)):
        return False
    a, b = away.strip().upper(), home.strip().upper()
    return a != b and not {"", "TBD", "TBA"}.intersection((a, b))


def college_team_key(team):
    """Treat placeholder keys as missing. Preserve real identifiers exactly."""
    key = team["key"]
    if key is None or key == "":
        return None
    if not isinstance(key, str) or not key.strip():
        raise ValueError("Invalid college keys")
    return None if key.strip().upper() in {"TBD", "TBA"} else key


def pending_opponents(game):
    """Accept only explicit, unscored college opponent placeholders."""
    teams = [game["away"], game["home"]]
    pending = 0
    for team in teams:
        if "TBD" not in (team["name"], team.get("abbr"), team["key"]):
            continue
        if team["name"] != "TBD" or team.get("abbr") != "TBD" or team["key"] is not None:
            raise ValueError("Inconsistent pending opponent")
        pending += 1
    if pending and (
        game.get("completed") is not False
        or any(team.get("score") is not None for team in teams)
    ):
        raise ValueError("Pending opponent cannot have a result")
    return pending


def valid_weekly_pair(scores):
    return (
        isinstance(scores, (list, tuple))
        and len(scores) == 2
        and all(type(v) is int and 0 <= v <= 150 for v in scores)
    )


def validate_weekly_final(scores, kickoff, generated, now):
    """Require the weekly score to have been available at the review instant."""
    instants = (kickoff, generated, now)
    if not all(isinstance(t, datetime) and t.utcoffset() is not None for t in instants):
        raise SourceFormatError("Invalid weekly final timestamp")
    try:
        start, updated, clock = (t.astimezone(timezone.utc) for t in instants)
    except (ValueError, OverflowError):
        raise SourceFormatError("Invalid weekly final timestamp") from None
    if not start < updated <= clock:
        raise SourceFormatError("Invalid weekly final timestamp")
    if not valid_weekly_pair(scores):
        raise SourceFormatError("Invalid weekly score pair")


def weekly_score(game, college, kickoff, generated, now):
    """Return a weekly final candidate only. Archive verification is separate."""
    if college:
        completed = game.get("completed")
        if type(completed) is not bool:
            raise ValueError("Invalid college completion flag")
        # Keep status optional for compatibility. When present, it must
        # corroborate completion before the score reaches archive matching.
        if "status" in game:
            status = game["status"]
            if not isinstance(status, str) or not status.strip():
                raise SourceFormatError("Invalid college game status")
            if completed != (status == "STATUS_FINAL"):
                raise SourceFormatError("Conflicting college completion status")
        if not completed:
            # In-progress games can carry two running scores.
            return None
        scores = [game[side].get("score") for side in ("away", "home")]
    else:
        scores = [game["awayScore"], game["homeScore"]]
        if scores == [None, None]:
            return None
    validate_weekly_final(scores, kickoff, generated, now)
    return scores


SCORE_DELAY = timedelta(hours=6)
FILE_LIMIT = timedelta(hours=24)
SCHEDULE_WINDOW = timedelta(days=7)


def score_file_timing(kickoff, updated):
    """Describe when the weekly file was generated, independent of review age."""
    if updated < kickoff:
        return "before_kickoff"
    if updated == kickoff:
        return "at_kickoff"
    if updated - kickoff < SCORE_DELAY:
        return "first_six_hours"
    return "six_hours_or_later"


def overdue(event, now):
    return (
        event["time"] is not None
        and now - event["time"] >= SCORE_DELAY
        and event["score"] is None
    )


def inspect(league, manifest, week, now):
    report, _ = inspect_week(league, manifest, week, now)
    return report


def valid_college_id(value):
    """Board and archive IDs may be integers. Never coerce floats or trim strings."""
    return type(value) in (int, str) and re.fullmatch(r"[0-9]{1,40}", str(value)) is not None


NFL_PLAYOFF_WEEKS = range(19, 23)


def pending_nfl_round(entry):
    """Only the NFL producer's explicit postseason placeholders may be empty."""
    return (
        entry["week"] in NFL_PLAYOFF_WEEKS
        and type(entry["games"]) is int and entry["games"] == 0
        and "from" in entry and entry["from"] is None
        and "to" in entry and entry["to"] is None
    )


def _manifest_day(value):
    try:
        day = date.fromisoformat(value)
    except (TypeError, ValueError):
        raise SourceFormatError("Invalid weekly date range") from None
    if day.isoformat() != value:
        raise SourceFormatError("Invalid weekly date range")
    return day


def _check_week_dates(entry, events):
    if not events or "from" not in entry:
        return
    first, last = entry["from"], entry["to"]
    missing = {first, last}
    pending = 0
    for event in events.values():
        if event["time"] is None:
            pending += 1
            continue
        day = _eastern(event["time"], "Invalid weekly kickoff date").date().isoformat()
        if not first <= day <= last:
            raise SourceFormatError("Inconsistent weekly date range")
        missing.discard(day)
    # Each unconfirmed start can account for at most one missing endpoint.
    # Never infer a kickoff from a date or trust a placeholder timestamp.
    if len(missing) > pending:
        raise SourceFormatError("Inconsistent weekly date range")


def manifest_weeks(league, manifest):
    """Validate the index before reading any paths or accepting a single week."""
    weeks = manifest["weeks"]
    if league not in ("NFL", "CFB") or not isinstance(weeks, list) or not weeks:
        raise ValueError("Invalid league or weeks")
    if type(manifest.get("season")) is not int or not 1000 <= manifest["season"] <= 9999:
        raise ValueError("Invalid season")
    indexed = {}
    seen = set()
    for entry in weeks:
        number, count = entry["week"], entry["games"]
        if type(number) is not int or not 0 <= number <= 99 or number in indexed:
            raise ValueError("Invalid or repeated week")
        if type(count) is not int or count < 0:
            raise ValueError("Invalid weekly count")
        if count == 0 and not (league == "NFL" and pending_nfl_round(entry)):
            raise ValueError("Invalid weekly count")
        if count and ("from" in entry or "to" in entry):
            if _manifest_day(entry.get("from")) > _manifest_day(entry.get("to")):
                raise SourceFormatError("Invalid weekly date range")
        if league == "CFB":
            ids = entry["ids"]
            if not isinstance(ids, list) or len(ids) != count:
                raise ValueError("Inconsistent college manifest IDs")
            for gid in ids:
                if not isinstance(gid, str) or not valid_college_id(gid) or gid in seen:
                    raise ValueError("Invalid or repeated college event")
                seen.add(gid)
        indexed[number] = entry
    if not any(entry["games"] for entry in weeks):
        raise ValueError("Season has no listed games")
    return indexed


def week_files(folder, indexed):
    files = {
        path.stem
        for path in (folder / "weeks").iterdir()
        if re.fullmatch(r"[0-9]{1,2}\.json", path.name) and path.is_file()
    }
    return week_file_coverage(indexed, files)


def week_file_coverage(indexed, files):
    """Compare canonical index entries with local or remote numeric stems."""
    if not all(isinstance(s, str) and re.fullmatch(r"[0-9]{1,2}", s) for s in files):
        raise ValueError("Invalid weekly filename")
    expected = {str(n) for n in indexed}
    if not expected <= files:
        raise ValueError("Missing weekly file")
    # Only report gaps between indexed numbers. Never infer season boundaries.
    gaps = set(range(min(indexed), max(indexed) + 1)) - {int(s) for s in files}
    return sorted(files - expected, key=lambda s: (int(s), s)), sorted(gaps)


def in_window(event, now):
    return (
        event["time"] is not None
        and now < event["time"] <= now + SCHEDULE_WINDOW
        and event["score"] is None
    )


def _nfl_provider_event(game):
    """Optional cross-check only. Never substitute it for a weekly listing ID."""
    value = game.get("espnId")
    if value is None or value == "":
        return None
    if type(value) not in (int, str) or not re.fullmatch(r"[1-9][0-9]{0,39}", str(value)):
        raise SourceFormatError("Invalid NFL provider event")
    return str(value)


class _NFLAssignments:
    """Check NFL identity and participation within one source snapshot."""

    def __init__(self):
        self.by_code = {}
        self.by_name = {}
        self.provider_events = set()
        self.kickoffs = set()
        self.roster = None

    def check_week(self, week, events):
        schedule = week["schedule"]
        clubs = {}

        def assign(name, error, kickoff=None):
            # Fold case and spacing only to detect collisions. Retain the
            # source spelling for all roster and identity comparisons.
            key = " ".join(name.split()).casefold() if isinstance(name, str) else ""
            if not key or key in clubs:
                raise SourceFormatError(error)
            clubs[key] = name
            # Week numbers are part of NFL event IDs. A game duplicated
            # across files can therefore have two otherwise valid IDs.
            if kickoff is not None and key not in {"tba", "tbd"}:
                if (kickoff, key) in self.kickoffs:
                    raise SourceFormatError("Overlapping NFL kickoffs")
                self.kickoffs.add((kickoff, key))

        for game in schedule["games"]:
            # A rescheduled game can have a different week-based ID and
            # kickoff in each copy, even when one copy is still untimed.
            reference = _nfl_provider_event(game)
            if reference is not None:
                if reference in self.provider_events:
                    raise SourceFormatError("Duplicate NFL provider event")
                self.provider_events.add(reference)
            event = events[game["id"]]
            codes = event["codes"]
            sides = (game["away"], game["home"])
            for name in sides:
                assign(name, "Duplicate NFL weekly assignment", event["time"])
            # Keep ambiguous codes in the existing unresolved counts. Never
            # use a placeholder or a repeated code to establish a mapping.
            if not resolved_codes(*codes):
                continue
            for code, name in zip(codes, sides):
                if (
                    self.by_code.setdefault(code, name) != name
                    or self.by_name.setdefault(name, code) != code
                ):
                    raise SourceFormatError("Inconsistent NFL team identity")

        # Older weekly inputs may omit byes. Only compare complete rosters
        # when the producer supplies an explicit regular-season bye list.
        if "byes" not in schedule:
            return
        byes = schedule["byes"]
        if not isinstance(byes, list):
            raise SourceFormatError("Invalid NFL bye assignment")
        for name in byes:
            assign(name, "Invalid NFL bye assignment")
        if 1 <= schedule["week"] <= 18:
            if self.roster is None:
                self.roster = clubs
            elif self.roster != clubs:
                raise SourceFormatError("Inconsistent NFL weekly roster")


class _CollegeAssignments:
    """Check only exact weekly team keys at confirmed instants in one snapshot."""

    def __init__(self):
        self.kickoffs = set()

    def check_week(self, week, events):
        for game in week["weekGames"]:
            kickoff = events[game["id"]]["time"]
            if kickoff is None:
                continue
            for side in ("away", "home"):
                # A missing key leaves the other side independently checkable.
                # School abbreviations and display names can be shared.
                key = college_team_key(game[side])
                if key is None:
                    continue
                if (kickoff, key) in self.kickoffs:
                    raise SourceFormatError("Overlapping college kickoffs")
                self.kickoffs.add((kickoff, key))


def _assignments(league):
    return _NFLAssignments() if league == "NFL" else _CollegeAssignments()


def checked_weeks(league, manifest, folder, now, *, file_hashes=None):
    assignments = _assignments(league)
    for number, entry in manifest_weeks(league, manifest).items():
        week = source_json(source_bytes(folder / "weeks" / f"{number}.json", file_hashes))
        report, events = _inspect_entry(
            league, manifest["season"], entry, week, now, assignments=assignments
        )
        yield week, report, events


def _awaiting_score(event, now):
    kickoff = event["time"]
    return (event["score"] is None and kickoff is not None
            and now - SCORE_DELAY < kickoff <= now)


def window_entry_24h(kickoff, now):
    """Return the instant a later start enters the seven-day window in the next day."""
    if kickoff is None or kickoff <= now + SCHEDULE_WINDOW:
        return None
    entry = kickoff - SCHEDULE_WINDOW
    return entry if entry - now <= timedelta(hours=24) else None


def _week_preview(week, events, now):
    entries = [
        entry for event in events.values()
        if (entry := window_entry_24h(event["time"], now)) is not None
    ]
    if not entries:
        return None
    first = min(entries)
    updated = utc(week["generatedAt"])
    row = dict(
        week=week["week"], games=len(entries),
        first_entry_minutes=(first - now) // timedelta(minutes=1),
        first_entry_games=entries.count(first),
        stale_now=len(entries) if now - updated > FILE_LIMIT else 0,
        stale_at_entry=sum(entry - updated > FILE_LIMIT for entry in entries),
    )
    return (first, week["week"]), row


def _week_recheck(week, report, events, now):
    """Prioritize overdue scores and stale files, then the earliest deadline."""
    counts = {key: report[key] for key in (
        "overdue", "stale_upcoming_7d", "score_checks_next_hour", "expiring_upcoming_7d",
        "stale_first_six_hours", "stale_overdue",
        "first_six_hours", "early_file_before_kickoff", "early_file_at_kickoff",
        "early_file_after_kickoff", "overdue_file_before_kickoff", "overdue_file_at_kickoff",
        "overdue_file_first_six_hours", "overdue_file_six_hours_or_later",
    )}
    if not any(counts.values()):
        return None

    number = week["week"]
    remaining = FILE_LIMIT - (now - utc(week["generatedAt"]))
    file_delay = remaining if counts["expiring_upcoming_7d"] else None
    # A weekly file can age out after its last scheduled kickoff but
    # before the first score check. Keep both deadlines visible.
    result_delay = score_delay = None
    waiting = counts["first_six_hours"] or counts["overdue"]
    if waiting and not report["older_than_24h"]:
        result_delay = remaining
    counts["expiring_first_six_hours"] = 0
    next_games = 0
    if counts["first_six_hours"]:
        # A score check can precede the file age limit by several hours.
        # Count simultaneous starts before rounding the displayed wait.
        starts = Counter(
            event["time"] for event in events.values() if _awaiting_score(event, now)
        )
        first = min(starts)
        score_delay = SCORE_DELAY - (now - first)
        next_games = starts[first]
        if result_delay is not None:
            counts["expiring_first_six_hours"] = sum(
                games for start, games in starts.items()
                if SCORE_DELAY - (now - start) > result_delay
            )

    def minutes(delay):
        return None if delay is None else delay // timedelta(minutes=1)

    # Keep full precision for sorting. An expired file or overdue score
    # comes before a file exactly at the inclusive age limit.
    immediate = counts["overdue"] or counts["stale_upcoming_7d"] or counts["stale_first_six_hours"]
    delay = timedelta(0) if immediate else min(
        value for value in (file_delay, result_delay, score_delay) if value is not None
    )
    row = dict(week=number, **counts, file_limit_minutes=minutes(file_delay),
               result_file_limit_minutes=minutes(result_delay),
               next_score_check_minutes=minutes(score_delay), next_score_check_games=next_games)
    return (not immediate, delay, number), row


def _comparison_events(league, week, events, *, raw_keys=False):
    """Keep source mappings local to the two-snapshot check."""
    college = league == "CFB"
    games = week["weekGames"] if college else week["schedule"]["games"]
    for game in games:
        gid = game["id"]
        if college:
            mapping = tuple(
                game[side]["key"] if raw_keys else college_team_key(game[side])
                for side in ("away", "home")
            )
        else:
            mapping = (game["away"], game["home"])
        row = dict(events[gid], week=week["week"], mapping=mapping)
        if not college:
            row["provider"] = _nfl_provider_event(game)
        yield gid, row


class WeeklyEvidence:
    """Apply the same cross-week checks to each independent schedule revision."""

    def __init__(self, league, manifest, clock):
        self.league = league
        self.season = manifest["season"]
        self.indexed = manifest_weeks(league, manifest)
        self.clock = clock
        self.assignments = _assignments(league)
        self.events = {}

    def add(self, number, week):
        _, events = _inspect_entry(
            self.league, self.season, self.indexed[number], week, self.clock, assignments=self.assignments
        )
        # Preserve even placeholder spelling changes for same-clock conflicts.
        rows = dict(_comparison_events(self.league, week, events, raw_keys=True))
        self.events.update(rows)
        return rows


# These are counts of weekly listings and candidate scores, never grades.
WEEK_CHANGE_FIELDS = ("listed", "missing", "moved", "schedule", "different", "arrived", "withdrawn", "revised")
WEEK_REVIEW_FIELDS = ("missing", "different", "withdrawn", "revised")


def _same_weekly_listing(old, new):
    return all(old.get(k) == new.get(k) for k in ("codes", "mapping", "time", "provider"))


def _known_weekly_teams(event):
    return resolved_codes(*event["codes"]) and all(
        key and key.strip().upper() not in {"TBD", "TBA"} for key in event["mapping"]
    )


def _weekly_change_kind(old, new):
    """Compare evidence separately from the week number and file timestamp."""
    before, after = old["score"], new["score"]
    if not _same_weekly_listing(old, new):
        return "schedule" if before is None and after is None else "different"
    if before == after:
        return None
    if not _known_weekly_teams(old):
        return "different"
    if before is None:
        return "arrived"
    return "withdrawn" if after is None else "revised"


def weekly_move_warnings(previous, current):
    """Check the clock that follows each ID across files, not just each file's history."""
    groups = defaultdict(Counter)
    for gid in previous.keys() & current.keys():
        old, new = previous[gid], current[gid]
        if old["week"] == new["week"] or new["generated"] > old["generated"]:
            continue
        direction = _file_direction(old["generated"], new["generated"])
        kind = _weekly_change_kind(old, new)
        if direction == "unchanged" and kind is None:
            continue
        row = groups[old["week"], new["week"], direction]
        row["games"] += 1
        if kind in ("schedule", "different"):
            row["matchup"] += 1
        elif kind is not None:
            row["scores"] += 1
    return [
        dict(previous_week=origin, week=week, file_time=direction, games=c["games"],
             matchup=c["matchup"], scores=c["scores"])
        for (origin, week, direction), c in sorted(groups.items())
    ]


def weekly_score_rechecks(previous, current):
    """Use the file clocks, independent of when the two revisions were read."""
    weeks = defaultdict(Counter)
    for gid in previous.keys() & current.keys():
        old, new = previous[gid], current[gid]
        if old["score"] is not None or old["time"] is None:
            continue
        if not _same_weekly_listing(old, new) or not _known_weekly_teams(old):
            continue
        if new["generated"] <= old["generated"] or new["generated"] - new["time"] < SCORE_DELAY:
            continue
        was_due = overdue(old, old["generated"])
        if new["score"] is None:
            weeks[new["week"]]["repeated" if was_due else "crossed"] += 1
        elif was_due:
            weeks[new["week"]]["arrived"] += 1
    return [
        dict(week=week, crossed=c["crossed"], repeated=c["repeated"], arrived=c["arrived"])
        for week, c in sorted(weeks.items())
    ]


def weekly_event_changes(previous, current, *, arrivals=None, score_revisions=None):
    """Compare the full season by ID so a move is not a disappearance."""
    changes = defaultdict(Counter)
    for gid in previous.keys() - current.keys():
        changes[previous[gid]["week"]]["missing"] += 1
    for gid in current.keys() - previous.keys():
        changes[current[gid]["week"]]["listed"] += 1
    for gid in previous.keys() & current.keys():
        old, new = previous[gid], current[gid]
        week = old["week"]
        if new["week"] != week:
            changes[week]["moved"] += 1
        kind = _weekly_change_kind(old, new)
        if kind is None:
            continue
        if kind == "arrived" and arrivals is not None:
            # Temporary join keys only. Never copy an earlier result or
            # provider reference into the current review.
            arrivals[gid] = (week, new["week"], new["codes"], new["time"],
                             new["generated"], old["generated"])
        if kind in ("revised", "withdrawn") and score_revisions is not None:
            # Only the change category and current evidence survive this comparison.
            current_result = {k: new[k] for k in ("week", "codes", "time", "generated", "score")}
            label = kind if kind == "withdrawn" else _score_change(old["score"], new["score"])
            score_revisions[gid] = (week, label, current_result)
        changes[week][kind] += 1
    return [
        dict(week=week, **{field: counts[field] for field in WEEK_CHANGE_FIELDS})
        for week, counts in sorted(changes.items())
    ]


def _changed_side(previous, current):
    # Missing college keys have no identity to compare. An added key alone
    # is not evidence that an earlier mapping changed.
    away, home = (
        bool(old and new and old != new)
        for old, new in zip(previous["mapping"], current["mapping"])
    )
    if away and home:
        return "both"
    if away:
        return "away"
    return "home" if home else None


def _team_issue(previous, current):
    if current is None:
        return "missing_listing"
    if not all(resolved_codes(*event["codes"]) for event in (previous, current)):
        return "unresolved_codes"
    if previous["codes"] != current["codes"]:
        return "changed_matchup"
    if _changed_side(previous, current):
        return "changed_mapping"
    return None


def _match_issue(previous, current):
    issue = _team_issue(previous, current)
    if issue:
        return issue
    if previous["time"] != current["time"]:
        return "changed_matchup"
    return None


def _added_score(previous, current):
    if current["generated"] <= previous["generated"]:
        return "score_without_newer_file"
    return "new_weekly_score"


def _file_direction(old, new):
    if new == old:
        return "unchanged"
    return "newer" if new > old else "older"


def _compare_overdue_week(week, previous, then, current):
    """Pair file clocks only for the same overdue matchup still missing a score."""
    counts, transitions = Counter(), Counter()
    missing = {"older": "missing_score_older_file", "unchanged": "missing_score_same_file_time",
               "newer": "missing_score_newer_file"}
    for gid, old in previous.items():
        if not overdue(old, then):
            continue
        new = current.get(gid)
        change = _match_issue(old, new)
        if not change:
            if new["score"] is not None:
                change = _added_score(old, new)
            else:
                direction = _file_direction(old["generated"], new["generated"])
                change = missing[direction]
                before = score_file_timing(old["time"], old["generated"])
                after = score_file_timing(new["time"], new["generated"])
                transitions[new["week"], before, after, direction] += 1
        counts[change] += 1
    return dict(
        week=week, overdue=counts.total(), changes=dict(counts),
        still_overdue=[
            dict(week=number, previous=before, current=after, file_time=direction, games=n)
            for (number, before, after, direction), n in sorted(transitions.items())
        ],
    )


def _compare_early(previous, then, current, now):
    """Keep each previously unscored start visible through the six-hour boundary."""
    totals, by_week, file_times = Counter(), {}, {}
    for gid, old in previous.items():
        if not _awaiting_score(old, then):
            continue
        new = current.get(gid)
        change = _match_issue(old, new)
        if not change:
            if new["score"] is not None:
                change = _added_score(old, new)
            else:
                change = "became_overdue" if overdue(new, now) else "still_waiting"
                direction = _file_direction(old["generated"], new["generated"])
                file_times.setdefault(change, Counter())[direction] += 1
        totals[change] += 1
        by_week.setdefault(old["week"], Counter())[change] += 1
    return dict(
        first_six_hours=totals.total(), changes=dict(totals),
        file_times={state: dict(counts) for state, counts in file_times.items()},
        weeks=[dict(week=week, first_six_hours=counts.total(), changes=dict(counts))
               for week, counts in sorted(by_week.items())],
    )


def _compare_schedule(previous, then, current, now):
    """Reconcile each seven-day window, comparing age only for exact starts."""
    shared, file_times = Counter(), {}
    boundary_file_times = defaultdict(Counter)
    older_file_weeks = set()
    previous_only, current_only, stale_current_only = Counter(), Counter(), Counter()
    for gid in sorted(previous.keys() | current.keys()):
        old, new = previous.get(gid), current.get(gid)
        before = old is not None and in_window(old, then)
        after = new is not None and in_window(new, now)
        if not before and not after:
            continue
        issue = "new_listing" if old is None else _match_issue(old, new)
        # Count a revised matchup on each side where its ID is in range.
        if before and (issue or not after):
            previous_only[issue or "kickoff_reached"] += 1
        if after and (issue or not before):
            reason = issue or "entered_window"
            current_only[reason] += 1
            if now - new["generated"] > FILE_LIMIT:
                stale_current_only[reason] += 1
        if issue:
            continue

        # An exact matchup can cross either boundary while both weekly
        # files are still recent. Compare timestamps even on those starts.
        direction = _file_direction(old["generated"], new["generated"])
        if direction == "older":
            older_file_weeks.update((old["week"], new["week"]))
        if not before:
            boundary_file_times["entered_window"][direction] += 1
            continue
        if not after:
            if new["score"] is not None:
                state = "new_weekly_score"
            else:
                state = "overdue" if overdue(new, now) else "first_six_hours"
            boundary_file_times[state][direction] += 1
            continue

        was_stale = then - old["generated"] > FILE_LIMIT
        is_stale = now - new["generated"] > FILE_LIMIT
        if was_stale:
            age = "still_stale" if is_stale else "became_recent"
        else:
            age = "became_stale" if is_stale else "still_recent"
        shared[age] += 1
        file_times.setdefault(age, Counter())[direction] += 1

    return dict(
        previous=shared.total() + previous_only.total(),
        current=shared.total() + current_only.total(),
        shared=dict(shared), file_times={age: dict(counts) for age, counts in file_times.items()},
        previous_only=dict(previous_only), current_only=dict(current_only),
        stale_current_only=dict(stale_current_only),
        boundary_file_times={state: dict(counts) for state, counts in boundary_file_times.items()},
        older_file_weeks=sorted(older_file_weeks),
    )


def _listing_state(event, now):
    """Classify the current evidence for a new listing or newly assigned kickoff."""
    if event["time"] is None:
        return "untimed"
    if event["score"] is not None:
        return "weekly_finals"
    if overdue(event, now):
        return "overdue"
    if _awaiting_score(event, now):
        return "first_six_hours"
    return "upcoming_7d" if in_window(event, now) else "later"


def _week_file_direction(previous_times, week, updated):
    if week not in previous_times:
        return "new_week"
    return _file_direction(previous_times[week], updated)


def _needs_listing_review(direction, counts):
    return direction in ("older", "unchanged") or bool(
        counts.keys() & {"weekly_finals", "overdue", "first_six_hours"}
    )


def _compare_outside_window(previous, then, current, now, previous_times):
    """Follow later and untimed listings even if a whole end week disappears."""
    later, untimed, missing = Counter(), Counter(), Counter()
    older, review = set(), set()
    assigned = defaultdict(Counter)
    end = then + SCHEDULE_WINDOW
    for gid, old in previous.items():
        start = old["time"]
        if start is not None and start <= end:
            continue
        new = current.get(gid)
        change = _team_issue(old, new)
        if new is None:
            missing[old["week"]] += 1
        elif change is None:
            if new["generated"] < old["generated"]:
                older.update((old["week"], new["week"]))
            if start is None:
                change = "still_untimed" if new["time"] is None else "time_assigned"
            elif new["time"] is None:
                change = "time_removed"
            elif start != new["time"]:
                change = "changed_matchup"
            elif start <= now:
                change = "kickoff_reached"
            else:
                change = "entered_window" if in_window(new, now) else "still_later"

        counts = untimed if start is None else later
        counts[change] += 1
        if change == "time_assigned":
            # A moved game can have a newer timestamp than its old listing
            # without any advance in the destination file.
            direction = _file_direction(old["generated"], new["generated"])
            destination = _week_file_direction(previous_times, new["week"], new["generated"])
            key = old["week"], new["week"], direction, destination
            assigned[key][_listing_state(new, now)] += 1
        elif change in ("missing_listing", "changed_matchup", "changed_mapping", "unresolved_codes", "time_removed"):
            review.add(old["week"])
            if new is not None:
                review.add(new["week"])

    rows = []
    for (prior, week, direction, destination), counts in sorted(assigned.items()):
        if destination == "older":
            older.add(week)
        if direction != "newer" or _needs_listing_review(destination, counts):
            review.update((prior, week))
        rows.append(dict(previous_week=prior, week=week, file_time=direction,
                         destination_file_time=destination, counts=dict(counts)))
    return dict(
        later=dict(later), untimed=dict(untimed), assigned_times=rows,
        missing_by_week=[dict(week=w, games=n) for w, n in sorted(missing.items())],
        older_file_weeks=sorted(older), review_weeks=sorted(review | older),
    )


def _score_change(before, after):
    """Compare weekly candidates only after confirming the same matchup."""
    if before == after:
        return "unchanged"
    if before[0] == before[1]:
        return "tie_score_changed" if after[0] == after[1] else "tie_removed"
    if after[0] == after[1]:
        return "became_tie"
    if (before[0] > before[1]) != (after[0] > after[1]):
        return "winner_reversed"
    return "same_winner"


def _compare_finals(previous, then, current, now, previous_times):
    """Keep losses visible even when other scores arrive in the same refresh."""
    shared, previous_only, current_only = Counter(), Counter(), Counter()
    arrivals, revisions = defaultdict(Counter), defaultdict(Counter)
    # The review clock measures the wait. The file clock measures source age.
    withdrawals = defaultdict(lambda: (Counter(), Counter()))
    review_weeks = set()
    older = 0
    for gid in sorted(previous.keys() | current.keys()):
        old, new = previous.get(gid), current.get(gid)
        before = old is not None and old["score"] is not None
        after = new is not None and new["score"] is not None
        if not before and not after:
            continue
        issue = "new_listing" if old is None else _match_issue(old, new)
        if before and after and not issue:
            change = _score_change(old["score"], new["score"])
            shared[change] += 1
            direction = _file_direction(old["generated"], new["generated"])
            if direction == "older":
                older += 1
            if change != "unchanged":
                # A game can move to a file newer than its former listing
                # even if the destination week's own clock did not advance.
                destination = _week_file_direction(previous_times, new["week"], new["generated"])
                revisions[old["week"], new["week"], direction, destination][change] += 1
            elif direction != "older":
                continue
        else:
            if before:
                previous_only[issue or "withdrawn"] += 1
                if not issue:
                    # A previous final guarantees kickoff passed. Only an
                    # exact unscored listing can rejoin the missing-score queue.
                    direction = _file_direction(old["generated"], new["generated"])
                    destination = _week_file_direction(previous_times, new["week"], new["generated"])
                    waits, phases = withdrawals[old["week"], new["week"], direction, destination]
                    waits["overdue" if overdue(new, now) else "first_six_hours"] += 1
                    phases[score_file_timing(new["time"], new["generated"])] += 1
            if after:
                reason = issue or _added_score(old, new)
                current_only[reason] += 1
                if not issue:
                    # A newly observed final can be in an older file. Keep the
                    # previous wait separate from the timestamp of that file.
                    direction = _file_direction(old["generated"], new["generated"])
                    destination = _week_file_direction(previous_times, new["week"], new["generated"])
                    key = old["week"], new["week"], _listing_state(old, then), direction, destination
                    arrivals[key][score_file_timing(new["time"], new["generated"])] += 1
                    if reason == "new_weekly_score":
                        continue
        for event in (old, new):
            if event is not None:
                review_weeks.add(event["week"])

    return dict(
        previous=shared.total() + previous_only.total(),
        current=shared.total() + current_only.total(),
        shared=dict(shared), previous_only=dict(previous_only), current_only=dict(current_only),
        older_shared_file=older, review_weeks=sorted(review_weeks),
        revisions=[
            dict(previous_week=prior, week=week, file_time=direction,
                 destination_file_time=destination, counts=dict(counts))
            for (prior, week, direction, destination), counts in sorted(revisions.items())
        ],
        arrivals=[
            dict(previous_week=prior, week=week, previous_state=state, file_time=direction,
                 destination_file_time=destination, first_six_hours=counts["first_six_hours"],
                 six_hours_or_later=counts["six_hours_or_later"])
            for (prior, week, state, direction, destination), counts in sorted(arrivals.items())
        ],
        withdrawals=[
            dict(previous_week=prior, week=week, file_time=direction, destination_file_time=destination,
                 first_six_hours=waits["first_six_hours"], overdue=waits["overdue"],
                 file_timing=dict(phases))
            for (prior, week, direction, destination), (waits, phases) in sorted(withdrawals.items())
        ],
    )


def _check_score_revisions(finals, previous, current, previous_times, current_times):
    """Recount changes by week pair so a swap cannot hide behind season totals."""
    expected = defaultdict(Counter)
    for gid in previous.keys() & current.keys():
        old, new = previous[gid], current[gid]
        if old["score"] is None or new["score"] is None or old["score"] == new["score"]:
            continue
        if not _match_issue(old, new):
            reason = _score_change(old["score"], new["score"])
            expected[old["week"], new["week"]][reason] += 1

    flagged = set(finals["review_weeks"])
    observed = Counter()
    for row in finals["revisions"]:
        prior, week = row["previous_week"], row["week"]
        counts = row["counts"]
        if (
            type(prior) is not int or type(week) is not int
            or prior not in flagged or week not in flagged
            or not isinstance(counts, dict) or counts != expected.get((prior, week))
            or prior not in previous_times or week not in current_times
            or row["file_time"] != _file_direction(previous_times[prior], current_times[week])
            or row["destination_file_time"] != _week_file_direction(previous_times, week, current_times[week])
            or any(type(n) is not int or n <= 0 for n in counts.values())
        ):
            raise SourceFormatError("Inconsistent weekly score revisions")
        del expected[prior, week]
        observed.update(counts)
    if expected or dict(observed) != {k: n for k, n in finals["shared"].items() if k != "unchanged"}:
        raise SourceFormatError("Incomplete weekly score revisions")


def _check_score_arrivals(report, previous_times, current_times):
    """Tie newly observed scores to prior queues without counting revised matchups."""
    finals = report["final_changes"]
    reasons = ("new_weekly_score", "score_without_newer_file")
    expected = Counter()
    for state, queue in (("first_six_hours", "previous_early"), ("overdue", "previous_overdue")):
        for row in report[queue]["weeks"]:
            for reason in reasons:
                expected[row["week"], state, reason] += row["changes"].get(reason, 0)

    observed, boundary, totals = Counter(), Counter(), Counter()
    for row in finals["arrivals"]:
        count = row["first_six_hours"] + row["six_hours_or_later"]
        state = row["previous_state"]
        prior, week = row["previous_week"], row["week"]
        if (
            prior not in previous_times or week not in current_times
            or row["file_time"] != _file_direction(previous_times[prior], current_times[week])
            or row["destination_file_time"] != _week_file_direction(previous_times, week, current_times[week])
        ):
            raise SourceFormatError("Inconsistent weekly score file times")
        reason = "new_weekly_score" if row["file_time"] == "newer" else "score_without_newer_file"
        totals[reason] += count
        if state == "upcoming_7d":
            boundary[row["file_time"]] += count
        elif state != "later":
            observed[prior, state, reason] += count

    scheduled = report["schedule_7d"]["boundary_file_times"].get("new_weekly_score", {})
    if (
        observed != expected or boundary != Counter(scheduled)
        or any(totals[key] != finals["current_only"].get(key, 0) for key in reasons)
    ):
        raise SourceFormatError("Incomplete weekly score arrivals")


def _check_score_transitions(finals, previous, then, current, now, previous_times, current_times):
    """Recount exact matches by both weeks. A balanced total can conceal a misplaced score."""
    arrivals, withdrawals, timing = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
    for gid in previous.keys() & current.keys():
        old, new = previous[gid], current[gid]
        if (old["score"] is None) == (new["score"] is None) or _match_issue(old, new):
            continue
        pair = old["week"], new["week"]
        phase = score_file_timing(new["time"], current_times[new["week"]])
        if new["score"] is None:
            withdrawals[pair][_listing_state(new, now)] += 1
            timing[pair][phase] += 1
        else:
            arrivals[pair, _listing_state(old, then)][phase] += 1

    for row in finals["arrivals"]:
        pair = row["previous_week"], row["week"]
        counts = arrivals.pop((pair, row["previous_state"]), None)
        if (
            not counts or any(type(w) is not int for w in pair)
            or any(type(row.get(k)) is not int or row[k] != counts[k]
                   for k in ("first_six_hours", "six_hours_or_later"))
        ):
            raise SourceFormatError("Inconsistent weekly score arrivals")
    if arrivals:
        raise SourceFormatError("Incomplete weekly score arrivals")

    flagged = set(finals["review_weeks"])
    total = 0
    for row in finals["withdrawals"]:
        pair = row["previous_week"], row["week"]
        prior, week = pair
        counts = withdrawals.pop(pair, None)
        phases = row.get("file_timing")
        if (
            not counts or type(prior) is not int or type(week) is not int
            or prior not in flagged or week not in flagged
            or row["file_time"] != _file_direction(previous_times[prior], current_times[week])
            or row.get("destination_file_time") != _week_file_direction(previous_times, week, current_times[week])
            or any(type(row.get(k)) is not int or row[k] != counts[k] for k in ("first_six_hours", "overdue"))
            or not isinstance(phases, dict) or phases != timing[pair]
            or any(type(n) is not int for n in phases.values())
        ):
            raise SourceFormatError("Inconsistent weekly score withdrawals")
        total += counts.total()
    reported = finals["previous_only"].get("withdrawn", 0)
    if withdrawals or type(reported) is not int or reported != total:
        raise SourceFormatError("Incomplete weekly score withdrawals")

    shared = sum(finals["shared"].values())
    for side, events in (("previous", previous), ("current", current)):
        expected = sum(event["score"] is not None for event in events.values())
        if (
            type(finals[side]) is not int or finals[side] != expected
            or shared + sum(finals[side + "_only"].values()) != expected
        ):
            raise SourceFormatError("Inconsistent weekly final totals")


def _new_listings(previous, previous_times, current, now):
    """Account for IDs absent from the entire earlier snapshot, including late starts."""
    totals = Counter()
    by_week = defaultdict(Counter)
    times = {}
    for gid, event in current.items():
        if gid in previous:
            continue
        week = event["week"]
        times[week] = event["generated"]
        by_week[week][_listing_state(event, now)] += 1

    rows, review = [], []
    for week, counts in sorted(by_week.items()):
        totals.update(counts)
        updated = times[week]
        direction = _week_file_direction(previous_times, week, updated)
        if _needs_listing_review(direction, counts):
            review.append(week)
        rows.append(dict(week=week, counts=dict(counts), file_time=direction,
                         stale=now - updated > FILE_LIMIT))
    return dict(total=totals.total(), counts=dict(totals), weeks=rows, review_weeks=review)


def _week_moves(previous, previous_times, current, current_times, now):
    """Track changes in file membership by ID, independent of matchup or score agreement."""
    groups = defaultdict(Counter)
    for gid, old in previous.items():
        new = current.get(gid)
        if new is not None and old["week"] != new["week"]:
            groups[old["week"], new["week"]][_listing_state(new, now)] += 1

    moves, review = [], set()
    total = 0
    for (origin, destination), counts in sorted(groups.items()):
        # Compare each file to its own prior version. Comparing only the
        # two listings can hide a silent edit to either weekly file.
        departure = (
            _file_direction(previous_times[origin], current_times[origin])
            if origin in current_times else "removed_week"
        )
        arrival = _week_file_direction(previous_times, destination, current_times[destination])
        if departure != "newer":
            review.add(origin)
        if arrival in ("unchanged", "older"):
            review.add(destination)
        total += counts.total()
        moves.append(dict(
            previous_week=origin, week=destination, origin_file_time=departure,
            destination_file_time=arrival, counts=dict(counts),
        ))
    warnings = weekly_move_warnings(previous, current)
    for row in warnings:
        review.update((row["previous_week"], row["week"]))
    result = dict(total=total, moves=moves, review_weeks=sorted(review))
    if warnings:
        result["warnings"] = warnings
    return result


def _nfl_event_links(previous, current, now):
    """Compare the two independently checked sets without joining their results."""
    destination = {row["provider"]: gid for gid, row in current.items() if row["provider"]}
    reassigned = defaultdict(Counter)
    changed = defaultdict(Counter)
    review = set()
    linked = 0
    for gid, old in previous.items():
        reference = old["provider"]
        if not reference:
            continue
        linked += 1
        week = old["week"]
        # A retained listing can lose its reference while the same reference
        # appears on a different listing. Report both reasons for review.
        if gid in current and current[gid]["provider"] != reference:
            reason = "replaced" if current[gid]["provider"] else "removed"
            changed[week][reason] += 1
            review.add(week)
        other = destination.get(reference)
        if other is not None and other != gid:
            new = current[other]
            reassigned[week, new["week"]][_listing_state(new, now)] += 1
            review.update((week, new["week"]))
    return dict(
        previous=linked, current=len(destination), review_weeks=sorted(review),
        changed=[dict(week=w, counts=dict(counts)) for w, counts in sorted(changed.items())],
        reassigned=[
            dict(previous_week=w, week=n, counts=dict(counts))
            for (w, n), counts in sorted(reassigned.items())
        ],
    )


def _mapping_changes(previous, current):
    """Count each affected ID once even if both weekly scores are present."""
    sides = Counter()
    weeks = set()
    for gid, old in previous.items():
        new = current.get(gid)
        if _team_issue(old, new) == "changed_mapping":
            sides[_changed_side(old, new)] += 1
            weeks.update((old["week"], new["week"]))
    return dict(games=sides.total(), sides=dict(sides), review_weeks=sorted(weeks))


def _playoff_round_changes(previous, current):
    """Trace explicitly empty NFL files without inferring any expected round."""
    rows, review = [], []
    for week in NFL_PLAYOFF_WEEKS:
        before, old = previous.get(week, ("absent", None))
        after, new = current.get(week, ("absent", None))
        if "pending" not in (before, after):
            continue
        direction = _file_direction(old, new) if old and new else None
        if (after == "absent" or before == "listed" or direction == "older"
                or (after == "listed" and direction == "unchanged")):
            review.append(week)
        rows.append(dict(week=week, previous=before, current=after, file_time=direction))
    return dict(weeks=rows, review_weeks=review)


def _overdue_origin(old, new, then):
    """Only carry forward a prior score state for an unchanged matchup."""
    if old is None:
        return "new_listing"
    issue = _team_issue(old, new)
    if issue:
        return issue
    if old["time"] is None:
        return "time_assigned"
    if old["time"] != new["time"]:
        return "changed_matchup"
    state = _listing_state(old, then)
    return {"weekly_finals": "withdrawn", "overdue": "still_overdue"}.get(state, state)


def _current_overdue(previous, then, current, now, previous_times, current_times):
    """Explain the current queue by destination week, independently of earlier totals."""
    groups = defaultdict(Counter)
    for gid, new in current.items():
        if overdue(new, now):
            groups[new["week"]][_overdue_origin(previous.get(gid), new, then)] += 1
    weeks, totals = [], Counter()
    for week, counts in sorted(groups.items()):
        totals.update(counts)
        updated = current_times[week]
        weeks.append(dict(
            week=week, overdue=counts.total(), counts=dict(counts),
            file_time=_week_file_direction(previous_times, week, updated),
            stale=now - updated > FILE_LIMIT,
        ))
    return dict(overdue=totals.total(), counts=dict(totals), weeks=weeks)


def _check_overdue_origins(report, overdue_by_week):
    """Reconcile the current weeks with independently counted transitions."""
    queue = report["current_overdue"]
    counts = Counter(queue["counts"])
    # Four earlier comparisons retain the destination week. Compare at
    # that granularity so offsetting changes across weeks cannot cancel.
    expected = Counter()
    for week in report["previous_overdue"]["weeks"]:
        for row in week["still_overdue"]:
            expected[row["week"], "still_overdue"] += row["games"]
    for row in report["final_changes"]["withdrawals"]:
        expected[row["week"], "withdrawn"] += row["overdue"]
    for row in report["new_listings"]["weeks"]:
        expected[row["week"], "new_listing"] += row["counts"].get("overdue", 0)
    for row in report["previous_outside_7d"]["assigned_times"]:
        expected[row["week"], "time_assigned"] += row["counts"].get("overdue", 0)

    actual, combined = Counter(), Counter()
    for row in queue["weeks"]:
        combined.update(row["counts"])
        for key in ("still_overdue", "withdrawn", "new_listing", "time_assigned"):
            actual[row["week"], key] += row["counts"].get(key, 0)
    boundary = report["schedule_7d"]["boundary_file_times"]
    if (
        queue["overdue"] != sum(overdue_by_week.values())
        or {row["week"]: row["overdue"] for row in queue["weeks"]} != overdue_by_week
        or any(row["overdue"] != sum(row["counts"].values()) for row in queue["weeks"])
        or combined != counts or actual != expected
        or counts["first_six_hours"] != report["previous_early"]["changes"].get("became_overdue", 0)
        or counts["upcoming_7d"] != sum(boundary.get("overdue", {}).values())
    ):
        raise SourceFormatError("Incomplete current overdue comparison")


def _compare_seasons(league, season, current, now, previous, current_rounds, current_times):
    path, then = previous
    manifest = source_json(path.read_bytes())
    if manifest["season"] != season or then >= now:
        raise SourceFormatError("Expected an earlier check of the same season")
    rows = []
    totals = Counter()
    earlier, previous_times, prior_rounds = {}, {}, {}
    for week, report, events in checked_weeks(league, manifest, path.parent, then):
        # Empty playoff rounds also have a timestamp to compare.
        previous_times[week["week"]] = utc(week["generatedAt"])
        number = week["week"]
        if league == "NFL" and number in NFL_PLAYOFF_WEEKS:
            prior_rounds[number] = ("listed" if events else "pending", previous_times[number])
        prior_week = dict(_comparison_events(league, week, events))
        earlier.update(prior_week)
        if not report["overdue"]:
            continue
        row = _compare_overdue_week(number, prior_week, then, current)
        if row["overdue"] != report["overdue"]:
            raise SourceFormatError("Incomplete overdue comparison")
        rows.append(row)
        totals.update(row["changes"])
    report = dict(
        team_mapping_changes=_mapping_changes(earlier, current),
        week_moves=_week_moves(earlier, previous_times, current, current_times, now),
        new_listings=_new_listings(earlier, previous_times, current, now),
        previous_overdue=dict(overdue=totals.total(), changes=dict(totals),
                              weeks=sorted(rows, key=lambda row: row["week"])),
        previous_early=_compare_early(earlier, then, current, now),
        current_overdue=_current_overdue(earlier, then, current, now, previous_times, current_times),
        schedule_7d=_compare_schedule(earlier, then, current, now),
        previous_outside_7d=_compare_outside_window(earlier, then, current, now, previous_times),
        final_changes=_compare_finals(earlier, then, current, now, previous_times),
    )
    _check_score_revisions(report["final_changes"], earlier, current, previous_times, current_times)
    _check_score_arrivals(report, previous_times, current_times)
    _check_score_transitions(report["final_changes"], earlier, then, current, now, previous_times, current_times)
    if league == "NFL":
        report["playoff_round_changes"] = _playoff_round_changes(prior_rounds, current_rounds)
        report["nfl_event_links"] = _nfl_event_links(earlier, current, now)
    # Count each game at the earlier clock only. A later game can now
    # also appear in the current window or among new weekly finals.
    outside = report["previous_outside_7d"]
    assigned = sum(sum(row["counts"].values()) for row in outside["assigned_times"])
    if assigned != outside["untimed"].get("time_assigned", 0):
        raise SourceFormatError("Incomplete assigned kickoff comparison")
    accounted = (
        totals.total() + report["previous_early"]["first_six_hours"]
        + report["final_changes"]["previous"] + report["schedule_7d"]["previous"]
        + sum(outside["later"].values()) + sum(outside["untimed"].values())
    )
    if accounted != sum(entry["games"] for entry in manifest["weeks"]):
        raise SourceFormatError("Incomplete previous season comparison")
    added = report["new_listings"]
    upcoming = report["schedule_7d"]["current_only"].get("new_listing", 0)
    finals = report["final_changes"]["current_only"].get("new_listing", 0)
    if (
        added["total"] != len(current.keys() - earlier.keys())
        or added["counts"].get("upcoming_7d", 0) != upcoming
        or added["counts"].get("weekly_finals", 0) != finals
    ):
        raise SourceFormatError("Incomplete new listing comparison")
    return report


def inspect_season(league, manifest, folder, now, *, recheck=False, previous=None):
    """Count exposure to stale files without treating weekly scores as verified."""
    totals = Counter(stale_weeks=0)
    queue, preview = [], []
    overdue_by_week = {}
    current, current_rounds, current_times = {}, {}, {}
    for week, report, events in checked_weeks(league, manifest, folder, now):
        if previous is not None:
            if report["overdue"]:
                overdue_by_week[week["week"]] = report["overdue"]
            current.update(_comparison_events(league, week, events))
            current_times[week["week"]] = utc(week["generatedAt"])
            if league == "NFL" and week["week"] in NFL_PLAYOFF_WEEKS:
                current_rounds[week["week"]] = (
                    "listed" if events else "pending", current_times[week["week"]]
                )
        if recheck:
            item = _week_recheck(week, report, events, now)
            if item is not None:
                queue.append(item)
            upcoming = _week_preview(week, events, now)
            if upcoming is not None:
                preview.append(upcoming)
        totals["weeks"] += 1
        if report.pop("older_than_24h"):
            totals["stale_weeks"] += 1
        totals.update(report)
    unlisted, gaps = week_files(folder, [entry["week"] for entry in manifest["weeks"]])
    result = dict(totals, unlisted_files=len(unlisted), internal_gaps=len(gaps))
    if recheck:
        result["rechecks"] = [row for _, row in sorted(queue)]
        result["window_entries_24h"] = [row for _, row in sorted(preview)]
    if previous is not None:
        result.update(_compare_seasons(
            league, manifest["season"], current, now, previous, current_rounds, current_times
        ))
        _check_overdue_origins(result, overdue_by_week)
    return result


def inspect_week(league, manifest, week, now):
    entry = manifest_weeks(league, manifest).get(week["week"])
    if entry is None:
        raise ValueError("Week missing from manifest")
    return _inspect_entry(
        league, manifest["season"], entry, week, now, assignments=_assignments(league)
    )


def _inspect_entry(league, season, entry, week, now, *, assignments):
    """Keep event details local to the builder. Only the report is printable."""
    number = entry["week"]
    if type(week["season"]) is not int or week["season"] != season:
        raise ValueError("Season mismatch")
    if type(week["week"]) is not int or week["week"] != number:
        raise ValueError("Week mismatch")
    generated = utc(week["generatedAt"])
    if generated > now:
        raise ValueError("Future timestamp")
    college = league == "CFB"
    if college:
        slate = week["weekGames"]
    else:
        schedule = week["schedule"]
        if type(schedule["week"]) is not int or schedule["week"] != number:
            raise ValueError("NFL schedule week mismatch")
        slate = schedule["games"]
        if entry["games"] == 0 and (slate != [] or schedule.get("byes") != []):
            raise SourceFormatError("Invalid pending NFL playoff round")
    events = {}
    unresolved = 0
    stale = now - generated > FILE_LIMIT
    counts = dict(
        unresolved_codes=0, unresolved_codes_upcoming_7d=0,
        unresolved_codes_overdue=0, unresolved_codes_finals=0,
        unconfirmed=0, upcoming=0, first_six_hours=0, overdue=0, weekly_finals=0,
        upcoming_7d=0, expiring_upcoming_7d=0, overdue_file_before_kickoff=0,
        overdue_file_at_kickoff=0, overdue_file_first_six_hours=0, overdue_file_six_hours_or_later=0,
        early_file_before_kickoff=0, early_file_at_kickoff=0,
        early_file_after_kickoff=0, score_checks_next_hour=0,
    )
    for game in slate:
        gid = game["id"]
        if not isinstance(gid, str) or gid in events:
            raise ValueError("Invalid event key")
        placeholders = 0
        if college:
            if type(game["week"]) is not int or game["week"] != number:
                raise ValueError("Invalid college game")
            codes = [game[side].get("abbr") for side in ("away", "home")]
            for code in codes:
                if code is not None and (not isinstance(code, str) or len(code) > 40):
                    raise SourceFormatError("Invalid college team code")
            placeholders = pending_opponents(game)
            keys = [college_team_key(game[x]) for x in ("away", "home")]
            sides = [game[x]["name"] for x in ("away", "home")]
            if None in keys:
                unresolved += 1
            elif keys[0] == keys[1]:
                raise ValueError("Invalid college keys")
        else:
            if len(gid) > 40 or not re.fullmatch(f"{season}_{number:02d}_[A-Z]+_[A-Z]+", gid):
                raise ValueError("Invalid NFL game")
            codes = gid.split("_")[2:]
            sides = [game["away"],game["home"]]
        if any(not isinstance(s, str) or not s.strip() for s in sides) or (
            sides[0] == sides[1] and placeholders != 2
        ):
            raise ValueError("Invalid pairing")
        kickoff = weekly_kickoff(game, college)
        score = weekly_score(game, college, kickoff, generated, now)
        event = dict(time=kickoff, score=score, generated=generated, codes=codes)
        # Count affected games once even if both sides lack a code. Keep
        # schedule and final candidate totals independent of identity checks.
        if not resolved_codes(*codes):
            counts["unresolved_codes"] += 1
            if score is not None:
                counts["unresolved_codes_finals"] += 1
            elif in_window(event, now):
                counts["unresolved_codes_upcoming_7d"] += 1
            elif overdue(event, now):
                counts["unresolved_codes_overdue"] += 1
        events[gid] = event
        if kickoff is None:
            counts["unconfirmed"] += 1
        elif score is not None:
            counts["weekly_finals"] += 1
        elif kickoff > now:
            counts["upcoming"] += 1
            if in_window(event, now):
                counts["upcoming_7d"] += 1
                if not stale and kickoff - generated > FILE_LIMIT:
                    counts["expiring_upcoming_7d"] += 1
        elif overdue(event, now):
            counts["overdue"] += 1
            counts["overdue_file_" + score_file_timing(kickoff, generated)] += 1
        else:
            counts["first_six_hours"] += 1
            if generated < kickoff:
                counts["early_file_before_kickoff"] += 1
            elif generated == kickoff:
                counts["early_file_at_kickoff"] += 1
            else:
                counts["early_file_after_kickoff"] += 1
            # Advisory only. The six-hour check does not establish a final.
            if SCORE_DELAY - (now - kickoff) <= timedelta(hours=1):
                counts["score_checks_next_hour"] += 1
    if len(events) != entry["games"]:
        raise ValueError("Incomplete schedule")
    _check_week_dates(entry, events)
    if college and set(entry["ids"]) != events.keys():
        raise ValueError("Inconsistent college manifest IDs")
    assignments.check_week(week, events)
    report = dict(
        unresolved_pairings=unresolved,
        events=len(events),
        older_than_24h=stale,
        stale_upcoming_7d=counts["upcoming_7d"] if stale else 0,
        stale_first_six_hours=counts["first_six_hours"] if stale else 0,
        stale_overdue=counts["overdue"] if stale else 0,
        **counts,
    )
    if not events:
        report["pending_playoff_rounds"] = 1
    return report, events


if __name__ == "__main__":
    try:
        _, league, path, *files = sys.argv
        manifest = source_json(Path(path).read_bytes())
        now = datetime.now(timezone.utc)
        previous = None
        recheck = files[:1] == ["--recheck"]
        if recheck and len(files) > 1:
            _, option, prior_path, prior_time = files
            if option != "--compare":
                raise ValueError("Invalid option")
            previous = Path(prior_path), utc(prior_time)
        if files and not recheck:
            week, = files
            report = inspect(league, manifest, source_json(Path(week).read_bytes()), now)
        else:
            report = inspect_season(
                league, manifest, Path(path).parent, now, recheck=recheck, previous=previous
            )
        print(json.dumps(report) if recheck else report)
        if previous is not None:
            if report["team_mapping_changes"]["review_weeks"]:
                sys.exit("Review required. Check weekly team mappings and season warnings.")
            if league == "NFL" and report["nfl_event_links"]["review_weeks"]:
                sys.exit("Review required. Check NFL event links and weekly listings.")
            if report["week_moves"]["review_weeks"]:
                sys.exit("Review required. Check week moves, weekly file times and season warnings.")
            if report["final_changes"]["review_weeks"]:
                sys.exit("Review required. Check weekly final changes and season warnings.")
            if league == "NFL" and report["playoff_round_changes"]["review_weeks"]:
                sys.exit("Review required. Check NFL playoff round coverage and update times.")
            if report["new_listings"]["review_weeks"]:
                sys.exit("Review required. Check new listings at or after kickoff or without a newer weekly file.")
            early = report["previous_early"]
            if (
                early["changes"].keys() - {"still_waiting", "new_weekly_score"}
                or any("older" in counts for counts in early["file_times"].values())
            ):
                sys.exit("Review required. Check previously started games and season warnings.")
            schedule = report["schedule_7d"]
            if (
                schedule["previous_only"].keys() - {"kickoff_reached"}
                or schedule["current_only"].keys() - {"new_listing", "entered_window"}
                or schedule["older_file_weeks"]
            ):
                sys.exit("Review required. Check schedule changes, file times and season warnings.")
            if report["previous_outside_7d"]["review_weeks"]:
                sys.exit("Review required. Check later or untimed listings, assigned kickoffs and season warnings.")
        changes = report.get("previous_overdue", {}).get("changes", {})
        if changes.keys() - {"new_weekly_score"}:
            sys.exit("Review required. Check previous overdue games and current season warnings.")
        if any(report.get(key) for key in (
            "unresolved_pairings", "unresolved_codes", "unconfirmed", "older_than_24h", "overdue",
            "stale_weeks", "unlisted_files", "internal_gaps",
        )):
            sys.exit("Review required. Check coverage, file age, pairings, team codes, kickoff times and overdue scores.")
    except SourceFormatError as exc:
        sys.exit(f"Rejected weekly input. {exc}.")
    except (KeyError, TypeError, ValueError, OSError, OverflowError, AttributeError, RecursionError):
        sys.exit("Rejected weekly input. Check file, schema, identity, coverage and time.")
