import unittest
from datetime import datetime
import pandas as pd
import opener_history as a


class OpenerTest(unittest.TestCase):
    def test_prior_end(self):
        prior = {"home":dict(previous_game_id=""),"away":dict(
            previous_game_id="2024020001",end_minute_utc="2024-10-04T19:41:00+00:00")}
        self.assertEqual(a.history_flags(prior,datetime.fromisoformat("2024-10-04T19:41:59+00:00")),
                         ("home","away"))
        self.assertEqual(a.history_flags(prior,datetime.fromisoformat("2024-10-04T19:42:00+00:00")),
                         ("home",""))

    def test_nonempty(self):
        d = pd.DataFrame(dict(away_games_before=[0,1,1,10,4],home_games_before=[2,0,1,9,None]))
        self.assertEqual(a.usable(d).tolist(),[False,False,True,True,False])

    def test_transitive_block(self):
        seq = [("A","1"),("B","2"),("C","1"),("C","2"),("D","3")]
        self.assertEqual(a.blocks([dict(week=w,response=q) for w,q in seq]).tolist(),["A"]*4+["D"])

    def test_blank_stratum_and_duplicate(self):
        rows = [dict(game_id=i,year=year,week=str(i),response=str(i),line=6.5,away_n=11,
                     home_n=10,EXP=.49,market=.51,HISTORY=.50) for i,year in enumerate([2024,2025])]
        metrics,_,tests = a.analyze(rows,[5,7])
        self.assertEqual(len(tests),3)
        empty = [m for m in metrics if m["group"]=="short"]
        self.assertEqual(len(empty),3)
        self.assertTrue(all(m["decisive"]==0 and m["log_loss"] is None for m in empty))
        with self.assertRaises(AssertionError):
            a.analyze(rows+rows,[5,7])

    def test_missing_context(self):
        rows = a.records(a.local(a.HERE/"opener_clocks.csv",
            "c67a153e506cbf5f981b290a4da64c6e108863c1c8254812651c765d931bf42d"))
        chosen = {r["game_id"]:r for r in rows if r["edition"]=="selected"}
        self.assertEqual((len(rows),len(chosen)),(264,218))
        self.assertEqual(sum(int(r["team_history_ready"]) for r in chosen.values()),190)
        self.assertTrue(all(r["team_history_ready"]==chosen[r["game_id"]]["team_history_ready"] for r in rows))
        self.assertTrue(all(r["issuance"]=="UNVERIFIED" and r["replay"]=="BLOCKED" for r in rows))

    def test_terms(self):
        rows = a.records((a.HERE/"opener_v2_terms.csv").read_bytes())
        same = [r for r in rows if r["v2_price_status"]==a.editions.EXACT]
        self.assertEqual((len(rows),len(same),len({r["game_id"] for r in same})),(146,34,20))
        self.assertTrue(all(r["empty"] or r["pending"] for r in same))
        ref = [r for r in same if r["v2_reference_ready"]=="1"]
        self.assertEqual((len(ref),len({r["game_id"] for r in ref})),(14,9))
        self.assertTrue(all(float(r["line"])==6.5 for r in ref))

    def test_fit_and_sign(self):
        fits = a.records((a.HERE/"opener_fits.csv").read_bytes())
        self.assertEqual([(r["year"],r["n"],r["excluded"]) for r in fits],
                         [("2024","2759","42"),("2025","4140","61")])
        tests = a.records((a.HERE/"opener_tests.csv").read_bytes())
        self.assertEqual(len(tests),3)
        self.assertTrue(all(float(r["low"])<0<float(r["high"]) and r["blocks"]=="17" for r in tests))
