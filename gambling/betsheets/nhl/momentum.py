"""MomentumNHL page parser for the current layout (``https://www.renenunez.dev/nhl/games``), producing the frozen V11
external-forecast spec (``run_daily.py --external-spec``). V11 itself is not changed.

The V11 grammar (``pipeline/external.py``) expects an older table layout and finds no games on the page published
since December 2026, which shows one card per game::

    Dec 19, 2026
    Updated Dec 18, 12:00 PM EST
    ...
    Pregame win probability
    BOS 37.8%NJD 62.2%

Only explicit, complementary pregame moneyline probabilities are taken (away first, then home, as the card lists
them). A card without "Pregame win probability" (a final or live probability) is skipped. Nothing is inferred from
expected goals or model prices. The publication time is the page's own "Updated" stamp; V11 refuses any forecast
published at or after puck drop. Research comparison only: MomentumNHL never authorizes or sizes a bet.

    python -m gambling nhl momentum --html momentum.html --date 2026-12-19 --output spec.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from typing import Optional
from zoneinfo import ZoneInfo

SOURCE_URL = "https://www.renenunez.dev/nhl/games"
TEAMS = {"ANA", "BOS", "BUF", "CAR", "CBJ", "CGY", "CHI", "COL", "DAL", "DET", "EDM", "FLA", "LAK", "MIN", "MTL",
         "NJD", "NSH", "NYI", "NYR", "OTT", "PHI", "PIT", "SEA", "SJS", "STL", "TBL", "TOR", "UTA", "VAN", "VGK",
         "WPG", "WSH"}
PROB = re.compile(r"Pregame win probability\s*([A-Z]{2,3})\s+(\d{1,3}(?:\.\d+)?)%\s*([A-Z]{2,3})\s+(\d{1,3}(?:\.\d+)?)%")
UPDATED = re.compile(r"Updated\s+([A-Z][a-z]{2})\s+(\d{1,2}),\s+(\d{1,2}:\d{2})\s*([AP]M)\s*(ET|EST|EDT|PT|PST|PDT)\b")
SLATE = re.compile(r"\b([A-Z][a-z]{2})\s+(\d{1,2}),\s+(20\d\d)\b")


class _Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
        if tag in ("p", "div", "tr", "h1", "h2", "h3", "br", "li", "span"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip = max(0, self.skip - 1)
        if tag in ("p", "div", "tr", "h1", "h2", "h3", "li", "span"):
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def page_text(html: str) -> str:
    p = _Text()
    p.feed(html)
    return re.sub(r"[ \t]+", " ", "".join(p.parts))


def parse(text: str, expected_date: Optional[str] = None) -> dict:
    flat = re.sub(r"\s+", " ", text)
    slate = SLATE.search(flat)
    up = UPDATED.search(flat)
    if not slate or not up:
        raise ValueError("missing slate date or 'Updated' publication time")
    date = datetime.strptime(f"{slate[1]} {slate[2]} {slate[3]}", "%b %d %Y").date().isoformat()
    if expected_date and date != expected_date:
        raise ValueError(f"page is for {date}, not {expected_date}")
    zone = ZoneInfo("America/New_York" if up[5].startswith("E") else "America/Los_Angeles")
    year = int(slate[3]) - (1 if up[1] == "Dec" and slate[1] == "Jan" else 0)
    published = datetime.strptime(f"{year} {up[1]} {up[2]} {up[3]} {up[4]}", "%Y %b %d %I:%M %p").replace(tzinfo=zone)
    rows, seen = [], set()
    for m in PROB.finditer(flat):
        away, pa, home, ph = m[1], float(m[2]) / 100, m[3], float(m[4]) / 100
        if away not in TEAMS or home not in TEAMS or away == home:
            raise ValueError(f"unknown team in {m[0]!r}")
        if abs(pa + ph - 1) > 0.00101:
            raise ValueError(f"non-complementary probabilities in {m[0]!r}")
        if (away, home) in seen:
            raise ValueError(f"duplicate game {away} @ {home}")
        seen.add((away, home))
        rows.append({"away": away, "home": home, "market": "ML", "home_p": round(ph, 6)})
    return {"provider": "MomentumNHL", "slate_date": date,
            "published_utc": published.astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "source_url": SOURCE_URL, "source_kind": "RENDERED_TEXT_UNAUTHENTICATED", "forecasts": rows}


USER_AGENT = "Sports-Betting/1.0 (personal research; pregame comparison only)"
MAX_BYTES = 5_000_000


def fetch(output: Path, *, opener=None, clock=None) -> dict:
    """Owner decision 2026-12-28: automated pregame capture of the games page (one plain GET; robots.txt allows
    ``/nhl/games``). The page is server-rendered, so the raw bytes parse like a saved page. Writes ``games.html``
    (raw response, unchanged) and ``capture.json`` (URL, final URL, HTTP status, retrieval time, SHA-256, size).
    Raises on any failure; the caller records the reason and continues without MomentumNHL."""
    from datetime import timezone
    from urllib.request import Request, urlopen
    opener = opener or urlopen
    clock = clock or (lambda: datetime.now(timezone.utc))
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    retrieved = clock()
    req = Request(SOURCE_URL, headers={"User-Agent": USER_AGENT, "Accept": "text/html"})
    with opener(req, timeout=25) as resp:
        raw = resp.read(MAX_BYTES + 1)
        status = getattr(resp, "status", 200)
        final = getattr(resp, "url", SOURCE_URL)
    if len(raw) > MAX_BYTES:
        raise ValueError("MomentumNHL page too large")
    (output / "games.html").write_bytes(raw)
    receipt = {"source_url": SOURCE_URL, "final_url": final, "http_status": status,
               "retrieved_utc": retrieved.isoformat(), "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
               "user_agent": USER_AGENT, "method": "AUTOMATED_HTTP_GET"}
    (output / "capture.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    if status != 200:
        raise ValueError(f"HTTP {status}")
    return receipt


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m gambling nhl momentum", description=__doc__.split("\n")[0])
    ap.add_argument("--html", required=True, type=Path, help="saved rendered MomentumNHL games page")
    ap.add_argument("--date", required=True, help="slate date the page must show, YYYY-MM-DD")
    ap.add_argument("--output", required=True, type=Path, help="V11 external spec JSON to write (must not exist)")
    a = ap.parse_args(argv)
    raw = a.html.read_bytes()
    spec = parse(page_text(raw.decode("utf-8", "replace")), a.date)
    if a.output.exists():
        raise SystemExit(f"{a.output} exists")
    a.output.write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PARSED" if spec["forecasts"] else "NO_PREGAME_FORECASTS", "games": len(spec["forecasts"]),
                      "slate_date": spec["slate_date"], "published_utc": spec["published_utc"],
                      "raw_sha256": hashlib.sha256(raw).hexdigest()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
