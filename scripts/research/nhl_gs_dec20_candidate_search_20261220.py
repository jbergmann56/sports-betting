"""Aggregate-only search of two Dec. 20 NHL exports for a direct GS receipt.

The input documents contain private/account fields.  This reader intentionally
emits only source-level counts, chronology, protocol gates, and redaction flags.
Historical `recent_segments` rows are inventory summaries, not current quotes.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path


def _utc(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _direct_gs(market: object) -> bool:
    text = str(market or "").casefold()
    return "grand salami" in text or text == "gs" or text.startswith("gs ")


def inspect(path: Path, *, preserved_at_utc: str, expected_sha256: str, official_games: int = 9) -> dict:
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != expected_sha256:
        raise ValueError(f"source hash mismatch for {path.name}")
    doc = json.loads(raw)
    info = doc.get("info") or {}
    board = doc.get("board") or []
    active = doc.get("all_rows") or []
    starts = [row.get("start_utc") for row in board if row.get("start_utc")]
    first_start = min(starts) if starts else None
    original_times = [
        row.get("event_last_modified_utc")
        for row in board
        if row.get("event_last_modified_utc")
    ]
    numeric_ids = [row for row in board if str(row.get("game_id") or "").isdigit()]
    direct = [row for row in active if _direct_gs(row.get("market"))]
    historical = [
        row for row in (doc.get("recent_segments") or [])
        if _direct_gs(row.get("market"))
    ]
    explicit = doc.get("grand_salami")
    lead = None if first_start is None else (_utc(first_start) - _utc(preserved_at_utc)).total_seconds()
    failures = []
    if len(board) != official_games:
        failures.append("incomplete_official_schedule")
    if not direct and explicit is None:
        failures.append("missing_direct_grand_salami_quote")
    if not original_times:
        failures.append("missing_original_quote_times")
    if len(numeric_ids) != len(board):
        failures.append("missing_stable_official_game_ids")
    if first_start is None or lead is None or lead <= 0:
        failures.append("not_independently_preserved_before_first_represented_start")
    return {
        "source": {
            "name": path.name,
            "sha256": digest,
            "bytes": len(raw),
            "preserved_at_utc": preserved_at_utc,
        },
        "coverage": {
            "document_games": len(board),
            "declared_contracts": info.get("contracts"),
            "active_rows": len(active),
            "official_schedule_games": official_games,
            "direct_gs_active_rows": len(direct),
            "explicit_grand_salami_object_present": explicit is not None,
            "historical_gs_segment_summaries_ignored": len(historical),
        },
        "chronology": {
            "first_represented_start_utc": first_start,
            "preserved_lead_seconds": lead,
            "original_quote_times_present": len(original_times),
        },
        "identity": {
            "numeric_official_game_ids_present": len(numeric_ids),
        },
        "protocol": {
            "failures": failures,
            "passed": not failures,
            "eligible_dates_added": 0,
        },
        "privacy": {
            "row_level_quotes_emitted": False,
            "account_cash_wager_fields_emitted": False,
        },
    }


def compare(candidates: list[dict]) -> dict:
    eligible = [c for c in candidates if c["protocol"]["passed"]]
    return {
        "analysis_id": "nhl-gs-dec20-candidate-search-20261220-2300",
        "objective": "Search distinct pre-outcome Dec. 20 exports for the missing direct Grand Salami receipt without exposing private rows.",
        "classification": "capture-readiness provenance audit; no model grading",
        "baseline": "0 eligible prospective paired Grand Salami dates",
        "candidates": candidates,
        "result": {
            "candidate_exports": len(candidates),
            "eligible_exports": len(eligible),
            "eligible_dates_added": 0,
            "direct_gs_active_rows_total": sum(c["coverage"]["direct_gs_active_rows"] for c in candidates),
            "historical_segment_rows_excluded": sum(c["coverage"]["historical_gs_segment_summaries_ignored"] for c in candidates),
        },
        "decision": "NO_DIRECT_GS_RECEIPT_FOUND",
        "limitations": [
            "The two exports are distinct snapshots, not independent sportsbook observations.",
            "Historical recent-segment summaries are not current direct quotes and were excluded.",
            "Missing direct GS rows and original quote times prevent paired-cohort admission.",
            "No probability, calibration, EV, ROI, Kelly, tier, cash-P&L, promotion, import, or operational-sync claim is supported.",
        ],
        "next_action": "Resume P1 exact issued V15-ledger/original-receipt recovery; P0 remains blocked without an actual operational-store receipt and independent readback.",
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("early", type=Path)
    parser.add_argument("updated", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    candidates = [
        inspect(
            args.early,
            preserved_at_utc="2026-12-20T00:32:49.280492Z",
            expected_sha256="484d92555199698b9c28766ab110bd9db158290904d23c8e8acc1cd85d3083cb",
        ),
        inspect(
            args.updated,
            preserved_at_utc="2026-12-20T13:55:25.918674Z",
            expected_sha256="1a769229851dd560602973bb02cf755a6e1b6d900c5e718a87625242b43fe927",
        ),
    ]
    args.output.write_text(json.dumps(compare(candidates), indent=2) + "\n")


if __name__ == "__main__":
    main()
