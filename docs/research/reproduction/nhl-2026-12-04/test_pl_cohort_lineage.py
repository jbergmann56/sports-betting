import unittest
import pl_cohort_lineage as pl


class PuckLineCohortTests(unittest.TestCase):
    def setUp(self):
        self.base=dict(game_id="100",season_end="2023",date="2023-01-01",away_abbr="BUF",home_abbr="BOS",
                       pl_eligible="0",ml_eligible="0",pl_away="",pl_price_away="",pl_price_home="",
                       ml_home="",ml_away="")
        self.ml=dict(self.base,ml_away="120",ml_home="-130",ml_eligible="1")
        self.full=dict(self.ml,pl_away="1.5",pl_price_away="-200",pl_price_home="170",pl_eligible="1")

    def test_price_format(self):
        other=dict(self.full,pl_price_home="170.0")
        self.assertEqual(pl.compare(self.full,other),"PL_PRESENT")

    def test_changed_price(self):
        with self.assertRaises(AssertionError):
            pl.compare(self.full,dict(self.full,pl_price_home="171"))

    def test_missing_and_partial(self):
        self.assertEqual(pl.compare(self.base,self.base),"NEITHER")
        self.assertEqual(pl.compare(self.base,self.ml),"ML_ONLY")
        with self.assertRaises(AssertionError):
            pl.compare(self.base,dict(self.ml,pl_away="1.5"))

    def test_swapped_fixture(self):
        with self.assertRaises(AssertionError):
            pl.compare(self.base,dict(self.ml,away_abbr="BOS",home_abbr="BUF"))

    def test_addition(self):
        for k in pl.PL:
            self.full[k+"_audit_status"]="directly_recovered"
        self.assertEqual(pl.compare(self.base,self.full),"PL_RECOVERED")
        self.full["pl_price_away_audit_status"]="estimated"
        with self.assertRaises(AssertionError):
            pl.compare(self.base,self.full)
