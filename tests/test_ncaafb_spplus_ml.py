import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts' / 'research'))
from ncaafb_spplus_ml import loss, probability, paired_market, rounding_bounds, summarize


class MLTests(unittest.TestCase):
    def games(self):
        return [{'game_id': str(i), 'home_win': y, 'spplus_home_p': p, 'market_home_p': q}
                for i, (y, p, q) in enumerate([(1, .8, .6), (0, .2, .4)])]

    def test_shared_odds_and_normalization(self):
        p, overround = paired_market(-150, 130)
        self.assertAlmostEqual(p, .6 / (.6 + 100 / 230))
        self.assertAlmostEqual(overround, .6 + 100 / 230 - 1)
        self.assertEqual(paired_market(-110, -110)[0], .5)

    def test_missing_and_invalid_prices(self):
        for h in (None, '', 0, 90, float('nan'), float('inf')):
            with self.assertRaises(ValueError): paired_market(h, -110)

    def test_hand_calculated_binary_losses(self):
        x = loss(.8, 1)
        self.assertAlmostEqual(x['brier'], .04)
        self.assertAlmostEqual(x['log_loss'], -math.log(.8))
        for k in x: self.assertAlmostEqual(loss(.8, 1)[k], loss(.2, 0)[k])

    def test_endpoints_raw_and_clipped(self):
        self.assertEqual(loss(1, 1, None)['log_loss'], 0)
        self.assertIsNone(loss(1, 0, None)['log_loss'])
        self.assertAlmostEqual(loss(1, 0)['log_loss'], -math.log(1e-12))
        self.assertEqual(loss(1, 0)['brier'], 1)
        g = self.games(); g[0]['spplus_home_p'] = 0
        r = summarize(g, 100)
        self.assertEqual(r['spplus_raw_log_loss_status'], 'POSITIVE_INFINITY_ENDPOINT_MISS')
        self.assertIsNone(r['spplus_raw_log_loss'])

    def test_rounding_bounds_and_endpoint(self):
        b = rounding_bounds(.8, 1)
        self.assertAlmostEqual(b['brier'][0], (1 - .805) ** 2)
        self.assertAlmostEqual(b['brier'][1], (1 - .795) ** 2)
        b = rounding_bounds(1, 1)
        self.assertEqual(b['brier'][0], 0)
        self.assertAlmostEqual(b['brier'][1], .005 ** 2)

    def test_complementary_side_invariance(self):
        for p in (.01, .2, .75, 1):
            for y in (0, 1):
                a, b = loss(p, y), loss(1 - p, 1 - y)
                for k in a: self.assertAlmostEqual(a[k], b[k])

    def test_paired_metrics_and_deterministic_order(self):
        r = summarize(self.games(), 100)
        self.assertEqual(r, summarize(self.games()[::-1], 100))
        self.assertAlmostEqual(r['metrics']['spplus']['brier'], .04)
        self.assertAlmostEqual(r['paired']['brier']['mean_spplus_minus_market'], -.12)
        for x in r['paired']['brier']['paired_percentile95']: self.assertAlmostEqual(x, -.12)

    def test_invalid_inputs(self):
        for p in (-.1, 1.1, 'nan', 'inf'):
            with self.assertRaises(ValueError): probability(p)
        for y in (True, 2, .5):
            with self.assertRaises(ValueError): loss(.5, y)
        for c in (0, .5, float('nan')):
            with self.assertRaises(ValueError): loss(.5, 1, c)
        with self.assertRaises(ValueError): summarize([], 100)
        with self.assertRaises(ValueError): summarize(self.games(), 99)
        with self.assertRaises(ValueError): summarize(self.games() * 2, 100)


if __name__ == '__main__': unittest.main()
