import unittest
from nhl_plan_a_vintage_20261220 import contrast, summary


class TestNormalization(unittest.TestCase):
    def test_half_line(self):
        self.assertEqual(contrast((.25,0,.75),(.5,0,.5)),(.25,0,.25))

    def test_reversal(self):
        x = contrast((.5,0,.5),(.45,.25,.3))
        self.assertAlmostEqual(x[0],-.05)
        self.assertAlmostEqual(x[1],.15)
        self.assertAlmostEqual(x[2],.10)
        self.assertEqual(summary([x])["reversed_sign"],1)

    def test_only_mass_changes(self):
        self.assertAlmostEqual(contrast((.5,0,.5),(.4,.2,.4))[2],0)

    def test_undefined(self):
        with self.assertRaises(ValueError):
            contrast((0,1,0),(.5,0,.5))

    def test_bad_sum(self):
        with self.assertRaises(ValueError):
            contrast((.5,.2,.4),(.5,0,.5))
