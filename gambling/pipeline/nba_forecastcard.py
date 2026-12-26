"""The Forecast Card (theforecastcard.com) NBA pregame capture -> external moneyline EV comparison (comparison
only). Separately named and separately scored from Dunks & Threes (D&T): nothing here writes to, reads, or
relabels any ``Dunks & Threes *`` field. Berg's decision (2026-12-25, docs/reconciliation): use Forecast Card
for the live pregame external baseline; keep D&T wired for postgame/retrospective analysis only.

Nothing here changes a model probability, tier, authorization or Kelly value: the only fields written are
``Forecast Card EV`` and ``Forecast Card Status`` on full-market rows.

Source facts verified 2026-12-26 (live page, ``https://theforecastcard.com/nba/YYYY-MM-DD``, no login/subscription
required; the page answers a plain HTTP GET with status 200 -- unlike D&T, which 403s scripted clients):

- Each game is one ``div.game-card.game-card--sheet`` with ``id="g-<espn_game_id>"`` (a 0-padded ESPN NBA game id)
  and a ``data-search`` attribute whose LAST TWO space-separated tokens are the away and home abbreviations in
  that order (lowercase), e.g. ``"...por was"`` for a Portland-at-Washington game. Team-row order inside the
  card is by favorite/underdog, NOT by away/home, so ``data-search`` is the only reliable home/away signal.
- A pregame card's ``time.card-kickoff`` carries ``data-kickoff`` (ISO UTC) and no ``card-kickoff--started``
  class or ``data-final`` attribute; each team's ``div.team-row`` has a ``span.team-winprob`` (e.g. ``"66.9%"``)
  and a ``span.team-name`` whose ``title`` attribute is the team nickname (e.g. ``"Trail Blazers"``) -- both
  useful for matching against Bovada's team names, the same way D&T's own nickname table is used.
  A STARTED (live or final) card instead carries ``card-kickoff--started``/``data-final`` and each row's
  ``span.team-actual`` (final/current score) in place of ``span.team-winprob``; post-tip values are never used,
  mirroring D&T's own NOT_PREGAME rule.
- The team abbreviation is always present per row as ``span.team-logo-fallback`` text (rendered even though the
  logo image usually loads, so it is not a layout-fragile signal).
- The page shows one page-level model-run time, not a per-game one: ``span[data-relative-time]`` inside
  ``div.run-status`` (e.g. ``"2026-12-26T02:07:53.985636+00:00"``), labelled "Updated".

Only the published win probability is converted (moneyline). Spreads and totals get no Forecast Card value:
the project has no validated conversion from a projected score/total to a cover probability (same rule as D&T).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from typing import Callable, Optional

from gambling.scoring.pricing import net_multiple

PAGE_URL = "https://theforecastcard.com/nba/{date}"
METHOD = "Forecast Card published pregame win probability, as displayed (team-winprob, percentage)"
NO_CONVERSION = ("UNAVAILABLE: no validated Forecast Card margin/total -> cover probability conversion; Forecast "
                 "Card EV is moneyline only")
_PCT = re.compile(r"^(\d{1,3}(?:\.\d+)?)%$")
_VOID = {"img", "br", "hr", "input", "meta", "link", "source", "area", "col", "wbr"}


def _utc(value) -> datetime:
    t = value if isinstance(value, datetime) else datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError("Forecast Card times need an explicit timezone")
    return t.astimezone(timezone.utc)


class _Page(HTMLParser):
    """Collect game cards: id, away/home abbreviations (from ``data-search``), kickoff/started state, and each
    team's win probability and nickname (from the matching ``team-row``)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.games: list[dict] = []
        self.model_run_utc: Optional[str] = None
        self._stack: list[tuple[str, Optional[str]]] = []
        self._game: Optional[dict] = None
        self._row: Optional[dict] = None
        self._capture: Optional[str] = None
        self._buf: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        marker = None
        if tag == "div" and "game-card" in classes:
            search = (a.get("data-search") or "").split()
            self._game = dict(game_id=(a.get("id") or "").removeprefix("g-"),
                              away=search[-2].upper() if len(search) >= 2 else None,
                              home=search[-1].upper() if len(search) >= 2 else None,
                              kickoff_utc=None, started=False, rows=[])
            marker = "game"
        elif tag == "div" and "team-row" in classes and self._game is not None:
            self._row = dict(abbr=None, nickname=None, win_p=None)
            self._game["rows"].append(self._row)
            marker = "row"
        elif tag == "time" and "card-kickoff" in classes and self._game is not None:
            self._game["kickoff_utc"] = a.get("data-kickoff") or a.get("datetime")
            if "card-kickoff--started" in classes or a.get("data-final"):
                self._game["started"] = True
        elif tag == "span":
            if a.get("data-relative-time"):
                self.model_run_utc = a["data-relative-time"]
            if self._row is not None:
                if "team-logo-fallback" in classes:
                    self._capture, self._buf = "abbr", []
                elif "team-winprob" in classes:
                    self._capture, self._buf = "win_p", []
                elif "team-actual" in classes and self._game is not None:
                    self._game["started"] = True
                elif "team-name" in classes:
                    self._row["nickname"] = a.get("title") or ""
        if tag not in _VOID:
            self._stack.append((tag, marker))

    def handle_endtag(self, tag):
        if self._capture and tag == "span" and self._row is not None:
            self._row[self._capture] = "".join(self._buf).strip()
            self._capture, self._buf = None, []
        if self._stack and self._stack[-1][0] == tag:
            _, marker = self._stack.pop()
            if marker == "row":
                self._row = None
            elif marker == "game":
                if self._game is not None:
                    self.games.append(self._game)
                self._game = None

    def handle_data(self, data):
        if self._capture:
            self._buf.append(data)


def parse_games_page(html: str) -> list[dict]:
    """One dict per game: ids, away/home abbreviations, state (UPCOMING/STARTED) and each side's win probability."""
    p = _Page()
    p.feed(html)
    out = []
    for g in p.games:
        if not g["game_id"] or not g["away"] or not g["home"]:
            raise ValueError(f"unparseable Forecast Card game card: {g}")
        by_abbr = {}
        for r in g["rows"]:
            abbr = (r.get("abbr") or "").upper()
            if abbr:
                by_abbr[abbr] = r
        home_win_p = None
        home_row, away_row = by_abbr.get(g["home"]), by_abbr.get(g["away"])
        if home_row is not None and home_row.get("win_p"):
            m = _PCT.match(home_row["win_p"])
            if m:
                v = float(m.group(1)) / 100
                if not 0 < v < 1:
                    raise ValueError(f"Forecast Card win probability out of range in game {g['game_id']}")
                home_win_p = v
        out.append(dict(game_id=g["game_id"], away=g["away"], home=g["home"],
                        state="STARTED" if g["started"] else "UPCOMING",
                        kickoff_utc=g["kickoff_utc"], home_win_p=home_win_p,
                        away_nickname=(away_row or {}).get("nickname"),
                        home_nickname=(home_row or {}).get("nickname"),
                        model_run_utc=p.model_run_utc))
    return out


def load_page(raw: bytes, captured_utc, url: str, http_status: Optional[int] = 200) -> dict:
    """A capture record: original bytes, URL, retrieval time and SHA-256; parsed games (or the parse error)."""
    cap = dict(url=url, captured_utc=_utc(captured_utc).isoformat(), http_status=http_status, bytes=raw,
               sha256=hashlib.sha256(raw).hexdigest(), games=[], error=None)
    if http_status != 200:
        cap["error"] = f"HTTP {http_status}"
        return cap
    try:
        cap["games"] = parse_games_page(raw.decode("utf-8", errors="replace"))
    except ValueError as exc:
        cap["error"] = f"PARSE_FAILED: {exc}"
    if not cap["error"] and not cap["games"]:
        cap["error"] = "PARSE_FAILED: no game cards found (page layout changed or not a games page)"
    return cap


def fetch_page(date: str, now: Optional[datetime] = None,
               opener: Callable = urllib.request.urlopen) -> dict:
    """Best-effort fetch of the public NBA page; refusals and network errors become a capture with ``error``."""
    url = PAGE_URL.format(date=date)
    req = urllib.request.Request(url, headers={"User-Agent": "gambling-research/1 (personal analysis)"})
    try:
        with opener(req, timeout=20) as resp:
            raw, status = resp.read(), getattr(resp, "status", 200)
    except urllib.error.HTTPError as exc:
        raw, status = exc.read() if hasattr(exc, "read") else b"", exc.code
    except (urllib.error.URLError, OSError) as exc:
        cap = load_page(b"", now or datetime.now(timezone.utc), url, http_status=None)
        cap["error"] = f"FETCH_FAILED: {type(exc).__name__}: {exc}"
        return cap
    return load_page(raw, now or datetime.now(timezone.utc), url, http_status=status)


def _match(games: list[dict], away: str, home: str) -> Optional[dict]:
    def nick(name: str, abbr: str, nickname: Optional[str]) -> bool:
        n = name.strip()
        return (bool(nickname) and n.endswith(nickname)) or n.upper() == abbr
    hits = [g for g in games if nick(away, g["away"], g["away_nickname"]) and nick(home, g["home"], g["home_nickname"])]
    return hits[0] if len(hits) == 1 else None


def apply_page(rows: list[dict], capture: dict, events: dict) -> dict:
    """Write Forecast Card EV/Status on full-market rows from one games-page capture.

    ``events`` maps Bovada event id -> (away name, home name, start UTC). EV uses the exact Bovada odds and quote
    time on each row. Chronology: the page must be captured before the row's Bovada quote and before tip, and the
    game must still be upcoming on the page. Returns counts for the run manifest.
    """
    counts = dict(rows=0, valid=0, by_reason={})
    captured = _utc(capture["captured_utc"])

    def mark(row, ev, status):
        row["Forecast Card EV"], row["Forecast Card Status"] = ev, status
        key = "VALID" if ev is not None else status.split(":")[0]
        counts["by_reason"][key] = counts["by_reason"].get(key, 0) + 1

    for row in rows:
        counts["rows"] += 1
        if row.get("Market") != "Moneyline":
            mark(row, None, NO_CONVERSION)
            continue
        if capture.get("error"):
            mark(row, None, f"UNAVAILABLE: Forecast Card page {capture['error']} ({capture['url']}, "
                            f"{capture['captured_utc']})")
            continue
        ev_info = events.get(str(row.get("Event ID")))
        if not ev_info:
            mark(row, None, "UNAVAILABLE: Bovada event identity not available for Forecast Card matching")
            continue
        away, home, start = ev_info
        g = _match(capture["games"], away, home)
        if g is None:
            mark(row, None, f"UNAVAILABLE: {away} @ {home} not found once on the Forecast Card page "
                            f"({capture['url']})")
            continue
        ref = f"Forecast Card game {g['game_id']}; {capture['url']}; page sha256 {capture['sha256'][:16]}"
        tip = _utc(start) if start else None    # a pasted board may carry no verified tip; the page state still must
        if g["state"] != "UPCOMING" or (tip is not None and captured >= tip):
            mark(row, None, f"UNAVAILABLE_NOT_PREGAME: game {g['state'].lower()} at Forecast Card capture "
                            f"{capture['captured_utc']}; post-tip values are never used ({ref})")
            continue
        if g["home_win_p"] is None:
            mark(row, None, f"UNAVAILABLE: no win-probability value displayed for this game; captured "
                            f"{capture['captured_utc']} ({ref})")
            continue
        quote = _utc(row["Quote As-Of UTC"])
        if captured > quote:
            mark(row, None, f"UNAVAILABLE_CHRONOLOGY: Forecast Card page captured {capture['captured_utc']}, after "
                            f"the Bovada quote {quote.isoformat()}; capture Forecast Card before the board ({ref})")
            continue
        odds = float(row["American Odds"])
        if abs(odds) < 100:
            raise ValueError("Invalid quoted American odds")
        p = g["home_win_p"] if row.get("Side") == "Home" else 1 - g["home_win_p"]
        ev = net_multiple(odds) * p - (1 - p)
        mark(row, ev, f"SUPPLIED_UNCERTIFIED: {ref}; {METHOD}; p_win {p:.2f}; captured {capture['captured_utc']}"
                      f"{'' if tip else '; tip not verified, Forecast Card showed the game not started'}"
                      f"{'; model run ' + g['model_run_utc'] if g.get('model_run_utc') else ''}")
        counts["valid"] += 1
    return counts


def save_snapshot(root, slate, page):
    """Append an independently timed public comparison. Never touch Bovada or model state."""
    from gambling.pipeline import run_archive
    key = _utc(page["captured_utc"]).strftime("%Y%m%dT%H%M%S%fZ")
    folder = Path(root) / "reports" / "nba-forecastcard" / slate / key
    folder.mkdir(parents=True, exist_ok=False)
    (folder / "page.html").write_bytes(page["bytes"])
    meta = {k: page[k] for k in ("url", "captured_utc", "http_status", "sha256", "error")}
    meta["games_parsed"] = len(page["games"])
    (folder / "capture.json").write_text(json.dumps(meta, indent=2), encoding="utf8")
    run_archive.seal(folder)
    return folder


def recent_snapshot(root, slate, started):
    """Only the latest same-slate attempt within 30 minutes. Still gate every quote in apply_page."""
    from gambling.pipeline import run_archive
    base = Path(root) / "reports" / "nba-forecastcard" / slate
    folder = max(base.glob("*Z"), default=None)
    if folder is None:
        return None
    try:
        if run_archive.verify(folder)["status"] != "INTACT":
            return None
        meta = json.loads((folder / "capture.json").read_bytes())
        stamp = _utc(meta["captured_utc"])
        if not 0 <= (_utc(started) - stamp).total_seconds() <= 1800:
            return None
        if meta["url"] != PAGE_URL.format(date=slate) or folder.name != stamp.strftime("%Y%m%dT%H%M%S%fZ"):
            return None
        page = load_page((folder / "page.html").read_bytes(), stamp, meta["url"], meta["http_status"])
        if meta["error"]:
            page["error"] = meta["error"]
        return page if page["sha256"] == meta["sha256"] else None
    except (OSError, KeyError, ValueError, TypeError):
        return None


if __name__ == "__main__":
    from gambling.pipeline.common import CENTRAL
    today = datetime.now(CENTRAL).date().isoformat()
    season = json.loads(Path("scripts/betsheet_schedule.json").read_bytes())["sports"]["NBA"]["season"]
    if season["start"] <= today <= season["end"]:
        snapshot = fetch_page(today)
        print(save_snapshot(Path("data"), today, snapshot))
        if snapshot["error"]:
            raise SystemExit(snapshot["error"])
