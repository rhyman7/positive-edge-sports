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
        if college:
            if not gid.isdigit() or game["week"] != number or type(game["timeTbd"]) != bool:
                raise ValueError("Invalid college game")
            keys = [game[x]["key"] for x in ("away","home")]
            sides = [game[x]["name"] for x in ("away","home")]
            if any(k is None or k == "" for k in keys):
                unresolved += 1
            elif keys[0] == keys[1] or any(not isinstance(k,str) or not k.strip() for k in keys):
                raise ValueError("Invalid college keys")
        else:
            if (week["schedule"]["week"] != number or
                    not re.fullmatch(f'{week["season"]}_{number:02d}_[A-Z]+_[A-Z]+',gid)):
                raise ValueError("Invalid NFL game")
            sides = [game["away"],game["home"]]
        if any(not isinstance(s,str) or not s.strip() for s in sides) or sides[0]==sides[1]:
            raise ValueError("Invalid pairing")
        if college and game["timeTbd"]:
            pending += 1
        else:
            utc(game["start"])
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
