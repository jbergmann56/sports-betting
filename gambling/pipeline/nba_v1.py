"""NBA writer for betsheet_run_v1 (migration steps N4 and N5).

Takes the rows a ``daily NBA`` run already computed (the 54-column shared sheet and the full-market rows), merges
them with ``gambling.betsheets.contract.merge_nba_runtime`` (which refuses any disagreement between the two model
computations), adds intake provenance, the cash P&L block and open exposure, validates, and writes

* ``betsheet_v1.csv`` / ``betsheet_v1.json``: every row (one per quoted side x release);
* ``betsheet_v1_positive_ev.csv``: the positive-EV view, a filter over the same rows, chronological;
* ``betsheet_v1.xlsx``: sheets "Positive EV", "All Rows", "Run";
* ``master_betsheet_pos_ev.csv`` / ``.xlsx``: the short readable positive-EV sheet (``nba_master``).

Cash columns come only from the accounts database and only through strict pre-bet release/market/tier links. When
there is no such evidence the values stay null with the reason in ``cash_coverage``; they are never shown as $0.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Optional

from gambling.betsheets import contract as c
from gambling.accounts.cash_windows import instant, windows
from gambling.pipeline.common import CENTRAL as CT
from gambling.pipeline.nba_master import write_master

POSITIVE_COLUMNS = ["ev_signal_basis"] + c.V1_COLUMNS


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _cash(row: dict, actual: Optional[dict]) -> dict:
    if actual is None:
        return dict(cash_coverage="ACCOUNTS_DB_NOT_SUPPLIED")
    if actual.get("run_id") is None:
        return dict(cash_coverage="NO_PASSED_ACCOUNTS_RUN")
    through = actual.get("coverage_last_placed_utc")   # last placement with pre-bet attribution evidence
    ledger_to = (actual.get("exposure") or {}).get("coverage_to")   # end of the raw Bovada export coverage
    tier = row.get("original_tier")
    links = actual.get("sheet_links")
    if "sheet_links" in actual and links is None:
        return dict(cash_coverage="NO_VERIFIED_LINK_RUN")
    if links and links.get("accounts_run_id", actual["run_id"]) != actual["run_id"]:
        return dict(cash_coverage="BLOCKED: RELINK_REQUIRED")
    if links is not None:     # attribution spec (2026-12-09): tickets linked to the sealed sheet rows they were bet from
        return _linked_cash(row, actual, links, ledger_to)
    if row.get("model_status") == "NOT_EVALUATED_BY_MODEL" or tier in (None, "", "NONE", "Pass"):
        return dict(cash_coverage="NOT_APPLICABLE: no original tier on this side")
    if actual.get("attribution_status") != "STRICT_PREBET_LINKS":
        return dict(cash_coverage=f"UNAVAILABLE: {actual.get('attribution_status')} (scoring database needed for links)")
    ev = actual.get("by_segment", {}).get((row["model_release_id"], row["market"], tier))
    if not ev:
        return dict(cash_coverage=f"NO_STRICT_PREBET_LINKS: accounts run {actual['run_id']}; ledger through {ledger_to}; "
                                  f"pre-bet attribution evidence through {through}")
    return dict(cash_pnl=ev["pnl"], cash_stake=ev["stake"], cash_n_bets=ev["n"],
                cash_pnl_per_bet=round(ev["pnl"] / ev["n"], 2) if ev["n"] else None,
                cash_coverage=f"STRICT_PREBET_LINKS: accounts run {actual['run_id']}; ledger through {ledger_to}; "
                              f"pre-bet attribution evidence through {through}")


def row_segment(row: dict) -> Optional[tuple]:
    """(release, market, segment) a signal on this row is attributed to: the native tier for a frozen-model row,
    the research layer and EV bucket for a research row; None when the row carries neither."""
    from gambling.accounts.sheet_links import research_segment
    tier = row.get("original_tier")
    rev = _num(row.get("research_ev"))
    if rev is not None and rev > 0 and (_num(row.get("ev")) or 0) <= 0:
        rel = row.get("research_release_id")
        return (rel, row["market"], research_segment(rel, rev)) if rel else None
    if row.get("model_status") != "NOT_EVALUATED_BY_MODEL" and tier not in (None, "", "NONE", "Pass"):
        return row["model_release_id"], row["market"], tier
    return None


def _linked_cash(row: dict, actual: dict, links: dict, ledger_to) -> dict:
    """Actual cash of settled tickets linked (exact or price-difference) to this row's release, market and segment,
    settled before this row's quote time."""
    if links.get("blocked"):
        return dict(cash_coverage="BLOCKED: " + links["blocked"])
    key = row_segment(row)
    src = (f"ticket links (link run {links.get('link_run_id')}, accounts import {links.get('accounts_run_id')}, "
           f"export through {ledger_to})")
    if key is None:
        return dict(cash_coverage="NOT_APPLICABLE: no original tier or research signal on this side")
    cutoff = instant(row.get("quote_as_of_utc"))
    if not cutoff:
        return dict(cash_coverage="MISSING_QUOTE_TIME")
    if instant(ledger_to):
        cutoff = min(cutoff, instant(ledger_to))
    mine = [lk for lk in links.get("links", []) if (lk["release_id"], lk["market"], lk["segment"]) == key
            and (not instant(lk["settled_utc"]) or instant(lk["settled_utc"]) <= cutoff)]
    if any(lk.get("invalid") or not instant(lk["settled_utc"]) or lk["pnl"] is None
           or lk["stake"] is None for lk in mine):
        return dict(cash_coverage="INVALID_SETTLEMENT")
    if not mine:
        return dict(cash_coverage=f"NO_LINKED_BETS in {key[0]} {key[1]} {key[2]}: {src}")
    n, stake, pnl = len(mine), sum(lk["stake"] for lk in mine), sum(lk["pnl"] for lk in mine)
    return dict(cash_pnl=round(pnl, 2), cash_stake=round(stake, 2), cash_n_bets=n,
                cash_pnl_per_bet=round(pnl / n, 2), cash_coverage=f"LINKED_PREBET: {src}")


def _retro(row: dict, retro: Optional[dict]) -> dict:
    """Cash of tickets the CURRENT release retrospectively qualifies (gambling.performance.retro_nba report)."""
    if retro is None:
        return dict(cash_retro_basis="RETRO_REPORT_NOT_SUPPLIED")
    tier = row.get("original_tier")
    cutoff = row.get("quote_as_of_utc") or ""
    if row.get("model_status") == "NOT_EVALUATED_BY_MODEL" or tier in (None, "", "NONE", "Pass"):
        key = row_segment(row)          # a research signal: broad V3 look-back by EV bucket (attribution spec 5)
        if key is None:
            return {}
        basis = (f"RETROSPECTIVE_CURRENT_AUTHORITY (not pre-bet): settled tickets whose broad V3 EV at the price "
                 f"taken was in {key[2]}; accounts run {retro.get('accounts_run_id')}; report {retro.get('report')}")
        tickets = [t for t in retro.get("tickets", []) if t.get("research_segment") == key[2]
                   and t["market"] == row["market"] and t.get("model") == "R4"
                   and t["settled_utc"] and _instant(t["settled_utc"]) <= _instant(cutoff)] if cutoff else []
    else:
        basis = (f"RETROSPECTIVE_CURRENT_AUTHORITY (not pre-bet): settled tickets the release qualifies today at the "
                 f"price taken; accounts run {retro.get('accounts_run_id')}; report {retro.get('report')}")
        tickets = [t for t in retro.get("tickets", []) if t["release_id"] == row["model_release_id"]
                   and t["market"] == row["market"] and t["retro_tier"] == tier
                   and t["retro_status"].endswith("RETRO_QUALIFIED_POSITIVE_EV")
                   and t["settled_utc"] and _instant(t["settled_utc"]) <= _instant(cutoff)] if cutoff else []
    seg = dict(n=len(tickets), stake=sum(float(t["stake"]) for t in tickets),
               pnl=sum(float(t["pnl"]) for t in tickets)) if tickets else None
    basis += f"; tickets settled by {cutoff}"
    if not seg:
        return dict(cash_retro_basis=basis + "; no qualifying tickets")
    return dict(cash_retro_pnl=round(seg["pnl"], 2), cash_retro_stake=round(seg["stake"], 2),
                cash_retro_n_bets=seg["n"], cash_retro_pnl_per_bet=round(seg["pnl"] / seg["n"], 2),
                cash_retro_basis=basis)


def pnl_current_to(row: dict, actual: Optional[dict]) -> Optional[str]:
    """The cutoff of the last weekly P&L summary (UTC): the end of the Bovada export behind it. The same on every row
    of a run (Berg 2026-12-09). None without an accounts import."""
    if not actual or actual.get("run_id") is None:
        return None
    ledger_to = (actual.get("exposure") or {}).get("coverage_to")
    return _instant(ledger_to).isoformat() if ledger_to else None


def _instant(v: str):
    from datetime import datetime, timezone
    return datetime.fromisoformat(str(v).replace("Z", "+00:00")).astimezone(timezone.utc)


def latest_retro_report(data_dir: Path) -> Optional[dict]:
    reports = sorted(Path(data_dir).glob("accounts/reports/retro-nba-*/segments.json"))
    if not reports:
        return None
    out = json.loads(reports[-1].read_text(encoding="utf-8"))
    out["report"] = reports[-1].parent.name
    with open(reports[-1].parent / "tickets.csv", newline="", encoding="utf-8") as f:
        out["tickets"] = list(csv.DictReader(f))
    return out


def _exposure(actual: Optional[dict]) -> dict:
    if actual is None:
        return dict(open_exposure_status="ACCOUNTS_DB_NOT_SUPPLIED")
    e = actual.get("exposure") or {}
    if e.get("status") == "COVERED":
        return dict(open_exposure_status="COVERED", open_exposure_count=e["open_count"], open_exposure_risk=e["risk"])
    return dict(open_exposure_status=e.get("status") or "UNKNOWN")


# --- authoritative betsheet fields (2026-12-08): qualification, actual wager status, signal status ---------------
DUNKS_NOT_SUPPLIED = ("NOT_SUPPLIED: no timestamped pregame D&T forecast for this run (public pregame cells are "
                      "locked; API route needs a subscription and terms check)")
BPI_NOT_SUPPLIED = "NOT_SUPPLIED: no ESPN BPI capture taken before this run"
_PASS_STATUSES = ("PASS", "EVALUATED_NO_ACTION", "LEAN")


def _num(v) -> Optional[float]:
    try:
        return None if v in (None, "") else float(v)
    except (TypeError, ValueError):
        return None


def qualification(r: dict) -> str:
    """Production-qualified / Challenger / Research / Shadow / Pass / Not evaluated. Presentation only: it is read
    from the recorded status, registry role and research EV, and never changes any of them."""
    status, role = r.get("status"), r.get("release_role")
    ev, rev = _num(r.get("ev")), _num(r.get("research_ev"))
    if status == "PRODUCTION_QUALIFIED":
        return "Production-qualified"
    if role == "SHADOW" and ((ev or 0) > 0 or (rev or 0) > 0 or status not in _PASS_STATUSES + ("NOT_EVALUATED_BY_MODEL",)):
        return "Shadow"
    if role == "CHALLENGER" and (status == "QUALIFIED_NOT_WAGER_AUTHORIZED" or (ev or 0) > 0):
        return "Challenger"
    if (ev or 0) > 0 or (rev or 0) > 0 or status == "RESEARCH_POSITIVE_EV":
        return "Research"
    if status in _PASS_STATUSES:
        return "Pass"
    return "Not evaluated"


def load_wager_tickets(accounts_db: Path, run_id=None) -> list[dict]:
    """NBA full-game single tickets (open and settled) of the latest passed accounts run (or ``run_id``), keyed by
    Bovada event."""
    import sqlite3
    from contextlib import closing
    with closing(sqlite3.connect(Path(accounts_db).resolve().as_uri() + "?mode=ro", uri=True)) as con:
        rid = run_id if run_id is not None else con.execute("SELECT run_id FROM latest_passed_run").fetchone()[0]
        if rid is None:
            return []
        cols = ("bovada_reference", "placed_utc", "ticket_status", "bet_type", "market", "is_live", "selection",
                "direction", "price_american", "result", "legs_json")
        out = []
        for row in con.execute(f"SELECT {', '.join(cols)} FROM c_raw_tickets WHERE run_id=? AND sport='NBA'", (rid,)):
            t = dict(zip(cols, row))
            legs = json.loads(t["legs_json"]) if t["legs_json"] else []
            if t["bet_type"] != "Single" or t["is_live"] or len(legs) != 1 or legs[0].get("period") not in (None, "Game"):
                continue
            line = None
            if t["market"] in ("Spread", "Total"):
                try:
                    line = float(str(t["selection"]).split()[-1])
                except ValueError:
                    continue
            out.append(dict(event_id=str(legs[0].get("event_id", "")), market=t["market"], side=t["direction"],
                            line=line, price=t["price_american"], status=t["ticket_status"], result=t["result"],
                            placed_utc=t["placed_utc"]))
    return out


def _bet_line(t: dict) -> str:
    return "" if t["line"] is None else f"{t['line']:+g} " if t["market"] == "Spread" else f"{t['line']:g} "


def bet_status(r: dict, actual: Optional[dict]) -> str:
    """Actual wager status of this exact contract from the account ledger; not model attribution."""
    if actual is None:
        return "ACCOUNTS_DB_NOT_SUPPLIED"
    if "tickets" not in actual:
        return "TICKETS_NOT_LOADED"
    mine = [t for t in actual["tickets"] if t["event_id"] == str(r.get("event_id")) and t["market"] == r.get("market")
            and t["side"] == r.get("side")]
    if not mine:
        export_to = (actual.get("exposure") or {}).get("coverage_to")
        quoted = r.get("quote_as_of_utc")
        if export_to and quoted and _instant(export_to) >= _instant(quoted):
            return "NOT_BET"
        if not export_to:
            return "UNKNOWN: no account export imported"
        # weekly Tuesday import (2026-12-09): a bet placed after the export is not visible yet
        return f"NOT_BET as of the {_instant(export_to).astimezone(CT).strftime('%m/%d')} export"
    parts = []
    for t in sorted(mine, key=lambda t: t["placed_utc"] or ""):
        st = "OPEN" if t["status"] != "SETTLED" else f"SETTLED_{t['result'] or 'UNKNOWN'}"
        line, price = _num(r.get("line")), _num(r.get("american_odds"))
        if (t["line"] is not None and line is not None and abs(t["line"] - line) > 1e-9) or \
                (t["price"] is not None and price is not None and abs(t["price"] - price) > 1e-9):
            st += f" (bet at {_bet_line(t)}{t['price']:+g})"
        parts.append(st)
    return parts[0] if len(parts) == 1 else f"{len(parts)} tickets: " + "; ".join(parts)


def _signal_key(r: dict) -> tuple:
    return (r.get("away"), r.get("home"), r.get("market"), r.get("side"), r.get("model_release_id"))


def mark_signal_status(rows: list[dict], positive: list[dict], previous_positive: Optional[list[dict]]) -> list[dict]:
    """NEW / EXISTING / CHANGED / REMOVED / NOT_A_SIGNAL vs the previous run's positive-EV view (game identity, so a
    pasted and a captured board compare). Returns the previous signals whose contract is no longer on the board."""
    now = {_signal_key(p): p for p in positive}
    if previous_positive is None:
        for r in rows:
            r["nba_signal_status"] = "NO_PREVIOUS_SHEET" if _signal_key(r) in now else "NOT_A_SIGNAL"
        return []
    before = {_signal_key(p): p for p in previous_positive}
    for r in rows:
        k = _signal_key(r)
        p = before.get(k)
        if p:
            basis = p.get("ev_signal_basis")
            r.update(nba_prior_line=p.get("line"), nba_prior_odds=p.get("american_odds"),
                     nba_prior_basis=basis, nba_prior_ev=p.get("research_ev" if basis == "RESEARCH_BROAD_V3" else "ev"))
        if k in now:
            same = p is not None and _num(p.get("line")) == _num(r.get("line")) and \
                _num(p.get("american_odds")) == _num(r.get("american_odds")) and \
                p.get("ev_signal_basis") == now[k].get("ev_signal_basis")
            r["nba_signal_status"] = "NEW" if p is None else "EXISTING" if same else "CHANGED"
        else:
            r["nba_signal_status"] = "REMOVED" if k in before else "NOT_A_SIGNAL"
    on_board = {_signal_key(r) for r in rows}
    return [{**p, "nba_signal_status": "REMOVED"} for k, p in before.items() if k not in on_board]


def _start_source(row: dict, board: dict) -> str:
    if row.get("start_time_status") != "KNOWN":
        return "UNKNOWN_NOT_SUPPLIED"
    src = board.get("start_sources")
    if isinstance(src, dict):
        return src.get(f"{row['away']} @ {row['home']}", "BOARD")
    return src or "BOVADA_CAPTURE"


def window_fields(row, actual):
    values = windows(actual, row_segment(row), row.get("quote_as_of_utc"))
    return {"nba_cash_" + k: v for k, v in values.items()}


def build_v1(daily_rows: list[dict], fm_rows: list[dict], *, board: dict, run_id: str,
             actual: Optional[dict], retro: Optional[dict] = None) -> list[dict]:
    rows = c.merge_nba_runtime(daily_rows, fm_rows)
    exposure = _exposure(actual)
    for r in rows:
        r.update(run_id=run_id, source_kind=board["source_kind"], quote_freshness=board["quote_freshness"],
                 board_sha256=board["raw_sha256"], start_time_source=_start_source(r, board))
        r.update(_cash(r, actual))
        r.update(window_fields(r, actual))
        r.update(_retro(r, retro))
        r["cash_current_to_utc"] = pnl_current_to(r, actual)
        r.update(exposure)
        r["nba_qualification"] = qualification(r)
        r["nba_bet_status"] = bet_status(r, actual)
        if _blank_text(r.get("nba_dunks_threes_status")):
            r["nba_dunks_threes_status"] = DUNKS_NOT_SUPPLIED
        if _blank_text(r.get("nba_forecastcard_status")):
            r["nba_forecastcard_status"] = "NOT_SUPPLIED: no verified pregame Forecast Card snapshot for this run"
        if _blank_text(r.get("nba_espn_bpi_status")):
            r["nba_espn_bpi_status"] = BPI_NOT_SUPPLIED
    problems = c.validate_v1(rows)
    if problems:
        raise c.ContractError(f"betsheet_run_v1 validation failed ({len(problems)}): {problems[:5]}")
    return rows


def _blank_text(v) -> bool:
    return v is None or str(v).strip() == ""


def _chrono(r: dict) -> tuple:
    return (r.get("start_time_utc") or "9999", r.get("away") or "", r.get("market") or "", r.get("side") or "",
            r.get("release_role") or "")


def _write_csv(path: Path, rows: list[dict], cols: list[str]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows([{k: ("" if r.get(k) is None else r.get(k)) for k in cols} for r in rows])


def _write_xlsx(path: Path, positive: list[dict], rows: list[dict], run: dict) -> Optional[str]:
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font
    except ImportError:
        return "openpyxl not installed; CSV and JSON are the record"
    wb = Workbook()
    wb.remove(wb.active)
    for title, data, cols in (("Positive EV", positive, POSITIVE_COLUMNS), ("All Rows", rows, c.V1_COLUMNS)):
        ws = wb.create_sheet(title)
        ws.append(cols)
        for cell in ws[1]:
            cell.font = Font(bold=True)
        for r in data:
            ws.append([r.get(k) for k in cols])
        ws.freeze_panes = "A2"
        if data:
            ws.auto_filter.ref = ws.dimensions
    ws = wb.create_sheet("Run")
    for k, v in run.items():
        ws.append([k, json.dumps(v) if isinstance(v, (dict, list)) else v])
    wb.save(path)
    return None


def previous_positive_view(previous_run_dir: Optional[Path]) -> Optional[list[dict]]:
    """The previous run's positive-EV view, or None when there is no previous v1 sheet to compare with."""
    if previous_run_dir is None:
        return None
    p = Path(previous_run_dir) / "betsheet_v1_positive_ev.csv"
    if not p.is_file():
        return None
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_v1(run_dir: Path, daily_rows: list[dict], fm_rows: list[dict], *, board: dict, run_id: str,
             actual: Optional[dict], retro: Optional[dict] = None,
             previous_positive: Optional[list[dict]] = None) -> dict:
    """Write the v1 outputs into ``run_dir``; return the manifest block (hashes and counts)."""
    rows = sorted(build_v1(daily_rows, fm_rows, board=board, run_id=run_id, actual=actual, retro=retro), key=_chrono)
    removed = mark_signal_status(rows, c.positive_ev_view(rows), previous_positive)
    return write_sheet_outputs(Path(run_dir), rows, removed, {"contract": c.CONTRACT, "run_id": run_id,
                                                              "board": board,
                                                              "pnl_current_to_utc": pnl_current_to({}, actual)})


def write_sheet_outputs(run_dir: Path, rows: list[dict], removed: list[dict], run_info: dict) -> dict:
    """betsheet_v1 (.csv/.json/.xlsx), its positive-EV view and master_betsheet_pos_ev for ``rows``."""
    rows = sorted(rows, key=_chrono)
    for r in rows:
        # Multi-slate aggregation reads the sealed CSV. Restore numeric types.
        for name in ("4w_bets", "ytd_bets", "4w_pnl", "ytd_pnl", "import_id", "link_run_id"):
            k = "nba_cash_" + name
            n = _num(r.get(k))
            r[k] = n if n is None or name.endswith("_pnl") else int(n)
    positive = c.positive_ev_view(rows)
    _write_csv(run_dir / "betsheet_v1.csv", rows, c.V1_COLUMNS)
    _write_csv(run_dir / "betsheet_v1_positive_ev.csv", positive, POSITIVE_COLUMNS)
    (run_dir / "betsheet_v1.json").write_bytes(json.dumps(
        {"contract": c.CONTRACT, "run_id": run_info.get("run_id"), "columns": c.V1_COLUMNS, "rows": rows},
        default=str, indent=1).encode("utf-8"))
    note = _write_xlsx(run_dir / "betsheet_v1.xlsx", positive, rows,
                       {**run_info, "rows": len(rows), "positive_ev_rows": len(positive)})
    out = {"contract": c.CONTRACT, "rows": len(rows), "positive_ev_rows": len(positive),
           "positive_by_basis": {b: sum(r["ev_signal_basis"] == b for r in positive)
                                 for b in ("ORIGINAL_MODEL", "RESEARCH_BROAD_V3")},
           "validation_problems": 0,
           "csv_sha256": _sha(run_dir / "betsheet_v1.csv"), "json_sha256": _sha(run_dir / "betsheet_v1.json"),
           "positive_ev_csv_sha256": _sha(run_dir / "betsheet_v1_positive_ev.csv")}
    out["xlsx_sha256"] = None if note else _sha(run_dir / "betsheet_v1.xlsx")
    if note:
        out["xlsx_note"] = note
    out["signal_status"] = {k: sum(r.get("nba_signal_status") == k for r in rows) for k in c.SIGNAL_STATUSES}
    out["removed_signals_off_board"] = [{k: p.get(k) for k in ("away", "home", "market", "side", "line",
                                         "american_odds", "model_release_id")} for p in removed]
    out["pnl_current_to_utc"] = run_info.get("pnl_current_to_utc")
    out["master_sha256"] = {p.name: _sha(p) for p in write_master(
        run_dir, positive, removed=removed, all_rows=rows, pnl_current_to=run_info.get("pnl_current_to_utc"))}
    return out


def off_board_removed(rows: list[dict], previous_positive: Optional[list[dict]]) -> list[dict]:
    """Previous signals whose contract is no longer on the board (marked REMOVED)."""
    if not previous_positive:
        return []
    on_board = {_signal_key(r) for r in rows}
    return [{**p, "nba_signal_status": "REMOVED"} for p in previous_positive if _signal_key(p) not in on_board]


__all__ = ["bet_status", "build_v1", "load_wager_tickets", "mark_signal_status", "off_board_removed",
           "previous_positive_view", "qualification", "write_sheet_outputs", "write_v1"]
