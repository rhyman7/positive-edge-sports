"""Read only specific public files at pinned Git commits into temporary storage."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from build import ROOT
from forward import REVISION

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


def git(directory, *args):
    return subprocess.check_output(
        ["git", *args],
        cwd=directory,
        timeout=180,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
    )


def collect(tmp, pinned):
    refs = {}
    for repo, revision in SOURCES.items():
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
        if pinned and sha != revision:
            raise ValueError("Source revision mismatch")
        refs[repo] = sha
        pattern = PATTERNS[repo]
        if repo == "fb-value-board":
            manifest = json.loads((tmp / "nfl/data/season.json").read_bytes())
            pattern = pattern.replace("SEASON", str(int(manifest["season"])))
        paths = git(cache, "ls-tree", "-r", "--name-only", sha).decode().splitlines()
        selected = [p for p in paths if re.fullmatch(pattern, p)]
        if not selected:
            raise ValueError("No matching data")

        def materialize(path):
            target = tmp / repo / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(git(cache, "show", sha + ":" + path))

        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(materialize, selected))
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
            frozen = tmp / "forward"
            frozen.mkdir()
            for league, path in (
                ("nfl", "docs/data.json"),
                ("cfb", "docs/cfb/data.json"),
            ):
                (frozen / (league + ".json")).write_bytes(
                    git(cache, "show", REVISION + ":" + path)
                )
        print(repo, len(selected), "input files", sha[:10], flush=True)
    (tmp / "revisions.json").write_text(json.dumps(refs))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--pinned", action="store_true", help="Use the reviewed commits"
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    name = datetime.now(timezone.utc).strftime("Positive-Edge-%Y%m%d-%H%M%S.html")
    output = (args.output or Path.home() / "PositiveEdge" / name).resolve()
    if (
        output.exists()
        or output.is_relative_to(ROOT.resolve())
        or output.suffix != ".html"
    ):
        parser.error("Choose a new HTML path outside the repository")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        collect(Path(folder), args.pinned)
        subprocess.run(
            [sys.executable, str(ROOT / "season.py"), folder, str(output)], check=True
        )
    print("Private review saved to", output)
