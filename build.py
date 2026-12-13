"""Compile the fixed postseason archive into a portable, offline page."""

import base64
import csv
import hashlib
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent


def rows(path, columns):
    with path.open(encoding="utf8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != columns.split():
            raise ValueError("Unexpected schema")
        for row in reader:
            if None in row or not all(row.values()):
                raise ValueError("Missing or extra fields")
            yield row


def archive(folder=ROOT / "data"):
    teams, games = {}, {}
    for row in rows(folder / "teams.csv", "league id name"):
        key = row["id"]
        if (
            key in teams
            or not re.fullmatch("[A-Z]{2,5}", key)
            or not re.fullmatch("[A-Za-z ]{2,32}", row["name"])
        ):
            raise ValueError("Invalid team")
        teams[key] = row

    for g in rows(folder / "playoffs-v1.csv", "id date round a b pa pb"):
        key = g["id"]
        league = g["league"] = key[:3]
        if key in games or not re.fullmatch("(NFL|CFB)[0-9]{2}", key):
            raise ValueError("Invalid or duplicate event")
        if g["a"] == g["b"] or any(
            teams.get(g[x], {}).get("league") != league for x in "ab"
        ):
            raise ValueError("Team assignment")
        d = date.fromisoformat(g["date"])
        if d.isoformat() != g["date"] or not date(2024, 12, 20) <= d <= date(
            2025, 2, 9
        ):
            raise ValueError("Outside archive")
        for field in ("round", "pa", "pb"):
            g[field] = int(g[field])
        if (
            g["round"] not in range(1, 5)
            or g["pa"] == g["pb"]
            or not 0 <= min(g["pa"], g["pb"]) <= max(g["pa"], g["pb"]) <= 150
        ):
            raise ValueError("Invalid playoff result")
        games[key] = g

    for league, first in [("NFL", 6), ("CFB", 4)]:
        previous, used, end = set(), set(), ""
        for stage, count in enumerate([first, 4, 2, 1], 1):
            slate = [
                g
                for g in games.values()
                if g["league"] == league and g["round"] == stage
            ]
            entrants = {g[x] for g in slate for x in "ab"}
            if (
                len(slate) != count
                or len(entrants) != 2 * count
                or entrants & used != previous
                or min(g["date"] for g in slate) <= end
            ):
                raise ValueError("Incomplete or inconsistent bracket")
            end = max(g["date"] for g in slate)
            used |= entrants
            previous = {g["a" if g["pa"] > g["pb"] else "b"] for g in slate}
        if used != {t for t in teams if teams[t]["league"] == league}:
            raise ValueError("Roster mismatch")
    return dict(
        version=1,
        season=2024,
        verified="2026-12-13",
        teams=teams,
        games=sorted(games.values(), key=lambda g: (g["date"], g["id"])),
    )


def render():
    def read(name):
        return (ROOT / "web" / name).read_text(encoding="utf8")

    js = (
        "const archive="
        + json.dumps(archive(), separators=(",", ":"))
        + ";\n"
        + read("probability.js")
        + "\n"
        + read("app.js")
    )
    digest = base64.b64encode(hashlib.sha256(js.encode()).digest()).decode()
    return (
        read("page.html")
        .replace("@HASH@", digest)
        .replace("@LOGO@", read("wordmark.svg"))
        .replace("@STYLE@", read("style.css"))
        .replace("@SCRIPT@", js)
    )


def season_page(snapshot, built):
    """Embed only normalized research fields and aggregate validation results."""

    def read(name):
        return (ROOT / "web" / name).read_text(encoding="utf8")

    payload = json.dumps(
        {"leagues": snapshot, "built": built}, allow_nan=False, separators=(",", ":")
    ).replace("<", r"\u003c")
    js = (
        "const data="
        + payload
        + ";\n"
        + read("probability.js")
        + "\n"
        + read("notebook.js")
        + "\n"
        + read("weekly.js")
        + "\n"
        + read("season.js")
    )
    digest = base64.b64encode(hashlib.sha256(js.encode()).digest()).decode()
    return (
        read("season.html")
        .replace("@HASH@", digest)
        .replace("@LOGO@", read("wordmark.svg"))
        .replace("@STYLE@", read("style.css") + read("season.css"))
        .replace("@SCRIPT@", js)
    )


if __name__ == "__main__":
    (ROOT / "index.html").write_bytes(render().encode())
