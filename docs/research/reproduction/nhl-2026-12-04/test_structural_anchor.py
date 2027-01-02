"""Recompute the original season rates, sample role, diagnostics and six paired tests independently."""
from collections import defaultdict
from datetime import date
import json
from math import fsum, log, log1p, sqrt
import unittest
from zipfile import ZipFile

import numpy as np
from scipy.special import expit, logit
from scipy.stats import t

import structural_anchor as study
from count_forward import HERE, local, records


def read(suffix):
    return records((HERE/f"structural_anchor_{suffix}.csv").read_bytes())


def loss(row,name):
    p = float(row[name])
    return -log(p) if row["observed"]=="1" else -log1p(-p)


class OriginalComparison(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        local(HERE/"../../decisions/2026-12-29-nhl-structural-anchor-protocol.md",study.PROTOCOL)
        cls.games = records(local(HERE/"structural_anchor_games.csv",
            "62cb4891bef695b15355da6ba5cd6d1eb697d682a79d5e5b1a041ae5f066e237"))
        cls.samples = defaultdict(list)
        for row in cls.games:
            cls.samples[row["year"],row["market"]].append(row)

    def test_official_prior_rates_and_targets(self):
        clubs = defaultdict(list)
        with ZipFile(HERE/"gs_v13_clubs.zip") as z:
            for filename in z.namelist():
                for g in json.loads(z.read(filename))["games"]:
                    if g["gameType"] in (2,3):
                        a,h = g["awayTeam"]["score"],g["homeTeam"]["score"]
                        clubs[str(g["id"])].append((g["gameDate"],dict(ML=h>a,PL=h>=a+2,OU=a+h>6)))
        self.assertEqual(len(clubs),4198)
        for a,b in clubs.values():
            self.assertEqual(a,b)
        self.assertEqual(len(self.samples),6)
        for (y,k),part in self.samples.items():
            self.assertIn(y,("2024","2025"))
            self.assertCountEqual([r["game_id"] for r in part],[gid for gid in clubs if int(gid[:4])==int(y)-1])
            prior = [a[1][k] for gid,(a,b) in clubs.items() if int(gid[:4])==int(y)-2]
            self.assertEqual(len(prior),1400)
            for r in part:
                day,results = clubs[r["game_id"]][0]
                self.assertEqual(day,r["date"])
                self.assertEqual(results[k],r["observed"]=="1")
                self.assertAlmostEqual(float(r["rate"]),sum(prior)/len(prior),9)
                self.assertEqual(int(r["fit_through"]),int(y)-1)
                self.assertEqual(r["schema"],"1" if k=="ML" else "0")
                self.assertEqual(r["role"],"Forward validation" if y=="2024" else "2025 final test")
                self.assertEqual(date.fromisoformat(r["week"]).weekday(),0)
                self.assertEqual(date.fromisoformat(day).isocalendar()[:2],date.fromisoformat(r["week"]).isocalendar()[:2])

    def test_original_selection_overlap_and_folds(self):
        indexed = {(r["game_id"],r["market"]):r for r in self.games}
        matched = records(local(HERE/"structural_calibration_pairs.csv",
            "561e1b89347d14159738bab08c795a66486f8a13d29f769b939c6d00470cb2f8"))
        self.assertEqual(len(matched),326)
        for r in matched:
            a = indexed[r["game_id"],r["market"]]
            self.assertEqual(float(a["structural"]),float(r["forecast"]))
            self.assertEqual((a["date"],a["observed"]),(r["date"],r["observed"]))
        n,prev = 1200,1200
        folds = read("folds")
        self.assertEqual(len(folds),5)
        for year,r in enumerate(folds,2021):
            self.assertEqual(int(r["year"]),year)
            self.assertEqual((int(r["fit_games"]),int(r["calibration_games"]),int(r["prior_games"])),(n,n-1200,prev))
            self.assertEqual(int(r["fields"]),39)
            self.assertLess(float(r["max_error"]),1e-8)
            prev = int(r["games"])
            n += prev
        self.assertEqual(n-1200,6551)

    def test_diagnostics(self):
        summaries = read("summary")
        self.assertCountEqual([(s["year"],s["market"],s["model"]) for s in summaries],
                              [(y,k,m) for y,k in self.samples for m in ("anchor","structural","rate")])
        for s in summaries:
            part = self.samples[s["year"],s["market"]]
            key = s["model"]
            y = np.array([int(r["observed"]) for r in part])
            p = np.array([float(r[key]) for r in part])
            self.assertEqual(int(s["games"]),len(part))
            self.assertEqual(int(s["weeks"]),len({r["week"] for r in part}))
            self.assertEqual(int(s["dates"]),len({r["date"] for r in part}))
            self.assertAlmostEqual(float(s["log_loss"]),fsum(loss(r,key) for r in part)/len(part),13)
            self.assertAlmostEqual(float(s["observed"]),sum(y)/len(y),13)
            self.assertAlmostEqual(float(s["predicted"]),fsum(p)/len(y),13)
            self.assertAlmostEqual(float(s["bias"]),(fsum(p)-sum(y))/len(y),13)
            self.assertAlmostEqual(float(s["brier"]),np.dot(y-p,y-p)/len(y),13)
            if key=="rate":
                self.assertEqual((s["intercept"],s["slope"]),("",""))
            else:
                x = logit(p)
                residual = y-expit(float(s["intercept"])+float(s["slope"])*x)
                self.assertAlmostEqual(fsum(residual),0,8)
                self.assertAlmostEqual(np.dot(x,residual),0,8)

    def test_six_historical_contrasts(self):
        tests = read("tests")
        self.assertCountEqual([(r["year"],r["market"],r["baseline"]) for r in tests],
                              [("2025",k,m) for k in ("ML","PL","OU") for m in ("anchor","rate")])
        for r in tests:
            groups = defaultdict(list)
            for game in self.samples["2025",r["market"]]:
                groups[date.fromisoformat(game["date"]).isocalendar()[:2]].append(
                    loss(game,"structural")-loss(game,r["baseline"]))
            self.assertEqual(len(groups),37)
            total = fsum(map(fsum,groups.values()))
            avg = total/1398
            omitted = [(total-fsum(v))/(1398-len(v)) for v in groups.values()]
            variance = fsum(((a-avg)*(1-len(v)/1398))**2 for a,v in zip(omitted,groups.values()))*37/36
            half = t.isf(.025,36)*sqrt(variance)
            for key,value in dict(mean=avg,low=avg-half,high=avg+half,omit_min=min(omitted),omit_max=max(omitted),
                                  p_raw=2*t.cdf(-abs(avg)/sqrt(variance),36)).items():
                self.assertAlmostEqual(float(r[key]),value,11)
        ordered = sorted(tests,key=lambda r:float(r["p_raw"]))
        for i,r in enumerate(ordered):
            adjusted = min(1.,max((6-j)*float(ordered[j]["p_raw"]) for j in range(i+1)))
            self.assertAlmostEqual(float(r["holm"]),adjusted,12)

    def test_contract_edges(self):
        self.assertEqual(study.outcomes(4,3),dict(ML=1,PL=0,OU=1))
        self.assertEqual(study.outcomes(4,2),dict(ML=1,PL=1,OU=0))
        self.assertEqual(study.outcomes(2,5),dict(ML=0,PL=0,OU=1))
        with self.assertRaises(AssertionError):
            study.outcomes(3,3)
