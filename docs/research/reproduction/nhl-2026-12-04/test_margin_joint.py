import math
import unittest
from margin_joint import ROLES, MODELS, compare, contrast, scores


def fixture():
    return [dict(game=(s,i),season=s,week=str(i//2),cell=i%3,
                 **{k:("valid",(a,.3,.7-a,0)) for k,a in zip(MODELS,(.4,.2,.3))})
            for s in ROLES for i in range(5)]


class JointScoreTests(unittest.TestCase):
    def test_category_scores(self):
        b,l = scores((.2,.3,.5),1)
        self.assertAlmostEqual(b,.04+.49+.25)
        self.assertAlmostEqual(l,-math.log(.3))
        self.assertEqual(scores((0,0,1),2),(0,0))
        self.assertEqual(scores((0,1,0),0),(2,math.inf))

    def test_probability_validation(self):
        for p in ((-.1,.6,.5),(.2,.2,.2),(1,0),(math.nan,0,1)):
            with self.assertRaises(AssertionError):
                scores(p,1)
        with self.assertRaises(AssertionError):
            scores((1,0,0),3)

    def test_unequal_cluster_sizes(self):
        r,c = contrast([1,1,4],["a","a","b"])
        self.assertEqual(r["delta"],2)
        self.assertAlmostEqual(r["se"],4/3)
        self.assertEqual([x["delta"] for x in c],[4,1])
        self.assertAlmostEqual(r["p_raw"],1-2*math.atan(1.5)/math.pi)
        self.assertAlmostEqual(r["high"]+r["low"],4)

    def test_no_inference(self):
        r,_ = contrast([1,1],["x","y"])
        self.assertIsNone(r["p_raw"])
        with self.assertRaises(AssertionError):
            contrast([1,2],["a","a"])

    def test_family(self):
        rows,cuts = compare(fixture())
        self.assertEqual((len(rows),len(cuts)),(12,36))
        self.assertTrue(all(x["p_raw"] <= x["holm"] <= 1 for x in rows))
        self.assertAlmostEqual(min(r["holm"] for r in rows),min(1,12*min(r["p_raw"] for r in rows)))
        for r in rows:
            self.assertAlmostEqual(r["first_mean"]-r["second_mean"],r["delta"])

    def test_infinite_log(self):
        g = fixture()
        g[0]["prior"] = ("valid",(0,.5,.5,0))
        rows,cuts = compare(g)
        blocked = [r for r in rows if r["status"]=="INFINITE_LOG_LOSS"]
        self.assertEqual(len(blocked),2)
        self.assertTrue(all(r["holm"] is None and r["metric"]=="log" for r in blocked))
        self.assertEqual(len(cuts),30)

    def test_invalid_game(self):
        g = fixture()
        with self.assertRaises(AssertionError):
            compare(g+g[:1])
        g[0]["update"] = ("inverted",None)
        with self.assertRaises(AssertionError):
            compare(g)
