import unittest
from nhl_plan_a_close_20261220 import decompose


class AttributionTests(unittest.TestCase):
    def setUp(self):
        self.a = (.45,.10,.45)
        self.b = (.48,.20,.32)

    def test_known(self):
        raw,push,side = decompose(self.a,self.b,0)["over"]
        self.assertAlmostEqual(raw,.03)
        self.assertAlmostEqual(push,-.055)
        self.assertAlmostEqual(side,.085)

    def test_push_only(self):
        for terms in decompose(self.a,(.4,.2,.4),0).values():
            self.assertAlmostEqual(terms[2],0)

    def test_side_only(self):
        for terms in decompose(self.a,(.55,.10,.35),2).values():
            self.assertAlmostEqual(terms[1],0)

    def test_push_log_independent_of_direction(self):
        self.assertAlmostEqual(decompose(self.a,self.b,1)["log_loss"][2],0)

    def test_reverse(self):
        for y in range(3):
            for k,r in decompose(self.a,self.b,y).items():
                for x,z in zip(r,decompose(self.b,self.a,y)[k]):
                    self.assertAlmostEqual(x,-z)

    def test_reject(self):
        for p in ((0,1,0),(.5,.5,.1),(.3,.2,float("nan"))):
            with self.assertRaises(ValueError):
                decompose(p,self.b,0)
