from collections import Counter
from datetime import datetime as dt, timedelta
from math import log
from statistics import mean
import unittest

import adaptive_v2 as a


class AdaptiveHistory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for key,sha in {
            "weeks":"2cf7e5413100d5ddece55c75143c3a40335800602bacc99f06585d5c2a0e0eb3",
            "boards":"a15a67a5fde4f31d7c43ab71d55fa87d15c10fae39fdfc776290f3e04f63b653",
            "clocks":"02d15f1ef2f4046430ccf864c7e0f2aeb3a570411d840193db3a154809966f32",
            "metrics":"f81d46df4f7f3c56a5f8cfcd41a8d0d18771008f7d4260e59f3364596d9bbc03"
        }.items():
            setattr(cls,key,a.saved("adaptive_v2_"+key+".csv",sha))

    def test_prior_weight_and_cutoff(self):
        n = hits = 0
        self.assertEqual(len(self.weeks),31)
        for r in self.weeks:
            w = int(r["block"])
            self.assertEqual((int(r["earlier_games"]),int(r["earlier_overs"])),(n,hits))
            if w>=8:
                self.assertLess(r["through"],r["first"])
                self.assertAlmostEqual(float(r["current_weight"]),n/(n+100))
                p = (hits+633/14)/(n+100)
            else:
                self.assertEqual(float(r["current_weight"]),0)
                p = 633/1400
            self.assertAlmostEqual(float(r["adaptive"]),p,places=14)
            self.assertAlmostEqual(float(r["prior_term"])+float(r["current_term"]),p)
            n += int(r["games"])
            hits += int(r["overs"])
        self.assertEqual(n,1398)

    def test_no_same_week_leakage(self):
        b = {w:[dict(total_goals=5,date=f"2024-11-{w:02d}")] for w in (7,8,9)}
        x = a.reconstruct(.4,b)
        b[8][0]["total_goals"] = 8
        y = a.reconstruct(.4,b)
        self.assertEqual(x[:2],y[:2])
        self.assertGreater(y[2]["reconstructed"],x[2]["reconstructed"])
        b[8][0]["date"] = b[7][0]["date"]
        with self.assertRaises(AssertionError):
            a.reconstruct(.4,b)

    def test_quote_gates(self):
        self.assertEqual(len({x["game_id"] for x in self.boards}),104)
        self.assertEqual(Counter(x["status"] for x in self.boards),
                         dict(REFERENCE_ONLY=30,DIFFERENT_LINE=72,BLOCKED_HISTORY=2))
        for x in self.boards:
            self.assertEqual((x["issuance"],x["replay"]),("UNVERIFIED","BLOCKED"))
            self.assertEqual(bool(x["market"]),x["archive_line"]=="6.5" and not int(x["missing"]))
            if x["missing"]!="0":
                self.assertEqual((x["block"],x["missing"],x["recent"]),("16","13","15"))
        self.assertEqual(Counter(x["timing"] for x in self.clocks),dict(NOT_STARTED=13,FINISHED=2))
        for x in self.clocks:
            c = dt.fromisoformat(x["capture"])
            if x["timing"]=="FINISHED":
                self.assertLess(dt.fromisoformat(x["end_minute_utc"])+timedelta(minutes=1),c)
            else:
                self.assertGreater(dt.fromisoformat(x["start_utc"]),c)

    def test_partial_minute_unverified(self):
        report = {k:self.clocks[0][k] for k in ("start_utc","end_minute_utc")}
        t = dt.fromisoformat(report["end_minute_utc"])+timedelta(seconds=30)
        result, = a.timing(t,["a"],{"a":dt.fromisoformat(report["start_utc"])},{"a":report})
        self.assertEqual(result["timing"],"END_UNVERIFIED")

    def test_week_sensitivity(self):
        weeks = [r for r in self.weeks if 8<=int(r["block"])<90]
        self.assertEqual(len(weeks),20)
        diffs = []
        for r in weeks:
            n,h = int(r["games"]),int(r["overs"])
            def loss(p):
                return -h*log(p)-(n-h)*log(1-p)
            diffs.append((loss(float(r["adaptive"]))-loss(633/1400),n))
        def weighted(items):
            return sum(x for x,n in items)/sum(n for x,n in items)
        omit = [weighted(diffs[:i]+diffs[i+1:]) for i in range(len(diffs))]
        m, = [r for r in self.metrics if r["sample"]=="Week 8+ regular" and r["method"]=="adaptive"]
        self.assertAlmostEqual(float(m["minus_fixed"]),weighted(diffs))
        self.assertAlmostEqual(float(m["equal_block_delta"]),mean(d/n for d,n in diffs))
        self.assertAlmostEqual(float(m["omit_low"]),min(omit))
        self.assertAlmostEqual(float(m["omit_high"]),max(omit))

    def test_archive_scope(self):
        for name,n in (("archive",30),("archive_active",13)):
            group = [x for x in self.boards if x["market"] and (name=="archive" or int(x["block"])>=8)]
            self.assertEqual(len(group),n)
            p = mean(float(x["market"]) for x in group)
            metric, = [x for x in self.metrics if x["sample"]==name and x["method"]=="market"]
            self.assertAlmostEqual(float(metric["p"]),p)
            self.assertEqual(int(metric["blocks"]),len({x["block"] for x in group}))
