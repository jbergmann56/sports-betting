"""Independent game joins, score-grid convolutions and distance-form scoring."""
from collections import defaultdict
from datetime import date, timedelta
from functools import reduce
import json
from math import exp, sqrt
import unittest
from zipfile import ZipFile

import numpy as np
from scipy.stats import t

import gs_count as gs
from count_forward import records
from count_recency import PARENT
from test_count_tie import team_grid


def read(suffix):
    return records((gs.HERE/f"gs_count_{suffix}.csv").read_bytes())


def distance_score(p,y):
    # E|X-y| - E|X-X'|/2 via the first moment below each support value.
    x = np.arange(len(p))
    return p@np.abs(x-y) - p@(x*np.cumsum(p)-np.cumsum(x*p))


class FullSlateCounts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        gs.local(gs.HERE/"../../decisions/2026-12-29-nhl-gs-count-protocol.md",gs.PROTOCOL)
        cls.rows = read("dates")
        original = records(gs.local(gs.HERE/"count_tie_predictions.csv",PARENT))
        cls.games = {r["game_id"]:r for r in original}
        cls.finals = defaultdict(list)
        with ZipFile(gs.HERE/"gs_v13_clubs.zip") as z:
            for name in z.namelist():
                for g in json.loads(z.read(name))["games"]:
                    if g["gameType"] in (2,3):
                        cls.finals[str(g["id"])].append((g["gameDate"],g["gameType"],
                            g["awayTeam"]["score"]+g["homeTeam"]["score"]))

    def test_goals_and_distributions(self):
        self.assertEqual(set(self.finals),set(self.games))
        self.assertEqual(len(self.rows),456)
        self.assertEqual(len({r["date"] for r in self.rows}),456)
        seen = []
        historical = defaultdict(list)
        for gid,pair in self.finals.items():
            self.assertEqual(len(pair),2)
            self.assertEqual(pair[0],pair[1])
            historical[int(gid[:4])+1].append(pair[0][2])
        for r in self.rows:
            year = int(r["year"])
            self.assertEqual(r["role"],{2024:"development",2025:"holdout_2025"}[year])
            d = date.fromisoformat(r["date"])
            self.assertEqual(r["week"],str(d-timedelta(days=d.weekday())))
            self.assertEqual(int(r["prior_year"]),year-1)
            ids = r["game_ids"].split("|")
            seen.extend(ids)
            n = len(ids)
            self.assertEqual(n,int(r["games"]))
            self.assertEqual(r["size"],"1-3" if n<4 else "4-7" if n<8 else "8+")
            self.assertLess(float(r["tail_bound"]),1e-12)
            grids,errors = [],[]
            hist = np.bincount(historical[year-1])/len(historical[year-1])
            self.assertEqual(len(historical[year-1]),1400)
            rate,y = 0.,0
            for gid in ids:
                day,phase,total = self.finals[gid][0]
                self.assertEqual((day,phase,int(gid[:4])+1),(r["date"],{"R":2,"P":3}[r["phase"]],year))
                a = self.games[gid]
                rate += float(a["EXP_mean"])
                errors.append(float(a["EXP_mean"])-total)
                grids.append(team_grid(float(a["EXP_reg"]))[0])
                y += total
            self.assertEqual(int(r["goals"]),y)
            cross = sum(a*b for i,a in enumerate(errors) for j,b in enumerate(errors) if i!=j)
            self.assertAlmostEqual(cross,float(r["cross_error"]),9)
            poisson = np.zeros(81*n)
            poisson[0] = exp(-rate)
            for i in range(1,len(poisson)):
                poisson[i] = poisson[i-1]*rate/i
            for name,p in (("poisson",poisson),("tie",reduce(np.convolve,grids)),
                           ("empirical",np.polynomial.polynomial.polypow(hist,n))):
                x = np.arange(len(p))
                m = p@x
                vals = [m,p@((x-m)**2),p@(x%2),*np.searchsorted(p.cumsum(),[.05,.95]),
                        distance_score(p,y),m-y,(m-y)**2]
                keys = ("mean","variance","odd","lo","hi","rps","error","squared")
                np.testing.assert_allclose(vals,[float(r[name+"_"+k]) for k in keys],atol=1e-9,rtol=0)
        self.assertCountEqual(seen,[gid for gid in self.finals if int(gid[:4])>=2023])

    def test_metrics_and_clusters(self):
        metrics = read("metrics")
        self.assertEqual(len(metrics),24)
        for r in metrics:
            label,k = r["group"],r["model"]
            subset = [x for x in self.rows if label in ("all",x["phase"],x["year"],x["size"])]
            self.assertEqual(len(subset),int(r["dates"]))
            def field(f):
                return np.array([float(x[f]) for x in subset])
            y = field("goals")
            lo,hi = field(k+"_lo"),field(k+"_hi")
            self.assertEqual(int(r["games"]),field("games").sum())
            self.assertEqual(int(r["below"]),(y<lo).sum())
            self.assertEqual(int(r["above"]),(y>hi).sum())
            checks = dict(odd_actual=y%2,actual=y,cross_error=field("cross_error"),
                          width=hi-lo,coverage=(y>=lo)&(y<=hi))
            for f in ("mean","odd","variance","rps","squared","error"):
                checks[f] = field(k+"_"+f)
            for f,values in checks.items():
                self.assertAlmostEqual(float(r[f]),np.mean(values),11)
        w = np.array([r["week"] for r in self.rows])
        self.assertEqual(len(set(w)),75)
        tests = sorted(read("tests"),key=lambda r:float(r["p_raw"]))
        self.assertCountEqual([x["pair"] for x in tests],["tie-poisson","empirical-poisson","tie-empirical"])
        floor = 0.
        for i,r in enumerate(tests):
            a,b = r["pair"].split("-")
            x = np.array([float(s[a+"_rps"])-float(s[b+"_rps"]) for s in self.rows])
            v = x-x.mean()
            se = sqrt(75/74*(v@(w[:,None]==w[None,:])@v))/len(v)
            p = 2*t.cdf(-abs(x.mean())/se,74)
            floor = max(floor,min(1.,(3-i)*p))
            omit = [x[w!=week].mean() for week in set(w)]
            np.testing.assert_allclose([float(r[k]) for k in ("mean","low","high","omit_min","omit_max","p_raw","holm")],
                [x.mean(),*t.interval(.95,74,loc=x.mean(),scale=se),min(omit),max(omit),p,floor],rtol=0,atol=1e-11)

    def test_future_and_bad_inputs(self):
        rows = [dict(r,year=int(r["year"])) for r in self.games.values()]
        goals = np.array([self.finals[r["game_id"]][0][2] for r in rows])
        for year in (2024,2025):
            changed = goals.copy()
            changed[[r["year"]>=year for r in rows]] += 5
            np.testing.assert_array_equal(gs.history(rows,goals,year),gs.history(rows,changed,year))
        with self.assertRaises(AssertionError):
            gs.project(rows[:-1],goals[:-1])
        with self.assertRaises(AssertionError):
            gs.aggregate(np.array([[.3,.8]]),0)
        with self.assertRaises(AssertionError):
            gs.aggregate(np.array([[.3,.7]]),1e-12)
        self.assertEqual(gs.score(np.array([0.,1.]),5)["rps"],4)
