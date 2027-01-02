"""Chronology and missing evidence guards for NHL OU_price reconstruction."""
import unittest
from datetime import timedelta

import numpy as np

from totals_receipt_replay import bands, depth_counts, features, fit, prior_rates, rest_input, utc


class QuoteTimeReplayTests(unittest.TestCase):
    def test_history_fails_closed_on_test_season(self):
        with self.assertRaises(ValueError):
            prior_rates([{"season": 2025}])
        with self.assertRaises(AssertionError):
            fit([], [{"season_end": "2025"}], {})
        with self.assertRaises(AssertionError):
            fit([{"season": 2025}], [], {})

    def test_no_prior_and_utah_inherit_arizona_rates(self):
        game = dict(away_abbr="UTA", home_abbr="NYI", date="2024-10-10")
        clock = dict(team="NYI", previous_game_id="", timing="NO_PRIOR_IN_SEASON", end_minute_utc="")
        self.assertEqual(rest_input(game, "home", [], clock, utc("20241009134022")), (3, True))
        priors = {"ARI": np.array([3., 2.]), "NYI": np.array([2., 4.])}
        self.assertEqual(features(game, priors, (2, 3)), [5., 6., 5, 1, 0, 0])
        with self.assertRaises(KeyError):
            features(game, {"NYI": priors["NYI"]}, (2, 3))

    def test_end_minute_and_previous_schedule_identity(self):
        game = dict(away_abbr="LAK", home_abbr="BUF", date="2024-10-10")
        end = utc("20241005164100")
        clock = dict(team="BUF", previous_game_id="x", end_source_url="source", end_source_sha256="hash",
                     end_minute_utc=end.isoformat())
        history = [dict(away_abbr="BUF", home_abbr="NJD", date="2024-10-05", game_id="x"),
                   dict(away_abbr="BUF", home_abbr="NYI", date="2024-10-11", game_id="y")]
        self.assertEqual(rest_input(game, "home", history, clock, end+timedelta(seconds=59)), (5, False))
        self.assertEqual(rest_input(game, "home", history, clock, end+timedelta(seconds=60)), (5, True))
        with self.assertRaises(AssertionError):
            rest_input(game, "home", history, dict(clock, previous_game_id="y"), end)

    def test_sparse_cell_falls_back_and_fifty_is_inclusive(self):
        key = ("Weeks 1-7", 3, 0)
        errors = {key[:i]: [0]*n for i,n in enumerate((1570, 591, 11, 7))}
        self.assertEqual(depth_counts(errors, key), ([1570, 591, 11, 7], "phase"))
        errors[key[:2]] = [0]*50
        self.assertEqual(depth_counts(errors, key)[1], "phase+forecast_gap_band")
        errors[key] = [0]*51
        with self.assertRaises(ValueError):
            depth_counts(errors, key)

    def test_exact_gap_and_line_cutoffs(self):
        self.assertEqual(bands("Weeks 1-7", 6., 5.5), ("Weeks 1-7", 3, 0))
        self.assertEqual(bands("Weeks 1-7", 6., 6.5), ("Weeks 1-7", 2, 1))
        self.assertEqual(bands("Weeks 1-7", 6.75, 6.75), ("Weeks 1-7", 2, 2))
