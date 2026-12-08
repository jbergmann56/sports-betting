"""Fail-closed boundary for NFL moneyline tie research.

This validates candidate tie-probability observations. It does not estimate tie
probability, fit a calibrator, rewrite outcomes, or change production scoring.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import json
import math
import re

_SHA = re.compile(r"^[0-9a-fA-F]{64}$")
_RELEASES = {"NFL_REV2_CAL_20261024", "NFL_W8_FULL_SLOPE_20261026"}
_OUTCOMES = {"WIN", "TIE", "LOSS"}
_SIDES = {"Home", "Away"}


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


def preflight_moneyline_tie(rows, *, asof_utc, releases=None):
    """Validate moneyline tie evidence without producing a result."""
    cutoff = _time(asof_utc)
    if cutoff is None:
        raise ValueError("asof_utc must be an offset-aware ISO timestamp")
    allowed = set(_RELEASES if releases is None else releases)
    if not allowed:
        raise ValueError("releases must be nonempty")
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError("input must be a JSON array of objects")

    reasons = set()
    counts = Counter()
    seen = set()
    valid_rows = 0
    tie_rows = 0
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

        for key in (
            "observation_id", "game_id", "quote_id", "release_id",
            "market", "side", "outcome",
        ):
            if not isinstance(row.get(key), str) or not row[key]:
                local.add("INVALID_" + key.upper())
        if row.get("release_id") not in allowed:
            local.add("UNREGISTERED_RELEASE")
        if row.get("market") != "Moneyline":
            local.add("NOT_MONEYLINE_MARKET")
        if row.get("side") not in _SIDES:
            local.add("INVALID_SIDE")
        if row.get("outcome") not in _OUTCOMES:
            local.add("INVALID_OUTCOME")
        for key in (
            "quote_source_sha256", "outcome_source_sha256", "model_code_sha256"
        ):
            if not _hash(row.get(key)):
                local.add("INVALID_" + key.upper())
        if row.get("tie_evidence_verified") is not True:
            local.add("TIE_EVIDENCE_UNVERIFIED")

        forecast = _time(row.get("forecast_time_utc"))
        feature = _time(row.get("feature_cutoff_utc"))
        outcome_time = _time(row.get("outcome_observed_utc"))
        if any(value is None for value in (forecast, feature, outcome_time)):
            local.add("INVALID_REQUIRED_TIME")
        else:
            if feature > forecast:
                local.add("FEATURE_AFTER_FORECAST")
            if forecast >= outcome_time:
                local.add("OUTCOME_NOT_AFTER_FORECAST")
            if forecast > cutoff or feature > cutoff:
                local.add("PREGAME_EVIDENCE_AFTER_AUDIT_CUTOFF")

        if row.get("outcome") == "TIE":
            tie_rows += 1

        counts.update(local)
        audit.append({
            "observation_id": identity if isinstance(identity, str) else None,
            "game_id": row.get("game_id") if isinstance(row.get("game_id"), str) else None,
            "outcome": row.get("outcome") if isinstance(row.get("outcome"), str) else None,
            "reasons": sorted(local),
        })
        if not local:
            valid_rows += 1

    if not ordered:
        reasons.add("NO_MONEYLINE_TIE_ROWS")
    if not valid_rows:
        reasons.add("NO_VALID_MONEYLINE_TIE_ROWS")

    return {
        "schema_version": 1,
        "audit_cutoff_utc": cutoff.isoformat(),
        "row_count": len(rows),
        "valid_rows": valid_rows,
        "tie_rows": tie_rows,
        "reason_counts": dict(sorted(counts.items())),
        "audit": audit,
        "preflight_passed": not reasons and valid_rows == len(rows),
        "tie_calibration_computed": False,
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
    result = preflight_moneyline_tie(rows, asof_utc=args.asof)
    with open(args.output, "x", encoding="utf-8") as target:
        json.dump(result, target, indent=2, sort_keys=True, allow_nan=False)
        target.write("\n")


if __name__ == "__main__":
    main()
