import unittest
from datetime import date, timedelta
import math

from common_ml import align, compare, metrics, render


class CommonMLTests(unittest.TestCase):
    def setUp(self):
        self.archive = dict(game_id="1", date="2023-10-10", season_end="2024", game_type="R",
                            home_abbr="A", away_abbr="B", ml_source="SportsbookReview dated multi-book page",
                            ml_snapshot="opening_fallback", ml_direct_selected_book="bet365",
                            ml_direct_observation_id="obs", ml_direct_source_page_sha256="a"*64,
                            ml_direct_selected_snapshot_type="opening", ml_eligible="1", validation_role="development",
                            ml_home="-110", ml_away="-110", home_win="1", home_goals="4", away_goals="1",
                            analysis_week="1", is_postseason="0", srs_input_regime="previous_season",
                            evaluation_status="Forward validation", prediction_fit_through_season="2023",
                            phase="Weeks 1-7", feature_cutoff_exclusive="2023-10-10",
                            home_history_through="", away_history_through="", MarketAnchor_probability=".5",
                            OffsetLinear_probability=".59", SegmentChampion_probability=".61")
        self.day = dict(gid="1", market="ML", year=2024, role="development", push=0, y=1,
                        day=date(2023, 10, 10), week=date(2023, 10, 9), baseline=.5, short=.51, model=.52)

    def test_same_decimal_price_and_original_forecast(self):
        row = align(self.archive, dict(self.archive, ml_home="-110.00"), self.day)
        self.assertEqual((row["Day0_short"], row["OffsetLinear"], row["Market"]), (.51, .59, .5))

    def test_mismatches_stop_the_join(self):
        for change in (dict(ml_home="-111"), dict(ml_away="-112"), dict(away_abbr="C"),
                       dict(ml_direct_selected_book="caesars"), dict(ml_snapshot="closing"),
                       dict(analysis_week="8"), dict(ml_direct_observation_id="other"), dict(home_win="0")):
            with self.assertRaises(AssertionError):
                align(self.archive, dict(self.archive, **change), self.day)
        for change in (dict(year=2025), dict(y=0), dict(market="OU"), dict(baseline=.51)):
            with self.assertRaises(AssertionError):
                align(self.archive, self.archive, dict(self.day, **change))
        with self.assertRaises(AssertionError):
            align(dict(self.archive, prediction_fit_through_season="2024"), self.archive, self.day)

    def examples(self):
        base = align(self.archive, self.archive, self.day)
        return [dict(base, gid=str(i), day=base["day"] + timedelta(weeks=i),
                     week=base["week"] + timedelta(weeks=i), book=str(i%2), fallback=(i==0),
                     phase="Weeks 1-7" if i<4 else "Week 8+ regular", y=int(i != 1)) for i in range(8)]

    def test_one_game_per_pair_and_four_tests(self):
        rows = self.examples()
        with self.assertRaises(AssertionError):
            compare([*rows, rows[0]])
        contrasts, omissions = compare(rows)
        self.assertEqual(len(contrasts), 4)
        self.assertEqual(len(omissions), 4*(8+2+1))
        self.assertAlmostEqual(contrasts[0]["difference"], (7*math.log(.51/.59) + math.log(.49/.41))/8)
        self.assertTrue(all(r["holm_p"] >= r["p_raw"] for r in contrasts))
        self.assertEqual(len(render(rows)["common_ml_phase_checks.csv"].splitlines()), 17)

    def test_zero_variance_and_market_reference(self):
        rows = [dict(r, OffsetLinear=r["Day0_short"]) for r in self.examples()]
        contrasts, _ = compare(rows)
        self.assertFalse(contrasts[0]["estimable"])
        self.assertEqual(contrasts[0]["holm_p"], 1.)
        self.assertEqual(next(metrics(rows, "all"))["versus_market"], 0.)
