"""Research-only keyed joint-log-growth optimizer; no account or scoring integration.

The objective and long-only budget match the recovered research optimizer.
Callers supply an explicit joint scenario table; this function does not draw
hidden scenarios or infer exposure alignment. A validation flag is a caller
assertion, not independent calibration or source authentication.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize

from research.nfl.kelly_guard import align_sizing_inputs

CANDIDATE = "NFL_KEYED_JOINT_KELLY_V1_RESEARCH_20261204"


def optimize_keyed_scenarios(*, scenario_ids, contract_ids,
                             probabilities_by_scenario, returns_by_scenario,
                             existing_returns_by_scenario=None,
                             calibration_validated=False):
    """Maximize sum_s p_s log(1 + existing_s + returns_s @ fractions).

    Fractions are synthetic net-bankroll fractions, nonnegative, with total
    below one. Pushes have zero return. No additional fractional shrinkage is
    applied. Invalid/duplicate identities fail before optimizer execution.
    """
    blocked = {"candidate_id": CANDIDATE, "fractions": None,
               "production_authority": False, "wagering_authorized": False,
               "scenario_identity_authenticated": False, "optimizer_run": False}
    if calibration_validated is not True:
        return {**blocked, "status": "BLOCKED_CALIBRATION_NOT_VALIDATED"}
    if existing_returns_by_scenario is None:
        return {**blocked, "status": "BLOCKED_EXISTING_EXPOSURE_UNKNOWN"}
    aligned = align_sizing_inputs(
        scenario_ids=scenario_ids, contract_ids=contract_ids,
        probabilities_by_scenario=probabilities_by_scenario,
        returns_by_scenario=returns_by_scenario,
        existing_returns_by_scenario=existing_returns_by_scenario)
    p = np.asarray(aligned["probabilities"])
    r = np.asarray(aligned["returns"])
    e = np.asarray(aligned["existing_returns"])
    floor = 1e-10
    if np.min(1 + e) <= floor:
        raise ValueError("EXISTING_BANKROLL_BELOW_NUMERICAL_FLOOR")

    def objective(f):
        wealth = 1 + e + r @ f
        if np.any(wealth <= 0):
            return 1e30
        return -float(p @ np.log(wealth))

    def gradient(f):
        wealth = 1 + e + r @ f
        return -(r.T @ (p / np.maximum(wealth, floor)))

    n = len(aligned["contract_ids"])
    budget = 1 - 1e-8
    result = minimize(
        objective, np.zeros(n), jac=gradient, method="SLSQP",
        bounds=[(0, budget)] * n,
        constraints=[
            {"type": "ineq", "fun": lambda f: budget - f.sum(),
             "jac": lambda f: -np.ones(n)},
            {"type": "ineq", "fun": lambda f: 1 + e + r @ f - floor,
             "jac": lambda f: r}],
        options={"maxiter": 1000, "ftol": 1e-12})
    f = result.x
    wealth = 1 + e + r @ f
    if (not result.success or not np.all(np.isfinite(f)) or
            np.min(f) < -1e-9 or f.sum() > budget + 1e-9 or
            np.min(wealth) < floor * .99):
        raise RuntimeError("RESEARCH_OPTIMIZER_FAILED: " + result.message)
    return {
        **blocked, "status": "RESEARCH_ONLY_KEYED_JOINT_KELLY",
        "optimizer_run": True,
        "fractions": dict(zip(aligned["contract_ids"], f.tolist())),
        "scenario_ids": aligned["scenario_ids"],
        "expected_log_growth": -objective(f),
        "baseline_expected_log_growth": float(p @ np.log(1 + e)),
        "minimum_bankroll_multiple": float(wealth.min()),
        "scenario_count": len(p), "contract_count": n,
        "objective": "weighted joint log wealth; no extra shrinkage",
    }
