"""Translate a verified Phase 4 NCAABB board export into shared-contract sheet rows.

Input is the already-exported, already-checked Phase 4 board payload
(``board.json`` written by ``gambling/betsheets/ncaabb_operational/export_board.py``) and the
run's ``board.csv`` (the pasted/receipt-bound quote board it was scored from). Output is one
``gambling.scoring.sheet.COLUMNS`` row per ``allContracts`` row, in payload order, for
``gambling.betsheets.ncaabb.master_sheet`` and the inline template adapter.

This module only reshapes. It never scores, never recomputes P/EV/Kelly, never changes a model
tier, never reads a database and never touches the network:

* 1:1 with ``allContracts``: unoffered, blocked, unscored, V4 not-evaluated and V5 shadow rows are
  all kept with their own status. Nothing is dropped, merged or sorted.
* Quote identity is validated against ``board.csv`` by exact ``game_id`` (matchup, Central tip,
  line and odds per market/side). Duplicate sides or an incomplete 12-rows-per-game inventory are
  errors, never silently repaired.
* Original authorization is a manually pasted board with unverified timing, so
  ``release_wager_authorized`` is always ``False``; a positive EV never changes that.
* ``four_*`` / ``year_*`` come ONLY from the verified original V4 history columns. Retrospective
  Similar / Retro-segment comparisons are carried as research-only text in ``comparison_note`` and
  are never turned into cash.
* Reviewed numeric Retrospective Similar / Retro-segment windows (when the payload carries a validated
  ``comparisons`` packet) are also carried per source row in the dedicated structured field
  ``comparison_cash``. They are research-only, separate from ``four_*`` / ``year_*``, and never summed.
* An optional prior positive-sheet CSV (``previous``, the ``board.positive.csv`` the daily run was given)
  is matched by the same ``(Game ID, Market, Side, Model)`` key delivery uses and yields ``prior_*``
  fields. A row without a match is labeled, never guessed.
"""
from __future__ import annotations

import csv
import json
import math
import re
from datetime import datetime
from pathlib import Path
from typing import Optional

from gambling.betsheets.ncaabb.running_cash import BASE_HEADERS
from gambling.models.base import BLOCKED, CONDITIONAL_SCORED, NOT_EVALUATED_BY_MODEL, UNSCORED
from gambling.scoring.sheet import CENTRAL, COLUMNS

RELEASES = {"V4": "NCAABB_V4_PROD_THROUGH2025", "V5": "NCAABB_V5_PROSPECTIVE_SHADOW"}
ROLES = {"V4": "CHAMPION", "V5": "SHADOW"}
MARKETS = {  # market -> (sides, line columns, odds columns) in board.csv
    "Spread": (("Away", "Home"), ("away_spread", "home_spread"), ("spread_away_odds", "spread_home_odds")),
    "Moneyline": (("Away", "Home"), (None, None), ("away_moneyline", "home_moneyline")),
    "Total": (("Over", "Under"), ("total_line", "total_line"), ("over_odds", "under_odds")),
}
MARKET_SOURCE = {"Spread": "spread", "Moneyline": "moneyline", "Total": "total"}
CSV_REQUIRED = {"game_id", "game_date", "start_time_utc", "tip", "away_team", "home_team",
                "away_spread", "home_spread", "spread_away_odds", "spread_home_odds", "away_moneyline",
                "home_moneyline", "total_line", "over_odds", "under_odds"}
PERIOD_PATTERNS = (r"4W bets", r"4W P&L \(\$\)", r"YTD bets( from (\d{4}-\d{2}-\d{2}))?",
                   r"YTD P&L \(\$\)( from (\d{4}-\d{2}-\d{2}))?")
EXTRA_KEYS = ("external_ev", "four_bets", "four_pnl", "year_bets", "year_pnl", "cash_as_of", "cash_start",
              "history_note", "comparison_note")
ROWS_PER_GAME = 12
PREVIOUS_REQUIRED = {"Game ID", "Market", "Side", "Model", "Line", "Odds", "EV"}
PRIOR_MATCHED, PRIOR_MISSING = "PREVIOUS_POSITIVE_ROW", "NO_PREVIOUS_POSITIVE_ROW"
WEEK_GATE_FROM = 8
WEEK_GATE_NOTE = "Week 8 transition uncertified. Any scores are inferred-week research only."
RESEARCH_ONLY = "Research only. Not verified original cash, not authorization, rows overlap, never add."


def _fail(message: str):
    raise ValueError("NCAABB board translation: " + message)


def _number(value, label: str) -> Optional[float]:
    """Board number or None. ``EVEN`` is +100 as in the Phase 4 export; anything non-finite is an error."""
    if value is None or value == "":
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        _fail(f"{label} is not a number: {value!r}")
    try:
        out = 100.0 if str(value).strip().upper() == "EVEN" else float(value)
    except ValueError:
        _fail(f"{label} is not a number: {value!r}")
    if not math.isfinite(out):
        _fail(f"{label} is not finite: {value!r}")
    return out


def _clean(x: Optional[float]):
    return int(x) if isinstance(x, float) and x.is_integer() else x


def _read_board(board_csv: Path) -> dict[str, dict]:
    with Path(board_csv).open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        missing = CSV_REQUIRED - set(reader.fieldnames or [])
        if missing:
            _fail("board.csv lacks required columns " + ", ".join(sorted(missing)))
        games: dict[str, dict] = {}
        for g in reader:
            gid = (g["game_id"] or "").strip()
            if not gid:
                _fail("board.csv row has no game_id")
            if gid in games:
                _fail(f"duplicate game_id in board.csv: {gid}")
            espn = (g.get("espn_game_id") or "").strip()
            if espn and gid != "ESPN_" + espn:
                _fail(f"game_id {gid} is not ESPN_{espn}")
            try:
                utc = datetime.fromisoformat(g["start_time_utc"].replace("Z", "+00:00"))
            except ValueError:
                _fail(f"{gid}: unparseable start_time_utc {g['start_time_utc']!r}")
            if utc.utcoffset() is None:
                _fail(f"{gid}: start_time_utc has no timezone")
            ct = utc.astimezone(CENTRAL)
            if ct.date().isoformat() != g["game_date"] or ct.strftime("%I:%M %p").lstrip("0") != g["tip"]:
                _fail(f"{gid}: tip {g['tip']!r} / date {g['game_date']!r} differ from UTC tip in board.csv")
            g["_ct"] = ct.strftime("%Y-%m-%d %I:%M %p CT")
            games[gid] = g
    if not games:
        _fail("board.csv is empty")
    return games


def _header_map(headers) -> dict[str, int]:
    """Validate the actual payload header schema; return name -> column index (period columns by role)."""
    if not isinstance(headers, list) or tuple(headers[:len(BASE_HEADERS)]) != BASE_HEADERS:
        _fail("payload headers do not start with the 26 Phase 4 board headers")
    index = {h: i for i, h in enumerate(BASE_HEADERS)}
    extra = headers[len(BASE_HEADERS):]
    if extra:
        if len(extra) != len(PERIOD_PATTERNS):
            _fail("payload has an unexpected number of period headers")
        starts = set()
        for role, pattern, header, i in zip(("four_bets", "four_pnl", "year_bets", "year_pnl"), PERIOD_PATTERNS,
                                            extra, range(len(BASE_HEADERS), len(headers))):
            m = re.fullmatch(pattern, header)
            if not m:
                _fail(f"unexpected period header {header!r}")
            index[role] = i
            if role.startswith("year") and m.group(2):
                starts.add(m.group(2))
        if len(starts) > 1:
            _fail("YTD headers disagree on the reporting start")
        index["_ytd_header_start"] = starts.pop() if starts else None
    return index


def _money(x: Optional[float]) -> str:
    return "unavailable" if x is None else f"{'-' if x < 0 else '+'}${abs(x):,.2f}"


def _cohort(bets, pnl) -> str:
    return "unavailable" if bets is None else f"{int(bets)} bets {_money(pnl)}"


def _comparison_note(values) -> str:
    if not values or all(v is None for v in values):
        return (RESEARCH_ONLY + " Retrospective comparison unavailable "
                "(blocked, unscored or no matching cohort).")
    return (f"{RESEARCH_ONLY} Retro segment 4W: {_cohort(values[0], values[1])}; "
            f"YTD: {_cohort(values[2], values[3])}. Similar 4W: {_cohort(values[4], values[5])}; "
            f"YTD: {_cohort(values[6], values[7])}.")


def _comparisons(payload: dict, headers: list, count: int):
    if "comparisons" not in payload:
        return None
    values = payload["comparisons"]
    expected = [g + " " + f for g in ("Retro segment", "Similar") for f in headers[26:30]]
    if len(headers) != 30 or payload.get("comparisonHeaders") != expected:
        _fail("comparison headers do not match the board's period headers")
    if not isinstance(values, list) or len(values) != count or any(
            not isinstance(v, list) or len(v) != 8 for v in values):
        _fail("comparisons are not one 8-value list per contract")
    return values


def _window(bets, pnl) -> Optional[dict]:
    """One comparison window ``{"bets", "pnl"}``; None when either value is missing or no ticket matched."""
    b, p = _number(bets, "comparison bets"), _number(pnl, "comparison P&L")
    if b is None or p is None:
        return None
    if b < 0 or not float(b).is_integer():
        _fail(f"comparison bet count is not a non-negative integer: {bets!r}")
    return None if b == 0 else {"bets": int(b), "pnl": round(p, 2)}


def _comparison_cash(values) -> dict:
    """Structured research windows from one 8-value comparison list (Retro segment 4W/YTD, Similar 4W/YTD)."""
    return {"matched": {"four": _window(values[0], values[1]), "year": _window(values[2], values[3])},
            "similar": {"four": _window(values[4], values[5]), "year": _window(values[6], values[7])}}


def _read_previous(path: Path) -> dict[tuple, dict]:
    """Prior positive CSV keyed like delivery: ``(Game ID, Market, Side, Model)``; duplicates are errors."""
    with Path(path).open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        missing = PREVIOUS_REQUIRED - set(reader.fieldnames or [])
        if missing:
            _fail("previous CSV lacks required columns " + ", ".join(sorted(missing)))
        out: dict[tuple, dict] = {}
        for r in reader:
            key = tuple((r[k] or "").strip() for k in ("Game ID", "Market", "Side", "Model"))
            if not all(key):
                _fail("previous CSV row has a missing identity field")
            if key in out:
                _fail("duplicate identity in previous CSV: " + " / ".join(key))
            out[key] = r
    return out


def _history_notes(payload: dict, index: dict):
    """Tracked-cash labels from the verified coverage block; None-valued without one."""
    coverage = payload.get("cashCoverage")
    if not coverage:
        return None, "No verified original account history is attached to this board.", None
    year_start = coverage.get("yearStart")
    header_start = index.get("_ytd_header_start")
    if header_start and header_start != year_start:
        _fail(f"YTD header start {header_start} differs from verified coverage start {year_start}")
    base = (f"Verified original V4 history only (Bovada settled ledger through {payload.get('cashAsOf')}, "
            f"cutoff {coverage.get('cutoff')}). 4W from {coverage.get('first')} to "
            f"{coverage.get('stopExclusive')} (exclusive). Tracked YTD from {year_start} CT"
            f"{'' if coverage.get('yearComplete') else ', coverage incomplete'}. "
            "Retrospective comparisons are never added.")
    return year_start, base, bool(coverage.get("yearComplete"))


def translate(payload: dict, board_csv: Path, previous: Optional[Path] = None) -> list[dict]:
    """Shared-contract rows, one per ``payload['allContracts']`` row, in payload order. No scoring.

    ``previous`` is the optional prior positive CSV (manual ``--previous``); it only adds ``prior_*`` fields.
    """
    if not isinstance(payload, dict):
        _fail("payload is not an object")
    headers = payload.get("headers")
    rows = payload.get("allContracts")
    index = _header_map(headers)
    if not isinstance(rows, list) or any(not isinstance(r, list) or len(r) != len(headers) for r in rows):
        _fail("allContracts rows do not match the header width")
    games = _read_board(board_csv)
    if len(rows) != ROWS_PER_GAME * len(games):
        _fail(f"expected {ROWS_PER_GAME * len(games)} contracts for {len(games)} games, got {len(rows)}")
    if payload.get("boardDate") not in {g["game_date"] for g in games.values()}:
        _fail("payload boardDate is not a board.csv game_date")
    comparisons = _comparisons(payload, headers, len(rows))
    cash_start, base_note, year_complete = _history_notes(payload, index)
    receipts = {r[0]: r for r in payload.get("receipts", [])}
    prior_rows = None if previous is None else _read_previous(previous)
    try:
        inferred = any(int(g.get("season_week") or 0) >= WEEK_GATE_FROM for g in games.values())
    except ValueError:
        _fail("board.csv season_week is not an integer")

    def col(row, name):
        return row[index[name]]

    out, seen, per_game = [], set(), {}
    for n, row in enumerate(rows):
        gid, market, side, label = col(row, "Game ID"), col(row, "Market"), col(row, "Side"), col(row, "Model")
        where = f"row {n} ({gid} {market} {side} {label})"
        g = games.get(gid)
        if g is None:
            _fail(f"{where}: game_id not in board.csv")
        if label not in RELEASES or market not in MARKETS or side not in MARKETS[market][0]:
            _fail(f"{where}: unknown model, market or side")
        key = (gid, market, side, label)
        if key in seen:
            _fail(f"{where}: duplicate side")
        seen.add(key)
        per_game[gid] = per_game.get(gid, 0) + 1
        if col(row, "Matchup") != f"{g['away_team']} / {g['home_team']}" or col(row, "Tip CT") != g["tip"]:
            _fail(f"{where}: matchup or tip differs from board.csv")
        i = MARKETS[market][0].index(side)
        line_col, odds_col = MARKETS[market][1][i], MARKETS[market][2][i]
        csv_line = _number(g[line_col], line_col) if line_col else None
        csv_odds = _number(g[odds_col], odds_col)
        line, odds = _number(col(row, "Line"), "Line"), _number(col(row, "Odds"), "Odds")
        if line != csv_line or odds != csv_odds:
            _fail(f"{where}: line/odds differ from board.csv ({line}, {odds} vs {csv_line}, {csv_odds})")
        team = g["away_team" if side in ("Away", "Over") else "home_team"]
        selection = side if market == "Total" else team
        bet = f"{side} {line:g}" if market == "Total" else (
            f"{team} ML" if market == "Moneyline" else f"{team} {line:+g}")
        if col(row, "Bet") != bet:
            _fail(f"{where}: bet text {col(row, 'Bet')!r} differs from {bet!r}")

        board_status = col(row, "Status")
        ev, p = _number(col(row, "EV"), "EV"), _number(col(row, "Conditional P(win)"), "P(win)")
        p_push, full = _number(col(row, "Push P"), "Push P"), _number(col(row, "Full Kelly"), "Full Kelly")
        adjusted = _number(col(row, "Adjusted Kelly"), "Adjusted Kelly")
        tier = col(row, "Original tier")
        reason = None
        if odds is None:
            if board_status != "NOT OFFERED" or ev is not None:
                _fail(f"{where}: unoffered side must be NOT OFFERED with no EV")
            status, model_status, reason = "QUOTE_NOT_OFFERED", None, board_status
        elif board_status.startswith("BLOCKED - "):
            status = model_status = BLOCKED
            reason = board_status.removeprefix("BLOCKED - ")
        elif board_status.startswith("UNSCORED - "):
            status = model_status = UNSCORED
            reason = board_status.removeprefix("UNSCORED - ")
        elif board_status == "NOT EVALUATED BY MODEL":
            status = model_status = NOT_EVALUATED_BY_MODEL
            tier = tier or "NONE"
        elif board_status.startswith("RESEARCH ONLY - "):
            status, model_status = "RESEARCH_ONLY", CONDITIONAL_SCORED
            reason = board_status.removeprefix("RESEARCH ONLY - ")
            if ev is None or p is None or not 0 <= p <= 1:
                _fail(f"{where}: scored row lacks EV or a valid conditional probability")
        else:
            _fail(f"{where}: unknown status {board_status!r}")
        if status not in ("RESEARCH_ONLY",) and ev is not None:
            _fail(f"{where}: {status} row carries an EV")

        four_bets = four_pnl = year_bets = year_pnl = None
        if "four_bets" in index:
            four_bets, four_pnl = col(row, "four_bets"), col(row, "four_pnl")
            year_bets, year_pnl = col(row, "year_bets"), col(row, "year_pnl")
        level = col(row, "Cash attribution level")
        notes = [base_note]
        if cash_start is not None:
            if ev is None:
                notes.append("History unavailable for blocked or unscored contracts.")
            elif label == "V5":
                notes.append("Shadow only. Original verified cash is unavailable.")
            elif not year_complete:
                notes.append("Incomplete reporting coverage.")
            elif year_pnl is None:
                notes.append("No verified original tickets in this segment for the reporting period.")
            if level:
                notes.append(f"Attribution: {level}.")
        t = receipts.get(gid)
        if t is not None and t[1] != g["start_time_utc"]:
            _fail(f"{where}: receipt tip differs from board.csv")

        prior = {}
        if prior_rows is not None:
            p = prior_rows.get((gid, market, side, label))
            prior = (dict(prior_line=_number(p["Line"], "previous Line"), prior_odds=_number(p["Odds"], "previous Odds"),
                          prior_ev=_number(p["EV"], "previous EV"), prior_bet=(p.get("Bet") or None),
                          prior_status=PRIOR_MATCHED) if p is not None else dict(prior_status=PRIOR_MISSING))
        source = g.get(MARKET_SOURCE[market] + "_source") or None
        pushes = "ZERO_BY_LINE" if (market == "Moneyline" or (line is not None and line % 1)) else None
        contract = dict.fromkeys(COLUMNS)
        contract.update(
            sport="NCAABB", event_id=gid, start_time_utc=g["start_time_utc"], start_time_ct=g["_ct"],
            away=g["away_team"], home=g["home_team"], market=market, side=side, selection=selection,
            line=line, american_odds=_clean(odds),
            bookmaker="Bovada" if source and "Bovada" in source else None,
            quote_status=("NOT_OFFERED" if odds is None else
                          "UNVERIFIED_PASTED" if (g.get("capture_state") or "") == "unverified" else
                          "OFFERED_" + (g.get("capture_state") or "UNKNOWN").upper()),
            model_release_id=RELEASES[label], release_role=ROLES[label], release_scoring_authority=None,
            release_wager_authorized=False,  # original manual pasted-board authorization is unverified
            model_status=model_status, status_reason=reason, original_tier=tier,
            probability_basis="conditional" if p is not None else None,
            push_probability_status=(None if ev is None and p_push is None else pushes or
                                     ("MODEL" if label == "V4" else "V4_ESTIMATE_REUSED")),
            p_win=p, p_push=p_push, p_win_given_decisive=p,
            ev=ev, ev_basis=col(row, "EV basis"), full_kelly=full, adjusted_kelly=adjusted,
            adjusted_kelly_method="RELEASE_METHOD_AS_RECORDED" if adjusted is not None and label == "V4" else None,
            adjusted_kelly_null_reason=None if adjusted is not None else (
                "V5 adjusted Kelly unavailable" if label == "V5" else "not scored or no recorded value"),
            status=status, new_vs_previous=col(row, "New vs previous"),
            structural_segment=col(row, "Structural segment"),
            # Extra keys for master_sheet / the inline template adapter.
            external_ev=_number(col(row, "T-Rank EV"), "T-Rank EV"),
            four_bets=four_bets, four_pnl=four_pnl, year_bets=year_bets, year_pnl=year_pnl,
            cash_as_of=payload.get("cashAsOf") if cash_start is not None else None, cash_start=cash_start,
            history_note=" ".join(notes),
            comparison_note=None if comparisons is None else _comparison_note(comparisons[n]),
            comparison_cash=None if comparisons is None else _comparison_cash(comparisons[n]),
            week_gate_note=WEEK_GATE_NOTE if inferred else None,
            # Retained board fields.
            model_label=label, board_status=board_status, bet=bet, original_authorization="MANUAL_UNVERIFIED",
            cash_attribution_level=level, history_bets=col(row, "Historical bets"),
            history_stake=col(row, "Historical stake ($)"), history_pnl_per_bet=col(row, "Historical P&L per bet ($)"),
            history_roi=col(row, "Historical ROI"), history_cash_pnl=col(row, "Historical cash P&L ($)"),
            espn_game_id=(g.get("espn_game_id") or None), season_week=(g.get("season_week") or None),
            neutral_site=(g.get("neutral_site") or None), tip_source=(g.get("tip_source") or None),
            quote_source=source, quote_time_status=g.get(MARKET_SOURCE[market] + "_time_status") or None,
            trank_forecast_status=t[4] if t is not None else None,
            **prior,
        )
        out.append(contract)
    if any(c != ROWS_PER_GAME for c in per_game.values()) or per_game.keys() != games.keys():
        _fail("every board.csv game needs exactly 12 contracts (3 markets x 2 sides x 2 models)")
    positive = [r for r in rows if (_number(col(r, "EV"), "EV") or 0) > 0]
    if payload.get("positiveSignals") is not None and payload["positiveSignals"] != positive:
        _fail("positiveSignals are not the positive-EV rows of allContracts")
    json.dumps(out, allow_nan=False)  # fail early on non-finite values
    return out
