"""Dunks & Threes (D&T) games-page capture -> external moneyline EV comparison (comparison only).

D&T is an outside benchmark. Nothing here changes a model probability, tier, authorization or Kelly value: the only
fields written are ``Dunks & Threes EV`` and ``Dunks & Threes Status`` on full-market rows.

Source facts verified 2026-12-22 (docs/sports/nba.md, "Dunks & Threes"):
- ``https://dunksandthrees.com/games?date=YYYY-MM-DD`` lists each game with a ``Win`` cell (the win probability shown
  on the line of the team it belongs to), ``Pred.`` (predicted score) and a predicted-margin bar.
- For upcoming games, signed out, the Win and margin cells are a lock icon linking to ``/subscribe`` ("Premium
  feature"). Completed games show their values, but only after tip; those are never used.
- The site answers scripted HTTP clients with 403; a page saved from a browser is the reliable input.

Only the published win probability is converted (moneyline). Spreads and totals get no D&T value: there is no
validated conversion from a predicted margin/score to a cover probability in this project.
"""
from __future__ import annotations

import hashlib
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from typing import Callable, Optional

from gambling.scoring.pricing import net_multiple

PAGE_URL = "https://dunksandthrees.com/games?date={date}"
METHOD = "D&T published pregame win probability, as displayed (whole percent); away = 1 - home"
NO_CONVERSION = ("UNAVAILABLE: no validated D&T margin/score -> cover probability conversion; D&T EV is moneyline "
                 "only")

# NBA stats team id (D&T links /teams/<id>) -> abbreviation and nickname used to match board team names.
TEAMS = {
    1610612737: ("ATL", "Hawks"), 1610612738: ("BOS", "Celtics"), 1610612739: ("CLE", "Cavaliers"),
    1610612740: ("NOP", "Pelicans"), 1610612741: ("CHI", "Bulls"), 1610612742: ("DAL", "Mavericks"),
    1610612743: ("DEN", "Nuggets"), 1610612744: ("GSW", "Warriors"), 1610612745: ("HOU", "Rockets"),
    1610612746: ("LAC", "Clippers"), 1610612747: ("LAL", "Lakers"), 1610612748: ("MIA", "Heat"),
    1610612749: ("MIL", "Bucks"), 1610612750: ("MIN", "Timberwolves"), 1610612751: ("BKN", "Nets"),
    1610612752: ("NYK", "Knicks"), 1610612753: ("ORL", "Magic"), 1610612754: ("IND", "Pacers"),
    1610612755: ("PHI", "76ers"), 1610612756: ("PHX", "Suns"), 1610612757: ("POR", "Trail Blazers"),
    1610612758: ("SAC", "Kings"), 1610612759: ("SAS", "Spurs"), 1610612760: ("OKC", "Thunder"),
    1610612761: ("TOR", "Raptors"), 1610612762: ("UTA", "Jazz"), 1610612763: ("MEM", "Grizzlies"),
    1610612764: ("WAS", "Wizards"), 1610612765: ("DET", "Pistons"), 1610612766: ("CHA", "Hornets"),
}
_UPCOMING = re.compile(r"^\d{1,2}:\d{2}\s*[AP]M\b")
_PCT = re.compile(r"^(\d{1,3}(?:\.\d+)?)%$")


def _utc(value) -> datetime:
    t = value if isinstance(value, datetime) else datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError("D&T times need an explicit timezone")
    return t.astimezone(timezone.utc)


class _Page(HTMLParser):
    """Collect game rows: <tr> elements holding exactly two /teams/<id> links."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.games, self._tr, self._td, self._line = [], None, -1, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "tr":
            self._tr, self._td = dict(teams=[], cells={}, locked=set(), game_id=None), -1
        elif self._tr is None:
            return
        elif tag == "td":
            self._td += 1
            self._tr["cells"][self._td] = {"text": [], "lines": []}
        elif tag == "div" and "h-7" in (a.get("class") or "").split() and self._td >= 0:
            self._line = []
            self._tr["cells"][self._td]["lines"].append(self._line)
        elif tag == "a":
            href = a.get("href") or ""
            m = re.fullmatch(r"/teams/(\d+)", href)
            if m:
                self._tr["teams"].append(int(m.group(1)))
            elif href == "/subscribe":
                self._tr["locked"].add(self._td)
            elif re.fullmatch(r"/games/\d+", href):
                self._tr["game_id"] = href.rsplit("/", 1)[1]

    def handle_endtag(self, tag):
        if tag == "div":
            self._line = None
        elif tag == "tr" and self._tr is not None:
            if len(self._tr["teams"]) == 2:
                self.games.append(self._tr)
            self._tr = None

    def handle_data(self, data):
        if self._tr is None or self._td < 0:
            return
        cell = self._tr["cells"][self._td]
        cell["text"].append(data)
        if self._line is not None and data.strip():
            self._line.append(data.strip())


def parse_games_page(html: str) -> list[dict]:
    """One dict per game: ids, teams, state (UPCOMING/LIVE/FINAL), lock status and the displayed win probability."""
    p = _Page()
    p.feed(html)
    out, seen = [], set()
    for g in p.games:
        status = " ".join(" ".join(g["cells"].get(0, {"text": []})["text"]).split())
        state = "FINAL" if status.startswith("Final") else "UPCOMING" if _UPCOMING.match(status) else "LIVE"
        upd = re.search(r"Upd\s+(\S+)", status)
        away_id, home_id = g["teams"]
        if away_id not in TEAMS or home_id not in TEAMS:
            raise ValueError(f"unknown D&T team id in game {g['game_id']}: {g['teams']}")
        key = (g["game_id"], away_id, home_id)
        if key in seen:
            continue
        seen.add(key)
        win = g["cells"].get(2, {"lines": []})["lines"]
        pcts = [(_PCT.match(" ".join(line)) if line else None) for line in win[:2]]
        home_p = None
        if len(pcts) == 2 and sum(m is not None for m in pcts) == 1:
            v = float(next(m for m in pcts if m).group(1)) / 100
            if not 0 < v < 1:
                raise ValueError(f"D&T win probability out of range in game {g['game_id']}")
            home_p = v if pcts[1] else 1 - v
        pred = ["".join(line) for line in g["cells"].get(3, {"lines": []})["lines"][:2]]
        out.append(dict(game_id=g["game_id"], away_id=away_id, home_id=home_id, away=TEAMS[away_id][0],
                        home=TEAMS[home_id][0], state=state, status_text=status,
                        forecast_updated_text=upd.group(1) if upd else None,
                        win_locked=2 in g["locked"], home_win_p=home_p,
                        pred_score=pred if all(x.isdigit() for x in pred) and len(pred) == 2 else None))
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
        cap["error"] = "PARSE_FAILED: no game rows found (page layout changed or not a games page)"
    return cap


def fetch_page(date: str, now: Optional[datetime] = None,
               opener: Callable = urllib.request.urlopen) -> dict:
    """Best-effort fetch of the public games page; refusals and network errors become a capture with ``error``."""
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
    def nick(name: str, team_id: int) -> bool:
        abbr, nickname = TEAMS[team_id]
        return name.strip().endswith(nickname) or name.strip().upper() == abbr
    hits = [g for g in games if nick(away, g["away_id"]) and nick(home, g["home_id"])]
    return hits[0] if len(hits) == 1 else None


def apply_page(rows: list[dict], capture: dict, events: dict) -> dict:
    """Write D&T EV/Status on full-market rows from one games-page capture.

    ``events`` maps Bovada event id -> (away name, home name, start UTC). EV uses the exact Bovada odds and quote
    time on each row. Chronology: the page must be captured before the row's Bovada quote and before tip, and the
    game must still be upcoming on the page. Returns counts for the run manifest.
    """
    counts = dict(rows=0, valid=0, by_reason={})
    captured = _utc(capture["captured_utc"])

    def mark(row, ev, status):
        row["Dunks & Threes EV"], row["Dunks & Threes Status"] = ev, status
        key = "VALID" if ev is not None else status.split(":")[0]
        counts["by_reason"][key] = counts["by_reason"].get(key, 0) + 1

    for row in rows:
        counts["rows"] += 1
        if row.get("Market") != "Moneyline":
            mark(row, None, NO_CONVERSION)
            continue
        if capture.get("error"):
            mark(row, None, f"UNAVAILABLE: D&T page {capture['error']} ({capture['url']}, {capture['captured_utc']})")
            continue
        ev_info = events.get(str(row.get("Event ID")))
        if not ev_info:
            mark(row, None, "UNAVAILABLE: Bovada event identity not available for D&T matching")
            continue
        away, home, start = ev_info
        g = _match(capture["games"], away, home)
        if g is None:
            mark(row, None, f"UNAVAILABLE: {away} @ {home} not found once on the D&T page ({capture['url']})")
            continue
        ref = f"D&T game {g['game_id']}; {capture['url']}; page sha256 {capture['sha256'][:16]}"
        tip = _utc(start) if start else None    # a pasted board may carry no verified tip; the page state still must
        if g["state"] != "UPCOMING" or (tip is not None and captured >= tip):
            mark(row, None, f"UNAVAILABLE_NOT_PREGAME: game {g['state'].lower()} at D&T capture "
                            f"{capture['captured_utc']}; post-tip values are never used ({ref})")
            continue
        if g["home_win_p"] is None:
            why = "UNAVAILABLE_SUBSCRIBER_ONLY: Win cell locked (Premium) on the public page" if g["win_locked"] \
                else "UNAVAILABLE: no Win value displayed for this game"
            mark(row, None, f"{why}; captured {capture['captured_utc']} ({ref})")
            continue
        quote = _utc(row["Quote As-Of UTC"])
        if captured > quote:
            mark(row, None, f"UNAVAILABLE_CHRONOLOGY: D&T page captured {capture['captured_utc']}, after the Bovada "
                            f"quote {quote.isoformat()}; capture D&T before the board ({ref})")
            continue
        odds = float(row["American Odds"])
        if abs(odds) < 100:
            raise ValueError("Invalid quoted American odds")
        p = g["home_win_p"] if row.get("Side") == "Home" else 1 - g["home_win_p"]
        ev = net_multiple(odds) * p - (1 - p)
        mark(row, ev, f"SUPPLIED_UNCERTIFIED: {ref}; {METHOD}; p_win {p:.2f}; captured {capture['captured_utc']}"
                      f"{'' if tip else '; tip not verified, D&T showed the game not started'}"
                      f"{'; forecast Upd ' + g['forecast_updated_text'] if g['forecast_updated_text'] else ''}")
        counts["valid"] += 1
    return counts
