"""First predeclared prospective review. All forecast values stay in local memory."""

from collections import Counter, defaultdict
from hashlib import sha256
from math import log
from statistics import mean

from evaluation import (
    archive_status,
    finite,
    missing_score_reason,
    stamp,
    summarize,
)
from preflight import (
    SourceFormatError, overdue, resolved_codes, source_json, utc, valid_weekly_pair,
)

REVISION = "3b362739ef50d66232cc650d01b57ead6c01eb13"
CUTOFF = utc("2026-12-13T14:07:16Z")
DIGEST = {
    "nfl": "3e08af82831945fcbbc345f5b5f36d41d8a9edd275d9f5e596e95cfc780c5348",
    "cfb": "378736e8c1f765b405e8ea191957173a6ffa878eb8914906df485175385e2c0f",
}
EXPECTED = {"nfl": 30, "cfb": 37}


def review(league, original, events, verified, now, checks=None, archive=None):
    generated = stamp(original["meta"]["generated"])
    if generated > CUTOFF or original["meta"]["season"] != 2026:
        raise ValueError("Invalid forward sample clock or season")
    seen = set()
    counts = Counter()
    rows = []
    audit = []
    for g in original["slate"]["games"]:
        start = utc(g["kickoff"])
        if start <= CUTOFF:
            continue
        gid = str(g["game_id"]) if league == "cfb" else g["id"]
        if gid in seen:
            raise ValueError("Duplicate event in original panel")
        seen.add(gid)
        ps = [g["win"].get(k) for k in ("raw", "adj", "market")]
        if not all(finite(x) and 0 <= x <= 1 for x in ps):
            raise ValueError("Invalid frozen probabilities")
        event = events.get(gid)
        evidence = archive_status(archive, gid, start, [g["away"], g["home"]])
        check = checks.get(gid) if checks is not None else None
        outcome = None
        if event and (
            event["time"] != start or event["codes"] != [g["away"], g["home"]]
        ):
            status, reason = "Schedule changed", "Team order or kickoff differs"
        elif start >= now:
            status = "Pending"
            reason = "Awaiting kickoff" if event else "No weekly listing yet"
        elif (
            not event
            or gid not in verified
            or event["score"] is None
            or not start < event["generated"] <= now
        ):
            status = "Unverified"
            if not event:
                reason = "No weekly listing"
            elif event["generated"] > now:
                reason = "Future source timestamp"
            elif event["score"] is None:
                reason = missing_score_reason(event)
            elif event["generated"] <= start:
                reason = "Score timestamp at or before kickoff"
            elif check == "Scores agree":
                raise SourceFormatError("Inconsistent forward verification")
            else:
                reason = check or "Archive entry missing"
        else:
            # An ID alone cannot override a conflicting check or authorize
            # a correction made after the evaluator compared both scores.
            if (
                not valid_weekly_pair(event["score"])
                or not resolved_codes(*event["codes"])
                or (checks is not None and check != "Scores agree")
                or (
                    archive is not None
                    and (evidence != "Score recorded" or archive[gid].confirmed != tuple(event["score"]))
                )
            ):
                raise SourceFormatError("Inconsistent forward verification")
            away, home = event["score"]
            if home == away:
                outcome = "Tie"
                status, reason = "Tie", "Excluded from binary scoring"
            else:
                outcome = "Home win" if home > away else "Away win"
                rows.append((int(home > away), *ps))
                status, reason = "Graded", "Scores agree"
        if status != "Graded":
            counts[status] += 1
        audit.append(
            dict(
                id=gid,
                time=start.isoformat(),
                away=g["away"],
                home=g["home"],
                archive=evidence,
                weeklyAt=event["generated"].isoformat() if event else None,
                overdue=bool(
                    event
                    and status == "Unverified"
                    and event["generated"] <= now
                    and overdue(event, now)
                ),
                outcome=outcome,
                status=status,
                reason=reason,
            )
        )
    if len(rows) + sum(counts.values()) != len(seen):
        raise ValueError("Incomplete disposition count")
    return dict(
        audit=sorted(audit, key=lambda r: r["time"]),
        size=len(seen),
        graded=len(rows),
        counts=dict(counts),
        results=summarize(rows),
        cutoff=CUTOFF.isoformat(),
        generated=generated.isoformat(),
    )


def cohort_applies(season, now):
    return season == 2026 and now >= CUTOFF


def _frozen_snapshot(path, league):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != DIGEST[league]:
        raise ValueError("Frozen snapshot has changed")
    return source_json(raw)


def load_review(path, league, events, verified, now, season, checks=None, archive=None):
    if not cohort_applies(season, now) or not path.is_file():
        return None
    original = _frozen_snapshot(path, league)
    result = review(league, original, events, verified, now, checks, archive)
    if result["size"] != EXPECTED[league]:
        raise ValueError("Incomplete forward sample")
    result["snapshotDigest"] = DIGEST[league]
    return result


def _require_match(condition):
    if not condition:
        raise SourceFormatError("Inconsistent frozen forecast review")


def _check_summary(report, pairs):
    """Reconcile one displayed source independently of the scoring accumulator."""
    _require_match(isinstance(report, dict) and set(report) == {"brier", "loss", "bins"})
    errors, losses = [], []
    groups = defaultdict(list)
    for probability, home_win in pairs:
        _require_match(finite(probability) and 0 <= probability <= 1)
        errors.append((probability - home_win) ** 2)
        actual = probability if home_win else 1 - probability
        losses.append(-log(max(actual, 1e-15)))
        groups[min(4, int(5 * probability))].append((probability, home_win))
    _require_match(finite(report["brier"]) and report["brier"] == mean(errors))
    _require_match(finite(report["loss"]) and report["loss"] == mean(losses))
    bins = report["bins"]
    _require_match(isinstance(bins, list) and len(bins) == len(groups))
    for bucket, row in zip(sorted(groups), bins, strict=True):
        _require_match(isinstance(row, list) and len(row) == 4)
        index, count, prediction, frequency = row
        probabilities, outcomes = zip(*groups[bucket])
        _require_match(type(index) is int and index == bucket)
        _require_match(type(count) is int and count == len(outcomes))
        _require_match(finite(prediction) and prediction == mean(probabilities))
        _require_match(finite(frequency) and frequency == mean(outcomes))


def check_frozen_panel(path, league, data, now):
    """Rebuild the paired sample from the pinned roster and verified weekly index.

    Run after the per-game coverage checks. Never use the panel's grade flags
    to select outcomes or attach probabilities to the rendered audit.
    """
    panel = data["forward"]
    original = _frozen_snapshot(path, league)
    generated = stamp(original["meta"]["generated"])
    _require_match(cohort_applies(data["season"], now) and generated <= CUTOFF)
    _require_match(panel["snapshotDigest"] == DIGEST[league])
    _require_match(panel["cutoff"] == CUTOFF.isoformat())
    _require_match(panel["generated"] == generated.isoformat())
    _require_match(type(panel["size"]) is int and panel["size"] == EXPECTED[league])
    _require_match(isinstance(panel["counts"], dict))
    _require_match(all(type(n) is int and n > 0 for n in panel["counts"].values()))

    audit = {row["id"]: row for row in panel["audit"]}
    weekly = {row[0]: row for row in data["weeklyV1"]}
    _require_match(len(audit) == len(panel["audit"]) == panel["size"])
    _require_match(len(weekly) == len(data["weeklyV1"]))
    paired = []
    for game in original["slate"]["games"]:
        kickoff = utc(game["kickoff"])
        if kickoff <= CUTOFF:
            continue
        gid = str(game["game_id"]) if league == "cfb" else game["id"]
        row = audit.pop(gid, None)
        matchup = [game["away"], game["home"], kickoff.isoformat()]
        _require_match(row is not None and [row["away"], row["home"], row["time"]] == matchup)
        listing = weekly.get(gid)
        if listing is None or listing[2:5] != matchup or not valid_weekly_pair(listing[5]):
            _require_match(row["status"] not in ("Graded", "Tie"))
            continue
        away, home = listing[5]
        if away == home:
            _require_match(row["status"] == "Tie")
            continue
        _require_match(row["status"] == "Graded")
        paired.append((game["win"], int(home > away)))

    _require_match(not audit and type(panel["graded"]) is int and panel["graded"] == len(paired))
    sources = ("raw", "adj", "market") if paired else ()
    results = panel["results"]
    _require_match(isinstance(results, list) and len(results) == len(sources))
    for key, report in zip(sources, results, strict=True):
        _check_summary(report, ((win[key], outcome) for win, outcome in paired))
