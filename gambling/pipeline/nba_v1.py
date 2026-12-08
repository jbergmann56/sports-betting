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


def _retro(row: dict, retro: Optional[dict]) -> dict:
    """Cash of tickets the CURRENT release retrospectively qualifies (gambling.performance.retro_nba report)."""
    if retro is None:
        return dict(cash_retro_basis="RETRO_REPORT_NOT_SUPPLIED")
    tier = row.get("original_tier")
    if row.get("model_status") == "NOT_EVALUATED_BY_MODEL" or tier in (None, "", "NONE", "Pass"):
        return {}
    basis = (f"RETROSPECTIVE_CURRENT_AUTHORITY (not pre-bet): settled tickets the release qualifies today at the "
             f"price taken; accounts run {retro.get('accounts_run_id')}; report {retro.get('report')}")
    cutoff = row.get("quote_as_of_utc") or ""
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


def _start_source(row: dict, board: dict) -> str:
    if row.get("start_time_status") != "KNOWN":
        return "UNKNOWN_NOT_SUPPLIED"
    src = board.get("start_sources")
    if isinstance(src, dict):
        return src.get(f"{row['away']} @ {row['home']}", "BOARD")
    return src or "BOVADA_CAPTURE"


def build_v1(daily_rows: list[dict], fm_rows: list[dict], *, board: dict, run_id: str,
             actual: Optional[dict], retro: Optional[dict] = None) -> list[dict]:
    rows = c.merge_nba_runtime(daily_rows, fm_rows)
    exposure = _exposure(actual)
    for r in rows:
        r.update(run_id=run_id, source_kind=board["source_kind"], quote_freshness=board["quote_freshness"],
                 board_sha256=board["raw_sha256"], start_time_source=_start_source(r, board))
        r.update(_cash(r, actual))
        r.update(_retro(r, retro))
        r.update(exposure)
    problems = c.validate_v1(rows)
    if problems:
        raise c.ContractError(f"betsheet_run_v1 validation failed ({len(problems)}): {problems[:5]}")
    return rows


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


def write_v1(run_dir: Path, daily_rows: list[dict], fm_rows: list[dict], *, board: dict, run_id: str,
             actual: Optional[dict], retro: Optional[dict] = None) -> dict:
    """Write the v1 outputs into ``run_dir``; return the manifest block (hashes and counts)."""
    run_dir = Path(run_dir)
    rows = sorted(build_v1(daily_rows, fm_rows, board=board, run_id=run_id, actual=actual, retro=retro), key=_chrono)
    positive = c.positive_ev_view(rows)
    _write_csv(run_dir / "betsheet_v1.csv", rows, c.V1_COLUMNS)
    _write_csv(run_dir / "betsheet_v1_positive_ev.csv", positive, POSITIVE_COLUMNS)
    (run_dir / "betsheet_v1.json").write_bytes(json.dumps(
        {"contract": c.CONTRACT, "run_id": run_id, "columns": c.V1_COLUMNS, "rows": rows}, default=str,
        indent=1).encode("utf-8"))
    run_info = {"contract": c.CONTRACT, "run_id": run_id, "board": board, "rows": len(rows),
                "positive_ev_rows": len(positive)}
    note = _write_xlsx(run_dir / "betsheet_v1.xlsx", positive, rows, run_info)
    out = {"contract": c.CONTRACT, "rows": len(rows), "positive_ev_rows": len(positive),
           "positive_by_basis": {b: sum(r["ev_signal_basis"] == b for r in positive)
                                 for b in ("ORIGINAL_MODEL", "RESEARCH_BROAD_V3")},
           "validation_problems": 0,
           "csv_sha256": _sha(run_dir / "betsheet_v1.csv"), "json_sha256": _sha(run_dir / "betsheet_v1.json"),
           "positive_ev_csv_sha256": _sha(run_dir / "betsheet_v1_positive_ev.csv")}
    out["xlsx_sha256"] = None if note else _sha(run_dir / "betsheet_v1.xlsx")
    if note:
        out["xlsx_note"] = note
    out["master_sha256"] = {p.name: _sha(p) for p in write_master(run_dir, positive)}
    return out


__all__ = ["build_v1", "write_v1"]
