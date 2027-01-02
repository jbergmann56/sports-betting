import unittest
from collections import Counter

import gs_earlier as g
import oct23_revisions as revisions


def ledger(name):
    return g.v.records((g.v.HERE/(name+".csv")).read_bytes())


class EarlierSeasons(unittest.TestCase):
    def test_exact_cutoff(self):
        row = dict(game_id="2022020112",market_away_no_vig="0.6499999999999999",ml_away="-208",ml_home="175")
        self.assertEqual(g.assignment(row),(3,4,g.Fraction(13,20)))
        with self.assertRaises(ValueError):
            g.assignment(dict(row,game_id="unseen"))
        self.assertEqual(g.assignment(dict(row,market_away_no_vig=".65"))[:2],(4,4))

    def test_reject_playoff(self):
        with self.assertRaises(AssertionError):
            g.assignment(dict(market_away_no_vig="",ml_away="-110",ml_home="-110"),
                         dict(game_type="P",away_fair_fraction="1/2"))

    def test_isolated_changes(self):
        row = dict(game_id=g.FLIP,bucket=3,rational=4,derived=False,status="TRAIN")
        self.assertEqual(g.variant(row,"without_reversal")["status"],"BLOCKED_MISSING_ML")
        self.assertEqual(g.variant(row,"rational")["bucket"],4)
        self.assertEqual(g.variant(row,"without_six"),row)
        self.assertEqual(row["bucket"],3)
        self.assertEqual(row["status"],"TRAIN")

    def test_early_sources(self):
        audit = ledger("gs_earlier_audit")
        self.assertEqual(len({r["game_id"] for r in audit}),2178)
        self.assertEqual(Counter(r["mapping"] for r in audit),{
            "exact":1593,"home_away_reversed":1,"missing_date_recovered_same_teams_score_and_adjacent_rows":1,
            "date_shift_unique_match":3,"direct":1,"closing":573,"closing_alias":6})
        self.assertEqual({r["game_id"] for r in ledger("gs_earlier_review")},g.BOUNDARIES)

    def test_fold_and_correction(self):
        rows = ledger("gs_earlier_dates")
        self.assertTrue(all(r["training_end"]<r["date"] for r in rows))
        self.assertEqual(len(set((r["mode"],r["date"]) for r in rows)),len(rows))
        tests = ledger("gs_earlier_tests")
        self.assertEqual(len(tests),6)
        self.assertEqual({(r["year"],r["score"]) for r in tests},
                         {(y,m) for y in ("2022","2023") for m in g.yr.METRICS})
        adjusted = g.v.holm({i:float(t["p"]) for i,t in enumerate(tests)})
        for i,r in enumerate(tests):
            self.assertAlmostEqual(adjusted[i],float(r["holm"]),places=8)
            sub = [t for t in rows if t["year"]==r["year"] and t["mode"]=="stored"
                   and (r["score"]!="decisive_log" or int(t["margin"]))]
            self.assertEqual(int(r["n"]),len(sub))
            self.assertEqual(int(r["weeks"]),len({t["week"] for t in sub}))
            a = g.yr.fmean(float(t["one_"+r["score"]])-float(t["pooled_"+r["score"]]) for t in sub)
            self.assertAlmostEqual(a,float(r["estimate"]),places=8)

    def test_projection_alignment(self):
        self.assertEqual(revisions.position("24267",1996),1996)
        self.assertEqual(revisions.position("24267",1997),2010)
        self.assertEqual(revisions.position("24414",1997),1997)
        self.assertEqual(revisions.parts("EVEN/-120"),revisions.parts("+100/-120"))
        self.assertNotEqual(revisions.parts("-120/+1-00"),revisions.parts("-120/+100"))
        rows = ledger("oct23_revisions")
        self.assertEqual(len(rows),3)
        for r in rows:
            self.assertEqual((r["matched_gap_games"],r["matched_missing_fields"],r["fills"]),("424","435","0"))
