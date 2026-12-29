"""Independent checks from official finals and frozen parent forecasts."""
from collections import defaultdict
from datetime import date
import json
from math import log, sqrt
import unittest
from zipfile import ZipFile

import numpy as np
from scipy.stats import t

from count_recency import HERE, PARENT, PROTOCOL, VARIANTS, adjust, local, records
from test_count_tie import team_grid


def read(name):
    return records((HERE/f"count_recency_{name}.csv").read_bytes())


class RecencyStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        local(HERE/"../../decisions/2026-12-29-nhl-count-recency-protocol.md",PROTOCOL)
        cls.rates = records(local(HERE/"count_tie_predictions.csv",PARENT))
        cls.forecasts = read("predictions")
        cls.finals = {}
        with ZipFile(HERE/"gs_v13_clubs.zip") as z:
            for name in z.namelist():
                for g in json.loads(z.read(name))["games"]:
                    if g["gameType"] in (2,3):
                        result = (g["awayTeam"]["score"]+g["homeTeam"]["score"],
                                  g["periodDescriptor"]["periodType"]!="REG")
                        assert cls.finals.setdefault(str(g["id"]),result)==result
        assert len(cls.finals)==len(cls.rates)==4198
        assert {r["game_id"] for r in cls.rates}==set(cls.finals)

    def test_cutoff_perturbation(self):
        # Day 202 is three days earlier. 203, 204, both games on 205 and 206 are unavailable.
        years = np.array([2023]*2+[2024]*7)
        days = np.array([1,30,201,202,203,204,205,205,206])
        means = np.array([6.]*9)
        y = np.arange(1,10)
        _,idx,base = adjust(years,days,means,y)
        changed = y.copy()
        changed[days>=203]+=10
        _,idx2,other = adjust(years,days,means,changed)
        np.testing.assert_array_equal(idx,idx2)
        for k in VARIANTS:
            np.testing.assert_array_equal(base[k][days[idx]<=205],other[k][days[idx]<=205])
            self.assertEqual(base[k][-2],base[k][-3])
        self.assertAlmostEqual(base["POOL"][-2],6*(600+10)/(600+24),13)
        self.assertNotEqual(base["DECAY60"][-1],other["DECAY60"][-1])
        self.assertEqual(base["PRIOR"][-1],other["PRIOR"][-1])

    def test_histories(self):
        # Aggregate at source date, then independently weight date totals using calendar days.
        origin = date(2022,1,1)
        daily = defaultdict(lambda:np.zeros(3))
        for r in self.rates:
            y,_ = self.finals[r["game_id"]]
            day = (date.fromisoformat(r["date"])-origin).days
            daily[int(r["year"]),day] += [1,y,float(r["EXP_mean"])]
        calendar = np.array(list(daily))
        totals = np.array(list(daily.values()))
        history = read("history")
        self.assertEqual(len(history),456*3)
        factors = {}
        for r in history:
            year = int(r["year"])
            d = (date.fromisoformat(r["date"])-origin).days
            prior = calendar[:,0]==year-1
            current = (calendar[:,0]==year)&(calendar[:,1]<=d-3)
            ok = prior if r["model"]=="PRIOR" else prior|current
            latest = calendar[ok,1].max()
            self.assertLessEqual(latest,d-3)
            self.assertEqual((date.fromisoformat(r["history_through"])-origin).days,latest)
            w = np.exp(np.log(2.)*(calendar[ok,1]-d)/60) if r["model"]=="DECAY60" else np.ones(ok.sum())
            n,y,m = totals[ok].T
            volume = sum(w*n)
            obs,exposure = sum(w*y),sum(w*m)
            ratio = (600+obs)/(600+exposure)
            factors[r["date"],r["model"]] = ratio
            checks = ["weight","weighted_goals","weighted_parent","effective_n","prior_share","current_share",
                      "multiplier","prior_games","current_games","games_today"]
            share=sum(w*n*prior[ok])/volume
            expected = [volume,obs,exposure,volume**2/sum(w*w*n),share,1-share,ratio,
                        n[prior[ok]].sum(),n[current[ok]].sum(),daily[year,d][0]]
            np.testing.assert_allclose([float(r[f]) for f in checks],expected,atol=1e-12,rtol=1e-12)
        self.assertEqual(len(factors),len(history))
        parent = {r["game_id"]:r for r in self.rates if r["year"]!="2023"}
        for row in self.forecasts:
            source = parent.pop(row["game_id"])
            self.assertEqual(row["role"],"holdout_2025" if row["year"]=="2025" else "development")
            for f in ("date","week","phase","year","EXP_mean","EXP_reg","EXP_tie","EXP_six","EXP_seven"):
                self.assertEqual(row[f],source[f])
            for k in VARIANTS:
                self.assertAlmostEqual(float(row[k+"_mean"]),
                    factors[row["date"],k]*float(source["EXP_mean"]),11)
        self.assertFalse(parent)

    def test_score_grid_and_week_tests(self):
        groups = defaultdict(list)
        predictions = self.forecasts
        for i,r in enumerate(predictions):
            groups[date.fromisoformat(r["date"]).isocalendar()[:2]].append(i)
        self.assertEqual(len(groups),75)
        self.assertEqual(len(predictions),2798)
        metrics = {(r["group"],r["model"]):r for r in read("metrics")}
        losses={}
        for k in ("EXP","PRIOR","POOL","DECAY60"):
            all_scores = []
            subset = defaultdict(list)
            errors = []
            for row in predictions:
                mu = float(row[k+"_mean"])
                y,end = self.finals[row["game_id"]]
                grid,tie = team_grid(float(row[k+"_reg"]))
                errors.append([grid.sum()-1,grid@np.arange(len(grid))-mu,tie-float(row[k+"_tie"]),
                               grid[6]-float(row[k+"_six"]),grid[7]-float(row[k+"_seven"])])
                self.assertGreaterEqual(grid.min(),0.)
                score = -log(grid[y])
                all_scores.append(score)
                labels = ["playoffs"] if row["phase"]=="P" else [
                    "regular","first7" if int(row["analysis_week"])<=7 else "later"]
                v = [y,mu,mu-y,(mu-y)**2,score,y==6,grid[6],y==7,grid[7],end,tie]
                for name in ("primary",row["year"]):
                    subset[name].append(v)
                    for label in labels:
                        subset[name+"_"+label].append(v)
            self.assertLess(np.max(np.abs(errors)),1e-10)
            losses[k]=np.array(all_scores)
            for group,values in subset.items():
                m = metrics.pop((group,k))
                self.assertEqual(int(m["games"]),len(values))
                stats=np.mean(values,axis=0)
                stats[3]=sqrt(stats[3])
                fields=("observed","forecast","bias","rmse","log_loss","observed6","predicted6",
                        "observed7","predicted7","observed_tie","predicted_tie")
                np.testing.assert_allclose([float(m[f]) for f in fields],stats,atol=1e-12,rtol=0)
        self.assertFalse(metrics)
        tests=sorted(read("tests"),key=lambda r:float(r["p_raw"]))
        self.assertEqual(len(tests),5)
        self.assertEqual({r["pair"] for r in tests},
                         {"PRIOR-EXP","POOL-EXP","DECAY60-EXP","POOL-PRIOR","DECAY60-POOL"})
        floor=0.
        for i,r in enumerate(tests):
            a,b=r["pair"].split("-")
            x=losses[a]-losses[b]
            sums=[(len(idx),x[idx].sum()) for idx in groups.values()]
            mean=x.mean()
            se=sqrt(75/74*sum((s-n*mean)**2 for n,s in sums))/len(x)
            omitted=[(x.sum()-s)/(len(x)-n) for n,s in sums]
            p=2*t.cdf(-abs(mean/se),74)
            floor=max(floor,min(1.,p*(5-i)))
            np.testing.assert_allclose([float(r[f]) for f in ("mean","low","high","omit_min","omit_max","p_raw","holm")],
                [mean,*t.interval(.95,74,loc=mean,scale=se),min(omitted),max(omitted),p,floor],atol=1e-11,rtol=0)

class RecencyClocks(unittest.TestCase):
    def test_end_minute(self):
        from datetime import datetime,timedelta,timezone
        from count_recency_clock import available
        start = datetime(2024,10,9,2,tzinfo=timezone.utc)
        finish = start+timedelta(hours=2,minutes=52)
        self.assertFalse(available(start,start))
        self.assertFalse(available(start,finish+timedelta(seconds=59),finish))
        self.assertTrue(available(start,finish+timedelta(seconds=60),finish))
        with self.assertRaises(ValueError):
            available(start,finish)
        self.assertTrue(available(start,start+timedelta(hours=25)))

    def test_archive_cutoffs(self):
        from count_recency_clock import audit,table
        rows = audit()
        self.assertEqual(table(rows),(HERE/"count_recency_clock.csv").read_text(encoding="utf8"))
        self.assertEqual(len(rows),243)
        self.assertTrue(all(r["issuance"]=="UNVERIFIED" and r["replay"]=="BLOCKED" for r in rows))
        self.assertEqual(sum(r["parent_pass"] for r in rows),199)
        self.assertEqual(sum(r["pool_decay_pass"] for r in rows),190)
        self.assertEqual(sum(r["pool_decay_pass"] for r in rows if r["edition"]=="selected"),163)
        dropped = {(r["game_id"],r["capture_utc"]) for r in rows if r["prior_pass"]!=r["pool_decay_pass"]}
        self.assertEqual(dropped,{(g,t) for g in ("2024020003","2024020004","2024020005")
                                  for t in ("20240830183136","20240907174241","20241002162329")})
        for r in rows:
            if (r["game_id"],r["capture_utc"]) in dropped:
                self.assertEqual(r["pending"],"2024020001 2024020002")
                self.assertNotEqual(r["edition"],"selected")
            if r["checked_end_minutes"]:
                self.assertEqual(r["checked_end_minutes"],"2024020003 2024020004 2024020005")
