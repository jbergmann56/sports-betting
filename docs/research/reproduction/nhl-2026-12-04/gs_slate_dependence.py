#!/usr/bin/env python3
"""Hash-pinned, outcome-only estimate of NHL Grand Salami slate dependence.

The command reads the V13 authority CSV from its frozen ZIP and uses official
game totals plus the saved structural total forecast. It does not load models,
read price fields, or create a betting recommendation.
"""

import argparse
import csv
import hashlib
import io
import json
import math
import random
import statistics
import zipfile
from collections import Counter, defaultdict
from pathlib import Path


EXPECTED_ARCHIVE_SHA256 = (
    "956ba6277040d78b9b88247c41db17dc80fed8cd80ce852efb7698c90d521f91"
)
EXPECTED_MEMBER_SHA256 = (
    "ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12"
)
MEMBER_NAME = "NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv"
V13_AUTHORITY_ID = "NHL-MODEL-AUTHORITY-V13-2026-10-08"
V13_TOTALS_AUTHORITY_ID = "NHL-OU-DAY0-AUTH-V5-2026-10-08"


def _quantile(values, probability):
    ordered = sorted(values)
    if not ordered:
        return None
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def _pair_parts(groups, center):
    """Return cross-products, pair count and residual sum of squares."""
    cross_sum = 0.0
    pair_count = 0
    square_sum = 0.0
    game_count = 0
    multi_date_count = 0
    multi_game_count = 0
    for group in groups:
        if len(group) < 2:
            continue
        centered = [value - center for value in group]
        total = sum(centered)
        squares = sum(value * value for value in centered)
        cross_sum += (total * total - squares) / 2.0
        pair_count += len(centered) * (len(centered) - 1) // 2
        square_sum += squares
        game_count += len(centered)
        multi_date_count += 1
        multi_game_count += len(centered)
    return cross_sum, pair_count, square_sum, game_count, multi_date_count


def _correlation(parts):
    cross_sum, pair_count, square_sum, game_count, _ = parts
    if not pair_count or not game_count or square_sum <= 0:
        return None
    return (cross_sum / pair_count) / (square_sum / game_count)


def _bootstrap(groups, replicates, seed):
    if replicates <= 0 or len(groups) < 2:
        return None
    rng = random.Random(seed)
    values = []
    count = len(groups)
    for _ in range(replicates):
        sample = [groups[rng.randrange(count)] for _ in range(count)]
        sample_values = [value for group in sample for value in group]
        if not sample_values:
            continue
        center = statistics.fmean(sample_values)
        estimate = _correlation(_pair_parts(sample, center))
        if estimate is not None and math.isfinite(estimate):
            values.append(estimate)
    if not values:
        return None
    return [_quantile(values, 0.025), _quantile(values, 0.975)]


def _season_summary(season, groups, replicates, seed):
    all_values = [value for group in groups for value in group]
    center = statistics.fmean(all_values)
    parts = _pair_parts(groups, center)
    cross_sum, pair_count, square_sum, multi_games, multi_dates = parts
    correlation = _correlation(parts)
    return {
        "season_end": int(season),
        "regular_season_games": len(all_values),
        "calendar_dates": len(groups),
        "multi_game_dates": multi_dates,
        "multi_game_rows": multi_games,
        "same_date_game_pairs": pair_count,
        "mean_actual_minus_structural_forecast": center,
        "multi_date_residual_sd": math.sqrt(square_sum / multi_games)
        if multi_games and square_sum >= 0
        else None,
        "same_slate_residual_correlation": correlation,
        "date_block_bootstrap_ci95": _bootstrap(groups, replicates, seed),
        "bootstrap_replicates": replicates,
        "bootstrap_seed": seed,
    }


def _pooled_summary(season_groups, replicates, seed):
    if not season_groups:
        return None
    cross_sum = pair_count = square_sum = game_count = 0
    calendar_dates = regular_games = 0
    for groups in season_groups.values():
        values = [value for group in groups for value in group]
        center = statistics.fmean(values)
        parts = _pair_parts(groups, center)
        cross_sum += parts[0]
        pair_count += parts[1]
        square_sum += parts[2]
        game_count += parts[3]
        calendar_dates += len(groups)
        regular_games += len(values)
    point_parts = (cross_sum, pair_count, square_sum, game_count, 0)
    point = _correlation(point_parts)

    if replicates <= 0:
        ci = None
    else:
        rng = random.Random(seed)
        estimates = []
        for _ in range(replicates):
            b_cross = b_pairs = b_squares = b_games = 0
            for groups in season_groups.values():
                sample = [groups[rng.randrange(len(groups))] for _ in groups]
                sample_values = [value for group in sample for value in group]
                if not sample_values:
                    continue
                center = statistics.fmean(sample_values)
                parts = _pair_parts(sample, center)
                b_cross += parts[0]
                b_pairs += parts[1]
                b_squares += parts[2]
                b_games += parts[3]
            estimate = _correlation((b_cross, b_pairs, b_squares, b_games, 0))
            if estimate is not None and math.isfinite(estimate):
                estimates.append(estimate)
        ci = [_quantile(estimates, 0.025), _quantile(estimates, 0.975)]
    return {
        "seasons": [int(season) for season in season_groups],
        "regular_season_games": regular_games,
        "calendar_dates": calendar_dates,
        "same_date_game_pairs": pair_count,
        "same_slate_residual_correlation": point,
        "date_block_bootstrap_ci95": ci,
        "bootstrap_replicates": replicates,
        "bootstrap_seed": seed,
    }


def analyze_rows(rows, bootstrap_replicates=4000, seed=20261207):
    """Analyze already-parsed rows; this function is also used by unit tests."""
    required = {
        "game_id",
        "date",
        "season_end",
        "game_type",
        "total_goals",
        "day0_structural_total_forecast",
        "result_source",
        "validation_role",
    }
    if not rows:
        raise ValueError("The frozen evidence contains no rows")
    if not required.issubset(rows[0]):
        raise ValueError("The evidence is missing required outcome/model columns")

    ids = [row["game_id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate game IDs in frozen evidence")
    result_sources = sorted({row["result_source"] for row in rows})
    if result_sources != ["NHL API via SportsDataverse"]:
        raise ValueError("Outcome source does not match the frozen source assertion")

    regular = [row for row in rows if row["game_type"] == "R"]
    playoff_rows_excluded = sum(row["game_type"] == "P" for row in rows)
    other_game_types = sorted(
        {row["game_type"] for row in rows} - {"R", "P"}
    )
    by_season_date = defaultdict(lambda: defaultdict(list))
    by_season_roles = defaultdict(Counter)
    missing_forecasts = 0
    for row in regular:
        try:
            actual = float(row["total_goals"])
            forecast = float(row["day0_structural_total_forecast"])
        except (TypeError, ValueError):
            missing_forecasts += 1
            continue
        if not math.isfinite(actual) or not math.isfinite(forecast):
            missing_forecasts += 1
            continue
        season = row["season_end"]
        by_season_date[season][row["date"]].append(actual - forecast)
        by_season_roles[season][row["validation_role"]] += 1
    if missing_forecasts:
        raise ValueError("A regular-season outcome or structural forecast is missing")

    grouped = {
        season: [by_season_date[season][date] for date in sorted(by_season_date[season])]
        for season in sorted(by_season_date, key=int)
    }
    if not grouped:
        raise ValueError("No regular-season groups remain")

    by_season = []
    for index, (season, groups) in enumerate(grouped.items()):
        by_season.append(
            _season_summary(
                season,
                groups,
                bootstrap_replicates,
                seed + int(season) + index,
            )
        )
    development = {
        season: groups for season, groups in grouped.items() if 2021 <= int(season) <= 2024
    }
    holdout = {season: groups for season, groups in grouped.items() if int(season) == 2025}
    holdout_roles = by_season_roles.get("2025", Counter())
    holdout_role_match = bool(holdout_roles) and set(holdout_roles) == {"holdout_2025"}

    return {
        "experiment_id": "NHL-GS-SLATE-DEPENDENCE-20261207-V1",
        "release_ids": {
            "unified_authority": V13_AUTHORITY_ID,
            "totals_authority": V13_TOTALS_AUTHORITY_ID,
        },
        "fields": {
            "observed_game_total": "total_goals",
            "saved_expected_game_total": "day0_structural_total_forecast",
            "residual": "observed minus saved structural forecast",
            "pair_statistic": "season-centered mean same-date residual cross-product divided by multi-date game residual variance",
        },
        "scope": {
            "source_rows": len(rows),
            "regular_season_rows": sum(
                sum(len(group) for group in groups) for groups in grouped.values()
            ),
            "playoff_rows_excluded": playoff_rows_excluded,
            "other_game_types": other_game_types,
            "unique_game_ids": len(ids),
            "unique_result_sources": result_sources,
            "date_start": min(row["date"] for row in rows),
            "date_end": max(row["date"] for row in rows),
            "regular_season_rows_missing_forecast": missing_forecasts,
            "quote_or_price_fields_used": False,
            "forecast_capture_time_verified": False,
            "forecast_validation_role_2025_matches_holdout_label": holdout_role_match,
            "validation_roles_by_season": {
                season: dict(counter) for season, counter in sorted(by_season_roles.items(), key=lambda item: int(item[0]))
            },
            "exclusions": [
                "435 playoff rows excluded; only regular-season rows are grouped",
                "all price and quote fields ignored",
                "single-game dates do not contribute same-date pairs but remain in the seasonal centering step",
            ],
        },
        "bootstrap": {
            "unit": "whole calendar-date slate, stratified within season",
            "replicates": bootstrap_replicates,
            "base_seed": seed,
            "confidence_interval": "percentile 95%; descriptive, no multiplicity adjustment",
        },
        "by_season": by_season,
        "development_2021_2024": _pooled_summary(
            development, bootstrap_replicates, seed + 12024
        ),
        "package_labeled_holdout_2025": _pooled_summary(
            holdout, bootstrap_replicates, seed + 12025
        ),
        "disposition": (
            "DESCRIPTIVE_ONLY: correlation estimates are small and intervals cross zero; "
            "this does not establish independence or validate any aggregate pricing method. "
            "Forecast capture time is unverified, 2025 is not a newly untouched holdout, "
            "and no historical quotes or cash P&L were used."
        ),
    }


def load_verified_rows(archive_path):
    path = Path(archive_path)
    archive_hash = hashlib.sha256(path.read_bytes()).hexdigest()
    if archive_hash != EXPECTED_ARCHIVE_SHA256:
        raise ValueError("Frozen authority ZIP SHA-256 mismatch")
    with zipfile.ZipFile(path) as archive:
        raw = archive.read(MEMBER_NAME)
    if hashlib.sha256(raw).hexdigest() != EXPECTED_MEMBER_SHA256:
        raise ValueError("Frozen authority CSV member SHA-256 mismatch")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    if len(rows) != 6551:
        raise ValueError("Frozen authority CSV row count mismatch")
    return raw, rows


def run(archive_path, bootstrap_replicates=4000, seed=20261207):
    raw, rows = load_verified_rows(archive_path)
    result = analyze_rows(rows, bootstrap_replicates, seed)
    result["source_hashes"] = {
        "archive_sha256": hashlib.sha256(Path(archive_path).read_bytes()).hexdigest(),
        "member_name": MEMBER_NAME,
        "member_sha256": hashlib.sha256(raw).hexdigest(),
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("authority_zip", help="path to the exact frozen V13 authority ZIP")
    parser.add_argument("--bootstrap-replicates", type=int, default=4000)
    parser.add_argument("--seed", type=int, default=20261207)
    args = parser.parse_args()
    run(args.authority_zip, args.bootstrap_replicates, args.seed)


if __name__ == "__main__":
    main()
