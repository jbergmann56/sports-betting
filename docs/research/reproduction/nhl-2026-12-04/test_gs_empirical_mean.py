"""Independent calibration checks for the historical mean-matched goal model."""
from collections import defaultdict
from datetime import date,timedelta
from functools import reduce
from math import sqrt
import unittest

import numpy as np
from scipy.optimize import bisect
from scipy.stats import t

import gs_empirical_mean as study
from count_forward import HERE, records, local
from count_recency import PARENT
from count_tie import inputs,outcomes
from gs_count_clock import DATES
from test_gs_count import distance_score


def read(k):
    return records((HERE/f"gs_empirical_mean_{k}.csv").read_bytes())


class MeanMatching(unittest.TestCase):
    def test_probabilities_and_dates(self):
        local(HERE/"../../decisions/2026-12-29-nhl-gs-empirical-mean-protocol.md",study.PROTOCOL)
        games = records(local(HERE/"count_tie_predictions.csv",PARENT))
        raw = inputs()
        goals = dict(zip((g["game_id"] for g in raw),outcomes(raw)[0],strict=True))
        ids = {g["game_id"]:g for g in games if int(g["year"])>=2024}
        prior = defaultdict(list)
        for gid,y in goals.items():
            prior[int(gid[:4])+2].append(y)
        priors = {yr:np.bincount(prior[yr])/1400 for yr in (2024,2025)}
        by_game = {}
        for row in read("games"):
            gid = row["game_id"]
            g = ids.pop(gid)
            self.assertEqual((g["year"],g["date"]),(row["year"],row["date"]))
            self.assertEqual(int(row["prior_year"])+1,int(g["year"]))
            p = priors[int(g["year"])]
            x = np.arange(len(p))
            m = float(g["EXP_mean"])
            self.assertEqual(m,float(row["mean"]))
            # Solve the unnormalized moment equation independently by bisection.
            b = bisect(lambda v: ((x-m)*p)@np.exp(v*x),-2,2,xtol=1e-14)
            weights = p*np.exp(b*x)
            q = weights/weights.sum()
            actual = np.array(list(map(float,row["probabilities"].split("|"))))
            np.testing.assert_allclose(actual,q,atol=1e-12,rtol=0)
            np.testing.assert_array_equal(actual==0,p==0)
            slope = np.diff(np.log(actual[p>0]/p[p>0]))/np.diff(x[p>0])
            self.assertLess(np.max(abs(slope-b)),1e-11)
            self.assertAlmostEqual(b,float(row["slope"]),11)
            self.assertAlmostEqual(actual@x,m,10)
            self.assertAlmostEqual(q@(x*x)-m*m,float(row["variance"]),10)
            by_game[gid]=q
        self.assertFalse(ids)
        self.assertEqual(len(by_game),2798)
        dates = records(local(HERE/"gs_count_dates.csv",DATES))
        for r,parent in zip(read("dates"),dates,strict=True):
            for k in ("year","date","role","week","phase","size","games","goals","poisson_rps","tie_rps","empirical_rps"):
                self.assertEqual(r[k],parent[k])
            group = parent["game_ids"].split("|")
            y = sum(goals[gid] for gid in group)
            self.assertEqual(y,int(r["goals"]))
            mass = reduce(np.convolve,[by_game.pop(gid) for gid in group])
            k = np.arange(len(mass))
            mu = float(parent["tie_mean"])
            self.assertAlmostEqual(mass@k,mu,9)
            expected = [mu,mass@((k-mu)**2),mass@(k%2),*np.searchsorted(mass.cumsum(),[.05,.95]),
                        distance_score(mass,y),mu-y,(mu-y)**2]
            cols = ("mean","variance","odd","lo","hi","rps","error","squared")
            np.testing.assert_allclose([float(r[k]) for k in cols],expected,rtol=0,atol=1e-9)
        self.assertFalse(by_game)

    def test_summary_and_inference(self):
        dates = read("dates")
        self.assertEqual(len(dates),456)
        summary = read("summary")
        self.assertCountEqual([s["group"] for s in summary],["all","2024","2025","R","P","1-3","4-7","8+"])
        for r in summary:
            rows = [d for d in dates if r["group"] in ("all",d["year"],d["phase"],d["size"])]
            def col(k):
                return np.array([float(x[k]) for x in rows])
            lo,hi,y = col("lo"),col("hi"),col("goals")
            self.assertEqual(len(rows),int(r["dates"]))
            self.assertEqual(col("games").sum(),int(r["games"]))
            self.assertEqual(int(r["below"]),(y<lo).sum())
            self.assertEqual(int(r["above"]),(y>hi).sum())
            fields = dict(actual=y,odd_actual=y%2,coverage=(y>=lo)&(y<=hi),width=hi-lo)
            fields.update({f:col(f) for f in ("mean","variance","odd","rps","error","squared")})
            fields.update({"vs_"+k:col("rps")-col(k+"_rps") for k in ("tie","poisson","empirical")})
            for f,z in fields.items():
                self.assertAlmostEqual(float(r[f]),z.mean(),10)
        days = [date.fromisoformat(r["date"]) for r in dates]
        w = np.array([d-timedelta(days=d.weekday()) for d in days])
        self.assertEqual(len(set(w)),75)
        tests = sorted(read("tests"),key=lambda t:float(t["p_raw"]))
        self.assertCountEqual([r["baseline"] for r in tests],["tie","poisson","empirical"])
        floor = 0.
        for j,r in enumerate(tests):
            x = np.array([float(d["rps"])-float(d[r["baseline"]+"_rps"]) for d in dates])
            u = x-x.mean()
            se = sqrt(75/74*(u@(w[:,None]==w[None,:])@u))/len(x)
            p = 2*t.cdf(-abs(x.mean())/se,74)
            floor = max(floor,min(1.,(3-j)*p))
            omitted = [x[w!=week].mean() for week in set(w)]
            np.testing.assert_allclose([float(r[k]) for k in ("mean","low","high","omit_min","omit_max","p_raw","holm")],
                [x.mean(),*t.interval(.95,74,loc=x.mean(),scale=se),min(omitted),max(omitted),p,floor],rtol=0,atol=1e-11)

    def test_unreachable_or_invalid(self):
        for v in (0,1,3,4,np.nan):
            with self.assertRaises(ValueError):
                study.tilt([0,.2,0,.8],v)
        for p in ([0.,0.,0.],[.5,-.2,.7],[0.,np.nan,1.]):
            with self.assertRaises(ValueError):
                study.tilt(p,1.)
        np.testing.assert_allclose(study.tilt([0,.2,0,.8],2.)[1],[0,.5,0,.5],atol=1e-12)
