"""Research-only validation and alignment of joint Kelly scenario inputs.

This prepares arrays for a separately validated optimizer. It does not optimize
stakes, calculate adjusted Kelly, query accounts, or authorize wagering.
"""
from __future__ import annotations

import math


def _identities(values, label):
    if not isinstance(values, (list, tuple)) or not values:
        raise ValueError(label + " must be a nonempty sequence")
    if any(not isinstance(x, str) or not x for x in values):
        raise ValueError(label + " must contain nonempty string identities")
    if len(set(values)) != len(values):
        raise ValueError("DUPLICATE_" + label.upper())
    return tuple(values)


def _number(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("INVALID_" + label.upper())
    return float(value)


def _keyed(values, identities, label):
    if not isinstance(values, dict) or set(values) != set(identities):
        raise ValueError("SCENARIO_KEY_MISMATCH_" + label.upper())
    return values


def align_sizing_inputs(*, scenario_ids, contract_ids, probabilities_by_scenario,
                        returns_by_scenario, existing_returns_by_scenario):
    """Align every row to explicit scenario and contract identities.

    Each returns_by_scenario item is a mapping from contract ID to net return
    per unit stake. Existing positions are net bankroll returns keyed by the
    same scenario IDs. Missing/extra keys and duplicate IDs fail closed.
    """
    scenarios = _identities(scenario_ids, "scenario_ids")
    contracts = _identities(contract_ids, "contract_ids")
    probabilities = _keyed(probabilities_by_scenario, scenarios, "probabilities")
    returns = _keyed(returns_by_scenario, scenarios, "returns")
    exposure = _keyed(existing_returns_by_scenario, scenarios, "existing_returns")

    p = []
    matrix = []
    e = []
    for scenario in scenarios:
        probability = _number(probabilities[scenario], "probability")
        if probability < 0 or probability > 1:
            raise ValueError("INVALID_PROBABILITY")
        p.append(probability)
        row = returns[scenario]
        if not isinstance(row, dict) or set(row) != set(contracts):
            raise ValueError("CONTRACT_KEY_MISMATCH")
        matrix.append([_number(row[contract], "return") for contract in contracts])
        existing = _number(exposure[scenario], "existing_return")
        if 1 + existing <= 0:
            raise ValueError("NONPOSITIVE_EXISTING_BANKROLL")
        e.append(existing)
    if not math.isclose(sum(p), 1, rel_tol=0, abs_tol=1e-8):
        raise ValueError("INVALID_PROBABILITY_SUM")
    return {
        "scenario_ids": list(scenarios), "contract_ids": list(contracts),
        "probabilities": p, "returns": matrix, "existing_returns": e,
        "production_authority": False, "wagering_authorized": False,
        "optimizer_run": False,
    }
