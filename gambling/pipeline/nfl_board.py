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

A pasted board is converted to the capture layout internally, so scoring, the sheet and later steps see the same inputs
as for a capture. Every normalized row also carries ``start_utc_source`` (where its start time came from). Rules:

* A ``.csv`` in the capture layout is accepted **only** as a complete Bovada feed capture: every row has an
  ``event_id`` and a timezone-aware ``snapshot_as_of_utc``, every offered side has a bookmaker ``price_id``, and there is
  no manual or intake marker (``source_attempt_id=USER_PASTED``/``MANUAL``, ``USER_SUPPLIED_UNVERIFIED``, a
  ``user_pasted``/``manual`` source variant, or the intake's own ``start_utc_source`` column). Anything else (for
  example a run's generated ``inputs/board_capture.csv``, or an incomplete feed CSV) is **refused** with a
  ``PipelineError`` pointing to the original raw board: a generated file has already folded ``--as-of`` into row times
  and schedule start times into ``start_utc``, so re-reading it would turn a user assertion into a file time and a
  schedule fallback into a board kickoff (Phase 1 correction, 2026-12-18). Nothing is converted or guessed.
* All sides of one event must agree on the start time (capture ``start_utc``, ChatGPT ``tip_ct``); a disagreement
  stops the intake (no side's time is chosen).

* Two different times, never confused (Phase 1, 2026-12-18):
  - ``as_of_utc`` (``--as-of``): the user-supplied time the lines were **read**. It is a quote time (user-asserted,
    never a fetch time). Per-row observed times in the file are quote times too; a per-row time that disagrees with
    ``--as-of`` is a conflict and stops the intake (neither is chosen silently).
  - ``received_at_utc`` (``--received-at``): when the manual board was **received/processed**. It is recorded
    separately (basis ``PROCESSING_TIME_ONLY``) and is never used as a quote time. A side with no quote time keeps a null quote time; its game is
    ``HISTORICAL_OR_UNVERIFIED`` and is excluded from scoring as ``MISSING_PREGAME_RECEIPT`` (audit-only rows).
    A quote time later than the received time is a conflict. A Bovada capture carries its own times, so
    ``--received-at`` is refused for one, and ``--as-of`` is refused unless it equals every snapshot time.
  Without either, a board with no quote time is refused (a quote time is never invented).
* Per-side quote times are kept as given (capture snapshots and per-row observed times are never collapsed into one).
* Start times: the board's own (Bovada capture, ``Tip`` column or ``tip_ct``) is kept as given. The nflverse schedule
  (``gameday`` + ``gametime``, Eastern) is joined as a second source and named. If the board has no start time, the
  schedule's is used and labelled ``NFLVERSE_SCHEDULE_ET``. If the two disagree the conflict is recorded with both
  times; the board's time is never overwritten silently. With no start time anywhere the game is kept with
  ``UNKNOWN_NOT_SUPPLIED`` (start null, ``started`` null) and the pipeline excludes it; nothing is guessed.
* A game whose earliest known start is at or before its quote time is **excluded** from scoring and reported
  (``STARTED_AT_QUOTE_TIME``); the sheet carries it as UNSCORED with that reason. ``started`` is True/False only when
  both a quote time and a start time are known, otherwise None.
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
MISSING_RECEIPT = "MISSING_PREGAME_RECEIPT"
RECEIPT_PRESENT = "QUOTE_TIME_PRESENT"
# where a side's quote time came from
BASIS_CAPTURE, BASIS_FILE, BASIS_AS_OF, BASIS_NONE = (
    "CAPTURE_SNAPSHOT", "FILE_ROW_TIME_USER_SUPPLIED", "USER_ASSERTED_AS_OF", "NONE_SUPPLIED")
RECEIVED_BASIS = "PROCESSING_TIME_ONLY"
MANUAL_ATTEMPT_MARKERS = {"USER_PASTED", "MANUAL"}
# column the intake adds to its normalized rows; its presence marks a generated (never re-importable) file
START_SOURCE_COLUMN = "start_utc_source"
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


def _inst(v: str) -> datetime:
    return datetime.fromisoformat(str(v).strip().replace("Z", "+00:00"))


def _side_time(own: Optional[str], default_as_of: Optional[str], what: str) -> tuple[str, str]:
    """(quote time, basis) of one side: its own time, else ``--as-of``, else blank. Never picks between two."""
    if own and default_as_of and _inst(own) != _inst(default_as_of):
        raise PipelineError(f"{what}: conflicting quote times: the file says {own}, --as-of says {default_as_of}; "
                            "a quote time is never chosen silently")
    if own:
        return own, BASIS_FILE
    if default_as_of:
        return default_as_of, BASIS_AS_OF
    return "", BASIS_NONE


def _no_quote_time(desc: str) -> PipelineError:
    return PipelineError(f"{desc}: no quote time. Supply --as-of (UTC time the lines were read), or --received-at "
                         f"(UTC time the board was received) to keep it audit-only as {MISSING_RECEIPT}; "
                         "a quote time is never invented")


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
        tips = {(g[k].get("tip_ct") or "").strip() for k in need}
        if len(tips) > 1:
            raise PipelineError(f"{key}: conflicting start times across sides {sorted(tips)}; a start time is never "
                                "chosen silently")
        tip = tips.pop()
        start = _ct_to_utc(tip)
        if tip and not start:
            raise PipelineError(f"{key}: tip_ct {tip!r} is not 'YYYY-MM-DD HH:MM CT' (a start time is never guessed)")
        if start:
            d["start_utc"], d["start_source"] = start, START_BOARD
        # each side keeps its own observed time (differently timed reads are never given one timestamp)
        d["side_as_of"] = {k: utc_iso(g[k]["quote_observed_utc"], f"{key} {k[0]} {k[1]} quote_observed_utc")
                           for k in need if (g[k].get("quote_observed_utc") or "").strip()}
        out.append(d)
    return out


def _capture_rows(games: list[dict], default_as_of: Optional[str], week: int, fmt: str,
                  allow_missing: bool) -> tuple[list[dict], dict[str, set]]:
    """Capture-layout rows of pasted games, plus the quote-time basis of each event. A side without a quote time keeps a
    blank ``snapshot_as_of_utc`` only when ``allow_missing`` (``--received-at`` given); otherwise the intake stops."""
    rows, basis = [], {}
    for g in games:
        eid = g.get("event_id") or f"{SEASON}_{week:02d}_{g['away']}_{g['home']}"
        desc = f"{NAME_OF[g['away']]} @ {NAME_OF[g['home']]}"
        base = dict.fromkeys(CAPTURE_FIELDS, "")
        base.update(sport="NFL", event_id=eid, description=desc, start_utc=g.get("start_utc", ""), live="0",
                    physical_game="1", quote_status="OFFERED_PREGAME", status_detail="USER_SUPPLIED_UNVERIFIED",
                    source_attempt_id="USER_PASTED", source_variant=f"user_pasted_{fmt}")
        sp = g["away_spread"]
        own = g.get("side_as_of") or {}
        for market, side, sel, line, odds in (
                ("Spread", "Away", NAME_OF[g["away"]], sp, g["away_spread_odds"]),
                ("Spread", "Home", NAME_OF[g["home"]], -sp, g["home_spread_odds"]),
                ("Moneyline", "Away", NAME_OF[g["away"]], None, g["away_ml"]),
                ("Moneyline", "Home", NAME_OF[g["home"]], None, g["home_ml"]),
                ("Total", "Over", "Over", g["total"], g["over_odds"]),
                ("Total", "Under", "Under", g["total"], g["under_odds"])):
            t, b = _side_time(own.get((market, side)), default_as_of, f"{desc} {market} {side}")
            if not t and not allow_missing:
                raise _no_quote_time(desc)
            basis.setdefault(eid, set()).add(b)
            rows.append({**base, "market": market, "side": side, "selection": sel, "snapshot_as_of_utc": t,
                         "line": "" if line is None else f"{line:g}", "odds_american": f"{odds:g}",
                         "odds_decimal": f"{1 + (odds / 100 if odds > 0 else 100 / -odds):.6f}"})
    return rows, basis


def capture_provenance_gaps(rows: list[dict], fields: Iterable[str] = ()) -> list[str]:
    """Why a capture-layout file is not a complete feed capture (empty: it has the feed's own IDs and times).
    ``fields`` is the file's header; the intake's own ``start_utc_source`` column marks a generated file."""
    gaps = set()
    if START_SOURCE_COLUMN in set(fields):
        gaps.add("INTAKE_GENERATED_FILE")
    for r in rows:
        if (r.get("source_attempt_id") or "").strip().upper() in MANUAL_ATTEMPT_MARKERS \
                or (r.get("status_detail") or "").strip() == "USER_SUPPLIED_UNVERIFIED" \
                or (r.get("source_variant") or "").strip().lower().startswith(("user_pasted", "manual")):
            gaps.add("MANUAL_SOURCE_MARKER")
        if START_SOURCE_COLUMN in r:
            gaps.add("INTAKE_GENERATED_FILE")
        if not (r.get("event_id") or "").strip():
            gaps.add("ROW_WITHOUT_EVENT_ID")
        if r.get("quote_status") == "OFFERED_PREGAME" and not (r.get("price_id") or "").strip():
            gaps.add("OFFERED_SIDE_WITHOUT_PRICE_ID")
        snap = (r.get("snapshot_as_of_utc") or "").strip()
        if not snap:
            gaps.add("ROW_WITHOUT_SNAPSHOT_TIME")
        else:
            try:
                if _inst(snap).utcoffset() is None:
                    gaps.add("SNAPSHOT_TIME_NOT_TIMEZONE_AWARE")
            except ValueError:
                gaps.add("SNAPSHOT_TIME_NOT_ISO")
    return sorted(gaps)


def _refuse_capture_layout(path: Path, gaps: list[str]) -> PipelineError:
    return PipelineError(
        f"{path.name}: capture-layout CSV without complete Bovada feed provenance ({', '.join(gaps)}); it is refused, "
        "not converted. A generated or manual capture-layout file (such as a run's inputs/board_capture.csv) cannot be "
        "re-imported: its row times may be an earlier --as-of and its start times a schedule fallback. Supply the "
        "original raw manual board instead (the run's inputs/board_raw.* file: pipe table .md/.txt, ChatGPT quotes "
        ".csv or board.json) with --as-of and/or --received-at, or the original `gambling fetch` quotes.csv with "
        "every event_id, offered price_id and timezone-aware snapshot_as_of_utc")


def write_capture(rows: list[dict], dest: Path) -> None:
    fields = list(rows[0]) if rows else CAPTURE_FIELDS
    with open(dest, "x", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


# ------------------------------------------------------------------ the intake
def load_board(path: Path, *, games: list[dict], week: Optional[int] = None, as_of_utc: Optional[str] = None,
               not_before: Optional[Date] = None, received_at_utc: Optional[str] = None) -> dict:
    """Read any supported board into capture-layout rows plus provenance for one NFL week.

    ``as_of_utc`` is the user-supplied read time of the lines (a quote time); ``received_at_utc`` is when a manual board
    was received/processed (recorded separately, never a quote time; with it, sides without a quote time are kept
    with a null time instead of stopping the intake, and their games become ``MISSING_PREGAME_RECEIPT``).

    A capture-layout ``.csv`` without complete feed provenance is refused (see the module docstring); so
    ``capture_layout_provenance_gaps`` of a returned board is always empty (kept for the manifest's shape).

    Returns dict(source_kind, format, week, rows, raw_path, raw_sha256, as_of_utc, received_at_utc, received_at_basis,
    capture_layout_provenance_gaps, per_game, out_of_week_events).
    ``per_game[event_id]`` has: description, away, home, start_utc, start_source, schedule_start_utc, start_conflict
    (None or dict), quote_as_of_utc (latest side; None when any side has no quote time), quote_as_of_utc_min,
    quote_time_basis (sorted list), receipt_status, freshness, started (True/False, None when unknowable),
    earliest_start_utc (None when no start is known).
    """
    path = Path(path)
    if not path.is_file():
        raise PipelineError(f"board file not found: {path}")
    suffix = path.suffix.lower()
    as_of = utc_iso(as_of_utc, "--as-of") if as_of_utc else None
    received = utc_iso(received_at_utc, "--received-at") if received_at_utc else None
    if as_of and received and _inst(as_of) > _inst(received):
        raise PipelineError(f"conflicting times: --as-of {as_of} (lines read) is after --received-at {received} "
                            "(board received); lines cannot be read after the board was received")
    allow_missing = received is not None
    out_of_week: list[str] = []
    gaps: list[str] = []
    basis: dict[str, set] = {}
    if suffix == ".csv":
        with open(path, newline="", encoding="utf-8") as f:
            fields = set(csv.DictReader(f).fieldnames or [])
        if {"sport", "event_id", "price_id", "snapshot_as_of_utc"} <= fields:
            with open(path, newline="", encoding="utf-8") as f:
                raw = [r for r in csv.DictReader(f) if r["sport"] == "NFL"]
            if not raw:
                raise PipelineError("capture has no NFL rows")
            found = capture_provenance_gaps(raw, fields)
            if found:           # capture layout, but not a complete feed capture: refused, never converted
                raise _refuse_capture_layout(path, found)
            kind, fmt = PUBLIC_FEED_CAPTURE, "capture_csv"
            if received:
                raise PipelineError("--received-at is for a manually supplied board; a Bovada capture carries "
                                    "its own snapshot times")
            if as_of and any(_inst(r["snapshot_as_of_utc"]) != _inst(as_of) for r in raw):
                raise PipelineError(f"conflicting quote times: --as-of {as_of} differs from the capture's own "
                                    "snapshot times; a capture's times are never overridden")
            pairs = [tuple(team_code(x) for x in r["description"].split(" @ ")) for r in raw]
            if not_before:
                nb = not_before
            else:
                times = [r["snapshot_as_of_utc"] for r in raw if (r["snapshot_as_of_utc"] or "").strip()]
                times = times or ([as_of] if as_of else [])
                if not times and not week:
                    raise PipelineError("a board with no quote time needs --week (a date is never guessed)")
                nb = min(_inst(t) for t in times).astimezone(CENTRAL).date() - timedelta(days=1) if times else None
            week = week or week_of_pairs(games, pairs, nb)
            sched = schedule_games(games, week)
            keep = []
            for r, p in zip(raw, pairs):
                if p in sched:
                    keep.append(r)
                elif r["event_id"] not in out_of_week:
                    out_of_week.append(r["event_id"])
            if not keep:
                raise PipelineError(f"no NFL game in the capture belongs to Week {week}")
            rows = [dict(r) for r in keep]      # the feed's own IDs and times, unchanged
            basis = {str(r["event_id"]): {BASIS_CAPTURE} for r in rows}
        else:
            if not {"game_key", "matchup", "market", "side", "line", "odds", "model"} <= fields:
                raise PipelineError("a .csv board must be a capture quotes.csv or ChatGPT's long quotes layout")
            kind, fmt = USER_PASTED, "chatgpt_quotes_csv"
            gd = parse_chatgpt_quotes(path)
            week = week or week_of_pairs(games, [(g["away"], g["home"]) for g in gd],
                                         not_before or Date.fromisoformat(min(
                                             g["gameday"] for g in games if g["season"] == str(SEASON)
                                             and g["game_type"] == "REG")))
            rows, basis = _capture_rows(gd, as_of, week, fmt, allow_missing)
    elif suffix in (".md", ".txt", ".json"):
        kind = USER_PASTED
        if suffix == ".json":
            fmt, gd = "board_json", parse_board_json(path.read_text(encoding="utf-8"))
        else:
            fmt, gd = "pipe_table", parse_pipe_table(path.read_text(encoding="utf-8"))
        if not week:
            raise PipelineError("a pasted board needs --week (NFL boards are a week, not a date)")
        rows, basis = _capture_rows(gd, as_of, week, fmt, allow_missing)
    else:
        raise PipelineError("board must be .csv (capture or ChatGPT long layout), .json (board rows) or .md/.txt "
                            "(pipe table)")
    if received:
        for r in rows:
            if r["snapshot_as_of_utc"] and _inst(r["snapshot_as_of_utc"]) > _inst(received):
                raise PipelineError(f"conflicting times: {r['description']} {r['market']} {r['side']} quote time "
                                    f"{r['snapshot_as_of_utc']} is after --received-at {received}")
    sched = schedule_games(games, week)
    by_event: dict[str, list[dict]] = {}
    for r in rows:
        by_event.setdefault(r["event_id"], []).append(r)
    per_game = {}
    for eid, rs in by_event.items():
        desc = rs[0]["description"]
        away, home = (team_code(x) for x in desc.split(" @ "))
        srow = sched.get((away, home))
        if srow is None:
            raise PipelineError(f"{desc}: not a Week {week} game in the schedule file")
        sched_start = schedule_start_utc(srow)
        # every side of one event must carry the same start (blank on some sides and set on others is a conflict too)
        starts = {(utc_iso(r["start_utc"], f"{desc} {r['market']} {r['side']} start") if (r["start_utc"] or "").strip()
                   else "") for r in rs}
        if len(starts) > 1:
            raise PipelineError(f"{desc} (event {eid}): conflicting start times across its sides "
                                f"{sorted(s or 'BLANK' for s in starts)}; a start time is never chosen silently")
        board_start = starts.pop() or None
        if board_start:
            source = START_BOVADA if kind == PUBLIC_FEED_CAPTURE else START_BOARD
        elif sched_start:
            for r in rs:
                r["start_utc"] = sched_start
            board_start, source = sched_start, START_SCHEDULE
        else:                   # kept, never guessed; the pipeline excludes it
            board_start, source = None, START_UNKNOWN
        for r in rs:            # a written copy of these rows names its start's source (and is never re-importable)
            r[START_SOURCE_COLUMN] = source
        # per-side quote times stay on the rows; the game's quote time is its latest side, or None if any is missing
        times = [r["snapshot_as_of_utc"] for r in rs]
        if all(times):
            q_max, q_min, receipt = max(times, key=_inst), min(times, key=_inst), RECEIPT_PRESENT
        else:
            q_max, q_min, receipt = None, None, MISSING_RECEIPT
        conflict = None
        if board_start and sched_start and source != START_SCHEDULE:
            gap = (_inst(board_start) - _inst(sched_start)).total_seconds()
            if abs(gap) > CONFLICT_SECONDS:
                conflict = {"board_start_utc": board_start, "schedule_start_utc": sched_start,
                            "board_minus_schedule_minutes": round(gap / 60, 1), "kept": "board"}
        known = [t for t in (board_start, sched_start) if t]
        earliest = min(known, key=_inst) if known else None
        started = _inst(q_max) >= _inst(earliest) if q_max and earliest else None
        if earliest and any(t and _inst(t) >= _inst(earliest) for t in times):
            started = True
        if kind == PUBLIC_FEED_CAPTURE:
            fresh = FRESH_CAPTURE
        elif started is False:
            fresh = FRESH_USER_PREGAME
        else:                   # started, or a quote/start time missing: pregame status cannot be asserted
            fresh = FRESH_UNVERIFIED
        per_game[eid] = dict(description=desc, away=away, home=home, start_utc=board_start,
                             start_source=source, schedule_start_utc=sched_start, start_conflict=conflict,
                             quote_as_of_utc=q_max, quote_as_of_utc_min=q_min,
                             quote_time_basis=sorted(basis.get(str(eid), set())), receipt_status=receipt,
                             freshness=fresh, started=started, earliest_start_utc=earliest)
    path_sha = sha(path)
    return dict(source_kind=kind, format=fmt, week=week, rows=rows, raw_path=path, raw_sha256=path_sha,
                as_of_utc=as_of, received_at_utc=received, received_at_basis=RECEIVED_BASIS if received else None,
                capture_layout_provenance_gaps=gaps, per_game=per_game, out_of_week_events=out_of_week)


__all__ = ["BASIS_AS_OF", "BASIS_CAPTURE", "BASIS_FILE", "BASIS_NONE", "CAPTURE_FIELDS", "FRESH_CAPTURE",
           "FRESH_UNVERIFIED", "FRESH_USER_PREGAME", "MISSING_RECEIPT", "PUBLIC_FEED_CAPTURE",
           "RECEIPT_PRESENT", "RECEIVED_BASIS", "STARTED", "START_BOARD", "START_BOVADA", "START_SCHEDULE",
           "START_SOURCE_COLUMN", "START_UNKNOWN", "USER_PASTED", "capture_provenance_gaps", "load_board", "parse_board_json",
           "parse_chatgpt_quotes", "parse_pipe_table", "schedule_start_utc", "team_code", "week_of_pairs",
           "write_capture"]
