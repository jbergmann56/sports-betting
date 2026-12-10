"""Fail-closed boundary for NFL probability-uncertainty research.

This validates uncertainty metadata and probability intervals. It does not
calibrate uncertainty, adjust Kelly sizing, transform probabilities, or change
production scoring.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import json
import math
import re

_SHA = re.compile(r"^[0-9a-fA-F]{64}$")
_RELEASES = {"NFL_REV2_CAL_20261024", "NFL_W8_FULL_SLOPE_20261026"}
_PROBABILITY_KEYS = ("p_win", "p_push", "p_loss")
_INTERVAL_KEYS = (
    "p_win_lower", "p_win_upper",
    "p_push_lower", "p_push_upper",
    "p_loss_lower", "p_loss_upper",
)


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


def preflight_probability_uncertainty(rows, *, asof_utc, releases=None):
    """Validate uncertainty inputs without producing an adjustment."""
    cutoff = _time(asof_utc)
    if cutoff is None:
        raise ValueError("asof_utc must be an offset-aware ISO timestamp")
    allowed = set(_RELEASES if releases is None else releases)
    if not allowed:
        raise ValueError("releases must be nonempty")
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError("input must be a JSON array of objects")

    required = (
        "observation_id", "game_id", "release_id", "market", "segment",
        "uncertainty_method", "calibration_sample_size",
        "forecast_source_sha256", "model_code_sha256",
        "forecast_time_utc", "feature_cutoff_utc", "outcome_observed_utc",
    )
    reasons = set()
    counts = Counter()
    seen = set()
    valid_rows = 0
    audit = []

    ordered = sorted(rows, key=lambda row: (
        str(row.get("observation_id")), str(row.get("game_id"))
    ))
    for row in ordered:
        local = set()
        identity = row.get("observation_id")
        if not isinstance(identity, str) or not identity:
            local.add("INVALID_OBSERVATION_ID")
        elif identity in seen:
            local.add("DUPLICATE_OBSERVATION_ID")
        else:
            seen.add(identity)
        for key in required:
            if not isinstance(row.get(key), str) or not row[key]:
                if key == "calibration_sample_size":
                    continue
                local.add("INVALID_" + key.upper())
        if row.get("release_id") not in allowed:
            local.add("UNREGISTERED_RELEASE")
        if row.get("market") not in {"Spread", "Total", "Moneyline"}:
            local.add("INVALID_MARKET")

        probabilities = [_number(row.get(key)) for key in _PROBABILITY_KEYS]
        if (
            any(value is None or value < 0 or value > 1 for value in probabilities)
            or not math.isclose(sum(probabilities), 1, rel_tol=0, abs_tol=1e-8)
        ):
            local.add("INVALID_UNCONDITIONAL_PROBABILITIES")

        intervals = {key: _number(row.get(key)) for key in _INTERVAL_KEYS}
        if any(value is None or value < 0 or value > 1 for value in intervals.values()):
            local.add("INVALID_PROBABILITY_INTERVAL")
        else:
            for probability, lower_key, upper_key in (
                ("p_win", "p_win_lower", "p_win_upper"),
                ("p_push", "p_push_lower", "p_push_upper"),
                ("p_loss", "p_loss_lower", "p_loss_upper"),
            ):
                if not intervals[lower_key] <= row[probability] <= intervals[upper_key]:
                    local.add("POINT_OUTSIDE_INTERVAL")

        sample_size = row.get("calibration_sample_size")
        if (
            isinstance(sample_size, bool)
            or not isinstance(sample_size, int)
            or sample_size <= 0
        ):
            local.add("INVALID_CALIBRATION_SAMPLE_SIZE")
        if not isinstance(row.get("uncertainty_method"), str) or not row["uncertainty_method"]:
            local.add("INVALID_UNCERTAINTY_METHOD")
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

        counts.update(local)
        audit.append({
            "observation_id": identity if isinstance(identity, str) else None,
            "game_id": row.get("game_id") if isinstance(row.get("game_id"), str) else None,
            "market": row.get("market") if isinstance(row.get("market"), str) else None,
            "reasons": sorted(local),
        })
        if not local:
            valid_rows += 1

    if not ordered:
        reasons.add("NO_UNCERTAINTY_ROWS")
    if not valid_rows:
        reasons.add("NO_VALID_UNCERTAINTY_ROWS")

    return {
        "schema_version": 1,
        "audit_cutoff_utc": cutoff.isoformat(),
        "row_count": len(rows),
        "valid_rows": valid_rows,
        "reason_counts": dict(sorted(counts.items())),
        "audit": audit,
        "preflight_passed": not reasons and valid_rows == len(rows),
        "uncertainty_calibrated": False,
        "kelly_adjustment_computed": False,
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
    result = preflight_probability_uncertainty(rows, asof_utc=args.asof)
    with open(args.output, "x", encoding="utf-8") as target:
        json.dump(result, target, indent=2, sort_keys=True, allow_nan=False)
        target.write("\n")


if __name__ == "__main__":
    main()
