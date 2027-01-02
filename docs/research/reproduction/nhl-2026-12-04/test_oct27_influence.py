import csv
import io
from pathlib import Path
from statistics import mean
import unittest

import oct27_influence as study


def unpack(body):
    return list(csv.DictReader(io.StringIO(body)))


class Influence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rows = unpack(study.checked("october_cohort_games").decode())
        for row in rows:
            for k in row:
                if k.endswith(("_gain","_brier","_log")):
                    row[k] = float(row[k])
        cls.rows = rows
        cls.names = {r["game_id"]:r["game_id"] for r in rows}
        result = study.compare(rows,cls.names)
        cls.full,cls.loo,cls.impact = result

    def test_exclusion_scope(self):
        self.assertEqual(len(self.full),48)
        self.assertEqual(len(self.loo),168)
        self.assertEqual(len(self.impact),12)
        self.assertTrue(all(x["remaining"]==13 for x in self.loo))

    def test_pooled_independent(self):
        for x in self.loo:
            if x["weighting"]!="pooled":
                continue
            items = [r for r in self.rows if r["market"]==x["market"]]
            lost, = [r for r in items if r["game_id"]==x["excluded"]]
            k = x["metric"]+"_gain"
            self.assertAlmostEqual(x["gain"],(sum(r[k] for r in items)-lost[k])/13,14)
            self.assertAlmostEqual(x["change"],(mean(r[k] for r in items)-lost[k])/13,14)

    def test_dates_independent(self):
        for x in self.loo:
            if x["weighting"]!="equal_date":
                continue
            sample = [r for r in self.rows if r["market"]==x["market"] and r["game_id"]!=x["excluded"]]
            total = sum(r[x["metric"]+"_gain"]/(2*sum(y["date"]==r["date"] for y in sample)) for r in sample)
            self.assertAlmostEqual(x["gain"],total,14)

    def test_push_preserved(self):
        for x in self.loo:
            self.assertEqual(x["pushes"],int(x["market"]=="OU" and x["excluded"]!="2026020194"))

    def test_reversals(self):
        self.assertFalse(any(r["stale_reversal"] for r in self.impact))
        self.assertEqual([r["reversals"] for r in self.impact if r["weighting"]=="pooled"],[0]*6)
        self.assertEqual([r["reversals"] for r in self.impact if r["weighting"]=="equal_date"],[1,1,4,5,4,2])

    def test_whole_date_inference(self):
        self.assertEqual(study.date_flip([1,-1],[10,4]),(1,1))
        self.assertEqual(study.date_flip([1,1],[10,4]),(0.5,1))
        self.assertTrue(all(x["bonferroni_six"]==1 for x in self.full if x["weighting"] in ("pooled","equal_date")))
        with self.assertRaises(ValueError):
            study.date_flip([1],[1])

    def test_omissions_need_all_three_markets(self):
        for case in (self.rows[:-1],self.rows+[self.rows[0]],self.rows[3:]):
            with self.assertRaises(ValueError):
                study.validate(case)

    def test_bad_loss(self):
        for value in (float("nan"),float("inf"),-1):
            with self.assertRaises(ValueError):
                study.validate([dict(self.rows[0],baseline_brier=value)]+self.rows[1:])

    def test_split_game(self):
        with self.assertRaises(ValueError):
            study.validate([dict(self.rows[0],date=study.DATES[1])]+self.rows[1:])

    def test_no_silent_tie_reversal(self):
        self.assertEqual(study.flip(0,0.01),0)
        self.assertEqual(study.flip(-0.1,0.1),1)

    def test_total_brier_rank(self):
        x, = [r for r in self.impact if r["market"]=="OU" and r["metric"]=="brier" and r["weighting"]=="pooled"]
        self.assertEqual(x["rank"],14)
        self.assertAlmostEqual(x["without_stale"],0.023421,6)

    def test_stored_results(self):
        for suffix,rows in zip(("summary","omissions","impact"),(self.full,self.loo,self.impact)):
            path = Path(__file__).parent/("oct27_influence_"+suffix+".csv")
            data = unpack(path.read_text())
            self.assertEqual(len(data),len(rows))
            for actual,expected in zip(data,rows):
                self.assertEqual({k:v for k,v in actual.items() if k!="matchup"},
                                 {k:str(v) for k,v in expected.items() if k!="matchup"})


if __name__=="__main__":
    unittest.main()
