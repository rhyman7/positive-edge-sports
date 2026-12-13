"""First predeclared prospective review. All forecast values stay in local memory."""

from collections import Counter
from hashlib import sha256
import json

from evaluation import finite, stamp, summarize
from preflight import utc

REVISION = "3b362739ef50d66232cc650d01b57ead6c01eb13"
CUTOFF = utc("2026-12-13T14:07:16Z")
DIGEST = {
    "nfl": "3e08af82831945fcbbc345f5b5f36d41d8a9edd275d9f5e596e95cfc780c5348",
    "cfb": "378736e8c1f765b405e8ea191957173a6ffa878eb8914906df485175385e2c0f",
}
EXPECTED = {"nfl": 30, "cfb": 37}


def review(league, original, events, verified, now):
    generated = stamp(original["meta"]["generated"])
    if generated > CUTOFF or original["meta"]["season"] != 2026:
        raise ValueError("Invalid forward sample clock or season")
    seen = set()
    counts = Counter()
    rows = []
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
        if event and (
            event["time"] != start or event["codes"] != [g["away"], g["home"]]
        ):
            counts["Schedule changed"] += 1
        elif start >= now:
            counts["Pending"] += 1
        elif (
            not event
            or gid not in verified
            or event["score"] is None
            or event["generated"] > now
        ):
            counts["Unverified"] += 1
        else:
            away, home = event["score"]
            if home == away:
                counts["Tie"] += 1
            else:
                rows.append((int(home > away), *ps))
    return dict(
        size=len(seen),
        graded=len(rows),
        counts=dict(counts),
        results=summarize(rows),
        cutoff=CUTOFF.isoformat(),
        generated=generated.isoformat(),
    )


def load_review(path, league, events, verified, now, season):
    if season != 2026 or not path.is_file() or now < CUTOFF:
        return None
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != DIGEST[league]:
        raise ValueError("Frozen snapshot has changed")
    result = review(league, json.loads(raw), events, verified, now)
    if result["size"] != EXPECTED[league]:
        raise ValueError("Incomplete forward sample")
    return result
