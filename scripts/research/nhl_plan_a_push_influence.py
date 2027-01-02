"""Paired sensitivity study using the pinned Plan A archive. No fitting."""
import hashlib
import json
import math
from pathlib import Path
from statistics import fmean

source = Path(__file__).resolve().parents[2] / "docs/research/results/2026-12-19-nhl-plan-a-market-calibration.json"
raw = source.read_bytes()
digest = hashlib.sha256(raw).hexdigest()
if digest != "85cf11e5a5684d6dd90e37e0ce556cf58bea087bf0cb397121f4e007d9adcd16":
    raise ValueError("Unexpected source")
data = json.loads(raw)
baseline = "Day-0 Champion"
result = {"input_sha256": digest, "comparisons": {}}


def terms(row):
    p = row["p_push"]
    outcome = row["outcome"]
    push = outcome == "push"
    occurrence = -math.log(p) if push else -math.log1p(-p)
    direction = 0 if push else -math.log(row["p_" + outcome] / (1 - p))
    assert abs(occurrence + direction - row["log_loss_3way"]) < 1e-12
    return row["brier_3way"], occurrence + direction, occurrence, direction


def summary(pairs):
    res = {"n": len(pairs)}
    for j, label in enumerate(("brier", "log", "push_log", "direction_log")):
        b, c = [fmean(terms(pair[k])[j] for pair in pairs) for k in (0, 1)]
        res[label] = [b, c, c - b]
    return res


for comp in data["paired_comparisons"]:
    market, alt = comp["market"], comp["challenger"]
    groups = []
    for model in (baseline, alt):
        rows = [r for r in data["observations"] if r["market"] == market and r["model"] == model]
        group = {r["official_game_number"]: r for r in rows}
        assert len(group) == len(rows) == 21
        groups.append(group)
    assert groups[0].keys() == groups[1].keys()
    pairs = [(groups[0][i], groups[1][i]) for i in sorted(groups[0])]
    for a, b in pairs:
        assert all(a[k] == b[k] for k in ("date", "game", "line", "selection", "forecast_start_utc", "outcome"))
    stats = {"all": summary(pairs)}
    for label in ("brier", "log"):
        field = "mean_delta_" + ("log_loss" if label == "log" else label)
        assert abs(stats["all"][label][2] - comp[field]) < 1e-12
    for day in sorted({a["date"] for a, b in pairs}):
        stats["omit_" + day] = summary([pair for pair in pairs if pair[0]["date"] != day])
    if market == "OU":
        for name, condition in {
            "decisive": lambda a: a["outcome"] != "push",
            "push": lambda a: a["outcome"] == "push",
            "half": lambda a: a["line"] % 1 == 0.5,
            "six": lambda a: a["line"] == 6,
            "seven": lambda a: a["line"] == 7,
        }.items():
            stats[name] = summary([pair for pair in pairs if condition(pair[0])])
        assert [stats[k]["n"] for k in ("decisive", "push", "half", "six", "seven")] == [20, 1, 11, 8, 2]
    result["comparisons"][market + " " + alt] = stats

result["columns"] = ["Day-0", "challenger", "challenger minus Day-0"]
result["direction_log"] = "Contribution per game including zero on pushes"
print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
