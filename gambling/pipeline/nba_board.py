"""NBA board intake for ``python -m gambling daily NBA`` (migration step N3).

One intake path for every way a board arrives:

* ``PUBLIC_FEED_CAPTURE``: a Bovada capture ``quotes.csv`` (``gambling fetch``); price IDs and timestamps from the feed.
* ``USER_PASTED``: lines the user supplied by hand, as
  - ``.json``: the frozen scorer's 12-field rows or objects (``nba_runtime`` format; optional ``start_utc``/``event_id``);
  - ``.txt`` / ``.md``: a pipe table ``| Game | Away spread | Home spread | Away ML | Home ML | Total |`` with rows
    like ``| ORL @ WAS | -4 (-105) | +4 (-115) | -165 | +140 | 218.5 O/U -110 |`` (team abbreviations or full names;
    an optional ``Tip`` column with an ISO UTC time).

A pasted board is converted to the capture layout so scoring, the sheet and the full-market layer see exactly the
same inputs as for a capture (N3 exit criterion). Rules:

* ``--as-of`` (UTC time the lines were read) is required for a pasted board; it is recorded as user-asserted.
* Start times: taken from the board when given, else joined from the ESPN scoreboard observations already stored in
  ``gambling.sqlite`` (source named), else left **unknown**. A time is never invented.
* A quote read at or after a known tip is refused (pregame only). With an unknown tip the board is scored but its
  freshness is ``HISTORICAL_OR_UNVERIFIED``.
* Incomplete games retain absent sides. Only paired pregame markets can enter V3 research.
* The raw supplied file is stored unchanged in the run folder and hashed.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from gambling.pipeline.common import CENTRAL, PipelineError

PUBLIC_FEED_CAPTURE, USER_PASTED = "PUBLIC_FEED_CAPTURE", "USER_PASTED"
FRESH_CAPTURE = "CAPTURE_TIMESTAMPED"
FRESH_USER_PREGAME = "USER_ASSERTED_PREGAME"
FRESH_UNVERIFIED = "HISTORICAL_OR_UNVERIFIED"
START_FROM_BOARD, START_FROM_CAPTURE, START_FROM_ESPN, START_UNKNOWN = (
    "BOARD", "BOVADA_CAPTURE", "ESPN_SCOREBOARD", "UNKNOWN_NOT_SUPPLIED")

CAPTURE_FIELDS = ["sport", "event_id", "description", "start_utc", "live", "physical_game", "market", "side",
                  "selection", "line", "odds_american", "odds_decimal", "quote_status", "status_detail", "market_id",
                  "outcome_id", "price_id", "snapshot_as_of_utc", "cdn_age_seconds", "source_attempt_id",
                  "source_variant"]

# Bovada/common abbreviations -> team names used by the frozen history. LAC maps to one Clippers spelling; the
# split-identity rule (nba_runtime.normalize_team_identity) then decides, exactly as for a JSON board.
TEAM_ABBR = {
    "ATL": "Atlanta Hawks", "BOS": "Boston Celtics", "BKN": "Brooklyn Nets", "BRK": "Brooklyn Nets",
    "CHA": "Charlotte Hornets", "CHO": "Charlotte Hornets", "CHI": "Chicago Bulls", "CLE": "Cleveland Cavaliers",
    "DAL": "Dallas Mavericks", "DEN": "Denver Nuggets", "DET": "Detroit Pistons", "GSW": "Golden State Warriors",
    "GS": "Golden State Warriors", "HOU": "Houston Rockets", "IND": "Indiana Pacers", "LAC": "LA Clippers",
    "LAL": "Los Angeles Lakers", "MEM": "Memphis Grizzlies", "MIA": "Miami Heat", "MIL": "Milwaukee Bucks",
    "MIN": "Minnesota Timberwolves", "NOP": "New Orleans Pelicans", "NO": "New Orleans Pelicans",
    "NYK": "New York Knicks", "NY": "New York Knicks", "OKC": "Oklahoma City Thunder", "ORL": "Orlando Magic",
    "PHI": "Philadelphia 76ers", "PHX": "Phoenix Suns", "PHO": "Phoenix Suns", "POR": "Portland Trail Blazers",
    "SAC": "Sacramento Kings", "SAS": "San Antonio Spurs", "SA": "San Antonio Spurs", "TOR": "Toronto Raptors",
    "UTA": "Utah Jazz", "UTAH": "Utah Jazz", "WAS": "Washington Wizards", "WSH": "Washington Wizards",
}


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _utc(v: str, what: str) -> str:
    try:
        t = datetime.fromisoformat(str(v).strip().replace("Z", "+00:00"))
    except ValueError:
        raise PipelineError(f"{what}: not an ISO timestamp ({v!r})") from None
    if t.utcoffset() is None:
        raise PipelineError(f"{what}: timestamp needs a UTC offset ({v!r})")
    return t.astimezone(timezone.utc).isoformat()


def _team(tok: str) -> str:
    tok = tok.strip()
    return TEAM_ABBR.get(tok.upper(), tok)


_PRICE = r"([+-]?\d+(?:\.\d+)?)\s*\(\s*([+-]?\d+)\s*\)"


def parse_pipe_table(text: str, date: str) -> list[dict]:
    """Game objects (nba_runtime JSON object form) from a markdown pipe table; strict, no guessing."""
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
        away, home = _team(m.group(1)), _team(m.group(2))
        sa, sh = re.fullmatch(_PRICE, cells[1]), re.fullmatch(_PRICE, cells[2])
        tot = re.fullmatch(r"(\d+(?:\.\d+)?)\s*O/U\s*([+-]?\d+)(?:\s*/\s*([+-]?\d+))?", cells[5], re.I)
        blank = {"", "-", "—"}
        if any(not match and cell not in blank for match, cell in
               ((sa, cells[1]), (sh, cells[2]), (tot, cells[5]))):
            raise PipelineError(f"table row {n} ({cells[0]}): cannot read spread/total cells {cells[1:3] + [cells[5]]}")
        if sa and sh and abs(float(sa.group(1)) + float(sh.group(1))) > 1e-9:
            raise PipelineError(f"table row {n} ({cells[0]}): away/home spreads are not mirror images")

        def ml(cell):
            if cell in blank:
                return None
            if not re.fullmatch(r"[+-]?\d+", cell):
                raise PipelineError(f"table row {n}: invalid moneyline {cell!r}")
            return float(cell)

        g = dict(date=date, away=away, home=home,
                 away_spread=float(sa[1]) if sa else -float(sh[1]) if sh else None,
                 away_spread_odds=float(sa[2]) if sa else None, home_spread_odds=float(sh[2]) if sh else None,
                 away_ml=ml(cells[3]), home_ml=ml(cells[4]), total=float(tot[1]) if tot else None,
                 over_odds=float(tot[2]) if tot else None, under_odds=float(tot[3] or tot[2]) if tot else None)
        if tip_col is not None and tip_col < len(cells) and cells[tip_col]:
            g["start_utc"] = cells[tip_col]
        out.append(g)
    return out


def _espn_starts(scoring_db: Optional[Path], slate: str) -> dict:
    """{(away, home): (start_utc, capture_id)} from stored ESPN scoreboard observations for the slate date."""
    if not scoring_db or not Path(scoring_db).is_file():
        return {}
    con = sqlite3.connect(f"file:{Path(scoring_db).resolve().as_posix()}?mode=ro", uri=True)
    try:
        if not con.execute("SELECT 1 FROM sqlite_master WHERE name='espn_result_observations'").fetchone():
            return {}
        out = {}
        for start, cap, away, home in con.execute(
                "SELECT start_utc, capture_id, away_team, home_team FROM espn_result_observations "
                "WHERE sport='NBA' AND game_date=? AND start_utc IS NOT NULL ORDER BY capture_id", (slate,)):
            out[(away, home)] = (_utc(start, "ESPN start_utc"), cap)   # latest capture wins
        return out
    finally:
        con.close()


def _clippers(name: str) -> set:
    al = {"LA Clippers", "Los Angeles Clippers"}
    return al if name in al else {name}


def load_board(path: Path, *, as_of_utc: Optional[str], slate: str, scoring_db: Optional[Path]) -> dict:
    """Read any supported board into a capture-layout row list plus provenance.

    Returns dict(source_kind, format, rows (capture dicts), raw_path, raw_sha256, as_of_utc, start_sources,
    freshness, unknown_start_games).
    """
    from gambling.pipeline import nba_runtime as rt
    path = Path(path)
    if not path.is_file():
        raise PipelineError(f"board file not found: {path}")
    suffix = path.suffix.lower()
    if suffix == ".csv":
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if not {"sport", "event_id", "price_id", "snapshot_as_of_utc"} <= set(reader.fieldnames or []):
                raise PipelineError("a .csv board must be a capture quotes.csv (sport, event_id, price_id, ...)")
        return dict(source_kind=PUBLIC_FEED_CAPTURE, format="capture_csv", rows=None, raw_path=path,
                    raw_sha256=sha(path), as_of_utc=None, start_sources={}, freshness=FRESH_CAPTURE,
                    unknown_start_games=[])
    if not as_of_utc:
        raise PipelineError("--as-of (UTC time the lines were read) is required for a pasted board")
    as_of = _utc(as_of_utc, "--as-of")
    if suffix == ".json":
        games_obj = json.loads(path.read_text(encoding="utf-8"))
        fmt = "scorer_json"
    elif suffix in (".txt", ".md"):
        games_obj = parse_pipe_table(path.read_text(encoding="utf-8"), slate)
        fmt = "pipe_table"
    else:
        raise PipelineError("board must be .csv (capture), .json (scorer rows) or .txt/.md (pipe table)")
    tmp = json.dumps(games_obj)
    try:
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "board.json"
            p.write_text(tmp, encoding="utf-8")
            _games, cap, board_date = rt.quotes_from_json(p, as_of, allow_incomplete=True)
    except rt.RuntimeInputError as exc:
        raise PipelineError(f"board: {exc}") from None
    if board_date != slate:
        raise PipelineError(f"board is for {board_date}, not the slate {slate}")
    espn = _espn_starts(scoring_db, slate)
    sources, unknown = {}, []
    for game in dict.fromkeys(q["description"] for q in cap):
        qs = [q for q in cap if q["description"] == game]
        if qs[0]["start_utc"]:
            sources[game] = START_FROM_BOARD
            continue
        away, home = game.split(" @ ")
        hit = [v for (a, h), v in espn.items() if a in _clippers(away) and h in _clippers(home)]
        if len(hit) == 1:
            start, cap_id = hit[0]
            if start <= as_of:
                raise PipelineError(f"{game}: lines read at/after the ESPN tip ({as_of} >= {start}); pregame only")
            for q in qs:
                q["start_utc"] = start
            sources[game] = f"{START_FROM_ESPN} ({cap_id})"
        else:
            sources[game] = START_UNKNOWN
            unknown.append(game)
    rows = []
    for q in cap:
        o = q["odds_american"]
        missing = q["quote_status"] == "MISSING_QUOTE"
        rows.append({**dict.fromkeys(CAPTURE_FIELDS, ""), **{k: q[k] for k in (
            "sport", "event_id", "description", "start_utc", "market", "side", "selection", "snapshot_as_of_utc")},
            "line": "" if q["line"] in ("", None) else f"{float(q['line']):.1f}", "odds_american": "" if o is None else f"{o:g}",
            "odds_decimal": "" if o is None else f"{1 + (o / 100 if o > 0 else 100 / -o):.6f}", "live": "0", "physical_game": "1",
            # offered as asserted by the user; the separate freshness/verification fields carry the caveat
            "quote_status": "MISSING_QUOTE" if missing else "OFFERED_PREGAME", "status_detail": "USER_SUPPLIED_UNVERIFIED",
            "source_attempt_id": "USER_PASTED", "source_variant": f"user_pasted_{fmt}"})
    return dict(source_kind=USER_PASTED, format=fmt, rows=rows, raw_path=path, raw_sha256=sha(path),
                as_of_utc=as_of, start_sources=sources,
                freshness=FRESH_UNVERIFIED if unknown else FRESH_USER_PREGAME, unknown_start_games=unknown)


def write_capture(rows: list[dict], dest: Path) -> None:
    with open(dest, "x", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAPTURE_FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def games_from_capture_rows(rows: list[dict], slate: str) -> list[list]:
    """Scorer 12-field rows from complete six-side boards (pasted boards: start time may be unknown)."""
    by: dict = {}
    for r in rows:
        by.setdefault(r["description"], {})[(r["market"], r["side"])] = r
    out = []
    for game, gg in by.items():
        if len(gg) != 6 or any(q["quote_status"] != "OFFERED_PREGAME" for q in gg.values()):
            continue
        away, home = game.split(" @ ")
        f = lambda m, s, k: float(gg[(m, s)][k])  # noqa: E731
        out.append([slate, game, away, home, f("Spread", "Away", "line"), f("Spread", "Away", "odds_american"),
                    f("Spread", "Home", "odds_american"), f("Moneyline", "Away", "odds_american"),
                    f("Moneyline", "Home", "odds_american"), f("Total", "Over", "line"),
                    f("Total", "Over", "odds_american"), f("Total", "Under", "odds_american")])
    return out


__all__ = ["CAPTURE_FIELDS", "FRESH_CAPTURE", "FRESH_UNVERIFIED", "FRESH_USER_PREGAME", "PUBLIC_FEED_CAPTURE",
           "TEAM_ABBR", "USER_PASTED", "games_from_capture_rows", "load_board", "parse_pipe_table", "write_capture"]
