"""Summarize real archived GS capture coverage against the registered protocol.

Input is an already committed readiness result. No private archive, price,
account row, outcome or model probability is read here.
"""

from __future__ import annotations

from datetime import datetime
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "docs/research/results/2026-12-20-nhl-gs-paired-cohort-readiness.json"
INPUT_SHA256 = "de24f97d9cc847b9ffa4c0dd0e563cc50a1f549a7e6cf8b20be0a0a0f7f4ee3f"

GATES = [
    ("complete_official_slate_membership", "official_slate_membership_unverified"),
    ("stable_official_game_ids", "stable_official_game_ids_missing"),
    ("authenticated_direct_gs_quote", "direct_quote_authentication_unverified"),
    ("explicit_direct_settlement_rule", "settlement_rule_missing"),
    ("original_direct_quote_times", "direct_original_capture_times_missing"),
    ("original_constituent_quote_times", "constituent_original_capture_times_missing"),
    ("independently_verified_same_book", "same_book_identity_not_independently_verified"),
    ("five_minute_prepuck_window", "five_minute_prepuck_window_unverified"),
]


def read_input() -> dict:
    raw = INPUT.read_bytes()
    if hashlib.sha256(raw).hexdigest() != INPUT_SHA256:
        raise ValueError("paired-cohort readiness input changed")
    return json.loads(raw)


def latest_by_date(rows: list[dict]) -> list[dict]:
    latest: dict[str, dict] = {}
    for row in rows:
        current = latest.get(row["date"])
        if current is None or datetime.fromisoformat(row["run_started_utc"]) > datetime.fromisoformat(current["run_started_utc"]):
            latest[row["date"]] = row
    return [latest[key] for key in sorted(latest)]


def analyze() -> dict:
    source = read_input()
    rows = latest_by_date(source["all_runs"])
    gate_rows = []
    for gate, reason in GATES:
        passed = sum(reason not in row["blocked_reasons"] for row in rows)
        gate_rows.append({
            "gate": gate,
            "dates_passing": passed,
            "dates_blocked": len(rows) - passed,
            "required_for_primary": True,
        })
    per_date = []
    for row in rows:
        missing = [gate for gate, reason in GATES if reason in row["blocked_reasons"]]
        per_date.append({
            "date": row["date"],
            "games": row["games"],
            "direct_pair_present": row["direct_total_sides"] == 2,
            "feature_history_strictly_prior": row["feature_history_strictly_prior"],
            "run_started_before_first_puck": row["run_started_before_first_puck"],
            "missing_primary_gates": missing,
            "missing_primary_gate_count": len(missing),
            "eligible": row["eligible"],
        })
    return {
        "analysis_id": "nhl-gs-blocker-coverage-20261221",
        "night": "2026-12-20 CT",
        "checkpoint": "2026-12-21 06:00 CST",
        "classification": "retrospective evidence-coverage reconciliation; no model scoring",
        "authority_effect": "none",
        "source": {
            "path": str(INPUT.relative_to(ROOT)),
            "sha256": INPUT_SHA256,
            "selection": "latest archived run per date",
        },
        "population": {
            "dates": len(rows),
            "date_range": [rows[0]["date"], rows[-1]["date"]],
            "games": sum(row["games"] for row in rows),
            "direct_total_sides": sum(row["direct_total_sides"] for row in rows),
            "constituent_total_sides": sum(row["constituent_total_sides"] for row in rows),
            "eligible_dates": sum(row["eligible"] for row in rows),
            "prospective_rows_added": 0,
        },
        "available_controls": {
            "dates_with_direct_pair": sum(row["direct_total_sides"] == 2 for row in rows),
            "dates_with_strictly_prior_features": sum(row["feature_history_strictly_prior"] for row in rows),
            "dates_with_run_start_before_puck": sum(row["run_started_before_first_puck"] for row in rows),
        },
        "primary_gate_coverage": gate_rows,
        "per_date": per_date,
        "decision": "All four archived dates have structural direct pairs, prior-only features and pregame run starts, but each still lacks all eight primary provenance/chronology gates. Keep the prospective cohort empty.",
        "explicitly_not_supported": [
            "calibration or model comparison",
            "EV, ROI, CLV, Kelly or stake",
            "model promotion or production change",
            "cash-P&L inference",
        ],
        "next_action": "Capture one complete future same-book slate with official membership and IDs, authenticated direct quote, explicit rules, original direct/constituent timestamps and a verified five-minute pre-puck window.",
    }


def main() -> None:
    print(json.dumps(analyze(), indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
