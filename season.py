"""Build a local review page from read-only football snapshots."""

import argparse
import json
import os
import tempfile
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from basketball import basketball
from forward import load_review
from pathlib import Path

from build import ROOT, season_page
from evaluation import (
    ArchiveWeeks,
    archive_status,
    evaluate,
    finite,
    missing_score_reason,
    overdue,
    stamp,
)
from preflight import inspect, utc, weekly_kickoff

SIDES = ("away", "home")


def check(condition):
    if not condition:
        raise ValueError("Inconsistent input. No snapshot produced.")


def read(path):
    return json.loads(path.read_bytes())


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


def schedules(folder, league, manifest, now):
    events, names = {}, defaultdict(set)
    unresolved = 0
    weeks = manifest["weeks"]
    check(isinstance(weeks, list) and weeks)
    numbers = [entry["week"] for entry in weeks]
    check(all(type(n) is int and 0 <= n <= 99 for n in numbers))
    check(len(numbers) == len(set(numbers)))
    for entry in weeks:
        week = read(folder / f'weeks/{entry["week"]}.json')
        check(week["week"] == entry["week"])
        report = inspect(league.upper(), manifest, week, now)
        unresolved += report["unresolved_pairings"]
        college = league == "cfb"
        for g in week["weekGames"] if college else week["schedule"]["games"]:
            check(g["id"] not in events)
            if college:
                codes = [g[s]["abbr"] for s in SIDES]
                for code, side in zip(codes, SIDES):
                    if g[side]["key"]:
                        names[code].add(g[side]["key"])
                scores = [g[s]["score"] for s in SIDES] if g["completed"] else None
            else:
                codes = g["id"].split("_")[2:]
                for code, side in zip(codes, SIDES):
                    names[code].add(g[side])
                scores = [g[s + "Score"] for s in SIDES]
                if scores == [None, None]:
                    scores = None
            ko = weekly_kickoff(g, college)
            if scores is not None:
                check(
                    ko
                    and ko < utc(week["generatedAt"])
                    and all(type(v) is int and 0 <= v <= 150 for v in scores)
                )
            events[g["id"]] = dict(
                time=ko,
                codes=codes,
                resolved=not college or all(g[s]["key"] for s in SIDES),
                score=scores,
                week=entry["week"],
                generated=utc(week["generatedAt"]),
            )
            if college:
                # A TBD slot has no named team to identify. Never borrow a
                # missing key from the same abbreviation in another week.
                missing = [
                    side for side in SIDES
                    if g[side]["name"] != "TBD" and not g[side]["key"]
                ]
                if missing:
                    events[g["id"]]["missing_key_side"] = (
                        "both" if len(missing) == 2 else missing[0]
                    )
    return events, names, unresolved


def week_inventory(folder, manifest, events, verified, now):
    """Count only validated weekly events. Unlisted files supply names only."""
    indexed = {entry["week"]: entry["games"] for entry in manifest["weeks"]}
    files = {
        path.stem
        for path in (folder / "weeks").iterdir()
        if re.fullmatch(r"[0-9]{1,2}\.json", path.name) and path.is_file()
    }
    expected = {str(n) for n in indexed}
    check(expected <= files)
    # Only report gaps between indexed numbers. Never infer season boundaries.
    gaps = set(range(min(indexed), max(indexed) + 1)) - {int(s) for s in files}

    grouped = defaultdict(list)
    for gid, event in events.items():
        grouped[event["week"]].append((gid, event))
    check(grouped.keys() == indexed.keys())
    rows = []
    starts = []
    for number, count in sorted(indexed.items()):
        games = grouped[number]
        check(type(count) is int and count == len(games))
        times = [e["time"] for _, e in games if e["time"] is not None]
        starts.extend(times)
        confirmed = sum(gid in verified for gid, _ in games)
        missing = sum(e["score"] is None for _, e in games)
        rows.append(
            dict(
                week=number,
                updated=games[0][1]["generated"].isoformat(),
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
    return dict(
        weeks=rows,
        unlisted=sorted(files - expected, key=lambda s: (int(s), s)),
        gaps=sorted(gaps),
        nextStart=min(future).isoformat() if future else None,
        lastStart=max(starts).isoformat() if starts else None,
    )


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
        rows.append(row)
    return sorted(rows, key=lambda row: row["time"], reverse=True)


def resolve_pair(codes, names, teams, board_game=None):
    """Return the first failed identity check without exposing source fields."""
    pair = []
    for side, code in zip(SIDES, codes):
        if board_game is None and (not isinstance(code, str) or not code.strip()):
            return None, "Missing team code"
        keys = names.get(code)
        if not keys:
            return None, "No team mapping"
        if len(keys) != 1:
            return None, "Ambiguous team code"
        team = next(iter(keys))
        if team not in teams:
            return None, "Team outside ratings"
        if board_game is not None:
            label = board_game[side + "_name"]
            if label != team and not label.startswith(team + " "):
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


def in_window(event, now):
    return (
        event["time"] is not None
        and now < event["time"] <= now + timedelta(days=7)
        and event["score"] is None
    )


def schedule_audit(events, games, board_ids, now, blocked):
    """Compare only the next seven days of known weekly starts with the visible slate."""
    end = now + timedelta(days=7)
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
    return dict(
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


def matchups(league, board, events, names, teams, now):
    games = []
    ids = set()
    blocked = {}
    conflicts = 0
    undated = 0
    for g in board["slate"]["games"]:
        # Even an untimed or elapsed board row may signal a schedule conflict.
        board_id = g.get("game_id" if league == "cfb" else "id")
        ko = utc(g["kickoff"]) if g.get("kickoff") else None
        if ko is None or ko <= now:
            if ko is None:
                undated += 1
            if board_id is not None and str(board_id) not in ids:
                blocked[str(board_id)] = (
                    "Board kickoff missing"
                    if ko is None
                    else "Board kickoff already passed"
                )
            continue
        gid = str(g["game_id"]) if league == "cfb" else g["id"]
        check(re.fullmatch("[A-Z0-9_]{1,40}", gid) and gid not in ids)
        ids.add(gid)
        codes = [g[s] for s in SIDES]
        event = events.get(gid)
        # A timed upcoming row takes precedence over an old or undated copy.
        blocked.pop(gid, None)
        if not event and league == "nfl":
            reason = "No weekly NFL listing"
        elif event and not event["resolved"]:
            reason = unresolved_reason(event)
        elif event and event["time"] != ko:
            reason = "Kickoffs differ"
        elif event and event["codes"] != codes:
            reason = "Teams or order differ"
        elif event and event["score"] is not None:
            reason = "Weekly score already present"
        else:
            pair, reason = resolve_pair(codes, names, teams, g)
        if reason:
            blocked[gid] = reason
            conflicts += 1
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
    listings, unresolved = weekly_listings(
        events, ids | blocked.keys(), names, teams, now
    )
    audit = schedule_audit(events, games, ids, now, blocked | unresolved)
    check(audit["matched"] + len(listings) + audit["hidden"] == audit["expected"])
    return games, listings, audit, conflicts, undated


def integrate(base, league, now):
    folder = base / league / "data"
    root = base / "fb-value-board"
    docs = root / "docs"
    if league == "cfb":
        docs = docs / "cfb"
    manifest = read(folder / "season.json")
    season = manifest["season"]
    check(type(season) is int)
    events, names, unresolved = schedules(folder, league, manifest, now)
    epa = read(folder / "epa.json")
    teams = ratings(epa, season, now)
    board = read(docs / "data.json")
    generated = stamp(board["meta"]["generated"])
    check(board["meta"]["season"] == season and generated <= now)
    verified = set()
    checks = {}
    archive = {}
    archive_weeks = ArchiveWeeks()
    evaluation = evaluate(
        league, root, docs, season, events, now, verified, checks, archive,
        archive_weeks=archive_weeks,
    )
    history, pairs = football_history(events, names, teams, verified)
    outcomes = notebook_outcomes(events, names, teams, verified)
    statuses = {}
    report_time = None
    injury_file = folder / "injuries.json"
    if league == "nfl" and injury_file.exists():
        injuries = read(injury_file)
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
    audit["inventory"] = week_inventory(folder, manifest, events, verified, now)
    audit["archiveWeekDifferences"] = archive_weeks.differences()
    audit["archiveDuplicates"] = duplicate_schedules(archive_weeks, events)
    audit["weeklyCount"] = len(events)
    audit["verified"] = len(verified)
    if league == "cfb":
        audit["weeklyKeysV1"] = weekly_key_index(events)
    audit["gaps"] = result_gaps(
        events, verified, checks, now, archive, pairs=pairs, archive_weeks=archive_weeks
    )
    check(len(audit["gaps"]) + len(verified) == evaluation["finals"] + audit["overdue"])
    return dict(
        history=history,
        injuries=statuses,
        reportTime=report_time.isoformat() if report_time else None,
        season=season,
        games=sorted(games, key=lambda g: g["time"]),
        teams=teams,
        generated=generated.isoformat(),
        week=int(epa["throughWeek"]),
        plays=int(epa["playsUsed"]),
        ratedAt=utc(epa["generatedAt"]).isoformat(),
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


def render_review(folder):
    now = datetime.now(timezone.utc)
    snapshot = {l: integrate(folder, l, now) for l in ("nfl", "cfb")}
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
    return season_page(snapshot, now.isoformat())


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
    args = parser.parse_args()
    output = review_path(args.output)
    write_review(output, render_review(args.input))
