import unittest
from paired_loss import measure, parts


class PairedLoss(unittest.TestCase):
    def setUp(self):
        self.row = dict(gid=1, day="d", monday="m", fallback=False, home_y=1, away_y=0,
                        home_market=.6, away_market=.4, home_short=.65, away_short=.45)

    def test_complementary(self):
        loss, total, difference = parts(.75, .25, 1, 0)
        self.assertEqual((loss, total, difference), (.0625, 0., .0625))

    def test_sum_error_only(self):
        r = measure([self.row], "short")
        self.assertAlmostEqual(r["sum_component"], .0025)
        self.assertAlmostEqual(r["paired_gap"], .0025)
        self.assertAlmostEqual(r["difference_gap"], 0.)

    def test_opposing_sum_errors_do_not_cancel(self):
        r = measure([self.row, dict(self.row, gid=2, home_short=.55, away_short=.35)], "short")
        self.assertAlmostEqual(r["sum_component"], .0025)
        self.assertEqual(r["games"], 2)

    def test_invalid_pairs(self):
        for rows in ([], [self.row]*2, [dict(self.row, away_market=.41)],
                     [dict(self.row, away_y=1)], [dict(self.row, home_short=float("nan"))]):
            with self.assertRaises(ValueError):
                measure(rows, "short")
