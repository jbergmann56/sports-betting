"""NHL ``master_betsheet_pos_ev``: the standard short sheet (columns 1-24, ``claude/betsheet-standard.md``) plus the
NHL additions, built from a V11 run's own scored ledger.

Nothing is rescored: every value is copied from the frozen V11 output (``all_scored_with_pnl.csv``, or the derived
``all_rows_with_blocked.csv`` for a partial slate). Release 0015 is a CHALLENGER with $0 authorized, so no row is
production-qualified. Unavailable values are a dash, and the reason is listed in ``master_betsheet_notes.json``.

Columns 12-15 (actual cash, YTD from 2026-09-19 Central) and 20 (Bet Status) come from the accounts database's latest
current link run (``gambling.accounts.nhl_cash``, build item D) when one is supplied; otherwise a dash with the reason.
Columns 22-24 are the V11 segment join to the archived actual ledger (through Nov 10), marked research.
Adjusted Kelly stays blank: NHL policy has no validated joint slate-level solver (decision 2026-12-22).
Signal Status compares each positive contract with the latest earlier run's positive rows, when one is supplied.
"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Optional
from zoneinfo import ZoneInfo

CT = ZoneInfo("America/Chicago")
DASH = "\u2014"
STANDARD = ["Date", "Game Time CT", "Matchup", "Selection", "Market", "Model", "Model Role", "Segment/Tier",
            "EV Basis", "EV", "External baseline EV (PuckCast)", "Actual Cash P&L", "Cash P&L per Bet",
            "Historical Bet Count", "P&L Current To", "Full Kelly", "Adjusted Kelly", "Adjusted Kelly Basis",
            "Qualification", "Bet Status", "Signal Status", "Look-back Cash P&L (research)",
            "Look-back Cash P&L per Bet (research)", "Look-back Bet Count (research)"]
NHL_ADDITIONS = ["P(win)", "P(push)", "P(loss)", "Line", "American Odds", "MomentumNHL EV", "Paper P&L units",
                 "Paper P&L per Bet", "Paper Bet Count", "Paper Coverage", "Quote Source", "Quote Status",
                 "Score Time CT", "Contract ID"]
LABELS = STANDARD + NHL_ADDITIONS
MARKETS = {"ML": "Moneyline", "PL": "Puck Line", "OU": "Total"}
KELLY_BASIS = "NHL policy: no validated joint slate-level solver (Adjusted Kelly not computed)"
NOTES = {
    "External baseline EV (PuckCast)": "PuckCast moneyline only; blank where PuckCast had no pregame forecast",
    "Actual Cash P&L": "no verified NHL link for this cohort (V11 model, market, tier); never shown as $0",
    "Cash P&L per Bet": "no verified NHL link for this cohort",
    "Historical Bet Count": "no verified NHL link for this cohort",
    "Bet Status": "no accounts database supplied for this run",
    "Adjusted Kelly": KELLY_BASIS,
    "P&L Current To": "no weekly account summary supplied for this run",
    "MomentumNHL EV": "V11 MomentumNHL parser reads no games from the current page (Dec 19 capture); new parser pending",
    "Look-back Cash P&L (research)": "V11 segment join to the archived actual ledger through 2026-11-10; blank = no segment match",
}


def _f(v) -> Optional[float]:
    try:
        return None if v in (None, "") else float(v)
    except (TypeError, ValueError):
        return None


def _ct(utc: str) -> datetime:
    return datetime.fromisoformat(utc.replace("Z", "+00:00")).astimezone(CT)


def contract_id(r: dict) -> str:
    return "|".join([_ct(r["start_utc"]).date().isoformat(), r["game"], r["market"], r["selection"],
                     r.get("line") or "", str(r["american_odds"]), r["model"]])


def _key(r: dict) -> tuple:
    return (_ct(r["start_utc"]).date().isoformat(), r["game"], r["market"], r["selection"], r["model"])


def positive(rows: list[dict]) -> list[dict]:
    return [r for r in rows if (_f(r.get("internal_ev")) or 0) > 0]


def qualification(r: dict) -> str:
    role = (r.get("role") or "").lower()
    if "research" in role:
        return "Research"
    return "Challenger (not wager-authorized)"


def read_rows(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def build(rows: list[dict], *, previous: Optional[list[dict]] = None, pnl_current_to: Optional[str] = None,
          score_time_utc: Optional[str] = None, actual: Optional[dict] = None,
          quote_time_utc: Optional[str] = None) -> list[dict]:
    from gambling.accounts import nhl_cash
    pos = positive(rows)
    # Compare only games this run scored: a game the earlier run had but this run does not (an earlier slate) is
    # not a removed signal.
    games = {_key(r)[:2] for r in rows}
    prev = {_key(r): r for r in positive(previous or []) if _key(r)[:2] in games}
    out = []
    score_ct = _ct(score_time_utc).strftime("%Y-%m-%d %H:%M CT") if score_time_utc else None

    def row(r: dict, status: str) -> dict:
        p_win, p_push = _f(r.get("p_win")), _f(r.get("p_push")) or 0.0
        money = nhl_cash.cash(actual, r, quote_time_utc or score_time_utc)
        bet = nhl_cash.bet_status(actual, r, quote_time_utc or score_time_utc) if actual is not None else None
        values = {
            "Date": _ct(r["start_utc"]).date().isoformat(), "Game Time CT": r.get("tip_ct"), "Matchup": r["game"],
            "Selection": r["selection"], "Market": MARKETS.get(r["market"], r["market"]), "Model": r["model"],
            "Model Role": r.get("role"), "Segment/Tier": r.get("tier"),
            "EV Basis": "Unconditional, push-aware (V11)", "EV": _f(r.get("internal_ev")),
            "External baseline EV (PuckCast)": _f(r.get("puckcast_ev")),
            "Actual Cash P&L": money["pnl"], "Cash P&L per Bet": money["per_bet"],
            "Historical Bet Count": money["bets"], "P&L Current To": money["current_to"] or pnl_current_to, "Full Kelly": _f(r.get("full_kelly_diagnostic")),
            "Adjusted Kelly": None, "Adjusted Kelly Basis": KELLY_BASIS, "Qualification": qualification(r),
            "Bet Status": bet, "Signal Status": status,
            "Look-back Cash P&L (research)": _f(r.get("actual_pnl_usd")),
            "Look-back Cash P&L per Bet (research)": _f(r.get("actual_pnl_per_bet")),
            "Look-back Bet Count (research)": r.get("actual_bets") or None,
            "P(win)": p_win, "P(push)": p_push, "P(loss)": None if p_win is None else round(1 - p_win - p_push, 12),
            "Line": r.get("line") or None, "American Odds": r.get("american_odds"),
            "MomentumNHL EV": _f(r.get("momentum_ev")), "Paper P&L units": _f(r.get("paper_pnl_units")),
            "Paper P&L per Bet": _f(r.get("paper_pnl_per_bet")), "Paper Bet Count": r.get("paper_bets") or None,
            "Paper Coverage": r.get("paper_coverage") or None, "Quote Source": r.get("quote_source"),
            "Quote Status": r.get("quote_status"), "Score Time CT": score_ct, "Contract ID": contract_id(r),
        }
        return {k: (DASH if values[k] in (None, "") else values[k]) for k in LABELS}

    for r in pos:
        k = _key(r)
        if previous is None:
            status = "NEW (no earlier run supplied)"
        elif k not in prev:
            status = "NEW"
        else:
            p = prev[k]
            same = (p.get("line") or "") == (r.get("line") or "") and str(p["american_odds"]) == str(r["american_odds"]) \
                and abs((_f(p.get("internal_ev")) or 0) - (_f(r.get("internal_ev")) or 0)) < 1e-12
            status = "EXISTING" if same else "CHANGED"
        out.append(row(r, status))
    current = {_key(r) for r in pos}
    for k, p in prev.items():
        if k not in current:
            out.append(row(p, "REMOVED"))
    out.sort(key=lambda x: (x["Date"], str(x["Game Time CT"]), x["Matchup"], -(x["EV"] if isinstance(x["EV"], float) else 0)))
    return out


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write(run_dir: Path, rows: list[dict], *, previous: Optional[list[dict]] = None,
          pnl_current_to: Optional[str] = None, score_time_utc: Optional[str] = None, run_id: str = "",
          actual: Optional[dict] = None, quote_time_utc: Optional[str] = None) -> dict:
    run_dir = Path(run_dir)
    sheet = build(rows, previous=previous, pnl_current_to=pnl_current_to, score_time_utc=score_time_utc,
                  actual=actual, quote_time_utc=quote_time_utc)
    csv_path = run_dir / "master_betsheet_pos_ev.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=LABELS)
        w.writeheader()
        w.writerows(sheet)
    notes = {k: v for k, v in NOTES.items() if any(r[k] == DASH for r in sheet)}
    if pnl_current_to:
        notes.pop("P&L Current To", None)
    if actual is not None:
        from gambling.accounts import nhl_cash
        statuses = {}
        for r in positive(rows):
            st = nhl_cash.cash(actual, r, quote_time_utc or score_time_utc)["status"]
            statuses[st] = statuses.get(st, 0) + 1
        for col in ("Actual Cash P&L", "Cash P&L per Bet", "Historical Bet Count"):
            if col in notes:
                notes[col] += "; YTD window status counts " + json.dumps(statuses, sort_keys=True)
        notes.pop("Bet Status", None)
    (run_dir / "master_betsheet_notes.json").write_text(json.dumps(
        {"run_id": run_id, "unavailable_columns": notes, "release": "NHL_V11_BETSHEET_AUTHORITY_20261128 (CHALLENGER, $0)",
         "signal_status_basis": "latest earlier run supplied" if previous is not None else "no earlier run supplied"},
        indent=2) + "\n", encoding="utf-8")
    xlsx_note = _write_xlsx(run_dir / "master_betsheet_pos_ev.xlsx", sheet, notes)
    # Every scored contract (positive, zero, negative, unscored), exactly as V11 wrote it.
    if rows:
        with (run_dir / "betsheet_v1.csv").open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    active = [r for r in sheet if r["Signal Status"] != "REMOVED"]
    if len(active) != len(positive(rows)):
        raise ValueError("short sheet row count differs from the V11 positive ledger")
    return {"rows": len(sheet), "positive_rows": len(active), "removed_rows": len(sheet) - len(active),
            "csv_sha256": _sha(csv_path), "xlsx": xlsx_note}


def _write_xlsx(path: Path, sheet: list[dict], notes: dict) -> str:
    try:
        from openpyxl import Workbook
    except ImportError:
        return "openpyxl not installed; CSV only"
    wb = Workbook()
    ws = wb.active
    ws.title = "master_betsheet_pos_ev"
    ws.append(LABELS)
    for r in sheet:
        ws.append([r[k] for k in LABELS])
    ws.freeze_panes = "A2"
    nb = wb.create_sheet("Notes")
    nb.append(["Column", "Why a dash"])
    for k, v in notes.items():
        nb.append([k, v])
    wb.save(path)
    return "written"


def publish(out: Path, *, previous_dir: Optional[Path] = None, pnl_current_to: Optional[str] = None,
            accounts_db: Optional[str] = None, quote_time_utc: Optional[str] = None) -> dict:
    """Write the short sheet into a ``run_paste`` output folder from its accepted ledger."""
    out = Path(out)
    source = out / "all_rows_with_blocked.csv"
    if not source.is_file():
        source = out / "native" / "run" / "scored" / "all_scored_with_pnl.csv"
    daily = json.loads((out / "native" / "daily_receipt.json").read_text(encoding="utf-8"))
    previous = None
    if previous_dir:
        prev_src = Path(previous_dir) / "all_rows_with_blocked.csv"
        if not prev_src.is_file():
            prev_src = Path(previous_dir) / "native" / "run" / "scored" / "all_scored_with_pnl.csv"
        previous = read_rows(prev_src)
    actual = None
    if accounts_db:
        from gambling.accounts import nhl_cash
        actual = nhl_cash.load_actual(accounts_db)
    return write(out, read_rows(source), previous=previous, pnl_current_to=pnl_current_to,
                 score_time_utc=daily.get("started_utc"), run_id=out.name, actual=actual,
                 quote_time_utc=quote_time_utc)
