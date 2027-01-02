import unittest

from nhl_plan_a_direction_20261220 import parts, paired, shifts, selected, MODELS


class DirectionTests(unittest.TestCase):
    def test_constant_shift(self):
        rows = [(0,.3,.4),(1,.7,.8)]
        d = paired({"a":rows}, ["a"])
        self.assertEqual(d["centered"],0)
        self.assertAlmostEqual(d["brier"],.01)
        self.assertEqual(shifts(rows)["changed_order_or_tie"],0)

    def test_reversal_and_tie(self):
        self.assertEqual(shifts([(1,.3,.6),(0,.5,.4),(0,.5,.5)])["changed_order_or_tie"],3)

    def test_perfect(self):
        d = parts([(1,1),(0,0)])
        self.assertEqual(d["minus_twice_cov"],-.5)
        self.assertEqual(d["variance"],.25)
        self.assertEqual(d["brier"],0)

    def test_conditional(self):
        panel = {("a",g,"OU "+m):(6,(.4,.2,.4),y)
                 for m in MODELS for g,y in enumerate((0,1,2))}
        self.assertEqual(selected(panel,6),[("a",1,.5,.5,.5),("a",0,.5,.5,.5)])
        panel["a",0,"OU "+MODELS[1]] = (6.5,(.4,0,.6),0)
        with self.assertRaises(ValueError):
            selected(panel,6)

    def test_resampled_date_multiplicity(self):
        blocks = {"a":[(1,.5,.6)], "b":[(0,.5,.6)]*2}
        self.assertAlmostEqual(paired(blocks,["a","a","b"])["brier"],.01)
