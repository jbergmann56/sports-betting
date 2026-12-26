"""December 18 night P3/A3.8 partial-pooling and GS settlement audit."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import statistics as st
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl


PINS = {
    "controls": "4b6119a04f2b4129b4fda4e3511d5c5b3dc9b083ed5368cf2d52c42a28be8b15",
    "v13": "ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12",
    "workbook": "4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159",
    "matched": "33b86b7ced7a279e000a1efd4f5f56a3fcfcb8c2ee4dbe9c6735b3d0ded10923",
}
STRENGTHS = (25, 50, 100)
PRIMARY_STRENGTH = 50
SEED = 20261218
DRAWS = 10_000


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def bucket(line: float) -> str:
    assert line * 2 == int(line * 2)
    return "low_le5.5" if line <= 5.5 else "six" if line == 6 else "high_ge6.5"


def percentile_interval(values: list[float]) -> list[float]:
    values.sort()
    return [values[249], values[9749]]


def evaluate(rows: list[dict[str, object]], key: str) -> dict[str, object]:
    by_date: dict[str, list[float]] = defaultdict(list)
    for row in rows:
        base = (int(row["push"]) - float(row["frozen"])) ** 2
        challenger = (int(row["push"]) - float(row[key])) ** 2
        by_date[str(row["date"])].append(challenger - base)
    blocks = list(by_date.values())
    rng = random.Random(SEED)
    draws = [
        sum(sum(block) for block in sample) / sum(len(block) for block in sample)
        for sample in (rng.choices(blocks, k=len(blocks)) for _ in range(DRAWS))
    ]
    frozen_brier = st.mean(
        (int(row["push"]) - float(row["frozen"])) ** 2 for row in rows
    )
    challenger_brier = st.mean(
        (int(row["push"]) - float(row[key])) ** 2 for row in rows
    )
    return {
        "n": len(rows),
        "dates": len(by_date),
        "pushes": sum(int(row["push"]) for row in rows),
        "mean_frozen_probability": st.mean(float(row["frozen"]) for row in rows),
        "mean_challenger_probability": st.mean(float(row[key]) for row in rows),
        "frozen_brier": frozen_brier,
        "challenger_brier": challenger_brier,
        "paired_delta": challenger_brier - frozen_brier,
        "date_bootstrap_95": percentile_interval(draws),
    }


def build_history(
    controls_path: Path, v13_path: Path, workbook_path: Path
) -> tuple[list[dict[str, object]], dict[str, int]]:
    master = {row["game_id"]: row for row in read_csv(v13_path)}
    assert len(master) == 6551
    pairs: dict[str, dict[str, dict[str, str]]] = defaultdict(dict)
    for item in read_csv(controls_path):
        if item["market"] == "OU":
            assert item["side"] not in pairs[item["game_id"]]
            pairs[item["game_id"]][item["side"]] = item
    assert len(pairs) == 1635

    book = openpyxl.load_workbook(workbook_path, read_only=True, data_only=False)
    sheet = list(book.worksheets[0].values)
    book.close()
    away_column = sheet[0].index("Away")
    total_column = sheet[0].index("Over Under")

    history: list[dict[str, object]] = []
    exclusions: Counter[str] = Counter()
    for game_id, pair in pairs.items():
        assert set(pair) == {"over", "under"}
        game = master[game_id]
        assert game["game_type"] == "R"
        assert game["result_source"] == "NHL API via SportsDataverse"
        line = float(game["total_line"])
        goals = float(game["total_goals"])
        assert goals == float(game["away_goals"]) + float(game["home_goals"])
        for side, control in pair.items():
            for left, right in [
                ("date", "date"),
                ("year", "season_end"),
                ("away", "away_abbr"),
                ("home", "home_abbr"),
                ("book_source", "total_source"),
            ]:
                assert control[left] == game[right]
            assert control["segment"] == side + "_" + bucket(line)
            assert float(control["odds"]) == float(game[side + "_price"])
            assert int(control["push"]) == (line == goals)
            assert int(control["outcome"]) == (
                goals > line if side == "over" else goals < line
            )

        valid = (
            game["day0_line_class"] in ("observed", "direct_multibook_observed")
            and line == float(game["day0_total_line"])
        )
        if not valid:
            exclusions["invalid_day0_line"] += 1
        verified = False
        if game["total_source"] == "Workbook":
            row = sheet[int(float(game["total_source_row"])) - 1]
            verified = (
                str(row[2])[:10] == game["date"]
                and row[away_column : away_column + 2]
                == (game["away_team"], game["home_team"])
                and row[total_column] == line
            )
        if valid and not verified:
            exclusions["missing_or_conflicting_workbook_identity"] += 1
        history.append(
            {
                "valid": valid,
                "verified": verified,
                "date": game["date"],
                "season": int(game["season_end"]),
                "line": line,
                "group": bucket(line),
                "push": int(goals == line),
            }
        )
    clean = [row for row in history if row["valid"] and row["verified"]]
    assert len(clean) == 1615
    assert exclusions == {
        "invalid_day0_line": 1,
        "missing_or_conflicting_workbook_identity": 19,
    }
    return clean, dict(exclusions)


def build_predictions(clean: list[dict[str, object]]) -> list[dict[str, object]]:
    predictions: list[dict[str, object]] = []
    for row in clean:
        line = float(row["line"])
        if not line.is_integer() or line not in (5.0, 6.0, 7.0):
            continue
        past_group = [
            item
            for item in clean
            if int(item["season"]) < int(row["season"])
            and item["group"] == row["group"]
        ]
        past_line = [
            item
            for item in clean
            if int(item["season"]) < int(row["season"])
            and float(item["line"]) == line
        ]
        past_integer = [
            item
            for item in clean
            if int(item["season"]) < int(row["season"])
            and float(item["line"]) in (5.0, 6.0, 7.0)
        ]
        if not past_group or not past_line or not past_integer:
            continue
        global_rate = st.mean(int(item["push"]) for item in past_integer)
        line_pushes = sum(int(item["push"]) for item in past_line)
        result: dict[str, object] = {
            "date": row["date"],
            "season": row["season"],
            "line": line,
            "push": row["push"],
            "past_group_n": len(past_group),
            "past_line_n": len(past_line),
            "past_integer_n": len(past_integer),
            "frozen": st.mean(int(item["push"]) for item in past_group),
            "integer_only": line_pushes / len(past_line),
            "integer_pool": global_rate,
        }
        for strength in STRENGTHS:
            result[f"pool_{strength}"] = (
                line_pushes + strength * global_rate
            ) / (len(past_line) + strength)
        predictions.append(result)
    assert len(predictions) == 144
    assert len({str(row["date"]) for row in predictions}) == 45
    assert Counter(float(row["line"]) for row in predictions) == {6.0: 138, 7.0: 6}
    return predictions


def settlement(actual: float, threshold: float) -> str:
    if actual > threshold:
        return "Over"
    if actual < threshold:
        return "Under"
    return "Push"


def grand_salami(rows: list[dict[str, str]]) -> dict[str, object]:
    assert len(rows) == 78
    assert len({row["date"] for row in rows}) == 78
    assert sum(int(row["games"]) for row in rows) == 581
    matrix = {
        left: {right: 0 for right in ("Over", "Push", "Under")}
        for left in ("Over", "Push", "Under")
    }
    strata: dict[str, Counter[str]] = defaultdict(Counter)
    disagreements: list[dict[str, object]] = []
    threshold_changes = 0
    for row in rows:
        recorded = float(row["stored_total"])
        summed = float(row["game_line_sum"])
        actual = float(row["actual_goals"])
        recorded_result = settlement(actual, recorded)
        summed_result = settlement(actual, summed)
        matrix[recorded_result][summed_result] += 1
        recorded_type = "integer" if recorded.is_integer() else "half"
        sum_type = "integer" if summed.is_integer() else "half"
        stratum = f"recorded_{recorded_type}__sum_{sum_type}"
        strata[stratum]["n"] += 1
        strata[stratum][f"{recorded_result}_to_{summed_result}"] += 1
        if recorded_type != sum_type:
            threshold_changes += 1
        if recorded_result != summed_result:
            disagreements.append(
                {
                    "date": row["date"],
                    "actual": actual,
                    "recorded_threshold": recorded,
                    "sum_threshold": summed,
                    "recorded_result": recorded_result,
                    "sum_result": summed_result,
                }
            )
    type_counts = {
        key: value["n"] for key, value in sorted(strata.items())
    }
    assert type_counts == {
        "recorded_half__sum_half": 47,
        "recorded_half__sum_integer": 27,
        "recorded_integer__sum_half": 3,
        "recorded_integer__sum_integer": 1,
    }
    assert threshold_changes == 30
    return {
        "n": len(rows),
        "games": sum(int(row["games"]) for row in rows),
        "coverage": [min(row["date"] for row in rows), max(row["date"] for row in rows)],
        "transition_matrix_recorded_rows_sum_columns": matrix,
        "threshold_type_strata": {
            key: dict(sorted(value.items())) for key, value in sorted(strata.items())
        },
        "threshold_type_changes": threshold_changes,
        "settlement_disagreements": len(disagreements),
        "disagreement_dates": disagreements,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--controls", type=Path, required=True)
    parser.add_argument("--v13", type=Path, required=True)
    parser.add_argument("--workbook", type=Path, required=True)
    parser.add_argument("--matched", type=Path, required=True)
    args = parser.parse_args()
    paths = {
        "controls": args.controls,
        "v13": args.v13,
        "workbook": args.workbook,
        "matched": args.matched,
    }
    observed = {name: digest(path) for name, path in paths.items()}
    assert observed == PINS

    clean, exclusions = build_history(args.controls, args.v13, args.workbook)
    predictions = build_predictions(clean)
    challengers = ["integer_only"] + [f"pool_{strength}" for strength in STRENGTHS]
    scores: dict[str, object] = {}
    for challenger in challengers:
        scores[challenger] = {
            "all": evaluate(predictions, challenger),
            "by_line": {
                str(int(line)): evaluate(
                    [row for row in predictions if float(row["line"]) == line],
                    challenger,
                )
                for line in (6.0, 7.0)
            },
        }

    primary = scores[f"pool_{PRIMARY_STRENGTH}"]["all"]
    by_line = scores[f"pool_{PRIMARY_STRENGTH}"]["by_line"]
    decision = (
        float(primary["date_bootstrap_95"][1]) < 0
        and all(float(item["paired_delta"]) < 0 for item in by_line.values())
    )
    report = {
        "protocol": {
            "primary_equivalent_prior_games": PRIMARY_STRENGTH,
            "sensitivity_equivalent_prior_games": [25, 100],
            "pool_target": "all prior completed-season integer 5/6/7 totals",
            "comparison": "frozen mixed-bin Day-0 push frequency",
            "metric": "paired binary-push Brier score",
            "cluster": "date",
            "bootstrap_draws": DRAWS,
            "seed": SEED,
            "support_rule": (
                "wholly negative 95% delta interval and negative point delta "
                "for each observed integer line"
            ),
        },
        "inputs": observed,
        "history": {
            "strict_n": len(clean),
            "coverage": [
                min(str(row["date"]) for row in clean),
                max(str(row["date"]) for row in clean),
            ],
            "season_counts": dict(
                sorted(Counter(int(row["season"]) for row in clean).items())
            ),
            "exclusions": exclusions,
        },
        "evaluation": {
            "n": len(predictions),
            "dates": len({str(row["date"]) for row in predictions}),
            "coverage": [
                min(str(row["date"]) for row in predictions),
                max(str(row["date"]) for row in predictions),
            ],
            "line_counts": dict(
                sorted(Counter(int(float(row["line"])) for row in predictions).items())
            ),
            "scores": scores,
            "primary_supports_challenger": decision,
        },
        "grand_salami": grand_salami(read_csv(args.matched)),
        "evidence_class": {
            "push": "retrospective exploratory completed-season chronology",
            "grand_salami": "retrospective descriptive paired target-change audit",
            "prospective": False,
            "out_of_sample": False,
            "actual_cash": False,
        },
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
