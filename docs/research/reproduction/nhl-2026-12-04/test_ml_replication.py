import unittest
from datetime import date, timedelta

import numpy as np
from scipy.stats import t

from ml_replication import PHASES, analysis, describe, infer, phase


class ReplicationTests(unittest.TestCase):
    def test_locked_season_and_boundary(self):
        g = dict(season_end="2025", prediction_fit_through_season="2024", evaluation_status="Frozen final test",
                 game_type="R", validation_role="holdout_2025", is_postseason="0", feature_cutoff_exclusive="2024-11-18",
                 date="2024-11-18", away_history_through="2024-11-15", home_history_through="2024-11-16",
                 analysis_week="7", phase=PHASES[1], srs_input_regime="previous_season")
        self.assertEqual(phase(g), PHASES[1])
        self.assertEqual(phase(dict(g, analysis_week="8", phase=PHASES[2],
                                    srs_input_regime="current_season_pregame")), PHASES[2])
        for bad in (dict(analysis_week="8"), dict(prediction_fit_through_season="2025"),
                    dict(away_history_through=g["date"]), dict(game_type="P"),
                    dict(validation_role="development"), dict(evaluation_status="Forward validation")):
            with self.assertRaises(AssertionError):
                phase(dict(g, **bad))

    def test_shared_week_is_summed_before_squaring(self):
        early = np.array([True, True, False, False])
        summary, stats = infer(np.array([1., 3., -3., -1.]), early, [1, 2, 2, 3])
        # Signed influences by week are +.5, -1, +.5. SE is 1.5.
        self.assertTrue(summary["pattern"])
        self.assertEqual((summary["change"], summary["season"]), (-4, 0))
        self.assertEqual(summary["shared_weeks"], 1)
        self.assertTrue(summary["early_fragile"] and summary["later_fragile"])
        self.assertAlmostEqual(stats["change"]["high"], -4 + 1.5*t.ppf(.975, 2))

    def test_decreasing_difference_alone_does_not_replicate(self):
        early = np.array([True, False, False])
        for values in ([2., 1., 1.], [-1., -2., -2.], [0., -1., -1.], [2., 0., 0.]):
            self.assertFalse(describe(np.array(values), early)["pattern"])
        with self.assertRaises(AssertionError):
            describe(np.ones(3), np.ones(3, dtype=bool))

    def test_paired_holm_family_and_no_variation(self):
        rows = []
        for i in range(8):
            week = date(2024, 10, 7) + timedelta(weeks=i)
            rows.append(dict(gid=str(i), y=int(i%3 == 0), week=week, phase=PHASES[1+i//4], book=str(i%2),
                             fallback=(i==0), Market=.5, OffsetLinear=.55, SegmentChampion=.48,
                             Day0_short=.55, Day0_expanded=.52))
        tests, estimates, omissions = analysis(rows)
        self.assertEqual((len(tests), len(estimates), len(omissions)), (8, 4, 44))
        self.assertEqual(sum(not r["estimable"] for r in tests), 2)
        self.assertTrue(all(r["p_holm"] >= (r["p_raw"] if r["estimable"] else 1.) for r in tests))
        with self.assertRaises(AssertionError):
            analysis(rows + rows[:1])
