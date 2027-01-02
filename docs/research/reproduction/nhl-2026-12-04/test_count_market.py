import unittest
import numpy as np

import count_market as c


class MarketTests(unittest.TestCase):
    def test_even(self):
        self.assertAlmostEqual(c.fair("EVEN","-120"),11/23)
        self.assertAlmostEqual(c.fair(-120,"+100"),12/23)
        with self.assertRaises(AssertionError):
            c.fair(-95,120)

    def test_duplicate(self):
        q = dict(game_id="1",market="OU")
        with self.assertRaises(AssertionError):
            c.index([q,q])

    def test_contract(self):
        q = next(r for r in c.records(c.local(c.HERE/"anchor_market_pairs.csv",c.MARKET)) if r["market"]=="OU")
        identity = tuple(q[k] for k in ("away","home","date","start_utc"))
        game = dict(q,observed=int(q["observed"]),anchor=float(q["anchor"]))
        self.assertAlmostEqual(c.pair(q,game,identity),float(q["market_fair"]))
        for k,v in (("away",q["home"]),("other_handicap","6"),("capture_utc","20270101000000"),
                    ("price_id",""),("market_fair","0.5"),("observed",1-game["observed"])):
            with self.assertRaises(AssertionError):
                c.pair(dict(q,**{k:v}),game,identity)

    def test_pure_mix(self):
        d = c.split(np.array([1.,1.,3.]),np.array(["R","R","P"]),np.array([True,False,False]))
        self.assertAlmostEqual(d["phase_mix"],-2/3)
        self.assertEqual(d["within_phase"],0.)

    def test_within(self):
        d = c.split(np.array([.25,-.25]),np.array(["R","R"]),np.array([True,False]))
        self.assertEqual(d["within_phase"],.25)
        self.assertEqual(d["phase_mix"],0.)
        self.assertEqual(d["weighted_matched"],.125)

    def test_absent(self):
        r = c.limits([None,None,None])
        self.assertEqual(r["missing"],2)
        self.assertIsNone(r["minimum"])
        self.assertIsNone(r["reversals"])
        self.assertEqual(c.limits([.2,None,-.1])["reversals"],1)

    def test_all_games(self):
        out = c.run()
        full = [r for r in out["scores"] if r["phase"]=="all" and r["group"]=="matched"]
        self.assertEqual([r["games"] for r in full],[41]*5+[27]*5)
        self.assertEqual([r["overs"] for r in full],[17]*5+[12]*5)
        missing = [r for r in out["ranges"] if r["missing"]]
        self.assertEqual(len(missing),40)
        self.assertTrue(all(r["phase"]=="P" and r["group"]=="matched" for r in missing))
