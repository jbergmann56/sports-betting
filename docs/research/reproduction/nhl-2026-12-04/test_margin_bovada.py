import unittest
from margin_bovada import compare, single, validate, MODELS, ROLES, MARKET


def fixture():
    return [dict(game=(s,i),season=s,week=(s,i//2),block=(s,i//2),response=(s,i//2),
                 capture_day=(s,i//2),cell=i%3,market_fair=("valid",(.2,.5,.3,0)),
                 **{k:("valid",(.4,.4,.2,0)) for k in MODELS})
            for s in ROLES for i in range(5)]


class MarketMarginTests(unittest.TestCase):
    def test_sign(self):
        g = fixture()[0]
        r = single([g],"anchor",0)
        self.assertAlmostEqual(r["model_mean"],.56)
        self.assertAlmostEqual(r["market_mean"],.98)
        self.assertAlmostEqual(r["delta"],-.42)

    def test_block(self):
        rows,cuts = compare(fixture())
        self.assertEqual((len(rows),len(cuts)),(12,36))
        self.assertEqual([x["removed"] for x in cuts[:3]],[2,2,1])
        for row in rows:
            self.assertEqual(row["lower"]+row["higher"]+row["equal"]+row["undefined"],3)
            self.assertAlmostEqual(row["model_mean"]-row["market_mean"],row["delta"])

    def test_shared_keys(self):
        g = fixture()
        for field in ("response","capture_day","week"):
            original,other = g[0],dict(g[2])
            other[field] = original[field]
            with self.assertRaises(AssertionError):
                validate([original,other])
        with self.assertRaises(AssertionError):
            validate(g+g[:1])

    def test_invalid_pair_exclusion(self):
        g = fixture()[:2]
        g[0]["prior"] = ("inverted",None)
        self.assertEqual(single(g,"prior",1)["invalid"],1)
        self.assertEqual(single(g,"anchor",1)["n"],2)
        g[1][MARKET] = ("missing",None)
        self.assertIsNone(single(g,"prior",1)["delta"])
        self.assertEqual(single(g,"prior",1)["n"],0)

    def test_no_clipping(self):
        g = fixture()[:1]
        g[0][MARKET] = ("valid",(0,.5,.5,0))
        r = single(g,"anchor",1)
        self.assertIsNone(r["delta"])
        self.assertEqual(r["infinite_loss"],1)
        self.assertIsNotNone(single(g,"anchor",0)["delta"])

    def test_equal(self):
        g = fixture()
        for row in g:
            row["update"] = row[MARKET]
        rows,_ = compare(g)
        self.assertTrue(all(r["equal"]==3 for r in rows if r["model"]=="update"))
