"""Test outputs without private files, including source identity and date weighting."""
from collections import Counter
from datetime import datetime
from math import log
from statistics import mean
import unittest

import nov_benchmark as audit


def rows(name):
    return audit.records((audit.src.HERE/("nov_benchmark_"+name+".csv")).read_bytes())


class NovemberBenchmark(unittest.TestCase):
    def test_distinct_physical_games(self):
        g = rows("games")
        self.assertEqual(len({r["nhl_id"] for r in g}),26)
        self.assertEqual(Counter(r["date"][-2:] for r in g),{"21":14,"22":5,"23":7})
        self.assertEqual(sum(int(r["home_win"]) for r in g),15)
        for r in g:
            self.assertLess(float(r["v15_replay_error"]),1e-12)
            self.assertEqual((r["issuance"],r["enrollment"]),("UNVERIFIED","BLOCKED"))

    def test_recompute_each_market_from_receipts(self):
        raw = audit.records((audit.src.HERE/"nov22_clocks.csv").read_bytes())
        def implied(x):
            a = int(x)
            return 100/(100+a) if a>0 else -a/(100-a)
        for r in rows("games"):
            ml = [q for q in raw if q["nhl_id"]==r["nhl_id"] and q["market"]=="ML"]
            if r["date"].endswith("23"):
                self.assertFalse(ml)
                self.assertEqual(r["earlier_market"]+r["independent_receipt"]+r["ML_terms_equal"],"")
                continue
            self.assertEqual(len(ml),2)
            self.assertTrue(all(q["observed"]==r["independent_receipt"] for q in ml))
            self.assertLess(datetime.fromisoformat(r["independent_receipt"]),datetime.fromisoformat(r["start"]))
            prices = {q["side"]:implied(q["american"]) for q in ml}
            home = r["game"].split("-")[1]
            self.assertAlmostEqual(float(r["earlier_market"]),prices[home]/sum(prices.values()),places=12)

    def test_invalid_contracts_rejected(self):
        self.assertIsNone(audit.market([],"A","B"))
        with self.assertRaises(AssertionError):
            audit.market([dict(market="ML",observed="t",side="A",american=-120)]*6,"A","B")
        with self.assertRaises(AssertionError):
            audit.market([dict(market="ML",observed=i,side="AB"[i%2],american=-120) for i in range(6)],"A","B")

    def test_fixed_date_comparisons(self):
        results = rows("metrics")
        self.assertEqual(len(results),31)
        for r in results:
            active = [x for x in rows("games") if x["date"]!=r["weight_or_omitted"]
                      and (r["sample"]=="archive" or x["earlier_market"])]
            self.assertEqual(int(r["games"]),len(active))
            dates = Counter(x["date"] for x in active)
            self.assertEqual(len(dates),int(r["date_count"]))
            brier,loss,bias = 0,0,0
            for x in active:
                w = 1/(dates[x["date"]]*len(dates)) if r["weight_or_omitted"]=="dates" else 1/len(active)
                y,p = int(x["home_win"]),float(x[r["model"]])
                brier += w*(y-p)**2
                loss -= w*(y*log(p)+(1-y)*log(1-p))
                bias += w*(p-y)
            for k,v in (("brier",brier),("logloss",loss),("mean_p_minus_outcome",bias)):
                self.assertAlmostEqual(float(r[k]),v,places=12)

    def test_date_weighting_reversal(self):
        x = {r["weight_or_omitted"]:float(r["brier_minus_day0"]) for r in rows("metrics") if r["model"]=="earlier_market"}
        self.assertGreater(x["games"],0)
        self.assertLess(x["dates"],0)
        self.assertGreater(x["2026-11-22"],0)
        self.assertLess(x["2026-11-21"],0)
        self.assertAlmostEqual(x["dates"],mean([x["2026-11-21"],x["2026-11-22"]]),places=12)

    def test_cutoff_and_terms(self):
        c = rows("cutoff")
        self.assertEqual(len({r["team"] for r in c}),28)
        self.assertEqual(sum(r["history_through"]>r["asof_label"] for r in c),21)
        for r in c:
            self.assertAlmostEqual(float(r["srs_saved"]),float(r["srs_through_19"]),places=10)
            self.assertLess(float(r["feature_error"]),1e-10)
            self.assertNotAlmostEqual(float(r["srs_saved"]),float(r["srs_through_18"]),places=6)
        for d,expected in (("21",[14,16,18]),("22",[2,0,8])):
            self.assertEqual([sum(int(r[k+"_terms_equal"]) for r in rows("games") if r["date"].endswith(d))
                              for k in ("ML","PL","OU")],expected)
