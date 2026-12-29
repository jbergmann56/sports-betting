"""Nonoptimizing MOD-06 design checks. Never authenticates data or authorizes search."""
from __future__ import annotations

import copy
import datetime as dt
import json
import math
import sys

RELEASES = {
    "R3": "NBA_AUTHORITATIVE_R3_20261029",
    "R4": "NBA_PREVIOUS_PRODUCTION_R4_20261030",
    "V3": "NBA_V3_FULL_MARKET_20261122",
}
PROTECTED_START = dt.date(2026, 12, 29)
PROTECTED_END = dt.date(2027, 1, 25)
POLICY = {
    "objective": "development_oof_fixed_risk_paper_roi",
    "tie_rule": "lowest_threshold_then_no_selection_if_no_contracts",
    "risk_per_contract": 100,
    "pushes_in_risk_denominator": True,
    "portfolios": "separate_release_basis_market",
    "uncertainty_unit": "whole_game_date_and_week",
    "actual_execution_required": True,
    "quote_authentication_required": True,
    "full_fit_predictions_allowed": False,
}
EVIDENCE_ROLES = {"original_execution", "oof_predictions", "quote_provenance", "selection_lock"}


class InvalidDesign(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise InvalidDesign(reason)


def exact_keys(value, names, label):
    require(isinstance(value, dict) and set(value) == set(names), label + "_schema")


def date(value):
    require(isinstance(value, str), "date_type")
    try:
        parsed = dt.date.fromisoformat(value)
    except ValueError as exc:
        raise InvalidDesign("invalid_date") from exc
    require(parsed.isoformat() == value, "noncanonical_date")
    return parsed


def validate(spec):
    """Check a declared design, not source truth, probabilities, outcomes or returns."""
    exact_keys(spec, {"schema", "releases", "threshold_grid", "policy", "games", "phases", "evidence_references"}, "design")
    require(spec["schema"] == "NBA_MOD06_DESIGN_V1", "schema_version")
    require(spec["releases"] == RELEASES, "release_identity")
    grid = spec["threshold_grid"]
    require(isinstance(grid, list) and len(grid) >= 2, "finite_predeclared_grid")
    require(all(type(x) in (int, float) and math.isfinite(x) and x >= 0 for x in grid), "grid_value")
    require(grid == sorted(set(grid)) and grid[0] == 0, "grid_unique_order_and_baseline")
    require(spec["policy"] == POLICY and all(type(spec["policy"][k]) is type(v) for k, v in POLICY.items()), "fixed_policy")
    refs = spec["evidence_references"]
    exact_keys(refs, EVIDENCE_ROLES, "evidence_references")
    require(all(isinstance(x, str) and x.strip() for x in refs.values()), "missing_evidence_reference")

    require(isinstance(spec["games"], list) and spec["games"], "game_registry")
    registry = {}
    for item in spec["games"]:
        exact_keys(item, {"key", "date", "away", "home", "population"}, "game")
        day = date(item["date"])
        require(all(isinstance(item[k], str) and item[k] and "|" not in item[k] for k in ("away", "home")), "team_identity")
        require(item["away"] != item["home"], "same_team")
        key = item["date"] + "|" + item["away"] + "|" + item["home"]
        require(item["key"] == key, "canonical_game_key")
        require(key not in registry, "duplicate_game")
        require(item["population"] in {"development", "reserved", "prospective"}, "population")
        require(not (PROTECTED_START <= day <= PROTECTED_END), "protected_fixed_rule_window")
        registry[key] = (day, item["population"])

    phases = spec["phases"]
    exact_keys(phases, {"fit", "selection", "evaluation"}, "phases")
    sets = {}
    for phase, members in phases.items():
        require(isinstance(members, list) and members, "empty_phase")
        require(all(isinstance(k, str) and k in registry for k in members), "unknown_game")
        require(len(set(members)) == len(members), "duplicate_phase_member")
        sets[phase] = set(members)
        if phase in {"fit", "selection"}:
            require(all(registry[k][1] == "development" for k in members), "nondevelopment_selection_or_fit")
    require(not (sets["fit"] & sets["selection"]), "fit_selection_overlap")
    require(not (sets["selection"] & sets["evaluation"]), "selection_evaluation_overlap")
    require(not (sets["fit"] & sets["evaluation"]), "fit_evaluation_overlap")
    require(set(registry) == set.union(*sets.values()), "unassigned_registry_game")
    require(max(registry[k][0] for k in sets["fit"]) < min(registry[k][0] for k in sets["selection"]), "fit_selection_chronology")
    require(max(registry[k][0] for k in sets["selection"]) < min(registry[k][0] for k in sets["evaluation"]), "selection_evaluation_chronology")
    return {
        "status": "DESIGN_STRUCTURALLY_VALID_NOT_AUTHENTICATED",
        "actual_threshold_search_eligible": False,
        "source_authentication_performed": False,
        "original_execution_verified": False,
        "thresholds_selected": 0,
        "actual_game_evaluations": 0,
        "declared_grid_size": len(grid),
        "declared_phase_counts": {k: len(v) for k, v in sets.items()},
        "missing_upstream": ["source-byte and execution authentication", "OOF provenance and selection chronology", "pregame quote availability", "immutable actual selection record"],
    }


def fixture():
    games = [
        {"key": f"{day}|F01|F02", "date": day, "away": "F01", "home": "F02", "population": pop}
        for day, pop in [("2022-01-01", "development"), ("2023-01-01", "development"), ("2024-01-01", "reserved")]
    ]
    return {
        "schema": "NBA_MOD06_DESIGN_V1", "releases": copy.deepcopy(RELEASES),
        "threshold_grid": [0, 0.01, 0.02], "policy": copy.deepcopy(POLICY),
        "games": games, "phases": {k: [g["key"]] for k, g in zip(("fit", "selection", "evaluation"), games, strict=True)},
        "evidence_references": {k: "FICTIONAL_REFERENCE_NOT_AUTHENTICATED:" + k for k in EVIDENCE_ROLES},
    }


def controls():
    results = []
    base = fixture()
    accepted = validate(base)
    require(accepted["actual_threshold_search_eligible"] is False and accepted["thresholds_selected"] == 0, "positive_scope")
    results.append({"id": "T01", "case": "valid_fictional_design_remains_unauthenticated", "passed": True})

    def reject(label, mutate, expected):
        value = copy.deepcopy(base)
        mutate(value)
        try:
            validate(value)
        except InvalidDesign as exc:
            require(str(exc) == expected, label + "_wrong_rejection:" + str(exc))
            results.append({"id": f"T{len(results)+1:02d}", "case": label, "passed": True, "rejection": expected})
        else:
            raise AssertionError(label + " accepted")

    def change_game(s, index, **changes):
        old = s["games"][index]["key"]
        s["games"][index].update(changes)
        row = s["games"][index]
        row["key"] = row["date"] + "|" + row["away"] + "|" + row["home"]
        for members in s["phases"].values():
            members[:] = [row["key"] if k == old else k for k in members]

    reject("wrong_release", lambda s: s["releases"].update(R3="OTHER"), "release_identity")
    reject("missing_grid", lambda s: s.pop("threshold_grid"), "design_schema")
    reject("duplicate_grid", lambda s: s.update(threshold_grid=[0, .01, .01]), "grid_unique_order_and_baseline")
    reject("infinite_grid", lambda s: s.update(threshold_grid=[0, float("inf")]), "grid_value")
    reject("nan_grid", lambda s: s.update(threshold_grid=[0, float("nan")]), "grid_value")
    reject("boolean_grid", lambda s: s.update(threshold_grid=[0, True]), "grid_value")
    reject("negative_grid", lambda s: s.update(threshold_grid=[-.01, 0]), "grid_value")
    reject("missing_baseline", lambda s: s.update(threshold_grid=[.01, .02]), "grid_unique_order_and_baseline")
    reject("fit_selection_overlap", lambda s: s["phases"]["selection"].append(s["phases"]["fit"][0]), "fit_selection_overlap")
    reject("selection_evaluation_overlap", lambda s: s["phases"]["evaluation"].append(s["phases"]["selection"][0]), "selection_evaluation_overlap")
    reject("fit_evaluation_overlap", lambda s: s["phases"]["evaluation"].append(s["phases"]["fit"][0]), "fit_evaluation_overlap")
    reject("reserved_selection", lambda s: change_game(s, 1, population="reserved"), "nondevelopment_selection_or_fit")
    reject("prospective_selection", lambda s: change_game(s, 1, population="prospective"), "nondevelopment_selection_or_fit")
    reject("same_day_fit_selection", lambda s: change_game(s, 1, date="2022-01-01", away="F03"), "fit_selection_chronology")
    reject("evaluation_before_selection", lambda s: change_game(s, 2, date="2022-06-01"), "selection_evaluation_chronology")
    reject("protected_window_selection", lambda s: change_game(s, 1, date="2026-12-29"), "protected_fixed_rule_window")
    reject("protected_window_evaluation", lambda s: change_game(s, 2, date="2027-01-25"), "protected_fixed_rule_window")
    reject("duplicate_game", lambda s: s["games"].append(copy.deepcopy(s["games"][0])), "duplicate_game")
    reject("unknown_game", lambda s: s["phases"]["fit"].append("2021-01-01|X|Y"), "unknown_game")
    reject("duplicate_membership", lambda s: s["phases"]["fit"].append(s["phases"]["fit"][0]), "duplicate_phase_member")
    reject("noncanonical_key", lambda s: s["games"][0].update(key="alias"), "canonical_game_key")
    reject("unassigned_game", lambda s: s["games"].append({"key":"2021-01-01|F03|F04","date":"2021-01-01","away":"F03","home":"F04","population":"development"}), "unassigned_registry_game")
    reject("undeclared_metric", lambda s: s["policy"].update(objective="best_test_roi"), "fixed_policy")
    reject("outcome_based_tie_rule", lambda s: s["policy"].update(tie_rule="best_evaluation"), "fixed_policy")
    reject("push_denominator_excluded", lambda s: s["policy"].update(pushes_in_risk_denominator=False), "fixed_policy")
    reject("pooled_portfolios", lambda s: s["policy"].update(portfolios="pooled"), "fixed_policy")
    reject("full_fit_substitution", lambda s: s["policy"].update(full_fit_predictions_allowed=True), "fixed_policy")
    reject("forged_pass_flag", lambda s: s.update(PASS=True), "design_schema")
    reject("forged_eligibility", lambda s: s.update(actual_threshold_search_eligible=True), "design_schema")
    reject("integer_pass_for_boolean_policy", lambda s: s["policy"].update(actual_execution_required=1), "fixed_policy")
    reject("missing_execution_reference", lambda s: s["evidence_references"].update(original_execution=""), "missing_evidence_reference")
    reject("outcomes_in_design", lambda s: s.update(outcomes=[1,0,1]), "design_schema")
    return {"classification": "SYNTHETIC_DESIGN_CONTROLS_ONLY", "groups_passed": len(results), "controls": results, "fictional_design_result": accepted, "new_actual_games": 0, "actual_thresholds_selected": 0}


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--controls":
        output = controls()
    elif len(sys.argv) == 2:
        with open(sys.argv[1], encoding="utf-8") as source:
            output = validate(json.load(source))
    else:
        raise SystemExit("usage: nba_threshold_design_contract.py DESIGN.json | --controls")
    print(json.dumps(output, sort_keys=True, indent=2, allow_nan=False))
