"""Market-specific PL/OU calibration audit for the later 2025 exports.

The exports are outcome/model ledgers, not a provenance-complete historical
quote cohort.  This audit therefore reports model calibration and paired
week-block uncertainty only; it never creates EV, Kelly, P&L, or production
tiers from the rows.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
from collections import defaultdict
from pathlib import Path
from typing import Mapping, Sequence


CONFIG = {
    "PL": {
        "target": "target_home_minus_1_5_cover",
        "benchmark": "anchor_probability_home_minus_1_5",
        "candidates": {
            "LegacySegment": "legacy_segment_probability_home_minus_1_5",
            "Offset": "offset_probability_home_minus_1_5",
            "Gradient": "gradient_probability_home_minus_1_5",
            "RateBenchmark": "rate_benchmark_probability_home_minus_1_5",
        },
    },
    "OU": {
        "target": "over_6_5_result",
        "benchmark": "champion_p_over_6_5",
        "candidates": {
            "AdaptiveShadow": "adaptive_shadow_p_over_6_5",
            "PoissonShadow": "poisson_shadow_p_over_6_5",
        },
    },
}
BOOTSTRAP_REPLICATES = 500


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def _float(record: Mapping[str, str], field: str) -> float | None:
    value = record.get(field, "").strip()
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def _brier(probability: float, target: float) -> float:
    return (probability - target) ** 2


def _logloss(probability: float, target: float) -> float:
    probability = min(max(probability, 1e-12), 1.0 - 1e-12)
    return -(target * math.log(probability) + (1.0 - target) * math.log1p(-probability))


def _percentile(values: Sequence[float], probability: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def _usable(record: Mapping[str, str], probability_field: str, target_field: str) -> bool:
    probability = _float(record, probability_field)
    target = _float(record, target_field)
    return (
        probability is not None
        and target in (0.0, 1.0)
        and 0.0 <= probability <= 1.0
    )


def _block_key(record: Mapping[str, str]) -> str:
    phase = record.get("phase", "")
    week = record.get("analysis_week", "") or record.get("source_week", "")
    return f"{phase}:{week or record.get('date', '')[:7]}"


def _metric(records: Sequence[Mapping[str, str]], probability_field: str, target_field: str) -> dict[str, object] | None:
    usable = [row for row in records if _usable(row, probability_field, target_field)]
    if not usable:
        return None
    values = [(float(_float(row, probability_field)), float(_float(row, target_field))) for row in usable]
    bins: dict[int, list[tuple[float, float]]] = defaultdict(list)
    for probability, target in values:
        bins[min(9, int(probability * 10))].append((probability, target))
    reliability = []
    for index in sorted(bins):
        bucket = bins[index]
        mean_probability = sum(probability for probability, _ in bucket) / len(bucket)
        observed_rate = sum(target for _, target in bucket) / len(bucket)
        reliability.append({
            "bin": index,
            "games": len(bucket),
            "mean_probability": mean_probability,
            "observed_rate": observed_rate,
            "calibration_gap": mean_probability - observed_rate,
        })
    observed_rate = sum(target for _, target in values) / len(values)
    mean_probability = sum(probability for probability, _ in values) / len(values)
    return {
        "games": len(values),
        "blocks": len({_block_key(row) for row in usable}),
        "observed_rate": observed_rate,
        "mean_probability": mean_probability,
        "calibration_gap": mean_probability - observed_rate,
        "brier": sum(_brier(probability, target) for probability, target in values) / len(values),
        "log_loss": sum(_logloss(probability, target) for probability, target in values) / len(values),
        "ece_10": sum(
            len(bucket) / len(values)
            * abs(sum(probability for probability, _ in bucket) / len(bucket)
                  - sum(target for _, target in bucket) / len(bucket))
            for bucket in bins.values()
        ),
        "reliability": reliability,
    }


def _bootstrap_difference(
    records: Sequence[Mapping[str, str]], benchmark: str, candidate: str, target_field: str
) -> dict[str, object] | None:
    usable = [
        row for row in records
        if _usable(row, benchmark, target_field) and _usable(row, candidate, target_field)
    ]
    if not usable:
        return None
    blocks: dict[str, list[Mapping[str, str]]] = defaultdict(list)
    for row in usable:
        blocks[_block_key(row)].append(row)
    groups = list(blocks.values())

    def effect(sample: Sequence[Sequence[Mapping[str, str]]]) -> float:
        values = []
        for group in sample:
            for row in group:
                target = float(_float(row, target_field))
                candidate_probability = float(_float(row, candidate))
                benchmark_probability = float(_float(row, benchmark))
                values.append(_brier(candidate_probability, target) - _brier(benchmark_probability, target))
        return sum(values) / len(values)

    point = effect(groups)
    generator = random.Random(20261204 + sum(ord(char) for char in candidate))
    draws = [effect([groups[generator.randrange(len(groups))] for _ in groups]) for _ in range(BOOTSTRAP_REPLICATES)]
    return {
        "games": len(usable),
        "blocks": len(groups),
        "brier_difference_candidate_minus_benchmark": point,
        "bootstrap_ci_95": [_percentile(draws, 0.025), _percentile(draws, 0.975)],
    }


def _quote_coverage(rows: Sequence[Mapping[str, str]], market: str) -> dict[str, object]:
    if market == "PL":
        return {
            "rows": len(rows),
            "rows_with_price_fields": 0,
            "rows_with_recorded_source_week": sum(row.get("week_origin") == "recorded_source_week" for row in rows),
            "timing_unverified_rows": 0,
            "quote_eligible_rows": 0,
            "status": "OUTCOME_ONLY_NO_PRICE_FIELDS",
        }
    priced = [row for row in rows if row.get("price_available", "").lower() == "true"]
    timing_unverified = [row for row in priced if "timing unverified" in row.get("quote_provenance_health", "").lower()]
    return {
        "rows": len(rows),
        "rows_with_price_fields": len(priced),
        "rows_with_recorded_source_week": 0,
        "timing_unverified_rows": len(timing_unverified),
        "quote_eligible_rows": 0,
        "status": "PRICE_PRESENT_BUT_TIMING_UNVERIFIED" if timing_unverified else "PRICE_FIELDS_PRESENT",
    }


def audit_market(path: Path, market: str) -> dict[str, object]:
    rows = read(path)
    settings = CONFIG[market]
    target = settings["target"]
    benchmark = settings["benchmark"]
    return {
        "market": market,
        "input_sha256": sha256(path),
        "rows": len(rows),
        "quote_coverage": _quote_coverage(rows, market),
        "benchmark": {"name": benchmark, "metrics": _metric(rows, benchmark, target)},
        "candidates": {
            name: {
                "probability_field": field,
                "metrics": _metric(rows, field, target),
                "market_relative_brier_bootstrap": _bootstrap_difference(rows, benchmark, field, target),
                "research_tier": "Pass",
                "production_promotion": False,
            }
            for name, field in settings["candidates"].items()
        },
    }


def audit(pl: Path, ou: Path) -> dict[str, object]:
    return {
        "audit": "NHL-PL-OU-CALIBRATION-AUDIT-2026-12-04",
        "bootstrap_replicates": BOOTSTRAP_REPLICATES,
        "pl": audit_market(pl, "PL"),
        "ou": audit_market(ou, "OU"),
        "production_authority_changed": False,
        "missing_data_policy": "BLOCKED_OR_UNSCORED; no quote or probability synthesis",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pl", type=Path, required=True)
    parser.add_argument("--ou", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.pl, args.ou), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
