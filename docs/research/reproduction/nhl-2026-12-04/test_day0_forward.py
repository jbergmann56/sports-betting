import unittest
from datetime import date
from math import log

import numpy as np
from scipy.special import expit

from day0_forward import calibration, check_prediction, clustered, diagnostic, fold, label, score


class Day0ForwardTests(unittest.TestCase):
    def test_uses_earlier_seasons_and_only_decisive_residuals(self):
        a = dict(year="2021", date="2021-01-02", outcome="1", p_market=".4", push="0")
        b = dict(a, year="2022", date="2022-02-01", push="1", outcome="0")
        c = dict(a, year="2023", date="2023-01-01", outcome="0")
        future = dict(a, year="2024", date="2024-01-01")
        self.assertEqual(fold([future, a, c, b], 2023), (1, .6, .6/201, .5, [c]))
        self.assertEqual(fold([c], 2023), (0, 0, 0, 0, [c]))
        with self.assertRaises(AssertionError):
            fold([dict(a, date=c["date"]), c], 2023)

    def test_prices_match_and_rounding_is_exact(self):
        r = dict(game_id="1", market="OU", side="over", p_market=".5", odds="-110")
        pred = dict(r, model_p_win=".48", model_p_loss=".32", model_p_push=".2", calibration_offset=".1")
        check_prediction(r, pred, .1, .2)
        for change in (dict(odds="-111"), dict(model_p_win=".4800001"), dict(calibration_offset=".100001")):
            with self.assertRaises(AssertionError):
                check_prediction(r, dict(pred, **change), .1, .2)

    def test_official_score_orientation(self):
        row = dict(pl_away="1.5", total_line="7")
        self.assertEqual(label("ML", "home", 4, 3, row), (1, 0))
        self.assertEqual(label("PL", "home", 4, 3, row), (0, 0))
        self.assertEqual(label("PL", "away", 4, 3, row), (1, 0))
        self.assertEqual(label("OU", "over", 4, 3, row), (0, 1))
        self.assertEqual(label("OU", "under", 4, 3, dict(row, total_line="7.5")), (1, 0))

    def test_paired_blocks_weight_games(self):
        out = clustered(np.array([1., 1., -2.]), [1, 1, 2])
        self.assertAlmostEqual(out["high"], 12.706204736 * 4/3, places=6)
        self.assertEqual((out["omit_min"], out["omit_max"]), (-2, 1))
        self.assertEqual(clustered(np.array([1., 2.]), [4, 4]), {})
        self.assertNotIn("p_raw", clustered(np.zeros(2), [1, 2]))

    def test_separation_and_known_logistic_calibration(self):
        y = np.array([0, 0, 1, 1])
        self.assertEqual(calibration(y, np.array([.1, .2, .2, .3])), (None, None))
        p = expit(np.repeat([-1., 1.], 4))
        a, b = calibration(np.array([0, 0, 0, 1, 1, 1, 1, 0]), p)
        self.assertAlmostEqual(a, 0.)
        self.assertAlmostEqual(b, log(3))

    def test_ineligible_push_stays_out_of_directional_loss(self):
        r = dict(day=date(2024, 3, 2), week=date(2024, 2, 26), model=.75, baseline=.5,
                 push_p=.1, line=6.5, gap=0., push=0, y=1)
        rows = [r, dict(r, line=6., push=1, model=.1, y=0)]
        stats = score(rows, "OU", 2024, "all")
        self.assertEqual((stats["games"], stats["decisive"], stats["weeks"]), (2, 1, 1))
        self.assertAlmostEqual(stats["difference"], -log(.75/.5))
        self.assertAlmostEqual(stats["model_brier"], .0625)
        audit = diagnostic(rows, "OU", 2024)
        self.assertEqual((audit["half_positive"], audit["whole_actual"]), (1, 1))
        self.assertNotIn("difference", score([], "PL", 2024, "all"))
