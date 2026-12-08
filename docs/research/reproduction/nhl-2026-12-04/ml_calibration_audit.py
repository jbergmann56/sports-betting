"""Chronological calibration and market-relative score audit for later NHL ML."""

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


MODELS = (
    "MarketAnchor",
    "BaseStructural",
    "SegmentChampion",
    "MarketPlatt",
    "MarketIsotonic",
    "OffsetLinear",
    "GradientResidual",
    "MarketStructuralGBM",
)
SEASONS = ("2022", "2023", "2024", "2025")
REGIMES = ("previous_season", "current_season_pregame")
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


def _probability_field(model: str) -> str:
    return f"{model}_probability"


def _usable(record: Mapping[str, str], model: str) -> bool:
    probability = _float(record, _probability_field(model))
    target = _float(record, "target")
    return (
        probability is not None
        and target in (0.0, 1.0)
        and 0.0 <= probability <= 1.0
    )


def _brier(probability: float, target: float) -> float:
    return (probability - target) ** 2


def _logloss(probability: float, target: float) -> float:
    probability = min(max(probability, 1e-12), 1.0 - 1e-12)
    return -(target * math.log(probability) + (1.0 - target) * math.log1p(-probability))


def _cluster_key(record: Mapping[str, str]) -> str:
    return f"{record.get('season_end', '')}:{record.get('season_week', '') or record.get('analysis_week', '')}"


def _percentile(values: Sequence[float], probability: float) -> float:
    ordered = sorted(values)
    if not ordered:
        return float("nan")
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def _metric(records: Sequence[Mapping[str, str]], model: str) -> dict[str, object] | None:
    usable = [record for record in records if _usable(record, model)]
    if not usable:
        return None
    probabilities = [float(_float(record, _probability_field(model))) for record in usable]
    targets = [float(_float(record, "target")) for record in usable]
    bins: dict[int, list[tuple[float, float]]] = defaultdict(list)
    for probability, target in zip(probabilities, targets):
        bins[min(9, int(probability * 10))].append((probability, target))
    reliability = []
    for index in sorted(bins):
        values = bins[index]
        mean_probability = sum(value[0] for value in values) / len(values)
        observed_rate = sum(value[1] for value in values) / len(values)
        reliability.append({
            "bin": index,
            "games": len(values),
            "mean_probability": mean_probability,
            "observed_rate": observed_rate,
            "calibration_gap": mean_probability - observed_rate,
        })
    return {
        "games": len(usable),
        "clusters": len({_cluster_key(record) for record in usable}),
        "observed_rate": sum(targets) / len(targets),
        "mean_probability": sum(probabilities) / len(probabilities),
        "calibration_gap": sum(probabilities) / len(probabilities) - sum(targets) / len(targets),
        "brier": sum(_brier(probability, target) for probability, target in zip(probabilities, targets)) / len(usable),
        "log_loss": sum(_logloss(probability, target) for probability, target in zip(probabilities, targets)) / len(usable),
        "ece_10": sum(
            len(values) / len(usable)
            * abs(sum(value[0] for value in values) / len(values) - sum(value[1] for value in values) / len(values))
            for values in bins.values()
        ),
        "reliability": reliability,
    }


def _bootstrap_difference(
    records: Sequence[Mapping[str, str]], model: str, anchor: str = "MarketAnchor"
) -> dict[str, object] | None:
    usable = [row for row in records if _usable(row, model) and _usable(row, anchor)]
    if not usable:
        return None
    clusters: dict[str, list[Mapping[str, str]]] = defaultdict(list)
    for row in usable:
        clusters[_cluster_key(row)].append(row)
    cluster_rows = list(clusters.values())

    def effect(sample: Sequence[Sequence[Mapping[str, str]]]) -> float:
        differences = []
        for group in sample:
            for row in group:
                candidate = float(_float(row, _probability_field(model)))
                market = float(_float(row, _probability_field(anchor)))
                target = float(_float(row, "target"))
                differences.append(_brier(candidate, target) - _brier(market, target))
        return sum(differences) / len(differences)

    point = effect(cluster_rows)
    generator = random.Random(20261204 + sum(ord(char) for char in model))
    draws = [effect([cluster_rows[generator.randrange(len(cluster_rows))] for _ in cluster_rows]) for _ in range(BOOTSTRAP_REPLICATES)]
    return {
        "games": len(usable),
        "clusters": len(cluster_rows),
        "brier_difference_candidate_minus_anchor": point,
        "bootstrap_ci_95": [_percentile(draws, 0.025), _percentile(draws, 0.975)],
    }


def run(records: Sequence[Mapping[str, str]]) -> dict[str, object]:
    by_season = {
        season: [row for row in records if row.get("season_end") == season]
        for season in SEASONS
    }
    by_regime = {
        regime: [row for row in records if row.get("srs_input_regime") == regime]
        for regime in REGIMES
    }
    season_results = {
        season: {model: _metric(by_season[season], model) for model in MODELS}
        for season in SEASONS
    }
    regime_results = {
        regime: {model: _metric(by_regime[regime], model) for model in MODELS}
        for regime in REGIMES
    }
    market_relative = {
        season: {
            model: _bootstrap_difference(by_season[season], model)
            for model in MODELS
            if model != "MarketAnchor"
        }
        for season in SEASONS
    }
    return {
        "audit": "NHL-ML-CHRONOLOGICAL-CALIBRATION-AUDIT-2026-12-04",
        "models": list(MODELS),
        "chronology": {
            "2022": "OOS discovery",
            "2023": "Schema selection",
            "2024": "Forward validation",
            "2025": "Frozen final test",
        },
        "row_counts": {season: len(by_season[season]) for season in SEASONS},
        "season_metrics": season_results,
        "srs_regime_metrics": regime_results,
        "market_relative_brier_bootstrap": market_relative,
        "bootstrap_replicates": BOOTSTRAP_REPLICATES,
        "production_promotion": False,
    }


def audit(path: Path) -> dict[str, object]:
    result = run(read(path))
    result["input_sha256"] = sha256(path)
    result["input_path_label"] = path.name
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--walk-forward", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.walk_forward), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
