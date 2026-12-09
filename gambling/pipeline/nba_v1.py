"""NBA writer for betsheet_run_v1 (migration steps N4 and N5).

Takes the rows a ``daily NBA`` run already computed (the 54-column shared sheet and the full-market rows), merges
them with ``gambling.betsheets.contract.merge_nba_runtime`` (which refuses any disagreement between the two model
computations), adds intake provenance, the cash P&L block and open exposure, validates, and writes

* ``betsheet_v1.csv`` / ``betsheet_v1.json``: every row (one per quoted side x release);
* ``betsheet_v1_positive_ev.csv``: the positive-EV view, a filter over the same rows, chronological;
* ``betsheet_v1.xlsx``: sheets "Positive EV", "All Rows", "Run".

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
from gambling.betsheets.v1_common import (_cash, _chrono, _exposure, _instant, _retro, _sha, _write_csv,  # noqa: F401
                                          latest_retro_report, write_xlsx)

POSITIVE_COLUMNS = ["ev_signal_basis"] + c.V1_COLUMNS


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
    note = write_xlsx(run_dir / "betsheet_v1.xlsx", positive, rows, run_info, c.V1_COLUMNS, POSITIVE_COLUMNS)
    out = {"contract": c.CONTRACT, "rows": len(rows), "positive_ev_rows": len(positive),
           "positive_by_basis": {b: sum(r["ev_signal_basis"] == b for r in positive)
                                 for b in ("ORIGINAL_MODEL", "RESEARCH_BROAD_V3")},
           "validation_problems": 0,
           "csv_sha256": _sha(run_dir / "betsheet_v1.csv"), "json_sha256": _sha(run_dir / "betsheet_v1.json"),
           "positive_ev_csv_sha256": _sha(run_dir / "betsheet_v1_positive_ev.csv")}
    out["xlsx_sha256"] = None if note else _sha(run_dir / "betsheet_v1.xlsx")
    if note:
        out["xlsx_note"] = note
    return out


__all__ = ["build_v1", "latest_retro_report", "write_v1"]
