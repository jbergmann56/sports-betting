import hashlib
import math
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts' / 'research'))
from ncaafb_paired_margin import checked_bytes, number, quantile, summarize, unique


class MarginTests(unittest.TestCase):
    def games(self):
        return [{'game_id': str(i), 'actual_away_margin': actual,
                 'predictions_away_margin': {'spplus': sp, 'market': market, 'shadow': shadow}}
                for i, (actual, sp, market, shadow) in enumerate([(3, 3, 1, 2), (-7, -7, -3, -5)])]

    def test_hand_computed_metrics(self):
        r = summarize(self.games(), 100)
        self.assertEqual(r['metrics']['spplus']['mae_points'], 0)
        self.assertEqual(r['metrics']['market']['mae_points'], 3)
        self.assertAlmostEqual(r['metrics']['market']['rmse_points'], math.sqrt(10))
        self.assertEqual(r['metrics']['market']['mean_error_points'], 1)

    def test_paired_difference_direction(self):
        r = summarize(self.games(), 100)['paired']['spplus_minus_market']
        self.assertEqual(r['mae_difference_points'], -3)
        self.assertEqual(r['a_lower_absolute_error_games'], 2)
        self.assertTrue(-4 <= r['mae_percentile95_points'][0] <= r['mae_percentile95_points'][1] <= -2)

    def test_identical_models_have_zero_difference(self):
        g = self.games()
        for r in g: r['predictions_away_margin']['shadow'] = r['predictions_away_margin']['market']
        r = summarize(g, 100)['paired']['shadow_minus_market']
        self.assertEqual(r['mae_percentile95_points'], [0, 0])
        self.assertEqual(r['rmse_percentile95_points'], [0, 0])

    def test_seed_and_row_order_replay(self):
        self.assertEqual(summarize(self.games(), 100), summarize(self.games()[::-1], 100))

    def test_hash_rejects_changed_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'data'; p.write_bytes(b'original')
            h = hashlib.sha256(b'original').hexdigest()
            self.assertEqual(checked_bytes(p, h), b'original')
            p.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'SOURCE_HASH_MISMATCH'): checked_bytes(p, h)

    def test_invalid_and_duplicate_cohorts(self):
        with self.assertRaises(ValueError): summarize([], 100)
        with self.assertRaises(ValueError): summarize(self.games(), 99)
        with self.assertRaises(ValueError): summarize(self.games() * 2, 100)
        with self.assertRaises(ValueError): unique([{}], 'game_id')

    def test_nonfinite_rejected(self):
        for value in ['nan', 'inf', '-inf']:
            with self.assertRaisesRegex(ValueError, 'NONFINITE_MARGIN'): number(value)

    def test_percentile_interpolation(self):
        self.assertEqual(quantile([4, 0, 2], .25), 1)


if __name__ == '__main__': unittest.main()
