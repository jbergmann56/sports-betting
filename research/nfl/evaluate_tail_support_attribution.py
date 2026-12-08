"""Run research-only row-level joint-tail attribution from an authenticated export.

The input contract requires model/forecast/feature/quote/outcome provenance and
only applies the classifier from support_attribution.py. It never fits,
smooths, rewrites probabilities or evaluates performance.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from typing import Mapping

from research.nfl.support_attribution import SCHEMA, classify_joint_tail

RUNNER_SCHEMA = "NFL_JOINT_TAIL_ATTRIBUTION_RUNNER_V1_RESEARCH_20261205"
CANDIDATE_ID = "NFL_TARGET_PROJECTION_FIXED_PUSH_V1_RESEARCH_20261204"


def _time(value, name):
    if not isinstance(value, str) or not value:
        raise ValueError(f"INVALID_{name}")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError(f"NAIVE_{name}")
    return parsed.astimezone(timezone.utc)


def attribute_export(payload: Mapping):
    if not isinstance(payload, Mapping):
        raise ValueError("EXPORT_OBJECT_REQUIRED")
    if payload.get("candidate_id") != CANDIDATE_ID:
        raise ValueError("UNEXPECTED_CANDIDATE_ID")
    source_hashes = payload.get("source_sha256")
    if not isinstance(source_hashes, Mapping) or not source_hashes:
        raise ValueError("SOURCE_HASH_MANIFEST_REQUIRED")
    cutoff = _time(payload.get("audit_cutoff_utc"), "AUDIT_CUTOFF_UTC")
    rows = payload.get("rows")
    if not isinstance(rows, list) or not rows:
        raise ValueError("ROW_EXPORT_REQUIRED")
    required = {
        "row_id", "branch", "market_pair", "game_id", "forecast_time_utc",
        "feature_cutoff_utc", "quote_cutoff_utc", "outcome_observed_utc",
        "prior_weights", "projected_weights", "settlement_cells",
        "observed_cell",
    }
    seen = set()
    results = []
    for row in rows:
        if not isinstance(row, Mapping) or not required.issubset(row):
            raise ValueError("ROW_FIELDS_MISSING")
        row_id = row["row_id"]
        if not isinstance(row_id, str) or not row_id or row_id in seen:
            raise ValueError("DUPLICATE_OR_INVALID_ROW_ID")
        seen.add(row_id)
        forecast = _time(row["forecast_time_utc"], "FORECAST_TIME_UTC")
        feature = _time(row["feature_cutoff_utc"], "FEATURE_CUTOFF_UTC")
        quote = _time(row["quote_cutoff_utc"], "QUOTE_CUTOFF_UTC")
        outcome = _time(row["outcome_observed_utc"], "OUTCOME_OBSERVED_UTC")
        if feature > forecast or quote > forecast or forecast >= outcome:
            raise ValueError("POINT_IN_TIME_ORDERING_FAILED")
        if forecast > cutoff or feature > cutoff or quote > cutoff:
            raise ValueError("AUDIT_CUTOFF_FAILED")
        if not isinstance(row["branch"], str) or not row["branch"]:
            raise ValueError("BRANCH_REQUIRED")
        if not isinstance(row["market_pair"], str) or not row["market_pair"]:
            raise ValueError("MARKET_PAIR_REQUIRED")
        result = classify_joint_tail(
            row["prior_weights"], row["projected_weights"],
            row["settlement_cells"], row["observed_cell"],
            zero_tolerance=float(row.get("zero_tolerance", 0.0)),
            near_zero_tolerance=float(row.get("near_zero_tolerance", 1e-12)),
        )
        results.append({
            "row_id": row_id, "branch": row["branch"],
            "market_pair": row["market_pair"], "game_id": row["game_id"],
            "origin": result["origin"],
            "prior_cell_mass": result["prior_cell_mass"],
            "projected_cell_mass": result["projected_cell_mass"],
            "mass_change": result["mass_change"],
        })
    counts = Counter(
        (result["branch"], result["market_pair"], result["origin"])
        for result in results
    )
    return {
        "schema": RUNNER_SCHEMA,
        "classifier_schema": SCHEMA,
        "candidate_id": CANDIDATE_ID,
        "audit_cutoff_utc": cutoff.isoformat(),
        "source_sha256": dict(source_hashes),
        "rows": len(results),
        "counts": {
            "|".join(key): value for key, value in sorted(counts.items())
        },
        "row_results": results,
        "outcome_used_for_fit": False,
        "probabilities_changed": False,
        "model_refit": False,
        "production_authority": False,
        "actual_cash_pnl_computed": False,
    }


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    with open(args.input, encoding="utf-8") as source:
        payload = json.load(source)
    result = attribute_export(payload)
    with open(args.output, "x", encoding="utf-8") as target:
        json.dump(result, target, indent=2, sort_keys=True)
        target.write("\n")
