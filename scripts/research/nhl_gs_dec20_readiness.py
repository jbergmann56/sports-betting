"""Aggregate-only Grand Salami readiness checks for a saved research export.

The caller supplies a parsed document and preservation metadata.  This module
never emits row-level prices, account fields, wagers, balances, or cash data.
"""

from __future__ import annotations

from collections import Counter
from datetime import datetime


def _is_direct_gs(market: object) -> bool:
    value = str(market or "").casefold()
    return "grand salami" in value or value.startswith("gs ") or value == "gs"


def _parse_utc(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def audit_readiness(
    document: dict,
    *,
    source_name: str,
    source_sha256: str,
    source_bytes: int,
    preserved_at_utc: str,
    official_schedule_games: int,
    official_missing_matchups: list[str],
) -> dict:
    info = document.get("info") or {}
    board = document.get("board") or []
    rows = document.get("all_rows") or []

    starts = [row.get("start_utc") for row in board if row.get("start_utc")]
    earliest_start = min(starts) if starts else None
    preserved_lead_seconds = None
    if earliest_start:
        preserved_lead_seconds = (
            _parse_utc(earliest_start) - _parse_utc(preserved_at_utc)
        ).total_seconds()

    market_counts = Counter(str(row.get("market") or "") for row in rows)
    model_counts = Counter(str(row.get("model") or "") for row in rows)
    supported = [row for row in rows if row.get("p_win") is not None]
    releases = sorted(
        {
            str(row.get("release"))
            for row in supported
            if row.get("release") not in (None, "")
        }
    )
    direct_gs_rows = [row for row in rows if _is_direct_gs(row.get("market"))]
    direct_gs_settlement_rule = bool(
        direct_gs_rows and "push" in str(info.get("source") or "").casefold()
    )
    numeric_official_ids = [
        row.get("game_id")
        for row in board
        if str(row.get("game_id") or "").isdigit()
    ]
    original_times = [
        row.get("event_last_modified_utc")
        for row in board
        if row.get("event_last_modified_utc")
    ]

    failures = []
    if len(board) != official_schedule_games:
        failures.append("incomplete_official_schedule")
    if not direct_gs_rows:
        failures.append("missing_direct_grand_salami_quote")
    if not original_times:
        failures.append("missing_original_quote_times")
    if len(numeric_official_ids) != len(board):
        failures.append("missing_stable_official_game_ids")
    if not direct_gs_settlement_rule:
        failures.append("missing_direct_gs_settlement_rule")
    if preserved_lead_seconds is None or preserved_lead_seconds <= 0:
        failures.append("not_independently_preserved_before_first_start")

    result = {
        "classification": "capture-readiness only; no model grading",
        "source": {
            "name": source_name,
            "sha256": source_sha256,
            "bytes": source_bytes,
            "preserved_at_utc": preserved_at_utc,
        },
        "population": {
            "document_games": len(board),
            "declared_games": info.get("games"),
            "official_schedule_games": official_schedule_games,
            "official_missing_matchups": official_missing_matchups,
            "rows": len(rows),
            "supported_probability_rows": len(supported),
            "market_rows": dict(sorted(market_counts.items())),
            "model_rows": dict(sorted(model_counts.items())),
            "direct_grand_salami_rows": len(direct_gs_rows),
        },
        "chronology": {
            "earliest_start_utc": earliest_start,
            "preserved_lead_seconds": preserved_lead_seconds,
            "original_quote_times_present": len(original_times),
            "history_statement": info.get("history"),
        },
        "identity": {
            "numeric_official_game_ids_present": len(numeric_official_ids),
            "release_ids": releases,
        },
        "protocol": {
            "registered_window_seconds": 300,
            "same_book_window_assessable": bool(original_times and direct_gs_rows),
            "direct_gs_settlement_rule_present": direct_gs_settlement_rule,
            "eligible_dates_added": 0,
            "failures": failures,
            "passed": not failures,
        },
        "privacy": {
            "row_level_quotes_emitted": False,
            "account_fields_emitted": False,
            "cash_or_wager_fields_emitted": False,
        },
        "decision": "FAIL_CLOSED" if failures else "ELIGIBLE_FOR_PAIRED_SCORING",
    }

    return result
