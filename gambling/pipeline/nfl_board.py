"""NFL board intake for ``python -m gambling daily NFL`` and the week runner (migration step F2).

NFL boards are a *week*, Thursday to Monday, not one date. One intake path for every way a board arrives:

* ``PUBLIC_FEED_CAPTURE``: a Bovada capture ``quotes.csv`` (``gambling fetch``); price IDs and timestamps from the feed.
* ``USER_PASTED``: lines supplied by hand, as
  - ``.md`` / ``.txt``: a pipe table ``| Game | Away spread | Home spread | Away ML | Home ML | Total |`` with rows like
    ``| ATL @ MIN | +6.5 (-105) | -6.5 (-115) | +260 | -320 | 41.5 O/U -110 |`` (team codes or full names; an optional
    ``Tip`` column with an ISO time that has a UTC offset);
  - ``.csv`` in ChatGPT's long layout (``game_key, matchup, tip_ct, market, side, line, odds, model, ...``; only the
    ``CHAMPION`` rows are read, they carry the board's prices); per-row ``quote_observed_utc`` is used when present;
  - ``.json``: the week scorer's ``board.json`` rows ``[away, home, away_spread, away_odds, home_odds, away_ml, home_ml,
    total, over_odds, under_odds]``.

A pasted board is converted to the capture layout, so scoring, the sheet and later steps see the same inputs as for a
capture. Rules:

* ``as_of_utc`` (when the lines were read) is required unless the file carries per-row observed times. It is recorded as
  user-asserted, never as a fetch time.
* Start times: the board's own (Bovada capture, ``Tip`` column or ``tip_ct``) is kept as given. The nflverse schedule
  (``gameday`` + ``gametime``, Eastern) is joined as a second source and named. If the board has no start time, the
  schedule's is used and labelled ``NFLVERSE_SCHEDULE_ET``. If the two disagree the conflict is recorded with both
  times; the board's time is never overwritten silently.
* A game whose earliest known start is at or before its quote time is **excluded** from scoring and reported
  (``STARTED_AT_QUOTE_TIME``); the sheet carries it as UNSCORED with that reason.
* Games with fewer than six offered pregame sides are never filled in; the pipeline marks them UNSCORED.
* The raw supplied file is stored unchanged in the run folder and hashed by the pipeline.
* Nothing is invented: no price, probability, time or tier.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from datetime import date as Date, datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable, Optional
from zoneinfo import ZoneInfo

from gambling.models.nfl.live import SEASON, TEAMS
from gambling.pipeline.common import CENTRAL, PipelineError

PUBLIC_FEED_CAPTURE, USER_PASTED = "PUBLIC_FEED_CAPTURE", "USER_PASTED"
FRESH_CAPTURE = "CAPTURE_TIMESTAMPED"
FRESH_USER_PREGAME = "USER_ASSERTED_PREGAME"
FRESH_UNVERIFIED = "HISTORICAL_OR_UNVERIFIED"
START_BOVADA, START_BOARD, START_SCHEDULE, START_UNKNOWN = (
    "BOVADA_CAPTURE", "BOARD", "NFLVERSE_SCHEDULE_ET", "UNKNOWN_NOT_SUPPLIED")
STARTED = "STARTED_AT_QUOTE_TIME"
EASTERN = ZoneInfo("America/New_York")
# A start-time disagreement smaller than this is rounding in the source, not a conflict.
CONFLICT_SECONDS = 60

CAPTURE_FIELDS = ["sport", "event_id", "description", "start_utc", "live", "physical_game", "market", "side",
                  "selection", "line", "odds_american", "odds_decimal", "quote_status", "status_detail", "market_id",
                  "outcome_id", "price_id", "snapshot_as_of_utc", "cdn_age_seconds", "source_attempt_id",
                  "source_variant"]

NAME_OF = {code: name for name, code in TEAMS.items()}
ALIASES = {"LAR": "LA", "LVR": "LV", "JAC": "JAX", "WSH": "WAS", "OAK": "LV", "SD": "LAC", "STL": "LA",
           "ARZ": "ARI", "GNB": "GB", "KAN": "KC", "NWE": "NE", "NOR": "NO", "SFO": "SF", "TAM": "TB"}
CODES = set(TEAMS.values())


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def utc_iso(v: str, what: str) -> str:
    try:
        t = datetime.fromisoformat(str(v).strip().replace("Z", "+00:00"))
    except ValueError:
        raise PipelineError(f"{what}: not an ISO timestamp ({v!r})") from None
    if t.utcoffset() is None:
        raise PipelineError(f"{what}: timestamp needs a UTC offset ({v!r})")
    return t.astimezone(timezone.utc).isoformat()


def team_code(tok: str) -> str:
    """nflverse code from a code, an alias or a Bovada full name; anything else is an error."""
    tok = tok.strip()
    if tok in TEAMS:
        return TEAMS[tok]
    up = tok.upper()
    up = ALIASES.get(up, up)
    if up in CODES:
        return up
    raise PipelineError(f"unknown NFL team {tok!r}")


# ------------------------------------------------------------------ schedule join
def schedule_start_utc(row: dict) -> Optional[str]:
    """UTC start of an nflverse schedule row (``gameday`` + ``gametime``, Eastern), or None if either is missing."""
    day, tm = (row.get("gameday") or "").strip(), (row.get("gametime") or "").strip()
    if not day or not tm or tm in ("NA", "nan"):
        return None
    try:
        local = datetime.fromisoformat(f"{day}T{tm}").replace(tzinfo=EASTERN)
    except ValueError:
        return None
    return local.astimezone(timezone.utc).isoformat()


def schedule_games(games: list[dict], week: int) -> dict[tuple[str, str], dict]:
    out = {}
    for g in games:
        if g["season"] == str(SEASON) and g["game_type"] == "REG" and int(g["week"]) == week:
            out[(ALIASES.get(g["away_team"], g["away_team"]), ALIASES.get(g["home_team"], g["home_team"]))] = g
    return out


def week_of_pairs(games: list[dict], pairs: Iterable[tuple[str, str]], not_before: Date) -> int:
    """Week of a capture: for each pair the first scheduled meeting on or after ``not_before``; the board is the
    earliest of those weeks (a feed also lists later weeks, which are reported as out of week, not scored)."""
    weeks = []
    for a, h in set(pairs):
        hit = sorted((g for g in games if g["season"] == str(SEASON) and g["game_type"] == "REG"
                      and ALIASES.get(g["away_team"], g["away_team"]) == a
                      and ALIASES.get(g["home_team"], g["home_team"]) == h
                      and Date.fromisoformat(g["gameday"]) >= not_before), key=lambda g: g["gameday"])
        if hit:
            weeks.append(int(hit[0]["week"]))
    if not weeks:
        raise PipelineError(f"no regular-season {SEASON} game on or after {not_before} matches the board's teams")
    return min(weeks)


# ------------------------------------------------------------------ parsers (all return game dicts)
# game dict: away, home (codes), away_spread, away_spread_odds, home_spread_odds, away_ml, home_ml, total,
# over_odds, under_odds, plus optional start_utc, start_source, as_of_utc, event_id, source_row_ids
_PRICE = r"([+-]?\d+(?:\.\d+)?)\s*\(\s*([+-]?\d+)\s*\)"


def parse_pipe_table(text: str) -> list[dict]:
    """Game dicts from a markdown pipe table; strict, no guessing."""
    rows = [ln.strip() for ln in text.splitlines() if ln.strip().startswith("|")]
    if len(rows) < 3:
        raise PipelineError("pasted table needs a header, a separator and at least one game row")
    head = [h.strip().lower() for h in rows[0].strip("|").split("|")]
    need = ["game", "away spread", "home spread", "away ml", "home ml", "total"]
    if head[:6] != need:
        raise PipelineError(f"pasted table header must start with {need}, got {head[:6]}")
    tip_col = head.index("tip") if "tip" in head else None
    out = []
    for n, ln in enumerate(rows[2:], 1):
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if len(cells) < 6:
            raise PipelineError(f"table row {n}: expected 6 cells, got {len(cells)}")
        m = re.fullmatch(r"(.+?)\s*@\s*(.+)", cells[0])
        if not m:
            raise PipelineError(f"table row {n}: game must be 'AWAY @ HOME' ({cells[0]!r})")
        away, home = team_code(m.group(1)), team_code(m.group(2))
        sa, sh = re.fullmatch(_PRICE, cells[1]), re.fullmatch(_PRICE, cells[2])
        tot = re.fullmatch(r"(\d+(?:\.\d+)?)\s*O/U\s*([+-]?\d+)(?:\s*/\s*([+-]?\d+))?", cells[5], re.I)
        if not sa or not sh or not tot:
            raise PipelineError(f"table row {n} ({cells[0]}): cannot read spread/total cells {cells[1:3] + [cells[5]]}")
        if abs(float(sa.group(1)) + float(sh.group(1))) > 1e-9:
            raise PipelineError(f"table row {n} ({cells[0]}): away/home spreads are not mirror images")
        try:
            ml_a, ml_h = float(cells[3]), float(cells[4])
        except ValueError:
            raise PipelineError(f"table row {n} ({cells[0]}): moneylines must be American odds, got {cells[3:5]}") from None
        g = dict(away=away, home=home, away_spread=float(sa.group(1)), away_spread_odds=float(sa.group(2)),
                 home_spread_odds=float(sh.group(2)), away_ml=ml_a, home_ml=ml_h, total=float(tot.group(1)),
                 over_odds=float(tot.group(2)), under_odds=float(tot.group(3) or tot.group(2)))
        if tip_col is not None and tip_col < len(cells) and cells[tip_col]:
            g["start_utc"], g["start_source"] = utc_iso(cells[tip_col], f"table row {n} Tip"), START_BOARD
        out.append(g)
    return out


def parse_board_json(text: str) -> list[dict]:
    try:
        rows = json.loads(text)
    except ValueError as exc:
        raise PipelineError(f"board.json is not valid JSON: {exc}") from None
    out = []
    for n, r in enumerate(rows, 1):
        if not isinstance(r, list) or len(r) != 10:
            raise PipelineError(f"board.json row {n}: expected 10 fields, got {r!r}")
        out.append(dict(away=team_code(r[0]), home=team_code(r[1]), away_spread=float(r[2]),
                        away_spread_odds=float(r[3]), home_spread_odds=float(r[4]), away_ml=float(r[5]),
                        home_ml=float(r[6]), total=float(r[7]), over_odds=float(r[8]), under_odds=float(r[9])))
    return out


def _ct_to_utc(text: str) -> Optional[str]:
    m = re.fullmatch(r"(\d{4}-\d{2}-\d{2}) (\d{1,2}):(\d{2}) CT", (text or "").strip())
    if not m:
        return None
    local = datetime.fromisoformat(f"{m.group(1)}T{int(m.group(2)):02d}:{m.group(3)}").replace(tzinfo=CENTRAL)
    return local.astimezone(timezone.utc).isoformat()


def parse_chatgpt_quotes(path: Path) -> list[dict]:
    """Game dicts from ChatGPT's long quotes CSV. Only ``CHAMPION`` rows are read (they carry the board)."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r.get("model") == "CHAMPION"]
    by: dict[str, dict] = {}
    for r in rows:
        by.setdefault(r["game_key"], {})[(r["market"], r["side"])] = r
    out = []
    for key, g in by.items():
        need = [("Spread", "Away"), ("Spread", "Home"), ("Moneyline", "Away"), ("Moneyline", "Home"),
                ("Total", "Over"), ("Total", "Under")]
        missing = [k for k in need if k not in g]
        if missing:
            raise PipelineError(f"{key}: incomplete game in the quotes file, missing {missing} (nothing is filled in)")
        away, home = (team_code(x) for x in re.fullmatch(r"(.+?)\s*@\s*(.+)", g[need[0]]["matchup"]).groups())
        ref = g[need[0]]
        d = dict(away=away, home=home, away_spread=float(ref["line"]), away_spread_odds=float(ref["odds"]),
                 home_spread_odds=float(g[need[1]]["odds"]), away_ml=float(g[need[2]]["odds"]),
                 home_ml=float(g[need[3]]["odds"]), total=float(g[need[4]]["line"]),
                 over_odds=float(g[need[4]]["odds"]), under_odds=float(g[need[5]]["odds"]), event_id=str(ref["event_id"]))
        start = _ct_to_utc(ref.get("tip_ct", ""))
        if start:
            d["start_utc"], d["start_source"] = start, START_BOARD
        obs = (ref.get("quote_observed_utc") or "").strip()
        if obs:
            d["as_of_utc"] = utc_iso(obs, f"{key} quote_observed_utc")
        out.append(d)
    return out


def _capture_rows(games: list[dict], default_as_of: Optional[str], week: int, fmt: str) -> list[dict]:
    rows = []
    for g in games:
        eid = g.get("event_id") or f"{SEASON}_{week:02d}_{g['away']}_{g['home']}"
        desc = f"{NAME_OF[g['away']]} @ {NAME_OF[g['home']]}"
        as_of = g.get("as_of_utc") or default_as_of
        if not as_of:
            raise PipelineError(f"{desc}: no quote time. Supply --as-of (UTC time the lines were read); "
                                "a quote time is never invented")
        base = dict.fromkeys(CAPTURE_FIELDS, "")
        base.update(sport="NFL", event_id=eid, description=desc, start_utc=g.get("start_utc", ""), live="0",
                    physical_game="1", quote_status="OFFERED_PREGAME", status_detail="USER_SUPPLIED_UNVERIFIED",
                    snapshot_as_of_utc=as_of, source_attempt_id="USER_PASTED", source_variant=f"user_pasted_{fmt}")
        sp = g["away_spread"]
        for market, side, sel, line, odds in (
                ("Spread", "Away", NAME_OF[g["away"]], sp, g["away_spread_odds"]),
                ("Spread", "Home", NAME_OF[g["home"]], -sp, g["home_spread_odds"]),
                ("Moneyline", "Away", NAME_OF[g["away"]], None, g["away_ml"]),
                ("Moneyline", "Home", NAME_OF[g["home"]], None, g["home_ml"]),
                ("Total", "Over", "Over", g["total"], g["over_odds"]),
                ("Total", "Under", "Under", g["total"], g["under_odds"])):
            rows.append({**base, "market": market, "side": side, "selection": sel,
                         "line": "" if line is None else f"{line:g}", "odds_american": f"{odds:g}",
                         "odds_decimal": f"{1 + (odds / 100 if odds > 0 else 100 / -odds):.6f}"})
    return rows


def write_capture(rows: list[dict], dest: Path) -> None:
    fields = list(rows[0]) if rows else CAPTURE_FIELDS
    with open(dest, "x", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


# ------------------------------------------------------------------ the intake
def load_board(path: Path, *, games: list[dict], week: Optional[int] = None, as_of_utc: Optional[str] = None,
               not_before: Optional[Date] = None) -> dict:
    """Read any supported board into capture-layout rows plus provenance for one NFL week.

    Returns dict(source_kind, format, week, rows, raw_path, raw_sha256, as_of_utc, per_game, out_of_week_events).
    ``per_game[event_id]`` has: description, away, home, start_utc, start_source, schedule_start_utc, start_conflict
    (None or dict), quote_as_of_utc, freshness, started (bool), earliest_start_utc.
    """
    path = Path(path)
    if not path.is_file():
        raise PipelineError(f"board file not found: {path}")
    suffix = path.suffix.lower()
    as_of = utc_iso(as_of_utc, "--as-of") if as_of_utc else None
    out_of_week: list[str] = []
    if suffix == ".csv":
        with open(path, newline="", encoding="utf-8") as f:
            fields = set(csv.DictReader(f).fieldnames or [])
        if {"sport", "event_id", "price_id", "snapshot_as_of_utc"} <= fields:
            kind, fmt = PUBLIC_FEED_CAPTURE, "capture_csv"
            with open(path, newline="", encoding="utf-8") as f:
                rows = [r for r in csv.DictReader(f) if r["sport"] == "NFL"]
            if not rows:
                raise PipelineError("capture has no NFL rows")
            pairs = [tuple(team_code(x) for x in r["description"].split(" @ ")) for r in rows]
            stamps = sorted(r["snapshot_as_of_utc"] for r in rows if r["snapshot_as_of_utc"])
            nb = not_before or (datetime.fromisoformat(stamps[0].replace("Z", "+00:00")).astimezone(CENTRAL).date()
                                - timedelta(days=1) if stamps else Date.today())
            week = week or week_of_pairs(games, pairs, nb)
            sched = schedule_games(games, week)
            keep = []
            for r, p in zip(rows, pairs):
                if p in sched:
                    keep.append(r)
                elif r["event_id"] not in out_of_week:
                    out_of_week.append(r["event_id"])
            rows = keep
            if not rows:
                raise PipelineError(f"no NFL game in the capture belongs to Week {week}")
        else:
            if not {"game_key", "matchup", "market", "side", "line", "odds", "model"} <= fields:
                raise PipelineError("a .csv board must be a capture quotes.csv or ChatGPT's long quotes layout")
            kind, fmt = USER_PASTED, "chatgpt_quotes_csv"
            gd = parse_chatgpt_quotes(path)
            week = week or week_of_pairs(games, [(g["away"], g["home"]) for g in gd],
                                         not_before or Date.fromisoformat(min(
                                             g["gameday"] for g in games if g["season"] == str(SEASON)
                                             and g["game_type"] == "REG")))
            rows = _capture_rows(gd, as_of, week, fmt)
    elif suffix in (".md", ".txt", ".json"):
        kind = USER_PASTED
        if suffix == ".json":
            fmt, gd = "board_json", parse_board_json(path.read_text(encoding="utf-8"))
        else:
            fmt, gd = "pipe_table", parse_pipe_table(path.read_text(encoding="utf-8"))
        if not week:
            raise PipelineError("a pasted board needs --week (NFL boards are a week, not a date)")
        rows = _capture_rows(gd, as_of, week, fmt)
    else:
        raise PipelineError("board must be .csv (capture or ChatGPT long layout), .json (board rows) or .md/.txt "
                            "(pipe table)")
    sched = schedule_games(games, week)
    by_event: dict[str, list[dict]] = {}
    for r in rows:
        by_event.setdefault(r["event_id"], []).append(r)
    per_game = {}
    for eid, rs in by_event.items():
        away, home = (team_code(x) for x in rs[0]["description"].split(" @ "))
        srow = sched.get((away, home))
        if srow is None:
            raise PipelineError(f"{rs[0]['description']}: not a Week {week} game in the schedule file")
        sched_start = schedule_start_utc(srow)
        board_start = rs[0]["start_utc"] or None
        as_of_game = max(r["snapshot_as_of_utc"] for r in rs)
        if board_start:
            board_start = utc_iso(board_start, f"{rs[0]['description']} start")
            source = START_BOVADA if kind == PUBLIC_FEED_CAPTURE else START_BOARD
        elif sched_start:
            for r in rs:
                r["start_utc"] = sched_start
            board_start, source = sched_start, START_SCHEDULE
        else:
            raise PipelineError(f"{rs[0]['description']}: no start time on the board or in the schedule; "
                                "a start time is never invented")
        conflict = None
        if board_start and sched_start and source != START_SCHEDULE:
            gap = (datetime.fromisoformat(board_start) - datetime.fromisoformat(sched_start)).total_seconds()
            if abs(gap) > CONFLICT_SECONDS:
                conflict = {"board_start_utc": board_start, "schedule_start_utc": sched_start,
                            "board_minus_schedule_minutes": round(gap / 60, 1), "kept": "board"}
        known = [t for t in (board_start, sched_start) if t]
        earliest = min(known, key=lambda t: datetime.fromisoformat(t))
        started = datetime.fromisoformat(as_of_game.replace("Z", "+00:00")) >= datetime.fromisoformat(earliest)
        if kind == PUBLIC_FEED_CAPTURE:
            fresh = FRESH_CAPTURE
        elif not started and (as_of or rs[0]["snapshot_as_of_utc"]):
            fresh = FRESH_USER_PREGAME
        else:
            fresh = FRESH_UNVERIFIED
        per_game[eid] = dict(description=rs[0]["description"], away=away, home=home, start_utc=board_start,
                             start_source=source, schedule_start_utc=sched_start, start_conflict=conflict,
                             quote_as_of_utc=as_of_game, freshness=fresh, started=started,
                             earliest_start_utc=earliest)
    path_sha = sha(path)
    return dict(source_kind=kind, format=fmt, week=week, rows=rows, raw_path=path, raw_sha256=path_sha,
                as_of_utc=as_of, per_game=per_game, out_of_week_events=out_of_week)


__all__ = ["CAPTURE_FIELDS", "FRESH_CAPTURE", "FRESH_UNVERIFIED", "FRESH_USER_PREGAME", "PUBLIC_FEED_CAPTURE",
           "STARTED", "START_BOARD", "START_BOVADA", "START_SCHEDULE", "USER_PASTED", "load_board",
           "parse_board_json", "parse_chatgpt_quotes", "parse_pipe_table", "schedule_start_utc", "team_code",
           "week_of_pairs", "write_capture"]
