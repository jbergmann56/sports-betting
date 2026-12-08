"""Fail-closed preflight for a candidate NFL modeldata export.

This validates the shape and chronology of a proposed immutable export. It
does not read a database, authenticate remote bytes, admit a cohort, score a
model, calculate performance, or grant operational authority.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import json
import math
import re

_SHA = re.compile(r"^[0-9a-fA-F]{64}$")
_ROLES = ("CHAMPION", "CHALLENGER")
_REQUIRED_ROW_IDS = ("forecast_id", "game_id", "quote_id", "release_id", "role")
_RELEASES = {
    "CHAMPION": "NFL_REV2_CAL_20261024",
    "CHALLENGER": "NFL_W8_FULL_SLOPE_20261026",
}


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


def _index(entries, key, label, reasons):
    if not isinstance(entries, list):
        reasons.add("INVALID_" + label.upper() + "_MANIFEST")
        return {}
    result = {}
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get(key), str) or not entry[key]:
            reasons.add("INVALID_" + label.upper() + "_IDENTITY")
            continue
        identity = entry[key]
        if identity in result:
            reasons.add("DUPLICATE_" + label.upper() + "_IDENTITY")
        else:
            result[identity] = entry
    return result


def _check_time_order(row, feature, quote, reasons):
    times = {
        "kickoff": _time(row.get("kickoff_utc")),
        "scored": _time(row.get("scored_at_utc")),
        "feature_cutoff": _time(feature.get("feature_cutoff_utc")),
        "feature_available": _time(feature.get("source_available_utc")),
        "quote_captured": _time(quote.get("quote_captured_utc")),
        "quote_received": _time(quote.get("received_utc")),
    }
    if any(value is None for value in times.values()):
        reasons.add("INVALID_REQUIRED_CHRONOLOGY")
        return
    if times["scored"] >= times["kickoff"]:
        reasons.add("SCORE_NOT_PREGAME")
    if times["quote_received"] >= times["kickoff"]:
        reasons.add("QUOTE_NOT_PREGAME")
    if times["quote_captured"] > times["quote_received"]:
        reasons.add("QUOTE_CAPTURE_AFTER_RECEIPT")
    if times["feature_cutoff"] > times["scored"]:
        reasons.add("FEATURE_AFTER_SCORE")
    if times["feature_available"] > times["scored"]:
        reasons.add("FEATURE_SOURCE_AFTER_SCORE")


def _check_link_consistency(row, feature, quote, outcome, reasons):
    if feature.get("game_id") != row.get("game_id"):
        reasons.add("FEATURE_GAME_MISMATCH")
    if quote.get("game_id") != row.get("game_id"):
        reasons.add("QUOTE_GAME_MISMATCH")
    if quote.get("quote_id") != row.get("quote_id"):
        reasons.add("QUOTE_ID_MISMATCH")
    if outcome.get("game_id") != row.get("game_id"):
        reasons.add("OUTCOME_GAME_MISMATCH")
    for key in ("market", "side", "line", "odds"):
        if key in feature and feature.get(key) != row.get(key):
            reasons.add("FEATURE_" + key.upper() + "_MISMATCH")
        if key in quote and quote.get(key) != row.get(key):
            reasons.add("QUOTE_" + key.upper() + "_MISMATCH")
    kickoff = _time(row.get("kickoff_utc"))
    observed = _time(outcome.get("observed_utc"))
    if kickoff is not None and observed is not None and observed < kickoff:
        reasons.add("OUTCOME_BEFORE_KICKOFF")


def preflight_export(document, *, asof_utc=None):
    """Return a deterministic report for a candidate export.

    A passing preflight means only that the candidate has the required
    machine-checkable fields. The returned report is never a cohort result.
    """
    reasons = set()
    if not isinstance(document, dict):
        raise ValueError("export must be a JSON object")
    if document.get("schema_version") != 1:
        reasons.add("UNSUPPORTED_SCHEMA_VERSION")
    export_id = document.get("export_id")
    if not isinstance(export_id, str) or not export_id:
        reasons.add("INVALID_EXPORT_ID")
    if not _hash(document.get("export_sha256")):
        reasons.add("INVALID_EXPORT_SHA256")
    cutoff = _time(asof_utc or document.get("audit_cutoff_utc"))
    if cutoff is None:
        reasons.add("INVALID_AUDIT_CUTOFF")
    releases = document.get("releases")
    if releases != _RELEASES:
        reasons.add("RELEASE_REGISTRY_MISMATCH")

    rows = document.get("model_scores")
    row_index = _index(rows, "forecast_id", "forecast", reasons)
    feature_index = _index(document.get("feature_manifest"), "forecast_id", "feature", reasons)
    quote_index = _index(document.get("quote_manifest"), "quote_id", "quote", reasons)
    outcome_index = _index(document.get("outcome_manifest"), "game_id", "outcome", reasons)

    if not row_index:
        reasons.add("NO_MODEL_SCORE_ROWS")
    if not feature_index:
        reasons.add("NO_FEATURE_MANIFEST_ROWS")
    if not quote_index:
        reasons.add("NO_QUOTE_MANIFEST_ROWS")
    if not outcome_index:
        reasons.add("NO_OUTCOME_MANIFEST_ROWS")

    counts = Counter()
    complete_rows = 0
    for row in row_index.values():
        row_reasons = set()
        for key in _REQUIRED_ROW_IDS:
            if not isinstance(row.get(key), str) or not row[key]:
                row_reasons.add("INVALID_" + key.upper())
        role = row.get("role")
        if role not in _ROLES:
            row_reasons.add("INVALID_ROLE")
        elif row.get("release_id") != _RELEASES[role]:
            row_reasons.add("RELEASE_MISMATCH")
        if row.get("probability_basis") != "UNCONDITIONAL_WIN_PUSH_LOSS":
            row_reasons.add("PROBABILITY_BASIS_UNVERIFIED")
        if row.get("source_metadata_verified") is not True:
            row_reasons.add("SOURCE_METADATA_UNVERIFIED")
        if row.get("features_pregame_verified") is not True:
            row_reasons.add("FEATURES_PREGAME_UNVERIFIED")
        probabilities = [_number(row.get(key)) for key in ("p_win", "p_push", "p_loss")]
        if (any(value is None or value < 0 or value > 1 for value in probabilities)
                or not math.isclose(sum(probabilities), 1, rel_tol=0, abs_tol=1e-8)):
            row_reasons.add("INVALID_UNCONDITIONAL_PROBABILITIES")

        feature = feature_index.get(row.get("forecast_id"))
        quote = quote_index.get(row.get("quote_id"))
        outcome = outcome_index.get(row.get("game_id"))
        if feature is None:
            row_reasons.add("MISSING_FEATURE_MANIFEST")
        if quote is None:
            row_reasons.add("MISSING_QUOTE_MANIFEST")
        if outcome is None:
            row_reasons.add("MISSING_OUTCOME_MANIFEST")
        if feature is not None:
            for key in ("feature_cutoff_utc", "source_available_utc", "run_input_sha256"):
                if key.endswith("sha256"):
                    if not _hash(feature.get(key)):
                        row_reasons.add("INVALID_FEATURE_HASH")
                elif _time(feature.get(key)) is None:
                    row_reasons.add("INVALID_FEATURE_TIME")
        if quote is not None:
            for key in ("quote_captured_utc", "received_utc"):
                if _time(quote.get(key)) is None:
                    row_reasons.add("INVALID_QUOTE_TIME")
            for key in ("quote_payload_sha256", "source_sha256"):
                if not _hash(quote.get(key)):
                    row_reasons.add("INVALID_QUOTE_HASH")
        if outcome is not None:
            if _time(outcome.get("observed_utc")) is None:
                row_reasons.add("INVALID_OUTCOME_TIME")
            if not _hash(outcome.get("source_sha256")):
                row_reasons.add("INVALID_OUTCOME_HASH")
        if feature is not None and quote is not None and outcome is not None:
            _check_link_consistency(row, feature, quote, outcome, row_reasons)
        if feature is not None and quote is not None:
            _check_time_order(row, feature, quote, row_reasons)
        if cutoff is not None:
            value = _time(row.get("scored_at_utc"))
            if value is None:
                row_reasons.add("INVALID_SCORED_AT_UTC")
            elif value > cutoff:
                row_reasons.add("SCORE_AFTER_AUDIT_CUTOFF")
        counts.update(row_reasons)
        if not row_reasons:
            complete_rows += 1

    return {
        "schema_version": 1,
        "export_id": export_id if isinstance(export_id, str) else None,
        "audit_cutoff_utc": cutoff.isoformat() if cutoff else None,
        "row_count": len(rows) if isinstance(rows, list) else 0,
        "complete_rows": complete_rows,
        "reason_counts": dict(sorted(counts.items())),
        "preflight_passed": not reasons and complete_rows == len(row_index) and bool(row_index),
        "modeldata_export_admitted": False,
        "production_authority": False,
        "wagering_authorized": False,
        "performance_computed": False,
        "realized_cash_pnl_computed": False,
        "reasons": sorted(reasons),
    }


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--asof")
    args = parser.parse_args()
    with open(args.input, encoding="utf-8") as source:
        document = json.load(source)
    result = preflight_export(document, asof_utc=args.asof)
    with open(args.output, "x", encoding="utf-8") as target:
        json.dump(result, target, indent=2, sort_keys=True, allow_nan=False)
        target.write("\n")


if __name__ == "__main__":
    main()
