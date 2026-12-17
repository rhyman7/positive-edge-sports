"""Check a local weekly feed against its manifest. Never emit provider records."""
import json
import re
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path


def utc(value):
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        raise ValueError("Missing UTC offset")
    return dt.astimezone(timezone.utc)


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
    return utc(game["start"])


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


def inspect(league, manifest, week, now):
    if league not in ("NFL","CFB") or manifest["season"] != week["season"]:
        raise ValueError("League or season mismatch")
    number = week["week"]
    entry, = [x for x in manifest["weeks"] if x["week"] == number]
    generated = utc(week["generatedAt"])
    if generated > now:
        raise ValueError("Future timestamp")
    college = league == "CFB"
    slate = week["weekGames"] if college else week["schedule"]["games"]
    seen = set()
    pending = unresolved = 0
    for game in slate:
        gid = game["id"]
        if not isinstance(gid,str) or gid in seen:
            raise ValueError("Invalid event key")
        seen.add(gid)
        placeholders = 0
        if college:
            if not gid.isdigit() or game["week"] != number:
                raise ValueError("Invalid college game")
            placeholders = pending_opponents(game)
            keys = [game[x]["key"] for x in ("away","home")]
            sides = [game[x]["name"] for x in ("away","home")]
            present = [k for k in keys if k is not None and k != ""]
            if any(not isinstance(k, str) or not k.strip() for k in present):
                raise ValueError("Invalid college keys")
            if len(present) < 2:
                unresolved += 1
            elif keys[0] == keys[1]:
                raise ValueError("Invalid college keys")
        else:
            if (week["schedule"]["week"] != number or
                    not re.fullmatch(f'{week["season"]}_{number:02d}_[A-Z]+_[A-Z]+',gid)):
                raise ValueError("Invalid NFL game")
            sides = [game["away"],game["home"]]
        if any(not isinstance(s, str) or not s.strip() for s in sides) or (
            sides[0] == sides[1] and placeholders != 2
        ):
            raise ValueError("Invalid pairing")
        if weekly_kickoff(game, college) is None:
            pending += 1
    if not seen or len(seen) != entry["games"] or (college and set(entry["ids"]) != seen):
        raise ValueError("Incomplete schedule")
    return {"unresolved_pairings":unresolved, "events":len(seen), "unconfirmed":pending,
            "older_than_24h":now-generated > timedelta(days=1)}


if __name__ == "__main__":
    try:
        _, league, manifest, week = sys.argv
        report = inspect(league,json.loads(Path(manifest).read_bytes()),
                      json.loads(Path(week).read_bytes()),datetime.now(timezone.utc))
        print(report)
        if report["unresolved_pairings"] or report["unconfirmed"] or report["older_than_24h"]:
            sys.exit("Review required. Not current or incomplete.")
    except (KeyError,TypeError,ValueError,OSError,OverflowError,AttributeError):
        sys.exit("Rejected weekly input. Check file, schema, identity, coverage and time.")
