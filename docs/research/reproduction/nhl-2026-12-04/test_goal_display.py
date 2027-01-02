import unittest
from decimal import Decimal as D

import goal_display as g


class DisplayTests(unittest.TestCase):
    def sample(self,rows):
        return [dict(day=d,visible=v,value=D(x)) for d,v,x in rows]

    def test_zero_disagreement(self):
        z = g.decompose(self.sample([("a",1,0),("b",0,0)]),"value")
        self.assertEqual(z["within_date"],D(0))
        self.assertEqual(z["date_mix"],D(0))

    def test_no_hidden(self):
        z = g.decompose(self.sample([("a",1,1),("a",1,0)]),"value")
        self.assertEqual(z["full"],D(".5"))
        self.assertIsNone(z["embedded"])
        self.assertEqual(z["change"],D(0))

    def test_no_display(self):
        z = g.decompose(self.sample([("a",0,7)]),"value")
        self.assertEqual(z["full"],7)
        for k in ("visible","change","date_mix","within_date"):
            self.assertIsNone(z[k])

    def test_composition(self):
        z = g.decompose(self.sample([("a",1,1),("a",0,1),("b",1,4)]),"value")
        self.assertEqual(z["date_mix"],D(".5"))
        self.assertEqual(z["within_date"],0)

    def test_within(self):
        z = g.decompose(self.sample([("a",1,1),("a",0,3),("b",1,5),("b",0,7)]),"value")
        self.assertEqual(z["date_mix"],0)
        self.assertEqual(z["within_date"],-1)

    def test_both(self):
        z = g.decompose(self.sample([("a",1,0),("a",0,2),("b",1,5)]),"value")
        self.assertAlmostEqual(float(z["date_mix"]),2/3)
        self.assertEqual(z["within_date"],D("-.5"))

    def test_signed_differences(self):
        r = dict(p_win=D(".42"),m_display=D(".54"),p_total=D("6.20"),m_total=D("6.01"),
                 p_home=D("3.00"),p_away=D("3.20"),m_home=D("3.10"),m_away=D("2.91"))
        d = g.gaps(r)
        self.assertEqual(d["total"],D(".19"))
        self.assertEqual(d["margin"],D("-.39"))
        self.assertEqual((d["home_pp"],d["disagree"]),(-12,1))
        with self.assertRaises(AssertionError):
            g.gaps(dict(r,p_win=D(".5")))
