"""Independent checks on original clocks and class contributions."""
from collections import Counter
from math import log
from statistics import mean
import unittest

import anchor_eligibility as a


class Eligibility(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = a.run()
        cls.games = {r["game_id"]:r for r in a.records(a.read("historical_market_recovery_index"))}
        cls.prices = [r for r in a.records(a.read("edition_market_pairs")) if r["edition"]=="selected"]

    def test_absent(self):
        self.assertEqual(a.classify({},"ML",None),("no_pair",None,None))
        empty = [r for r in self.data["cohorts"] if not r["games"]]
        self.assertTrue(empty)
        self.assertTrue(all(r["log_loss"] is None and r["groups"]==0 for r in empty))

    def test_clock(self):
        for market,expected in (("OU","matched"),("PL","clock"),("ML","clock")):
            q = next(r for r in self.prices if r["market"]==market and r["team_clock"]=="1"
                     and r["contract_match"]=="1" and r["pending_league"])
            self.assertEqual(a.classify(self.games[q["game_id"]],market,q)[0],expected)

    def test_overlap(self):
        q = next(r for r in self.prices if r["market"]=="OU" and r["team_clock"]=="0"
                 and r["contract_match"]=="0")
        self.assertEqual(a.classify(self.games[q["game_id"]],"OU",q),("clock",True,True))
        self.assertEqual(sum(bool(r["overlap"]) for r in self.data["ledger"]),5)

    def test_guard(self):
        q = self.prices[0]
        for key,v in (("home","bad"),("edition","earlier"),("price_id",q["other_price_id"]),
                      ("capture_utc",""),("event_id",""),("structural_candidate","?"),
                      ("other_handicap","invalid"),("forecast_issuance","verified")):
            with self.assertRaises(AssertionError):
                a.classify(self.games[q["game_id"]],q["market"],{**q,key:v})

    def test_identity(self):
        expected = {(x["game_id"],x["market"]) for x in a.records((a.HERE/"anchor_market_pairs.csv").read_bytes())}
        data = self.data["ledger"]
        self.assertEqual(len(data),len({(r["game_id"],r["market"]) for r in data}))
        self.assertEqual(expected,{(x["game_id"],x["market"]) for x in data if x["reason"]=="matched"})
        self.assertEqual(Counter(r["reason"] for r in data),dict(matched=326,no_pair=89,clock=20,line=155))

    def test_effects(self):
        labels = {v:k for k,v in a.coverage.NAMES.items()}
        for e in self.data["effects"]:
            rows = [r for r in self.data["ledger"] if r["market"]==e["market"] and r["year"]==e["year"]]
            dates = sorted({r["date"] for r in rows if r["reason"]!="matched"})
            def score(r):
                p,y = float(r[labels[e["model"]]]),int(r["observed"])
                return (-log(p if y else 1-p),(p-y)**2,p-y)
            self.assertEqual(e["dates"],len(dates))
            for i,k in enumerate(("log_loss","brier","bias")):
                values = []
                for day in dates:
                    group = [r for r in rows if r["date"]==day]
                    base = mean(score(r)[i] for r in group if r["reason"]=="matched")
                    total = sum(r["reason"]!="matched" for r in group)
                    values.append(sum(base-score(r)[i] for r in group if r["reason"]==e["reason"])/total)
                dropped = [mean(values[:j]+values[j+1:]) for j in range(len(values))]
                self.assertAlmostEqual(e[k],mean(values),places=13)
                self.assertAlmostEqual(e["omit_min_"+k],min(dropped),places=13)
                self.assertAlmostEqual(e["omit_max_"+k],max(dropped),places=13)

    def test_reconstruction_guard(self):
        r = self.data["dates"][0]
        group = [x for x in self.data["ledger"] if x["date"]==r["date"] and x["market"]==r["market"]]
        prior = a.records(a.read("anchor_coverage_dates"))[0]
        self.assertEqual(prior["date"],r["date"])
        with self.assertRaises(AssertionError):
            a.decompose(group,"anchor",dict(matched=int(prior["matched"]),same_date=int(prior["same_date"]),
                                            log_loss=10.,brier=10.,bias=10.))
