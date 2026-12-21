"""Regression tests for historical lineage. No forecast is admitted by these checks."""
import os
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

from scripts.research.nfl_phase6_training import check_fit, design, ranking, review


class TrainingReview(unittest.TestCase):
    def setUp(self):
        self.rows = pd.DataFrame(dict(
            game_id=["g", "g"], sign=[1, -1], canonical_anchor=[.45, .45], canonical_y=[1, 1],
            week=[8, 8], feature_cutoff_week=[7, 7], season=[2025, 2025], line=[-3, 3],
            odds=[-500, 400], rel=[-1, 1]))

    def test_context_and_slope(self):
        for market in ("Moneyline", "Spread"):
            self.assertEqual(design(self.rows, market)[0].tolist(), [[1, -1, -1]])
            self.assertEqual(design(self.rows.assign(rel=0), market)[0].tolist(), [[1, -1, 0]])
        self.assertEqual(design(self.rows.assign(odds=[-500, 399]), "Moneyline")[0].tolist(), [[1, 0, 0]])

    def test_late_input_and_duplicates(self):
        for rows in (self.rows.assign(season=2026), self.rows.assign(feature_cutoff_week=8),
                     self.rows.iloc[:1], pd.concat([self.rows, self.rows]), self.rows.assign(line=2),
                     self.rows.assign(canonical_y=[0, 1])):
            with self.assertRaises(ValueError):
                design(rows, "Spread")

    def test_refund_excluded(self):
        self.assertEqual(len(design(self.rows.assign(canonical_y=np.nan), "Spread")[2]), 0)

    def test_prior_seasons_only(self):
        frame = pd.DataFrame(dict(rule=["a"] * 3, season=[2019, 2020, 2021], profit=[1, 2, -5],
                                  growth=[1, 1, 1], growth_delta=[1, 1, 1], games=[4, 4, 4]))
        self.assertEqual(ranking(frame, 2021), ["a"])
        self.assertEqual(ranking(frame, 2022), [])
        with self.assertRaises(ValueError):
            ranking(frame.iloc[1:], 2021)

    def test_changed_parameters(self):
        inputs = np.ones((2, 1)), np.zeros(2), np.array([1, 0])
        exact = dict(train_n=2, beta=[0], covariance=[[1/4.5]])
        check_fit(*inputs, exact)
        for changed in (dict(train_n=3), dict(beta=[.1]), dict(covariance=[[.5]]), dict(beta=[[0]])):
            with self.assertRaises(ValueError):
                check_fit(*inputs, {**exact, **changed})

    def test_private_replay(self):
        if not os.environ.get("GAMBLING_DATA_DIR"):
            self.skipTest("requires private modeldata")
        result = review(os.environ["GAMBLING_DATA_DIR"])
        self.assertFalse(result["prospective_admission"] or result["authority_change"])
        self.assertEqual(result["markets"]["Spread"]["decisive"], 1234)
        self.assertEqual(result["markets"]["Moneyline"]["decisive"], 1271)
        self.assertEqual(result["markets"]["Total"]["selected"], [])
