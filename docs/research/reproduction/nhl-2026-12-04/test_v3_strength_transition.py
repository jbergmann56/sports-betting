"""Historical NHL strength transition tests, including clocks and separate seasons."""
import unittest
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

from v3_strength_transition import (MODELS, before_quote, compare, decompose, influence,
                                    protocol, weighting)


class StrengthTests(unittest.TestCase):
    def test_protocol_and_clock_pins(self):
        protocol()

    def example(self):
        games = pd.DataFrame(dict(date=["2022-10-01", "2022-10-08", "2022-11-19",
                                       "2022-12-09", "2023-10-10", "2023-10-11"],
                                  season_end=[2023]*4 + [2024]*2, game_type=list("RRRRRP"),
                                  home_prior_season_srs=[1, 1, 1, 1, np.nan, 0],
                                  away_prior_season_srs=0, home_pregame_srs=8,
                                  away_pregame_srs=0))
        x = pd.DataFrame(dict(early=[1, 1, 0, 0, 1, 0], home_strength=[1, 1, 8, 8, 0, 8],
                              away_strength=0, form_net_diff=3))
        x["strength_diff"] = x.home_strength
        return games, x

    def test_ramp_elapsed_days_reset_postseason_and_missing_prior(self):
        games, x = self.example()
        old = x.copy()
        hist, _ = weighting(games, x, "HIST")
        out, w = weighting(games, x, "R49")
        np.testing.assert_allclose(w, [0, 1/7, 1, 1, 0, 1])
        np.testing.assert_allclose(out.strength_diff, [1, 2, 8, 8, 0, 8])
        np.testing.assert_allclose(hist, old)
        pd.testing.assert_frame_equal(old, x)
        for name in ("early", "form_net_diff"):
            pd.testing.assert_series_equal(out[name], old[name])

    def test_immediate_uses_regularized_input_and_rejects_null_current(self):
        games, x = self.example()
        result, w = weighting(games, x, "R5")
        np.testing.assert_allclose(result.strength_diff, 8)
        self.assertTrue((w == 1).all())
        games.loc[3, "home_pregame_srs"] = np.nan
        with self.assertRaises(AssertionError):
            weighting(games, x, "R5")
        with self.assertRaises(ValueError):
            weighting(games, x, "other")

    def test_end_minute_must_have_elapsed(self):
        stamp = datetime(2024, 1, 1, 23, 59, tzinfo=timezone.utc)
        self.assertFalse(before_quote(stamp, stamp + timedelta(seconds=59)))
        self.assertTrue(before_quote(stamp, stamp + timedelta(minutes=1)))

    def test_schedule_propagation_with_disconnected_game(self):
        def game(k, home, away):
            return dict(game_id=k, home_abbr=home, away_abbr=away)
        target = game("target", "A", "B")
        history = [game("one", "A", "C"), game("two", "D", "E")]
        self.assertEqual(influence(target, history, ["two"]), ([], 0.))
        self.assertAlmostEqual(influence(target, history, ["one"])[1], 1/7)
        history.append(game("bridge", "C", "D"))
        linked, coefficient = influence(target, history, ["two"])
        self.assertEqual(linked, ["two"])
        self.assertGreater(coefficient, 0.)
        with self.assertRaises(AssertionError):
            influence(target, history, ["absent"])

    def test_family_membership_and_sequential_deltas(self):
        n = 1398
        rng = np.random.default_rng(42)
        test = pd.DataFrame(dict(game_type="R", season_end=2024, home_win=rng.integers(0, 2, n),
                                 analysis_week=np.where(np.arange(n) < 326, 7, 8),
                                 date=pd.date_range("2023-10-10", periods=n, freq="4h").strftime("%Y-%m-%d")))
        test.index = np.arange(3000, 3000+n)
        paths = {k: pd.DataFrame({m: rng.uniform(.3, .7, n) for m in MODELS}, index=test.index)
                 for k in ("HIST", "R5", "R49")}
        metrics, tests = compare(test, np.full(n, .55), paths)
        self.assertEqual((len(metrics), len(tests)), (14, 16))
        for row in tests:
            self.assertGreaterEqual(row["week_holm"], row["week_p"])
        pieces = decompose(test, paths, {"R5": paths["HIST"]})
        for model in MODELS:
            rows = [r for r in pieces if r["model"] == model]
            self.assertTrue(all(r["input_delta"] == 0 for r in rows))
            value = next(r["delta"] for r in tests if r["window"] == "season" and
                         r["version"] == "R5" and r["model"] == r["baseline"] == model)
            self.assertAlmostEqual(sum(r["contribution"] for r in rows), value)
        with self.assertRaises(AssertionError):
            compare(test.assign(season_end=2025), np.full(n, .55), paths)
