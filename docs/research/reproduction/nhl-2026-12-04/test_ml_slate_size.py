import unittest

from ml_slate_size import decompose, exact_sizes, prepare


class SlateSize(unittest.TestCase):
    def test_full_coverage(self):
        r = decompose([.3, -.1], [1, 3], [1, 3])
        self.assertAlmostEqual(r["date_score"], .1)
        self.assertAlmostEqual(r["game_score"], 0)
        self.assertAlmostEqual(r["slate_contribution"], -.1)
        self.assertEqual(r["missing_contribution"], 0)

    def test_identical_slate_sizes(self):
        r = decompose([.3, -.1], [1, 3], [4, 4])
        self.assertEqual(r["slate_contribution"], 0)
        self.assertAlmostEqual(r["missing_contribution"], -.1)

    def test_effects_cancel(self):
        r = decompose([.4, .2], [2, 2], [4, 2])
        self.assertAlmostEqual(r["slate_contribution"], .05)
        self.assertAlmostEqual(r["missing_contribution"], -.05)
        self.assertEqual(r["change"], 0)

    def test_invalid(self):
        for args in (([], [], []), ([1], [0], [1]), ([1], [2], [1]), ([.2], [1], [17]),
                     ([float("nan")], [1], [1]), ([.2], [1], [])):
            with self.assertRaises(AssertionError):
                decompose(*args)

    def test_exact_sizes(self):
        days = [dict(size=5, n=2, anchor_bias=.1, brier_gap=.02, log_loss_gap=.04)]
        rows = exact_sizes(days)
        self.assertEqual(len(rows), 16)
        self.assertEqual(rows[4]["missing"], 3)
        self.assertEqual(rows[4]["anchor_bias_game_score"], .1)
        self.assertEqual(rows[1]["anchor_bias_game_score"], "")

    def test_days_must_match(self):
        x = dict(season="y", date="d", week="w", n=2, anchor_bias=0, anchor_brier=0,
                 rate_brier=0, anchor_log_loss=0, rate_log_loss=0)
        rows = [dict(x, sample=k) for k in ("full", "covered_dates", "verified")]
        self.assertEqual(prepare(rows)["y","verified"]["d"]["size"], 2)
        for bad in (rows[:-1], rows*2, rows[:-1]+[dict(rows[-1], week="other")]):
            with self.assertRaises(AssertionError):
                prepare(bad)
