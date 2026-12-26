"""4W / YTD reconciled cash for the NCAAFB daily sheet.

Cash comes only from settled, reconciled original pre-bet links (``gambling.accounts.sheet_links.signal_links``)
grouped by release, market and segment, with the shared window rules in ``gambling.accounts.cash_windows``.
A cohort is never filled from account-wide, retrospective or simulated results. Any state that cannot be verified
(no link run, stale import, no ticket linked, incomplete coverage) leaves the figures empty and says why.

The accounts database is private and read-only here. A failure to read it never blocks the daily run.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Callable, Optional

from ...accounts.cash_windows import FIELDS, HEADERS, windows
from ...accounts.ncaafb_rows import segment_of
from ...accounts.sheet_links import signal_links

CASH_STATUS = "cash_window_status"
VERIFIED = ("VERIFIED", "VERIFIED_TRACKED")   # TRACKED: verified from the first reconciled export date
LINKED = "VERIFIED_PREBET_LINK_WINDOWS"
NOT_LINKED = "NO_VERIFIED_PREBET_LINK"


def _number(value) -> Optional[float]:
    try:
        return None if value in (None, "") else float(value)
    except (TypeError, ValueError):
        return None


def is_signal(row: dict) -> bool:
    """A positive numerically scored EV is the only row type a linked ticket can be credited to."""
    ev = _number(row.get("ev"))
    return row.get("numeric_score_status") == "SCORED_EV" and ev is not None and ev > 0


def load(accounts_db: Optional[Path]) -> tuple[Optional[dict], str]:
    """(actual context for ``windows``, status). ``None`` context when nothing verifiable is available."""
    if accounts_db is None or not Path(accounts_db).is_file():
        return None, "ACCOUNTS_DB_NOT_FOUND"
    try:
        links = signal_links(Path(accounts_db))
    except (OSError, ValueError, KeyError, sqlite3.Error) as exc:
        return None, f"ACCOUNTS_DB_UNREADABLE:{type(exc).__name__}"
    if links is None:
        return None, "NO_LINK_RUN"
    return {"sheet_links": links, "run_id": links.get("accounts_run_id")}, "LINK_RUN_READ"


def row_windows(actual: Optional[dict], row: dict) -> dict:
    """The shared window fields for one ledger row (all ``None`` plus a status when unavailable)."""
    if actual is None:
        return {**dict.fromkeys(FIELDS), "4w_status": NOT_LINKED, "ytd_status": NOT_LINKED}
    key = (row["model_version"], row["market"], segment_of(row)) if is_signal(row) else None
    return windows(actual, key, row.get("quote_as_of_utc"))


def apply(rows: list[dict], accounts_db: Optional[Path]) -> tuple[list[dict], dict]:
    """Copies of ``rows`` with the shared cash-window columns, and a summary for the run receipt.

    The legacy ``cash_bets`` / ``cash_pnl`` / ``cash_pnl_per_bet`` columns carry the YTD window of the same cohort
    only when it is VERIFIED, and ``cash_attribution_status`` changes only for those rows."""
    actual, status = load(accounts_db)
    out, verified = [], 0
    for r in rows:
        w = row_windows(actual, r)
        item = dict(r)
        item.update({h: w[k] for h, k in zip(HEADERS, FIELDS)})
        item[CASH_STATUS] = f"4W {w['4w_status']} · YTD {w['ytd_status']}"
        if w["ytd_status"] in VERIFIED or w["4w_status"] in VERIFIED:
            verified += 1
            item["cash_attribution_status"] = LINKED
            if w["ytd_status"] in VERIFIED:
                item["cash_bets"], item["cash_pnl"] = w["ytd_bets"], w["ytd_pnl"]
                item["cash_pnl_per_bet"] = round(w["ytd_pnl"] / w["ytd_bets"], 2) if w["ytd_bets"] else None
            item["cash_coverage"] = (f"{item[CASH_STATUS]} · YTD from {w['ytd_start_ct']} · through {w['cutoff_utc']}"
                                     f" · import {w['import_id']}")
        out.append(item)
    summary = dict(status=status, rows_with_verified_cash=verified,
                   accounts_run=(actual or {}).get("run_id"),
                   blocked=((actual or {}).get("sheet_links") or {}).get("blocked"))
    return out, summary


CASH_SHEET = "Account cash"
COVERAGE_SHEET = "Cash link coverage"
NOTE = ("Cohort figures: settled, reconciled original pre-bet links by release, market and segment, one settlement per "
        "ticket. Overlapping cohorts are never added. Account-wide, retrospective and simulated returns are excluded.")


def link_counts(accounts_db: Optional[Path], link_run_id) -> list[dict]:
    """NCAAFB tickets of one link run by attribution class and reason (primary link per ticket), read-only."""
    if accounts_db is None or link_run_id is None or not Path(accounts_db).is_file():
        return []
    try:
        con = sqlite3.connect(f"file:{Path(accounts_db).as_posix()}?mode=ro", uri=True)
        try:
            return [dict(zip(("Attribution class", "Reason", "Tickets"), r)) for r in con.execute(
                "SELECT attribution_class, reason_code, COUNT(*) FROM ticket_sheet_links "
                "WHERE link_run_id=? AND sport='NCAAFB' AND is_primary=1 GROUP BY 1,2 ORDER BY 3 DESC, 1, 2",
                (link_run_id,))]
        finally:
            con.close()
    except (OSError, sqlite3.Error):
        return []


def report_tables(rows: list[dict], accounts_db: Optional[Path]) -> dict:
    """Workbook sheets that state the cash cohorts and the link coverage behind every 4W / YTD cell."""
    actual, status = load(accounts_db)
    if actual is None:
        table = [{"Release": "—", "Market": "—", "Segment": "—", "Positive EV rows": sum(is_signal(r) for r in rows),
                  "4W status": status, "YTD status": status}]
        return {CASH_SHEET: table, COVERAGE_SHEET: [
            {"Attribution class": "TOTAL", "Reason": status, "Tickets": None},
            {"Attribution class": "NOTE", "Reason": NOTE, "Tickets": None}]}
    cohorts: dict = {}
    for r in rows:
        if is_signal(r):
            key = (r["model_version"], r["market"], segment_of(r))
            entry = cohorts.setdefault(key, dict(rows=0, quote=r.get("quote_as_of_utc")))
            entry["rows"] += 1
    links = (actual or {}).get("sheet_links") or {}
    for item in links.get("links", []):
        cohorts.setdefault((item["release_id"], item["market"], item["segment"]), dict(rows=0, quote=None))
    table = []
    for key, entry in sorted(cohorts.items()):
        w = row_windows(actual, dict(model_version=key[0], market=key[1], segment=key[2], tier=key[2], ev="1",
                                     numeric_score_status="SCORED_EV", quote_as_of_utc=entry["quote"]
                                     or max((r.get("quote_as_of_utc") or "" for r in rows), default="")))
        table.append({"Release": key[0], "Market": key[1], "Segment": key[2], "Positive EV rows": entry["rows"],
                      "4W start CT": w["4w_start_ct"], "4W end CT": w["4w_end_ct"], "4W bets": w["4w_bets"],
                      "4W P&L ($)": w["4w_pnl"], "4W status": w["4w_status"], "YTD start CT": w["ytd_start_ct"],
                      "YTD bets": w["ytd_bets"], "YTD P&L ($)": w["ytd_pnl"], "YTD status": w["ytd_status"],
                      "Cash cutoff UTC": w["cutoff_utc"], "Import": w["import_id"], "Link run": w["link_run_id"]})
    if not table:
        table = [{"Release": "—", "Market": "—", "Segment": "—", "Positive EV rows": 0, "4W status": status,
                  "YTD status": status}]
    coverage = link_counts(accounts_db, links.get("link_run_id"))
    coverage.append({"Attribution class": "TOTAL", "Reason": status, "Tickets": sum(c["Tickets"] for c in coverage)})
    coverage.append({"Attribution class": "NOTE", "Reason": NOTE, "Tickets": None})
    return {CASH_SHEET: table, COVERAGE_SHEET: coverage}


def cell(row: dict, label: str) -> Optional[dict]:
    """``{bets, pnl}`` for the inline view's 4W or YTD column, or ``None`` (shown as a dash)."""
    lo = "4w" if label == "four" else "ytd"
    if row.get(HEADERS[FIELDS.index(lo + "_status")]) not in VERIFIED:
        return None
    bets, pnl = row.get(HEADERS[FIELDS.index(lo + "_bets")]), row.get(HEADERS[FIELDS.index(lo + "_pnl")])
    return None if bets is None or pnl is None else dict(bets=int(bets), pnl=float(pnl))


def ticket_links(accounts_db: Optional[Path], link_run_id) -> dict:
    """Primary NCAAFB ticket links of one link run keyed by (event_id, market, side), read-only (Bet Status)."""
    if accounts_db is None or link_run_id is None or not Path(accounts_db).is_file():
        return {}
    try:
        con = sqlite3.connect(f"file:{Path(accounts_db).as_posix()}?mode=ro", uri=True)
        try:
            out: dict = {}
            for event, market, side, status, result, line, price in con.execute(
                    "SELECT event_id, market, side, ticket_status, result, line_placed, price_placed "
                    "FROM ticket_sheet_links WHERE link_run_id=? AND sport='NCAAFB' AND is_primary=1 "
                    "AND event_id IS NOT NULL", (link_run_id,)):
                out.setdefault((str(event), market, side), []).append(
                    dict(ticket_status=status, result=result, line_placed=line, price_placed=price))
            return out
        finally:
            con.close()
    except (OSError, sqlite3.Error):
        return {}
