"""Fail-closed boundary for NFL nfelo benchmark inputs.

This validates a candidate external benchmark export. It does not fetch nfelo,
calculate accuracy, compare models, alter probabilities, or authorize scoring.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import json
import re

_SHA = re.compile(r"^[0-9a-fA-F]{64}$")
_REQUIRED = (
    "benchmark_row_id", "game_id", "quote_id", "market", "side",
    "source_row_id", "source",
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


def preflight_nfelo(rows, *, asof_utc, source="nfelo"):
    """Validate benchmark evidence without producing a performance result."""
    cutoff = _time(asof_utc)
    if cutoff is None:
        raise ValueError("asof_utc must be an offset-aware ISO timestamp")
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError("input must be a JSON array of objects")

    reasons = set()
    row_reasons = Counter()
    pairing_reasons = Counter()
    seen = set()
    valid_rows = 0
    paired_rows = 0
    audit = []

    ordered = sorted(rows, key=lambda row: (
        str(row.get("benchmark_row_id")), str(row.get("source_row_id"))
    ))
    for row in ordered:
        local = set()
        identity = row.get("benchmark_row_id")
        if not isinstance(identity, str) or not identity:
            local.add("INVALID_BENCHMARK_ROW_ID")
        elif identity in seen:
            local.add("DUPLICATE_BENCHMARK_ROW_ID")
        else:
            seen.add(identity)

        for key in _REQUIRED:
            if not isinstance(row.get(key), str) or not row[key]:
                local.add("INVALID_" + key.upper())
        if row.get("source") != source:
            local.add("SOURCE_MISMATCH")
        if row.get("benchmark_status") != "PUBLISHED":
            local.add("BENCHMARK_NOT_PUBLISHED")
        if not _hash(row.get("source_sha256")):
            local.add("INVALID_SOURCE_HASH")

        kickoff = _time(row.get("kickoff_utc"))
        published = _time(row.get("forecast_published_utc"))
        available = _time(row.get("source_available_utc"))
        if kickoff is None or published is None or available is None:
            local.add("INVALID_REQUIRED_TIME")
        else:
            if published >= kickoff:
                local.add("FORECAST_NOT_PREGAME")
            if available > published:
                local.add("SOURCE_AFTER_FORECAST")
            if available > cutoff or published > cutoff:
                local.add("EVIDENCE_AFTER_AUDIT_CUTOFF")

        if not isinstance(row.get("quoted_line"), (int, float)) or isinstance(row.get("quoted_line"), bool):
            local.add("INVALID_QUOTED_LINE")
        if not isinstance(row.get("quoted_odds"), (int, float)) or isinstance(row.get("quoted_odds"), bool):
            local.add("INVALID_QUOTED_ODDS")

        internal = (
            row.get("internal_forecast_id"),
            row.get("internal_release_id"),
            row.get("internal_quote_id"),
        )
        if all(isinstance(value, str) and value for value in internal):
            paired_rows += 1
        else:
            pairing_reasons.update(["MISSING_PAIRED_INTERNAL_FORECAST"])

        row_reasons.update(local)
        audit.append({
            "benchmark_row_id": identity if isinstance(identity, str) else None,
            "game_id": row.get("game_id") if isinstance(row.get("game_id"), str) else None,
            "reasons": sorted(local),
            "pairing_reasons": (
                [] if all(isinstance(value, str) and value for value in internal)
                else ["MISSING_PAIRED_INTERNAL_FORECAST"]
            ),
        })
        if not local:
            valid_rows += 1

    if not ordered:
        reasons.add("NO_BENCHMARK_ROWS")
    if not valid_rows:
        reasons.add("NO_VALID_BENCHMARK_ROWS")

    return {
        "schema_version": 1,
        "source": source,
        "audit_cutoff_utc": cutoff.isoformat(),
        "row_count": len(rows),
        "valid_rows": valid_rows,
        "paired_internal_rows": paired_rows,
        "reason_counts": dict(sorted(row_reasons.items())),
        "pairing_reason_counts": dict(sorted(pairing_reasons.items())),
        "audit": audit,
        "preflight_passed": not reasons and valid_rows == len(rows),
        "paired_comparison_ready": (
            not reasons and valid_rows == len(rows) and paired_rows == len(rows)
        ),
        "performance_computed": False,
        "modeldata_export_admitted": False,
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
    result = preflight_nfelo(rows, asof_utc=args.asof)
    with open(args.output, "x", encoding="utf-8") as target:
        json.dump(result, target, indent=2, sort_keys=True, allow_nan=False)
        target.write("\n")


if __name__ == "__main__":
    main()
