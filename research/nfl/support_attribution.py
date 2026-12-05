"""Research-only attribution of joint-tail zeros and validation boundaries.

This module does not alter NFL forecasts or choose a smoothing constant. It
classifies a zero/near-zero settlement cell as inherited from immutable prior
support versus introduced by the V1 projection, and validates an ex-ante
prior-only fit/validation split before any tail candidate is tuned.
"""

from __future__ import annotations

from datetime import datetime, timezone
from numbers import Real
from typing import Iterable, Mapping, Sequence

import numpy as np

SCHEMA = "NFL_JOINT_TAIL_SUPPORT_ATTRIBUTION_V1_RESEARCH_20261205"
OUTCOMES = (-1, 0, 1)


def _vector(values, name):
    array = np.asarray(values, dtype=float)
    if array.ndim != 1 or not len(array) or not np.isfinite(array).all():
        raise ValueError(f"{name}_VECTOR_REQUIRED")
    if (array < 0).any():
        raise ValueError(f"{name}_MASS_NEGATIVE")
    total = float(array.sum())
    if not np.isclose(total, 1.0, rtol=0.0, atol=1e-10):
        raise ValueError(f"{name}_MASS_NOT_ONE")
    return array


def _cells(cells, expected):
    if len(cells) != expected:
        raise ValueError("CELL_COUNT_MISMATCH")
    result = []
    for cell in cells:
        if len(cell) != 2 or any(value not in OUTCOMES for value in cell):
            raise ValueError("INVALID_SETTLEMENT_CELL")
        result.append(tuple(int(value) for value in cell))
    if len(set(result)) != expected:
        raise ValueError("DUPLICATE_SETTLEMENT_CELL")
    return result


def _cell_masses(weights, cells):
    unique = sorted(set(cells))
    return {
        cell: float(weights[[item == cell for item in cells]].sum())
        for cell in unique
    }


def classify_joint_tail(
    prior_weights: Sequence[Real],
    projected_weights: Sequence[Real],
    settlement_cells: Sequence[Sequence[int]],
    observed_cell: Sequence[int],
    *,
    zero_tolerance: float = 0.0,
    near_zero_tolerance: float = 1e-12,
):
    """Classify one observed joint cell without using its outcome for fitting.

    prior_weights are the immutable empirical-support probabilities and
    projected_weights are the V1 output. settlement_cells maps each physical
    state to the two-market settlement codes. The observed result is used only
    to select the diagnostic cell, never to fit either vector.
    """
    prior = _vector(prior_weights, "PRIOR")
    projected = _vector(projected_weights, "PROJECTED")
    if prior.shape != projected.shape:
        raise ValueError("WEIGHT_SHAPE_MISMATCH")
    cells = _cells(settlement_cells, len(prior))
    observed = tuple(observed_cell)
    if len(observed) != 2 or any(value not in OUTCOMES for value in observed):
        raise ValueError("INVALID_OBSERVED_CELL")
    if zero_tolerance < 0 or near_zero_tolerance < zero_tolerance:
        raise ValueError("INVALID_TOLERANCES")

    prior_mass = _cell_masses(prior, cells)[observed]
    projected_mass = _cell_masses(projected, cells)[observed]
    prior_exact_zero = prior_mass <= zero_tolerance
    projected_exact_zero = projected_mass <= zero_tolerance
    prior_near_zero = prior_mass <= near_zero_tolerance
    projected_near_zero = projected_mass <= near_zero_tolerance

    if projected_exact_zero and prior_exact_zero:
        origin = "IMMUTABLE_PRIOR_SUPPORT"
    elif projected_exact_zero and not prior_exact_zero:
        origin = "V1_PROJECTION_CONSTRAINT"
    elif projected_near_zero and prior_near_zero:
        origin = "IMMUTABLE_PRIOR_NEAR_ZERO"
    elif projected_near_zero:
        origin = "V1_PROJECTION_NEAR_ZERO"
    else:
        origin = "NO_ZERO_OR_NEAR_ZERO"

    return {
        "schema": SCHEMA,
        "observed_cell": list(observed),
        "prior_cell_mass": prior_mass,
        "projected_cell_mass": projected_mass,
        "mass_change": projected_mass - prior_mass,
        "prior_exact_zero": prior_exact_zero,
        "projected_exact_zero": projected_exact_zero,
        "prior_near_zero": prior_near_zero,
        "projected_near_zero": projected_near_zero,
        "origin": origin,
        "zero_tolerance": float(zero_tolerance),
        "near_zero_tolerance": float(near_zero_tolerance),
        "outcome_used_for_fit": False,
        "production_authority": False,
    }


def validate_prior_only_boundary(
    training_rows: Iterable[Mapping[str, str]],
    validation_rows: Iterable[Mapping[str, str]],
    *,
    audit_cutoff_utc: str,
):
    """Validate an ex-ante prior-only fitting boundary.

    Rows carry game identity and point-in-time forecast/feature/outcome
    timestamps. The validation set cannot overlap training games, and every
    training outcome must precede every validation forecast. This is stricter
    than a random split and returns a boundary receipt; it does not fit a
    tail model.
    """
    train = list(training_rows)
    validation = list(validation_rows)
    required = {
        "game_id", "forecast_time_utc", "feature_cutoff_utc",
        "outcome_observed_utc",
    }

    def parse(value, field):
        if not isinstance(value, str) or not value:
            raise ValueError(f"INVALID_{field.upper()}")
        text = value.replace("Z", "+00:00")
        parsed = datetime.fromisoformat(text)
        if parsed.tzinfo is None:
            raise ValueError(f"NAIVE_{field.upper()}")
        return parsed.astimezone(timezone.utc)

    def inspect(rows, label):
        result = []
        for row in rows:
            if not isinstance(row, Mapping) or not required.issubset(row):
                raise ValueError(f"{label}_FIELDS_MISSING")
            if not isinstance(row["game_id"], str) or not row["game_id"]:
                raise ValueError(f"{label}_GAME_ID_INVALID")
            forecast = parse(row["forecast_time_utc"], f"{label}_FORECAST_TIME")
            feature = parse(row["feature_cutoff_utc"], f"{label}_FEATURE_CUTOFF")
            outcome = parse(row["outcome_observed_utc"], f"{label}_OUTCOME_TIME")
            if feature > forecast:
                raise ValueError(f"{label}_FEATURE_AFTER_FORECAST")
            if forecast >= outcome:
                raise ValueError(f"{label}_OUTCOME_NOT_AFTER_FORECAST")
            result.append((row["game_id"], forecast, outcome))
        return result

    cutoff = parse(audit_cutoff_utc, "AUDIT_CUTOFF_UTC")
    train_info = inspect(train, "TRAINING")
    validation_info = inspect(validation, "VALIDATION")
    train_games = {item[0] for item in train_info}
    validation_games = {item[0] for item in validation_info}
    if train_games & validation_games:
        raise ValueError("TRAINING_VALIDATION_GAME_OVERLAP")
    if train_info and validation_info:
        latest_training_outcome = max(item[2] for item in train_info)
        earliest_validation_forecast = min(item[1] for item in validation_info)
        if latest_training_outcome >= earliest_validation_forecast:
            raise ValueError("TRAINING_OUTCOME_AFTER_VALIDATION_FORECAST")
    if any(item[1] > cutoff for item in train_info + validation_info):
        raise ValueError("FORECAST_AFTER_AUDIT_CUTOFF")

    return {
        "schema": SCHEMA,
        "training_rows": len(train),
        "validation_rows": len(validation),
        "training_games": len(train_games),
        "validation_games": len(validation_games),
        "audit_cutoff_utc": cutoff.isoformat(),
        "support_fit_source": "training_rows_only",
        "tail_hyperparameter_selection": "earlier_training_subsplit_only",
        "validation_outcomes_used_for_fit": False,
        "candidate_output_generated": False,
        "production_authority": False,
    }
