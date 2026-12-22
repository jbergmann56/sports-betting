"""Regression tests for historical lineage. No forecast is admitted by these checks."""
import os
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

from scripts.research.nfl_phase6_champion import (
    early_labels, early_selection, moneyline_inputs, phase_residual, pooled_mean, posterior,
    verify_early_selection,
)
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

    def test_mixing_integral(self):
        data = {"k": 100, "n": 3, "wins": 1, "groups": {
            "W1-7": {"n": 2, "wins": 1}, "W8+": {"n": 1, "wins": 0}}}
        # One win and one loss in one group, one loss in the other.
        # The posterior is proportional to a Beta(1.5, 2.5) density.
        self.assertAlmostEqual(pooled_mean(data), 1.5 / 4)
        with self.assertRaisesRegex(ValueError, "group counts"):
            pooled_mean(dict(data, n=4))
        grid = dict(data, mu_nodes=[.5] * 240, mu_weights=[1/240] * 240)
        with self.assertRaisesRegex(ValueError, "posterior mismatch"):
            posterior(grid)
        with self.assertRaisesRegex(ValueError, "grid"):
            posterior(dict(grid, mu_weights=[0] * 240))

    def test_linked_labels(self):
        keys = dict(game_id=["x"], season=[2022], week=[3])
        rows = pd.DataFrame(dict(**keys, market=["Spread"], selection=["A"], result=["P"], y=[np.nan]))
        schedule = pd.DataFrame(dict(**keys, home_team=["H"], away_team=["A"], home_score=[21],
                                     away_score=[18], spread_line=[3], game_type=["REG"]))
        self.assertEqual(len(early_labels(rows, schedule)), 1)
        for bad in (schedule.assign(week=4), schedule.assign(home_score=22), schedule.assign(game_id="other")):
            with self.assertRaises(ValueError):
                early_labels(rows, bad)
        with self.assertRaises(ValueError):
            early_labels(pd.concat([rows, rows]), schedule)

    def test_early_selection_boundaries_and_prior_season_only(self):
        # Equal teams, 20 points per game. OAK in the prior season becomes LV.
        rows = pd.DataFrame(dict(
            game_id=["old", "g", "next"], season=[2019, 2020, 2020], week=[17, 1, 8],
            away_team=["OAK", "LV", "LV"], home_team=["B"]*3,
            away_score=[20, 14, 60], home_score=[20, 31, 0],
            spread_line=[0., -4., 4.], total_line=[40, 44, 44],
            away_moneyline=[100, 250, 250], home_moneyline=[100, -300, -300],
            home_spread_odds=[-110]*3, away_spread_odds=[-110]*3, under_odds=[-105]*3))
        expected = {("g", "Spread"): ("B", -110), ("g", "Total"): ("Under", -105),
                    ("g", "Moneyline"): ("LV", 250)}
        self.assertEqual(early_selection(rows, 2020), expected)
        rows.loc[1:, "home_score"] = 0
        self.assertEqual(early_selection(rows, 2020), expected)
        rows.loc[1, ["spread_line", "total_line", "away_moneyline"]] = [-5.5, 52, 400]
        self.assertEqual(early_selection(rows, 2020), {})
        rows.loc[1, ["spread_line", "away_moneyline"]] = [-3.5, 250]
        self.assertEqual(early_selection(rows, 2020), {("g", "Spread"): ("B", -110)})
        rows.loc[1, ["spread_line", "total_line", "home_moneyline", "away_moneyline"]] = [7.5, 43, 399, -450]
        self.assertEqual(early_selection(rows, 2020), {
            ("g", "Spread"): ("LV", -110), ("g", "Moneyline"): ("B", 399)})
        with self.assertRaises(ValueError):
            early_selection(rows.assign(home_score=np.nan), 2020)
        with self.assertRaises(ValueError):
            early_selection(pd.concat([rows, rows.iloc[[0]]]), 2020)

    def test_early_inventory_is_exact(self):
        records = pd.DataFrame(dict(game_id=["g"], market=["Spread"], selection=["A"], odds=[-110]))
        expected = {("g", "Spread"): ("A", -110)}
        verify_early_selection(records, expected)
        for bad in (records.iloc[:0], pd.concat([records, records]), records.assign(odds=-105),
                    records.assign(selection="B"), records.assign(game_id="extra")):
            with self.assertRaises(ValueError):
                verify_early_selection(bad, expected)

    def test_moneyline_receipt_fields(self):
        keys = dict(game_id=["game"], week=[8], season=[2020])
        sample = pd.DataFrame(dict(**keys, selection=["A"], odds=[300], anchor=[5/21], y=[1]))
        schedule = pd.DataFrame(dict(**keys, game_type=["REG"], away_team=["A"], home_team=["B"],
                                     away_score=[21], home_score=[17], away_moneyline=[300], home_moneyline=[-400]))
        p, y = moneyline_inputs(sample, schedule, "anchor")
        self.assertAlmostEqual(p[0], 5/21)
        self.assertEqual(y[0], 1)
        for bad in (schedule.assign(home_moneyline=-410), schedule.assign(away_moneyline=301),
                    schedule.assign(home_score=21), schedule.assign(home_score=24), schedule.assign(week=7)):
            with self.assertRaises(ValueError):
                moneyline_inputs(sample, bad, "anchor")

    def test_score_equations_by_finite_difference(self):
        m = dict(method="ML market offset by season", alpha=.5, phase_contrast=.25)
        p, y = np.array([.2, .24, .25]), np.array([0, 1, 0])
        signs = np.array([1, -1, -1])

        def loss(a, b):
            eta = np.log(p/(1-p)) + a + b*signs
            return (np.logaddexp(0, eta) - y*eta).sum() + .5*((a/1.5)**2 + b*b)

        h = 1e-5
        da = (loss(.5+h, .25)-loss(.5-h, .25))/(2*h)
        db = (loss(.5, .25+h)-loss(.5, .25-h))/(2*h)
        for sign in (1, -1):
            subset = signs == sign
            got = phase_residual(m, p[subset], y[subset], sign)
            self.assertAlmostEqual(got["residual"], (da + sign*db)/2, places=8)

    def test_private_replay(self):
        if not os.environ.get("GAMBLING_DATA_DIR"):
            self.skipTest("requires private modeldata")
        result = review(os.environ["GAMBLING_DATA_DIR"])
        self.assertFalse(result["prospective_admission"] or result["authority_change"])
        self.assertEqual(result["markets"]["Spread"]["decisive"], 1234)
        self.assertEqual(result["markets"]["Moneyline"]["decisive"], 1271)
        self.assertEqual(result["markets"]["Total"]["selected"], [])

        champion = result["champion"]
        self.assertFalse(champion["training_membership_verified"])
        self.assertEqual(champion["checked_early"], 293)
        self.assertEqual({m: r["difference"] for m, r in champion["markets"].items()},
                         {"Spread": [1, 0], "Total": [2, 0], "Moneyline": [2, 1]})
        for name, expected in (("Spread", .5253069614), ("Total", .5142488059)):
            self.assertAlmostEqual(champion["markets"][name]["updated_pooling"]["means"]["W8+"], expected)

        ml = champion["markets"]["Moneyline"]
        self.assertAlmostEqual(ml["historical_early"]["residual"], -.210998922)
        for field in ("historical_late", "updated_late"):
            self.assertLess(abs(ml[field]["residual"]), 1e-5)
        self.assertGreater(ml["historical_late"]["minimum"], .23)
        self.assertLess(ml["historical_late"]["maximum"], .33)
