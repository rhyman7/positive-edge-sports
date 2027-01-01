"""Read only specific public files at pinned Git commits into temporary storage."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
import os
from datetime import datetime, timezone
from hashlib import sha256
from io import StringIO
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

from evaluation import (
    ArchiveCheckpoint, POINT_FIELDS, archive_changes, flagged_builds, forecast_entry_time, forecast_rows, stamp,
)
from forward import CUTOFF, REVISION
from preflight import (
    SCORE_DELAY, SourceFormatError, WeeklyEvidence, manifest_weeks, source_json, utc, week_file_coverage,
    weekly_event_changes, weekly_move_warnings, weekly_score_rechecks,
)
from season import (
    ARCHIVE_COMPARISONS, OutputPathError, current_football_gaps, football_review, render_review,
    review_path, write_review,
)

BOARD_PATHS = {"nfl": "docs/data.json", "cfb": "docs/cfb/data.json"}

SOURCES = {
    "nfl": "d93f9bc82ee3285f35b589c724460bb55c765dac",
    "cfb": "75d5758282826aba890d88bea0bbbb03f96580ea",
    "fb-value-board": "c73f94d855011cc86e68cbe74a33e025c8942da7",
    "nba": "0357b327770acc68e5e8a08ca353afb886de33f3",
    "cbb": "32989839d02ffc6582a27e528eea684174b1b91b",
}
PATTERNS = {
    "nfl": r"data/(season|weeks/[0-9]{1,2}|epa|injuries)\.json",
    "cfb": r"data/(season|weeks/[0-9]{1,2}|epa)\.json",
    "fb-value-board": r"(docs/(cfb/)?(data|archive/SEASON_w[0-9]{2})\.json|data/forecast_log/(known_bad|(nfl|cfb)_SEASON)\.csv)",
    "nba": r"data/data\.json",
    "cbb": r"data/data\.json",
}


class SourceError(RuntimeError):
    """An upstream read failed. Only emit the repository and operation."""


TRANSIENT = re.compile(
    rb"connection (?:reset|timed out)|could not resolve host|failed to connect|"
    rb"operation timed out|early eof|requested URL returned error: (?:408|500|502|503|504)\b",
    re.IGNORECASE,
)


def git(directory, *args):
    # A partial clone can fetch a missing blob during show. Keep the original
    # commit and path on every attempt. Never echo raw transport diagnostics.
    operation = args[0]
    label = f"{directory.name} Git {operation}"
    for attempt in range(1, 4):
        try:
            return subprocess.check_output(
                ["git", *args],
                cwd=directory,
                timeout=180,
                stderr=subprocess.PIPE,
                env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"},
            )
        except subprocess.TimeoutExpired:
            transient = True
        except subprocess.CalledProcessError as exc:
            transient = bool(TRANSIENT.search(exc.stderr or b""))
        if not transient or operation not in ("fetch", "show") or attempt == 3:
            raise SourceError(
                f"{label} failed on attempt {attempt}. Check source access and connectivity."
            )
        delay = 2 ** (attempt - 1)
        print(f"{label} interrupted. Retrying in {delay}s.", file=sys.stderr)
        time.sleep(delay)


def check_original_exclusions(cache, board, *, revision=REVISION):
    """Reject a refresh that would silently reinstate a known-bad build."""
    path = "data/forecast_log/known_bad.csv"
    raw = git(cache, "show", revision + ":" + path)
    try:
        original = flagged_builds(StringIO(raw.decode("utf-8"), newline=""))
        with (board / path).open(encoding="utf-8", newline="") as stream:
            current = flagged_builds(stream)
    except FileNotFoundError:
        raise SourceFormatError("Missing forecast exclusion file") from None
    except UnicodeDecodeError:
        raise SourceFormatError("Invalid forecast exclusion encoding") from None
    if not original.issubset(current):
        raise SourceFormatError("Missing original forecast exclusion")
    return current - original


def _log_history(stream, cutoff, *, committed, flagged_rows=None):
    """Keep all evidence through the comparison cutoff, including excluded rows."""
    required = {"season", "week", "game_id", "away", "home", "at", "kickoff", "source", *POINT_FIELDS}
    history = defaultdict(Counter)
    for row in forecast_rows(stream, required):
        row["at"] = forecast_entry_time(row["at"], committed)
        week = row.pop("week")
        game = row.pop("game_id")
        if (
            row["season"] != str(CUTOFF.year)
            or not re.fullmatch(r"[0-9]{1,2}", week)
            or game != f'{CUTOFF.year}_{int(week):02d}_{row["away"]}_{row["home"]}'
        ):
            if row["at"] > cutoff:
                raise SourceFormatError("Invalid new forecast identity")
            raise SourceFormatError("Original forecast history changed")
        # Validate new entries now so this revision can serve as the next
        # checkpoint. Compare only the rows covered by the earlier clock.
        if row["at"] > cutoff:
            continue
        if flagged_rows and row["source"] == "live" and row["at"] in flagged_rows:
            # A malformed kickoff can count as a live row but cannot match a freeze.
            try:
                start = utc(row["kickoff"])
            except SourceFormatError:
                start = None
            flagged_rows[row["at"]][game, start, row["away"], row["home"]] += 1
        history[game][tuple(sorted(row.items()))] += 1
    return history


def check_original_logs(cache, board, *, current_time, revision=REVISION, cutoff=CUTOFF, flagged_rows=None):
    """Compare whole game histories without using a renumbering as a scoring join."""
    renumbered = 0
    for league in ("nfl", "cfb"):
        path = f"data/forecast_log/{league}_{CUTOFF.year}.csv"
        raw = git(cache, "show", revision + ":" + path)
        try:
            original = _log_history(
                StringIO(raw.decode("utf-8"), newline=""), cutoff, committed=cutoff,
                flagged_rows=flagged_rows.get(league) if flagged_rows else None,
            )
            with (board / path).open(encoding="utf-8", newline="") as stream:
                current = _log_history(stream, cutoff, committed=current_time)
        except FileNotFoundError:
            raise SourceFormatError("Missing forecast history file") from None
        except UnicodeDecodeError:
            raise SourceFormatError("Invalid forecast history encoding") from None

        for game in original.keys() & current.keys():
            if original[game] != current[game]:
                raise SourceFormatError("Original forecast history changed")
        # A college week correction can replace the key for an entire game.
        # Require a unique counterpart with identical rows and multiplicities.
        removed = Counter(frozenset(original[g].items()) for g in original.keys() - current.keys())
        added = Counter(frozenset(current[g].items()) for g in current.keys() - original.keys())
        if removed != added or (league == "nfl" and removed) or any(n != 1 for n in removed.values()):
            raise SourceFormatError("Original forecast history changed")
        renumbered += len(removed)
    return renumbered


def _commit_time(cache, revision, label):
    raw = git(cache, "show", "-s", "--format=%ct", revision).strip()
    if not re.fullmatch(rb"[0-9]{1,10}", raw):
        raise SourceFormatError(f"Invalid {label} commit time")
    return datetime.fromtimestamp(int(raw), timezone.utc)


def check_week_clocks(folder, league, indexed, committed):
    """Check every indexed file, including empty playoff rounds, before review."""
    if committed > datetime.now(timezone.utc):
        raise SourceFormatError(f"Invalid {league} schedule commit time")
    times = {}
    for number in sorted(indexed):
        raw = (folder / "weeks" / f"{number}.json").read_bytes()
        try:
            generated = utc(source_json(raw)["generatedAt"])
        except (KeyError, TypeError, ValueError):
            raise SourceFormatError(f"Invalid {league} week {number} timestamp or file") from None
        # Git records whole seconds. Retain full precision for freshness and
        # comparisons with kickoff, including the weekly final eligibility test.
        if generated.replace(microsecond=0) > committed:
            raise SourceFormatError(f"{league} week {number} generated after commit")
        times[number] = generated
    return times


def compare_schedule(cache, folder, league, previous, current, committed, manifest, times, *,
                     arrivals=None, score_revisions=None):
    """Check the prior index and compare only canonical weeks from that revision."""
    if not re.fullmatch("[0-9a-f]{40}", previous):
        raise SourceFormatError(f"Invalid previous {league} revision")
    if previous == current:
        return dict(added=0, newer=0, same=len(times), conflicts=[])

    git(cache, "fetch", "-q", "--depth=1", "--filter=blob:none", "origin", previous)
    if git(cache, "rev-parse", "FETCH_HEAD^{commit}").strip() != previous.encode():
        raise SourceFormatError(f"Unexpected previous {league} revision")
    earlier = _commit_time(cache, previous, league + " schedule")
    if earlier > committed:
        raise SourceFormatError(f"Previous {league} schedule commit is newer")
    prior = source_json(git(cache, "show", previous + ":data/season.json"))
    before_season = WeeklyEvidence(league, prior, earlier.replace(microsecond=999999))
    indexed = before_season.indexed
    if prior["season"] != manifest["season"]:
        raise SourceFormatError(f"Different {league} schedule season")
    removed = indexed.keys() - times.keys()
    if removed:
        raise SourceFormatError(f"{league} week {min(removed)} disappeared from the season index")

    newer = 0
    conflicts = []
    identical = []
    after_season = WeeklyEvidence(league, manifest, committed.replace(microsecond=999999))
    if after_season.indexed.keys() != times.keys():
        raise SourceFormatError(f"Incomplete current {league} weekly timestamps")
    for number in sorted(times):
        current_raw = (folder / "weeks" / f"{number}.json").read_bytes()
        latest = source_json(current_raw)
        if utc(latest["generatedAt"]) != times[number]:
            raise SourceFormatError(f"Invalid current {league} week {number}")
        after = after_season.add(number, latest)
        if number not in indexed:
            continue
        raw = git(cache, "show", f"{previous}:data/weeks/{number}.json")
        old = source_json(raw)
        if type(old["week"]) is not int or old["week"] != number:
            raise SourceFormatError(f"Invalid previous {league} week {number}")
        updated = utc(old["generatedAt"])
        if updated.replace(microsecond=0) > earlier:
            raise SourceFormatError(f"Previous {league} week {number} generated after commit")
        if times[number] < updated:
            raise SourceFormatError(f"{league} week {number} generation moved backward")
        # The earlier snapshot must stand on its own. Its scores never enter
        # the new evaluation, even when the current file has lost a final.
        before = before_season.add(number, old)
        if times[number] > updated:
            newer += 1
        elif before != after:
            conflicts.append(number)
        elif after and earlier < committed and raw == current_raw:
            # Equal clocks or equivalent parsed rows alone cannot establish this.
            identical.append(number)
    summary = dict(added=len(times) - len(indexed), newer=newer,
                   same=len(indexed) - newer, conflicts=conflicts)
    if identical:
        summary["identicalFiles"] = dict(previous=earlier.isoformat(), weeks=identical)
    changes = weekly_event_changes(before_season.events, after_season.events,
                                   arrivals=arrivals, score_revisions=score_revisions)
    if changes:
        summary["events"] = changes
    # Keep only the earlier listing and the presence of a score. Neither a
    # provider reference nor the old result belongs in the current review.
    for gid in sorted(before_season.events.keys() - after_season.events.keys()):
        old = before_season.events[gid]
        summary.setdefault("missingListings", []).append(dict(
            id=gid, week=old["week"], away=old["codes"][0], home=old["codes"][1],
            time=old["time"].isoformat() if old["time"] else None, hadScore=old["score"] is not None,
        ))
    # A timed game can disappear from the upcoming window without losing its ID.
    # Keep the earlier time for inspection only, never as a fallback kickoff.
    for gid, new in sorted(after_season.events.items()):
        old = before_season.events.get(gid)
        if not old or old["time"] is None or old["time"] == new["time"]:
            continue
        change = dict(id=gid, previous_week=old["week"], week=new["week"],
                      previous_start=old["time"].isoformat())
        if new["time"] is None:
            summary.setdefault("lostKickoffs", []).append(change)
        else:
            change["current_start"] = new["time"].isoformat()
            summary.setdefault("shiftedKickoffs", []).append(change)
    warnings = weekly_move_warnings(before_season.events, after_season.events)
    if warnings:
        summary["moveWarnings"] = warnings
    rechecks = weekly_score_rechecks(before_season.events, after_season.events)
    if rechecks:
        summary["scoreRechecks"] = rechecks
    return summary


def check_previous_board(cache, board, previous, current, *, current_time):
    """Use the previous commit clock, including quiet minutes after its last entry."""
    if not re.fullmatch("[0-9a-f]{40}", previous):
        raise SourceFormatError("Invalid previous board revision")
    if previous not in (REVISION, current):
        git(cache, "fetch", "-q", "--depth=1", "--filter=blob:none", "origin", previous)
        if git(cache, "rev-parse", "FETCH_HEAD^{commit}").strip() != previous.encode():
            raise SourceFormatError("Unexpected previous board revision")
    cutoff = _commit_time(cache, previous, "board")
    if not CUTOFF <= cutoff <= current_time:
        raise SourceFormatError("Invalid previous board time")
    try:
        added = check_original_exclusions(cache, board, revision=previous)
        # Match flags against the earlier log only. Current appends and
        # reconstructed rows cannot establish exposure in the earlier review.
        flagged_rows = defaultdict(dict)
        for league, minute in added:
            flagged_rows[league][minute] = Counter()
        moved = check_original_logs(cache, board, current_time=current_time, revision=previous,
                                    cutoff=cutoff, flagged_rows=flagged_rows)
    except SourceFormatError as exc:
        raise SourceFormatError(f"Cannot verify previous board. {exc}") from None
    print(f"Forecast history checked through {cutoff.isoformat()} | previous board {previous} | "
          f"CFB week-only ID changes {moved}", flush=True)
    # Keep match keys in memory only until the archive comparison.
    return cutoff, flagged_rows


def changed_archive_weeks(cache, board, previous, current, previous_time, current_time=None, *,
                          archive_additions=None, flagged_rows=None, archive_pending=None):
    """Read earlier blobs only for changed, approved football archive paths."""
    diff = git(cache, "diff-tree", "-r", "--no-commit-id", "--no-renames", "--name-status",
               "-z", previous, current, "--", "docs/archive", "docs/cfb/archive")
    fields = diff.split(b"\0")
    if fields.pop() or len(fields) % 2:
        raise SourceFormatError("Invalid archive comparison")
    changes = {name: {"nfl": [], "cfb": []} for name in ARCHIVE_COMPARISONS}
    pattern = PATTERNS["fb-value-board"].replace("SEASON", str(CUTOFF.year))
    checkpoints = {
        league: ArchiveCheckpoint(league, CUTOFF.year, previous_time,
                                  flagged_rows=(flagged_rows or {}).get(league))
        for league in BOARD_PATHS
    }
    changed = set()
    candidates = {league: {} for league in BOARD_PATHS}
    pending = {league: {} for league in BOARD_PATHS}
    compare_pending = archive_pending is not None and current_time is not None and previous_time < current_time
    for status, name in zip(fields[::2], fields[1::2]):
        path = os.fsdecode(name)
        if "/archive/" not in path or not re.fullmatch(pattern, path):
            continue
        if status not in (b"A", b"M", b"D", b"T"):
            raise SourceFormatError("Invalid archive comparison")
        league = "cfb" if path.startswith("docs/cfb/") else "nfl"
        changed.add(path)
        week = int(Path(path).stem[-2:])
        old = None if status == b"A" else git(cache, "show", previous + ":" + path)
        new = None if status == b"D" else (board / path).read_bytes()
        try:
            added = []
            unscored = []
            summaries = archive_changes(old, new, league, CUTOFF.year, previous_time,
                                        current_time=current_time, checkpoint=checkpoints[league],
                                        added_matchups=added, pending_matchups=unscored if compare_pending else None)
            for event, kickoff, away, home in unscored:
                if current_time - kickoff >= SCORE_DELAY:
                    pending[league][event] = (week, kickoff, away, home)
            if added:
                candidates[league][week] = added
        except (KeyError, TypeError, ValueError, AttributeError):
            raise SourceFormatError(f"Cannot compare {league.upper()} archive week {week}") from None
        for category, counts in summaries.items():
            if any(counts.values()):
                changes.setdefault(category, {"nfl": [], "cfb": []})[league].append(dict(week=week, **counts))
    # Unchanged weeks also existed at the earlier commit. Reuse the selected
    # local bytes and include them in duplicate detection without another fetch.
    for league, checkpoint in checkpoints.items():
        folder = board / Path(BOARD_PATHS[league]).parent / "archive"
        unchanged_weeks = []
        for file in sorted(folder.glob(f"{CUTOFF.year}_w*.json")):
            path = file.relative_to(board).as_posix()
            if path in changed or not re.fullmatch(pattern, path):
                continue
            try:
                coverage = checkpoint.unchanged(file.read_bytes(), current_time)
                unchanged_weeks.append(int(file.stem[-2:]))
                if coverage:
                    rows = changes.setdefault("archiveKickoffs", {"nfl": [], "cfb": []})[league]
                    rows.append(dict(week=int(file.stem[-2:]), **coverage))
            except (KeyError, TypeError, ValueError, AttributeError):
                week = int(file.stem[-2:])
                raise SourceFormatError(f"Cannot compare {league.upper()} archive week {week}") from None
        checkpoint.verify()
        # A duplicate in an unchanged or deleted file also disqualifies a match.
        unique = {k: v for k, v in pending[league].items() if checkpoint.unique_event(k)}
        if unique:
            archive_pending[league] = (previous_time, current_time, unique)
        if checkpoint.flagged_rows:
            changes.setdefault("newExclusions", {})[league] = checkpoint.exclusion_summary()
        if unchanged_weeks and current_time is not None and previous_time < current_time:
            changes.setdefault("sameArchiveFiles", {})[league] = dict(
                previous=previous_time.isoformat(), weeks=unchanged_weeks,
            )
        if "archiveKickoffs" in changes:
            changes["archiveKickoffs"][league].sort(key=lambda row: row["week"])
    if archive_additions is not None:
        archive_additions.update(candidates)
    return changes


def check_board_clocks(tmp, current_time, previous_time=None):
    """Check each league independently using only the already selected files."""
    for league, path in BOARD_PATHS.items():
        name = league + ".json"
        snapshots = [("original", tmp / "forward" / name, CUTOFF)]
        if previous_time is not None:
            snapshots.append(("previous", tmp / "previous-board" / name, previous_time))
        snapshots.append(("current", tmp / "fb-value-board" / path, current_time))

        earlier = None
        for label, file, committed in snapshots:
            try:
                meta = source_json(file.read_bytes())["meta"]
                if type(meta["season"]) is not int or meta["season"] != CUTOFF.year:
                    raise ValueError
                generated = stamp(meta["generated"])
            except (FileNotFoundError, KeyError, TypeError, ValueError):
                raise SourceFormatError(f"Invalid {league.upper()} {label} board metadata") from None
            if generated > committed:
                raise SourceFormatError(f"{league.upper()} {label} board generated after commit")
            if earlier is not None and generated < earlier:
                raise SourceFormatError(f"{league.upper()} board generation moved backward at {label} revision")
            earlier = generated


def collect(tmp, pinned, *, football_only=False, since_board=None, since_schedules=None,
            arrivals=None, archive_additions=None, score_revisions=None, archive_pending=None):
    since_schedules = since_schedules or {}
    if since_schedules.keys() - BOARD_PATHS.keys():
        raise SourceFormatError("Invalid schedule league")
    if pinned and (since_board is not None or since_schedules):
        raise SourceFormatError("Cannot compare a pinned review")
    refs = {}
    football_files = {}
    week_names = {}
    for repo, revision in SOURCES.items():
        if football_only and repo not in ("nfl", "cfb", "fb-value-board"):
            continue
        cache = tmp / "objects" / repo
        cache.mkdir(parents=True)
        git(cache, "init", "-q")
        git(cache, "remote", "add", "origin", f"https://github.com/rhyman7/{repo}.git")
        git(
            cache,
            "fetch",
            "-q",
            "--depth=1",
            "--filter=blob:none",
            "origin",
            revision if pinned else "HEAD",
        )
        sha = git(cache, "rev-parse", "FETCH_HEAD").decode().strip()
        if not re.fullmatch("[0-9a-f]{40}", sha) or (pinned and sha != revision):
            raise ValueError("Source revision mismatch")
        refs[repo] = sha
        pattern = PATTERNS[repo]
        if repo == "fb-value-board":
            manifest = source_json((tmp / "nfl/data/season.json").read_bytes())
            pattern = pattern.replace("SEASON", str(int(manifest["season"])))
        paths = git(cache, "ls-tree", "-r", "--name-only", sha).decode().splitlines()
        selected = [p for p in paths if re.fullmatch(pattern, p)]
        if not selected:
            raise ValueError("No matching data")

        def materialize(path):
            target = tmp / repo / path
            target.parent.mkdir(parents=True, exist_ok=True)
            raw = git(cache, "show", sha + ":" + path)
            target.write_bytes(raw)
            return target.relative_to(tmp).as_posix(), sha256(raw).hexdigest()

        if repo in ("nfl", "cfb"):
            # Keep unlisted names for coverage, but never request their blobs.
            index = "data/season.json"
            if index not in selected:
                raise SourceFormatError("Missing football season index")
            name, digest = materialize(index)
            football_files[name] = digest
            schedule = source_json((tmp / repo / index).read_bytes())
            indexed = manifest_weeks(repo.upper(), schedule)
            files = {Path(p).stem for p in selected if p.startswith("data/weeks/")}
            week_file_coverage(indexed, files)
            week_names[repo] = files
            refs.setdefault("weekFiles", {})[repo] = sorted(files)
            allowed = {f"data/weeks/{n}.json" for n in indexed}
            selected = [p for p in selected if not p.startswith("data/weeks/") or p in allowed]
            remaining = [p for p in selected if p != index]
        else:
            remaining = selected
        with ThreadPoolExecutor(max_workers=4) as pool:
            saved = dict(pool.map(materialize, remaining))
            if repo in ("nfl", "cfb", "fb-value-board"):
                football_files.update(saved)
        if repo in ("nfl", "cfb"):
            committed = _commit_time(cache, sha, repo.upper() + " schedule")
            folder = tmp / repo / "data"
            times = check_week_clocks(folder, repo.upper(), indexed, committed)
            refs.setdefault("scheduleCommittedAt", {})[repo] = committed.isoformat()
            if repo in since_schedules:
                candidates, edits = {}, {}
                summary = compare_schedule(cache, folder, repo.upper(), since_schedules[repo],
                                           sha, committed, schedule, times, arrivals=candidates, score_revisions=edits)
                if score_revisions is not None:
                    score_revisions[repo] = edits
                if arrivals is not None:
                    arrivals[repo] = candidates
                refs.setdefault("scheduleComparisons", {})[repo] = dict(summary, previous=since_schedules[repo][:10])
        if repo == "fb-value-board":
            board_commit = _commit_time(cache, sha, "board")
            refs["boardCommittedAt"] = board_commit.isoformat()
        if repo == "fb-value-board" and not pinned:
            if sha != REVISION:
                git(
                    cache,
                    "fetch",
                    "-q",
                    "--depth=1",
                    "--filter=blob:none",
                    "origin",
                    REVISION,
                )
            current_time = previous_time = None
            if manifest["season"] == CUTOFF.year:
                current_time = board_commit
                if not CUTOFF <= current_time <= datetime.now(timezone.utc):
                    raise SourceFormatError("Invalid current board time")
                check_original_exclusions(cache, tmp / repo)
                renumbered = check_original_logs(cache, tmp / repo, current_time=current_time)
                if renumbered:
                    print(f"CFB forecast history | week-only ID changes {renumbered}", flush=True)
                if since_board is not None:
                    previous_time, flagged_rows = check_previous_board(
                        cache, tmp / repo, since_board, sha, current_time=current_time
                    )
            elif since_board is not None:
                raise SourceFormatError("Unsupported previous board season")
            snapshots = {"forward": REVISION}
            if since_board is not None and since_board != sha:
                snapshots["previous-board"] = since_board
                refs.update(changed_archive_weeks(cache, tmp / repo, since_board, sha, previous_time,
                                                  current_time, archive_additions=archive_additions,
                                                  flagged_rows=flagged_rows, archive_pending=archive_pending))
            for folder, ref in snapshots.items():
                target = tmp / folder
                target.mkdir()
                for league, path in BOARD_PATHS.items():
                    raw = git(cache, "show", ref + ":" + path)
                    file = target / (league + ".json")
                    file.write_bytes(raw)
                    football_files[file.relative_to(tmp).as_posix()] = sha256(raw).hexdigest()
            if current_time is not None:
                check_board_clocks(tmp, current_time, previous_time if "previous-board" in snapshots else None)
        displayed = sha if repo in ("nfl", "cfb", "fb-value-board") and not pinned else sha[:10]
        print(repo, len(selected), "input files", displayed, flush=True)
    if "fb-value-board" in refs:
        refs["footballFiles"] = football_files
    (tmp / "revisions.json").write_text(json.dumps(refs))
    return week_names


def check_football(pinned, *, fail_on_gaps=False, since_board=None, since_schedules=None):
    with tempfile.TemporaryDirectory() as folder:
        inputs = Path(folder)
        comparison = dict(arrivals={}, score_revisions={}) if since_schedules else {}
        if since_board:
            comparison.update(archive_additions={}, archive_pending={})
        week_names = collect(inputs, pinned, football_only=True, since_board=since_board,
                             since_schedules=since_schedules, **comparison)
        snapshot, now, lines = football_review(inputs, require_forward=not pinned, week_names=week_names,
                                              **comparison)
    alerts = []
    if fail_on_gaps:
        for league in ("nfl", "cfb"):
            gaps = current_football_gaps(snapshot[league], now)
            if gaps:
                detail = " | ".join(f"{label} {count}" for label, count in gaps.items())
                alerts.append(f"{league.upper()} attention | {detail}")
    label = "Pinned football coverage" if pinned else "Football coverage"
    print(f"{label} at {now.isoformat()}")
    print(*lines, sep="\n")
    if alerts:
        print(*alerts, sep="\n")
        sys.exit(3)


def run_refresh(output, pinned, *, coverage=False, football_only=False, since_board=None, since_schedules=None):
    output = review_path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        inputs = Path(folder)
        comparison = dict(arrivals={}, score_revisions={}) if since_schedules else {}
        if since_board:
            comparison.update(archive_additions={}, archive_pending={})
        week_names = collect(inputs, pinned, football_only=football_only, since_board=since_board,
                             since_schedules=since_schedules, **comparison)
        lines = []
        html = render_review(
            inputs, coverage=lines if coverage else None, require_forward=not pinned,
            week_names=week_names, **comparison,
        )
    write_review(output, html)
    if lines:
        print(*lines, sep="\n")
    return output


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--pinned", action="store_true", help="Use the reviewed commits"
    )
    parser.add_argument(
        "--since-board", metavar="SHA",
        help="Check 2026 forecasts, archive scores, board times and missing schedule IDs against a previous full board commit ID",
    )
    for league in BOARD_PATHS:
        parser.add_argument(
            "--since-" + league, metavar="SHA",
            help=f"Check weekly files against an earlier {league.upper()} schedule commit",
        )
    parser.add_argument("--output", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--football-only", action="store_true", help="Save a review with NFL and CFB only"
    )
    mode.add_argument(
        "--check-football", action="store_true",
        help="Print NFL and CFB coverage without building or saving a page",
    )
    parser.add_argument(
        "--fail-on-gaps", action="store_true",
        help="Exit 3 for current schedule or result gaps with --check-football",
    )
    parser.add_argument(
        "--coverage", action="store_true",
        help="Print schedule coverage, result gaps and frozen cohort counts after saving",
    )
    args = parser.parse_args(argv)
    checkpoints = {}
    for source in ("board", *BOARD_PATHS):
        revision = getattr(args, "since_" + source)
        if revision is None:
            continue
        if args.pinned or not re.fullmatch("[0-9a-f]{40}", revision):
            parser.error(f"--since-{source} requires a full lowercase commit ID without --pinned")
        if source != "board":
            checkpoints[source] = revision
    if args.fail_on_gaps and (not args.check_football or args.pinned):
        parser.error("--fail-on-gaps requires --check-football without --pinned")
    if args.check_football and args.output is not None:
        parser.error("--check-football cannot be used with --output")
    try:
        if args.check_football:
            check_football(args.pinned, fail_on_gaps=args.fail_on_gaps, since_board=args.since_board,
                           since_schedules=checkpoints)
            return
        prefix = "Positive-Edge-Football" if args.football_only else "Positive-Edge"
        name = datetime.now(timezone.utc).strftime(prefix + "-%Y%m%d-%H%M%S.html")
        output = run_refresh(
            args.output or Path.home() / "PositiveEdge" / name, args.pinned,
            coverage=args.coverage, football_only=args.football_only, since_board=args.since_board,
            since_schedules=checkpoints,
        )
    except SourceFormatError as exc:
        sys.exit(f"Refresh rejected. {exc}. Check the source revision and try again.")
    except (SourceError, OutputPathError) as exc:
        sys.exit(str(exc))
    except FileExistsError:
        sys.exit("Output unavailable. Choose a new filename.")
    except OSError:
        sys.exit(
            "Refresh failed. Check Git, input files, disk space and destination permissions."
        )
    except (
        ValueError,
        KeyError,
        TypeError,
        IndexError,
        AttributeError,
        ArithmeticError,
    ):
        sys.exit("Refresh rejected. Check the source data and schedule coverage.")
    print("Private review saved to", output)


if __name__ == "__main__":
    main()
