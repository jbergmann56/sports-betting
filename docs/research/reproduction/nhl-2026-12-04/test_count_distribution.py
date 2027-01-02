"""Recompute score, calibration and week uncertainty directly from retained club finals."""
from collections import Counter, defaultdict
from datetime import date
import json
from math import exp, factorial, log, sqrt
import unittest
from zipfile import ZipFile

import numpy as np
from scipy.stats import t

from count_distribution import HERE, FITS, PINS, PROTOCOL, count, local, records, verify_team


def load(kind):
    return records((HERE/f"count_distribution_{kind}.csv").read_bytes())


def mass(n, rate):
    return exp(-rate)*rate**n/factorial(n)


class Distribution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load("rates")
        cls.finals = {}
        receipts = json.loads(local(HERE/"gs_v13_receipts.json",PINS["gs_v13_receipts.json"]))
        with ZipFile(HERE/"gs_v13_clubs.zip") as z:
            for src in receipts:
                games = json.loads(count.checked(z.read(src["file"]),src["sha256"]))["games"]
                for g in games:
                    if g["gameType"] in (2,3):
                        a,b = g["awayTeam"]["score"],g["homeTeam"]["score"]
                        result = g["gameDate"],a+b,g["gameOutcome"]["lastPeriodType"],abs(a-b)
                        assert cls.finals.setdefault(str(g["id"]),result) == result

    def test_identity_and_overlap(self):
        local(HERE/"../../decisions/2026-12-29-nhl-count-distribution-protocol.md",PROTOCOL)
        manifest = json.loads(local(HERE/"count_forward_fits.json",FITS))
        prior = records(local(HERE/"count_forward_predictions.csv",manifest["prediction_sha256"]))
        indexed = {r["game_id"]:r for r in self.rows}
        self.assertEqual(set(indexed),set(self.finals))
        self.assertEqual(len(indexed),4198)
        self.assertEqual(len(self.rows),4198)
        self.assertEqual(len(prior),175)
        for r in prior:
            for k in ("EXP","ONE"):
                self.assertAlmostEqual(float(indexed[r["game_id"]][k]),float(r[k+"_mu"]),12)
        for row in self.rows:
            self.assertEqual(self.finals[row["game_id"]][0],row["date"])
            self.assertEqual(int(row["year"]),int(row["game_id"][:4])+1)
            self.assertEqual(row["phase"],{"02":"R","03":"P"}[row["game_id"][4:6]])
            if row["year"] == "2023":
                self.assertEqual(row["EXP"],row["ONE"])

    def test_no_same_day_form(self):
        row = dict(home_games_before=1,home_history_through="2024-11-02",date="2024-11-02")
        with self.assertRaises(AssertionError):
            verify_team(row,"home",[("2024-11-02",3,1)])

    def test_scores_and_inference(self):
        rows = [r for r in self.rows if r["year"] in ("2024","2025")]
        self.assertEqual(len(rows),2798)
        totals = np.array([self.finals[r["game_id"]][1] for r in rows])
        blocks = defaultdict(list)
        for i,r in enumerate(rows):
            blocks[date.fromisoformat(r["date"]).isocalendar()[:2]].append(i)
        self.assertEqual(len(blocks),75)
        metrics = {r["method"]:r for r in load("metrics") if r["group"]=="primary"}
        self.assertEqual(set(metrics),{"EXP","ONE","constant"})
        delta = {}
        for k in ("constant","EXP","ONE"):
            mu = np.array([float(r[k]) for r in rows])
            loss = np.array([-log(mass(int(n),m)) for n,m in zip(totals,mu)])
            p6,p7 = [np.array([mass(n,m) for m in mu]) for n in (6,7)]
            for m in (min(mu),max(mu)):
                self.assertAlmostEqual(sum(mass(j,m) for j in range(100)),1.,13)
            m = metrics[k]
            np.testing.assert_allclose([float(m[f]) for f in ("mean_goals","variance","mean_rate",
                "squared_error_over_rate","log_loss","observed6","forecast6","observed7","forecast7")],
                [totals.mean(),totals.var(),mu.mean(),np.mean((totals-mu)**2/mu),loss.mean(),
                 np.mean(totals==6),p6.mean(),np.mean(totals==7),p7.mean()],atol=1e-13,rtol=0)
            if k=="constant":
                base=loss
            else:
                delta[k+"_loss"]=loss-base
                delta[k+"_six"]=p6-(totals==6)
                delta[k+"_seven"]=p7-(totals==7)
        tests = sorted(load("tests"),key=lambda r:float(r["p_raw"]))
        self.assertEqual({r["test"] for r in tests},set(delta))
        self.assertEqual(len(tests),6)
        floor=0.
        for i,r in enumerate(tests):
            x=delta[r["test"]]
            sums=[(len(ids),x[ids].sum()) for ids in blocks.values()]
            mean=x.sum()/len(x)
            se=sqrt(75/74*sum((s-n*mean)**2 for n,s in sums))/len(x)
            p=2*t.cdf(-abs(mean/se),74)
            floor=max(floor,min(1.,(6-i)*p))
            omit=[(x.sum()-s)/(len(x)-n) for n,s in sums]
            np.testing.assert_allclose([float(r[f]) for f in ("mean","low","high","omit_min","omit_max")],
                [mean,*t.interval(.95,74,loc=mean,scale=se),min(omit),max(omit)],atol=1e-13,rtol=0)
            np.testing.assert_allclose([float(r["p_raw"]),float(r["holm"])],[p,floor],rtol=1e-10,atol=0)

    def test_descriptive_finish_breakdown(self):
        counts=Counter()
        for r in self.rows:
            _,n,end,margin=self.finals[r["game_id"]]
            if end in ("OT","SO"):
                self.assertEqual(margin,1)
            if r["year"] in ("2024","2025") and n in (6,7):
                counts[n,end]+=1
        self.assertEqual(counts,{(6,"REG"):322,(7,"REG"):360,(7,"OT"):129,(7,"SO"):53})
