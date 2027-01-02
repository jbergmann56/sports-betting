"""Independent equal-team score grid checks using retained NHL club data."""
from collections import defaultdict
from datetime import date
import json
from math import exp, factorial, log, sqrt
import unittest
from zipfile import ZipFile

import numpy as np
from scipy.stats import t

from count_tie import HERE, VERSIONS, distribution, inputs, records


def read(name):
    return records((HERE/f"count_tie_{name}.csv").read_bytes())


def team_grid(rate):
    # Independent team PMFs on 0..40 cover the checked range. Move diagonal pairs.
    one = np.empty(41)
    one[0] = exp(-rate/2)
    one[1:] = one[0]*np.cumprod((rate/2)/np.arange(1,41))
    final = np.zeros(82)
    final[:-1] = np.convolve(one,one)
    tied = one**2
    final[::2] -= tied
    final[1::2] += tied
    return final,tied.sum()


class TieStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = inputs()
        cls.rates = read("predictions")
        cls.outcome = {}
        with ZipFile(HERE/"gs_v13_clubs.zip") as z:
            for name in z.namelist():
                for g in json.loads(z.read(name))["games"]:
                    if g["gameType"] in (2,3):
                        a,h = g["awayTeam"]["score"],g["homeTeam"]["score"]
                        finish = g["periodDescriptor"]["periodType"]
                        if finish != "REG":
                            assert abs(a-h)==1
                        result = g["gameDate"],a+h,finish
                        assert cls.outcome.setdefault(str(g["id"]),result) == result

    def test_bounds_and_all_counts(self):
        for bad in (0.,1.,-1.,float("nan"),float("inf")):
            with self.assertRaises(ValueError):
                distribution([bad])
        with self.assertRaises(AssertionError):
            distribution([6.],limit=4)
        reg,tie,mass = distribution([1.1,4.,6.5,10.,14.])
        for i,r in enumerate(reg):
            grid,q = team_grid(r)
            self.assertAlmostEqual(q,tie[i],13)
            np.testing.assert_allclose(grid[:81],mass[i],rtol=0,atol=1e-13)
            self.assertEqual(mass[i,0],0.)

    def test_frozen_overlap_and_finish(self):
        self.assertEqual(len(self.rates),4198)
        self.assertEqual({r["game_id"] for r in self.rates},set(self.outcome))
        for p,r in zip(self.parent,self.rates,strict=True):
            for col in ("game_id","year","date","phase","week"):
                self.assertEqual(p[col],r[col])
            self.assertEqual(self.outcome[r["game_id"]][0],r["date"])
            for k in VERSIONS:
                self.assertEqual(float(p[k]),float(r[k+"_mean"]))

    def test_distributions_and_scores(self):
        primary = [r for r in self.rates if r["year"] in ("2024","2025")]
        self.assertEqual(len(primary),2798)
        groups = defaultdict(list)
        for i,row in enumerate(primary):
            groups[date.fromisoformat(row["date"]).isocalendar()[:2]].append(i)
        self.assertEqual(len(groups),75)
        deltas = {}
        for k in VERSIONS:
            metrics = {r["group"]:r for r in read("metrics") if r["method"]==k}
            summaries = defaultdict(list)
            samples = []
            errors = []
            for row in self.rates:
                m,r,q,six,seven,odd = [float(row[k+"_"+f]) for f in
                                        ("mean","reg","tie","six","seven","odd")]
                grid,tied = team_grid(r)
                errors.append([1-grid.sum(),grid@np.arange(len(grid))-m,tied-q,grid[6]-six,
                               grid[7]-seven,grid[1::2].sum()-odd])
                self.assertEqual(grid[0],0.)
                self.assertGreaterEqual(min(grid),0.)
                _,y,period = self.outcome[row["game_id"]]
                loss = -log(grid[y])
                base = -log(exp(-m)*m**y/factorial(y))
                v = [base,loss,q,period!="REG",six,y==6,seven,y==7,odd,y%2]
                year = row["year"]
                if year in ("2024","2025"):
                    samples.append([loss-base,six-(y==6),seven-(y==7)])
                for key in ([year,"primary"] if year!="2023" else [year]):
                    summaries[key].append(v)
                    summaries[key+"_"+row["phase"]].append(v)
            self.assertLess(np.max(np.abs(errors)),1e-10)
            self.assertEqual(set(metrics),set(summaries))
            for key,values in summaries.items():
                cols = ("parent_loss","loss","forecast_tie","observed_tie","forecast6",
                        "observed6","forecast7","observed7","forecast_odd","observed_odd")
                np.testing.assert_allclose([float(metrics[key][c]) for c in cols],
                                           np.mean(values,axis=0),rtol=0,atol=1e-12)
            for col,kind in enumerate(("loss","six","seven")):
                deltas[k+"_"+kind] = np.array(samples)[:,col]
        tests = sorted(read("tests"),key=lambda r:float(r["p_raw"]))
        self.assertEqual(len(tests),6)
        self.assertEqual(set(deltas),{r["test"] for r in tests})
        floor = 0.
        for i,row in enumerate(tests):
            x = deltas[row["test"]]
            sums = [(len(ids),x[ids].sum()) for ids in groups.values()]
            avg = x.mean()
            se = sqrt(75/74*sum((s-n*avg)**2 for n,s in sums))/len(x)
            p = 2*t.cdf(-abs(avg/se),74)
            floor = max(floor,min(1.,(6-i)*p))
            omit = [(x.sum()-s)/(len(x)-n) for n,s in sums]
            np.testing.assert_allclose([float(row[f]) for f in ("mean","low","high","omit_min","omit_max")],
               [avg,*t.interval(.95,74,loc=avg,scale=se),min(omit),max(omit)],rtol=0,atol=1e-12)
            np.testing.assert_allclose([float(row["p_raw"]),float(row["holm"])],[p,floor],rtol=1e-10,atol=0)
