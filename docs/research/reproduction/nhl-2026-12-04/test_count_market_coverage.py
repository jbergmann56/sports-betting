import unittest

import count_market_coverage as c


def g(i,p,y,d="a"):
    return dict(game_id=i,market=p,observed=y,date=d,week="w")


class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.rows = [g(1,.2,0),g(2,.8,1),g(3,.5,1,"b")]

    def test_classification(self):
        c.classify(self.rows,{1:{"date":"a"}})
        self.assertEqual(tuple(r["coverage"] for r in self.rows),c.GROUPS)

    def test_bad_identity(self):
        for q in ({1:{"date":"b"}},{12:{"date":"a"}}):
            with self.assertRaises(AssertionError):
                c.classify(self.rows,q)

    def test_duplicates(self):
        with self.assertRaises(AssertionError):
            c.classify(self.rows*2,{})

    def test_centering(self):
        r = c.per_date(self.rows[:2],"market")
        self.assertAlmostEqual(r["covariance"],.15)
        self.assertAlmostEqual(r["dispersion"],.09)
        self.assertAlmostEqual(r["delta"],-.21)

    def test_reversal(self):
        r = c.per_date([g(1,.8,0),g(2,.2,1)],"market")
        self.assertAlmostEqual(r["delta"],.39)

    def test_two_subgroups(self):
        r = c.reconcile(c.per_date(self.rows[:2],"market"),
                        [c.per_date([x],"market") for x in self.rows[:2]])
        self.assertEqual(r["within_delta"],0)
        self.assertAlmostEqual(r["between_delta"],-.21)

    def test_game_weights(self):
        a,b = c.per_date(self.rows[:2],"market"),c.per_date(self.rows[2:],"market")
        r = c.pool([a,b])
        self.assertEqual((r["singletons"],r["mixed"]),(1,1))
        self.assertAlmostEqual(r["delta"],-.14)
        self.assertEqual(c.reconcile(a,[a])["between_delta"],0)

    def test_empty(self):
        self.assertIsNone(c.pool([])["delta"])
        self.assertEqual(c.pool([])["status"],"UNDEFINED_EMPTY")
