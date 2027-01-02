"""Synthetic checks. No dependency on personal archives."""
import math
import unittest
import week8_editions as w


class Editions(unittest.TestCase):
    def test_binary(self):
        r,b,l = w.metrics((.75,.25,0),1)
        self.assertEqual((r,b),(.5625,1.125))
        self.assertAlmostEqual(l,math.log(4))

    def test_push(self):
        self.assertAlmostEqual(w.metrics((.3,.5,.2),2)[0],.17)
        self.assertAlmostEqual(w.metrics((.3,.5,.2),2)[1],.98)
        self.assertTrue(math.isinf(w.metrics((.3,.7,0),2)[2]))

    def test_reject_bad_vectors(self):
        for x in ((.3,.7,.2),(1.1,-.1,0),(math.nan,.5,.5)):
            with self.assertRaises(AssertionError):
                w.vector(dict(zip(("win","lose","push"),x)),"","lose")

    def test_line_and_side(self):
        for m,line,i,y in (("OU",5.5,0,"W"),("OU",6,0,"P"),("PL",-1.5,0,"W"),("PL",1.5,1,"L")):
            row = dict(day0=dict(selection="test",line=str(line)))
            table = {("2026-12-16","1",m,i):(row,[(.4,.5,.1)]*2,(2,4))}
            self.assertEqual(w.score(table,away=bool(i))[0]["outcome"],y)

    def test_contract_guard(self):
        day = "2026-12-16"
        x = dict(date=day,event_id="x",matchup="A @ B",model=w.LEGACY,model_package_sha256=w.W8,
                 feature_cutoff_exclusive=day,feature_asof="2026-12-15",family="OU",quote_last_modified_utc="",
                 american_odds="-110",handicap="6",probability_win=".4",probability_lose=".5",probability_push=".1")
        d = dict(date=day,game_id="x",game="A @ B",model=w.s.DAY,line="6.0",american_odds="-110",
                 model_p_win=".45",model_p_loss=".45",model_p_push=".1")
        self.assertEqual(w.pair(x,d,day)[0][0],".45")
        for field,value in (("event_id","y"),("american_odds","-111"),("handicap","5.5"),("model","shadow"),
                            ("feature_asof",day),("feature_cutoff_exclusive","2026-12-17"),("model_package_sha256","")):
            with self.assertRaises(AssertionError):
                w.pair(dict(x,**{field:value}),d,day)

    def test_precision(self):
        self.assertEqual(w.changes({"x":"0.50","y":"a"},{"x":".5","z":""}),"x|y|z")
