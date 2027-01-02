import unittest

import count_market_variance as v


def g(p,y,d="a"):
    return dict(market=p,observed=y,date=d,week="w")


def parts(*rows):
    return v.components(rows,"market")


class TestVariance(unittest.TestCase):
    def test_direction(self):
        good = parts(g(.2,0),g(.8,1))
        bad = parts(g(.8,0),g(.2,1))
        self.assertAlmostEqual(good["dispersion"],.09)
        self.assertAlmostEqual(good["alignment"],-.3)
        self.assertAlmostEqual(good["within"],.04)
        self.assertAlmostEqual(bad["within"],.64)

    def test_uniform(self):
        r = parts(g(.6,0),g(.8,0))
        self.assertEqual((r["outcome"],r["alignment"],r["group"]),(0,0,"uniform"))
        self.assertAlmostEqual(r["within"],.01)

    def test_singleton(self):
        self.assertEqual(parts(g(.9,0))["within"],0)

    def test_weight(self):
        days = [parts(g(.6,0),g(.8,0)),parts(g(.3,1,"b"))]
        r = v.weighted(days,"all")
        self.assertAlmostEqual(r["within"],.02/3)
        self.assertEqual(r["singletons"],1)
        self.assertEqual(r["weight"],1)

    def test_no_mixed(self):
        r = v.weighted([parts(g(.5,1))],"mixed")
        self.assertIsNone(r["within"])
        self.assertEqual(r["status"],"UNDEFINED_EMPTY")
        self.assertEqual(v.difference(r,r)["weighted_within"],0)

    def test_no_data(self):
        r = v.weighted([],"all")
        self.assertIsNone(r["weight"])
        self.assertIsNone(v.difference(r,r)["weighted_within"])

    def test_group_reconciliation(self):
        x = [parts(g(.3,0),g(.7,1)),parts(g(.4,1,"b"))]
        y = [parts(g(.5,0),g(.5,1)),parts(g(.8,1,"b"))]
        def gap(k):
            return v.difference(v.weighted(x,k),v.weighted(y,k))
        self.assertAlmostEqual(gap("mixed")["weighted_within"],gap("all")["gap_within"])
        self.assertGreater(gap("mixed")["gap_dispersion"],0)
        self.assertLess(gap("mixed")["gap_alignment"],0)

    def test_incompatible_groups(self):
        with self.assertRaises(AssertionError):
            v.difference(v.weighted([parts(g(.2,0))],"all"),v.weighted([],"all"))
