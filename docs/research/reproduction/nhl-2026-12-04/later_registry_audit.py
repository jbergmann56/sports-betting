"""Audit later NHL registry exports without treating them as frozen v0.1 authority."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read(path: Path, required: set[str]) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        missing = sorted(required - set(reader.fieldnames or ()))
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
        return list(reader)


def audit_ml(path: Path) -> dict[str, object]:
    rows = _read(path, {"model", "role", "production_probability_authority", "betting_status"})
    invalid_authority = [
        row["model"] for row in rows
        if row["production_probability_authority"] not in {"0", "1"}
    ]
    production_models = [
        row["model"] for row in rows
        if row["production_probability_authority"] == "1"
    ]
    return {
        "artifact": "LATER_ML_V3_REGISTRY",
        "path": str(path),
        "sha256": sha256(path),
        "rows": len(rows),
        "models": [row["model"] for row in rows],
        "roles": dict(sorted(Counter(row["role"] for row in rows).items())),
        "betting_statuses": dict(sorted(Counter(row["betting_status"] for row in rows).items())),
        "production_probability_models": production_models,
        "invalid_authority_flags": invalid_authority,
        "production_promotion": False,
    }


def audit_ou(path: Path) -> dict[str, object]:
    rows = _read(path, {
        "value_model", "governance_status", "research_tier", "production_promotion",
        "price_validation_2024", "evidence_conclusion",
    })
    promoted = [
        row["value_model"] for row in rows
        if row["production_promotion"].strip().lower() not in {"false", "0", "no"}
    ]
    return {
        "artifact": "LATER_OU_V2_REGISTRY",
        "path": str(path),
        "sha256": sha256(path),
        "rows": len(rows),
        "models": dict(sorted(Counter(row["value_model"] for row in rows).items())),
        "research_tiers": dict(sorted(Counter(row["research_tier"] for row in rows).items())),
        "price_validation_2024": dict(sorted(Counter(row["price_validation_2024"] for row in rows).items())),
        "production_promotion_rows": promoted,
        "production_promotion": bool(promoted),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ml-registry", type=Path)
    parser.add_argument("--ou-registry", type=Path)
    args = parser.parse_args()
    if args.ml_registry is None and args.ou_registry is None:
        parser.error("provide --ml-registry and/or --ou-registry")
    results = []
    if args.ml_registry is not None:
        results.append(audit_ml(args.ml_registry))
    if args.ou_registry is not None:
        results.append(audit_ou(args.ou_registry))
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
