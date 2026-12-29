"""Calendar, non-leakage, fitting and independent historical inference checks."""
from collections import defaultdict
from datetime import date,timedelta
from math import log
import unittest

import numpy as np
from scipy.stats import t

import day0_seasonal as s
from day0_forward import records

PINS = {
    "history":"77778360dd7e1f7acdf435d780b07818ad597ec8423a258fcff31eb7c3d6f7b3",
    "metrics":"f712a5a7870bd29d06ddf19ba98cde9c04e5a876647a32dde1c325d44a859022",
    "contrasts":"16f35b170025b7c6f10a61b38940c1fb4f5bb2cbf5fc62e402e78ad115b9c013",
    "weeks":"e20919f1db2fe23f544dd0db1aafa283954d443e61d883f0c5e31153d02f7a4d",
    "checks":"3b358a16464a956a7de1f4e34462fa3455146bfa293b3d88acb8ddb2bec0f3df",
    "games":"657bc1fc8cce9910c4c42eb435775a610fff85ea911f8b637f447e7e2f5e44f6",
}


def read(label):
    return records(s.local(s.HERE/("day0_seasonal_"+label+".csv"),PINS[label]))


class SeasonTests(unittest.TestCase):
    def test_constant(self):
        b,err = s.fit([dict(y=i%2,normalized=.25) for i in range(10)])
        self.assertAlmostEqual(b,log(3))
        self.assertAlmostEqual(s.predict(.25,b),.5)
        self.assertLess(err,1e-8)
        self.assertAlmostEqual(s.predict(.42,0),.42)

    def test_bad_input(self):
        for labels,p in [([], .4),([0,0],.7),([1,1],.8),([1,0],1),([1,0],0),([1,0],float("nan"))]:
            with self.assertRaises(ValueError):
                s.fit([dict(y=y,normalized=p) for y in labels])

    def test_strict_cutoff(self):
        days = ["2023-12-31","2024-01-01","2024-01-07","2024-01-08"]
        cutoff,sub = s.eligible([dict(day=d) for d in days],"2024-01-08")
        self.assertEqual(cutoff,"2024-01-01")
        self.assertEqual(sub,[dict(day=days[0])])
        with self.assertRaises(AssertionError):
            s.eligible([],"2024-01-09")

    def test_perturb(self):
        data = []
        for i,d in enumerate(["2023-02-06","2023-02-13","2024-01-01","2024-01-08","2024-01-15"]):
            data.append(dict(day=d,season=int(d[:4]),game_id=i,week=d,role="development",
                             normalized=.55,market=.54,y=i%2))
        ledger,games = s.rolling(data,2024)
        self.assertEqual([x["current_games"] for x in ledger],[0,0,1])
        self.assertEqual(s.perturb(data,2024,(ledger,games))["first_affected"],"2024-01-15")
        with self.assertRaises(AssertionError):
            s.rolling(data+[data[-1]],2024)

    def test_all_clocks(self):
        history = read("history")
        games = read("games")
        self.assertEqual(len(history),56)
        self.assertEqual(len({g["game_id"] for g in games}),len(games))
        self.assertEqual(len(games),2622)
        for r in history:
            year = r["season"]
            self.assertEqual(int(r["prior_games"]),1311 if year=="2024" else 1310)
            cut = (date.fromisoformat(r["week"])-timedelta(days=7)).isoformat()
            self.assertEqual(r["cutoff_exclusive"],cut)
            dates = [g["day"] for g in games if g["season"]==year and g["day"]<cut]
            self.assertEqual(len(dates),int(r["current_games"]))
            self.assertEqual(max(dates,default=r["latest_A"]),r["latest_B"])
            self.assertLess(r["latest_B"],cut)
            self.assertLess(max(float(r[k]) for k in ("residual_A","residual_B")),1e-8)
        for r in read("checks"):
            self.assertEqual(int(r["all_A_unchanged"]),28)
            self.assertEqual(int(r["unchanged_B_weeks"])+int(r["affected_B_weeks"]),28)
            self.assertGreater((date.fromisoformat(r["first_affected"])-date.fromisoformat(r["game_day"])).days,7)

    def test_weekly_errors(self):
        games = read("games")
        weeks = read("weeks")
        self.assertEqual(len(weeks),280)
        raw = []
        for row in read("contrasts"):
            a,b = row["first"],row["second"]
            by_week = defaultdict(list)
            for g in games:
                by_week[g["week"]].append(float(g[a+"_loss"])-float(g[b+"_loss"]))
            totals = np.array([sum(x) for x in by_week.values()])
            counts = np.array([len(x) for x in by_week.values()])
            mean = totals.sum()/counts.sum()
            self.assertAlmostEqual(mean,float(row["difference"]),places=9)
            se = (totals-counts*mean).std(ddof=1)*np.sqrt(len(counts))/counts.sum()
            low,high = t.interval(.95,len(counts)-1,loc=mean,scale=se)
            self.assertAlmostEqual(low,float(row["low"]),places=9)
            self.assertAlmostEqual(high,float(row["high"]),places=9)
            omitted = [float(w["omitted_mean"]) for w in weeks if (w["first"],w["second"])==(a,b)]
            self.assertEqual(len(omitted),56)
            self.assertEqual((min(omitted),max(omitted)),(float(row["omit_min"]),float(row["omit_max"])))
            raw.append((2*t.cdf(-abs(mean/se),55),float(row["p_holm"])))
        self.assertEqual(len(raw),5)
        ordered = sorted(raw)
        expected = np.minimum(1,np.maximum.accumulate([p*(5-i) for i,(p,q) in enumerate(ordered)]))
        np.testing.assert_allclose(expected,[x[1] for x in ordered],atol=1e-7)

    def test_pooled_identity(self):
        metrics = read("metrics")
        for name in s.METHODS:
            a,b,p = [r for r in metrics if r["method"]==name]
            for field in ("log_loss","brier","observed","predicted","bias"):
                expected = (1310*float(a[field])+1312*float(b[field]))/2622
                self.assertAlmostEqual(expected,float(p[field]),places=8)
