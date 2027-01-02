"""Independent calendar cuts, probability equations and historical score checks."""
from collections import defaultdict
from datetime import date,timedelta
from math import exp,fsum,log,log1p,sqrt
import unittest

import numpy as np
from scipy.stats import t
import anchor_season as model
from count_forward import HERE,local,records


def read(k):
    return records((HERE/f"anchor_season_{k}.csv").read_bytes())


def loss(r,k):
    return -log(float(r[k])) if r["observed"]=="1" else -log1p(-float(r[k]))


def shifted(p,b):
    odds = p/(1-p)*exp(float(b))
    return odds/(1+odds)


class SeasonCalibration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        local(HERE/"../../decisions/2026-12-29-nhl-anchor-season-protocol.md",model.PROTOCOL)
        cls.rows = records(local(HERE/"anchor_season_games.csv",
            "d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d"))
        seed = records(local(HERE/"anchor_season_seed.csv",
            "fed87195f24ad16517cb0d0450eea9da50adc25ba4febad23d59a47496e0fcfa"))
        cls.samples = defaultdict(list)
        for r in seed+cls.rows:
            cls.samples[int(r["year"]),r["market"]].append(r)

    def test_sample_and_unmodified_reference(self):
        ref = records(local(HERE/"structural_anchor_games.csv",model.GAMES))
        keys = ("game_id","year","market","date","week","observed","anchor")
        def rows(group):
            return [tuple(r[k] for k in keys) for r in group]
        self.assertCountEqual(rows(ref),rows(self.rows))
        self.assertEqual(len(self.samples),9)
        for (year,k),group in self.samples.items():
            self.assertEqual(len(group),1398 if year==2025 else 1400)
            self.assertEqual(len(group),len({r["game_id"] for r in group}))
            self.assertTrue(all(int(r["game_id"][:4])==year-1 for r in group))

    def test_every_date_balances_prior_and_eligible_results(self):
        dates = read("dates")
        self.assertEqual(len(dates),1368)
        seen = set()
        for year in (2024,2025):
            for k in ("ML","PL","OU"):
                prior = self.samples[year-1,k]
                current = self.samples[year,k]
                def arrays(group):
                    return np.array([float(r["anchor"]) for r in group]),np.array([int(r["observed"]) for r in group])
                p,y = arrays(prior)
                q,z = arrays(current)
                days = np.array([date.fromisoformat(r["date"]).toordinal() for r in current])
                shifts = set()
                for f in dates:
                    if (int(f["year"]),f["market"])!=(year,k):
                        continue
                    day = date.fromisoformat(f["date"])
                    mask = (day.toordinal()-days)>=7
                    today = np.flatnonzero(days==day.toordinal())
                    self.assertEqual(len(today),int(f["games"]))
                    self.assertEqual(int(f["prior_games"]),len(prior))
                    self.assertEqual(f["prior_through"],max(r["date"] for r in prior))
                    self.assertEqual(f["cutoff_inclusive"],str(day-timedelta(days=7)))
                    self.assertEqual(int(f["current_games"]),int(mask.sum()))
                    latest = str(date.fromordinal(max(days[mask]))) if mask.any() else f["prior_through"]
                    self.assertEqual(f["through"],latest)
                    a,b = f["prior_shift"],f["update_shift"]
                    shifts.add(a)
                    self.assertAlmostEqual(np.sum(y-shifted(p,a)),0,8)
                    balance = 100*np.mean(y-shifted(p,b))+np.sum(z[mask]-shifted(q[mask],b))
                    self.assertAlmostEqual(balance,0,8)
                    for i in today:
                        r = current[i]
                        self.assertNotIn((k,r["game_id"]),seen)
                        seen.add((k,r["game_id"]))
                        self.assertAlmostEqual(shifted(q[i],a),float(r["prior"]),14)
                        self.assertAlmostEqual(shifted(q[i],b),float(r["update"]),14)
                        if not mask.any():
                            self.assertEqual(r["prior"],r["update"])
                self.assertEqual(len(shifts),1)
        self.assertEqual(len(seen),8394)

    def test_later_results_cannot_change_earlier_shifts(self):
        def example(d,y):
            return dict(date=d,observed=y,anchor=.42)
        history = [example("2023-06-10",1),example("2023-06-11",0)]
        days = ["2023-10-10","2023-10-11","2023-10-16","2023-10-17","2023-10-18","2023-10-18"]
        def shifts(labels):
            return [r["update_shift"] for r,batch in model.fit_dates(history,
                    [example(d,a) for d,a in zip(days,labels)])]
        old = shifts([1,0,0,1,1,0])
        new = shifts([1,1,1,0,0,1])
        self.assertEqual(old[:4],new[:4])
        self.assertEqual(len(set(old[:3])),1)
        self.assertGreater(old[3],old[2])
        self.assertNotEqual(old[-1],new[-1])
        with self.assertRaises(AssertionError):
            model.solve(np.array([0.,0.]),np.ones(2),np.ones(2))

    def test_scores_and_calibration(self):
        summaries = read("summary")
        self.assertEqual(len(summaries),18)
        names = {v:k for k,v in model.NAMES.items()}
        for s in summaries:
            k = names[s["model"]]
            rows = self.samples[int(s["year"]),s["market"]]
            y = np.array([int(r["observed"]) for r in rows])
            p = np.array([float(r[k]) for r in rows])
            self.assertAlmostEqual(fsum(loss(r,k) for r in rows)/len(rows),float(s["log_loss"]),13)
            self.assertAlmostEqual(np.dot(p-y,p-y)/len(y),float(s["brier"]),13)
            self.assertAlmostEqual(fsum(p)/len(y),float(s["predicted"]),13)
            self.assertAlmostEqual(fsum(y)/len(y),float(s["observed"]),13)
            self.assertAlmostEqual((fsum(p)-fsum(y))/len(y),float(s["bias"]),13)
            x = np.log(p/(1-p))
            residual = y-1/(1+np.exp(-float(s["intercept"])-x*float(s["slope"])))
            self.assertAlmostEqual(residual.sum(),0,8)
            self.assertAlmostEqual(np.dot(x,residual),0,8)

    def test_historical_week_intervals_and_holm(self):
        tests = read("tests")
        self.assertCountEqual([(r["year"],r["market"],r["first"],r["second"]) for r in tests],
            [("2025",k,a,b) for k in ("ML","PL","OU") for a,b in
             (("prior","anchor"),("update","anchor"),("update","prior"))])
        for s in tests:
            parts = defaultdict(list)
            for r in self.samples[2025,s["market"]]:
                parts[date.fromisoformat(r["date"]).isocalendar()[:2]].append(loss(r,s["first"])-loss(r,s["second"]))
            self.assertEqual(len(parts),37)
            total = fsum(map(fsum,parts.values()))
            avg = total/1398
            omit = [(total-fsum(v))/(1398-len(v)) for v in parts.values()]
            se = sqrt(37/36*fsum(((a-avg)*(1-len(v)/1398))**2 for a,v in zip(omit,parts.values())))
            width = t.isf(.025,36)*se
            for key,value in dict(mean=avg,low=avg-width,high=avg+width,omit_min=min(omit),
                                  omit_max=max(omit),p_raw=2*t.cdf(-abs(avg)/se,36)).items():
                self.assertAlmostEqual(float(s[key]),value,11)
        ordered = sorted(tests,key=lambda s:float(s["p_raw"]))
        for i,s in enumerate(ordered):
            value = min(1.,max(float(a["p_raw"])*(9-j) for j,a in enumerate(ordered[:i+1])))
            self.assertAlmostEqual(float(s["holm"]),value,12)
