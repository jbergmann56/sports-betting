import math
import unittest

from margin_parts import MARKET, MODELS, ROLES, compare, compute, reconcile, split


def fixture():
    return [dict(game=(s,i),season=s,week=(s,i//2),block=(s,i//2),response=(s,i//2),
                 capture_day=(s,i//2),cell=i%3,market_fair=("valid",(.2,.5,.3,0)),
                 **{k:("valid",(.4,.4,.2,0)) for k in MODELS})
            for s in ROLES for i in range(5)]


class MarginPartsTests(unittest.TestCase):
    def test_binary_and_margin(self):
        for cell,proportion in ((1,2/3),(2,1/3)):
            a,b,joint = split((.4,.4,.2),cell)
            self.assertAlmostEqual(a,-math.log(.6))
            self.assertAlmostEqual(b,-math.log(proportion))
            self.assertAlmostEqual(a+b,joint)

    def test_loss_no_conditional_term(self):
        self.assertEqual(split((1,0,0),0),(0,0,0))
        group = fixture()[:1]
        r = compare(group,"prior")
        self.assertIsNone(r["given_win_delta"])
        self.assertEqual(r["margin_delta"],0)
        self.assertAlmostEqual(r["joint_delta"],-math.log(2))

    def test_no_imputation(self):
        with self.assertRaises(AssertionError):
            split((1,0,0),1)
        with self.assertRaises(AssertionError):
            split((.3,.4,.4),0)
        g = fixture()
        g[0][MARKET] = ("inverted",None)
        with self.assertRaises(AssertionError):
            compute(g)

    def test_denominators(self):
        r = compare(fixture()[:3],"anchor")
        self.assertEqual((r["n"],r["home_wins"],r["one"],r["multi"]),(3,2,1,1))
        self.assertAlmostEqual(r["model_given_win"],-math.log(2/9)/2)
        self.assertAlmostEqual(r["margin_delta"],2*r["given_win_delta"]/3)
        self.assertAlmostEqual(r["joint_delta"],r["winner_delta"]+r["margin_delta"])

    def test_linked_cuts(self):
        rows,cuts = compute(fixture())
        self.assertEqual((len(rows),len(cuts)),(6,18))
        self.assertEqual([r["removed"] for r in cuts[:3]],[2,2,1])
        self.assertEqual([r["home_wins"] for r in cuts[:3]],[2,2,2])

    def test_locked_targets(self):
        rows,_ = compute(fixture())
        refs = [dict(r,metric="log",delta=r["joint_delta"],model_mean=r["model_joint"],
                     market_mean=r["market_joint"]) for r in rows]
        reconcile(rows,refs)
        for field in ("delta","model_mean","market_mean","n","blocks"):
            with self.assertRaises(AssertionError):
                reconcile(rows,[dict(refs[0],**{field:77})]+refs[1:])

    def test_all_wins_omitted(self):
        games = [dict(g,cell=int(g["game"][1]==0)) for g in fixture()]
        rows,cuts = compute(games)
        self.assertTrue(all(r["given_win_delta_undefined"]==1 for r in rows))
        self.assertIsNone(cuts[0]["given_win_delta"])
        self.assertEqual(cuts[0]["margin_delta"],0)
