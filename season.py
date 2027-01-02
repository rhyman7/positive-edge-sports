"""Build a local review page from read-only football snapshots."""

import argparse
import os
import tempfile
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from basketball import basketball
from forward import check_frozen_panel, cohort_applies, load_review
from pathlib import Path

from build import ROOT, season_page
from evaluation import (
    ArchiveWeeks,
    FORECAST_EDIT_TIMING,
    FORECAST_MATCHUP_FIELDS,
    FREEZE_MOVES,
    PENDING_FORECAST_LABELS,
    archive_status,
    evaluate,
    finite,
    missing_score_reason,
    stamp,
)
from preflight import (
    CHANGED_INPUT, FILE_LIMIT, NFL_PLAYOFF_WEEKS, SCHEDULE_WINDOW, SCORE_DELAY, SourceFormatError,
    WEEK_CHANGE_FIELDS, WEEK_REVIEW_FIELDS, checked_weeks, college_team_key, in_window, overdue, pending_nfl_round,
    resolved_codes, score_file_timing, source_bytes, source_json, utc, valid_college_id, valid_weekly_pair,
    validate_weekly_final, week_files, week_file_coverage, window_entry_24h,
)

SIDES = ("away", "home")
ARCHIVE_COMPARISONS = {"archiveScoreChanges": "score", "archiveForecastChanges": "forecast"}


def check(condition):
    if not condition:
        raise ValueError("Inconsistent input. No snapshot produced.")


def read(path, file_hashes=None):
    return source_json(source_bytes(path, file_hashes))


def ratings(data, season, now):
    check(data["season"] == season and utc(data["generatedAt"]) <= now)
    check(len(data["teams"]) == data["teamCount"] > 1)
    out = {}
    for name, t in data["teams"].items():
        check(re.fullmatch(r"[\w .&'()/-]{1,60}", name))
        row = [t["net"], t["rk"]["net"]]
        for k in ("off", "def"):
            row.extend(t[k][stat] for stat in ("raw", "adj", "pass", "rush", "sr"))
        check(all(finite(v) for v in row))
        check(type(row[1]) is int and 1 <= row[1] <= data["teamCount"])
        check(0 <= row[6] <= 100 and 0 <= row[11] <= 100)
        check(all(abs(v) <= 10 for i, v in enumerate(row) if i not in (1, 6, 11)))
        check(abs(row[3] - row[8] - row[0]) <= 0.00101)
        out[name] = row
    return out


def schedules(folder, league, manifest, now, *, pending_updates=None, file_hashes=None):
    events, names = {}, defaultdict(set)
    unresolved = 0
    weeks = checked_weeks(league.upper(), manifest, folder, now, file_hashes=file_hashes)
    for week, report, validated in weeks:
        if pending_updates is not None and report.get("pending_playoff_rounds"):
            pending_updates[week["week"]] = utc(week["generatedAt"]).isoformat()
        unresolved += report["unresolved_pairings"]
        college = league == "cfb"
        for g in week["weekGames"] if college else week["schedule"]["games"]:
            check(g["id"] not in events)
            event = validated[g["id"]]
            keys = {side: college_team_key(g[side]) if college else g[side] for side in SIDES}
            for code, side in zip(event["codes"], SIDES):
                key = keys[side]
                if code and key:
                    names[code].add(key)
            events[g["id"]] = dict(
                **event,
                resolved=all(keys.values()),
                week=week["week"],
            )
            if college:
                # A TBD slot has no named team to identify. Never borrow a
                # missing key from the same abbreviation in another week.
                missing = [
                    side for side in SIDES
                    if g[side]["name"] != "TBD" and not keys[side]
                ]
                if missing:
                    events[g["id"]]["missing_key_side"] = (
                        "both" if len(missing) == 2 else missing[0]
                    )
    return events, names, unresolved


def week_inventory(folder, manifest, events, verified, now):
    """Count only validated weekly events. Unlisted files supply names only."""
    indexed = {entry["week"]: entry["games"] for entry in manifest["weeks"]}
    unlisted, gaps = week_files(folder, indexed)
    # Keep validated empty files out of the game-based comparison index.
    pending = sorted(entry["week"] for entry in manifest["weeks"] if pending_nfl_round(entry))
    for number in pending:
        del indexed[number]

    grouped = defaultdict(list)
    for gid, event in events.items():
        grouped[event["week"]].append((gid, event))
    check(grouped.keys() == indexed.keys())
    rows = []
    starts = []
    for number, count in sorted(indexed.items()):
        games = grouped[number]
        check(type(count) is int and count == len(games))
        updated = games[0][1]["generated"]
        check(all(e["generated"] == updated for _, e in games))
        times = [e["time"] for _, e in games if e["time"] is not None]
        starts.extend(times)
        confirmed = sum(gid in verified for gid, _ in games)
        missing = sum(e["score"] is None for _, e in games)
        rows.append(
            dict(
                week=number,
                updated=updated.isoformat(),
                lastStart=max(times).isoformat() if times else None,
                games=count,
                verified=confirmed,
                unverified=count - missing - confirmed,
                missing=missing,
                overdue=sum(overdue(e, now) for _, e in games),
                undated=count - len(times),
            )
        )
    future = [start for start in starts if start > now]
    inventory = dict(
        weeks=rows,
        unlisted=unlisted,
        gaps=gaps,
        nextStart=min(future).isoformat() if future else None,
        lastStart=max(starts).isoformat() if starts else None,
    )
    if pending:
        inventory["pendingRounds"] = pending
    return inventory


def weekly_key_index(events):
    """College key availability only. Never copy identifiers into this index."""
    rows = []
    for gid, event in sorted(events.items()):
        if "TBD" in event["codes"]:
            status = "pending"
        elif event["resolved"]:
            status = "present"
        else:
            status = event["missing_key_side"]
        rows.append([gid, status])
    return rows


def weekly_index(events, verified):
    """Private comparison rows. Unconfirmed scores never enter the index."""
    rows = []
    for gid, event in sorted(events.items()):
        result = None
        if event["score"] is not None:
            result = event["score"] if gid in verified else "unverified"
        rows.append(
            [
                gid,
                event["week"],
                *event["codes"],
                event["time"].isoformat() if event["time"] else None,
                result,
            ]
        )
    return rows


def archive_code(code):
    """Keep a bounded schedule key without coercing malformed fields."""
    return code if isinstance(code, str) and code.strip() and len(code) <= 40 else None


def schedule_keys(kickoff, away, home):
    return dict(
        time=kickoff.isoformat() if kickoff else None,
        away=archive_code(away),
        home=archive_code(home),
    )


def duplicate_schedules(archive_weeks, events):
    """Link every occurrence to its weekly ID without selecting a winner."""
    if archive_weeks.invalid:
        return None
    rows = []
    for gid, occurrences in sorted(archive_weeks.duplicates.items()):
        event = events[gid]
        weekly = schedule_keys(event["time"], *event["codes"])
        entries = [
            dict(
                week=week,
                reconstructed=rebuilt,
                **schedule_keys(entry.kickoff, entry.away, entry.home),
            )
            for week, rebuilt, entry in occurrences
        ]
        rows.append(dict(id=gid, weekly=dict(week=event["week"], **weekly), entries=entries))
    return rows


def _elapsed_archive_score(entry, now):
    """Only unique original records can carry the recorded-score label."""
    return (entry.label == "Score recorded" and entry.kickoff is not None and entry.kickoff < now
            and resolved_codes(entry.away, entry.home))


def result_gaps(
    events, verified, checks, now, archive=None, *, pairs=None, archive_weeks=None
):
    """One row per unverified weekly final or overdue start, newest first."""
    rows = []
    for gid, event in events.items():
        start = event["time"]
        if event["score"] is None:
            if not overdue(event, now):
                continue
            reason = missing_score_reason(event)
        elif gid in verified:
            continue
        else:
            reason = checks.get(gid, "Archive entry missing")
        row = dict(
            id=gid,
            week=event["week"],
            pair=pairs.get(gid) if pairs is not None else None,
            time=start.isoformat(),
            away=event["codes"][0],
            home=event["codes"][1],
            archive=archive_status(archive, gid, start, event["codes"]),
            updated=event["generated"].isoformat(),
            reason=reason,
            final=event["score"] is not None,
        )
        if "missing_key_side" in event:
            row["missingKeySide"] = event["missing_key_side"]
        if row["archive"] == "No entry" and archive_weeks is not None:
            row["archiveWeek"] = archive_weeks.status(event["week"])
        # Only a unique original archive entry can carry this status.
        if row["archive"] == "Different kickoff or teams":
            entry = archive[gid]
            row["archiveMatchup"] = schedule_keys(entry.kickoff, entry.away, entry.home)
            if _elapsed_archive_score(entry, now):
                row["archiveMatchupScored"] = True
                if entry.freeze_timing is not None:
                    row["archiveFreezeTiming"] = entry.freeze_timing
        rows.append(row)
    return sorted(rows, key=lambda row: row["time"], reverse=True)


def _board_label_matches(label, team, known_names):
    """Allow a mascot suffix only if no longer known team name fits."""
    if not isinstance(label, str) or label != " ".join(label.split()):
        return False
    if label == team:
        return True
    if not label.startswith(team + " "):
        return False
    # Keep the team resolved from the weekly code. Never switch schools
    # based on a label, even when the label is an exact match elsewhere.
    return not any(
        len(other) > len(team) and (label == other or label.startswith(other + " "))
        for other in known_names
    )


def resolve_pair(codes, names, teams, board_game=None, *, known_names=None):
    """Return the first failed identity check without exposing source fields."""
    if not resolved_codes(*codes):
        if any(not isinstance(code, str) or not code.strip() for code in codes):
            return None, "Missing team code"
        return None, "Unresolved team codes"
    pair = []
    for side, code in zip(SIDES, codes):
        keys = names.get(code)
        if not keys:
            return None, "No team mapping"
        if len(keys) != 1:
            return None, "Ambiguous team code"
        team = next(iter(keys))
        if team not in teams:
            return None, "Team outside ratings"
        if board_game is not None:
            label = board_game.get(side + "_name")
            if known_names is None:
                known_names = set(teams).union(*names.values())
            if not _board_label_matches(label, team, known_names):
                return None, "Board team name differs"
        pair.append(team)
    if len(set(pair)) != 2:
        return None, "Teams resolve to the same identity"
    return pair, None


def adjacent_starts(events, names, teams, now):
    """Find the nearest timed listings for each team in an upcoming game."""
    schedule = defaultdict(lambda: defaultdict(list))
    undated = Counter()
    unmapped = 0
    for gid, event in events.items():
        pair, reason = resolve_pair(event["codes"], names, teams)
        if not event["resolved"] or reason:
            unmapped += 1
            continue
        if not event["time"]:
            undated.update(pair)
            continue
        for i, team in enumerate(pair):
            schedule[team][event["time"]].append([gid, pair[1 - i]])

    by_game = defaultdict(dict)
    for team, starts in schedule.items():
        # Keep all games at a shared kickoff. Picking one by ID would conceal
        # a conflict. Week numbers also need not follow kickoff order.
        groups = [sorted(starts[t]) for t in sorted(starts)]
        for i, group in enumerate(groups):
            for gid, _ in group:
                if events[gid]["time"] <= now or events[gid]["score"] is not None:
                    continue
                by_game[gid][team] = dict(
                    before=groups[i - 1] if i else [],
                    after=groups[i + 1] if i + 1 < len(groups) else [],
                    overlap=len(group) - 1,
                    undated=undated[team],
                )
    return dict(unmapped=unmapped, byGame=dict(by_game))


def football_history(events, names, teams, verified):
    """Return verified logs and exact team identities for gap reconciliation."""
    history = {t: [] for t in teams}
    pairs = {}
    for gid, event in events.items():
        if not event["resolved"]:
            continue
        pair, reason = resolve_pair(event["codes"], names, teams)
        if reason:
            continue
        if gid not in verified:
            # Kickoff alone cannot distinguish simultaneous or unresolved games.
            pairs[gid] = pair
            continue
        score = event["score"]
        check(score is not None)
        start = event["time"].isoformat()
        for i, team in enumerate(pair):
            history[team].append([start, pair[1 - i], score[i], score[1 - i]])
    return history, pairs


def unresolved_reason(event):
    return "Opponent pending" if "TBD" in event["codes"] else "Missing weekly team key"


def notebook_outcomes(events, names, teams, verified):
    """A verified score still needs a unique, resolved matchup for personal grading."""
    outcomes = {}
    for gid, event in events.items():
        if gid not in verified or not event["resolved"] or event["score"] is None:
            continue
        pair, reason = resolve_pair(event["codes"], names, teams)
        if not reason:
            outcomes[gid] = [event["time"].isoformat(), *pair, *event["score"]]
    return outcomes


# An archive label explains the evidence available for this exact listing.
# The evaluator's exclusion can be broader (e.g. malformed and differing scores).
_UNVERIFIED_REASONS = {
    "No entry": "Archive entry missing",
    "Results unavailable": "Archive score missing",
    "No score": "Archive score missing",
    "Incomplete score": "Archive score missing",
    "Invalid score": "Score conflict",
    "Score recorded": "Score conflict",
    "Different kickoff or teams": "Kickoff or identity conflict",
    "Unresolved team codes": "Unresolved team codes",
    "Ambiguous event identity": "Ambiguous event identity",
    "Reconstructed archive": "Reconstructed archive",
}


def _check_unverified_results(
    data, weekly, events, names, verified, checks, archive, archive_weeks, now
):
    """Check both derived views against source evidence, including games without scores."""
    rows = data["audit"]["gaps"]
    gaps = {row["id"]: row for row in rows}
    check(len(gaps) == len(rows))
    for gid in events.keys() - verified:
        event = events[gid]
        start, updated, codes = event["time"], event["generated"], event["codes"]
        kickoff = start.isoformat() if start else None
        final = event["score"] is not None
        check(updated <= now and type(weekly[gid][1]) is int)
        check(weekly[gid] == [gid, event["week"], *codes, kickoff, "unverified" if final else None])
        label = archive_status(archive, gid, start, codes)
        check(label in _UNVERIFIED_REASONS)
        if final:
            validate_weekly_final(event["score"], start, updated, now)
            reason = _UNVERIFIED_REASONS[label]
            check(checks.get(gid, "Archive entry missing") == reason)
        elif start is None:
            reason = "Kickoff unknown"
        elif start >= now:
            reason = "Awaiting kickoff"
        else:
            reason = missing_score_reason(event)

        # A mapping failure takes precedence in the notebook only. The result
        # gap must still explain the score evidence, even for an unmapped team.
        pair, mapping = resolve_pair(codes, names, data["teams"])
        if not event["resolved"]:
            pair, mapping = None, unresolved_reason(event)
        late = overdue(event, now)
        evidence = dict(time=kickoff, updated=updated.isoformat(), pair=pair, archive=label)
        note = data["notebookChecks"][gid]
        check(note["overdue"] is late)
        check(note == dict(evidence, overdue=late, reason=mapping or reason))
        if not (final or late):
            continue

        gap = gaps.pop(gid, None)
        check(gap is not None and gap["final"] is final and type(gap["week"]) is int)
        expected = dict(evidence, id=gid, week=event["week"], away=codes[0], home=codes[1],
                        final=final, reason=reason)
        if "missing_key_side" in event:
            expected["missingKeySide"] = event["missing_key_side"]
        if label == "No entry" and archive_weeks is not None:
            expected["archiveWeek"] = archive_weeks.status(event["week"])
        if label == "Different kickoff or teams":
            entry = archive[gid]
            expected["archiveMatchup"] = schedule_keys(entry.kickoff, entry.away, entry.home)
            if _elapsed_archive_score(entry, now):
                check(gap.get("archiveMatchupScored") is True)
                expected["archiveMatchupScored"] = True
                if entry.freeze_timing is not None:
                    check(codes == [entry.away, entry.home] and start != entry.kickoff)
                    expected["archiveFreezeTiming"] = entry.freeze_timing
        # Exact fields keep unconfirmed score values out of both views.
        check(gap == expected)
    check(not gaps)


def check_team_results(data, events, names, verified, checks, archive, now, *, archive_weeks=None):
    """Reconcile verified logs, missing results and notebook evidence before rendering."""
    outcomes, pending = data["outcomes"], data["notebookChecks"]
    check(outcomes.keys() <= verified <= events.keys())
    check(pending.keys() == events.keys() - outcomes.keys())
    check(verified == {gid for gid, entry in archive.items() if entry.confirmed is not None})
    check(verified == {gid for gid, reason in checks.items() if reason == "Scores agree"})
    weekly = {row[0]: row for row in data["weeklyV1"]}
    check(len(weekly) == len(data["weeklyV1"]) and weekly.keys() == events.keys())
    _check_unverified_results(
        data, weekly, events, names, verified, checks, archive, archive_weeks, now
    )
    expected = Counter()
    for gid in verified:
        event = events[gid]
        score, start, codes = event["score"], event["time"], event["codes"]
        validate_weekly_final(score, start, event["generated"], now)
        check(archive_status(archive, gid, start, codes) == "Score recorded")
        confirmed = archive[gid].confirmed
        check(valid_weekly_pair(confirmed) and confirmed == tuple(score))
        row = weekly[gid]
        kickoff = start.isoformat()
        check(type(row[1]) is int and valid_weekly_pair(row[-1]))
        check(row == [gid, event["week"], *codes, kickoff, score])

        pair, reason = resolve_pair(codes, names, data["teams"])
        if not event["resolved"] or reason:
            check(gid in pending)
            evidence = pending[gid]
            check(evidence["pair"] is None and evidence["overdue"] is False)
            check(evidence["time"] == kickoff and evidence["updated"] == event["generated"].isoformat())
            check(evidence["archive"] == "Score recorded")
            check(evidence["reason"] == (reason if event["resolved"] else unresolved_reason(event)))
            continue
        check(gid in outcomes and valid_weekly_pair(outcomes[gid][3:]))
        check(outcomes[gid] == [kickoff, *pair, *score])
        away, home = pair
        expected[away, kickoff, home, *score] += 1
        expected[home, kickoff, away, score[1], score[0]] += 1

    # Identical kickoffs and even identical rows must retain their multiplicity.
    actual = Counter()
    check(data["history"].keys() == set(data["teams"]))
    for team, rows in data["history"].items():
        for row in rows:
            check(valid_weekly_pair(row[2:]))
            actual[team, *row] += 1
    check(actual == expected)


def notebook_checks(events, names, teams, outcomes, verified, checks, archive, now):
    """Explain missing notebook outcomes without making scores available."""
    rows = {}
    for gid, event in events.items():
        if gid in outcomes:
            continue
        start = event["time"]
        pair, reason = resolve_pair(event["codes"], names, teams)
        if not event["resolved"]:
            pair, reason = None, unresolved_reason(event)
        if not reason:
            if not start:
                reason = "Kickoff unknown"
            elif start >= now:
                reason = "Awaiting kickoff"
            elif event["score"] is None:
                reason = missing_score_reason(event)
            elif gid in verified:
                reason = "Team mapping unavailable"
            else:
                reason = checks.get(gid, "Archive entry missing")
        rows[gid] = dict(
            time=start.isoformat() if start else None,
            pair=pair,
            updated=event["generated"].isoformat(),
            reason=reason,
            overdue=overdue(event, now),
            archive=archive_status(archive, gid, start, event["codes"]),
        )
    return rows


def weekly_listings(events, board_ids, names, teams, now):
    """Keep reasons for every missing weekly listing that fails validation."""
    rows, blocked = [], {}
    for gid, event in events.items():
        if gid in board_ids or not in_window(event, now):
            continue
        if not event["resolved"]:
            blocked[gid] = unresolved_reason(event)
            continue
        pair, reason = resolve_pair(event["codes"], names, teams)
        if reason:
            blocked[gid] = reason
            continue
        rows.append(
            dict(
                id=gid,
                time=event["time"].isoformat(),
                weeklyAt=event["generated"].isoformat(),
                away=pair[0],
                home=pair[1],
                codes=event["codes"],
                scheduleOnly=True,
            )
        )
    return sorted(rows, key=lambda row: utc(row["time"])), blocked


def _id_overlaps(games, weekly):
    """Flag coincident listings without equating event IDs or pairing results."""
    board = defaultdict(list)
    for game in games:
        if not game["matched"] and resolved_codes(*game["codes"]):
            board[utc(game["time"]), *game["codes"]].append(game["id"])
    if not board:
        return []
    candidates = defaultdict(list)
    for gid, kickoff, away, home in weekly:
        if kickoff is None or not resolved_codes(away, home):
            continue
        key = kickoff, away, home
        if key in board:
            candidates[key].append(gid)
    return [
        dict(time=start.isoformat(), away=away, home=home,
             board=sorted(board[start, away, home]), weekly=sorted(ids))
        for (start, away, home), ids in sorted(candidates.items())
    ]


def schedule_audit(events, games, board_ids, now, blocked):
    """Count seven days of coverage and flag ID overlaps across the full slate."""
    end = now + SCHEDULE_WINDOW
    visible = {g["id"] for g in games}
    starts = []
    for gid, event in events.items():
        kickoff = event["time"]
        if not in_window(event, now):
            continue
        if gid in visible:
            status = "Shown"
            reason = "Teams and kickoff agree"
        elif gid in board_ids:
            status = "Withheld"
            reason = blocked[gid]
        else:
            status = "Absent"
            reason = blocked.get(gid, "Schedule only")
        starts.append(
            dict(
                id=gid,
                time=kickoff.isoformat(),
                away=event["codes"][0],
                home=event["codes"][1],
                weeklyAt=event["generated"].isoformat(),
                status=status,
                reason=reason,
                hidden=gid in blocked,
            )
        )
    for game in games:
        if not game["matched"] and now < utc(game["time"]) <= end:
            starts.append(
                dict(
                    id=game["id"],
                    codes=game.get("codes", []),
                    time=game["time"],
                    away=game["away"],
                    home=game["home"],
                    weeklyAt=None,
                    status="Board only",
                    reason="No weekly listing",
                    hidden=False,
                )
            )
    counts = Counter(row["status"] for row in starts)
    pending = [e["time"] for e in events.values() if overdue(e, now)]
    audit = dict(
        end=end.isoformat(),
        starts=sorted(starts, key=lambda row: utc(row["time"])),
        hidden=sum(r["hidden"] for r in starts),
        expected=len(starts) - counts["Board only"],
        matched=counts["Shown"],
        absent=counts["Absent"],
        withheld=counts["Withheld"],
        onlyBoard=counts["Board only"],
        undated=sum(e["time"] is None for e in events.values()),
        overdue=len(pending),
        oldestPending=min(pending).isoformat() if pending else None,
    )
    overlaps = _id_overlaps(games, (
        (gid, event["time"], *event["codes"]) for gid, event in events.items()
    ))
    if overlaps:
        audit["idOverlaps"] = overlaps
    return audit


def board_event_id(league, game):
    """Validate supplied IDs before matching or blocking a weekly listing."""
    key = game.get("game_id" if league == "cfb" else "id")
    if key is None:
        return None
    if league == "cfb":
        if valid_college_id(key):
            return str(key)
    elif isinstance(key, str) and re.fullmatch(r"[A-Z0-9_]{1,40}", key):
        return key
    raise SourceFormatError("Invalid board event ID")


def matchups(league, board, events, names, teams, now):
    games = []
    ids = set()
    recent = defaultdict(set)
    cutoff = now - timedelta(days=1)
    blocked = {}
    board_differences = {}
    excluded = []
    undated = 0
    known_names = set(teams).union(*names.values())
    for g in board["slate"]["games"]:
        # Even an untimed or elapsed board row may signal a schedule conflict.
        gid = board_event_id(league, g)
        ko = utc(g["kickoff"]) if g.get("kickoff") is not None else None
        if ko is None:
            undated += 1
            if gid is not None and gid not in ids:
                # A known elapsed kickoff is stronger evidence than a missing time.
                blocked.setdefault(gid, "Board kickoff missing")
            continue
        if ko <= now:
            if gid is not None and gid not in ids:
                blocked[gid] = "Board kickoff already passed"
                if ko > cutoff and (gid not in events or events[gid]["time"] is None):
                    recent[gid].add(ko)
            continue
        if gid is None:
            raise SourceFormatError("Invalid board event ID")
        check(gid not in ids)
        ids.add(gid)
        codes = [g[s] for s in SIDES]
        event = events.get(gid)
        # A timed upcoming row takes precedence over an old or undated copy.
        blocked.pop(gid, None)
        if not event and league == "nfl":
            reason = "No weekly NFL listing"
        elif event and not event["resolved"]:
            reason = unresolved_reason(event)
        elif event and (event["time"] != ko or event["codes"] != codes):
            reason = "Kickoffs differ" if event["time"] != ko else "Teams or order differ"
            if in_window(event, now):
                board_differences[gid] = schedule_keys(ko, *codes)
        elif event and event["score"] is not None:
            reason = "Weekly score already present"
        else:
            pair, reason = resolve_pair(codes, names, teams, g, known_names=known_names)
        if reason:
            blocked[gid] = reason
            excluded.append(dict(id=gid, reason=reason, **schedule_keys(ko, *codes)))
            continue
        wind = g.get("wind") or {}
        mph = wind.get("mph")
        if wind.get("source") != "forecast" or not finite(mph) or not 0 <= mph <= 200:
            mph = None
        games.append(
            dict(
                wind=mph,
                codes=codes,
                id=gid,
                time=ko.isoformat(),
                away=pair[0],
                home=pair[1],
                neutral=bool(g.get("neutral")),
                matched=bool(event),
                weeklyAt=event["generated"].isoformat() if event else None,
            )
        )
    # Every timed future board ID must survive in one of the two lists.
    check(len(games) + len(excluded) == len(ids))
    check({row["id"] for row in games + excluded} == ids)
    listings, unresolved = weekly_listings(
        events, ids | blocked.keys(), names, teams, now
    )
    audit = schedule_audit(events, games, ids, now, blocked | unresolved)
    for row in audit["starts"]:
        if row["id"] in board_differences:
            row["boardMatchup"] = board_differences[row["id"]]
    check(audit["matched"] + len(listings) + audit["hidden"] == audit["expected"])
    # A conflicting board time can fall on either side of the weekly window.
    # Retain its own schedule without changing the weekly denominator.
    audit["excludedBoard"] = sorted(excluded, key=lambda r: (utc(r["time"]), r["id"]))
    # Keep elapsed IDs out of weekly result counts. Even a rejected future
    # board copy supersedes the older time, regardless of input order.
    for gid in sorted(recent.keys() - ids, key=lambda k: (max(recent[k]), k)):
        row = dict(id=gid, times=[t.isoformat() for t in sorted(recent[gid])])
        if gid in events:
            row["week"] = events[gid]["week"]
            audit.setdefault("recentBoardUntimed", []).append(row)
        else:
            audit.setdefault("recentBoardOnly", []).append(row)
    return games, listings, audit, len(excluded), undated


def same_minute_changes(league, previous, board):
    """Show only unmatched schedule rows. A changed ID is never a scoring join."""
    if stamp(previous["meta"]["generated"]) != stamp(board["meta"]["generated"]):
        return None

    def rows(snapshot):
        counts = Counter()
        for game in snapshot["slate"]["games"]:
            gid = board_event_id(league, game)
            start = utc(game["kickoff"]).isoformat() if game.get("kickoff") is not None else None
            counts[gid, start, archive_code(game.get("away")), archive_code(game.get("home"))] += 1
        return counts

    def unmatched(counts):
        # Retain duplicate occurrences without depending on either file's order.
        ordered = sorted(counts.elements(), key=lambda row: tuple(value or "" for value in row))
        return [dict(id=gid, time=start, away=away, home=home) for gid, start, away, home in ordered]

    old, new = rows(previous), rows(board)
    if old == new:
        return None
    return dict(previous=unmatched(old - new), current=unmatched(new - old))


def previous_start_gaps(league, previous, board, events, now, season):
    """Distinguish vanished IDs from retained IDs that lost all kickoff times."""
    meta = previous["meta"]
    check(type(meta["season"]) is int and meta["season"] == season)
    generated = stamp(meta["generated"])
    check(generated <= now)
    timed = {gid for gid, event in events.items() if event["time"] is not None}
    untimed_board = set()
    for game in board["slate"]["games"]:
        gid = board_event_id(league, game)
        if game.get("kickoff") is None:
            untimed_board.add(gid)
        else:
            # A timed copy anywhere on the current board takes precedence.
            timed.add(gid)
    starts = defaultdict(set)
    cutoff = now - timedelta(days=1)
    for game in previous["slate"]["games"]:
        gid = board_event_id(league, game)
        if game.get("kickoff") is None:
            continue
        start = utc(game["kickoff"])
        if gid is None:
            check(start <= now)
            continue
        if gid not in timed and start > cutoff:
            starts[gid].add(start)
    gaps = defaultdict(list)
    for gid, times in sorted(starts.items(), key=lambda item: (max(item[1]), item[0])):
        # A later listing outside the window supersedes an elapsed copy.
        if max(times) > now + SCHEDULE_WINDOW:
            continue
        row = dict(id=gid, times=[t.isoformat() for t in sorted(times)])
        if gid in events or gid in untimed_board:
            row.update(board=gid in untimed_board, week=events[gid]["week"] if gid in events else None)
            gaps["untimedPreviousStarts"].append(row)
        else:
            gaps["missingPreviousStarts"].append(row)
    return dict(gaps)


ARCHIVE_ARRIVAL_FIELDS = ("verified", "conflict", "waiting", "overdue", "missing", "different", "ambiguous")


def archive_arrival_counts(additions, events, archive, verified, checks, now, *, gap_weeks=None, waiting_weeks=None):
    """Describe current evidence after evaluation. Never match an ambiguous archive ID."""
    rows = []
    seen = set()
    for week, matchups in sorted(additions.items()):
        counts = Counter()
        for gid, kickoff, away, home in matchups:
            entry = archive[gid]
            if entry.label == "Ambiguous event identity":
                counts["ambiguous"] += 1
                continue
            check(kickoff < now and gid not in seen and archive_status(archive, gid, kickoff, [away, home]) == "Score recorded")
            seen.add(gid)
            event = events.get(gid)
            if event is None:
                counts["missing"] += 1
            elif event["time"] != kickoff or event["codes"] != [away, home]:
                counts["different"] += 1
            elif gid in verified:
                counts["verified"] += 1
            elif event["score"] is None and not overdue(event, now):
                counts["waiting"] += 1
                if waiting_weeks is not None:
                    waiting_weeks[gid] = week
            else:
                if event["score"] is None:
                    counts["overdue"] += 1
                else:
                    check(checks[gid] == "Score conflict")
                    counts["conflict"] += 1
                if gap_weeks is not None:
                    gap_weeks[gid] = week
        rows.append(dict(week=week, **{key: counts[key] for key in ARCHIVE_ARRIVAL_FIELDS}))
    return rows


def elapsed_archive_scores(archive, archive_weeks, now):
    """Yield only unique original scores with usable matchup keys."""
    for gid, entry in archive.items():
        if _elapsed_archive_score(entry, now):
            yield gid, entry, None if archive_weeks.invalid else archive_weeks.original_files[gid]


def archive_schedule_gaps(archive, archive_weeks, events, now):
    """Find original scores outside the timed weekly index, even without a checkpoint."""
    rows = []
    for gid, entry, number in elapsed_archive_scores(archive, archive_weeks, now):
        event = events.get(gid)
        if event is not None and event["time"] is not None:
            continue
        rows.append(dict(id=gid, time=entry.kickoff.isoformat(),
                         week=event["week"] if event is not None else None, archiveWeek=number))
    return sorted(rows, key=lambda row: (utc(row["time"]), row["id"]))


def archive_start_conflicts(archive, archive_weeks, events, now):
    """Cover timed listings until a weekly final or six-hour gap takes over."""
    rows = []
    for gid, entry, number in elapsed_archive_scores(archive, archive_weeks, now):
        event = events.get(gid)
        if (not event or event["time"] is None or event["score"] is not None or overdue(event, now)):
            continue
        if archive_status(archive, gid, event["time"], event["codes"]) == "Different kickoff or teams":
            rows.append(dict(id=gid, week=event["week"], time=event["time"].isoformat(),
                             archiveWeek=number, archiveTime=entry.kickoff.isoformat(),
                             codesDiffer=[entry.away, entry.home] != event["codes"]))
    return sorted(rows, key=lambda row: (utc(row["time"]), row["id"]))


def _same_score_files(audit, archive_weeks, comparison):
    """Link only exact original records in files identical at both endpoints."""
    if not comparison or archive_weeks.invalid or "boardCommittedAt" not in audit:
        return
    previous = utc(comparison["previous"])
    current = utc(audit["boardCommittedAt"])
    weeks = comparison["weeks"]
    check(previous < current and isinstance(weeks, list))
    check(all(type(w) is int and w in archive_weeks.files for w in weeks))
    files = {}
    for gap in audit["gaps"]:
        if gap["final"] or gap["archive"] != "No score":
            continue
        gid = gap["id"]
        week = archive_weeks.original_files.get(gid)
        if week in weeks and previous < utc(gap["time"]) + SCORE_DELAY <= current:
            files[gid] = week
    if files:
        audit["sameScoreFiles"] = dict(previous=previous.isoformat(), files=files)


def _changed_archive_gaps(audit, archive_weeks, pending):
    """Use current result gaps only after evaluating archive identity across weeks."""
    if not pending or archive_weeks.invalid:
        return
    previous, current, matches = pending
    if "boardCommittedAt" not in audit:
        return
    check(previous < current == utc(audit["boardCommittedAt"]))
    files = {}
    for gap in audit["gaps"]:
        gid = gap["id"]
        if gid not in matches or gap["archive"] != "No score":
            continue
        week, start, away, home = matches[gid]
        if archive_weeks.original_files.get(gid) != week:
            continue
        check((start, away, home) == (utc(gap["time"]), gap["away"], gap["home"]))
        check(current - start >= SCORE_DELAY)
        files[gid] = week
    if files:
        audit["changedArchiveGaps"] = dict(previous=previous.isoformat(), files=files)


def _football_files(base, league, refs):
    """Older local reviews predate file checks. Never open a path supplied by metadata."""
    if "footballFiles" not in refs:
        return None
    files = refs["footballFiles"]
    if not isinstance(files, dict) or not files:
        raise SourceFormatError(CHANGED_INPUT)
    hashes = {}
    for name, digest in files.items():
        path = Path(name)
        if (path.anchor or ".." in path.parts or path.as_posix() != name
                or not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest)):
            raise SourceFormatError(CHANGED_INPUT)
        hashes[base / path] = digest
    # Removing optional files must not silently remove evidence. Forward
    # snapshots also have their own independent, fixed cohort digests.
    optional = [base / folder / (league + ".json") for folder in ("previous-board", "forward")]
    if league == "nfl":
        optional.append(base / league / "data/injuries.json")
    for path in optional:
        if path.is_file() != (path in hashes):
            raise SourceFormatError(CHANGED_INPUT)
    return hashes


def integrate(base, league, now, *, archive_additions=None, score_revisions=None, archive_pending=None):
    folder = base / league / "data"
    root = base / "fb-value-board"
    docs = root / "docs"
    if league == "cfb":
        docs = docs / "cfb"
    revisions = base / "revisions.json"
    refs = read(revisions) if revisions.exists() else {}
    file_hashes = _football_files(base, league, refs)
    manifest = read(folder / "season.json", file_hashes)
    season = manifest["season"]
    check(type(season) is int)
    pending_updates = {}
    events, names, unresolved = schedules(
        folder, league, manifest, now, pending_updates=pending_updates, file_hashes=file_hashes
    )
    epa = read(folder / "epa.json", file_hashes)
    teams = ratings(epa, season, now)
    board = read(docs / "data.json", file_hashes)
    generated = stamp(board["meta"]["generated"])
    check(board["meta"]["season"] == season and generated <= now)
    verified = set()
    checks = {}
    archive = {}
    archive_weeks = ArchiveWeeks()
    archive_commit = utc(refs["boardCommittedAt"]) if "boardCommittedAt" in refs else None
    # A replay may have no result gaps and never render board timing details.
    if archive_commit is not None and generated > archive_commit:
        raise SourceFormatError(f"{league.upper()} current board generated after commit")
    evaluation = evaluate(
        league, root, docs, season, events, now, verified, checks, archive,
        archive_weeks=archive_weeks, archive_commit=archive_commit, file_hashes=file_hashes,
    )
    history, pairs = football_history(events, names, teams, verified)
    outcomes = notebook_outcomes(events, names, teams, verified)
    statuses = {}
    report_time = None
    injury_file = folder / "injuries.json"
    if league == "nfl" and injury_file.exists():
        injuries = read(injury_file, file_hashes)
        report_time = utc(injuries["generatedAt"])
        check(report_time <= now)
        for t in injuries["injuries"]:
            statuses[t["displayName"]] = [
                sum(
                    1
                    for r in t["injuries"]
                    if r["status"] == status
                    and report_time - timedelta(days=7) <= utc(r["date"]) <= report_time
                )
                for status in ("Out", "Doubtful", "Questionable")
            ]
    games, listings, audit, conflicts, undated = matchups(
        league, board, events, names, teams, now
    )
    comparisons = refs.get("scheduleComparisons", {})
    if league in comparisons:
        # Score outcomes must be derived from this review, never supplied.
        derived = {"scoreArrivals", "scoreArrivalTiming", "scoreRevisions", "verifiedArrivals"}
        check(derived.isdisjoint(comparisons[league]))
        audit["scheduleComparison"] = comparisons[league]
    earlier = base / "previous-board"
    if earlier.exists():
        flags = refs.get("newExclusions", {})
        check(isinstance(flags, dict) and flags.keys() <= {"nfl", "cfb"})
        if league in flags:
            audit["newExclusions"] = flags[league]
        for name in (*ARCHIVE_COMPARISONS, "archiveOriginChanges", "archiveKickoffs"):
            changes_by_week = refs.get(name, {}).get(league, [])
            if changes_by_week:
                audit[name] = changes_by_week
        previous = read(earlier / (league + ".json"), file_hashes)
        audit.update(previous_start_gaps(league, previous, board, events, now, season))
        changes = same_minute_changes(league, previous, board)
        if changes:
            audit["sameMinuteChanges"] = changes
    audit["inventory"] = week_inventory(folder, manifest, events, verified, now)
    # Keep the board snapshot clock separate from the Git commit clock. A later
    # commit may update market lines or availability without changing forecasts.
    audit["boardDataGeneratedAt"] = generated.isoformat()
    if pending_updates:
        audit["inventory"]["pendingUpdates"] = pending_updates
    audit["archiveWeekDifferences"] = archive_weeks.differences()
    audit["archiveDuplicates"] = duplicate_schedules(archive_weeks, events)
    audit["weeklyCount"] = len(events)
    audit["verified"] = len(verified)
    if league == "cfb":
        audit["weeklyKeysV1"] = weekly_key_index(events)
    audit["gaps"] = result_gaps(
        events, verified, checks, now, archive, pairs=pairs, archive_weeks=archive_weeks
    )
    for gid, entry in archive.items():
        if entry.pending_forecast is not None:
            field = "pendingForecasts" if events[gid]["score"] is None else "unverifiedForecasts"
            audit.setdefault(field, {})[gid] = entry.pending_forecast
    rated_at = utc(epa["generatedAt"])
    if "scheduleCommittedAt" in refs:
        clocks = refs["scheduleCommittedAt"]
        check(isinstance(clocks, dict) and league in clocks)
        audit["scheduleCommittedAt"] = utc(clocks[league]).isoformat()
        committed = _schedule_commit(audit, _coverage_weeks(audit), now)
        if rated_at.replace(microsecond=0) > committed:
            raise SourceFormatError(f"{league.upper()} ratings generated after commit")
        if report_time and report_time.replace(microsecond=0) > committed:
            raise SourceFormatError("NFL injury report generated after commit")
    if archive_commit is not None and (audit["overdue"] or "scheduleCommittedAt" in audit or archive_pending):
        audit["boardCommittedAt"] = archive_commit.isoformat()
    check(len(audit["gaps"]) + len(verified) == evaluation["finals"] + audit["overdue"])
    data = dict(
        history=history,
        injuries=statuses,
        reportTime=report_time.isoformat() if report_time else None,
        season=season,
        games=sorted(games, key=lambda g: g["time"]),
        teams=teams,
        generated=generated.isoformat(),
        week=int(epa["throughWeek"]),
        plays=int(epa["playsUsed"]),
        ratedAt=rated_at.isoformat(),
        conflicts=conflicts,
        unresolved=unresolved,
        undatedBoard=undated,
        audit=audit,
        weeklyV1=weekly_index(events, verified),
        adjacent=adjacent_starts(events, names, teams, now),
        weeklyListings=listings,
        evaluation=evaluation,
        outcomes=outcomes,
        notebookChecks=notebook_checks(
            events, names, teams, outcomes, verified, checks, archive, now
        ),
        forward=load_review(
            base / "forward" / (league + ".json"),
            league,
            events,
            verified,
            now,
            season,
            checks,
            archive,
        ),
    )
    try:
        check_team_results(
            data, events, names, verified, checks, archive, now, archive_weeks=archive_weeks
        )
        if "missingListings" in audit.get("scheduleComparison", {}):
            _missing_listings(league, season, audit["scheduleComparison"], events, board, now)
        if score_revisions is not None:
            _reconcile_score_revisions(audit, score_revisions, events, verified)
        if earlier.exists():
            _same_score_files(audit, archive_weeks, refs.get("sameArchiveFiles", {}).get(league))
            _changed_archive_gaps(audit, archive_weeks, archive_pending)
        missing_starts = archive_schedule_gaps(archive, archive_weeks, events, now)
        if missing_starts:
            audit["archiveScheduleGaps"] = missing_starts
        start_conflicts = archive_start_conflicts(archive, archive_weeks, events, now)
        if start_conflicts:
            audit["archiveStartConflicts"] = start_conflicts
        if archive_additions is not None:
            expected = {r["week"]: r["added"] for r in audit.get("archiveScoreChanges", []) if r["added"]}
            check({w: len(rows) for w, rows in archive_additions.items()} == expected)
            if expected:
                gap_weeks, waiting_weeks = {}, {}
                audit["archiveArrivals"] = archive_arrival_counts(
                    archive_additions, events, archive, verified, checks, now,
                    gap_weeks=gap_weeks, waiting_weeks=waiting_weeks,
                )
                for field, links in (("archiveArrivalGaps", gap_weeks), ("archiveWaiting", waiting_weeks)):
                    if links and not archive_weeks.invalid:
                        check(all(archive_weeks.original_files[gid] == w for gid, w in links.items()))
                        audit[field] = links
    except (KeyError, TypeError, ValueError, IndexError, OverflowError):
        raise SourceFormatError("Inconsistent football review") from None
    return data


def _final_gap_label(row):
    """Summarize only known evidence categories. Do not echo source text."""
    label = row["archive"]
    if label == "No entry":
        week = row.get("archiveWeek", "uncertain")
        if week == "uncertain":
            return "Missing entry, week mapping uncertain"
        check(week in ("absent", "present", "reconstructed"))
        return f"Missing entry, week file {week}"
    if label in ("Results unavailable", "No score", "Incomplete score"):
        return "Missing or incomplete archive score"
    if label == "Score recorded":
        check(row["reason"] == "Score conflict")
        return "Score conflict"
    check(label in (
        "Invalid score", "Ambiguous event identity", "Reconstructed archive",
        "Different kickoff or teams", "Unresolved team codes",
    ))
    return label


def _coverage_weeks(audit):
    """Use the same file clock for upcoming starts and missing results."""
    rows = audit.get("inventory", {}).get("weeks", [])
    weeks = {}
    for row in rows:
        week = row["week"]
        check(type(week) is int and 0 <= week <= 99 and week not in weeks)
        weeks[week] = dict(row, updated=utc(row["updated"]))
    return weeks


def _schedule_commit(audit, weeks, now):
    """Validate the revision clock without substituting it for a file timestamp."""
    if "scheduleCommittedAt" not in audit:
        return None
    committed = utc(audit["scheduleCommittedAt"])
    check(committed <= now and committed.microsecond == 0)
    times = [file["updated"] for file in weeks.values()]
    times.extend(utc(t) for t in audit["inventory"].get("pendingUpdates", {}).values())
    # Git stores whole seconds. Keep fractional file times for all deadlines.
    check(all(t <= now and t.replace(microsecond=0) <= committed for t in times))
    return committed


def check_week_inventory(league, data, now):
    """Recount the private game index before showing file totals or date ranges."""
    audit = data["audit"]
    inventory = audit["inventory"]
    check(isinstance(inventory["weeks"], list))
    weeks = _coverage_weeks(audit)
    if "pendingRounds" in inventory or "pendingUpdates" in inventory:
        rounds, updates = inventory.get("pendingRounds"), inventory.get("pendingUpdates")
        check(league == "nfl" and isinstance(rounds, list) and rounds and rounds == sorted(set(rounds)))
        check(all(type(w) is int and w in NFL_PLAYOFF_WEEKS and w not in weeks for w in rounds))
        check(isinstance(updates, dict) and updates.keys() == set(rounds))
        check(all(type(w) is int and utc(clock) <= now for w, clock in updates.items()))

    indexed = set(weeks).union(inventory.get("pendingRounds", []))
    check(indexed)
    names, gaps = inventory["unlisted"], inventory["gaps"]
    check(isinstance(names, list) and isinstance(gaps, list))
    check(all(type(n) is int for n in gaps))
    files = {str(n) for n in indexed}.union(names)
    check((names, gaps) == week_file_coverage(indexed, files))
    check(all(file["updated"] <= now for file in weeks.values()))
    counts = defaultdict(Counter)
    starts = defaultdict(list)
    pending = []
    listings = {}
    for gid, week, _, _, kickoff, score in data["weeklyV1"]:
        check(gid not in listings)
        listings[gid] = (week, kickoff)
        check(type(week) is int and week in weeks)
        updated = weeks[week]["updated"]
        row = counts[week]
        row["games"] += 1
        start = utc(kickoff) if kickoff is not None else None
        if start is None:
            check(score is None)
            row["undated"] += 1
        else:
            starts[week].append(start)
        if score is None:
            row["missing"] += 1
            if start is not None and now - start >= SCORE_DELAY:
                row["overdue"] += 1
                pending.append(start)
        elif score == "unverified":
            check(start < updated)
            row["unverified"] += 1
        else:
            validate_weekly_final(score, start, updated, now)
            row["verified"] += 1

    def check_time(value, expected):
        check(value is None if expected is None else utc(value) == expected)

    def check_count(record, key, expected):
        check(type(record[key]) is int and record[key] == expected)

    comparison = audit.get("scheduleComparison", {})
    for row in comparison.get("missingListings", []):
        check(row["id"] not in listings)
        if row["hadScore"]:
            week = row["week"]
            updated = (weeks[week]["updated"] if week in weeks
                       else utc(inventory["pendingUpdates"][week]))
            check(utc(row["time"]) < updated)
    for key in ("lostKickoffs", "shiftedKickoffs"):
        for change in comparison.get(key, []):
            check(isinstance(change, dict) and isinstance(change.get("id"), str))
            check(listings.get(change["id"]) == (change.get("week"), change.get("current_start")))

    check(counts.keys() == weeks.keys())
    totals = Counter()
    for week, file in weeks.items():
        for key in ("games", "verified", "unverified", "missing", "overdue", "undated"):
            check_count(file, key, counts[week][key])
        check_time(file["lastStart"], max(starts[week], default=None))
        totals.update(counts[week])

    times = [t for group in starts.values() for t in group]
    check_time(inventory["nextStart"], min((t for t in times if t > now), default=None))
    check_time(inventory["lastStart"], max(times, default=None))
    check_time(audit["oldestPending"], min(pending, default=None))
    check_count(audit, "weeklyCount", totals["games"])
    for key in ("verified", "overdue", "undated"):
        check_count(audit, key, totals[key])
    check_count(data["evaluation"], "finals", totals["verified"] + totals["unverified"])
    return indexed


def _weekly_follow_up(waiting, now, inventory):
    """Group missing finals by urgency, weekly file timing and source needed."""
    phases = defaultdict(Counter)
    groups = defaultdict(Counter)
    labels = {
        "before_kickoff": "before kickoff",
        "at_kickoff": "at kickoff",
        "first_six_hours": "during first six hours",
        "six_hours_or_later": "6+ hours after kickoff",
    }
    oldest = None
    first = Counter()
    day_old = 0
    # First occurrence orders groups by oldest kickoff, then week number.
    for start, week, updated, is_late, recorded in sorted(waiting):
        check(week in inventory and updated == inventory[week]["updated"] <= now)
        phase = "overdue" if is_late else "under 6 hours"
        phases[week][phase] += 1
        timing = labels[score_file_timing(start, updated)]
        if not is_late and updated > start:
            timing = "after kickoff"
        source = "weekly" if recorded else "both"
        groups[week, phase, timing][source] += 1
        if is_late:
            if oldest is None:
                oldest = start
            if start == oldest:
                first[source] += 1
            # Include the exact boundary omitted by recent_result_lines.
            if now - start >= timedelta(days=1):
                day_old += 1
    lines = [
        f'    Week {week} | {phase} | file {timing} | '
        f'need weekly only {counts["weekly"]}, both sources {counts["both"]}'
        for (week, phase, timing), counts in groups.items()
    ]
    limits = sorted((inventory[w]["updated"] + FILE_LIMIT, w) for w in phases)
    for limit, week in limits:
        counts = phases[week]
        check(counts["overdue"] == inventory[week]["overdue"])
        timing = "stale since" if limit < now else "24-hour limit"
        lines.append(
            f'  Result freshness | Week {week} | {timing} {limit.isoformat()} | '
            f'{counts["overdue"]} overdue, {counts["under 6 hours"]} under 6 hours'
        )
    if oldest is not None:
        lines.append(
            f"  Oldest overdue kickoff | {oldest.isoformat()} | "
            f'need weekly only {first["weekly"]}, both sources {first["both"]}'
        )
        lines.append(f"  Overdue games 24h+ since kickoff | {day_old} across all weeks")
    return lines


def _unverified_snapshot_lines(gaps, committed):
    """Compare snapshot clocks without inferring an archive edit or a final."""
    groups = {
        "at or before kickoff": Counter(),
        "after kickoff, before weekly update": Counter(),
        "at or after weekly update": Counter(),
    }
    for row in gaps:
        if not row["final"]:
            continue
        conflict = row["archive"] == "Score recorded"
        if committed <= utc(row["time"]):
            # A matching recorded score requires a post-kickoff commit.
            check(not conflict)
            label = "at or before kickoff"
        elif committed < utc(row["updated"]):
            label = "after kickoff, before weekly update"
        else:
            label = "at or after weekly update"
        groups[label]["conflict" if conflict else "archive"] += 1
    for label, counts in groups.items():
        if counts:
            yield (f"    Unverified final timing | board commit {committed.isoformat()} | {label} | "
                   f'need archive {counts["archive"]}, scores disagree {counts["conflict"]}')


def _overdue_snapshot_lines(waiting, committed):
    """Compare snapshot times with each due time, independently of score availability."""
    labels = {
        (True, True): "both",
        (True, False): "weekly file only",
        (False, True): "board commit only",
        (False, False): "neither",
    }
    groups = defaultdict(Counter)
    latest = {}
    for start, week, updated, is_late, recorded in sorted(waiting):
        if not is_late:
            continue
        due = start + SCORE_DELAY
        key = week, labels[updated >= due, committed >= due]
        groups[key]["weekly" if recorded else "both"] += 1
        latest[key] = due, updated
    if groups:
        yield f"  Overdue scores | board commit {committed.isoformat()} | archive files may be older"
    for (week, label), counts in groups.items():
        due, updated = latest[week, label]
        yield (f"    Overdue snapshot timing | Week {week} | at or past 6h · {label} | "
               f'need weekly only {counts["weekly"]}, both sources {counts["both"]} | '
               f"latest check {due.isoformat()} | weekly file {updated.isoformat()}")


def _identical_weekly_files(audit, inventory):
    """Return the earlier commit for populated weeks with identical bytes."""
    summary = audit.get("scheduleComparison", {})
    if "identicalFiles" not in summary:
        return {}
    proof = summary["identicalFiles"]
    check(isinstance(proof, dict) and set(proof) == {"previous", "weeks"})
    weeks = proof["weeks"]
    check(isinstance(weeks, list) and weeks and all(type(w) is int and w in inventory for w in weeks))
    check(weeks == sorted(set(weeks)) and not set(weeks).intersection(summary["conflicts"]))
    check(len(weeks) + len(summary["conflicts"]) <= summary["same"])
    previous = utc(proof["previous"])
    check("scheduleCommittedAt" in audit and previous.microsecond == 0 and previous < utc(audit["scheduleCommittedAt"]))
    check(all(inventory[w]["updated"].replace(microsecond=0) <= previous for w in weeks))
    return dict.fromkeys(weeks, previous)


def _schedule_lag_lines(waiting, schedule, identical):
    behind = defaultdict(Counter)
    unchanged = defaultdict(Counter)
    for start, week, updated, is_late, recorded in waiting:
        due = start + SCORE_DELAY
        if not is_late or updated >= due or due > schedule:
            continue
        needed = "weekly" if recorded else "both"
        behind[week, updated][needed] += 1
        if week in identical:
            phase = "already due" if due <= identical[week] else "newly due"
            unchanged[week, phase][needed] += 1
    for (week, updated), counts in sorted(behind.items()):
        yield (f"    Schedule commit reached 6h, weekly file did not | Week {week} | "
               f'need weekly only {counts["weekly"]}, both sources {counts["both"]} | '
               f"commit {schedule.isoformat()} | weekly file {updated.isoformat()}")
    for (week, phase), counts in sorted(unchanged.items()):
        yield (f"    Identical weekly file | Week {week} | {phase} | "
               f'need weekly only {counts["weekly"]}, both sources {counts["both"]} | '
               f"earlier commit {identical[week].isoformat()}")


def _same_score_file_lines(audit):
    comparison = audit["sameScoreFiles"]
    check(isinstance(comparison, dict) and set(comparison) == {"previous", "files"})
    previous, current = utc(comparison["previous"]), utc(audit["boardCommittedAt"])
    files = comparison["files"]
    check(isinstance(files, dict) and files)
    counts = Counter()
    for row in audit["gaps"]:
        if row["id"] not in files:
            continue
        week = files[row["id"]]
        check(type(week) is int and 0 <= week <= 99)
        check(not row["final"] and row["archive"] == "No score")
        check(previous < utc(row["time"]) + SCORE_DELAY <= current)
        counts[week, row["week"]] += 1
    check(counts.total() == len(files))
    for (file, week), count in sorted(counts.items()):
        yield (f"    Unchanged score file across 6h | archive week {file} | schedule week {week} | "
               f"overdue {count} | earlier commit {previous.isoformat()}")


def _changed_archive_gap_lines(audit):
    comparison = audit["changedArchiveGaps"]
    check(isinstance(comparison, dict) and set(comparison) == {"previous", "files"})
    previous, current = utc(comparison["previous"]), utc(audit["boardCommittedAt"])
    files = comparison["files"]
    check(previous < current and isinstance(files, dict) and files)
    check(files.keys().isdisjoint(audit.get("sameScoreFiles", {}).get("files", {})))
    groups = defaultdict(Counter)
    seen = set()
    for gap in audit["gaps"]:
        gid = gap["id"]
        if gid not in files:
            continue
        week = files[gid]
        due = utc(gap["time"]) + SCORE_DELAY
        check(type(week) is int and 0 <= week <= 99 and due <= current)
        check(gid not in seen and gap["archive"] == "No score")
        seen.add(gid)
        phase = "already due" if due <= previous else "newly due"
        groups[week, gap["week"], phase]["archive" if gap["final"] else "both"] += 1
    check(len(seen) == len(files))
    for (week, schedule, phase), counts in sorted(groups.items()):
        yield (f"    No score in both archive revisions | archive week {week} | schedule week {schedule} | "
               f'{phase} | need archive only {counts["archive"]}, both sources {counts["both"]} | '
               f"earlier commit {previous.isoformat()}")


def result_coverage_lines(data, now):
    """Separate starts awaiting weekly scores from finals awaiting corroboration."""
    audit = data["audit"]
    inventory = _coverage_weeks(audit)
    deadlines = Counter()
    expected = {}
    waiting = []
    verified = late = archive_only = 0
    unmapped = Counter()
    check(len({row[0] for row in data["weeklyV1"]}) == len(data["weeklyV1"]))
    for gid, week, away, home, kickoff, score in data["weeklyV1"]:
        check(type(week) is int and 0 <= week <= 99)
        if score == "unverified":
            expected[gid] = (week, away, home, kickoff, True)
        elif score is not None:
            verified += 1
            if gid not in data["outcomes"]:
                unmapped[week] += 1
        elif kickoff is not None and (start := utc(kickoff)) <= now:
            is_late = now - start >= SCORE_DELAY
            if is_late:
                late += 1
                expected[gid] = (week, away, home, kickoff, False)
            else:
                deadlines[start + SCORE_DELAY] += 1
            evidence = data["notebookChecks"][gid]
            check(evidence["time"] == kickoff and evidence["overdue"] is is_late)
            recorded = evidence["archive"] == "Score recorded"
            archive_only += recorded
            waiting.append((start, week, utc(evidence["updated"]), is_late, recorded))

    check(verified == audit["verified"] and late == audit["overdue"])
    reasons = defaultdict(Counter)
    mismatches = defaultdict(Counter)
    freezes = defaultdict(Counter)
    for row in audit["gaps"]:
        gid, week = row["id"], row["week"]
        check(type(week) is int and type(row["final"]) is bool)
        check(expected.pop(gid, None) == (
            week, row["away"], row["home"], row["time"], row["final"]
        ))
        evidence = data["notebookChecks"].get(gid)
        check(evidence is not None and evidence["overdue"] is (not row["final"]))
        check(all(row[key] == evidence[key] for key in ("time", "updated", "archive")))
        if "archiveFreezeTiming" in row:
            check(row.get("archiveMatchupScored") is True)
        if "archiveMatchupScored" in row:
            check(row["archiveMatchupScored"] is True and row["archive"] == "Different kickoff or teams")
            other = row["archiveMatchup"]
            archived = utc(other["time"])
            check(archived < now and resolved_codes(other["away"], other["home"]))
            check((archived, other["away"], other["home"]) != (utc(row["time"]), row["away"], row["home"]))
            mismatches[week]["final" if row["final"] else "overdue"] += 1
            if "archiveFreezeTiming" in row:
                check((row["away"], row["home"]) == (other["away"], other["home"]))
                timing = row["archiveFreezeTiming"]
                earlier = "archive" if archived < utc(row["time"]) else "weekly"
                check(timing in ("Before both kickoffs", "At or after both kickoffs",
                                 f"At or after {earlier} kickoff only", "Flagged freeze",
                                 "Freeze time unavailable"))
                freezes[week][timing] += 1
        if row["final"]:
            updated = utc(row["updated"])
            check(week in inventory and inventory[week]["updated"] == updated)
            check(utc(row["time"]) < updated <= now)
            reasons[_final_gap_label(row)][week] += 1
    check(not expected)
    lines = [
        f'  Awaiting weekly finals | {deadlines.total()} under 6 hours, {late} overdue | '
        f'archive score only {archive_only}'
    ]
    lines.extend(_weekly_follow_up(waiting, now, inventory))
    snapshot = None
    if "boardDataGeneratedAt" in audit:
        snapshot = utc(audit["boardDataGeneratedAt"])
        check(snapshot == utc(data["generated"]) and snapshot <= now)
        lines.append(f"  Board data snapshot | {snapshot.isoformat()} | forecast data generated")
    committed = None
    if "boardCommittedAt" in audit:
        committed = utc(audit["boardCommittedAt"])
        check(utc(data["generated"]) <= committed <= now)
        if snapshot is not None:
            check(snapshot <= committed)
        lines.extend(_overdue_snapshot_lines(waiting, committed))
    schedule = _schedule_commit(audit, inventory, now)
    identical = _identical_weekly_files(audit, inventory)
    if schedule:
        lines.extend(_schedule_lag_lines(waiting, schedule, identical))
    if "sameScoreFiles" in audit:
        check("boardCommittedAt" in audit)
        lines.extend(_same_score_file_lines(audit))
    if "changedArchiveGaps" in audit:
        check("boardCommittedAt" in audit)
        lines.extend(_changed_archive_gap_lines(audit))
    if deadlines:
        due = min(deadlines)
        lines.append(f'  Next six-hour check | {due.isoformat()} | {deadlines[due]} due')
    unverified = len(audit["gaps"]) - late
    lines.append(f'  Season weekly finals | {verified} verified, {unverified} unverified')
    if unverified and committed is not None:
        lines.extend(_unverified_snapshot_lines(audit["gaps"], committed))
    for reason, counts in sorted(reasons.items()):
        weeks = ", ".join(f"Week {w} ({n})" for w, n in sorted(counts.items()))
        lines.append(f"    {reason} | {counts.total()} total | {weeks}")
    for week, counts in sorted(mismatches.items()):
        lines.append(f'  Archive scores on different matchups | Week {week} | '
                     f'unverified finals {counts["final"]}, overdue {counts["overdue"]}')
        if week in freezes:
            lines.append("    Archive freeze | " + ", ".join(
                f"{label} ({n})" for label, n in sorted(freezes[week].items())
            ))
    if verified:
        mapped = verified - unmapped.total()
        check(mapped == len(data["outcomes"]))
        line = f"  Team histories and notebook | {mapped} of {verified} verified finals mapped"
        if unmapped:
            line += " | unmapped by week " + ", ".join(
                f"{w} ({n})" for w, n in sorted(unmapped.items())
            )
        lines.append(line)
    return lines


def weekly_score_plan_lines(data, now):
    """Plan checks for timed weekly listings, independent of forecast eligibility."""
    weeks = _coverage_weeks(data["audit"])
    through = now + timedelta(days=1)
    groups = Counter()
    seen = set()
    for gid, week, _, _, kickoff, result in data["weeklyV1"]:
        check(gid not in seen)
        seen.add(gid)
        if result is not None or kickoff is None:
            continue
        due = utc(kickoff) + SCORE_DELAY
        if now < due <= through:
            check(type(week) is int and week in weeks and weeks[week]["updated"] <= now)
            groups[due, week] += 1
    if not groups:
        return []

    details = []
    stale = 0
    for (due, week), count in sorted(groups.items()):
        old = due - weeks[week]["updated"] > FILE_LIMIT
        if old:
            stale += count
        phase = "kickoff reached" if due - SCORE_DELAY <= now else "upcoming kickoff"
        age = "over 24h" if old else "within 24h"
        details.append(f"    {due.isoformat()} | Week {week} | {count} due | {phase} | {age} at check")
    noun = "game" if groups.total() == 1 else "games"
    return [f"  Weekly score checks in next 24h | {groups.total()} {noun} | "
            f"{stale} with weekly file over 24h at check if unchanged", *details]


def _listing_priorities(deadlines, now):
    """Count every due ID and retain all ties at the next distinct deadline."""
    due = sum(count for at, count in deadlines.items() if at <= now)
    upcoming = min((at for at in deadlines if at > now), default=None)
    return due, upcoming


def archive_schedule_lines(league, data, now):
    """Validate schedule gaps against weekly membership before reporting any totals."""
    rows = data["audit"].get("archiveScheduleGaps", [])
    check(isinstance(rows, list))
    if not rows:
        return []
    weekly = {row[0]: row for row in data["weeklyV1"]}
    key = "game_id" if league == "cfb" else "id"
    seen = set()
    last = None
    deadlines = Counter()
    files = defaultdict(Counter)
    missing = 0
    for row in rows:
        check(isinstance(row, dict) and set(row) == {"id", "time", "archiveWeek", "week"})
        gid, start = row["id"], utc(row["time"])
        check(isinstance(gid, str) and board_event_id(league, {key: gid}) == gid and gid not in seen)
        seen.add(gid)
        check(start < now and (last is None or last < (start, gid)))
        last = start, gid
        number = row["archiveWeek"]
        check(number is None or (type(number) is int and 0 <= number <= 99))
        counts = files[number]
        event = weekly.get(gid)
        if event is None:
            check(row["week"] is None)
            missing += 1
            counts["missing"] += 1
        else:
            check(type(row["week"]) is int and row["week"] == event[1]
                  and event[4] is None and event[5] is None)
            counts["untimed"] += 1
        counts["due"] += now - start >= SCORE_DELAY
        deadlines[start + SCORE_DELAY] += 1
    due, upcoming = _listing_priorities(deadlines, now)
    lines = [f"  Archive scores without weekly starts | missing listings {missing}, "
             f"untimed {len(rows) - missing}, check due {due}"]
    for number in sorted(files, key=lambda n: 100 if n is None else n):
        counts = files[number]
        label = "uncertain" if number is None else str(number)
        lines.append(f'    Archive file week {label} | missing listings {counts["missing"]}, '
                     f'untimed {counts["untimed"]}, check due {counts["due"]}')
    if upcoming:
        lines.append(f"    Next archive schedule check | {upcoming.isoformat()} | IDs {deadlines[upcoming]}")
    return lines


def archive_start_lines(data, now):
    rows = data["audit"].get("archiveStartConflicts", [])
    check(isinstance(rows, list))
    if not rows:
        return []
    weekly = {row[0]: row for row in data["weeklyV1"]}
    seen = set()
    last = None
    upcoming = 0
    kinds = Counter()
    for row in rows:
        check(isinstance(row, dict) and set(row) == {"id", "week", "time", "archiveWeek", "archiveTime", "codesDiffer"})
        gid, start = row["id"], utc(row["time"])
        check(isinstance(gid, str) and gid in weekly and gid not in seen)
        seen.add(gid)
        check(last is None or last < (start, gid))
        last = start, gid
        number = row["archiveWeek"]
        check(number is None or (type(number) is int and 0 <= number <= 99))
        event = weekly[gid]
        check(type(row["week"]) is int and row["week"] == event[1] and event[4] == row["time"]
              and event[5] is None and now - start < SCORE_DELAY and utc(row["archiveTime"]) < now)
        check(type(row["codesDiffer"]) is bool and (row["codesDiffer"] or utc(row["archiveTime"]) != start))
        check(data["notebookChecks"][gid]["archive"] == "Different kickoff or teams")
        upcoming += start > now
        kinds["team codes/order" if row["codesDiffer"] else "kickoff only"] += 1
    return [
        f"  Archive score identity conflicts | upcoming {upcoming}, within six hours {len(rows) - upcoming} | "
        f"kickoff only {kinds['kickoff only']}, team codes/order {kinds['team codes/order']}"
    ]


def recent_board_lines(league, data, now):
    """Keep earlier disappearances separate from elapsed IDs still on the board."""
    rows = data["audit"].get("recentBoardOnly", [])
    pending = data["audit"].get("recentBoardUntimed", [])
    missing = data["audit"].get("missingPreviousStarts", [])
    untimed = data["audit"].get("untimedPreviousStarts", [])
    if not rows and not pending and not missing and not untimed:
        return []
    weekly = {row[0]: row for row in data["weeklyV1"]}
    seen = {game["id"] for game in data["games"]}
    seen.update(game["id"] for game in data["audit"].get("excludedBoard", []))
    key = "game_id" if league == "cfb" else "id"

    def checked_times(row, end):
        gid = row["id"]
        check(isinstance(gid, str) and board_event_id(league, {key: gid}) == gid and gid not in seen)
        seen.add(gid)
        times = [utc(t) for t in row["times"]]
        check(times and times == sorted(set(times)))
        check(now - timedelta(days=1) < times[0] and times[-1] <= end)
        return times

    lines = []
    if untimed:
        elapsed = 0
        sources = Counter()
        for row in untimed:
            check(set(row) == {"id", "times", "week", "board"} and type(row["board"]) is bool)
            elapsed += checked_times(row, now + SCHEDULE_WINDOW)[-1] <= now
            event = weekly.get(row["id"])
            if event is None:
                check(row["week"] is None and row["board"])
            else:
                check(type(row["week"]) is int and row["week"] == event[1] and event[4] is None)
            sources[row["board"], event is not None] += 1
        check(sources[True, False] + sources[True, True] <= data["undatedBoard"])
        lines.append(f"  Previous board IDs now without kickoff times | {elapsed} elapsed, "
                     f"{len(untimed) - elapsed} upcoming by earlier time | board only {sources[True, False]}, "
                     f"weekly only {sources[False, True]}, both {sources[True, True]}")

    def reminders(group, description, subject):
        deadlines = Counter()
        multiple = 0
        for row in group:
            times = checked_times(row, now)
            multiple += len(times) > 1
            deadlines[times[-1] + SCORE_DELAY] += 1
        due, upcoming = _listing_priorities(deadlines, now)
        lines.append(f"  Board IDs without weekly {description} in past 24h | under 6 hours {len(group) - due}, "
                     f"check due {due} | multiple kickoff times {multiple}")
        if upcoming:
            lines.append(f"    Next weekly {subject} check | {upcoming.isoformat()} | IDs {deadlines[upcoming]}")

    if pending:
        for row in pending:
            check(set(row) == {"id", "times", "week"} and type(row["week"]) is int)
            event = weekly.get(row["id"])
            check(event is not None and event[1] == row["week"] and event[4] is None and event[5] is None)
        reminders(pending, "kickoff times", "kickoff")
    seen.update(weekly)
    if rows:
        reminders(rows, "listings", "listing")
    if missing:
        elapsed = sum(checked_times(row, now + SCHEDULE_WINDOW)[-1] <= now for row in missing)
        lines.append(f"  Previous board IDs absent from both schedules | "
                     f"{elapsed} elapsed, {len(missing) - elapsed} upcoming")
    return lines


_MATCHED_ARCHIVE = {"Results unavailable", "No score", "Incomplete score", "Invalid score", "Score recorded"}


def _unverified_forecast_lines(data, now):
    """Group ungraded finals separately from missing scores, regardless of age."""
    audit = data["audit"]
    if "unverifiedForecasts" not in audit:
        return []
    labels = audit["unverifiedForecasts"]
    check(isinstance(labels, dict) and labels)
    finals = {row["id"]: row for row in audit["gaps"] if row["final"]}
    groups = defaultdict(Counter)
    checked = set()
    for gid, week, away, home, kickoff, score in data["weeklyV1"]:
        if score != "unverified":
            continue
        gap = finals.get(gid)
        check(gap and (gap["week"], gap["away"], gap["home"], gap["time"]) == (week, away, home, kickoff))
        if gap["archive"] not in _MATCHED_ARCHIVE:
            continue
        check(type(week) is int and 0 <= week <= 99 and kickoff and utc(kickoff) <= now)
        check(resolved_codes(away, home) and gap["reason"] == _UNVERIFIED_REASONS[gap["archive"]])
        label = labels.get(gid)
        check(isinstance(label, str) and label in PENDING_FORECAST_LABELS and gid not in checked)
        checked.add(gid)
        groups[week, _final_gap_label(gap)][label] += 1
    check(checked == labels.keys())
    lines = []
    for (week, reason), counts in sorted(groups.items()):
        detail = ", ".join(f"{label} {n}" for label, n in sorted(counts.items()))
        lines.append(f"  Unverified final forecasts | Week {week} | {reason} | {detail}")
    return lines


def recent_result_lines(data, now):
    """Keep older pending diagnostics separate from the rolling kickoff counts."""
    groups = defaultdict(Counter)
    diagnostics = defaultdict(Counter)
    older = defaultdict(Counter)
    checked = set()
    pending = data["audit"].get("pendingForecasts")
    if "pendingForecasts" in data["audit"]:
        check(isinstance(pending, dict) and pending)
    finals = {row["id"]: row for row in data["audit"]["gaps"] if row["final"]}
    cutoff = now - timedelta(days=1)
    for gid, week, away, home, kickoff, score in data["weeklyV1"]:
        if kickoff is None or (start := utc(kickoff)) > now:
            continue
        recent = start > cutoff
        if not recent and (score is not None or pending is None):
            continue
        check(type(week) is int and 0 <= week <= 99)
        if score is None:
            note = data["notebookChecks"][gid]
            check(note["time"] == kickoff and note["overdue"] is (now - start >= SCORE_DELAY))
            check(note["archive"] in _UNVERIFIED_REASONS)
            if pending is not None and note["archive"] in _MATCHED_ARCHIVE:
                label = pending.get(gid)
                check(isinstance(label, str) and label in PENDING_FORECAST_LABELS and gid not in checked)
                checked.add(gid)
                if recent:
                    diagnostics[start, week][label] += 1
                else:
                    older[week, note["archive"] != "Score recorded"][label] += 1
            if recent:
                groups[start, week]["weekly" if note["archive"] == "Score recorded" else "both"] += 1
            continue
        counts = groups[start, week]
        if score == "unverified":
            gap = finals[gid]
            check((gap["week"], gap["away"], gap["home"], gap["time"]) == (week, away, home, kickoff))
            counts[_final_gap_label(gap)] += 1
        else:
            check(valid_weekly_pair(score))
            counts["verified"] += 1

    if pending is not None:
        check(checked == pending.keys())
    older_lines = []
    for (week, needs_archive), labels in sorted(older.items()):
        need = "both sources" if needs_archive else "weekly only"
        detail = ", ".join(f"{label} {n}" for label, n in sorted(labels.items()))
        older_lines.append(f"  Ungraded forecasts 24h+ | Week {week} | need {need} | {detail}")
    if not groups:
        return older_lines
    totals = Counter()
    details = []
    for (start, week), counts in sorted(groups.items()):
        totals.update(counts)
        parts = [start.isoformat(), f"Week {week}"]
        if counts["verified"]:
            parts.append(f'{counts["verified"]} verified')
        for reason in sorted(counts.keys() - {"verified", "weekly", "both"}):
            parts.append(f"{reason} {counts[reason]}")
        if counts["weekly"] or counts["both"]:
            parts.append(f'need weekly only {counts["weekly"]}, both sources {counts["both"]}')
            due = start + SCORE_DELAY
            label = "overdue since" if due <= now else "check"
            parts.append(f"{label} {due.isoformat()}")
        if group := diagnostics.get((start, week)):
            parts.append("Ungraded forecast checks · " + ", ".join(
                f"{label} {count}" for label, count in sorted(group.items())
            ))
        details.append("    " + " | ".join(parts))

    waiting = totals["weekly"] + totals["both"]
    unverified = totals.total() - totals["verified"] - waiting
    summary = (f'  Weekly kickoffs in past 24h | starts {totals.total()} | verified {totals["verified"]}, '
               f'unverified finals {unverified}, awaiting weekly finals {waiting}')
    return [summary, *details, *older_lines]


def _check_frozen_result(row, now, weekly, gaps, inventory):
    """Validate an existing grade or tie against its verified weekly result."""
    gid = row["id"]
    check(gid in weekly and gid not in gaps)
    _, week, away, home, kickoff, score = weekly[gid]
    check((away, home, kickoff) == (row["away"], row["home"], row["time"]))
    check(valid_weekly_pair(score) and resolved_codes(away, home))
    check(row["archive"] == "Score recorded" and row["overdue"] is False)
    updated = utc(row["weeklyAt"])
    check(week in inventory and updated == inventory[week]["updated"])
    check(utc(kickoff) < updated <= now)
    if score[0] == score[1]:
        check(row["status"] == row["outcome"] == "Tie")
        check(row["reason"] == "Excluded from binary scoring")
    else:
        check(row["status"] == "Graded" and row["reason"] == "Scores agree")
        check(row["outcome"] == ("Home win" if score[1] > score[0] else "Away win"))


def _frozen_follow_up(data, now, unresolved, weekly, gaps, inventory):
    """Reconcile the original matchups with the private review's result evidence."""
    states = Counter()
    by_week = defaultdict(Counter)
    overdue_by_week = Counter()
    for row in unresolved:
        gid = row["id"]
        start = utc(row["time"])
        check(start < now and row["outcome"] is None and row["archive"] != "Not checked")
        recorded = row["archive"] == "Score recorded"
        if gid not in weekly:
            check(row["weeklyAt"] is None and row["reason"] == "No weekly listing")
            check(not row["overdue"] and gid not in gaps and gid not in data["notebookChecks"])
            states["missing"] += 1
            by_week[None]["weekly" if recorded else "both"] += 1
            continue

        _, week, away, home, kickoff, score = weekly[gid]
        check((away, home, kickoff) == (row["away"], row["home"], row["time"]))
        check(score is None or score == "unverified")
        final = score == "unverified"
        late = not final and now - start >= SCORE_DELAY
        updated = utc(row["weeklyAt"])
        check(type(week) is int and week in inventory and updated == inventory[week]["updated"] <= now)
        evidence = data["notebookChecks"].get(gid)
        check(row["overdue"] is late and evidence is not None)
        check(evidence["overdue"] is late and evidence["updated"] == row["weeklyAt"])
        check(evidence["time"] == kickoff and evidence["archive"] == row["archive"])
        gap = gaps.get(gid)
        if final or late:
            check(gap is not None and gap["final"] is final and gap["week"] == week)
            check(gap["updated"] == row["weeklyAt"])
            check(all(gap[key] == row[key] for key in ("away", "home", "time", "archive", "reason")))
        else:
            check(gap is None)
        if final:
            check(start < updated)
            if recorded:
                check(row["reason"] == "Score conflict")
            states["final"] += 1
            by_week[week]["conflict" if recorded else "archive"] += 1
        else:
            check(row["reason"] == missing_score_reason(dict(time=start, generated=updated)))
            states["late" if late else "early"] += 1
            by_week[week]["weekly" if recorded else "both"] += 1
            if late:
                overdue_by_week[week] += 1

    needs = Counter()
    for counts in by_week.values():
        needs.update(counts)
    check(states.total() == needs.total() == len(unresolved))

    def breakdown(counts):
        return (f'weekly only {counts["weekly"]}, archive only {counts["archive"]}, '
                f'both sources {counts["both"]}, scores disagree {counts["conflict"]}')

    lines = [
        f'    Unverified | {states["missing"]} missing listing, {states["early"]} under 6 hours, '
        f'{states["late"]} overdue, {states["final"]} awaiting archive agreement',
        f'    Frozen follow-up | need {breakdown(needs)}',
    ]
    # A missing listing has no weekly file. Never infer one from the event ID.
    missing = by_week.pop(None, None)
    for week, counts in sorted(by_week.items()):
        age = "over 24h" if now - inventory[week]["updated"] > FILE_LIMIT else "within 24h"
        lines.append(f"    Frozen file | Week {week} | {age} at build | "
                     f"{overdue_by_week[week]} overdue | {breakdown(counts)}")
    if missing:
        lines.append(f'    Frozen file | no weekly listing | weekly only {missing["weekly"]}, '
                     f'both sources {missing["both"]}')
    return lines


def _frozen_schedule_lines(rows, now, weekly, gaps, inventory):
    """Check the original pending slate across all dates, including absent listings."""
    pending = defaultdict(Counter)
    changed = Counter()
    for row in rows:
        if row["status"] not in ("Pending", "Schedule changed"):
            continue
        gid = row["id"]
        start = utc(row["time"])
        check(row["outcome"] is None and row["overdue"] is False)
        if gid not in weekly:
            check(row["status"] == "Pending" and start >= now and gid not in gaps)
            check(row["weeklyAt"] is None and row["reason"] == "No weekly listing yet")
            pending[start]["missing"] += 1
            continue

        _, week, away, home, kickoff, score = weekly[gid]
        updated = utc(row["weeklyAt"])
        check(week in inventory and updated == inventory[week]["updated"] <= now)
        teams_differ = (away, home) != (row["away"], row["home"])
        time_differs = kickoff is None or utc(kickoff) != start
        if row["status"] == "Schedule changed":
            check(row["reason"] == "Team order or kickoff differs" and (teams_differ or time_differs))
            # A replacement listing may have its own score or gap.
            changed[teams_differ, time_differs] += 1
            continue

        check(not teams_differ and not time_differs and start >= now)
        check(row["reason"] == "Awaiting kickoff" and score is None and gid not in gaps)
        if now - updated > FILE_LIMIT:
            pending[start]["stale"] += 1
        elif start - updated > FILE_LIMIT:
            pending[start]["expiring"] += 1
        else:
            pending[start]["current"] += 1

    lines = []
    if pending:
        totals = Counter()
        rechecks = {}
        for start, group in pending.items():
            totals.update(group)
            if group.total() > group["current"]:
                rechecks[start] = group.total() - group["current"]
        first = min(pending)
        group = pending[first]
        lines.extend([
            f'    Pending games by weekly file age | {totals["missing"]} missing, {totals["stale"]} stale, '
            f'{totals["expiring"]} expiring before kickoff, {totals["current"]} within limit at kickoff',
            f'    Next frozen kickoff | {first.isoformat()} | {group.total()} pending, '
            f'{rechecks.get(first, 0)} requiring a weekly recheck',
        ])
        if rechecks and first not in rechecks:
            due = min(rechecks)
            lines.append(f"    First frozen kickoff needing a weekly recheck | {due.isoformat()} | "
                         f"{rechecks[due]} affected")
    if changed:
        lines.append(
            f'    Schedule changed | {changed[False, True]} kickoff only, '
            f'{changed[True, False]} teams only, {changed[True, True]} both'
        )
    return lines


def _next_pregame_check(data, now):
    """Keep the next kickoff and the first affected kickoff independent."""
    future = [r for r in data["forward"]["audit"]
              if r["status"] == "Pending" and utc(r["time"]) > now]
    if not future or "games" not in data:
        return []
    first = min(utc(row["time"]) for row in future)
    cards = {g["id"]: g for g in data["games"]}
    check(len(cards) == len(data["games"]))
    board = utc(data["generated"])
    check(board <= now)
    group = Counter()
    affected = defaultdict(Counter)
    for row in future:
        # _frozen_schedule_lines already reconciled the weekly evidence.
        start = utc(row["time"])
        missing = row["weeklyAt"] is None
        old_weekly = not missing and start - utc(row["weeklyAt"]) > FILE_LIMIT
        card = cards.get(row["id"])
        absent = (card is None or card["codes"] != [row["away"], row["home"]]
                  or utc(card["time"]) != start)
        old_board = not absent and start - board > FILE_LIMIT
        if start == first:
            group["games"] += 1
            group["missing"] += missing
            group["old_weekly"] += old_weekly
            group["absent"] += absent
            group["old_board"] += old_board
        needs = (missing or old_weekly, absent or old_board)
        if any(needs):
            affected[start][needs] += 1
    lines = [
        f'    Next pregame check | {first.isoformat()} | {group["games"]} pending | '
        f'weekly {group["missing"]} missing, {group["old_weekly"]} over 24h at kickoff | '
        f'board {group["absent"]} without exact card, {group["old_board"]} over 24h at kickoff'
    ]
    if affected:
        due = min(affected)
        counts = affected[due]
        day = sum(c.total() for start, c in affected.items() if start <= now + timedelta(days=1))
        lines.append(
            f"    Frozen rechecks | first {due.isoformat()} | weekly only {counts[True, False]}, "
            f"board only {counts[False, True]}, both {counts[True, True]} | {day} affected in next 24h"
        )
    return lines


def _frozen_listing_checks(rows, weekly, now):
    """Use the original kickoff when there is no weekly clock to check."""
    deadlines = Counter(
        utc(row["time"]) + SCORE_DELAY
        for row in rows if row["id"] not in weekly
    )
    if not deadlines:
        return []
    due, upcoming = _listing_priorities(deadlines, now)
    line = f"    Frozen listing checks | {due} due"
    if upcoming:
        line += f" | next {upcoming.isoformat()} | {deadlines[upcoming]} at that time"
    return [line]


def _frozen_score_checks(rows, weekly, now):
    """Use only exact listings already reconciled against the frozen audit."""
    deadlines = defaultdict(Counter)
    for row in rows:
        if row["status"] not in ("Pending", "Unverified") or row["id"] not in weekly:
            continue
        if weekly[row["id"]][-1] is not None:
            continue
        due = utc(row["time"]) + SCORE_DELAY
        if due > now:
            deadlines[due]["games"] += 1
            if due - utc(row["weeklyAt"]) > FILE_LIMIT:
                deadlines[due]["old"] += 1
    # Keep the first reminder even during a break longer than a day.
    lines = []
    for due, group in sorted(deadlines.items()):
        if lines and due - now > timedelta(hours=24):
            break
        label = "Later frozen score check within 24h" if lines else "Next frozen score check"
        lines.append(
            f'    {label} | {due.isoformat()} | {group["games"]} due, '
            f'{group["old"]} with weekly file over 24h if unchanged'
        )
    return lines


def cohort_coverage_lines(data, now):
    """Count existing prospective dispositions without calculating any grades."""
    panel = data["forward"]
    if panel is None:
        return ["  Frozen cohort unavailable"]
    check(len({row["id"] for row in panel["audit"]}) == panel["size"])
    counts = Counter(row["status"] for row in panel["audit"])
    graded = counts.pop("Graded", 0)
    check(graded == panel["graded"] and counts == panel["counts"])
    check(graded + counts.total() == panel["size"])
    check(counts.keys() <= {"Pending", "Tie", "Schedule changed", "Unverified"})
    lines = [
        f'  Frozen cohort | {panel["size"]} total, {graded} graded, {counts["Pending"]} pending, '
        f'{counts["Unverified"]} unverified, {counts["Schedule changed"]} changed, {counts["Tie"]} tied'
    ]
    weekly = {row[0]: row for row in data["weeklyV1"]}
    gaps = {row["id"]: row for row in data["audit"]["gaps"]}
    check(len(weekly) == len(data["weeklyV1"]) and len(gaps) == len(data["audit"]["gaps"]))
    inventory = _coverage_weeks(data["audit"])
    for row in panel["audit"]:
        if row["status"] in {"Graded", "Tie"}:
            _check_frozen_result(row, now, weekly, gaps, inventory)
    lines.extend(_frozen_schedule_lines(panel["audit"], now, weekly, gaps, inventory))
    lines.extend(_next_pregame_check(data, now))
    if counts["Unverified"]:
        unresolved = [row for row in panel["audit"] if row["status"] == "Unverified"]
        lines.extend(_frozen_follow_up(data, now, unresolved, weekly, gaps, inventory))
    lines.extend(_frozen_listing_checks(panel["audit"], weekly, now))
    lines.extend(_frozen_score_checks(panel["audit"], weekly, now))
    return lines


def _excluded_board_lines(data, now, end, board):
    """Group rejected board starts by their own clock and the weekly ID's status."""
    audit = data["audit"]
    rows = audit.get("excludedBoard", [])
    check(len(rows) == data.get("conflicts", 0) and len(rows) >= audit["withheld"])
    if not rows:
        return []

    weekly = {gid: kickoff for gid, _, _, _, kickoff, _ in data["weeklyV1"]}
    check(len(weekly) == len(data["weeklyV1"]) == audit["weeklyCount"])
    visible = {game["id"] for game in data["games"]}
    withheld = {row["id"]: row for row in audit["starts"]
                if row["status"] == "Withheld" and row["hidden"]}
    check(len(withheld) == audit["withheld"])
    seen = set()
    groups = {"next 7 days": Counter(), "later": Counter()}
    starts = Counter()
    for row in rows:
        gid = row["id"]
        start = utc(row["time"])
        check(start > now and gid not in visible and gid not in seen)
        seen.add(gid)
        if gid not in weekly:
            state = "no weekly listing"
        elif weekly[gid] is None:
            state = "weekly time pending"
        elif (kickoff := utc(weekly[gid])) <= now:
            state = "weekly kickoff reached"
        elif kickoff > end:
            state = "weekly kickoff beyond 7 days"
        else:
            listing = withheld.pop(gid, None)
            check(listing is not None and row["reason"] == listing["reason"])
            # Both panels must describe the same rejected board entry, even
            # when its time falls outside the weekly coverage window.
            if row["reason"] in ("Kickoffs differ", "Teams or order differ"):
                check(listing.get("boardMatchup") == {k: row[k] for k in ("time", "away", "home")})
                check((row["reason"] == "Kickoffs differ") == (start != kickoff))
                check(start != kickoff or (row["away"], row["home"]) != (listing["away"], listing["home"]))
            else:
                check("boardMatchup" not in listing)
            state = "hidden in weekly window"
        groups["next 7 days" if start <= end else "later"][state] += 1
        starts[start] += 1
    check(not withheld)

    lines = []
    order = ("no weekly listing", "weekly time pending", "weekly kickoff reached",
             "weekly kickoff beyond 7 days", "hidden in weekly window")
    for window, counts in groups.items():
        if counts:
            detail = ", ".join(f"{state} {counts[state]}" for state in order if counts[state])
            lines.append(f"  Excluded board games | {window} {counts.total()} | {detail}")
    # A rejected board time can precede the weekly kickoff or lack a weekly ID.
    first = min(starts)
    through = now + timedelta(hours=24)
    upcoming = sum(count for start, count in starts.items() if start <= through)
    age = "over 24h" if first - board > FILE_LIMIT else "within 24h"
    lines.append(
        f"  Next excluded board kickoff | {first.isoformat()} | {starts[first]} at that time | "
        f"{upcoming} in next 24 hours | board {age} at next kickoff if unchanged"
    )
    return lines


def _visible_starts(league, data, weekly, inventory, now, end):
    """Check every matchup card, then return only those in the audit window."""
    visible = {}
    seen = set()
    for source, schedule_only in (("games", False), ("weeklyListings", True)):
        for card in data[source]:
            gid = card["id"]
            start = utc(card["time"])
            check(gid not in seen and start > now)
            seen.add(gid)
            check(card.get("scheduleOnly", False) is schedule_only)
            check(isinstance(card["codes"], list) and len(card["codes"]) == 2)
            check(resolved_codes(*card["codes"]))
            if schedule_only:
                check(start <= end)
                status = "Absent"
            else:
                check(type(card["matched"]) is bool)
                status = "Shown" if card["matched"] else "Board only"

            if status == "Board only":
                check(league == "cfb" and gid not in weekly and card["weeklyAt"] is None)
            else:
                check(gid in weekly)
                _, week, away, home, kickoff, score = weekly[gid]
                check(score is None and card["codes"] == [away, home] and card["time"] == kickoff)
                check(week in inventory and utc(card["weeklyAt"]) == inventory[week]["updated"] <= now)
            if start <= end:
                visible[gid] = (status, card)
    return visible


def _entry_preview_lines(entries, data, inventory, board, now):
    """Project file age at entry using only cards already checked against the weekly index."""
    if not entries:
        return []
    matched = {card["id"] for card in data["games"] if card["matched"]}
    excluded = {row["id"] for row in data["audit"].get("excludedBoard", [])}
    lines = []
    first_by_week = sorted((min(entry for entry, _ in starts), week) for week, starts in entries.items())
    for first, week in first_by_week:
        starts = entries[week]
        check(week in inventory and inventory[week]["updated"] <= now)
        updated = inventory[week]["updated"]
        shown = [entry for entry, gid in starts if gid in matched]
        rejected = sum(gid in excluded for _, gid in starts)
        weekly_stale = sum(entry - updated > FILE_LIMIT for entry, _ in starts)
        board_stale = sum(entry - board > FILE_LIMIT for entry in shown)
        lines.append(
            f"  7-day window entries in next 24 hours | Week {week} | first {first.isoformat()} | "
            f"{len(shown)} of {len(starts)} matched now, {rejected} excluded | "
            f"stale at entry if unchanged | weekly {weekly_stale}, matched board {board_stale}"
        )
    return lines


def _matched_age_lines(matches, board, now):
    """Count each matched start once per clock, even when both files are stale."""
    if not matches:
        return []
    lines = []
    for label, at_kickoff in (("build", False), ("kickoff if unchanged", True)):
        counts = Counter()
        for start, updated in matches:
            clock = start if at_kickoff else now
            counts[clock - updated > FILE_LIMIT, clock - board > FILE_LIMIT] += 1
        lines.append(
            f"  Matched at {label} | both within 24h {counts[False, False]} | "
            f"over 24h · weekly only {counts[True, False]}, board only {counts[False, True]}, "
            f"both {counts[True, True]}"
        )
    # A match first loses freshness when the older of its two files
    # crosses the limit. Exactly 24 hours at kickoff is still sufficient.
    limits = defaultdict(Counter)
    first_start = {}
    for start, updated in matches:
        limit = min(updated, board) + FILE_LIMIT
        if now <= limit < start:
            limits[limit][updated <= board, board <= updated] += 1
            first_start[limit] = min(start, first_start.get(limit, start))
    if limits:
        first = min(limits)
        group = limits[first]
        lines.append(
            f"  Next matched file limit | {first.isoformat()} | {group.total()} affected | "
            f"weekly first {group[True, False]}, board first {group[False, True]}, "
            f"both together {group[True, True]} | first kickoff {first_start[first].isoformat()}"
        )
    return lines


def _next_refresh_lines(matches, gaps, board, now, deadlines):
    """Group starts by the files that would exceed 24 hours at kickoff."""
    affected = defaultdict(Counter)
    for start, updated in matches:
        weekly_old = start - updated > FILE_LIMIT
        board_old = start - board > FILE_LIMIT
        if weekly_old or board_old:
            affected[start][weekly_old, board_old] += 1
    for start, group, updated in gaps:
        if start - updated > FILE_LIMIT:
            # Withheld board entries cannot corroborate a weekly kickoff.
            affected[start][group != "Board only", group == "Board only"] += 1
    if affected:
        first = min(affected)
        counts = affected[first]
        through = now + FILE_LIMIT
        day = sum(c.total() for start, c in affected.items() if start <= through)
        yield (f"  Next kickoff needing refresh | {first.isoformat()} | "
               f"weekly only {counts[True, False]}, board only {counts[False, True]}, "
               f"both {counts[True, True]} | {day} affected in next 24 hours")

        # Preview only the first tie beyond the inclusive rolling day. A
        # matched game can need both files, but counts once in the total.
        upcoming = min((start for start in affected if start > through), default=None)
        if upcoming is not None:
            count = affected[upcoming].total()
            files = []
            for (_, week), starts in deadlines.items():
                if n := starts.count(upcoming):
                    source = "Board" if week is None else f"Week {week}"
                    files.append((-1 if week is None else week, f"{source} ({n})"))
            sources = ", ".join(label for _, label in sorted(files))
            entry = upcoming - FILE_LIMIT
            noun = "start" if count == 1 else "starts"
            yield (f"  Next entry into 24h refresh plan | {entry.isoformat()} | "
                   f"kickoff {upcoming.isoformat()} | {count} {noun} | {sources}")


def _refresh_file_lines(deadlines, now, overdue_checks, pending_checks, board_commit, schedule_commit, identical):
    """One replacement per source can cover the next day's affected kickoffs."""
    end = now + timedelta(days=1)
    due = []
    for (limit, week), starts in deadlines.items():
        today = [start for start in starts if start <= end]
        if today:
            # Obtain the file before the first affected game. Its timestamp
            # must be recent enough for the last game, including tied starts.
            source = "Board" if week is None else f"Week {week}"
            due.append((min(today), -1 if week is None else week, source,
                        len(today), max(today) - FILE_LIMIT, limit - FILE_LIMIT))
    for first, week, source, count, earliest, generated in sorted(due):
        noun = "start" if count == 1 else "starts"
        yield (f"  Refresh in next 24h | {source} | {count} {noun} | before {first.isoformat()} | "
               f"generated at or after {earliest.isoformat()}")
        committed = board_commit if week == -1 else schedule_commit
        if committed and generated < earliest <= committed:
            yield (f"    Commit reached the schedule minimum, file did not | {source} | "
                   f"commit {committed.isoformat()} | generated {generated.isoformat()}")
            if week in identical:
                yield (f"    Identical weekly file | {source} | earlier commit {identical[week].isoformat()}")
        # Keep the schedule minimum separate. A replacement meeting it
        # may still predate a missing final's six-hour check in the same file.
        if week == -1:
            continue
        checks = overdue_checks.get(week, ())
        if checks:
            target = max(earliest, max(checks))
            yield (f"    Schedule and overdue checks | {source} | {len(checks)} overdue | "
                   f"generated at or after {target.isoformat()}")

        # A check at kickoff is already too late for a pregame refresh.
        pending = pending_checks.get(week, ())
        before = [due_at for due_at in pending if due_at < first]
        if before:
            next_due = min(before)
            last = max(before)
            suffix = f" | last {last.isoformat()}" if last > next_due else ""
            yield (f"    Score checks before refresh deadline | {source} | {len(before)} after build | "
                   f"next {next_due.isoformat()} ({before.count(next_due)}){suffix}")
            # Post-build checks are later than every overdue check and
            # today's schedule minimum. Never relax the pregame deadline.
            total = len(checks) + len(before)
            noun = "check" if total == 1 else "checks"
            included = " including overdue" if checks else ""
            yield (f"    Combined file window | {source} | {total} {noun}{included} | "
                   f"generated at or after {last.isoformat()} | obtain before {first.isoformat()}")

        separate = [due_at for due_at in pending if first <= due_at <= end]
        if separate:
            follow_up = min(separate)
            noun = "game" if len(separate) == 1 else "games"
            collision = " | at refresh deadline" if follow_up == first else ""
            yield (f"    Separate score checks in next 24h | {source} | {len(separate)} {noun} | "
                   f"first {follow_up.isoformat()} ({separate.count(follow_up)}){collision}")


def _refresh_split(times, now):
    """Maximize the shorter remaining schedule window across distinct kickoffs."""
    def room(k):
        first = times[0] - max(now, times[k - 1] - FILE_LIMIT)
        second = times[k] - max(now, times[-1] - FILE_LIMIT)
        # Prefer a later second deadline when the smaller window is tied.
        return min(first, second), times[k]

    cuts = (k for k in range(1, len(times)) if times[k - 1] != times[k])
    return max(cuts, key=room, default=None)


def _later_refresh_lines(deadlines, now, pending_checks):
    """Group each file's affected starts by a shared pregame generation window."""
    through = now + FILE_LIMIT
    windows = []
    for (_, week), starts in deadlines.items():
        # The earliest start sets a strict deadline. Take every start one
        # replacement can reach before then, including ties at the last start.
        times = sorted(starts)
        i = 0
        while i < len(times):
            first = times[i]
            j = i + 1
            while j < len(times) and times[j] - first < FILE_LIMIT:
                j += 1
            last = times[j - 1]
            if last > through:
                today = sum(t <= through for t in times[i:j])
                group = times[i:j]
                windows.append((first, -1 if week is None else week, last - FILE_LIMIT, group, today))
            i = j
    for first, week, minimum, group, today in sorted(windows):
        count = len(group)
        split = _refresh_split(group, now)
        source = "Board" if week == -1 else f"Week {week}"
        noun = "start" if count == 1 else "starts"
        yield (f"  Later refresh window | {source} | {count} {noun}, {today} in next 24h | "
               f"generated at or after {minimum.isoformat()} | obtain before {first.isoformat()}")
        if split is not None:
            earlier = group[split - 1] - FILE_LIMIT
            second = group[split]
            yield (f"    Split schedule | {source} | first {split} generated at or after {earlier.isoformat()} "
                   f"and obtained before {first.isoformat()} | remaining {count - split} generated at or after "
                   f"{minimum.isoformat()} and obtained before {second.isoformat()}")

        # The schedule minimum is in the future, so it already covers the
        # timing of every overdue check and any reminder exactly at the minimum.
        if week == -1:
            continue
        checks = pending_checks.get(week, ())
        later = [due for due in checks if minimum < due < first]
        if later:
            yield (f"    Later weekly checks | {source} | {len(later)} after schedule minimum | "
                   f"first {min(later).isoformat()} | combined generation minimum {max(later).isoformat()} | "
                   f"obtain before {first.isoformat()}")
        if tied := checks.count(first):
            yield (f"    Later weekly deadline | {source} | {tied} due at {first.isoformat()} | "
                   "separate score review required")

        if split is not None:
            # A reminder exactly at the first deadline can use the second file.
            between = [due for due in checks if first <= due < second]
            if between:
                yield (f"    Split weekly checks | {source} | {len(between)} from first deadline to before second | "
                       f"combined generation minimum {max(between).isoformat()}")
            if tied := checks.count(second):
                yield (f"    Split weekly deadline | {source} | {tied} due at {second.isoformat()} | "
                       "separate score review required")


def _unmatched_start_lines(gaps, now):
    """Keep board-only games separate from weekly starts, including at tied kickoffs."""
    if not gaps:
        return
    first = min(start for start, _, _ in gaps)
    next_up, day = Counter(), Counter()
    ages = defaultdict(Counter)
    for start, group, updated in gaps:
        if start == first:
            next_up[group] += 1
        if start <= now + timedelta(hours=24):
            day[group] += 1
        if now - updated > FILE_LIMIT:
            ages[group]["stale"] += 1
        elif start - updated > FILE_LIMIT:
            ages[group]["expiring"] += 1
        else:
            ages[group]["recent"] += 1

    def breakdown(counts):
        return (f'schedule only {counts["Absent"]}, hidden {counts["hidden"]}, '
                f'board only {counts["Board only"]}')

    yield f"  Next unmatched kickoff | {first.isoformat()} | {breakdown(next_up)}"
    yield f"  Unmatched kickoffs in next 24 hours | {breakdown(day)}"
    for key, label in (("Absent", "schedule only · weekly"), ("hidden", "hidden · weekly"),
                       ("Board only", "board only · board")):
        if key in ages:
            counts = ages[key]
            yield (f'  Unmatched file age | {label} | within 24h at kickoff {counts["recent"]}, '
                   f'expiring before kickoff {counts["expiring"]}, stale at build {counts["stale"]}')


def _untimed_lines(untimed, total, inventory, now):
    """Review weekly files separately from timed starts and board entries."""
    check(type(total) is int and sum(untimed.values()) == total)
    check(untimed.keys() <= inventory.keys())
    affected = []
    for week, row in inventory.items():
        count = row.get("undated", 0)
        check(type(count) is int and count == untimed[week])
        if count:
            check(row["updated"] <= now)
            affected.append((row["updated"] + FILE_LIMIT, week))
    for limit, week in sorted(affected):
        age = "over 24h" if now > limit else "within 24h"
        noun = "game" if untimed[week] == 1 else "games"
        yield (f"  Unknown kickoff | Week {week} | {untimed[week]} weekly {noun} | "
               f"{age} | file limit {limit.isoformat()}")


def schedule_coverage_lines(league, data, now):
    """Report upcoming starts and the files that will age out before kickoff."""
    audit = data["audit"]
    weeks = defaultdict(Counter)
    board = utc(data["generated"])
    check(board <= now)
    upcoming = {}
    entries = defaultdict(list)
    end = now + SCHEDULE_WINDOW
    check(utc(audit["end"]) == end)
    weekly = {row[0]: row for row in data["weeklyV1"]}
    check(len(weekly) == len(data["weeklyV1"]))
    overdue_checks = defaultdict(list)
    pending_checks = defaultdict(list)
    untimed = Counter()
    for gid, week, away, home, kickoff, score in weekly.values():
        check(type(week) is int and 0 <= week <= 99)
        if kickoff is None:
            check(score is None)
            untimed[week] += 1
            continue
        start = utc(kickoff)
        if score is None and start <= end:
            due = start + SCORE_DELAY
            checks = overdue_checks if due <= now else pending_checks
            checks[week].append(due)
        if start <= now:
            continue
        check(score is None)
        if start <= end:
            upcoming[gid] = (week, start, away, home)
        elif (entry := window_entry_24h(start, now)) is not None:
            entries[week].append((entry, gid))
    inventory = _coverage_weeks(audit)
    visible = _visible_starts(league, data, weekly, inventory, now, end)
    deadlines = defaultdict(list)
    statuses = Counter()
    matches = []
    gaps = []
    visible_reasons = {
        "Shown": "Teams and kickoff agree",
        "Absent": "Schedule only",
        "Board only": "No weekly listing",
    }
    seen = set()
    for row in audit["starts"]:
        check(row["id"] not in seen)
        seen.add(row["id"])
        start = utc(row["time"])
        check(now < start <= end)
        entry = visible.pop(row["id"], None)
        check(row["hidden"] is (entry is None))
        statuses[row["status"]] += 1
        if entry is None:
            check(row["status"] in ("Absent", "Withheld"))
            check(row["reason"] and row["reason"] not in visible_reasons.values())
        else:
            status, card = entry
            check(row["reason"] == visible_reasons[status])
            check(row["status"] == status and row["time"] == card["time"])
            check(row["weeklyAt"] == card["weeklyAt"])
            if status == "Board only":
                check(all(row[key] == card[key] for key in ("codes", "away", "home")))
        if row["status"] in ("Shown", "Board only") and start - board > FILE_LIMIT:
            deadlines[board + FILE_LIMIT, None].append(start)
        if row["status"] == "Board only":
            gaps.append((start, "Board only", board))
            continue
        check(row["id"] in upcoming)
        week, kickoff, away, home = upcoming.pop(row["id"])
        check((start, row["away"], row["home"]) == (kickoff, away, home))
        updated = utc(row["weeklyAt"])
        check(week in inventory and updated == inventory[week]["updated"] <= now)
        counts = weeks[week]
        if row["status"] == "Shown":
            matches.append((start, updated))
            counts["matched"] += 1
        else:
            # Withheld board times stay in the separate excluded board audit.
            gaps.append((start, "hidden" if row["hidden"] else "Absent", updated))
            counts["hidden" if row["hidden"] else "schedule"] += 1
        if start - updated > FILE_LIMIT:
            deadlines[updated + FILE_LIMIT, week].append(start)
            counts["stale" if now - updated > FILE_LIMIT else "expiring"] += 1

    check(not upcoming and not visible and statuses["Board only"] == audit["onlyBoard"])
    check(statuses["Absent"] == audit["absent"] and statuses["Withheld"] == audit["withheld"])
    check(sum(row["matched"] for row in weeks.values()) == audit["matched"])
    check(sum(row["schedule"] for row in weeks.values()) == len(data["weeklyListings"]))
    check(sum(row["hidden"] for row in weeks.values()) == audit["hidden"])
    check(audit["matched"] + len(data["weeklyListings"]) + audit["hidden"] == audit["expected"])
    board_age = "over 24 hours" if now - board > FILE_LIMIT else "within 24 hours"
    window = (f'{audit["matched"]} of {audit["expected"]} weekly starts matched'
              if audit["expected"] else "no timed weekly starts")
    lines = [f'{league.upper()} next 7 days | {window} | {audit["onlyBoard"]} board only | '
             f'board age {board_age}']
    index = audit.get("inventory", {})
    if index.get("unlisted"):
        check(all(re.fullmatch(r"[0-9]{1,2}", name) for name in index["unlisted"]))
        excluded = ", ".join(name + ".json" for name in index["unlisted"])
        lines.append(f"  Outside season index | {excluded} | excluded")
    if index.get("gaps"):
        check(all(type(n) is int and 0 <= n <= 99 for n in index["gaps"]))
        noun = "week" if len(index["gaps"]) == 1 else "weeks"
        missing = ", ".join(map(str, index["gaps"]))
        lines.append(f"  No index entry or file | {noun} {missing} | games unknown")
    for week, counts in sorted(weeks.items()):
        lines.append(
            f'  Week {week} | {counts["matched"]} matched, {counts["schedule"]} schedule only, '
            f'{counts["hidden"]} hidden | stale at build {counts["stale"]}, '
            f'expiring before kickoff {counts["expiring"]}'
        )
        overdue_count = inventory[week].get("overdue", 0)
        check(type(overdue_count) is int and overdue_count == len(overdue_checks.get(week, ())))
        if overdue_count:
            starts = counts["matched"] + counts["schedule"] + counts["hidden"]
            affected = counts["stale"] + counts["expiring"]
            noun = "start" if starts == 1 else "starts"
            lines.append(
                f"  Shared weekly file | Week {week} | {overdue_count} overdue | "
                f"{starts} {noun} in window | {affected} over 24h at kickoff if unchanged"
            )
    lines.extend(_matched_age_lines(matches, board, now))
    overlaps = _id_overlaps(data["games"], (
        (gid, utc(start) if start is not None else None, away, home)
        for gid, _, away, home, start, _ in weekly.values()
    ))
    check(audit.get("idOverlaps", []) == overlaps)
    for label, inside in (("next 7 days", True), ("later", False)):
        groups = [g for g in overlaps if (utc(g["time"]) <= end) == inside]
        if groups:
            lines.append(
                f"  Possible ID overlap | {label} | groups {len(groups)}, "
                f"board-only IDs {sum(len(g['board']) for g in groups)}, "
                f"weekly IDs {sum(len(g['weekly']) for g in groups)}"
            )
    lines.extend(_excluded_board_lines(data, now, end, board))
    # The same start can need both sources. Keep the two counts independent.
    for limit, week in sorted(deadlines, key=lambda k: (k[0], -1 if k[1] is None else k[1])):
        source = "Board" if week is None else f"Week {week}"
        timing = "already stale" if limit < now else f"24-hour limit {limit.isoformat()}"
        count = len(deadlines[limit, week])
        noun = "start" if count == 1 else "starts"
        lines.append(f"  Schedule freshness | {source} | {timing} | {count} {noun} affected")
    lines.extend(_next_refresh_lines(matches, gaps, board, now, deadlines))
    board_commit = utc(audit["boardCommittedAt"]) if "boardCommittedAt" in audit else None
    if board_commit is not None:
        check(board <= board_commit <= now)
    lines.extend(_refresh_file_lines(deadlines, now, overdue_checks, pending_checks,
                                     board_commit, _schedule_commit(audit, inventory, now),
                                     _identical_weekly_files(audit, inventory)))
    lines.extend(_later_refresh_lines(deadlines, now, pending_checks))
    lines.extend(_unmatched_start_lines(gaps, now))
    lines.extend(_entry_preview_lines(entries, data, inventory, board, now))
    pending = audit.get("inventory", {}).get("pendingRounds")
    if pending:
        check(league == "nfl" and pending == sorted(set(pending)))
        check(all(type(w) is int and w in NFL_PLAYOFF_WEEKS for w in pending))
        lines.append("  NFL playoff weeks awaiting listings | " + ", ".join(map(str, pending)))
    if audit["undated"] or data["undatedBoard"]:
        lines.append(f'  Untimed across season | weekly {audit["undated"]}, board {data["undatedBoard"]}')
    lines.extend(_untimed_lines(untimed, audit["undated"], inventory, now))
    return lines


def _score_recheck_lines(audit, summary):
    rows = summary["scoreRechecks"]
    check(isinstance(rows, list) and rows)
    files = _coverage_weeks(audit)
    missing = Counter()
    for gap in audit["gaps"]:
        if gap["final"]:
            continue
        updated = files[gap["week"]]["updated"]
        check(updated == utc(gap["updated"]))
        if updated - utc(gap["time"]) >= SCORE_DELAY:
            missing[gap["week"]] += 1
    arrivals = 0
    last = -1
    lines = []
    for row in rows:
        check(isinstance(row, dict) and set(row) == {"week", "crossed", "repeated", "arrived"})
        check(all(type(n) is int and n >= 0 for n in row.values()))
        week = row["week"]
        check(week in files and week > last)
        last = week
        pending = row["crossed"] + row["repeated"]
        check(pending + row["arrived"] > 0 and pending <= missing[week])
        check(row["arrived"] <= files[week]["verified"] + files[week]["unverified"])
        arrivals += row["arrived"]
        lines.append(f'  Weekly score recheck | week {week} | missing after crossing 6h {row["crossed"]}, '
                     f'missing in both 6h+ files {row["repeated"]}, scores added after a 6h+ gap {row["arrived"]}')
    # Week moves put the ordinary arrival count under the earlier week.
    check(arrivals <= sum(row["arrived"] for row in summary.get("events", [])))
    return lines


def _frozen_result_due(row, now):
    return row["status"] == "Unverified" and now - utc(row["time"]) >= SCORE_DELAY


ARRIVAL_TIMING = {
    "before_kickoff": "earlier file before kickoff",
    "at_kickoff": "earlier file at kickoff",
    "first_six_hours": "earlier file during first six hours",
    "six_hours_or_later": "earlier file 6h+ after kickoff",
    "current_not_newer": "current file time did not advance",
}
WEEKLY_SCORE_OUTCOMES = ("verified", "unconfirmed", "conflict")


REVISION_LABELS = {
    "winner_reversed": "Winner reversed",
    "became_tie": "Became a tie",
    "tie_removed": "Tie removed",
    "same_winner": "Same winner",
    "tie_score_changed": "Still tied",
}


def _reconcile_score_revisions(audit, revisions, events, verified):
    """Join exact weekly edits to current evidence only after evaluation."""
    summary = audit["scheduleComparison"]
    check("scoreRevisions" not in summary and "weeklyWithdrawals" not in audit)
    rows = summary.get("events", [])
    expected = Counter({(r["week"], k): r[k] for r in rows for k in ("withdrawn", "revised")})
    moves = Counter({r["week"]: r["moved"] for r in rows})
    check(Counter((origin, "withdrawn" if change == "withdrawn" else "revised")
                  for origin, change, _ in revisions.values()) == expected)
    if not revisions:
        return
    gaps = {r["id"]: r for r in audit["gaps"]}
    counts = defaultdict(Counter)
    withdrawals = {}
    for gid, (origin, change, candidate) in revisions.items():
        event = events[gid]
        check(type(origin) is int and event["resolved"])
        check(candidate == {k: event[k] for k in ("week", "codes", "time", "generated", "score")})
        if origin != event["week"]:
            moves[origin] -= 1
            check(moves[origin] >= 0)
        if change == "withdrawn":
            check(event["score"] is None and event["time"] is not None and gid not in verified)
            withdrawals[gid] = origin
            continue
        check(change in REVISION_LABELS and valid_weekly_pair(event["score"]))
        away, home = event["score"]
        check((away == home) == (change in ("became_tie", "tie_score_changed")))
        if gid in verified:
            check(gid not in gaps)
            outcome = "verified"
        else:
            gap = gaps[gid]
            check(gap["final"] and gap["week"] == event["week"])
            outcome = "conflict" if _final_gap_label(gap) == "Score conflict" else "unconfirmed"
        counts[origin, event["week"], change][outcome] += 1
    if withdrawals:
        audit["weeklyWithdrawals"] = dict(sorted(withdrawals.items()))
    if not counts:
        return
    summary["scoreRevisions"] = [
        dict(previous_week=origin, week=week, change=change,
             **{key: group[key] for key in WEEKLY_SCORE_OUTCOMES})
        for (origin, week, change), group in sorted(counts.items())
    ]


def _withdrawal_lines(data, now):
    """Report missing current evidence, including withdrawals before the first check."""
    audit = data["audit"]
    links = audit["weeklyWithdrawals"]
    check(isinstance(links, dict) and links)
    rows = audit["scheduleComparison"]["events"]
    remaining = Counter({r["week"]: r["withdrawn"] for r in rows})
    files = _coverage_weeks(audit)
    gaps = {r["id"]: r for r in audit["gaps"]}
    grouped = Counter()
    seen = set()
    for gid, week, away, home, kickoff, score in data["weeklyV1"]:
        if gid not in links:
            continue
        origin = links[gid]
        check(type(origin) is int and remaining[origin] > 0 and gid not in seen)
        seen.add(gid)
        remaining[origin] -= 1
        check(score is None and kickoff and utc(kickoff) < now)
        due = utc(kickoff) + SCORE_DELAY
        note = data["notebookChecks"][gid]
        check(note["time"] == kickoff and note["overdue"] is (due <= now))
        check(note["archive"] in _UNVERIFIED_REASONS and utc(note["updated"]) == files[week]["updated"])
        check((gid in gaps) == note["overdue"])
        if gid in gaps:
            gap = gaps[gid]
            check(not gap["final"] and (gap["week"], gap["away"], gap["home"]) == (week, away, home))
            check(all(note[k] == gap[k] for k in ("time", "archive", "updated")))
        need = "weekly only" if note["archive"] == "Score recorded" else "both sources"
        grouped[origin, week, due, need] += 1
    check(len(seen) == len(links) and not any(remaining.values()))
    for (origin, week, due, need), count in sorted(grouped.items()):
        status = "overdue" if due <= now else "first six hours"
        yield (f"  Withdrawn weekly scores | earlier week {origin}, current week {week} | {status} | "
               f"need {need} {count} | check from {due.isoformat()}")


def reconcile_arrivals(data, arrivals, now):
    """Identify new weekly scores only after verifying current results independently."""
    audit = data["audit"]
    summary = audit["scheduleComparison"]
    check("weeklyArrivalGaps" not in audit and "verifiedArrivals" not in summary)
    expected = Counter({r["week"]: r["arrived"] for r in summary.get("events", [])})
    check(Counter(old for old, *_ in arrivals.values()) == expected)
    if not arrivals:
        return
    files = _coverage_weeks(audit)
    weekly = {row[0]: row for row in data["weeklyV1"]}
    gaps = {row["id"]: row for row in audit["gaps"]}
    frozen = {row["id"] for row in (data["forward"] or {}).get("audit", [])
              if _frozen_result_due(row, now)}
    links = {}
    counts = defaultdict(Counter)
    by_time = defaultdict(Counter)
    verified = []
    for gid, (origin, week, codes, kickoff, updated, earlier) in sorted(arrivals.items()):
        check(type(origin) is int and type(week) is int)
        _, current, away, home, start, score = weekly[gid]
        check(week == current and codes == [away, home] and kickoff == utc(start))
        check(files[week]["updated"] == updated and kickoff < updated <= now and earlier <= now)
        if score != "unverified":
            check(valid_weekly_pair(score) and gid not in gaps)
            # Keep only the join and the prior file clock. The current weekly
            # index remains the sole source of the displayed score.
            verified.append(dict(id=gid, previous_week=origin, previous_updated=earlier.isoformat()))
            outcome = "verified"
        else:
            gap = gaps[gid]
            check(gap["final"] and gap["week"] == week)
            if _final_gap_label(gap) == "Score conflict":
                outcome = "conflict"
            else:
                outcome = "unconfirmed"
                # Recent, frozen and scored mismatch alerts persist independently.
                if (kickoff <= now - timedelta(days=1) and gid not in frozen
                        and not gap.get("archiveMatchupScored")):
                    counts[week]["additional"] += 1
        # A moved game can land in an older file. Only an advancing
        # timestamp qualifies as a recheck, even after the six-hour mark.
        timing = score_file_timing(kickoff, earlier) if updated > earlier else "current_not_newer"
        if outcome != "verified":
            links[gid] = timing
        counts[week][outcome] += 1
        by_time[week, timing][outcome] += 1
    summary["scoreArrivals"] = [
        dict(week=week, verified=c["verified"], conflict=c["conflict"],
             unconfirmed=c["unconfirmed"], additional=c["additional"])
        for week, c in sorted(counts.items())
    ]
    summary["scoreArrivalTiming"] = [
        dict(week=week, timing=timing, **{key: by_time[week, timing][key] for key in WEEKLY_SCORE_OUTCOMES})
        for week in sorted(counts) for timing in ARRIVAL_TIMING if (week, timing) in by_time
    ]
    if verified:
        summary["verifiedArrivals"] = verified
    if links:
        audit["weeklyArrivalGaps"] = links


def _check_weekly_arrival_gaps(audit):
    """Recount private links against each current week, file timing and outcome."""
    links = audit["weeklyArrivalGaps"]
    check(isinstance(links, dict) and links)
    timing_rows = audit.get("scheduleComparison", {}).get("scoreArrivalTiming")
    check(isinstance(timing_rows, list) and timing_rows)
    expected = Counter()
    for row in timing_rows:
        for kind in ("conflict", "unconfirmed"):
            expected[row["week"], row["timing"], kind] = row[kind]
    seen = set()
    for gap in audit["gaps"]:
        gid = gap["id"]
        if gid not in links:
            continue
        timing = links[gid]
        check(isinstance(gid, str) and gid.strip() and gid not in seen)
        check(isinstance(timing, str) and timing in ARRIVAL_TIMING)
        check(gap["final"] is True and type(gap["week"]) is int)
        check((gap["archive"] == "Score recorded") == (gap.get("reason") == "Score conflict"))
        seen.add(gid)
        kind = "conflict" if _final_gap_label(gap) == "Score conflict" else "unconfirmed"
        expected[gap["week"], timing, kind] -= 1
    check(seen == links.keys() and not any(expected.values()))


def _arrival_timing_lines(summary):
    """The timing rows partition weekly additions and explain the recheck subset."""
    rows = summary["scoreArrivalTiming"]
    check(isinstance(rows, list) and rows and "scoreArrivals" in summary)
    expected = {row["week"]: Counter({key: row[key] for key in WEEKLY_SCORE_OUTCOMES})
                for row in summary["scoreArrivals"]}
    late = {row["week"]: row["arrived"] for row in summary.get("scoreRechecks", []) if row["arrived"]}
    seen = set()
    lines = []
    for row in rows:
        check(isinstance(row, dict) and set(row) == {"week", "timing", *WEEKLY_SCORE_OUTCOMES})
        week, timing = row["week"], row["timing"]
        check(type(week) is int and week in expected and timing in ARRIVAL_TIMING)
        check((week, timing) not in seen)
        seen.add((week, timing))
        counts = {key: row[key] for key in WEEKLY_SCORE_OUTCOMES}
        check(all(type(n) is int and n >= 0 for n in counts.values()) and any(counts.values()))
        expected[week].subtract(counts)
        if timing == "six_hours_or_later":
            check(late.pop(week, 0) == sum(counts.values()))
        lines.append(f'    Added scores | current week {week} | {ARRIVAL_TIMING[timing]} | '
                     f'verified {row["verified"]}, archive confirmation needed {row["unconfirmed"]}, '
                     f'scores disagree {row["conflict"]}')
    check(not late and all(not any(c.values()) for c in expected.values()))
    return lines


def _weekly_score_capacity(audit, files):
    """Count distinct current finals available to both additions and revisions."""
    counts = Counter()
    for week, file in files.items():
        counts[week, "verified"] = file["verified"]
    for gap in audit["gaps"]:
        if gap["final"]:
            kind = "conflict" if _final_gap_label(gap) == "Score conflict" else "unconfirmed"
            counts[gap["week"], kind] += 1
    return counts


def _arrival_lines(audit, summary):
    rows = summary["scoreArrivals"]
    check(isinstance(rows, list) and rows)
    files = _coverage_weeks(audit)
    available = _weekly_score_capacity(audit, files)
    late = {r["week"]: r["arrived"] for r in summary.get("scoreRechecks", []) if r["arrived"]}
    lines = []
    total, last = 0, -1
    for row in rows:
        check(isinstance(row, dict) and set(row) == {"week", "verified", "unconfirmed", "conflict", "additional"})
        check(all(type(n) is int and n >= 0 for n in row.values()))
        week = row["week"]
        check(week in files and week > last)
        last = week
        check(row["additional"] <= row["unconfirmed"])
        check(all(row[k] <= available[week, k] for k in WEEKLY_SCORE_OUTCOMES))
        count = row["verified"] + row["unconfirmed"] + row["conflict"]
        check(count > 0 and count >= late.pop(week, 0))
        total += count
        lines.append(f'  Added weekly scores | current week {week} | verified {row["verified"]}, '
                     f'archive confirmation needed {row["unconfirmed"]}, scores disagree {row["conflict"]}')
    check(not late and total == sum(r["arrived"] for r in summary.get("events", [])))
    return lines


def _revision_lines(audit, summary):
    rows = summary["scoreRevisions"]
    check(isinstance(rows, list) and rows)
    files = _coverage_weeks(audit)
    origins = {r["week"]: r for r in summary["events"]}
    remaining = {w: row["revised"] for w, row in origins.items()}
    moves = {w: row["moved"] for w, row in origins.items()}
    # New scores and edits are disjoint, even when games move between files.
    available = _weekly_score_capacity(audit, files)
    for row in summary.get("scoreArrivals", []):
        for key in WEEKLY_SCORE_OUTCOMES:
            available[row["week"], key] -= row[key]
    seen = set()
    lines = []
    for row in rows:
        check(isinstance(row, dict) and set(row) == {"previous_week", "week", "change", *WEEKLY_SCORE_OUTCOMES})
        old, week, change = row["previous_week"], row["week"], row["change"]
        check(type(old) is int and old in origins and type(week) is int and week in files)
        check(isinstance(change, str) and change in REVISION_LABELS and (old, week, change) not in seen)
        seen.add((old, week, change))
        check(all(type(row[k]) is int and 0 <= row[k] <= available[week, k] for k in WEEKLY_SCORE_OUTCOMES))
        total = sum(row[k] for k in WEEKLY_SCORE_OUTCOMES)
        check(total > 0)
        for key in WEEKLY_SCORE_OUTCOMES:
            available[week, key] -= row[key]
        remaining[old] -= total
        if old != week:
            moves[old] -= total
            check(moves[old] >= 0)
        lines.append(f'  Revised weekly scores | earlier week {old}, current week {week} | {REVISION_LABELS[change]} | '
                     f'verified {row["verified"]}, archive confirmation needed {row["unconfirmed"]}, '
                     f'scores disagree {row["conflict"]}')
    check(not any(remaining.values()))
    return lines


def _move_warning_lines(inventory, summary):
    rows = summary["moveWarnings"]
    check(isinstance(rows, list) and rows)
    origins = {row["week"]: row for row in summary["events"]}
    capacity = Counter({row["week"]: row["games"] for row in inventory["weeks"]})
    totals = defaultdict(Counter)
    last = (-1, -1)
    lines = []
    for row in rows:
        check(isinstance(row, dict) and set(row) == {
            "previous_week", "week", "file_time", "games", "matchup", "scores"
        })
        check(all(type(n) is int and n >= 0 for k, n in row.items() if k != "file_time"))
        origin, week = row["previous_week"], row["week"]
        check(origin in origins and origin != week and (origin, week) > last)
        last = origin, week
        direction = row["file_time"]
        check(direction in ("older", "unchanged"))
        changed = row["matchup"] + row["scores"]
        check(0 < row["games"] <= capacity[week] and changed <= row["games"])
        check(direction == "older" or changed == row["games"])
        capacity[week] -= row["games"]
        for key in ("games", "matchup", "scores"):
            totals[origin][key] += row[key]
        lines.append(f'  Check week move | week {origin} to {week} | {direction} file time | '
                     f'{row["games"]} affected, matchup checks {row["matchup"]}, score changes {row["scores"]}')
    for origin, counts in totals.items():
        event = origins[origin]
        check(counts["games"] <= event["moved"])
        check(counts["matchup"] <= event["schedule"] + event["different"])
        check(counts["scores"] <= event["arrived"] + event["withdrawn"] + event["revised"])
    return lines


def _missing_listings(league, season, summary, events, board, now):
    """Annotate an earlier ID only after checking its absence across the current season."""
    rows = summary["missingListings"]
    check(isinstance(rows, list) and rows)
    remaining = Counter({row["week"]: row["missing"] for row in summary["events"]})
    starts = defaultdict(list)
    for gid, event in sorted(events.items()):
        if event["time"] and resolved_codes(*event["codes"]):
            starts[event["time"], *event["codes"]].append(dict(id=gid, week=event["week"]))

    # Prefer a future copy to elapsed and untimed copies, just as matchups does.
    board_status = {}
    for game in board["slate"]["games"]:
        gid = board_event_id(league, game)
        if game.get("kickoff") is None:
            board_status.setdefault(gid, "untimed")
        elif utc(game["kickoff"]) > now:
            board_status[gid] = "upcoming"
        elif board_status.get(gid) != "upcoming":
            board_status[gid] = "elapsed"

    seen = set()
    for row in rows:
        check(isinstance(row, dict) and set(row) == {"id", "week", "time", "away", "home", "hadScore"})
        gid, week = row["id"], row["week"]
        check(type(week) is int and remaining[week] > 0)
        remaining[week] -= 1
        check(isinstance(gid, str) and gid not in seen and gid not in events and len(gid) <= 40)
        seen.add(gid)
        away, home = row["away"], row["home"]
        check(all(code is None or (isinstance(code, str) and len(code) <= 40) for code in (away, home)))
        if league == "cfb":
            check(valid_college_id(gid))
        else:
            check(re.fullmatch(rf"{season}_{week:02d}_[A-Z]+_[A-Z]+", gid) and gid.split("_")[2:] == [away, home])
        start = utc(row["time"]) if row["time"] is not None else None
        check(start is None or start.isoformat() == row["time"])
        check(type(row["hadScore"]) is bool and (not row["hadScore"] or (start and start < now)))
        row["board"] = board_status.get(gid, "absent")
        # Code and time coincidences are review hints only, never result joins.
        comparable = start is not None and resolved_codes(away, home)
        row["overlaps"] = starts.get((start, away, home), []) if comparable else None
    check(not any(remaining.values()))
    rows.sort(key=lambda row: (row["week"], row["time"] is None, row["time"], row["id"]))


def _missing_listing_lines(rows):
    weeks = defaultdict(Counter)
    for row in rows:
        group = weeks[row["week"]]
        group["scored"] += row["hadScore"]
        group["overlap"] += bool(row["overlaps"])
        group["unknown"] += row["overlaps"] is None
        group["upcoming"] += row["board"] == "upcoming"
    return [
        f'  Missing weekly IDs | week {week} | earlier score present {c["scored"]} | '
        f'same teams and kickoff under another ID {c["overlap"]} | not comparable {c["unknown"]} | '
        f'upcoming board ID {c["upcoming"]}'
        for week, c in sorted(weeks.items())
    ]


def _kickoff_revision_lines(inventory, summary):
    """A single ID can lose its time or change it, never both."""
    events = {row["week"]: row for row in summary["events"]}
    weeks = {row["week"]: row for row in inventory["weeks"]}
    affected, moved, destinations = Counter(), Counter(), Counter()
    groups = Counter()
    seen = set()
    for key in ("lostKickoffs", "shiftedKickoffs"):
        if key not in summary:
            continue
        changes = summary[key]
        check(isinstance(changes, list) and changes)
        fields = {"id", "previous_week", "week", "previous_start"}
        shifted = key == "shiftedKickoffs"
        if shifted:
            fields.add("current_start")
        for row in changes:
            check(isinstance(row, dict) and set(row) == fields)
            gid, origin, week = row["id"], row["previous_week"], row["week"]
            check(isinstance(gid, str) and gid and gid not in seen)
            seen.add(gid)
            check(type(origin) is int and origin in events and type(week) is int and week in weeks)
            previous = utc(row["previous_start"])
            check(previous.isoformat() == row["previous_start"])
            affected[origin] += 1
            moved[origin] += origin != week
            check(moved[origin] <= events[origin]["moved"])
            check(affected[origin] <= events[origin]["schedule"] + events[origin]["different"])
            file = weeks[week]
            capacity = file["games"] - file["undated"] if shifted else file["undated"]
            destinations[week, key] += 1
            check(destinations[week, key] <= capacity)
            if not shifted:
                groups["removed", origin, week, ""] += 1
                continue
            current = utc(row["current_start"])
            check(current.isoformat() == row["current_start"] and previous != current)
            direction = "earlier" if current < previous else "later"
            updated = utc(file["updated"])
            reached = int(updated >= previous) + int(updated >= current)
            timing = ("before both", "first kickoff reached", "both kickoffs reached")[reached]
            groups["shifted", origin, week, f"{direction} | {timing} | "] += 1
    return [f"  Weekly kickoff {kind} | week {a} to {b} | {detail}{count} affected"
            for (kind, a, b, detail), count in sorted(groups.items())]


def weekly_revision_lines(audit):
    if "scheduleComparison" not in audit:
        check("weeklyArrivalGaps" not in audit)
        return []
    summary = audit["scheduleComparison"]
    optional = {"events", "scoreRechecks", "scoreArrivals", "scoreArrivalTiming",
                "moveWarnings", "scoreRevisions", "identicalFiles", "lostKickoffs", "shiftedKickoffs",
                "verifiedArrivals", "missingListings"}
    check(isinstance(summary, dict) and set(summary) - optional ==
          {"previous", "added", "newer", "same", "conflicts"})
    check(re.fullmatch("[0-9a-f]{10}", summary["previous"]))
    inventory = audit["inventory"]
    weeks = {row["week"] for row in inventory["weeks"]} | set(inventory.get("pendingRounds", []))
    counts = [summary[field] for field in ("added", "newer", "same")]
    check(all(type(n) is int and n >= 0 for n in counts) and sum(counts) == len(weeks))
    conflicts = summary["conflicts"]
    check(isinstance(conflicts, list) and all(type(n) is int and n in weeks for n in conflicts))
    check(conflicts == sorted(set(conflicts)) and len(conflicts) <= summary["same"])
    lines = [f'  Weekly schedule since {summary["previous"]} | newly indexed {summary["added"]}, '
             f'newer file times {summary["newer"]}, same file times {summary["same"]}']
    if conflicts:
        lines.append("  Weekly records changed without a newer timestamp | weeks " +
                     ", ".join(map(str, conflicts)))
    if "identicalFiles" in summary:
        _identical_weekly_files(audit, _coverage_weeks(audit))
    rows = summary.get("events", [])
    check(isinstance(rows, list))
    last = -1
    for row in rows:
        check(isinstance(row, dict) and set(row) == set(WEEK_CHANGE_FIELDS) | {"week"})
        check(all(type(n) is int and n >= 0 for n in row.values()))
        check(row["week"] in weeks and row["week"] > last and any(row[k] for k in WEEK_CHANGE_FIELDS))
        last = row["week"]
        lines.append(f'  Weekly changes | week {last} | new IDs {row["listed"]}, missing {row["missing"]}, '
                     f'moved {row["moved"]} | matchup checks unscored {row["schedule"]}, with score {row["different"]} '
                     f'| scores added {row["arrived"]}, withdrawn {row["withdrawn"]}, revised {row["revised"]}')
    if "missingListings" in summary:
        lines.extend(_missing_listing_lines(summary["missingListings"]))
    if "lostKickoffs" in summary or "shiftedKickoffs" in summary:
        check(rows)
        lines.extend(_kickoff_revision_lines(inventory, summary))
    if "moveWarnings" in summary:
        check(rows)
        lines.extend(_move_warning_lines(inventory, summary))
    if "scoreRechecks" in summary:
        lines.extend(_score_recheck_lines(audit, summary))
    if "scoreArrivals" in summary:
        lines.extend(_arrival_lines(audit, summary))
    if "scoreArrivalTiming" in summary:
        lines.extend(_arrival_timing_lines(summary))
    if "verifiedArrivals" in summary:
        additions = summary["verifiedArrivals"]
        check(isinstance(additions, list) and additions and "scoreArrivalTiming" in summary)
        check(len(additions) == sum(row["verified"] for row in summary["scoreArrivals"]))
        remaining = Counter({row["week"]: row["arrived"] for row in rows})
        excluded = {gap["id"] for gap in audit["gaps"]}
        for item in additions:
            check(isinstance(item, dict) and set(item) == {"id", "previous_week", "previous_updated"})
            gid, origin = item["id"], item["previous_week"]
            check(isinstance(gid, str) and gid.strip() and gid not in excluded)
            check(type(origin) is int and remaining[origin] > 0)
            check(utc(item["previous_updated"]).isoformat() == item["previous_updated"])
            remaining[origin] -= 1
            excluded.add(gid)
    if "scoreRevisions" in summary:
        check(rows)
        lines.extend(_revision_lines(audit, summary))
    if "weeklyArrivalGaps" in audit:
        _check_weekly_arrival_gaps(audit)
    return lines


def _archive_gap_lines(audit):
    """Reconcile private links to gaps before reporting counts by both file weeks."""
    links = audit["archiveArrivalGaps"]
    check(isinstance(links, dict) and links)
    expected = Counter()
    for row in audit["archiveArrivals"]:
        for kind in ("overdue", "conflict"):
            expected[row["week"], kind] = row[kind]
    grouped = defaultdict(Counter)
    seen = set()
    for gap in audit["gaps"]:
        gid = gap["id"]
        if gid not in links:
            continue
        file, week = links[gid], gap["week"]
        check(type(file) is int and type(week) is int and 0 <= week <= 99)
        check(isinstance(gid, str) and gid.strip() and gid not in seen and gap["archive"] == "Score recorded")
        check(type(gap["final"]) is bool and gap["final"] == (gap["reason"] == "Score conflict"))
        seen.add(gid)
        kind = "conflict" if gap["final"] else "overdue"
        expected[file, kind] -= 1
        grouped[file, week][kind] += 1
    check(seen == links.keys() and not any(expected.values()))
    for (file, week), counts in sorted(grouped.items()):
        yield (f'    Archive file week {file} | schedule week {week} | '
               f'overdue {counts["overdue"]}, scores disagree {counts["conflict"]}')


def _archive_waiting_lines(data, now):
    """Confirm the exact first-six-hour links without printing event IDs."""
    audit = data["audit"]
    links = audit["archiveWaiting"]
    check(isinstance(links, dict) and links and "archiveArrivals" in audit)
    expected = Counter({r["week"]: r["waiting"] for r in audit["archiveArrivals"]})
    grouped = Counter()
    for gid, week, _, _, kickoff, score in data["weeklyV1"]:
        if gid not in links:
            continue
        file = links[gid]
        check(type(file) is int and file in expected and type(week) is int and 0 <= week <= 99)
        check(isinstance(gid, str) and gid.strip() and score is None and kickoff is not None)
        start = utc(kickoff)
        check(start < now < start + SCORE_DELAY)
        evidence = data["notebookChecks"][gid]
        check(evidence["time"] == kickoff and evidence["overdue"] is False and evidence["archive"] == "Score recorded")
        expected[file] -= 1
        grouped[start + SCORE_DELAY, file, week] += 1
    check(grouped.total() == len(links) and not any(expected.values()))
    for (due, file, week), count in sorted(grouped.items()):
        yield (f"    Archive file week {file} | schedule week {week} | "
               f"weekly check {due.isoformat()} | {count} due")


def _archive_arrival_lines(audit):
    expected = {r["week"]: r["added"] for r in audit.get("archiveScoreChanges", []) if r["added"]}
    rows = audit["archiveArrivals"]
    check(isinstance(rows, list) and rows and len(rows) == len(expected))
    for week, row in zip(sorted(expected), rows):
        check(isinstance(row, dict) and set(row) == set(ARCHIVE_ARRIVAL_FIELDS) | {"week"})
        check(all(type(n) is int and n >= 0 for n in row.values()))
        check(row["week"] == week and sum(row[k] for k in ARCHIVE_ARRIVAL_FIELDS) == expected[week])
        yield (f'  Added archive scores | file week {week} | verified {row["verified"]}, '
               f'scores disagree {row["conflict"]}, awaiting weekly final under 6h {row["waiting"]}, '
               f'overdue {row["overdue"]}, missing weekly listing {row["missing"]}, '
               f'kickoff or team mismatch {row["different"]}, ambiguous IDs {row["ambiguous"]}')


def _freeze_move_summary(row):
    """Reconcile both groups before showing any direction counts."""
    parts = []
    after_checkpoint = 0
    for change, fields in FREEZE_MOVES.items():
        earlier, through, after = (row[k] for k in fields)
        check(earlier + through + after == row[change])
        after_checkpoint += after
        if row[change]:
            label = "freeze only" if change == "retimed" else "freeze and probabilities"
            parts.append(f" | {label} · earlier {earlier}, later through checkpoint {through}, "
                         f"later after checkpoint {after}")
    # A pregame freeze later than the previous commit requires that commit
    # to precede kickoff, even if the latest commit crosses kickoff.
    check(after_checkpoint <= row["bothBefore"] + row["crossedKickoff"])
    return "".join(parts)


def _forecast_edit_summary(row):
    """Reconcile each edit type and each commit interval independently."""
    for kind, fields in FORECAST_EDIT_TIMING.items():
        check(sum(row[key] for key in fields.values()) == row[kind])
        if kind in FREEZE_MOVES:
            # A new pregame freeze later than the checkpoint cannot belong
            # to a game that already started by the earlier commit.
            after = FREEZE_MOVES[kind][2]
            check(row[after] <= row[kind] - row[fields["bothAtOrAfter"]])
    parts = []
    for phase, label in (("bothBefore", "both before kickoff"),
                         ("crossedKickoff", "crossed kickoff"),
                         ("bothAtOrAfter", "both at or after kickoff")):
        revised = row[FORECAST_EDIT_TIMING["revised"][phase]]
        retimed = row[FORECAST_EDIT_TIMING["retimed"][phase]]
        both = row[FORECAST_EDIT_TIMING["retimedAndRevised"][phase]]
        check(revised + retimed + both == row[phase])
        if row[phase] and (row["crossedKickoff"] or row["bothAtOrAfter"]):
            parts.append(f" | edits ({label}) · probabilities only {revised}, freeze only {retimed}, both {both}")
    return "".join(parts)


def _archive_kickoff_lines(audit):
    """Reconcile shared original listings with the broader forecast change counts."""
    rows = audit["archiveKickoffs"]
    check(isinstance(rows, list) and rows)
    changes = {row["week"]: row for row in audit.get("archiveForecastChanges", [])}
    seen = set()
    fields = {"unchanged", "edited", "earlierOnly", "laterOnly", "neither"}
    for row in rows:
        check(isinstance(row, dict) and set(row) == fields | {"week", "records"})
        check(all(type(n) is int and n >= 0 for n in row.values()))
        week = row["week"]
        check(week <= 99 and week not in seen and row["records"] > 0)
        seen.add(week)
        check(sum(row[k] for k in fields) == row["records"])
        edits = changes.get(week, {})
        check(row["edited"] == edits.get("crossedKickoff", 0))
        # Gains and losses may also include unmatched or reconstructed listings.
        check(row["earlierOnly"] <= edits.get("lostCrossedKickoff", 0))
        check(row["laterOnly"] <= edits.get("addedCrossedKickoff", 0))
        yield (f'  Forecasts across kickoff | file week {week} | records {row["records"]} | '
               f'unchanged {row["unchanged"]}, edited {row["edited"]} | earlier only {row["earlierOnly"]}, '
               f'later only {row["laterOnly"]}, neither {row["neither"]}')
    check(all(week in seen or not row.get("crossedKickoff") for week, row in changes.items()))


def archive_revision_lines(audit):
    """Allow only file weeks and validated counts into the review."""
    if "newExclusions" in audit:
        flags = audit["newExclusions"]
        base = {"through", "later", "liveMinutes", "liveRows"}
        archive = {"freezeMinutes", "freezeRecords", "sharedMinutes", "sameMatchup", "ambiguousRecords"}
        check(isinstance(flags, dict) and set(flags) in (base, base | archive))
        check(all(type(n) is int and n >= 0 for n in flags.values()))
        check(flags["through"] + flags["later"] > 0)
        check(flags["liveMinutes"] <= min(flags["through"], flags["liveRows"]))
        check(bool(flags["liveMinutes"]) == bool(flags["liveRows"]))
        if "freezeMinutes" in flags:
            frozen, live, shared = flags["freezeMinutes"], flags["liveMinutes"], flags["sharedMinutes"]
            check(frozen <= flags["freezeRecords"] and bool(frozen) == bool(flags["freezeRecords"]))
            check(shared <= min(frozen, live) and frozen + live - shared <= flags["through"])
            # Every minute unique to one source consumes at least one unmatched record.
            exact = flags["sameMatchup"]
            check(not exact or shared)
            check(exact <= min(flags["freezeRecords"] - frozen, flags["liveRows"] - live) + shared)
            check(not flags["ambiguousRecords"] or flags["through"])
        yield (f'  New forecast exclusions | through previous commit {flags["through"]}, later {flags["later"]} | '
               f'previous live log {flags["liveMinutes"]} matching minutes, {flags["liveRows"]} rows')
        if "freezeMinutes" in flags:
            minutes = "minute" if shared == 1 else "minutes"
            yield (f'    New exclusions | previous archive {frozen} matching minutes, '
                   f'{flags["freezeRecords"]} records | {shared} {minutes} in both sources | '
                   f'same matchup {exact} | {flags["ambiguousRecords"]} ambiguous records counted separately')
    origins = audit.get("archiveOriginChanges", [])
    check(isinstance(origins, list))
    seen = set()
    fields = {"toOriginal", "toReconstructed", "unmatchedToOriginal", "unmatchedToReconstructed"}
    for row in origins:
        check(isinstance(row, dict) and set(row) == fields | {"week"})
        check(all(type(n) is int and n >= 0 for n in row.values()))
        week = row["week"]
        check(week <= 99 and week not in seen and any(row[k] for k in fields))
        seen.add(week)
        yield (f'  Archive origin changes | file week {week} | same matchup · now original {row["toOriginal"]}, '
               f'now reconstructed {row["toReconstructed"]} | different or incomplete matchup · '
               f'now original {row["unmatchedToOriginal"]}, now reconstructed {row["unmatchedToReconstructed"]}')
    timing = {"bothBefore", "crossedKickoff", "bothAtOrAfter"}
    turnover = {"addedBefore", "addedCrossedKickoff", "lostBefore", "lostCrossedKickoff", "lostAtOrAfter"}
    for name, label in ARCHIVE_COMPARISONS.items():
        seen_weeks = set()
        fields = {"added", "lost", "revised", "differentMatchup"}
        if label == "forecast":
            fields.update(("addedAfterStart", "retimed", "retimedAndRevised"))
        rows = audit.get(name, [])
        check(isinstance(rows, list))
        for row in rows:
            check(isinstance(row, dict))
            timed = label == "forecast" and "bothBefore" in row
            changes_timed = timed and "addedBefore" in row
            expected = fields | {"week"} | (timing if timed else set())
            if changes_timed:
                expected.update(turnover)
            has_matchups = changes_timed and "changedIdentity" in row
            if has_matchups:
                expected.update(FORECAST_MATCHUP_FIELDS)
            has_moves = has_matchups and "freezeEarlier" in row
            if has_moves:
                for keys in FREEZE_MOVES.values():
                    expected.update(keys)
            has_edits = has_moves and "revisedBefore" in row
            if has_edits:
                for keys in FORECAST_EDIT_TIMING.values():
                    expected.update(keys.values())
            check(set(row) == expected)
            check(all(type(n) is int and n >= 0 for n in row.values()))
            week = row["week"]
            check(week <= 99 and week not in seen_weeks and any(row[key] for key in fields))
            seen_weeks.add(week)
            line = (f'  Archive {label} changes | file week {week} | added {row["added"]}, '
                    f'lost {row["lost"]}, revised {row["revised"]}, different matchup {row["differentMatchup"]}')
            if label == "forecast":
                line += (f' | added since checkpoint at or after kickoff {row["addedAfterStart"]}, '
                         f'freeze only {row["retimed"]}, freeze and probabilities {row["retimedAndRevised"]}')
                if timed:
                    check(sum(row[k] for k in timing) == row["revised"] + row["retimed"] + row["retimedAndRevised"])
                    line += (f' | same matchup by commit time · both before {row["bothBefore"]}, '
                             f'crossed kickoff {row["crossedKickoff"]}, both at or after {row["bothAtOrAfter"]}')
                if has_edits:
                    line += _forecast_edit_summary(row)
                if has_moves:
                    line += _freeze_move_summary(row)
                if changes_timed:
                    check(row["addedBefore"] + row["addedCrossedKickoff"] == row["added"])
                    check(row["lostBefore"] + row["lostCrossedKickoff"] + row["lostAtOrAfter"] == row["lost"])
                if changes_timed and (row["added"] or row["addedAfterStart"] or row["lost"]):
                    line += (f' | additions by commit time · both before {row["addedBefore"]}, '
                             f'crossed kickoff {row["addedCrossedKickoff"]}, both at or after {row["addedAfterStart"]}'
                             f' | losses by commit time · both before {row["lostBefore"]}, '
                             f'crossed kickoff {row["lostCrossedKickoff"]}, both at or after {row["lostAtOrAfter"]}')
                if has_matchups:
                    check(row["changedIdentity"] + row["kickoffEarlier"] + row["kickoffLater"]
                          == row["differentMatchup"])
                    check(row["oldFreezeAtOrAfterNewStart"] <= row["kickoffEarlier"])
                    check(row["newFreezeAtOrAfterOldStart"] <= row["kickoffLater"])
                    if row["differentMatchup"]:
                        line += (f' | changed event ID or teams {row["changedIdentity"]}'
                                 f' | kickoff changes · earlier {row["kickoffEarlier"]}, '
                                 f'previous freeze at or after new kickoff {row["oldFreezeAtOrAfterNewStart"]}, '
                                 f'later {row["kickoffLater"]}, '
                                 f'new freeze at or after previous kickoff {row["newFreezeAtOrAfterOldStart"]}')
            yield line
    if "archiveKickoffs" in audit:
        yield from _archive_kickoff_lines(audit)
    if "archiveArrivals" in audit:
        yield from _archive_arrival_lines(audit)
    if "archiveArrivalGaps" in audit:
        check("archiveArrivals" in audit)
        yield from _archive_gap_lines(audit)


def coverage_lines(league, data, now):
    """Aggregate the same football review used for the page. Never print records."""
    lines = schedule_coverage_lines(league, data, now)
    lines.extend(weekly_revision_lines(data["audit"]))
    if "weeklyWithdrawals" in data["audit"]:
        lines.extend(_withdrawal_lines(data, now))
    lines.extend(result_coverage_lines(data, now))
    lines.extend(weekly_score_plan_lines(data, now))
    lines.extend(recent_result_lines(data, now))
    lines.extend(_unverified_forecast_lines(data, now))
    lines.extend(archive_revision_lines(data["audit"]))
    if "archiveWaiting" in data["audit"]:
        lines.extend(_archive_waiting_lines(data, now))
    changes = data["audit"].get("sameMinuteChanges")
    if changes:
        lines.append(f'  Different schedules at the same timestamp | previous rows {len(changes["previous"])}, '
                     f'current rows {len(changes["current"])}')
    lines.extend(archive_schedule_lines(league, data, now))
    lines.extend(archive_start_lines(data, now))
    lines.extend(recent_board_lines(league, data, now))
    lines.extend(cohort_coverage_lines(data, now))
    return lines


def current_football_gaps(data, now):
    """Summarize actionable gaps after football_review validated both leagues."""
    audit = data["audit"]
    board = utc(data["generated"])
    end = utc(audit["end"])
    day = timedelta(days=1)
    counts = Counter()
    # One source warning per league, independent of event-level gaps.
    if audit.get("sameMinuteChanges"):
        counts["board timestamp conflicts"] = 1
    comparison = audit.get("scheduleComparison", {})
    if comparison.get("shiftedKickoffs"):
        counts["weekly IDs with changed kickoff times"] = len(comparison["shiftedKickoffs"])
    if comparison.get("lostKickoffs"):
        counts["weekly IDs losing kickoff times"] = len(comparison["lostKickoffs"])
    moved = sum(row["games"] for row in comparison.get("moveWarnings", []))
    if moved:
        counts["week moves needing timestamp review"] = moved
    additional = sum(row["additional"] for row in comparison.get("scoreArrivals", []))
    if additional:
        counts["other added weekly scores needing archive confirmation"] = additional
    affected = sum(any(row[k] for k in WEEK_REVIEW_FIELDS) for row in comparison.get("events", []))
    if affected:
        counts["weeks needing listing or score review"] = affected
    conflicts = comparison.get("conflicts")
    if conflicts:
        counts["weekly timestamp conflicts"] = len(conflicts)
    if flags := audit.get("newExclusions"):
        counts["new forecast exclusion minutes"] = flags["through"] + flags["later"]
    # Count affected files separately from event gaps. Moves can span two files.
    if audit.get("archiveOriginChanges"):
        counts["archive weeks with origin changes"] = len(audit["archiveOriginChanges"])
    for name, label in ARCHIVE_COMPARISONS.items():
        review_fields = ("lost", "revised", "differentMatchup")
        if label == "forecast":
            review_fields += ("retimed", "retimedAndRevised", "addedAfterStart", "addedCrossedKickoff")
        changed_weeks = {row["week"] for row in audit.get(name, [])
                         if any(row.get(key) for key in review_fields)}
        if label == "score":
            # Exact matches already have weekly reminders and conflict alerts.
            changed_weeks.update(r["week"] for r in audit.get("archiveArrivals", [])
                                 if r["missing"] or r["different"] or r["ambiguous"])
        if changed_weeks:
            counts[f"archive weeks needing {label} review"] = len(changed_weeks)
    # A withheld weekly start can also have a rejected board time in the window.
    unmatched = {row["id"] for row in audit.get("excludedBoard", []) if utc(row["time"]) <= end}
    for row in audit["starts"]:
        if row["status"] != "Shown":
            unmatched.add(row["id"])
            continue
        oldest = min(board, utc(row["weeklyAt"]))
        start = utc(row["time"])
        if now - oldest > FILE_LIMIT:
            counts["matches with stale files"] += 1
        elif start <= now + day and start - oldest > FILE_LIMIT:
            counts["refresh before kickoff in next 24h"] += 1

    # A disagreement between two recorded scores stays actionable even
    # after kickoff leaves the rolling day. Invalid scores are not a pair.
    # Non-final gap rows have already reached the six-hour threshold.
    reported = set()
    older_mismatches = set()
    for row in audit["gaps"]:
        if row["final"] and row["archive"] == "Score recorded":
            check(row["reason"] == "Score conflict")
            counts["conflicting scores"] += 1
        elif row["final"]:
            if utc(row["time"]) <= now - day:
                if row.get("archiveMatchupScored") is True:
                    older_mismatches.add(row["id"])
                continue
            counts["unverified finals in past 24h"] += 1
        elif row["archive"] == "Score recorded":
            counts["overdue needing weekly only"] += 1
        else:
            counts["overdue needing both sources"] += 1
        reported.add(row["id"])

    # A missing weekly listing leaves no gap row. Also retain unresolved
    # frozen finals when their kickoff leaves the rolling day.
    if data["forward"] is not None:
        for row in data["forward"]["audit"]:
            start = utc(row["time"])
            if row["status"] == "Pending" and row["weeklyAt"] is None and start <= end:
                unmatched.add(row["id"])
            if _frozen_result_due(row, now) and row["id"] not in reported:
                counts["other unresolved frozen results"] += 1
                reported.add(row["id"])
    # Keep old identity conflicts visible even without comparison snapshots.
    older_mismatches -= reported | unmatched
    if older_mismatches:
        counts["older finals with archive matchup conflicts"] = len(older_mismatches)
        reported.update(older_mismatches)
    # Use the latest elapsed time for the reminder only. An existing
    # frozen alert takes precedence and retains its own kickoff clock.
    for group, label in (
        ("recentBoardOnly", "recent board IDs still missing weekly listings"),
        ("recentBoardUntimed", "recent board IDs without weekly kickoff times"),
    ):
        for row in audit.get(group, []):
            if (row["id"] not in reported and row["id"] not in unmatched
                    and now - utc(row["times"][-1]) >= SCORE_DELAY):
                counts[label] += 1
                reported.add(row["id"])
    # Disappearance from both schedules needs an immediate identity check.
    # Leave any existing frozen reminder on its own clock.
    for row in audit.get("missingPreviousStarts", []):
        if row["id"] not in reported and row["id"] not in unmatched:
            counts["previous board IDs absent from both schedules"] += 1
            reported.add(row["id"])
    for row in audit.get("untimedPreviousStarts", []):
        if row["id"] not in reported and row["id"] not in unmatched:
            counts["previous board IDs now without kickoff times"] += 1
            reported.add(row["id"])
    # An archived score can outlast the board window. Keep existing ID alerts first.
    for row in audit.get("archiveScheduleGaps", []):
        if row["id"] in reported or row["id"] in unmatched or now - utc(row["time"]) < SCORE_DELAY:
            continue
        missing = "listings" if row["week"] is None else "kickoff times"
        counts[f"archive scores missing weekly {missing}"] += 1
    for row in audit.get("archiveStartConflicts", []):
        if row["id"] not in reported and row["id"] not in unmatched:
            counts["archive scores conflicting with weekly starts"] += 1
    if unmatched:
        counts["unmatched schedule IDs"] = len(unmatched)
    return counts


def _review_week_names(folder, supplied):
    """Recover excluded filenames without fetching or opening unindexed weeks."""
    path = folder / "revisions.json"
    refs = read(path) if path.exists() else {}
    if "weekFiles" not in refs:
        return supplied
    saved = refs["weekFiles"]
    check(isinstance(saved, dict) and saved.keys() == {"nfl", "cfb"})
    names = {}
    for league, stems in saved.items():
        check(isinstance(stems, list) and all(isinstance(s, str) for s in stems))
        names[league] = set(stems)
        check(len(names[league]) == len(stems))
    check(supplied is None or supplied == names)
    return names


def football_review(folder, *, require_forward=False, week_names=None, arrivals=None,
                    archive_additions=None, score_revisions=None, archive_pending=None):
    """Validate both football leagues together at one instant."""
    now = datetime.now(timezone.utc)
    snapshot = {}
    if archive_additions and set(archive_additions) != {"nfl", "cfb"}:
        raise SourceFormatError("Incomplete archive comparison")
    for league in ("nfl", "cfb"):
        options = {"archive_additions": archive_additions[league]} if archive_additions else {}
        if archive_pending and league in archive_pending:
            options["archive_pending"] = archive_pending[league]
        if score_revisions is not None and league in score_revisions:
            options["score_revisions"] = score_revisions[league]
        snapshot[league] = integrate(folder, league, now, **options)
    # load_review checks each digest and size. Reject a partial pair before
    # producing either the page or its optional coverage summary.
    panels = [data["forward"] is not None for data in snapshot.values()]
    expected = any(cohort_applies(d["season"], now) for d in snapshot.values()) and (
        require_forward or (folder / "forward").exists()
    )
    if (expected or any(panels)) and not all(panels):
        raise SourceFormatError("Incomplete frozen cohort")
    # Reconcile both leagues before rendering. Only the output of these
    # checks is optional. Do not expose a partial summary if a later step fails.
    lines = []
    try:
        week_names = _review_week_names(folder, week_names)
        for league, data in snapshot.items():
            indexed = check_week_inventory(league, data, now)
            if week_names is not None:
                # Only indexed weeks were downloaded. Restore the excluded
                # filenames from the same revision before either summary.
                inventory = data["audit"]["inventory"]
                check(not inventory["unlisted"])
                inventory["unlisted"], inventory["gaps"] = week_file_coverage(
                    indexed, week_names[league]
                )
            if arrivals is not None and league in arrivals:
                reconcile_arrivals(data, arrivals[league], now)
            lines.extend(coverage_lines(league, data, now))
        if all(panels):
            for league, data in snapshot.items():
                check_frozen_panel(folder / "forward" / (league + ".json"), league, data, now)
    except (KeyError, TypeError, ValueError, IndexError, OverflowError, OSError):
        raise SourceFormatError("Inconsistent football review") from None
    return snapshot, now, lines


def render_review(folder, *, coverage=None, require_forward=False, week_names=None, arrivals=None,
                  archive_additions=None, score_revisions=None, archive_pending=None):
    snapshot, now, lines = football_review(folder, require_forward=require_forward, week_names=week_names,
                                         arrivals=arrivals, archive_additions=archive_additions,
                                         score_revisions=score_revisions, archive_pending=archive_pending)
    for league in ("nba", "cbb"):
        path = folder / league / "data/data.json"
        if path.exists():
            snapshot[league] = basketball(read(path), league, now)
    revisions = folder / "revisions.json"
    if revisions.exists():
        refs = read(revisions)
        for l, d in snapshot.items():
            sources = [l, "fb-value-board"] if l in ("nfl", "cfb") else [l]
            check(all(re.fullmatch("[0-9a-f]{40}", refs[k]) for k in sources))
            d["sources"] = {k: refs[k][:10] for k in sources}
    html = season_page(snapshot, now.isoformat())
    if coverage is not None:
        coverage.extend(lines)
    return html


class OutputPathError(ValueError):
    """The requested output is not a fresh, private HTML path."""


def review_path(output):
    # Resolve parent aliases but never follow a destination symlink.
    target = output.parent.resolve() / output.name
    if (
        target.suffix != ".html"
        or target.is_relative_to(ROOT.resolve())
        or target.is_symlink()
        or target.exists()
    ):
        raise OutputPathError("Choose a new HTML path outside the repository")
    return target


def write_review(output, html):
    target = review_path(output)
    staged = tempfile.NamedTemporaryFile(
        dir=target.parent, prefix=".pes-", suffix=".tmp", delete=False
    )
    try:
        with staged:
            staged.write(html.encode("utf-8"))
            staged.flush()
            os.fsync(staged.fileno())
        # Both operations fail if another writer claimed the filename.
        if os.name == "nt":
            os.rename(staged.name, target)
        else:
            os.link(staged.name, target)
    finally:
        Path(staged.name).unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--coverage", action="store_true",
        help="Print schedule coverage, result gaps and frozen cohort counts after saving",
    )
    args = parser.parse_args()
    output = review_path(args.output)
    coverage = [] if args.coverage else None
    write_review(output, render_review(args.input, coverage=coverage))
    if coverage:
        print(*coverage, sep="\n")
