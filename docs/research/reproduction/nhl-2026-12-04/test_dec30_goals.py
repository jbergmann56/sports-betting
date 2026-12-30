from decimal import Decimal as D
import unittest

import dec30_goals as g


class TotalsTests(unittest.TestCase):
    def fixture(self):
        r = dict(id="1",away="A",home="B",line="6",start_utc="2026-12-30T21:00:00Z")
        for k in g.MODELS:
            r[k+"_over"],r[k+"_push"],r[k+"_under"] = ".45",".15",".40"
        return r

    def project(self,a=None,h=None,total=None,shown=None):
        return g.project(self.fixture(),"day",D(".45"),a,h,total,shown,"2026-12-30T20:00:00Z")

    def test_absent(self):
        row = self.project()
        self.assertIsNone(row["distance"])
        self.assertEqual(row["direction"],"ABSENT")
        self.assertIsNone(g.agreement([row],"day0")["agree"])

    def test_hidden_conflict(self):
        row = self.project(D("2.71"),D("2.82"),D("5.53"))
        self.assertEqual(row["visibility"],"EMBEDDED_ONLY")
        self.assertEqual(row["distance"],D("-.47"))
        self.assertEqual(row["goal_favorite_conflict"],1)
        self.assertEqual(row["day0_push"],D(".15"))
        self.assertEqual(g.agreement([row],"day0")["agree"],0)

    def test_tied_direction(self):
        row = self.project(D(3),D(3),D(6),("3.0","3.0"))
        self.assertEqual(row["direction"],"TIE")
        self.assertEqual(row["goal_favorite_conflict"],0)
        self.assertEqual(g.agreement([row],"v15")["ties"],1)

    def test_display_rounding(self):
        row = self.project(D("3.13"),D("3.08"),D("6.21"),("3.1","3.1"))
        self.assertEqual(row["visibility"],"DISPLAYED")
        self.assertEqual(row["direction"],"OVER")
        with self.assertRaises(AssertionError):
            self.project(D("3.13"),D("3.08"),D("6.21"),("3.2","3.1"))

    def test_totals_consistency(self):
        with self.assertRaises(AssertionError):
            self.project(D(3),D(3),D("6.1"))
        with self.assertRaises(AssertionError):
            self.project(shown=("3.0","3.0"))

    def test_bad_push(self):
        with self.assertRaises(AssertionError):
            g.native_side(dict(self.fixture(),line="6.5"),"week8")
        with self.assertRaises(AssertionError):
            g.native_side(dict(self.fixture(),v15_under=".60"),"v15")

    def test_denominators(self):
        group = [self.project(),self.project(D(3),D(3),D(6)),self.project(D("3.1"),D(3),D("6.1"))]
        result = g.agreement(group,"day0")
        self.assertEqual((result["absent"],result["ties"],result["compared"],result["agree"]),(1,1,1,1))
