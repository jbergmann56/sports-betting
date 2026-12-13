import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts' / 'research'))
from ncaafb_ml_price_bands import BANDS, evaluate, favorite_observation, price_band, wilson
from ncaafb_spplus_ml import loss


class BandTests(unittest.TestCase):
    def game(self, home=True):
        return {'game_id': '1', 'market_home_p': .7 if home else .3,
                'spplus_home_p': .8 if home else .2, 'home_win': 1 if home else 0,
                'home_american': -300 if home else 250, 'away_american': 250 if home else -300,
                'original_ml_tier': 'Pass', 'kickoff_conflict': False}

    def test_exact_band_edges(self):
        self.assertEqual([price_band(p) for p in (-1000, -999, -300, -299, -150, -149, -100)],
                         [BANDS[i] for i in (0, 1, 1, 2, 2, 3, 3)])

    def test_invalid_price_domain(self):
        for p in (-99, 100, float('nan'), float('inf')):
            with self.assertRaises(ValueError): price_band(p)

    def test_away_canonicalization_preserves_losses(self):
        g = self.game(False); c = favorite_observation(g)
        self.assertEqual(c['favorite_side'], 'AWAY')
        self.assertEqual(c['home_win'], 1)
        self.assertAlmostEqual(c['spplus_home_p'], .8)
        for m in ('spplus', 'market'):
            a, b = loss(g[m + '_home_p'], g['home_win']), loss(c[m + '_home_p'], c['home_win'])
            for k in a: self.assertAlmostEqual(a[k], b[k])

    def test_both_negative_uses_paired_market_role(self):
        g = self.game(False); g.update(home_american=-105, away_american=-115)
        c = favorite_observation(g)
        self.assertEqual(c['favorite_american'], -115)
        self.assertEqual(c['price_band'], BANDS[3])

    def test_balanced_is_explicit(self):
        g = self.game(); g['market_home_p'] = .5
        with self.assertRaisesRegex(ValueError, 'BALANCED_PRICE'): favorite_observation(g)

    def test_wilson_extreme_and_symmetric_counts(self):
        z2 = 1.959963984540054 ** 2
        self.assertAlmostEqual(wilson(1, 1)[0], 1 / (1 + z2))
        self.assertAlmostEqual(wilson(0, 1)[1], 1 - 1 / (1 + z2))
        self.assertAlmostEqual(wilson(2, 4)[0], 1 - wilson(2, 4)[1])
        for a, n in ((0, 0), (-1, 2), (3, 2)):
            with self.assertRaises(ValueError): wilson(a, n)

    def test_reliability_labels_and_empty_bands(self):
        bands, _ = evaluate([self.game()], 100)
        b = bands[1]
        self.assertEqual(b['favorite_wins'], 1)
        self.assertAlmostEqual(b['mean_favorite_probability']['spplus'], .8)
        self.assertAlmostEqual(b['observed_minus_mean_forecast']['spplus'], .2)
        self.assertNotIn('home_wins', b)
        self.assertEqual(bands[0]['status'], 'NO_GAMES')

    def test_order_replay_and_duplicate_rejection(self):
        a, b = self.game(), self.game(False); b['game_id'] = '2'
        self.assertEqual(evaluate([a, b], 100), evaluate([b, a], 100))
        with self.assertRaises(ValueError): evaluate([a, a], 100)
        with self.assertRaises(ValueError): evaluate([], 100)


if __name__ == '__main__': unittest.main()
