"""Classify a pinned Git-tree scan for NHL Adjusted Kelly recovery evidence.

This is a source-provenance audit only. It never calculates Kelly, reads prices
or accounts, or certifies a stake.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "docs/research/results/2026-12-21-nhl-adjusted-kelly-repo-scan-input.json"
INPUT_SHA256 = "7afc65d9623f9ed9ccc0f7ba2e0cb6a7b53b239c6b52b16249311a75254fd922"

GUARDS = [
    {
        "commit": "29c491aa36ba3669009e8db112da4b8e7d88dde8",
        "path": "docs/research/implementations/2026-11-25-nhl-day0-frozen-adapter.md",
        "blob_sha": "ecb765987036f92e80746e8f2a1e5861ebe962cf",
        "finding": "Adjusted Kelly is null because the NHL release supplies none",
    },
    {
        "commit": "29c491aa36ba3669009e8db112da4b8e7d88dde8",
        "path": "gambling/models/nhl/day0_legacy.py",
        "blob_sha": "a624b935b737fb35ed4388af8196859cb8d5c7e0",
        "finding": "adjusted_kelly=None and authorized_stake_usd=0",
    },
    {
        "commit": "09994bc6b8cf241d5bf253a456db388e3e722eeb",
        "path": "gambling/models/base.py",
        "blob_sha": "6e760d1412a3e6e562ceb3a73f04e4eb558387ab",
        "finding": "non-null Adjusted Kelly requires method and certification",
    },
    {
        "commit": "09994bc6b8cf241d5bf253a456db388e3e722eeb",
        "path": "gambling/scoring/pricing.py",
        "blob_sha": "588cbe8f56044e0aad593e9c986b5cd2ca882531",
        "finding": "pricing passes release-supplied Adjusted Kelly through and never computes it",
    },
    {
        "commit": "09994bc6b8cf241d5bf253a456db388e3e722eeb",
        "path": "gambling/scoring/sheet.py",
        "blob_sha": "24d9111f82c6b4a333ce672e78ebb99fff7abb20",
        "finding": "sheet preserves method, certification and null reason",
    },
]

EARLIER_EXTERNAL = {
    "v13_spec_sha256": "20748ba922247eb9328e1fc78f78db6f90dc59dfde467a5ada6e0c8580a09bef",
    "later_v15_reference_optimizer_sha256": "f8104117f94cd4f1305ad46783f0b1fffcc32336daa263a695c7a9cd5717fb10",
    "v15_acceptance_sha256": "79733d811c9cbd9e8465e5a228be7b372093f8cd58d0f83767ed0d2bb158ffbf",
    "status": "partial method lead only; not the original approved solver",
}


def read_snapshot() -> dict:
    raw = INPUT.read_bytes()
    if hashlib.sha256(raw).hexdigest() != INPUT_SHA256:
        raise ValueError("repository scan snapshot changed")
    return json.loads(raw)


def classify(path: str) -> str:
    lower = path.lower()
    if "nhl-adjusted-kelly-method-recovery" in lower:
        return "nhl_decision_only"
    if "nhl-2026-12-04/sizing_governance_audit.py" in lower:
        return "nhl_field_inventory_only"
    if "test_nhl_sizing_governance_audit.py" in lower:
        return "nhl_inventory_test"
    if "/nba_" in lower or "legacy_models/nba" in lower:
        return "foreign_nba"
    if "/nfl" in lower or "test_nfl" in lower:
        return "foreign_nfl"
    if "ncaafb" in lower:
        return "foreign_ncaafb"
    if "parlays" in lower:
        return "foreign_parlay"
    return "other"


def analyze() -> dict:
    source = read_snapshot()
    hits = [dict(row, classification=classify(row["path"])) for row in source["unique_hits"]]
    nhl = [row for row in hits if row["classification"].startswith("nhl_")]
    executable_nhl = [
        row for row in nhl
        if row["path"].endswith(".py")
        and row["classification"] not in {"nhl_field_inventory_only", "nhl_inventory_test"}
    ]
    foreign = [row for row in hits if row["classification"].startswith("foreign_")]
    return {
        "analysis_id": "nhl-adjusted-kelly-repo-gate-20261221",
        "night": "2026-12-20 CT",
        "checkpoint": "2026-12-21 06:00 CST",
        "classification": "repository provenance recovery; no sizing calculation",
        "authority_effect": "none",
        "source": {
            "path": str(INPUT.relative_to(ROOT)),
            "sha256": INPUT_SHA256,
            "captured_ct": source["captured_ct"],
            "query": source["query"],
        },
        "coverage": {
            "branch_heads": len(source["branches"]),
            "complete_recursive_trees": sum(row["tree_complete"] for row in source["branches"]),
            "unique_token_matched_paths": len(hits),
            "nhl_paths": len(nhl),
            "nhl_approved_executable_solver_or_generator_paths": len(executable_nhl),
            "foreign_or_other_sport_paths": len(foreign),
        },
        "branches": source["branches"],
        "path_classification": hits,
        "runtime_fail_closed_guards": GUARDS,
        "earlier_external_evidence": EARLIER_EXTERNAL,
        "missing_evidence": [
            "original NHL approval record and exact solver/version",
            "calibrated joint posterior predictive draw generator",
            "probability uncertainty calibration",
            "within-game and across-game dependence assumptions",
            "approved non-null numerical reference output",
            "verified prices and chronological exposure/drawdown evidence",
        ],
        "decision": "No approved executable NHL solver or posterior generator was recovered from the 17 pinned complete branch trees. Keep sizing blocked and continue recovery outside the reviewed repository heads.",
        "explicitly_not_supported": [
            "Adjusted Kelly certification or calculation",
            "stake or wager authorization",
            "model or tier promotion",
            "return, drawdown or cash-P&L inference",
            "production or daily-betsheet change",
        ],
    }


def main() -> None:
    print(json.dumps(analyze(), indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
