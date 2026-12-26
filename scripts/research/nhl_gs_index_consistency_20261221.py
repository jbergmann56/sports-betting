"""Cross-check the NHL Grand Salami source index against its research tree.

Research governance only.  The audit does not read private model, quote,
account, wager, or SQLite evidence and does not calculate model performance.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any


REQUIRED_SYNC = {
    "operational_shared_modeldata_import_readback_verified": False,
    "exact_frozen_historical_v15_forecast_ledger_available": False,
    "independent_original_gs_spread_checkpoint_available": True,
    "prospective_timestamped_paired_gs_quotes_collected": False,
    "historical_v15_artifact_search_completed": True,
    "prospective_paired_cohort_protocol_registered": True,
}
PLAN_ITEMS = ("P0", "P1", "P2", "P3", "P4", "P5")
ELIGIBILITY_FIELDS = {"eligible_dates_added", "prospective_added"}


def _eligibility_claims(value: Any, prefix: str = "") -> list[dict[str, Any]]:
    claims: list[dict[str, Any]] = []
    if isinstance(value, dict):
        for key, child in value.items():
            path = f"{prefix}.{key}" if prefix else key
            if key in ELIGIBILITY_FIELDS and isinstance(child, (int, float)):
                claims.append({"path": path, "value": child})
            claims.extend(_eligibility_claims(child, path))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            claims.extend(_eligibility_claims(child, f"{prefix}[{index}]"))
    return claims


def audit(index: dict[str, Any], tree_paths: set[str], night_plan: str) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    sync = index.get("sync_status", {})
    for field, expected in REQUIRED_SYNC.items():
        if sync.get(field) is not expected:
            errors.append(f"sync_status.{field} expected {expected!r}")

    protocol_paths = [
        sync.get("prospective_paired_cohort_protocol_path"),
        sync.get("recency_sensitivity_protocol_path"),
    ]
    missing_protocols = [path for path in protocol_paths if path and path not in tree_paths]
    if missing_protocols:
        errors.extend(f"missing protocol path: {path}" for path in missing_protocols)

    checkpoints = {
        key: value
        for key, value in index.items()
        if key.startswith("gs_") and isinstance(value, dict)
    }
    timestamped = [
        (value["checkpoint_ct"], key)
        for key, value in checkpoints.items()
        if isinstance(value.get("checkpoint_ct"), str)
    ]
    timestamped.sort()
    latest_time, latest_key = timestamped[-1] if timestamped else (None, None)
    reviewed_on = index.get("reviewed_on")
    if latest_time and reviewed_on:
        if datetime.fromisoformat(reviewed_on) < datetime.fromisoformat(latest_time):
            errors.append("reviewed_on precedes the latest timestamped checkpoint")

    references: list[dict[str, Any]] = []
    for checkpoint, value in checkpoints.items():
        for path, digest in value.get("sha256", {}).items():
            references.append(
                {
                    "checkpoint": checkpoint,
                    "path": path,
                    "exists": path in tree_paths,
                    "sha256_shape_valid": (
                        isinstance(digest, str)
                        and len(digest) == 64
                        and all(char in "0123456789abcdef" for char in digest)
                    ),
                }
            )
    for reference in references:
        if not reference["exists"]:
            errors.append(f"missing referenced path: {reference['path']}")
        if not reference["sha256_shape_valid"]:
            errors.append(f"malformed SHA-256: {reference['path']}")

    claims = _eligibility_claims(checkpoints)
    positive_claims = [claim for claim in claims if claim["value"] > 0]
    if positive_claims and sync.get("prospective_paired_cohort_qualifying_slates_at_registration") == 0:
        errors.append("positive prospective admission conflicts with registered zero-slate baseline")

    missing_plan_items = [item for item in PLAN_ITEMS if item not in night_plan]
    if missing_plan_items:
        errors.append("night plan missing items: " + ", ".join(missing_plan_items))
    for heading in ("22:00 opening", "23:00 CST checkpoint"):
        if heading not in night_plan:
            warnings.append(f"night plan missing checkpoint heading: {heading}")

    return {
        "errors": errors,
        "warnings": warnings,
        "metrics": {
            "checkpoint_objects": len(checkpoints),
            "timestamped_checkpoints": len(timestamped),
            "latest_checkpoint": latest_key,
            "latest_checkpoint_ct": latest_time,
            "reviewed_on": reviewed_on,
            "referenced_artifact_entries": len(references),
            "unique_referenced_paths": len({item["path"] for item in references}),
            "missing_referenced_paths": sum(not item["exists"] for item in references),
            "malformed_sha256_values": sum(
                not item["sha256_shape_valid"] for item in references
            ),
            "eligibility_claims": claims,
            "positive_eligibility_claims": positive_claims,
            "missing_plan_items": missing_plan_items,
        },
        "passed": not errors,
    }
