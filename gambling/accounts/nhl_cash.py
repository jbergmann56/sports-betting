"""Actual cash columns (12-15) and Bet Status (20) for the NHL master sheet (build item D).

Sources (read-only): the latest passed accounts import and the latest current link run (``signal_links``). Cash is
the shared YTD window (``cash_windows``; tracked from 2026-09-19 Central) for the row's cohort: V11 model release,
linker market and tier. Only settled, strictly pre-bet links from sealed NHL morning runs count.
Bet Status is per contract. It comes from the same link run's primary single-ticket NHL links, matched by Bovada
teams, market and side, with placement in the 3 days before the game. A blocked or stale link run gives a reason,
never $0.
"""
from __future__ import annotations

import sqlite3
from collections import defaultdict
from contextlib import closing
from datetime import timedelta
from pathlib import Path
from typing import Optional
from zoneinfo import ZoneInfo

from .cash_windows import instant, windows

GS_UNAVAILABLE = "GS_NO_STRICT_LINK"   # Grand Salami has no strict single-game ticket link (nhl_rows)
from .nhl_rows import contract, release_of

CT = ZoneInfo("America/Chicago")
PLACEMENT_WINDOW = timedelta(days=3)


def load_actual(accounts_db) -> Optional[dict]:
    """``{run_id, sheet_links, tickets, tickets_cutoff}``, or None when no accounts database is supplied."""
    if not accounts_db or not Path(accounts_db).is_file():
        return None
    from .sheet_links import signal_links
    db = Path(accounts_db)
    with closing(sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)) as con:
        try:
            row = con.execute("SELECT run_id FROM latest_passed_run").fetchone()
        except sqlite3.OperationalError:
            row = None
    actual = dict(run_id=row[0] if row else None, sheet_links=signal_links(db), tickets=None, tickets_cutoff=None)
    sl = actual["sheet_links"] or {}
    if sl and not sl.get("blocked") and sl.get("accounts_run_id") == actual["run_id"]:
        actual["tickets"] = load_tickets(db, sl["link_run_id"])
        his = [hi for _, hi in sl.get("spans") or []]
        actual["tickets_cutoff"] = max(his) if his else None
    return actual


def load_tickets(accounts_db: Path, link_run_id) -> dict:
    out = defaultdict(list)
    with closing(sqlite3.connect(Path(accounts_db).resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        for t in db.execute("SELECT away, home, market, side, ticket_status, result, line_placed, price_placed, "
                            "placed_utc FROM ticket_sheet_links WHERE link_run_id=? AND sport='NHL' AND is_primary=1 "
                            "AND attribution_class<>'MULTI_LEG' ORDER BY placed_utc", (link_run_id,)):
            out[(t["away"], t["home"], t["market"], t["side"])].append(dict(t))
    return dict(out)


def cash(actual: Optional[dict], r: dict, quote_utc: Optional[str]) -> dict:
    """YTD cohort cash for one V11 row: ``{pnl, per_bet, bets, current_to, status}``."""
    out = dict(pnl=None, per_bet=None, bets=None, current_to=None, status="ACCOUNTS_DB_NOT_SUPPLIED")
    if actual is None:
        return out
    k = contract(r)
    key = (release_of(r.get("model") or ""), k["market"], (r.get("tier") or "NONE").strip() or "NONE") if k else None
    w = windows(actual, key, quote_utc)
    out["status"] = w["ytd_status"]
    if w.get("cutoff_utc"):
        out["current_to"] = instant(w["cutoff_utc"]).astimezone(CT).strftime("%Y-%m-%d %H:%M CT")
    if w["ytd_bets"]:
        out.update(pnl=w["ytd_pnl"], bets=w["ytd_bets"], per_bet=round(w["ytd_pnl"] / w["ytd_bets"], 2))
    return out


def bet_status(actual: Optional[dict], r: dict, quote_utc: Optional[str]) -> str:
    if actual is None:
        return "UNKNOWN: ACCOUNTS_DB_NOT_SUPPLIED"
    sl = actual.get("sheet_links")
    tickets = actual.get("tickets")
    if tickets is None:
        reason = (sl or {}).get("blocked") or ("no link run yet" if not sl else "link run is for an older import")
        return f"UNKNOWN: {reason}"
    k = contract(r)
    start = instant(r.get("start_utc"))
    if k is None or start is None:
        return "UNKNOWN: contract not mapped to Bovada names"
    mine = [t for t in tickets.get((k["away"], k["home"], k["market"], k["side"]), [])
            if (p := instant(t["placed_utc"])) and start - PLACEMENT_WINDOW <= p < start]
    if not mine:
        cutoff, quoted = instant(actual.get("tickets_cutoff")), instant(quote_utc)
        if cutoff is None:
            return "UNKNOWN: no reconciled export coverage"
        if quoted and cutoff >= quoted:
            return "NOT_BET"
        return f"NOT_BET as of the {cutoff.astimezone(CT):%m/%d} export"
    parts = []
    for t in mine:
        st = "OPEN" if t["ticket_status"] != "SETTLED" else f"SETTLED_{t['result'] or 'UNKNOWN'}"
        lp, pp = t.get("line_placed"), t.get("price_placed")
        line = k["line"]
        try:
            price = float(r.get("american_odds"))
        except (TypeError, ValueError):
            price = None
        if (lp is not None and line is not None and abs(lp - line) > 1e-9) or \
                (pp is not None and price is not None and abs(pp - price) > 1e-9):
            at = f"{lp:g} " if lp is not None else ""
            st += f" (bet at {at}{pp:+g})" if pp is not None else f" (bet at {at.strip()})"
        parts.append(st)
    return parts[0] if len(parts) == 1 else f"{len(parts)} tickets: " + "; ".join(parts)


def _cohort(r: dict):
    k = contract(r)
    if k is None:
        return None, None
    return k, (release_of(r.get("model") or ""), k["market"], (r.get("tier") or "NONE").strip() or "NONE")


def cash_views(actual: Optional[dict], r: dict, quote_utc: Optional[str]) -> dict:
    """Four-week and tracked-YTD cohort cash for one V11 row, plus the exact side and line view for game totals.

    ``{"cohort": windows(...), "exact": windows(...) or None, "scope": text}``. Grand Salami rows and rows without a
    mapped contract get status ``GS_NO_STRICT_LINK`` / ``NOT_APPLICABLE``. A missing link is never a settled zero:
    ``*_bets``/``*_pnl`` stay None unless at least one settled, verified link exists in the window."""
    if (r.get("market") or "").startswith("GS"):
        w = dict.fromkeys(("4w_bets", "4w_pnl", "ytd_bets", "ytd_pnl"))
        w.update({"4w_status": GS_UNAVAILABLE, "ytd_status": GS_UNAVAILABLE, "cohort": None})
        return {"cohort": w, "exact": None, "scope": "Grand Salami: no strict single-game link"}
    k, key = _cohort(r)
    if actual is None:
        w = dict.fromkeys(("4w_bets", "4w_pnl", "ytd_bets", "ytd_pnl", "cutoff_utc"))
        w.update({"4w_status": "ACCOUNTS_DB_NOT_SUPPLIED", "ytd_status": "ACCOUNTS_DB_NOT_SUPPLIED", "cohort": None})
        return {"cohort": w, "exact": None, "scope": "no accounts database supplied"}
    cohort = windows(actual, key, quote_utc)
    exact = None
    if k is not None and k["market"] == "Total":
        side, line = k["side"], k["line"]
        exact = windows(actual, key, quote_utc,
                        match=lambda lk: lk.get("side") == side and lk.get("line") is not None
                        and line is not None and abs(float(lk["line"]) - line) < 1e-9)
    scope = "V11 model / market / tier" + (f"; exact {k['side']} {k['line']:g} shown separately"
                                            if exact is not None else "")
    return {"cohort": cohort, "exact": exact, "scope": scope}
