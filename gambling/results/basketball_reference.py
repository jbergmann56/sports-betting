"""NBA final-score refresh from Basketball-Reference monthly schedules.

This is a separate source path from ``official_game_results``: BRef box-score IDs are
never written into ESPN-keyed rows. Each page capture is retained by the caller with its
URL, retrieval timestamp, and SHA-256; derived history rows carry the BRef box-score ID.
"""
from __future__ import annotations

import csv
import hashlib
import re
import urllib.request
from dataclasses import dataclass
from datetime import date as Date, datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable, Iterable, Optional, Sequence

from . import espn

BASE = "https://www.basketball-reference.com/leagues"
COLLECTOR = "gambling.results.basketball_reference/1"
_MONTHS = ("january", "february", "march", "april", "may", "june", "july", "august",
           "september", "october", "november", "december")
_BOX_ID = re.compile(r"/boxscores/(\d{8}0[A-Z]{3})\.html$")
_GAME_KEY = re.compile(r"\d{8}0[A-Z]{3}")


class ResultsError(RuntimeError):
    pass


@dataclass(frozen=True)
class Capture:
    requested_month: str
    url: str
    retrieved_utc: str
    body: bytes

    @property
    def body_sha256(self) -> str:
        return hashlib.sha256(self.body).hexdigest()


@dataclass(frozen=True)
class Game:
    game_id: str
    game_date: str
    away_team: str
    home_team: str
    away_score: Optional[int]
    home_score: Optional[int]

    @property
    def is_final(self) -> bool:
        return self.away_score is not None and self.home_score is not None


def month_url(year: int, month: int) -> str:
    if month < 1 or month > 12:
        raise ResultsError(f"invalid month {month}")
    season_year = year + 1 if month >= 8 else year
    return f"{BASE}/NBA_{season_year}_games-{_MONTHS[month - 1]}.html"


def months_between(start: str, end: str) -> list[str]:
    first, last = Date.fromisoformat(start), Date.fromisoformat(end)
    if first > last:
        raise ResultsError("history starts after results cutoff")
    out = []
    year, month = first.year, first.month
    while (year, month) <= (last.year, last.month):
        out.append(f"{year:04d}-{month:02d}")
        month += 1
        if month == 13:
            year, month = year + 1, 1
    return out


def _http_get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; NBAResultsResearch/1.0)",
        "Accept": "text/html,application/xhtml+xml",
    })
    with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310 - fixed HTTPS BRef host
        if response.status != 200:
            raise ResultsError(f"{url}: HTTP {response.status}")
        return response.read()


def fetch_month(period: str, getter: Optional[Callable[[str], bytes]] = None,
                now: Optional[Callable[[], datetime]] = None) -> Capture:
    try:
        year, month = (int(x) for x in period.split("-"))
    except (ValueError, AttributeError) as exc:
        raise ResultsError(f"invalid month {period!r}; expected YYYY-MM") from exc
    url = month_url(year, month)
    body = (getter or _http_get)(url)
    retrieved = (now or (lambda: datetime.now(timezone.utc)))().astimezone(timezone.utc).isoformat()
    cap = Capture(period, url, retrieved, body)
    parse(cap)  # Reject an error/interstitial page before the snapshot can be used.
    return cap


class _ScheduleParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_schedule = False
        self.row = None
        self.cell = None
        self.rows: list[dict] = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "table" and attrs.get("id") == "schedule":
            self.in_schedule = True
        if not self.in_schedule:
            return
        if tag == "tr":
            self.row = {}
        if self.row is not None and tag in ("th", "td") and attrs.get("data-stat"):
            self.cell = {"stat": attrs["data-stat"], "text": [], "csk": attrs.get("csk"), "href": None}
        if self.cell is not None and tag == "a" and attrs.get("href") and self.cell["stat"] == "box_score_text":
            self.cell["href"] = attrs["href"]

    def handle_data(self, data):
        if self.cell is not None:
            self.cell["text"].append(data)

    def handle_endtag(self, tag):
        if tag in ("th", "td") and self.cell is not None:
            self.cell["text"] = " ".join("".join(self.cell["text"]).split())
            self.row[self.cell["stat"]] = self.cell
            self.cell = None
        if tag == "tr" and self.row is not None:
            date_cell = self.row.get("date_game")
            if date_cell and date_cell.get("csk"):
                self.rows.append(self.row)
            self.row = None
        if tag == "table" and self.in_schedule:
            self.in_schedule = False


def _score(row: dict, field: str) -> Optional[int]:
    value = row.get(field, {}).get("text", "")
    return int(value) if value.isdigit() else None


def parse(capture: Capture) -> list[Game]:
    parser = _ScheduleParser()
    try:
        parser.feed(capture.body.decode("utf-8", errors="strict"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ResultsError(f"{capture.url}: invalid UTF-8 HTML: {exc}") from exc
    if not parser.rows:
        raise ResultsError(f"{capture.url}: schedule table not found or contains no game rows")
    games = []
    for row in parser.rows:
        date_csk = row["date_game"].get("csk", "")
        date_token = date_csk[:8]
        if not re.fullmatch(r"\d{8}", date_token):
            raise ResultsError(f"{capture.url}: invalid date-game key {date_csk!r}")
        link = row.get("box_score_text", {}).get("href") or ""
        match = _BOX_ID.search(link)
        if match and _GAME_KEY.fullmatch(date_csk) and match.group(1) != date_csk:
            raise ResultsError(f"{capture.url}: box-score ID disagrees with date key {date_csk}")
        # Upcoming schedule rows have no box-score link yet; BRef's date_game csk still
        # carries the stable date + home-team abbreviation key.
        game_id = match.group(1) if match else (date_csk if _GAME_KEY.fullmatch(date_csk) else None)
        if not game_id:
            raise ResultsError(f"{capture.url}: missing unique box-score ID for {date_csk}")
        away = row.get("visitor_team_name", {}).get("text", "").strip()
        home = row.get("home_team_name", {}).get("text", "").strip()
        if not away or not home or away == home:
            raise ResultsError(f"{capture.url}: unresolved teams for {match.group(1)}")
        game_date = f"{date_token[:4]}-{date_token[4:6]}-{date_token[6:8]}"
        if re.fullmatch(r"\d{4}-\d{2}", capture.requested_month) and game_date[:7] != capture.requested_month:
            raise ResultsError(f"{capture.url}: game date {game_date} is outside requested month {capture.requested_month}")
        games.append(Game(game_id, game_date, away, home,
                          _score(row, "visitor_pts"), _score(row, "home_pts")))
    ids = [game.game_id for game in games]
    if len(ids) != len(set(ids)):
        raise ResultsError(f"{capture.url}: duplicate BRef box-score IDs")
    return games


def refresh_nba_history(base_history: Path, through: str,
                        getter: Optional[Callable[[str], bytes]] = None,
                        now: Optional[Callable[[], datetime]] = None) -> tuple[dict, list[Capture]]:
    """Fetch every needed month, reconcile overlap, and derive only later finals.

    The base CSV is read-only. A caller writes returned rows to a new run-local history
    and preserves each returned raw ``Capture`` beside the run manifest.
    """
    with Path(base_history).open(newline="", encoding="utf-8") as handle:
        base = list(csv.DictReader(handle))
    if not base or list(base[0]) != espn.NBA_HISTORY_COLUMNS:
        raise ResultsError("empty NBA history or unexpected columns")
    last = max(Date.fromisoformat(row["date"]) for row in base)
    end = Date.fromisoformat(through)
    if last > end:
        raise ResultsError(f"NBA history ends {last}, after the allowed cutoff {end}")
    periods = months_between(last.isoformat(), through)
    captures = [fetch_month(period, getter, now) for period in periods]
    captures_by_month = {capture.requested_month: capture for capture in captures}
    if set(captures_by_month) != set(periods):
        raise ResultsError("BRef monthly schedule coverage is incomplete")

    source_games: dict[str, dict[tuple[str, str], Game]] = {}
    source_by_id = {}
    for capture in captures:
        for game in parse(capture):
            if not last.isoformat() <= game.game_date <= through:
                continue
            matchup = (game.away_team, game.home_team)
            if matchup in source_games.setdefault(game.game_date, {}):
                raise ResultsError(f"{game.game_date}: duplicate BRef matchup {matchup}")
            source_games[game.game_date][matchup] = game
            source_by_id[game.game_id] = capture

    keys = {row["game_key"] for row in base}
    known = {row["away"] for row in base} | {row["home"] for row in base}
    aliases = {"LA Clippers", "Los Angeles Clippers"}
    appearances = [(row["date"], team) for row in base for team in (row["away"], row["home"])
                   if team in aliases]
    preferred_clippers = max(appearances)[1] if appearances else None
    def identity(team):
        if team in aliases and preferred_clippers:
            # Preserve the split in the frozen file, but append new source rows using the
            # most recently observed spelling so overlaps can be validated without rewriting it.
            return preferred_clippers
        return team

    base_by_day: dict[str, dict[tuple[str, str], tuple[int, int]]] = {}
    for row in base:
        if row["date"] == last.isoformat():
            key = (identity(row["away"]), identity(row["home"]))
            base_by_day.setdefault(row["date"], {})[key] = (int(float(row["away_score"])), int(float(row["home_score"])))
    last_games = source_games.get(last.isoformat(), {})
    if not last_games:
        raise ResultsError(f"{last}: BRef schedule has no overlap games to validate")
    if any(not game.is_final for game in last_games.values()):
        raise ResultsError(f"{last}: BRef overlap contains a game without final scores")
    expected_overlap = { (identity(g.away_team), identity(g.home_team)): (g.away_score, g.home_score)
                         for g in last_games.values() }
    if base_by_day.get(last.isoformat(), {}) != expected_overlap:
        raise ResultsError(f"{last}: BRef and supplied history disagree on overlap scores or matchups")

    rows, unknown, duplicate_keys = [], set(), []
    corrections = []
    for day in sorted(source_games):
        for (raw_away, raw_home), game in sorted(source_games[day].items()):
            if not game.is_final:
                raise ResultsError(f"{day}: unresolved BRef scheduled game {game.game_id}")
            away, home = identity(raw_away), identity(raw_home)
            if (away, home) != (raw_away, raw_home):
                corrections.append({"bref_game_id": game.game_id, "date": day,
                                    "original": [raw_away, raw_home], "canonical": [away, home]})
            key = f"{day}|{away}|{home}"
            if key in keys:
                duplicate_keys.append(key)
                continue
            keys.add(key)
            unknown |= {team for team in (away, home) if team not in known}
            capture = source_by_id[game.game_id]
            rows.append({"game_key": key, "date": day, "season": espn._nba_season(day), "away": away,
                         "home": home, "away_score": str(game.away_score), "home_score": str(game.home_score),
                         "source": f"BASKETBALL_REFERENCE:{capture.body_sha256[:16]}",
                         "original_game_id": f"BREF-{game.game_id}", "holdout_flag": "False",
                         "market_model_eligible": "False"})
    return {"base_last_date": last.isoformat(), "rows": rows, "unknown_teams": sorted(unknown),
            "duplicates": duplicate_keys, "alias_corrections": corrections,
            "split_team_identities": sorted(aliases & known) if len(aliases & known) == 2 else [],
            "through": through}, captures


__all__ = ["Capture", "Game", "ResultsError", "fetch_month", "month_url", "months_between", "parse",
           "refresh_nba_history"]
