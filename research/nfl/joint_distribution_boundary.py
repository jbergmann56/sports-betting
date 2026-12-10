"""Fail-closed boundary for NFL joint score/outcome research.

This validates target-vector evidence and schema compatibility. It does not fit
a joint distribution, reconcile incompatible targets by inference, rewrite
forecasts, or change production scoring.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
import math
import re

_SHA = re.compile(r"^[0-9a-fA-F]{64}$")
_RELEASES = {"NFL_REV2_CAL_20261024", "NFL_W8_FULL_SLOPE_20261026"}


def _time(value):
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed.astimezone(timezone.utc) if parsed.tzinfo else None


def _hash(value):
    return isinstance(value, str) and _SHA.fullmatch(value) is not None


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if math.isfinite(value) else None


def preflight_joint_target_vectors(rows, *, asof_utc, releases=None):
    """Validate compatible target vectors without producing a result."""
    cutoff = _time(asof_utc)
    if cutoff is None:
        raise ValueError("asof_utc must be an offset-aware ISO timestamp")
    allowed = set(_RELEASES if releases is None else releases)
    if not allowed:
        raise ValueError("releases must be nonempty")
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError("input must be a JSON array of objects")

    required = (
        "observation_id", "game_id", "release_id", "target_vector_id",
        "target_schema_id", "target_id", "target_label",
        "forecast_source_sha256", "model_code_sha256",
        "forecast_time_utc", "feature_cutoff_utc", "outcome_observed_utc",
    )
    reasons = set()
    counts = Counter()
    seen_rows = set()
    seen_targets = set()
    valid_rows = 0
    vectors = defaultdict(list)
    schemas = set()
    audit = []

    ordered = sorted(rows, key=lambda row: (
        str(row.get("observation_id")), str(row.get("target_vector_id")),
        str(row.get("target_id"))
    ))
    for row in ordered:
        local = set()
        identity = row.get("observation_id")
        vector_id = row.get("target_vector_id")
        target_id = row.get("target_id")
        schema_id = row.get("target_schema_id")
        if not isinstance(identity, str) or not identity:
            local.add("INVALID_OBSERVATION_ID")
        elif identity in seen_rows:
            local.add("DUPLICATE_OBSERVATION_ID")
        else:
            seen_rows.add(identity)
        for key in required:
            if not isinstance(row.get(key), str) or not row[key]:
                local.add("INVALID_" + key.upper())
        if row.get("release_id") not in allowed:
            local.add("UNREGISTERED_RELEASE")
        if isinstance(schema_id, str) and schema_id:
            schemas.add(schema_id)
        if isinstance(vector_id, str) and vector_id and isinstance(target_id, str) and target_id:
            target_key = (vector_id, target_id)
            if target_key in seen_targets:
                local.add("DUPLICATE_TARGET_ID")
            else:
                seen_targets.add(target_key)
        probability = _number(row.get("target_probability"))
        if probability is None or probability < 0 or probability > 1:
            local.add("INVALID_TARGET_PROBABILITY")
        for key in ("forecast_source_sha256", "model_code_sha256"):
            if not _hash(row.get(key)):
                local.add("INVALID_" + key.upper())

        forecast = _time(row.get("forecast_time_utc"))
        feature = _time(row.get("feature_cutoff_utc"))
        outcome = _time(row.get("outcome_observed_utc"))
        if any(value is None for value in (forecast, feature, outcome)):
            local.add("INVALID_REQUIRED_TIME")
        else:
            if feature > forecast:
                local.add("FEATURE_AFTER_FORECAST")
            if forecast >= outcome:
                local.add("OUTCOME_NOT_AFTER_FORECAST")
            if forecast > cutoff or feature > cutoff:
                local.add("PREGAME_EVIDENCE_AFTER_AUDIT_CUTOFF")

        if isinstance(vector_id, str) and vector_id:
            vectors[vector_id].append(probability)
        counts.update(local)
        audit.append({
            "observation_id": identity if isinstance(identity, str) else None,
            "game_id": row.get("game_id") if isinstance(row.get("game_id"), str) else None,
            "target_vector_id": vector_id if isinstance(vector_id, str) else None,
            "target_schema_id": schema_id if isinstance(schema_id, str) else None,
            "reasons": sorted(local),
        })
        if not local:
            valid_rows += 1

    if len(schemas) > 1:
        reasons.add("MIXED_TARGET_SCHEMAS")
    if not ordered:
        reasons.add("NO_TARGET_VECTOR_ROWS")
    if not vectors:
        reasons.add("NO_TARGET_VECTORS")
    for vector_id, probabilities in vectors.items():
        if not probabilities or any(value is None for value in probabilities):
            reasons.add("INVALID_TARGET_VECTOR")
            continue
        if not math.isclose(sum(probabilities), 1, rel_tol=0, abs_tol=1e-8):
            reasons.add("TARGET_VECTOR_MASS_NOT_ONE")

    return {
        "schema_version": 1,
        "audit_cutoff_utc": cutoff.isoformat(),
        "row_count": len(rows),
        "valid_rows": valid_rows,
        "vector_count": len(vectors),
        "target_schemas": sorted(schemas),
        "vector_probability_sums": {
            key: round(sum(value for value in values if value is not None), 12)
            for key, values in sorted(vectors.items())
        },
        "reason_counts": dict(sorted(counts.items())),
        "audit": audit,
        "preflight_passed": not reasons and valid_rows == len(rows),
        "joint_distribution_computed": False,
        "probabilities_changed": False,
        "production_authority": False,
        "wagering_authorized": False,
        "reasons": sorted(reasons),
    }


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--asof", required=True)
    args = parser.parse_args()
    with open(args.input, encoding="utf-8") as source:
        rows = json.load(source)
    result = preflight_joint_target_vectors(rows, asof_utc=args.asof)
    with open(args.output, "x", encoding="utf-8") as target:
        json.dump(result, target, indent=2, sort_keys=True, allow_nan=False)
        target.write("\n")


if __name__ == "__main__":
    main()
