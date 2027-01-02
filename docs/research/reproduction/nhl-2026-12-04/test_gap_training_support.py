import unittest
import gap_training_support as app


class OriginalGaps(unittest.TestCase):
    def setUp(self):
        self.r = dict(game_id="2021020191",date="2021-11-09",away_abbr="SEA",home_abbr="VGK",
                      total_line="5.5",over_price="100",under_price="",over_roi_eligible="1",
                      under_roi_eligible="0",total_line_eligible="1",total_goals="6")
        self.g = dict(game_id="2021020191",date="2021-11-09",away="SEA",home="VGK",market="OU",
                      field="under_price",original="MISSING",v3_and_v13_raw_value="-110")

    def test_later_value_does_not_repair(self):
        self.assertEqual(app.classify(self.r,"OU",{"under_price":self.g}),"MISSING_FIELDS")
        with self.assertRaises(AssertionError):
            app.classify(dict(self.r,under_price="-110"),"OU",{"under_price":self.g})

    def test_duplicate_field(self):
        with self.assertRaises(AssertionError):
            app.index([self.g,self.g])

    def test_reject_wrong_game(self):
        with self.assertRaises(AssertionError):
            app.classify(self.r,"OU",{"under_price":dict(self.g,home="SEA")})

    def test_reject_unlisted_blank(self):
        with self.assertRaises(AssertionError):
            app.classify(self.r,"OU",{})

    def test_two_sided_push(self):
        r = dict(self.r,under_price="-110",under_roi_eligible="1")
        self.assertEqual(app.classify(r,"OU",{}),"PRICE_TRAINING")
        self.assertEqual(app.classify(dict(r,total_line="6"),"OU",{}),"PUSH")

    def test_sides(self):
        self.assertEqual(app.classify(dict(ml_away="120",ml_home="-135",ml_eligible="1"),"ML",{}),
                         "PRICE_TRAINING")
        r = dict(pl_price_away="130",pl_price_home="-150",pl_eligible="1",pl_away="-1.5")
        self.assertEqual(app.classify(r,"PL",{}),"PRICE_TRAINING")
        for bad in (dict(r,pl_eligible="0"),dict(r,pl_away="0"),dict(r,pl_price_home="-1")):
            with self.assertRaises(AssertionError):
                app.classify(bad,"PL",{})
