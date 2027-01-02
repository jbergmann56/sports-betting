"""Validation guards for NHL V3 training-only sensitivities."""
import unittest

import numpy as np
import pandas as pd

from league_srs_clock import ledger
from v3_training_sensitivity import (EXPOSURE, MODELS, SIMPLE, VERSIONS, intervention, protocol,
                                     score, structural)


class TrainingSensitivityTest(unittest.TestCase):
    def test_week_scenarios_do_not_touch_validation_or_playoffs(self):
        m = pd.DataFrame(dict(game_id=[EXPOSURE, 2, 3, 4, 5], season_end=[2021, 2022, 2023, 2023, 2024],
                              game_type=list("RRRPR"), analysis_week=[1, 8, 7, 91, 3], season_week=[14, 7, 8, 25, 9]))
        for version, affected in [("HIST", set()), ("S2", {EXPOSURE}), ("S3", {EXPOSURE, 2, 3})]:
            changed, removed, switches = intervention(m, version, {})
            self.assertEqual(switches, affected)
            self.assertFalse(removed)
            self.assertEqual(list(changed.analysis_week[-2:]), [91, 3])
        self.assertEqual(intervention(m, "S1", {})[1], {EXPOSURE})
        self.assertEqual(list(m.analysis_week), [1, 8, 7, 91, 3])

    def test_only_cross_group_known_early_training_games_excluded(self):
        m = pd.DataFrame(dict(game_id=range(6), season_end=[2022] * 5 + [2024],
                              game_type=list("RRRRPR"), analysis_week=[1, 2, 7, 8, 5, 2],
                              home_abbr=["A"] * 6, away_abbr=["B", "C", "SEA", "C", "C", "C"]))
        self.assertEqual(intervention(m, "S4", {"A": 0, "B": 0, "C": 1})[1], {1})

    def test_structural_fold_is_forward_only(self):
        rng = np.random.default_rng(20261229)
        x = pd.DataFrame(rng.normal(size=(100, len(SIMPLE))), columns=SIMPLE)
        years = pd.Series(np.repeat(np.arange(2020, 2025), 20))
        y = pd.Series([0, 1] * 40)
        p, n = structural(x, years, y, {20})
        self.assertEqual(n, [20, 39, 59, 79])
        changed = y.copy()
        changed.loc[60:] = 1 - y.loc[60:]
        p2, _ = structural(x, years, changed, {20})
        np.testing.assert_array_equal(p.loc[:79], p2.loc[:79])
        self.assertGreater(max(abs(p.loc[80:] - p2.loc[80:])), 0)
        with self.assertRaises(AssertionError):
            structural(x, years, pd.Series([0, 1] * 50), set())

    def test_observation_loss_and_comparison_family(self):
        protocol()
        np.testing.assert_allclose(score(np.array([1, 0]), np.array([.8, .2])), -np.log(.8))
        metrics = ledger("v3_training_sensitivity_metrics")
        self.assertEqual(len(metrics), 21)
        self.assertTrue(all(r["n"] == "1398" for r in metrics))
        values = {(r["version"], r["model"]): float(r["log_loss"]) for r in metrics}
        contrasts = ledger("v3_training_sensitivity_comparisons")
        self.assertEqual(len(contrasts), 36)
        self.assertEqual({(r["version"], r["model"], r["baseline"]) for r in contrasts},
                         {(v, model, b) for v in VERSIONS for model in MODELS
                          for b in (["MarketAnchor"] if v == "HIST" else ["MarketAnchor", model])})
        for r in contrasts:
            observed = values[r["version"], r["model"]] - values["HIST", r["baseline"]]
            self.assertAlmostEqual(float(r["delta"]), observed, places=10)
            self.assertEqual((r["week_clusters"], r["fortnight_clusters"]), ("38", "19"))
            for block in ("week", "fortnight"):
                self.assertGreaterEqual(float(r[block + "_holm"]), float(r[block + "_p"]))
                self.assertLessEqual(float(r[block + "_holm"]), 1.)

    def test_same_date_diagnostic_repeats_s1(self):
        logs = ledger("v3_training_sensitivity_provenance")
        self.assertEqual([r["version"] for r in logs], list(VERSIONS))
        self.assertEqual([int(r["paired_training"]) for r in logs], [3749, 3748, 3749, 3749, 3524])
        checks = ledger("v3_training_sensitivity_controls")
        self.assertEqual(len(checks), 36)
        self.assertEqual(len({r["game_id"] for r in checks}), 9)
        marked = [r for r in checks if int(r["flagged"])]
        self.assertEqual({r["model"] for r in marked}, set(MODELS))
        self.assertEqual({r["forecasts_sha256"] for r in marked}, {logs[1]["forecasts_sha256"]})
        self.assertTrue(all(int(r["game_id"]) == EXPOSURE for r in marked))
