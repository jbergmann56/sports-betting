"""betsheet_run_v1 writer for NFL (migration step F3).

Rows come straight from the frozen REV2-CAL scorer through ``assemble`` (one row per quoted side x release); this
module only adds provenance, the accounts cash / open-exposure blocks and the NFL extension, then writes
``betsheet_v1.csv`` / ``.json`` / ``.xlsx`` and ``betsheet_v1_positive_ev.csv``. It never re-scores, re-tiers or
sizes anything (NFL sizing is unchanged), and it never fills a price, probability or start time that the scorer or
the board did not supply.

Each slate-cutoff row carries its stale (FROZEN_ASOF_FALLBACK) counterpart as ``nfl_comparison_*``; the stale
releases also appear as rows of their own, marked ``nfl_feature_cutoff=FROZEN_ASOF_FALLBACK``.
An external baseline (nfelo, step F6) is accepted only as ``nfl_baseline_*`` with authorization
``EXTERNAL_BASELINE_NOT_AUTHORIZED``; with none supplied ``nfl_baseline_status`` is NOT_SUPPLIED and the rest stay blank.
``baseline`` maps quote_id -> dict(source, status, p_win).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Mapping, Optional

from gambling.betsheets import contract as c
from gambling.betsheets.v1_common import _cash, _chrono, _exposure, _retro, _sha, _write_csv, write_xlsx

POSITIVE_COLUMNS = ["ev_signal_basis"] + c.NFL_V1_COLUMNS


def _cutoff_of(release_id: str, slate_releases: set) -> str:
    return "SLATE_BOUNDARY" if release_id in slate_releases else "FROZEN_ASOF_FALLBACK"


def build_v1(rows: list[dict], *, board: Mapping, run_id: str, week: int, slate_boundary: Optional[str],
             pairs: Mapping[str, str], slate_releases: set, actual: Optional[dict] = None,
             retro: Optional[dict] = None, baseline: Optional[Mapping] = None) -> list[dict]:
    """``pairs`` maps each slate release id to its stale comparison release id."""
    by_key = {(r["quote_id"], r["model_release_id"]): r for r in rows}
    exposure = _exposure(actual)
    per_game = board.get("games") or {}
    out = []
    for src in rows:
        r = dict.fromkeys(c.NFL_V1_COLUMNS)
        r.update({k: (None if src[k] == "" else src[k]) for k in c.CORE_COLUMNS})
        g = per_game.get(str(src["event_id"]), {})
        r["start_time_status"] = "KNOWN" if not c._blank(r["start_time_utc"]) else "UNKNOWN_NOT_SUPPLIED"
        start_src = g.get("start_source")
        r.update(run_id=run_id, source_kind=board["source_kind"],
                 quote_freshness=g.get("freshness") or "HISTORICAL_OR_UNVERIFIED",
                 board_sha256=board.get("raw_sha256"),
                 start_time_source=start_src if r["start_time_status"] == "KNOWN" else "UNKNOWN_NOT_SUPPLIED")
        r.update(_cash(r, actual))
        r.update(_retro(r, retro))
        r.update(exposure)
        rel = src["model_release_id"]
        r["nfl_week"] = week
        r["nfl_feature_cutoff"] = _cutoff_of(rel, slate_releases)
        r["nfl_slate_boundary"] = slate_boundary if rel in slate_releases else None
        r["nfl_quote_freshness_game"] = g.get("freshness")
        r["nfl_start_time_conflict"] = json.dumps(g["start_conflict"], sort_keys=True) if g.get("start_conflict") else None
        cmp_rel = pairs.get(rel)
        other = by_key.get((src["quote_id"], cmp_rel)) if cmp_rel else None
        if other is not None:
            r.update(nfl_comparison_release_id=cmp_rel, nfl_comparison_tier=other["original_tier"],
                     nfl_comparison_status=other["model_status"], nfl_comparison_p_win=other["p_win"],
                     nfl_comparison_ev=other["ev"], nfl_comparison_full_kelly=other["full_kelly"])
        b = baseline.get(src["quote_id"]) if baseline else None
        if b is None:
            r["nfl_baseline_status"] = "NOT_SUPPLIED"
        else:
            r.update(nfl_baseline_source=b["source"], nfl_baseline_status=b["status"])
            if b.get("p_win") is not None:
                r.update(nfl_baseline_p_win=b["p_win"], nfl_baseline_authorization=c.NFL_BASELINE_AUTHORIZATION)
        for k in c.NFL_V1_COLUMNS:
            if r[k] == "":
                r[k] = None
        out.append(r)
    problems = c.validate_v1(out)
    if problems:
        raise c.ContractError(f"betsheet_run_v1 (NFL) validation failed ({len(problems)}): {problems[:5]}")
    return out


def write_v1(run_dir: Path, rows: list[dict], *, board: Mapping, run_id: str, week: int,
             slate_boundary: Optional[str], pairs: Mapping[str, str], slate_releases: set,
             actual: Optional[dict] = None, retro: Optional[dict] = None, baseline: Optional[Mapping] = None) -> dict:
    run_dir = Path(run_dir)
    built = sorted(build_v1(rows, board=board, run_id=run_id, week=week, slate_boundary=slate_boundary, pairs=pairs,
                            slate_releases=slate_releases, actual=actual, retro=retro, baseline=baseline),
                   key=_chrono)
    positive = c.positive_ev_view(built)
    _write_csv(run_dir / "betsheet_v1.csv", built, c.NFL_V1_COLUMNS)
    _write_csv(run_dir / "betsheet_v1_positive_ev.csv", positive, POSITIVE_COLUMNS)
    (run_dir / "betsheet_v1.json").write_bytes(json.dumps(
        {"contract": c.CONTRACT, "sport": "NFL", "run_id": run_id, "columns": c.NFL_V1_COLUMNS, "rows": built},
        default=str, indent=1).encode("utf-8"))
    info = {"contract": c.CONTRACT, "sport": "NFL", "run_id": run_id, "week": week, "rows": len(built),
            "positive_ev_rows": len(positive)}
    note = write_xlsx(run_dir / "betsheet_v1.xlsx", positive, built, info, c.NFL_V1_COLUMNS, POSITIVE_COLUMNS)
    out = {"contract": c.CONTRACT, "rows": len(built), "positive_ev_rows": len(positive),
           "validation_problems": 0, "csv_sha256": _sha(run_dir / "betsheet_v1.csv"),
           "json_sha256": _sha(run_dir / "betsheet_v1.json"),
           "positive_ev_csv_sha256": _sha(run_dir / "betsheet_v1_positive_ev.csv"),
           "xlsx_sha256": None if note else _sha(run_dir / "betsheet_v1.xlsx")}
    if note:
        out["xlsx_note"] = note
    return out


__all__ = ["build_v1", "write_v1"]
