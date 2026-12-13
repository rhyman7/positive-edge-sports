"""Map separate possession-based sources into a local comparison dataset."""

from evaluation import finite
from preflight import utc


def basketball(data, league, now):
    source = data["teams"]
    when = utc(data["generatedAt"])
    if when > now or not (
        len(source) == 30 if league == "nba" else 340 <= len(source) <= 380
    ):
        raise ValueError("Invalid basketball snapshot")
    names, teams, history = {}, {}, {}
    for code, t in source.items():
        off, defense = t["offense"], t["defense"]
        name = t["team"]
        if code != t["abbr"] or name in teams or not isinstance(name, str):
            raise ValueError("Basketball identity mismatch")
        names[code] = name
        row = [
            t["adjNet"],
            None,
            off["ortg"],
            off["adjOrtg"],
            t["pace"],
            off["tovPct"],
            off["efg"],
            defense["drtg"],
            defense["adjDrtg"],
            off["orbPct"],
            defense["drbPct"],
            defense["efg"],
        ]
        if (
            any(not finite(x) or abs(x) > 250 for x in row if x is not None)
            or row[0] is None
            or row[3] is None
            or row[8] is None
            or abs(row[3] - row[8] - row[0]) > 0.101
        ):
            raise ValueError("Invalid efficiencies")
        teams[name] = row
        history[name] = []
        for g in t["games"]:
            if (
                g["date"] <= data["throughDate"]
                and g["opp"] in source
                and all(
                    type(g[k]) is int and 0 <= g[k] <= 250 for k in ("pts", "oppPts")
                )
            ):
                history[name].append(
                    [g["date"], source[g["opp"]]["team"], g["pts"], g["oppPts"]]
                )
    for row in teams.values():
        row[1] = 1 + sum(t[0] > row[0] for t in teams.values())
    rotations = {}
    for code, t in source.items():
        minutes = []
        for p in t["players"]:
            games_played = sorted(
                (
                    r
                    for r in data["gameLogs"].get(p["log"], [])
                    if r["d"] <= data["throughDate"]
                    and finite(r["min"])
                    and r["min"] > 0
                ),
                key=lambda r: r["d"],
            )
            if games_played:
                recent = games_played[-5:]
                minutes.append(
                    [
                        sum(r["min"] for r in games_played),
                        len(games_played),
                        sum(r["min"] for r in recent) / len(recent),
                    ]
                )
        total = sum(r[0] for r in minutes)
        if total:
            primary = sorted(minutes, reverse=True)[:5]
            rotations[names[code]] = [
                100 * sum(r[0] for r in primary) / total,
                sum(r[0] / r[1] for r in primary) / len(primary),
                sum(r[2] for r in primary) / len(primary),
            ]
    # Require schedule time and two agreeing game logs to score personal entries.
    results = {}
    for code, t in source.items():
        for row in t["games"]:
            if row["date"] <= data["throughDate"] and "id" in row:
                results.setdefault(str(row["id"]), []).append(
                    (code, row["opp"], row["pts"], row["oppPts"], row["date"])
                )
    outcomes = {}
    seen_ids = set()
    games = []
    conflicts = 0
    seen = set()
    for g in data["games"]:
        if not g["timeValid"] or not g["start"]:
            conflicts += 1
            continue
        start = utc(g["start"])
        gid = str(g["id"])
        if gid in seen_ids:
            outcomes.pop(gid, None)
            conflicts += 1
            continue
        seen_ids.add(gid)
        if start <= now:
            a, h = g["away"], g["home"]
            x, y = g.get("awayScore"), g.get("homeScore")
            if (
                a in names
                and h in names
                and a != h
                and start < when
                and all(type(v) is int and 0 <= v <= 250 for v in [x, y])
                and len(results.get(gid, [])) == 2
                and (a, h, x, y, g["date"]) in results[gid]
                and (h, a, y, x, g["date"]) in results[gid]
            ):
                outcomes[gid] = [start.isoformat(), names[a], names[h], x, y]
            continue
        if (
            g["away"] not in names
            or g["home"] not in names
            or g["away"] == g["home"]
            or g["id"] in seen
        ):
            conflicts += 1
            continue
        seen.add(g["id"])
        games.append(
            dict(
                id=str(g["id"]),
                time=start.isoformat(),
                away=names[g["away"]],
                home=names[g["home"]],
                neutral=g["neutral"],
                matched=False,
                rest=[g.get("awayRest"), g.get("homeRest")],
            )
        )
    return dict(
        season=data["seasonLabel"],
        games=sorted(games, key=lambda g: g["time"]),
        teams=teams,
        generated=when.isoformat(),
        through=data["throughDate"],
        count=data["gamesCounted"],
        ratedAt=when.isoformat(),
        conflicts=conflicts,
        history=history,
        outcomes=outcomes,
        rotation=rotations,
    )
