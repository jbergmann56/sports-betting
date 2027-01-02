import unittest

from historical_covariance import combine, components, contrast


class CovarianceTests(unittest.TestCase):
    def test_positive_alignment(self):
        r = components([(.25, 0), (.75, 1)])
        self.assertEqual((r["forecast_var"], r["outcome_var"], r["covariance"]), (.0625, .25, .125))
        self.assertEqual(r["within"], .0625)

    def test_reverse_alignment(self):
        a = components([(.25, 1), (.75, 0)])
        b = components([(.25, 0), (.75, 1)])
        r = contrast(a, b)
        self.assertEqual(r["forecast_var_vs_day0"], 0)
        self.assertEqual(r["minus_twice_cov_vs_day0"], .5)
        self.assertEqual(r["within_vs_day0"], .5)

    def test_no_variation_in_outcomes(self):
        r = components([(.25, 1), (.75, 1)])
        self.assertEqual((r["covariance"], r["within"]), (0, .0625))

    def test_invalid(self):
        for bad in ([], [(.5, .5)], [(0, 0)], [(1.1, 1)]):
            with self.assertRaises(ValueError):
                components(bad)

    def test_different_outcome_mix(self):
        with self.assertRaises(ValueError):
            contrast(components([(.5, 0), (.5, 1)]), components([(.5, 0)]))

    def test_average_after_centering_by_date(self):
        days = [(1, components([(.1, 0)])), (2, components([(.25, 0), (.75, 1)]))]
        self.assertEqual(combine(days, "game")["covariance"], .25/3)
        self.assertEqual(combine(days, "date")["covariance"], .0625)
        self.assertEqual(combine(days, "date")["forecast_var"], .03125)
