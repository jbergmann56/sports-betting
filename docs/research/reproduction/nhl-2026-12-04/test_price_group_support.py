"""Boundary, identity, eligibility and frozen membership checks."""
from decimal import Decimal as D
import unittest
import price_group_support as s


class GroupKeys(unittest.TestCase):
    r = dict(analysis_week="7",season_week="8",game_type="R")

    def test_phases(self):
        self.assertEqual(s.phase(self.r),"Weeks 1-7")
        self.assertEqual(s.phase(dict(self.r,analysis_week="")),"Week 8+ regular")
        self.assertEqual(s.phase(dict(self.r,analysis_week="90")),"Week 8+ regular")
        for override in [dict(game_type="P"),dict(analysis_week="91")]:
            self.assertEqual(s.phase(dict(self.r,**override)),"Playoffs")

    def test_ml_ties(self):
        for h,a in [(100,-100),(-105,-105),(110,110),(-120,-110),(100,115),(-130,105)]:
            self.assertTrue(s.home_favorite(h,a))
        for h,a in [(115,-100),(-105,-110),(125,120)]:
            self.assertFalse(s.home_favorite(h,a))

    def test_bad_prices(self):
        with self.assertRaises(AssertionError):
            s.home_favorite(99,-110)
        with self.assertRaises(AssertionError):
            s.ml_band(0)

    def test_home_odds_boundaries(self):
        labels = ["Favorite -250 or shorter","Favorite -150 to -249","Favorite -100 to -149",
                  "Dog +100-149","Dog +150-249","Dog +250-399","Dog +400+"]
        self.assertEqual([s.ml_band(x) for x in [-250,-150,-149,100,150,250,400]],labels)

    def test_signed_handicap(self):
        x = dict(self.r,pl_away="1.5",margin_forecast="0.5")
        self.assertEqual(s.key_for(x,"PL")[1:],("Home favorite","-1 to <-0.5"))
        self.assertEqual(s.key_for(dict(x,pl_away="-1.5"),"PL")[1:],("Home underdog",">=1"))
        with self.assertRaises(AssertionError):
            s.key_for(dict(x,pl_away="-2.5"),"PL")

    def test_gap_endpoints(self):
        values = ["-1.01","-1","-0.5","0.5","1"]
        self.assertEqual([s.gap_band(D(v)) for v in values],
                         ["<-1","-1 to <-0.5","-0.5 to <0.5","0.5 to <1",">=1"])

    def test_total_bands(self):
        for value,band in [("5.5","<=5.5"),("5.75","6-6.5"),("6.75",">=7")]:
            self.assertEqual(s.key_for(dict(self.r,total_line=value,total_forecast="6"),"OU")[2],band)

    def test_eligibility(self):
        r = dict(over_roi_eligible="1",under_roi_eligible="0",over_result="P")
        self.assertFalse(s.eligible(r,"OU"))
        self.assertTrue(s.pushed(r,"OU"))
        self.assertFalse(s.pushed(r,"PL"))


class Support(unittest.TestCase):
    def test_equal_limit_retained(self):
        self.assertFalse(s.crossed(52,50))
        self.assertFalse(s.crossed(49,48))
        self.assertTrue(s.crossed(50,49))
        with self.assertRaises(AssertionError):
            s.crossed(50,51)

    def test_shifted_alternate_not_used(self):
        self.assertEqual(s.both_selected([dict(a_selected="",b_selected="12",a_game="3",b_game="4")]),set())

    def test_duplicate_identity(self):
        with self.assertRaises(AssertionError):
            s.unique([dict(game_id="2")]*2,"game_id")

    def test_flags_market_specific(self):
        g = dict(game_id="1",ML_row="3",ML_source="WORKBOOK",ML_conflict="1",
                 PL_row="",PL_source="CLOSING",PL_conflict="0")
        rows = {"3":dict(game_id="1",ML_selected="1",identity="date_shift_unique_match")}
        self.assertTrue(all(s.flags("ML",g,rows,{"1"}).values()))
        self.assertFalse(any(s.flags("PL",g,rows,set()).values()))

    def test_fixed_choice(self):
        x = dict(champion_backoff_level="phase",champion_fields="+".join(s.FIELDS["ML"]),
                 champion_schema="0",phase="Playoffs",champion_cell="phase=Playoffs")
        self.assertEqual(s.recorded_key(x,"ML"),("Playoffs",))
        with self.assertRaises(AssertionError):
            s.recorded_key(dict(x,champion_cell="phase=Weeks 1-7"),"ML")

    def test_one_game_per_exclusion_even_with_multiple_flags(self):
        key = ("a","b","c")
        ids = {i:(2022,key,{k:i==0 for k in s.SCENARIOS}) for i in range(50)}
        members = {key[:j]:set(ids) for j in range(1,4)}
        out = s.summarize("ML",ids,members,[(2025,99,key,50)])
        self.assertEqual(len(out["flags"]),1)
        self.assertTrue(all(r["excluded"]==1 and r["crossed"]==3 and r["below50_test"]==1
                            for r in out["summary"]))
