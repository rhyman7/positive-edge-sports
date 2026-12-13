"""Create an isolated Cloudflare Pages review directory. No network or deployment."""

import argparse
import base64
import hashlib
from pathlib import Path
import re
import shutil
import tempfile

from build import ROOT, render

FILES = {"index.html", "_headers", "404.html", "robots.txt"}


def assets():
    html = render()
    if html.encode() != (ROOT / "index.html").read_bytes():
        raise ValueError("Rebuild and review the archive before packaging")
    if any(
        x in html
        for x in (
            "const data=",
            "pes-research-v2",
            "forecast_log",
            "away_qb",
            "book_lines",
        )
    ):
        raise ValueError("Unexpected season fields in archive")
    scripts = re.findall(r"<script>(.*?)</script>", html, re.S)
    if len(scripts) != 1 or html.count("<script") != 1:
        raise ValueError("Unexpected script inventory")
    digest = base64.b64encode(hashlib.sha256(scripts[0].encode()).digest()).decode()
    if f"'sha256-{digest}'" not in html:
        raise ValueError("Archive CSP mismatch")
    policy = (
        f"default-src 'none'; script-src 'sha256-{digest}'; style-src 'unsafe-inline'; "
        "frame-ancestors 'none'; base-uri 'none'; form-action 'none'; connect-src 'none'"
    )
    headers = f"""/*
  Content-Security-Policy: {policy}
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: no-referrer
  X-Robots-Tag: noindex, nofollow
  Cache-Control: no-cache
"""
    return {
        "index.html": html,
        "_headers": headers,
        "robots.txt": "User-agent: *\nDisallow: /\n",
        "404.html": (
            '<!doctype html><html lang="en"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            "<title>Page not found · Positive Edge Sports</title>"
            '<main><h1>Page not found</h1><a href="/">Open the playoff archive</a></main></html>'
        ),
    }


def package(destination):
    if destination.is_symlink() or destination.exists():
        raise FileExistsError("Use a new output folder to avoid mixing files")
    contents = assets()
    if set(contents) != FILES:
        raise ValueError("Unexpected output set")
    destination.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(dir=destination.parent))
    try:
        for filename, text in contents.items():
            (staging / filename).write_bytes(text.encode())
        staging.rename(destination)
    finally:
        if staging.exists():
            shutil.rmtree(staging)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "destination", nargs="?", type=Path, default=ROOT / "dist" / "pages"
    )
    package(parser.parse_args().destination)
