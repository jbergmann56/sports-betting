"""Champion-independent, chronological ML segment discovery audit.

This module consumes the later package's row-level walk-forward ledger.  It
does not reconstruct the missing v0.1 registry, change a production model, or
turn a retrospective edge into a wager.  Candidate segment families are
declared here before reading holdout outcomes; discovery uses 2022--23 only,
and selected hypotheses are evaluated on 2024--25 with calendar-week blocks.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable, Mapping, Sequence


DISCOVERY_SEASONS = frozenset({"2022", "2023"})
HOLDOUT_SEASONS = frozenset({"2024", "2025"})
ANCHOR_MODEL = "MarketAnchor"
CANDIDATE_MODELS = (
    "BaseStructural",
    "SegmentChampion",
    "MarketPlatt",
    "MarketIsotonic",
    "OffsetLinear",
    "GradientResidual",
    "MarketStructuralGBM",
)
SEGMENT_FIELDS = (
    "phase",
    "market_role",
    "odds_band",
    "disagreement_band",
    "srs_alignment",
    "rest_regime",
)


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


def _eligible(record: Mapping[str, str], model: str) -> bool:
    target = _float(record, "target")
    candidate = _float(record, _probability_field(model))
    anchor = _float(record, _probability_field(ANCHOR_MODEL))
    return (
        target in (0.0, 1.0)
        and candidate is not None
        and anchor is not None
        and 0.0 <= candidate <= 1.0
        and 0.0 <= anchor <= 1.0
    )


def _brier(probability: float, target: float) -> float:
    return (probability - target) ** 2


def _logloss(probability: float, target: float) -> float:
    clipped = min(max(probability, 1e-12), 1.0 - 1e-12)
    return -(target * math.log(clipped) + (1.0 - target) * math.log1p(-clipped))


def _normal_cdf(value: float) -> float:
    return 0.5 * (1.0 + math.erf(value / math.sqrt(2.0)))


def _cluster_key(record: Mapping[str, str]) -> str:
    season = record.get("season_end", "")
    week = record.get("season_week", "") or record.get("analysis_week", "")
    return f"{season}:{week or 'unknown'}"


def _clustered_one_sided_p(differences: Sequence[float], clusters: Sequence[str]) -> float:
    grouped: dict[str, list[float]] = defaultdict(list)
    for difference, cluster in zip(differences, clusters):
        grouped[cluster].append(difference)
    means = [sum(values) / len(values) for values in grouped.values() if values]
    if len(means) < 2:
        return 1.0
    mean = sum(means) / len(means)
    variance = sum((value - mean) ** 2 for value in means) / (len(means) - 1)
    standard_error = math.sqrt(variance / len(means))
    if standard_error == 0.0:
        return 0.0 if mean < 0.0 else 1.0
    # The alternative is candidate Brier < market-anchor Brier.
    return _normal_cdf(mean / standard_error)


def holm_adjust(p_values: Sequence[float]) -> list[float]:
    """Holm step-down adjusted p-values in original input order."""
    order = sorted(range(len(p_values)), key=lambda index: (p_values[index], index))
    adjusted = [1.0] * len(p_values)
    running = 0.0
    count = len(p_values)
    for rank, index in enumerate(order):
        running = max(running, min(1.0, (count - rank) * p_values[index]))
        adjusted[index] = running
    return adjusted


def benjamini_hochberg(p_values: Sequence[float]) -> list[float]:
    """Benjamini-Hochberg adjusted p-values in original input order."""
    order = sorted(range(len(p_values)), key=lambda index: (p_values[index], index))
    adjusted = [1.0] * len(p_values)
    running = 1.0
    count = len(p_values)
    for rank in range(count - 1, -1, -1):
        index = order[rank]
        running = min(running, p_values[index] * count / (rank + 1))
        adjusted[index] = min(1.0, running)
    return adjusted


def _metric(records: Sequence[Mapping[str, str]], model: str) -> dict[str, object] | None:
    usable = [record for record in records if _eligible(record, model)]
    if not usable:
        return None
    candidate_values = [_float(record, _probability_field(model)) for record in usable]
    anchor_values = [_float(record, _probability_field(ANCHOR_MODEL)) for record in usable]
    targets = [_float(record, "target") for record in usable]
    assert all(value is not None for value in candidate_values + anchor_values + targets)
    candidate = [float(value) for value in candidate_values]
    anchor = [float(value) for value in anchor_values]
    outcome = [float(value) for value in targets]
    differences = [
        _brier(candidate_value, target) - _brier(anchor_value, target)
        for candidate_value, anchor_value, target in zip(candidate, anchor, outcome)
    ]
    clusters = [_cluster_key(record) for record in usable]
    observed_rate = sum(outcome) / len(outcome)
    return {
        "games": len(usable),
        "clusters": len(set(clusters)),
        "candidate_brier": sum(_brier(value, target) for value, target in zip(candidate, outcome)) / len(usable),
        "anchor_brier": sum(_brier(value, target) for value, target in zip(anchor, outcome)) / len(usable),
        "brier_difference_candidate_minus_anchor": sum(differences) / len(usable),
        "clustered_one_sided_p": _clustered_one_sided_p(differences, clusters),
        "candidate_log_loss": sum(_logloss(value, target) for value, target in zip(candidate, outcome)) / len(usable),
        "anchor_log_loss": sum(_logloss(value, target) for value, target in zip(anchor, outcome)) / len(usable),
        "observed_rate": observed_rate,
        "candidate_mean_probability": sum(candidate) / len(usable),
        "anchor_mean_probability": sum(anchor) / len(usable),
        "candidate_calibration_gap": sum(candidate) / len(usable) - observed_rate,
        "anchor_calibration_gap": sum(anchor) / len(usable) - observed_rate,
    }


def _tier(row: Mapping[str, object]) -> str:
    discovery = row["discovery"]
    holdout = row.get("holdout")
    years = row.get("holdout_by_year", {})
    if not isinstance(discovery, Mapping) or not isinstance(holdout, Mapping):
        return "Pass"
    if not holdout or int(holdout.get("games", 0)) < 75:
        return "Pass"
    effect = float(holdout["brier_difference_candidate_minus_anchor"])
    p_value = float(holdout["clustered_one_sided_p"])
    both_years_improve = all(
        isinstance(value, Mapping)
        and int(value.get("games", 0)) >= 30
        and float(value["brier_difference_candidate_minus_anchor"]) < 0.0
        for value in years.values()
    ) and len(years) == 2
    if (
        int(holdout["games"]) >= 100
        and float(row["holm_p"]) <= 0.05
        and p_value <= 0.05
        and effect < 0.0
        and both_years_improve
    ):
        return "A"
    if (
        int(holdout["games"]) >= 100
        and float(row["bh_q"]) <= 0.10
        and effect < 0.0
        and both_years_improve
    ):
        return "B+"
    if int(holdout["games"]) >= 75 and effect < 0.0 and p_value <= 0.10:
        return "B"
    if effect < 0.0:
        return "Lean"
    return "Pass"


def run(
    records: Sequence[Mapping[str, str]],
    *,
    minimum_discovery_games: int = 30,
    minimum_holdout_games: int = 30,
) -> dict[str, object]:
    """Run the predeclared discovery and holdout pass on already-read rows."""
    discovery_rows = [row for row in records if row.get("season_end") in DISCOVERY_SEASONS]
    holdout_rows = [row for row in records if row.get("season_end") in HOLDOUT_SEASONS]
    hypotheses: list[dict[str, object]] = []
    for model in CANDIDATE_MODELS:
        for field in SEGMENT_FIELDS:
            values = sorted({row.get(field, "") for row in discovery_rows if row.get(field, "")})
            for value in values:
                subset = [row for row in discovery_rows if row.get(field, "") == value]
                metric = _metric(subset, model)
                if metric is None or int(metric["games"]) < minimum_discovery_games:
                    continue
                hypotheses.append({"model": model, "field": field, "value": value, "discovery": metric})

    p_values = [float(row["discovery"]["clustered_one_sided_p"]) for row in hypotheses]
    for row, holm, bh in zip(hypotheses, holm_adjust(p_values), benjamini_hochberg(p_values)):
        row["holm_p"] = holm
        row["bh_q"] = bh
        selected = holm <= 0.05
        row["discovery_selected"] = selected
        if not selected:
            row["holdout"] = None
            row["holdout_by_year"] = {}
            row["research_tier"] = "Pass"
            continue
        value_rows = [row_data for row_data in holdout_rows if row_data.get(row["field"]) == row["value"]]
        holdout_metric = _metric(value_rows, row["model"])
        row["holdout"] = holdout_metric if holdout_metric and int(holdout_metric["games"]) >= minimum_holdout_games else None
        row["holdout_by_year"] = {
            season: _metric(
                [row_data for row_data in value_rows if row_data.get("season_end") == season],
                row["model"],
            )
            for season in sorted(HOLDOUT_SEASONS)
        }
        row["research_tier"] = _tier(row)

    hypotheses.sort(key=lambda row: (float(row["holm_p"]), row["model"], row["field"], row["value"]))
    return {
        "audit": "NHL-ML-CHAMPION-INDEPENDENT-DISCOVERY-2026-12-04",
        "declared_discovery_seasons": sorted(DISCOVERY_SEASONS),
        "declared_holdout_seasons": sorted(HOLDOUT_SEASONS),
        "candidate_models": list(CANDIDATE_MODELS),
        "segment_fields": list(SEGMENT_FIELDS),
        "row_counts": dict(sorted(Counter(row.get("season_end", "") for row in records).items())),
        "direct_match_status_counts": dict(sorted(Counter(row.get("ml_direct_match_status", "") for row in records).items())),
        "hypothesis_count": len(hypotheses),
        "discovery_selected_count": sum(row["discovery_selected"] for row in hypotheses),
        "research_tier_counts": dict(sorted(Counter(row["research_tier"] for row in hypotheses).items())),
        "production_promotion": False,
        "hypotheses": hypotheses,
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
