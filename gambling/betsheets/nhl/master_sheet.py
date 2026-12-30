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
                 "Score Time CT", "Contract ID", "Display Role", "4W Bets", "4W Cash P&L", "4W Window CT",
                 "Cash import", "Cash link run", "Agreeing Models", "Opposing Signals", "Previous Odds", "Previous EV (same handicap)", "Movement"]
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
    "MomentumNHL EV": "MomentumNHL not supplied for this run",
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
    from .v11_text import read_csv    # frozen V11 CSVs may be cp1252 (em dash 0x97)
    return read_csv(path)[1]


def build(rows: list[dict], *, previous: Optional[list[dict]] = None, pnl_current_to: Optional[str] = None,
          score_time_utc: Optional[str] = None, actual: Optional[dict] = None,
          quote_time_utc: Optional[str] = None, slate_date: Optional[str] = None,
          context: Optional[dict] = None) -> list[dict]:
    """Positive and removed rows of the shared NHL projection (``board.project``), in start-instant order.

    The inline board consumes the same projection, so roles, signal status, movement, agreement and cash agree."""
    from . import board
    if not rows and not previous:
        return []
    day = slate_date or _ct((rows or previous)[0]["start_utc"]).date().isoformat()
    proj = board.project(rows, slate_date=day, previous=previous, actual=actual,
                         quote_time_utc=quote_time_utc or score_time_utc, context=context)
    score_ct = _ct(score_time_utc).strftime("%Y-%m-%d %H:%M CT") if score_time_utc else None
    out = []
    for x in proj:
        if not x["removed"] and not (x["ev"] or 0) > 0:
            continue
        r = x["row"]
        c = x["cash"]["cohort"]
        ytd_n, ytd_p = c.get("ytd_bets"), c.get("ytd_pnl")
        p_win, p_push = x["p_win"], x["p_push"] or 0.0
        current_to = None
        if c.get("cutoff_utc"):
            current_to = _ct(c["cutoff_utc"]).strftime("%Y-%m-%d %H:%M CT")
        values = {
            "Date": _ct(r["start_utc"]).date().isoformat(), "Game Time CT": r.get("tip_ct"), "Matchup": r["game"],
            "Selection": r["selection"], "Market": MARKETS.get(r["market"], r["market"]), "Model": r["model"],
            "Model Role": x["source_role"], "Segment/Tier": r.get("tier"),
            "EV Basis": "Unconditional, push-aware (V11)", "EV": x["ev"],
            "External baseline EV (PuckCast)": x["puckcast_ev"],
            "Actual Cash P&L": ytd_p if ytd_n else None,
            "Cash P&L per Bet": round(ytd_p / ytd_n, 2) if ytd_n and ytd_p is not None else None,
            "Historical Bet Count": ytd_n or None, "P&L Current To": current_to or pnl_current_to,
            "Full Kelly": x["full_kelly"], "Adjusted Kelly": None, "Adjusted Kelly Basis": KELLY_BASIS,
            "Qualification": qualification(r), "Bet Status": x["bet_status"] if actual is not None else None,
            "Signal Status": x["signal"],
            "Look-back Cash P&L (research)": None if x["removed"] else _f(r.get("actual_pnl_usd")),
            "Look-back Cash P&L per Bet (research)": None if x["removed"] else _f(r.get("actual_pnl_per_bet")),
            "Look-back Bet Count (research)": None if x["removed"] else (r.get("actual_bets") or None),
            "P(win)": None if x["removed"] else p_win, "P(push)": None if x["removed"] else p_push,
            "P(loss)": None if x["removed"] or p_win is None else round(1 - p_win - p_push, 12),
            "Line": r.get("line") or None, "American Odds": r.get("american_odds"),
            "MomentumNHL EV": x["momentum_ev"], "Paper P&L units": _f(r.get("paper_pnl_units")),
            "Paper P&L per Bet": _f(r.get("paper_pnl_per_bet")), "Paper Bet Count": r.get("paper_bets") or None,
            "Paper Coverage": r.get("paper_coverage") or None, "Quote Source": r.get("quote_source"),
            "Quote Status": r.get("quote_status"), "Score Time CT": score_ct, "Contract ID": contract_id(r),
            "Display Role": x["display_role"], "4W Bets": c.get("4w_bets") or None,
            "4W Cash P&L": c.get("4w_pnl") if c.get("4w_bets") else None,
            "4W Window CT": f"{c['4w_start_ct']} to {c['4w_end_ct']}" if c.get("4w_start_ct") else None,
            # the accounts run and link run behind this row's cash (2026-12-30: checked against the cash receipt)
            "Cash import": c.get("import_id"), "Cash link run": c.get("link_run_id"),
            "Agreeing Models": ", ".join(x["agree"]) or None, "Opposing Signals": "; ".join(x["oppose"]) or None,
            "Previous Odds": x["prev_odds"], "Previous EV (same handicap)": x["prev_ev"], "Movement": x["movement"],
        }
        out.append({k: (DASH if values[k] in (None, "") else values[k]) for k in LABELS})
    return out


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write(run_dir: Path, rows: list[dict], *, previous: Optional[list[dict]] = None,
          pnl_current_to: Optional[str] = None, score_time_utc: Optional[str] = None, run_id: str = "",
          actual: Optional[dict] = None, quote_time_utc: Optional[str] = None,
          slate_date: Optional[str] = None, context: Optional[dict] = None) -> dict:
    run_dir = Path(run_dir)
    sheet = build(rows, previous=previous, pnl_current_to=pnl_current_to, score_time_utc=score_time_utc,
                  actual=actual, quote_time_utc=quote_time_utc, slate_date=slate_date, context=context)
    csv_path = run_dir / "master_betsheet_pos_ev.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=LABELS)
        w.writeheader()
        w.writerows(sheet)
    notes = {k: v for k, v in NOTES.items() if any(r[k] == DASH for r in sheet)}
    if "MomentumNHL EV" in notes and context and context.get("momentum_status"):
        notes["MomentumNHL EV"] = "MomentumNHL: " + str(context["momentum_status"])
    if pnl_current_to:
        notes.pop("P&L Current To", None)
    if actual is not None:
        from gambling.accounts import nhl_cash
        statuses = {}
        for r in positive(rows):
            st = nhl_cash.cash_views(actual, r, quote_time_utc or score_time_utc)["cohort"]["ytd_status"]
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
    from . import board
    rows = read_rows(source)
    slate = daily.get("date") or (_ct(rows[0]["start_utc"]).date().isoformat() if rows else None)
    context = board._context(out, rows)
    result = write(out, rows, previous=previous, pnl_current_to=pnl_current_to,
                   score_time_utc=daily.get("started_utc"), run_id=out.name, actual=actual,
                   quote_time_utc=quote_time_utc or daily.get("started_utc"), slate_date=slate, context=context)
    # The inline board: same ledger, same previous run, same account snapshot, sealed with a receipt.
    try:
        receipt = board.publish(out, slate_date=slate, previous=previous, previous_dir=previous_dir, actual=actual,
                                quote_time_utc=quote_time_utc or daily.get("started_utc"))
        result["board"] = {"revision": receipt["revision"], "rows": receipt["counts"]["board_rows"]}
    except Exception as exc:
        (out / "board_failure.json").write_text(json.dumps({"status": "BOARD_FAILED", "error": str(exc)[:500],
                                                            "master_sheet_unchanged": True}, indent=2) + "\n",
                                                encoding="utf-8")
        result["board"] = {"failed": str(exc)[:300]}
    return result
