"""Boundary and independent concordance checks."""
from fractions import Fraction
from math import fsum
import unittest

import anchor_ranking as a


def sample(values):
    return [dict(game_id=str(i),p=p,observed=y) for i,(p,y) in enumerate(values)]


class Ranking(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reports = a.run()

    def test_tied(self):
        stats = a.evaluate(sample([(.4,1),(.4,0),(.3,0),(.6,0)]),"p")
        self.assertEqual((stats["wins"],stats["ties"],stats["losses"],stats["score"]),(1,1,1,.5))

    def test_guard(self):
        for z in (0,1,float("nan"),float("inf")):
            with self.assertRaises(AssertionError):
                a.evaluate(sample([(z,1)]),"p")
        rows = sample([(.3,1)])
        for r in (rows*2,[],sample([(.3,2)])):
            with self.assertRaises(AssertionError):
                a.evaluate(r,"p")

    def test_no_pairs(self):
        x = a.evaluate(sample([(.6,1),(.1,1)]),"p")
        info = a.aggregate([dict(**x,week="w",block="w",games=2)])
        self.assertEqual(info["dates"],1)
        self.assertEqual(info["eligible_dates"],0)
        self.assertIsNone(info["pooled"])
        self.assertIsNone(info["equal_date"])
        self.assertIsNone(a.relative(info,info)["pooled"])

    def test_weighting(self):
        days = [sample([(.8,1),(.6,0)]),sample([(.1,1),(.6,0),(.4,0),(.7,0)])]
        total = a.aggregate([dict(**a.evaluate(x,"p"),games=len(x),week="w",block="g") for x in days])
        self.assertEqual(total["pooled"],Fraction(1,4))
        self.assertEqual(total["equal_date"],Fraction(1,2))
        self.assertEqual(total["eligible_groups"],1)
        with self.assertRaises(AssertionError):
            a.relative(total,{**total,"pairs":1})

    def test_changes(self):
        x = sample([(.3,0),(.4,1),(.5,1)])
        for r,p in zip(x,(.7,.7,.1)):
            r["q"] = p
        v = a.disagreements(x,"p","q")
        self.assertEqual((v["disagreements"],v["tie_changes"],v["flips"],v["changed_opposite"]),(3,1,2,2))

    def test_sensitivity(self):
        make = lambda p: dict.fromkeys(a.METHODS,p)
        stats = a.sensitivity(make(.3),[make(.4),make(.6),make(.5),make(None)],.5)
        self.assertEqual(stats["reversals_pooled"],1)
        self.assertEqual(stats["at_center_equal_date"],1)
        self.assertEqual(stats["unavailable_pooled"],1)
        self.assertIsNone(a.sensitivity(make(None),[make(None)],0)["min_pooled"])

    def test_frozen_order(self):
        self.assertFalse(any(r["disagreements"] for r in self.reports["ordering"]))
        matched = [x for x in self.reports["summary"] if x["scope"]=="matched" and x["model"]=="anchor"]
        self.assertEqual(sum(x["games"] for x in matched),326)
        self.assertEqual([x["pairs"] for x in matched],[129,44,34,178,57,9])

    def test_omitted(self):
        groups = a.defaultdict(list)
        for d in self.reports["dates"]:
            groups[d["scope"],d["year"],d["market"],d["model"]].append(d)
        for r in self.reports["omissions"]+self.reports["summary"]:
            group = groups[r["scope"],r["year"],r["market"],r["model"]]
            eligible = [d for d in group if d["block"]!=r.get("omitted") and d["positive"]*d["negative"]]
            self.assertEqual(len(eligible),r["eligible_dates"])
            if eligible:
                weighted = fsum(d["score"]*d["pairs"] for d in eligible)/r["pairs"]
                equal = fsum(d["score"] for d in eligible)/len(eligible)
                self.assertAlmostEqual(weighted,r["pooled"],places=13)
                self.assertAlmostEqual(equal,r["equal_date"],places=13)

    def test_market_differences(self):
        by_key = {(r["year"],r["market"],r["model"],r.get("omitted","")):r
                  for r in self.reports["omissions"]+self.reports["summary"] if r["scope"]=="matched"}
        for d in self.reports["differences"]:
            x,y = [by_key[d["year"],d["market"],m,d["omitted"]] for m in (d["model"],a.REFERENCE)]
            for k in a.METHODS:
                self.assertAlmostEqual(d[k],x[k]-y[k],places=13)
