"""Standard short sheet (`master_betsheet_pos_ev`, docs betsheet-standard section 2) for the NCAAFB daily workbook.

Columns 1-24 in the standard's order, then NCAAFB additions. Everything is copied or derived from sealed ledger
rows and the private accounts database (read-only). Unavailable values are a dash; the reason is printed under the
table. Qualification, Bet Status and Signal Status are separate fields and are never combined.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional
from zoneinfo import ZoneInfo

from . import cash_view
from .model_comparison import OVERRIDE_RECORD, ROLES, champion, overridden, role

SHEET = "master_betsheet_pos_ev"
CT = ZoneInfo("America/Chicago")
DASH = "—"
STANDARD = ("Date", "Game Time CT", "Matchup", "Selection", "Market", "Model", "Model Role", "Segment/Tier",
            "EV Basis", "EV", "External baseline EV (SP+)", "Actual Cash P&L (YTD)", "Cash P&L per Bet (YTD)",
            "Historical Bet Count (YTD)", "P&L Current To", "Full Kelly", "Adjusted Kelly", "Adjusted Kelly Basis",
            "Qualification", "Bet Status", "Signal Status", "Look-back Cash P&L (research)",
            "Look-back Cash P&L per Bet (research)", "Look-back Bet Count (research)")
ADDITIONS = ("P(win)", "P(push)", "P(loss)", "Line", "American Odds", "Conditional EV", "Quote Source",
             "Quote Time CT", "Score Time CT", "4W Cash P&L", "4W Bet Count")
REASONS = {
    "External baseline EV (SP+)": "Published SP+ is an unverified external benchmark (moneyline only, exact team and kickoff match); a dash means no verified match.",
    "Adjusted Kelly": "Unavailable: the original joint portfolio optimizer was not recovered. No fractional or Full Kelly substitute is shown.",
    "Look-back Cash P&L (research)": "Retrospective research look-back is not built for NCAAFB; a dash is not zero.",
    "Actual Cash P&L (YTD)": "Settled, reconciled original pre-bet tickets linked to this row's release, market and segment; a dash means no verified link or unsupported coverage, never zero. Cohort values repeat on every row of a cohort and are not additive.",
    "Signal Status": "Compared with the previous sealed run that scored the contract; NO_PRIOR_RUN when none exists.",
    "Model Role": ("From 2026-12-26 05:19 UTC (Berg's override of 2026-12-25): the postseason W8 model is the moneyline "
                   "champion and the regular-season models are challengers. Earlier runs keep their original roles; the "
                   "sealed release records are unchanged. The Dec 20 evaluation kept this model in research."),
}
SIGNAL = {"NEW_POSITIVE": "NEW", "STILL_POSITIVE": "EXISTING"}


def _num(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if number == number else None


def _ct(utc: Optional[str]) -> Optional[str]:
    if not utc:
        return None
    try:
        return datetime.fromisoformat(utc.replace("Z", "+00:00")).astimezone(CT).strftime("%Y-%m-%d %H:%M CT")
    except ValueError:
        return None


def qualification(row: dict) -> str:
    if row.get("numeric_score_status") != "SCORED_EV":
        return "Not evaluated"
    kind = role(row)[1]
    if overridden(row):
        # The sealed release records keep their own production flags; the override is a separate, later record.
        if kind == "Production":
            ev = _num(row.get("ev"))
            return f"Production-qualified ({OVERRIDE_RECORD})" if ev is not None and ev > 0 else "Pass"
        return f"Challenger ({OVERRIDE_RECORD})"
    if row.get("production") == "YES":
        return "Production-qualified"
    if row.get("tier") == "Pass":
        return "Pass"
    return {"Challenger": "Challenger", "Shadow": "Shadow"}.get(kind, "Research")


def bet_status(row: dict, tickets: Optional[dict], cutoff: Optional[str], status: str) -> str:
    if tickets is None:
        return f"UNKNOWN: {status}"
    mine = tickets.get((str(row.get("event_id")), row.get("market"), row.get("side")), [])
    if not mine:
        if not cutoff:
            return "UNKNOWN: no account export imported"
        quoted = row.get("quote_as_of_utc") or row.get("score_utc")
        return "NOT_BET" if quoted and cutoff >= quoted else f"NOT_BET as of the {_ct(cutoff)[5:10]} export"
    parts = []
    for t in mine:
        text = "OPEN" if t["ticket_status"] != "SETTLED" else f"SETTLED_{t['result'] or 'UNKNOWN'}"
        line, price = _num(row.get("line")), _num(row.get("odds"))
        if (t["line_placed"] is not None and line is not None and abs(t["line_placed"] - line) > 1e-9) or \
                (t["price_placed"] is not None and price is not None and abs(t["price_placed"] - price) > 1e-9):
            text += f" (bet at {t['price_placed']:+g})" if t["price_placed"] is not None else ""
        parts.append(text)
    return parts[0] if len(parts) == 1 else f"{len(parts)} tickets: " + "; ".join(parts)


def signal_status(row: dict, changes: list[dict]) -> str:
    if not changes:
        return "NO_PRIOR_RUN"
    key = (str(row.get("event_id")), row.get("market"), row.get("side"), row.get("model_version"))
    for change in changes:
        if (str(change.get("event_id")), change.get("market"), change.get("side"), change.get("model")) == key:
            if change.get("signal") == "STILL_POSITIVE" and change.get("change") in ("LINE", "PRICE"):
                return "CHANGED"
            return SIGNAL.get(change.get("signal"), "EXISTING")
    return "NEW"


def _project(rows, changes, accounts_db):
    """Positive-EV rows (scored, EV above zero) in the standard layout; cash cells come from `cash_view.apply` fields."""
    actual, status = cash_view.load(accounts_db)
    link_run = ((actual or {}).get("sheet_links") or {}).get("link_run_id")
    tickets = cash_view.ticket_links(accounts_db, link_run) if actual is not None and link_run is not None else None
    out = []
    indexed = {}
    for i, row in enumerate(rows):
        ev = _num(row.get("ev"))
        if row.get("numeric_score_status") != "SCORED_EV" or ev is None or ev <= 0:
            indexed[i] = {"Bet Status": bet_status(row, tickets, row.get("Cash cutoff UTC") or None, status),
                          "Model Role": role(row)[1], "Qualification": qualification(row),
                          "Signal Status": signal_status(row, changes)}
            continue
        label, kind = role(row)
        four, year = cash_view.cell(row, "four"), cash_view.cell(row, "year")
        cutoff = row.get("Cash cutoff UTC") or None
        sp_ok = row.get("published_spplus_status") == "NORMALIZED_UNVERIFIED" and row.get("market") == "Moneyline"
        out.append({
            "Date": row.get("date"), "Game Time CT": row.get("tip"), "Matchup": row.get("matchup"),
            "Selection": row.get("selection"), "Market": row.get("market"), "Model": label,
            "Model Role": kind,
            "Segment/Tier": row.get("segment") or ("No tier" if champion(row) else row.get("tier")),
            "EV Basis": "unconditional, push-aware" if _num(row.get("p_push")) is not None else "unconditional",
            "EV": ev,
            "External baseline EV (SP+)": _num(row.get("published_spplus_ml_ev_research")) if sp_ok else DASH,
            "Actual Cash P&L (YTD)": year["pnl"] if year else DASH,
            "Cash P&L per Bet (YTD)": (year["pnl"] / year["bets"] if year and year["bets"] else DASH),
            "Historical Bet Count (YTD)": year["bets"] if year else DASH,
            "P&L Current To": _ct(cutoff) or DASH,
            "Full Kelly": _num(row.get("full_kelly")),
            "Adjusted Kelly": DASH,
            "Adjusted Kelly Basis": ("Unavailable: no validated sizing for the postseason champion (user override)"
                                     if overridden(row) and kind == "Production"
                                     else "Unavailable: joint optimizer not recovered"),
            "Qualification": qualification(row),
            "Bet Status": bet_status(row, tickets, cutoff, status),
            "Signal Status": signal_status(row, changes),
            "Look-back Cash P&L (research)": DASH, "Look-back Cash P&L per Bet (research)": DASH,
            "Look-back Bet Count (research)": DASH,
            "P(win)": _num(row.get("p_win")), "P(push)": _num(row.get("p_push")), "P(loss)": _num(row.get("p_loss")),
            "Line": row.get("line") or None, "American Odds": _num(row.get("odds")),
            "Conditional EV": _num(row.get("conditional_ev")), "Quote Source": row.get("quote_source"),
            "Quote Time CT": _ct(row.get("quote_as_of_utc")), "Score Time CT": _ct(row.get("score_utc")),
            "4W Cash P&L": four["pnl"] if four else DASH, "4W Bet Count": four["bets"] if four else DASH,
        })
        indexed[i] = out[-1]
    out.sort(key=lambda r: (r["Game Time CT"] or "", -(r["EV"] or 0)))
    out.extend(removed_rows(changes, {(str(r.get("event_id")), r.get("market"), r.get("side"), r.get("model_version"))
                                      for r in rows if (_num(r.get("ev")) or 0) > 0 and r.get("numeric_score_status") == "SCORED_EV"}))
    out.append({"Matchup": "NOTE", "Selection": " | ".join(f"{k}: {v}" for k, v in REASONS.items())})
    return out, indexed


def removed_rows(changes: list[dict], still_positive: set) -> list[dict]:
    """Signals positive in the previous run and not positive now (Signal Status REMOVED). Values are the previous
    run's where the change record has them; every other column is a dash. Never counted as a current signal."""
    out = []
    for c in changes:
        key = (str(c.get("event_id")), c.get("market"), c.get("side"), c.get("model"))
        if c.get("signal") != "DROPPED_POSITIVE" or key in still_positive:
            continue
        label = ROLES.get(c.get("model"), (c.get("model"), "Research"))
        line = c.get("line") or c.get("old_line")
        row = {name: DASH for name in STANDARD + ADDITIONS}
        row.update({"Matchup": c.get("matchup"), "Selection": f"{c.get('side')} {line}".strip(), "Market": c.get("market"),
                    "Model": label[0], "Model Role": label[1], "EV": _num(c.get("ev")) if _num(c.get("ev")) is not None else DASH,
                    "Qualification": "Not evaluated" if _num(c.get("ev")) is None else "Pass",
                    "Signal Status": "REMOVED", "Line": line or DASH,
                    "American Odds": _num(c.get("odds")) if _num(c.get("odds")) is not None else DASH})
        out.append(row)
    return out


def table(rows: list[dict], changes: list[dict], accounts_db: Optional[Path]) -> list[dict]:
    return _project(rows, changes, accounts_db)[0]


CONSENSUS = "Three-model ML consensus"
SHARED = ("Model Role", "Qualification", "Bet Status", "Signal Status", "Adjusted Kelly Basis")


def combined(rows, changes, accounts_db, export):
    """Project ticket and signal evidence once, before the master and workbook sort independently."""
    master, indexed = _project(rows, changes, accounts_db)
    selected = set(export["consensus_indices"])
    export["columns"] = [*export["columns"], *SHARED, CONSENSUS]
    for i, (source, display) in enumerate(zip(rows, export["rows"], strict=True)):
        if any(str(source[k]) != str(display[k]) for k in ("quote_id", "model_version")):
            raise ValueError("Combined workbook lost ledger order")
        record = indexed[i]
        if ((display["EV"] or 0) > 0) != ("EV" in record) or (i in selected and "EV" not in record):
            raise ValueError("Master positive EV mismatch")
        record[CONSENSUS] = "Yes" if i in selected else "No"
        display.update({key: record.get(key) for key in (*SHARED, CONSENSUS)})
    if len(master) == 1:
        master[0] = {**dict.fromkeys((*STANDARD, *ADDITIONS, CONSENSUS)), **master[0]}
    return {SHEET: master}


def report_tables(rows, changes, accounts_db) -> dict:
    return {SHEET: table(rows, changes, accounts_db)}
