"""Reconcile the December 21 GS slate with the prior four-date gate audit.

Research-only module. It reads committed JSON evidence and returns a result;
it does not fetch, capture, score, price, bet, or write to a database.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PRIOR_PATH = ROOT / "docs/research/results/2026-12-21-nhl-gs-blocker-coverage.json"
NEW_PATH = ROOT / "docs/research/results/2026-12-21-nhl-gs-slate-audit.json"
PRIOR_SHA256 = "3df99043bd8f344f6f7d64856945e7063e3562fdbfa5d5e279c5570290e4d931"
NEW_SHA256 = "f6c78ea85d44ad2623bbea1cba78e75b3a4d9b8a8abe17fb023a9c5c964c7021"


def _read_pinned(path: Path, expected_sha256: str) -> dict:
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError(f"pinned input changed: {path}")
    return json.loads(raw)


def analyze() -> dict:
    prior = _read_pinned(PRIOR_PATH, PRIOR_SHA256)
    new = _read_pinned(NEW_PATH, NEW_SHA256)

    prior_population = prior["population"]
    new_games = len(new["ids"])
    required_new_total_sides = new["direct_total_sides"] + new["constituent_total_sides"]

    gate_coverage = [
        {"gate": "complete_official_slate_membership", "dates_passing": 1, "dates_total": 5},
        {"gate": "stable_official_game_ids", "dates_passing": 1, "dates_total": 5},
        {
            "gate": "explicit_rule_field_present",
            "dates_passing": 1,
            "dates_total": 5,
            "limitation": "December 21 rule is user supplied; independent settlement confirmation pending",
        },
        {"gate": "authenticated_direct_gs_quote", "dates_passing": 0, "dates_total": 5},
        {"gate": "original_direct_quote_times", "dates_passing": 0, "dates_total": 5},
        {"gate": "original_constituent_quote_times", "dates_passing": 0, "dates_total": 5},
        {"gate": "independently_verified_same_book", "dates_passing": 0, "dates_total": 5},
        {"gate": "five_minute_prepuck_window", "dates_passing": 0, "dates_total": 5},
    ]

    return {
        "analysis_id": "nhl-gs-night-delta-20261221-2200",
        "task_key": "nhl-gs|2026-12-21|pr94|a1-a2",
        "night_start_date_ct": "2026-12-21",
        "checkpoint_ct": "2026-12-21T22:00:00-06:00",
        "classification": "retrospective evidence-intake and protocol-coverage reconciliation; no outcome scoring",
        "assigned_pr": {
            "number": 94,
            "branch": "research/nhl-gs-recovery-20261218",
            "opening_head": "c6431cf93ec0b8881af2bff79560b5198762dbf4",
        },
        "read_only_cross_checks": {
            "pr80": {
                "head": "56f26a94c30c7fd8962aa56588c4a3c7346ebe74",
                "since_handoff_head": "739c2dd14b4d0377ac3067f015079de89d6b697d",
                "new_commits": 15,
                "changed_paths": 16,
                "new_a1_a2_source_evidence": 0,
                "classification": "individual-game and historical individual-market work; excluded",
            },
            "pr99": {
                "head": "2e4eb6309e3e46e4b15250faefe0e5741acbaa5a",
                "since_night_open_head": "d9fa4f26312082beca3a7d73296b8454777fbadb",
                "new_commits": 1,
                "changed_paths": 11,
                "new_a1_a2_source_evidence": 0,
                "classification": "shared handoff and individual-game/A4/A5 synthesis; read only",
            },
        },
        "sources": {
            "prior_four_date_coverage": {
                "path": str(PRIOR_PATH.relative_to(ROOT)),
                "sha256": PRIOR_SHA256,
            },
            "december_21_slate": {
                "path": str(NEW_PATH.relative_to(ROOT)),
                "git_blob": "d1ca222589e9c7643ec4d540b6d2efaaf786d81a",
                "sha256": NEW_SHA256,
                "constituent_source_sha256": new["constituents"]["sha256"],
                "aggregate_source_sha256": new["source"]["sha256"],
                "schedule_sha256": new["schedule_sha256"],
            },
        },
        "new_slate": {
            "date": "2026-12-21",
            "official_game_ids": new["ids"],
            "games": new_games,
            "required_total_sides": required_new_total_sides,
            "direct_total_sides": new["direct_total_sides"],
            "constituent_total_sides": new["constituent_total_sides"],
            "original_quote_times": new["original_quote_times"],
            "timestamp_coverage": new["original_quote_times"] / required_new_total_sides,
            "feature_history_through": new["feature_history_through"],
            "documented": new["documented"],
            "unverified": new["unverified"],
            "eligibility": new["eligibility"],
            "primary_admissions": new["primary_admissions"],
        },
        "combined_coverage": {
            "dates": prior_population["dates"] + 1,
            "date_range": [prior_population["date_range"][0], "2026-12-21"],
            "games": prior_population["games"] + new_games,
            "direct_total_sides": prior_population["direct_total_sides"] + new["direct_total_sides"],
            "constituent_total_sides": prior_population["constituent_total_sides"] + new["constituent_total_sides"],
            "eligible_dates": prior_population["eligible_dates"] + int(new["eligibility"]),
            "prospective_rows_added": 0,
            "gate_coverage": gate_coverage,
        },
        "model_release_context": {
            "exact_v15": "BLOCKED: original issued ledger not recovered",
            "market_sum_poisson": "registered control; not scored because primary cohort is empty",
            "v14_original": "audit comparator only; not scored on this ineligible slate",
            "integer_split_and_parity": "registered challengers; not scored on this ineligible slate",
        },
        "decision": "NO_NEW_ELIGIBLE_A1_A2_EVIDENCE_PRIMARY_COHORT_REMAINS_EMPTY",
        "explicitly_unavailable": [
            "prospective Brier score and log loss",
            "calibration",
            "price-dependent EV, ROI or CLV",
            "Kelly, tier, stake or wagering authorization",
            "actual cash P&L",
            "model promotion",
        ],
        "next_action": "Admit only a new complete same-book direct/constituent capture with original per-quote times and independently verified rules, or immutable original V15/October 25 receipt evidence.",
    }
