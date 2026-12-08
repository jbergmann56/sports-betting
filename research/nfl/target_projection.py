"""NFL research projection V1: fixed push masses, equal decisive-target weights.

Stage 1 minimizes sum of squared changes to requested conditional win targets.
Stage 2 chooses the closest pattern masses to the prior in Euclidean distance,
holding the projected targets fixed. Within a pattern, prior proportions stay
fixed. All support states must be physical scores. No outcomes or prices enter.
"""
import numpy as np
from scipy.linalg import qr
from scipy.optimize import minimize


def _independent(matrix, rhs):
    rank = np.linalg.matrix_rank(matrix, tol=1e-10)
    _, _, order = qr(matrix.T, pivoting=True, mode="economic")
    keep = order[:rank]
    return matrix[keep], rhs[keep]


def project_targets(margin, total, prior, *, home_spread, total_line, targets):
    margin, total, prior, targets = [np.asarray(x, dtype=float) for x in (margin, total, prior, targets)]
    if margin.ndim != 1 or margin.size == 0 or total.shape != margin.shape or prior.shape != margin.shape:
        raise ValueError("support/prior shape mismatch")
    if not all(np.isfinite(x).all() for x in (margin, total, prior, targets)):
        raise ValueError("nonfinite inputs")
    if targets.shape != (3,) or (targets < 0).any() or (targets > 1).any():
        raise ValueError("three decisive targets in [0,1] required")
    if not np.isfinite([home_spread, total_line]).all():
        raise ValueError("invalid lines")
    if (prior < 0).any() or abs(prior.sum() - 1) > 1e-10:
        raise ValueError("invalid prior probability mass")
    if (total < abs(margin)).any() or not np.equal(margin, np.round(margin)).all() or not np.equal(total, np.round(total)).all() or ((total - margin) % 2 != 0).any():
        raise ValueError("nonphysical scores")
    positive = prior > 0
    m, t, p = margin[positive], total[positive], prior[positive]
    settlements = np.sign(np.column_stack([m + home_spread, m, t - total_line]))
    patterns, inverse = np.unique(settlements, axis=0, return_inverse=True)
    p0 = np.bincount(inverse, weights=p, minlength=len(patterns))
    pushes = (patterns == 0).T.astype(float)
    fixed_push = pushes @ p0
    decisive = 1 - fixed_push
    if (decisive <= 1e-10).any():
        raise ValueError("undefined decisive probability")
    a = (patterns > 0).T / decisive[:, None]
    full_e = np.vstack([np.ones(len(p0)), pushes])
    full_b = np.r_[1., fixed_push]
    e, b = _independent(full_e, full_b)
    def objective(x):
        delta = a @ x - targets
        return .5 * float(delta @ delta)
    constraints = {"type": "eq", "fun": lambda x: e @ x - b, "jac": lambda x: e}
    first = minimize(objective, p0, jac=lambda x: a.T @ (a @ x - targets),
                     method="SLSQP", bounds=[(0, 1)] * len(p0), constraints=constraints,
                     options={"ftol": 1e-13, "maxiter": 1000})
    if not first.success:
        raise ValueError("target projection failed: " + first.message)
    projected = a @ first.x
    e2_full, b2_full = np.vstack([full_e, a]), np.r_[full_b, projected]
    e2, b2 = _independent(e2_full, b2_full)
    second = minimize(lambda x: .5 * float((x-p0) @ (x-p0)), first.x,
                      jac=lambda x: x-p0, method="SLSQP", bounds=[(0, 1)] * len(p0),
                      constraints={"type": "eq", "fun": lambda x: e2 @ x-b2, "jac": lambda x: e2},
                      options={"ftol": 1e-13, "maxiter": 1000})
    if not second.success:
        raise ValueError("pattern tie-break failed: " + second.message)
    pattern_mass = second.x
    if np.min(pattern_mass) < -1e-10 or np.max(abs(e2_full @ pattern_mass-b2_full)) > 1e-8:
        raise ValueError("projection constraint audit failed")
    # Clipping only numerical negative zero must not upset fixed-mass constraints.
    pattern_mass = np.maximum(pattern_mass, 0)
    weights = np.zeros_like(prior)
    weights[positive] = p * (pattern_mass / p0)[inverse]
    achieved = a @ pattern_mass
    if abs(weights.sum()-1) > 1e-8 or np.max(abs(pushes @ pattern_mass-fixed_push)) > 1e-8:
        raise ValueError("output mass audit failed")
    return {"weights": weights, "requested_targets": targets.copy(),
            "achieved_targets": achieved, "target_changes": achieved-targets,
            "fixed_push_probabilities": fixed_push,
            "objective": float(np.square(achieved-targets).sum()),
            "pattern_count": len(patterns), "solver_success": True,
            "production_authority": False}
