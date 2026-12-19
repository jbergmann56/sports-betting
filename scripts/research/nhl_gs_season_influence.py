"""Closing influence check for the fixed NHL Grand Salami threshold comparison."""
import hashlib
import json
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions required")

root = Path(__file__).resolve().parents[2]
source = root / "docs/research/reproduction/nhl-gs-2026-12-18/fixed_threshold.json"
source_sha256 = "b013cb82530c13b7d89182ef21bd433a9591ba6e11e88a1bfe19b8ad7cc587f9"
assert hashlib.sha256(source.read_bytes()).hexdigest() == source_sha256
data = json.loads(source.read_bytes())
assert data["dates"] == 68 and data["games"] == 509 and data["weeks"] == 31
assert data["coverage"] == ["2021-05-07", "2024-12-17"]

seasons = data["season_n_delta"]
assert sum(value[0] for value in seasons.values()) == data["dates"]
weighted = [
    sum(value[0] * value[metric + 1] for value in seasons.values())
    for metric in range(2)
]
overall = [value / data["dates"] for value in weighted]
assert all(abs(a - b) < 1e-15 for a, b in zip(overall, data["delta"]))

leave_one_out = {}
for season, (n, brier, log_loss) in sorted(seasons.items()):
    remaining = data["dates"] - n
    values = [
        (weighted[0] - n * brier) / remaining,
        (weighted[1] - n * log_loss) / remaining,
    ]
    leave_one_out[season] = {
        "omitted_dates": n,
        "remaining_dates": remaining,
        "delta_brier": values[0],
        "delta_log_loss": values[1],
        "direction": "adjusted_better" if max(values) < 0 else
                     "raw_better" if min(values) > 0 else "metrics_disagree",
    }

report = {
    "analysis_id": "NHL_GS_20261218_CLOSE_SEASON_INFLUENCE",
    "night_ct": "2026-12-18",
    "input": {str(source.relative_to(root)): source_sha256},
    "population": {
        "dates": data["dates"],
        "games": data["games"],
        "iso_weeks": data["weeks"],
        "coverage": data["coverage"],
        "season_end_counts": {season: value[0] for season, value in seasons.items()},
    },
    "method": "Remove each season-end block from already-fixed paired scores; no refit, retuning or forecast change.",
    "baseline": "Raw constituent game-line sum as independent-Poisson mean at the recorded manual threshold.",
    "challenger": "Raw mean plus the earlier-date expanding manual-minus-sum premium, rounded half-up to 0.5.",
    "order": ["challenger_minus_baseline Brier", "challenger_minus_baseline log loss"],
    "overall": data["delta"],
    "overall_nominal_week_interval": data["intervals"],
    "season_end_delta": seasons,
    "leave_one_season_out": leave_one_out,
    "leave_one_season_out_range": {
        "delta_brier": [min(v["delta_brier"] for v in leave_one_out.values()),
                        max(v["delta_brier"] for v in leave_one_out.values())],
        "delta_log_loss": [min(v["delta_log_loss"] for v in leave_one_out.values()),
                           max(v["delta_log_loss"] for v in leave_one_out.values())],
    },
    "stable_direction": len({v["direction"] for v in leave_one_out.values()}) == 1,
    "classification": "retrospective influence diagnostic on previously inspected outcomes",
    "decision": "No support. Preserve the raw market-sum research control and all frozen releases.",
    "limitations": [
        "Only four season-end blocks; counts are 3, 55, 5 and 5 dates.",
        "No new prospective, independently timed forecast, direct quote or price observation.",
        "Per-date rows are private; no new leave-one-season-out interval is estimated.",
    ],
}
print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
