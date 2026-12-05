"""Verify archived NFL target feasibility using physical integer score states.

Reads the November 28 ZIP without modifying it; requires pandas/numpy/scipy.
Writes aggregate evidence only. No fitting, forecast replacement or sizing.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.special import expit


def sha(data):
    return hashlib.sha256(data).hexdigest()


def solve_patterns(patterns, targets):
    """Constraints: win mass = conditional target * decisive mass, plus tie mass."""
    # Pattern columns: spread win/decisive, ML win/decisive, total win/decisive, tie.
    g = np.column_stack([patterns[:, 0] - targets[0] * patterns[:, 1],
                         patterns[:, 2] - targets[1] * patterns[:, 3],
                         patterns[:, 4] - targets[2] * patterns[:, 5],
                         patterns[:, 6] - targets[3]])
    return linprog(np.zeros(len(g)), A_eq=np.vstack([np.ones(len(g)), g.T]),
                   b_eq=[1, 0, 0, 0, 0], bounds=(0, None), method="highs",
                   options={"primal_feasibility_tolerance": 1e-9,
                            "dual_feasibility_tolerance": 1e-9})


def audit(path):
    before = sha(Path(path).read_bytes())
    prefix = "NFL_SEGMENT_RESEARCH_20261128/"
    with zipfile.ZipFile(path) as z:
        manifest = json.loads(z.read(prefix + "PACKAGE_SHA256.json"))
        for name, expected in manifest.items():
            assert sha(z.read(prefix + name)) == expected, name
        read = lambda name: pd.read_csv(io.BytesIO(z.read(prefix + "results/" + name)))
        raw = read("ALL_ORIGINAL_SCORED.csv")
        flagged = read("ANCHOR_FEASIBILITY.csv")
        nested_bytes = z.read(prefix + "source/NFL_CALIBRATION_AND_MARKET_RESEARCH_20261122.zip")
        with zipfile.ZipFile(io.BytesIO(nested_bytes)) as nested:
            fits = json.loads(nested.read("NFL_CALIBRATION_RESEARCH_20261122/results/OUTER_FITS.json"))
            source_rows = nested.read("NFL_CALIBRATION_RESEARCH_20261122/results/WALK_FORWARD_ALL_CONTRACTS.csv")
        assert sha(source_rows) == sha(z.read(prefix + "results/ALL_ORIGINAL_SCORED.csv"))
        features = read("PREGAME_FEATURES.csv").set_index("game_id", verify_integrity=True)
    assert not flagged.duplicated(["model", "game_id"]).any()
    assert not raw.duplicated(["model", "game_id", "market", "side"]).any()
    selected = raw[(raw.side == "Home") & (raw.market == "Spread") & (raw.joint_calibration_residual > 1e-6)]
    assert set(zip(selected.model, selected.game_id)) == set(zip(flagged.model, flagged.game_id))
    calibration_fits = {f["outer_season"]: f for f in fits if f["fit"]["family"] == "calibration"}
    # A square grid is a diagnostic support, not a fitted score distribution.
    hs, aws = np.meshgrid(np.arange(101), np.arange(101))
    margin, total = (hs - aws).ravel(), (hs + aws).ravel()
    result_counts = {}
    structural_counts = {}
    max_target_error = 0.0
    examples = []
    reconstructed = 0
    columns = ["target_spread_home_decisive", "target_moneyline_home_decisive",
               "target_total_over_decisive", "target_tie"]
    for r in flagged.itertuples():
        targets = np.array([getattr(r, c) for c in columns])
        assert np.isfinite(targets).all() and ((targets >= 0) & (targets <= 1)).all()
        f = features.loc[r.game_id]
        if r.model == "NFL_CALIBRATION_V2":
            fit = calibration_fits[r.season]
            rebuilt = []
            for market in ["Spread", "Moneyline", "Total"]:
                x = (f.mu_margin - f.market_margin) / 10 if market == "Spread" else f.mu_margin / 10 if market == "Moneyline" else (f.mu_total - f.market_total) / 10
                beta = fit["probability_fit"]["markets"][market]["beta"]
                rebuilt.append(float(np.clip(expit(beta[0] + beta[1] * x), 1e-6, 1 - 1e-6)))
            tm = fit["tie_estimate"]
            rebuilt.append((tm["ties"] + .5) / (tm["games"] + 1))
            error = float(np.max(abs(targets - rebuilt)))
            assert error < 1e-12
            max_target_error = max(max_target_error, error)
            reconstructed += 1
        values = [margin - f.market_margin, margin, total - f.market_total]
        pats = np.unique(np.column_stack([component for v in values for component in [(v > 0).astype(float), (v != 0).astype(float)]] + [(margin == 0).astype(float)]), axis=0)
        res = solve_patterns(pats, targets)
        status = "infeasible" if res.status == 2 else "feasible" if res.success else "unresolved"
        result_counts.setdefault(r.model, {"infeasible": 0, "feasible": 0, "unresolved": 0})[status] += 1
        # For a half-point underdog spread, winning or tying always covers.
        # Hence P(cover) >= P(win) + P(tie).
        gap = targets[1] * (1 - targets[3]) + targets[3] - targets[0]
        simple_violation = f.market_margin < 0 and not float(f.market_margin).is_integer() and gap > 1e-9
        if simple_violation:
            structural_counts[r.model] = structural_counts.get(r.model, 0) + 1
            if r.model == "NFL_CALIBRATION_V2" and len(examples) < 3:
                examples.append({"game_id": r.game_id, "home_spread": float(-f.market_margin),
                                 "requested_cover_probability": float(targets[0]),
                                 "required_minimum_cover_probability": float(targets[1] * (1-targets[3]) + targets[3]),
                                 "contradiction_gap": float(gap)})
    assert reconstructed == 196
    assert all(c["infeasible"] > 0 and c["feasible"] == c["unresolved"] == 0 for c in result_counts.values())
    assert sha(Path(path).read_bytes()) == before
    return {"schema_version": 1, "archive_sha256": before,
            "manifest_members_verified": len(manifest), "preserved_rows": len(raw),
            "unique_games": int(raw.game_id.nunique()), "flagged_model_game_pairs": len(flagged),
            "source_ledger_sha256": sha(source_rows), "nested_nov22_archive_sha256": sha(nested_bytes),
            "nov22_ledger_byte_identical": True,
            "independent_calibration_targets_reconstructed": reconstructed,
            "max_reconstructed_target_error": max_target_error,
            "broad_score_grid": "0..100 points for each team", "lp_results": result_counts,
            "half_point_underdog_containment_violations": structural_counts,
            "examples": examples, "frozen_support_lp_recomputed": False,
            "forecasts_changed": False, "models_fitted": 0, "prospective_games_added": 0,
            "limitations": ["Grid bounds constrain the numerical LP result; simple containment examples are bound-independent.",
                            "Package manifest verifies internal integrity, not historic publication time.",
                            "This run checks flagged cases; no claim that every unflagged vector is feasible.",
                            "Segment bootstrap draws and profitability screens were not rerun."]}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive")
    p.add_argument("output")
    args = p.parse_args()
    result = audit(args.archive)
    with open(args.output, "x", encoding="utf-8") as target:
        json.dump(result, target, indent=2, allow_nan=False)
        target.write("\n")
    print(json.dumps(result, indent=2))
