import unittest
from collections import Counter
import numpy as np
import short_history as h
import short_history_sources as src


def saved(name, digest):
    return h.records(h.local(h.HERE/f"short_history_{name}.csv",digest))


class ShortHistory(unittest.TestCase):
    def test_screen(self):
        def result(n,seconds=43200,complete=True,kind="R",regime="previous_season"):
            return h.screen(kind,n,regime,complete,seconds)
        self.assertEqual([result(n) for n in (0,1,9,10)],["OPENER","PAIRED","PAIRED","FULL"])
        self.assertEqual(result(2,43199),"START_GAP")
        self.assertEqual(result(3,complete=False),"NO_SAME_CLUB_PRIOR")
        self.assertEqual(result(4,kind="P"),"PLAYOFF")
        self.assertEqual(result(4,regime="current_season_pregame"),"OTHER_STRENGTH")

    def test_history_identity_and_order(self):
        g = dict(away_abbr="UTA",season_end="2025",date="2024-10-15")
        row = dict(home_abbr="UTA",away_abbr="DAL",date="2024-10-10",season_end="2025",game_type="R")
        prior = dict(row,season_end="2024",date="2024-04-10")
        w = dict(away_history="a",away_carry="b",window=5)
        self.assertEqual(h.source_ids(g,{"a":row,"b":prior},w,"away"),["a","b"])
        for wrong in (dict(prior,home_abbr="ARI"),dict(prior,game_type="P"),dict(prior,date=g["date"])):
            with self.assertRaises(AssertionError):
                h.source_ids(g,{"a":row,"b":wrong},w,"away")

    def test_transform(self):
        x = np.array([[5.,1.]])
        stats = np.array([[0.,3.,4.,2.],[0.,1.,1.,1.]])
        self.assertAlmostEqual(h.rate(x,stats,[1.,8.],0.)[0],np.e)
        with self.assertRaises(AssertionError):
            h.rate(x*np.nan,stats,[1.,8.],0.)

    def test_coverage(self):
        rows = saved("windows","6ae259930d5b9692286f2968228f4d6304709c1082d8ea520c61a424b0cb4dae")
        ok = [r for r in rows if r["status"]=="PAIRED"]
        self.assertEqual(Counter(r["season"] for r in ok),{"2022":138,"2023":150,"2024":147,"2025":141})
        self.assertTrue(all(int(r["gap_seconds"])>=43200 for r in ok))
        self.assertEqual(len(rows)-len(ok),16)
        target = saved("rates",src.RATES)
        self.assertEqual({r["game_id"] for r in target},{r["game_id"] for r in ok if r["season"]!="2022"})
        self.assertEqual(len(target),438)

    def test_week_blocks(self):
        tests = saved("tests","e99de63ad967d43980343da0e936bd8257bec27be839219e64aa252ecba762f2")
        self.assertEqual(len(tests),3)
        for r in tests:
            self.assertEqual((r["n"],r["weeks"],r["fragile"]),("288","9","True"))
            self.assertTrue(float(r["low"])<0<float(r["high"]))
            self.assertGreaterEqual(float(r["holm"]),float(r["p_raw"]))

    def test_finishes(self):
        r = saved("finishes","716f381a9c78e6c6df4701f84f5d5883a9cd95bef6d6c60d72e5e93933bd7f50")[0]
        self.assertEqual((r["group"],r["games"]),("primary","288"))
        self.assertEqual(sum(int(r[k]) for k in ("reg_over","OT_3_3","SO_3_3")),143)
        self.assertEqual(int(r["final_over"]),143)

    def test_original_features(self):
        rows = saved("lineage","b3c2a0cbe1332c615724016070ec6b1f4ac6721f4723b8264bd5532e1745f59d")
        self.assertEqual(len({r["game_id"] for r in rows}),4198)
        self.assertEqual(Counter(r["original_early_net_check"] for r in rows if r["phase"]=="Weeks 1-7"),
                         {"EMPTY":58,"FULL_DIFFERENT":473,"FULL_SAME":1,"SHORT_DIFFERENT":446})
        self.assertEqual({r["v01_dispatch"] for r in rows},{"MISSING"})

    def test_contract_evidence(self):
        rows = saved("prices","7b0170481e34c17e51d85be04fc43c9ab9f318d1719db89e4f9b1a4d6e90a798")
        self.assertEqual(Counter(r["market"] for r in rows),{"PL":79,"OU":172})
        self.assertEqual(Counter(r["status"] for r in rows),
                         {"NO_ARCHIVED_TRACK":249,"LINE_ONLY":1,"DIFFERENT_LINE":1})
        self.assertTrue(all(r["replay"]=="BLOCKED" and r["issuance"]=="UNVERIFIED" for r in rows))
