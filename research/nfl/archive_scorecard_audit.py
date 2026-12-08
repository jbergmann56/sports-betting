"""Recompute saved November 22 NFL aggregate metrics; never fit or score games.

Input is the existing archive's results directory. Output contains aggregate
research diagnostics and byte identities only; no account or raw forecast rows.
Requires numpy and pandas. This does not authenticate original publication times.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


def audit(root):
    root = Path(root)
    names = ["WALK_FORWARD_ALL_CONTRACTS.csv", "MODEL_SCORECARD.csv",
             "PAIRED_GAME_BOOTSTRAP.csv", "HYPOTHETICAL_POLICY_ROI.csv",
             "RUN_SUMMARY.json"]
    hashes = {n: hashlib.sha256((root / n).read_bytes()).hexdigest() for n in names}
    d = pd.read_csv(root / names[0])
    saved = pd.read_csv(root / names[1])
    paired = pd.read_csv(root / names[2])
    policies = pd.read_csv(root / names[3])
    key = ["game_id", "model", "market", "side"]
    assert not d.duplicated(key).any(), "duplicate physical contract/model keys"
    assert set(d.result.unique()) <= {-1, 0, 1}
    assert (d.train_end_season < d.season).all()
    assert (d.week >= 8).all()
    assert set(d.production_authorized.astype(str).str.lower()) == {"false"}
    probabilities = d[["p_win", "p_push", "p_loss"]].to_numpy()
    assert np.isfinite(probabilities).all()
    assert ((probabilities >= 0) & (probabilities <= 1)).all()
    np.testing.assert_allclose(probabilities.sum(axis=1), 1, atol=1e-8, rtol=0)
    records = []
    errors = []
    for (model, market), rows in d.groupby(["model", "market"]):
        selected = model.startswith(("NFL_TIER_SEQUENTIAL", "NFL_TIER_PARTIAL_POOLING"))
        one = rows if selected else rows[rows.side.isin(["Home", "Over"])]
        assert not one.duplicated("game_id").any()
        y = one.result.to_numpy()
        p = one[["p_win", "p_push", "p_loss"]].to_numpy()
        target = np.column_stack([y > 0, y == 0, y < 0])
        decisive = y != 0
        pdec = p[decisive, 0] / (1 - p[decisive, 1])
        metrics = {
            "brier_3way": float(np.square(p - target).sum(axis=1).mean()),
            "log_loss_3way": float(-np.log(np.maximum((p * target).sum(axis=1), 1e-9)).mean()),
            "brier_decisive": float(np.square(pdec - (y[decisive] > 0)).mean()),
        }
        if market != "Moneyline":
            f = one.forecast_margin if market == "Spread" else one.forecast_total
            actual = one.actual_margin if market == "Spread" else one.actual_total
            metrics.update(mae=float(abs(f - actual).mean()), rmse=float(np.sqrt(np.square(f - actual).mean())))
        match = saved[(saved.model == model) & (saved.market == market)]
        assert len(match) == 1
        for name, value in metrics.items():
            error = abs(value - float(match.iloc[0][name]))
            errors.append(error)
            assert error < 1e-10, (model, market, name, error)
        records.append({"model": model, "market": market, "games": int(one.game_id.nunique()),
                        "decisive_games": int(decisive.sum()), **metrics})
    # Independently pair by contract identity and verify labels and quote fields.
    paired_errors = []
    for r in paired.itertuples():
        a = d[(d.model == r.model) & (d.market == r.market)]
        b = d[(d.model == r.benchmark) & (d.market == r.market)]
        if not r.model.startswith(("NFL_TIER_SEQUENTIAL", "NFL_TIER_PARTIAL_POOLING")):
            a = a[a.side.isin(["Home", "Over"])]
            b = b[b.side.isin(["Home", "Over"])]
        x = a.merge(b, on=["game_id", "market", "side"], suffixes=("_a", "_b"), validate="one_to_one")
        assert len(x) == len(a) == r.games
        for column in ["result", "line", "odds", "actual_margin", "actual_total"]:
            np.testing.assert_allclose(x[column + "_a"], x[column + "_b"], equal_nan=True)
        idx = np.where(x.result_a > 0, 0, np.where(x.result_a == 0, 1, 2))
        pa = x[["p_win_a", "p_push_a", "p_loss_a"]].to_numpy()[np.arange(len(x)), idx]
        pb = x[["p_win_b", "p_push_b", "p_loss_b"]].to_numpy()[np.arange(len(x)), idx]
        delta = float((-np.log(np.maximum(pa, 1e-9)) + np.log(np.maximum(pb, 1e-9))).mean())
        paired_errors.append(abs(delta - r.logloss_difference))
        assert paired_errors[-1] < 1e-10
    # Verify saved hypothetical returns from quote payouts, including refunds.
    profit = np.where(d.result > 0, np.where(d.odds > 0, d.odds / 100, 100 / abs(d.odds)), np.where(d.result == 0, 0, -1))
    np.testing.assert_allclose(profit, d.profit, atol=1e-10, rtol=0)
    for r in policies.itertuples():
        rows = d[(d.model == r.model) & (d.ev > r.ev_threshold)]
        if r.market != "ALL_MARKETS":
            rows = rows[rows.market == r.market]
        chosen = rows.sort_values(["game_id", "market", "ev"], ascending=[True, True, False]).drop_duplicates(["game_id", "market"])
        assert len(chosen) == r.contracts
        if len(chosen):
            assert abs(float(chosen.profit.mean()) - r.hypothetical_roi) < 1e-10
    assert hashes == {n: hashlib.sha256((root / n).read_bytes()).hexdigest() for n in names}
    return {"schema_version": 1, "source_sha256": hashes,
            "source_rows": len(d), "unique_games": int(d.game_id.nunique()),
            "seasons": sorted(int(x) for x in d.season.unique()),
            "scorecard_groups_verified": len(records), "paired_comparisons_verified": len(paired),
            "policy_groups_verified": len(policies),
            "max_scorecard_error": max(errors), "max_paired_mean_error": max(paired_errors),
            "metrics": records,
            "saved_bootstrap_intervals_recomputed": False,
            "new_prospective_games": 0, "models_refitted": 0,
            "source_files_unchanged": True, "production_authority": False,
            "limitations": ["Local bytes hashed now; prior archive identity and publication time not authenticated.",
                            "Archived possibly closing odds; point-in-time availability unverified.",
                            "2025 previously inspected; no untouched final holdout claim.",
                            "Training season labels checked; full feature generation and model fitting not replayed.",
                            "Saved bootstrap intervals inspected only; no new uncertainty calculation.",
                            "Hypothetical unit-risk returns only; no actual cash P&L inferred."]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results_directory")
    parser.add_argument("output")
    args = parser.parse_args()
    result = audit(args.results_directory)
    with open(args.output, "x", encoding="utf-8") as target:
        json.dump(result, target, indent=2, allow_nan=False)
        target.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k not in {"metrics", "source_sha256", "limitations"}}, indent=2))
