#!/usr/bin/env python3
"""Score the pinned Dec. 11-13 NHL Plan A forecast cohort.

This research-only scorer reads only daily receipts, pregame features, and
scored forecast CSVs from the supplied evidence archives. It does not read
account ledgers or SQLite snapshots, and it does not alter model authority.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import random
import statistics
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any
from zipfile import ZipFile


ARCHIVES = {
    "2026-12-11": {
        "name": "NHL_RUN_EVIDENCE_2026-12-11_12.zip",
        "sha256": "edb3865a060a70d07014c72c202ee927b99c6367f91d133ff1b7104b71574de1",
        "members": {
            "daily_receipt.json": "200077babfc153699c511e70dedbcf181a2620e0e7df12ac78843fd9349774ff",
            "run/scored/all_scored.csv": "4b9cd6ad6f95cafe1f9a536bfefef539c2abae7d9884f5787ef7547057602764",
            "run/scored/pregame_features.csv": "cf2504f3ca9cb74da3feaee218c92a36ad5b5c6058120e94dddc314c288523dc",
        },
    },
    "2026-12-12": {
        "name": "NHL_RUN_EVIDENCE_2026-12-12_UPDATED.zip",
        "sha256": "0c453375630f7493179b942963522fc60e3ead68fe9b28a8c77dd635db23e5ba",
        "members": {
            "daily_receipt.json": "bd2e4adcad11ed2d5cfb5ca5d56d36a249b69257c55da6c5f3c7efde2367bfb5",
            "run/scored/all_scored.csv": "97356393a287d982e5c5b8bda543dbb7fbc06cf933b41cdc708fa340f55e3b06",
            "run/scored/pregame_features.csv": "4db559cecbaa07b612767ace3cd37fa1960ba14c7394dc57f69afb4df725ad45",
        },
    },
    "2026-12-13": {
        "name": "NHL_RUN_EVIDENCE_2026-12-13.zip",
        "sha256": "31a4465b7202cde28f5ebd38f8bc65f524bd675aef575f6a10d2af627d912be3",
        "members": {
            "daily_receipt.json": "0267772eca2786f59acaa83e9c45cfe63b51689c652b17e13db3b19a8cb121e6",
            "run/scored/all_scored.csv": "cd1d36304b32fc2004bc986ee914decd554b8f276dbdc50ace73fa4da282daa8",
            "run/scored/pregame_features.csv": "d74ccb27a5a707328153fead6c52b01eb5b2d9ea0feb3bceda491dd8373643cb",
        },
    },
}


OUTCOMES = [
    ("2026-12-11", "NYR @ DET", 5, 4, "0510"),
    ("2026-12-11", "CGY @ PHI", 0, 4, "0511"),
    ("2026-12-11", "NYI @ CAR", 2, 3, "0512"),
    ("2026-12-11", "LAK @ SJS", 2, 5, "0513"),
    ("2026-12-12", "NJD @ BOS", 5, 3, "0514"),
    ("2026-12-12", "MTL @ CBJ", 5, 2, "0515"),
    ("2026-12-12", "PIT @ TBL", 2, 1, "0516"),
    ("2026-12-12", "WPG @ MIN", 1, 3, "0517"),
    ("2026-12-12", "ANA @ BUF", 2, 3, "0518"),
    ("2026-12-12", "VGK @ TOR", 3, 4, "0519"),
    ("2026-12-12", "EDM @ OTT", 1, 0, "0520"),
    ("2026-12-12", "FLA @ DET", 5, 4, "0521"),
    ("2026-12-12", "UTA @ CHI", 7, 1, "0522"),
    ("2026-12-12", "STL @ DAL", 4, 8, "0523"),
    ("2026-12-12", "WSH @ COL", 2, 0, "0524"),
    ("2026-12-12", "VAN @ LAK", 3, 2, "0525"),
    ("2026-12-12", "NSH @ SEA", 3, 2, "0526"),
    ("2026-12-13", "BOS @ CAR", 1, 4, "0527"),
    ("2026-12-13", "CBJ @ NYR", 1, 2, "0528"),
    ("2026-12-13", "ANA @ TOR", 4, 3, "0529"),
    ("2026-12-13", "TBL @ STL", 7, 2, "0530"),
]


RELEASES = {
    ("ML", "Day-0 Champion"): "NHL-ML-DAY0-V1-2026-10-25",
    ("PL", "Day-0 Champion"): "NHL-PL-DAY0-V1-2026-10-25",
    ("OU", "Day-0 Champion"): "NHL-OU-DAY0-V1-2026-10-25",
    ("ML", "Week 8 Structural"): "Legacy SegmentChampion (research)",
    ("PL", "Week 8 Structural"): "Legacy SegmentChampion (research)",
    ("OU", "Week 8 Structural"): "Legacy SegmentChampion (research)",
    ("OU", "V15 Conditional Count"): "NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22",
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def iso(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def read_csv(data: bytes) -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def percentile(values: list[float], p: float) -> float:
    ordered = sorted(values)
    index = (len(ordered) - 1) * p
    lower = math.floor(index)
    upper = math.ceil(index)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (index - lower)


def outcome_for(market: str, away: int, home: int, line: float | None) -> str:
    if market == "ML":
        value = away - home
    elif market == "PL":
        assert line is not None
        value = away - home + line
    elif market == "OU":
        assert line is not None
        value = away + home - line
    else:
        raise AssertionError(market)
    if value > 0:
        return "win"
    if value < 0:
        return "loss"
    return "push"


def score(rows: list[dict[str, Any]]) -> dict[str, Any]:
    probabilities = ("p_win", "p_push", "p_loss")
    outcome_names = ("win", "push", "loss")
    briers: list[float] = []
    log_losses: list[float] = []
    for row in rows:
        observed = row["outcome"]
        brier = sum(
            (row[p] - float(observed == name)) ** 2
            for p, name in zip(probabilities, outcome_names)
        )
        log_loss = -math.log(max(row[f"p_{observed}"], 1e-15))
        row["brier_3way"] = brier
        row["log_loss_3way"] = log_loss
        briers.append(brier)
        log_losses.append(log_loss)
    means = {p: statistics.fmean(row[p] for row in rows) for p in probabilities}
    observed = {
        f"observed_{name}": statistics.fmean(row["outcome"] == name for row in rows)
        for name in outcome_names
    }
    marginal_l1 = sum(
        abs(means[p] - observed[f"observed_{name}"])
        for p, name in zip(probabilities, outcome_names)
    )
    return {
        "n": len(rows),
        "brier_3way": statistics.fmean(briers),
        "log_loss_3way": statistics.fmean(log_losses),
        **means,
        **observed,
        "class_marginal_calibration_l1": marginal_l1,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    official = {
        (date, game): {
            "away_goals": away,
            "home_goals": home,
            "game_number": game_no,
            "url": f"https://www.nhl.com/scores/htmlreports/20262027/GS02{game_no}.HTM",
        }
        for date, game, away, home, game_no in OUTCOMES
    }
    official_manifest_sha = sha256(
        json.dumps(OUTCOMES, separators=(",", ":")).encode()
    )

    forecast_rows: list[dict[str, Any]] = []
    source_records: list[dict[str, Any]] = []
    feature_checks: list[dict[str, Any]] = []

    for date, spec in ARCHIVES.items():
        archive_path = args.archive_dir / spec["name"]
        archive_bytes = archive_path.read_bytes()
        assert sha256(archive_bytes) == spec["sha256"], archive_path
        with ZipFile(io.BytesIO(archive_bytes)) as archive:
            material: dict[str, bytes] = {}
            for suffix, expected_hash in spec["members"].items():
                member = f"{date}/{suffix}"
                data = archive.read(member)
                assert sha256(data) == expected_hash, member
                material[suffix] = data

        receipt = json.loads(material["daily_receipt.json"])
        assert receipt["date"] == date
        assert receipt["mutates_authority"] is False
        assert receipt["live_certified"] is False
        features = read_csv(material["run/scored/pregame_features.csv"])
        assert features
        for row in features:
            assert row["date"] == date
            assert row["feature_cutoff_exclusive"] == date
            assert row["away_history_through"] < date
            assert row["home_history_through"] < date
        scored = [
            row
            for row in read_csv(material["run/scored/all_scored.csv"])
            if row["market"] in {"ML", "PL", "OU"}
            and (row["market"], row["model"]) in RELEASES
        ]
        assert scored
        starts = {row["start_utc"] for row in scored}
        first_start = min(iso(value) for value in starts)
        run_start = iso(receipt["started_utc"])
        assert run_start < first_start
        expected_games = {game for d, game in official if d == date}
        actual_games = {row["game"] for row in scored}
        assert actual_games == expected_games, (date, actual_games ^ expected_games)
        source_records.append(
            {
                "date": date,
                "archive": spec["name"],
                "archive_sha256": spec["sha256"],
                "member_sha256": spec["members"],
                "run_started_utc": receipt["started_utc"],
                "first_game_start_utc": first_start.isoformat(),
                "lead_minutes": (first_start - run_start).total_seconds() / 60,
                "quote_source": receipt["source"],
                "quote_status": receipt["quote_status"],
                "live_certified": receipt["live_certified"],
            }
        )
        feature_checks.append(
            {
                "date": date,
                "games": len(features),
                "feature_cutoff_exclusive": date,
                "max_away_history_through": max(r["away_history_through"] for r in features),
                "max_home_history_through": max(r["home_history_through"] for r in features),
                "method": sorted({r["feature_method"] for r in features}),
                "regime": sorted({r["rating_feature_regime"] for r in features}),
            }
        )

        groups: dict[tuple[str, str, str], list[dict[str, str]]] = defaultdict(list)
        for row in scored:
            groups[(row["game"], row["market"], row["model"])].append(row)
        expected_group_count = len(expected_games) * len(RELEASES)
        assert len(groups) == expected_group_count

        for (game, market, model), candidates in sorted(groups.items()):
            assert len(candidates) == 2
            expected_release = RELEASES[(market, model)]
            assert {row["forecast_version"] for row in candidates} == {expected_release}
            away_team = game.split(" @ ")[0]
            if market in {"ML", "PL"}:
                canonical = next(row for row in candidates if row["selection"].startswith(away_team))
            else:
                canonical = next(row for row in candidates if row["selection"] == "Over")
            complement = next(row for row in candidates if row is not canonical)
            p_win = float(canonical["p_win"])
            p_push = float(canonical["p_push"])
            p_loss = 1.0 - p_win - p_push
            assert abs(float(complement["p_win"]) - p_loss) < 1e-12
            assert abs(float(complement["p_push"]) - p_push) < 1e-12
            assert min(p_win, p_push, p_loss) >= -1e-12
            line = float(canonical["line"]) if canonical["line"] else None
            result = official[(date, game)]
            forecast_rows.append(
                {
                    "date": date,
                    "game": game,
                    "official_game_number": result["game_number"],
                    "official_url": result["url"],
                    "away_goals": result["away_goals"],
                    "home_goals": result["home_goals"],
                    "market": market,
                    "selection": canonical["selection"],
                    "line": line,
                    "model": model,
                    "forecast_version": expected_release,
                    "forecast_start_utc": canonical["start_utc"],
                    "p_win": p_win,
                    "p_push": p_push,
                    "p_loss": p_loss,
                    "outcome": outcome_for(
                        market, result["away_goals"], result["home_goals"], line
                    ),
                }
            )

    metrics: dict[str, Any] = {}
    for market in ("ML", "PL", "OU"):
        models = [model for m, model in RELEASES if m == market]
        metrics[market] = {}
        for model in models:
            rows = [r for r in forecast_rows if r["market"] == market and r["model"] == model]
            overall = score(rows)
            by_date = {
                date: score([r for r in rows if r["date"] == date])
                for date in ARCHIVES
            }
            metrics[market][model] = {"overall": overall, "by_date": by_date}

    comparisons: list[dict[str, Any]] = []
    rng = random.Random(20261219)
    for market in ("ML", "PL", "OU"):
        baseline_rows = {
            (r["date"], r["game"]): r
            for r in forecast_rows
            if r["market"] == market and r["model"] == "Day-0 Champion"
        }
        challengers = [model for m, model in RELEASES if m == market and model != "Day-0 Champion"]
        for model in challengers:
            challenger_rows = {
                (r["date"], r["game"]): r
                for r in forecast_rows
                if r["market"] == market and r["model"] == model
            }
            assert challenger_rows.keys() == baseline_rows.keys()
            per_game = []
            for key in sorted(baseline_rows):
                base = baseline_rows[key]
                challenger = challenger_rows[key]
                per_game.append(
                    {
                        "date": key[0],
                        "game": key[1],
                        "delta_brier": challenger["brier_3way"] - base["brier_3way"],
                        "delta_log_loss": challenger["log_loss_3way"] - base["log_loss_3way"],
                    }
                )
            dates = list(ARCHIVES)
            bootstrap_brier: list[float] = []
            bootstrap_log: list[float] = []
            for _ in range(10_000):
                sampled_dates = [rng.choice(dates) for _ in dates]
                sampled = [r for d in sampled_dates for r in per_game if r["date"] == d]
                bootstrap_brier.append(statistics.fmean(r["delta_brier"] for r in sampled))
                bootstrap_log.append(statistics.fmean(r["delta_log_loss"] for r in sampled))
            comparisons.append(
                {
                    "market": market,
                    "challenger": model,
                    "baseline": "Day-0 Champion",
                    "n": len(per_game),
                    "mean_delta_brier": statistics.fmean(r["delta_brier"] for r in per_game),
                    "mean_delta_log_loss": statistics.fmean(r["delta_log_loss"] for r in per_game),
                    "challenger_lower_brier_games": sum(r["delta_brier"] < 0 for r in per_game),
                    "challenger_lower_log_loss_games": sum(r["delta_log_loss"] < 0 for r in per_game),
                    "by_date": {
                        date: {
                            "n": sum(r["date"] == date for r in per_game),
                            "mean_delta_brier": statistics.fmean(
                                r["delta_brier"] for r in per_game if r["date"] == date
                            ),
                            "mean_delta_log_loss": statistics.fmean(
                                r["delta_log_loss"] for r in per_game if r["date"] == date
                            ),
                        }
                        for date in dates
                    },
                    "nominal_date_cluster_bootstrap_95pct": {
                        "delta_brier": [percentile(bootstrap_brier, 0.025), percentile(bootstrap_brier, 0.975)],
                        "delta_log_loss": [percentile(bootstrap_log, 0.025), percentile(bootstrap_log, 0.975)],
                        "clusters": 3,
                        "replicates": 10_000,
                        "seed": 20261219,
                    },
                }
            )

    output = {
        "analysis_id": "nhl-plan-a-market-calibration-20261219",
        "classification": "retrospective descriptive probability calibration",
        "authority_effect": "none",
        "objective": "Compare matched Day-0, Week 8 Structural, and totals-only V15 probabilities by market.",
        "baseline": "Day-0 Champion within each market",
        "population": {
            "date_range": ["2026-12-11", "2026-12-13"],
            "dates": 3,
            "games": len(official),
            "forecast_observations": len(forecast_rows),
            "inclusion": "Matched archived pregame forecasts with official NHL final-score verification.",
            "exclusion": "Grand Salami rows, unsupported model-market pairs, prices/EV/returns, ledgers, and SQLite snapshots.",
        },
        "official_outcomes": {
            "manifest_sha256": official_manifest_sha,
            "verified_on": "2026-12-19 America/Chicago",
            "source": "Official NHL HTML game summaries",
            "games": [
                {
                    "date": date,
                    "game": game,
                    "away_goals": away,
                    "home_goals": home,
                    "game_number": game_no,
                    "url": f"https://www.nhl.com/scores/htmlreports/20262027/GS02{game_no}.HTM",
                }
                for date, game, away, home, game_no in OUTCOMES
            ],
        },
        "source_records": source_records,
        "feature_chronology": feature_checks,
        "releases": [
            {"market": market, "model": model, "forecast_version": release}
            for (market, model), release in RELEASES.items()
        ],
        "methods": {
            "canonical_contract": "Away side for ML/PL; Over for OU.",
            "proper_scores": "Three-state win/push/loss Brier and log loss.",
            "calibration_summary": "Predicted versus observed class means; not a binned calibration curve.",
            "uncertainty": "Nominal paired date-cluster bootstrap with only three date clusters; unstable and descriptive.",
        },
        "metrics": metrics,
        "paired_comparisons": comparisons,
        "observations": forecast_rows,
        "limitations": [
            "Only 21 games across three dates; the date-cluster bootstrap is not decision-grade.",
            "Saved quote timestamps and eligible historical prices are unavailable, so EV, return, and closing-line metrics are not supported.",
            "Outcome URLs are official NHL pages verified on 2026-12-19 but raw NHL response bytes are not archived here.",
            "Week 8 is a research challenger and V15 is evaluated only for totals.",
            "This is retrospective evidence, not prospective validation or actual cash P&L.",
        ],
        "decision": "Advance the probability-calibration evidence gate only; do not promote or change scoring, tiers, or sizing.",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(args.output),
        "sha256": sha256(args.output.read_bytes()),
        "games": len(official),
        "forecast_observations": len(forecast_rows),
        "paired_comparisons": comparisons,
    }, indent=2))


if __name__ == "__main__":
    main()
