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


def cell(row: dict, label: str) -> Optional[dict]:
    """``{bets, pnl}`` for the inline view's 4W or YTD column, or ``None`` (shown as a dash)."""
    lo = "4w" if label == "four" else "ytd"
    if row.get(HEADERS[FIELDS.index(lo + "_status")]) not in VERIFIED:
        return None
    bets, pnl = row.get(HEADERS[FIELDS.index(lo + "_bets")]), row.get(HEADERS[FIELDS.index(lo + "_pnl")])
    return None if bets is None or pnl is None else dict(bets=int(bets), pnl=float(pnl))
