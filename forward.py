"""First predeclared prospective review. All forecast values stay in local memory."""

from collections import Counter
from hashlib import sha256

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


def load_review(path, league, events, verified, now, season, checks=None, archive=None):
    if not cohort_applies(season, now) or not path.is_file():
        return None
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != DIGEST[league]:
        raise ValueError("Frozen snapshot has changed")
    result = review(league, source_json(raw), events, verified, now, checks, archive)
    if result["size"] != EXPECTED[league]:
        raise ValueError("Incomplete forward sample")
    result["snapshotDigest"] = DIGEST[league]
    return result
