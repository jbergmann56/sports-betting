"""Independent distribution, score and rank checks on frozen research inputs."""
from math import exp, factorial, fsum, log
from statistics import mean
import unittest

import numpy as np

import count_ranking as c


class CountRanking(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = c.run()

    def test_malformed_mass(self):
        good = np.zeros((1,81))
        good[0,6:8] = (.4,.6)
        self.assertAlmostEqual(c.over(good)[0][0],.6)
        for bad in (good[:,:80],good[0],good*1.1,good*np.nan,-good):
            with self.assertRaises(AssertionError):
                c.over(bad)

    def test_event(self):
        base = dict(game_id="1",year="2025",date="2024-10-17",week="2024-10-14")
        for n in (6,7):
            row = dict(**base,market="OU",observed=int(n==7),anchor=.43)
            c.match(base,row,n)
            for key in (*base,"market","observed"):
                x = dict(row)
                x[key] = 1-x[key] if key=="observed" else "bad"
                with self.assertRaises(AssertionError):
                    c.match(base,x,n)

    def test_every_over(self):
        frozen = {x["game_id"]:x for x in c.records(c.local(c.HERE/"count_tie_predictions.csv",c.PRED))}
        for r in self.data["games"]:
            self.assertEqual(int(r["total"]>6.5),r["observed"])
            for k in c.tie.VERSIONS:
                source = frozen[r["game_id"]]
                for mode in ("STRUCT","TIE"):
                    rate = float(source[k+("_mean" if mode=="STRUCT" else "_reg")])
                    low = [exp(-rate)*rate**i/factorial(i) for i in range(7)]
                    # Only the regulation 3-3 tie crosses this threshold.
                    expected = 1-fsum(low)+(low[6]*20/64 if mode=="TIE" else 0)
                    self.assertAlmostEqual(expected,r[mode+"_"+k],places=12)

    def test_all_errors(self):
        for row in self.data["summary"]:
            games = [x for x in self.data["games"] if x["year"]==row["year"]]
            p = [g[row["model"]] for g in games]
            y = [g["observed"] for g in games]
            self.assertAlmostEqual(mean(p)-mean(y),row["bias"],places=13)
            self.assertAlmostEqual(mean((a-b)**2 for a,b in zip(p,y)),row["brier"],places=13)
            self.assertAlmostEqual(mean(-b*log(a)-(1-b)*log(1-a) for a,b in zip(p,y)),row["log_loss"],places=13)
            self.assertEqual(row["games"],len(games))
            self.assertEqual(row["excluded_games"],0)

    def test_ordering(self):
        for r in self.data["ordering"]:
            if r["second"]!="anchor":
                self.assertEqual(r["disagreements"],0)
        for r in self.data["summary"]:
            self.assertEqual(r["pairs"],2856 if r["year"]=="2024" else 2745)
            self.assertEqual(r["eligible_dates"]+r["ineligible_dates"],r["dates"])

    def test_leave_week(self):
        groups = c.defaultdict(list)
        for d in self.data["dates"]:
            groups[d["year"],d["model"]].append(d)
        for r in self.data["differences"]:
            pairs,dates = [],[]
            for model in (r["first"],r["second"]):
                rows = [x for x in groups[r["year"],model] if x["week"]!=r["omitted"] and x["pairs"]]
                pairs.append(fsum(x["wins"]+.5*x["ties"] for x in rows)/sum(x["pairs"] for x in rows))
                dates.append(mean(x["score"] for x in rows))
            self.assertAlmostEqual(pairs[0]-pairs[1],r["pooled"],places=13)
            self.assertAlmostEqual(dates[0]-dates[1],r["equal_date"],places=13)

    def test_no_estimate(self):
        d = c.ranges(dict(pooled=.1),[dict(pooled=None),dict(pooled=.2),dict(pooled=-.1),dict(pooled=0)])
        self.assertEqual((d["ties_pooled"],d["unavailable_pooled"],d["reversals_pooled"]),(1,1,1))
        self.assertIsNone(c.ranges(dict(pooled=None),[dict(pooled=None)])["min_pooled"])

    def test_mismatch(self):
        row = dict(games=2,dates=1,weeks=1,pairs=1,eligible_dates=1,observed=.5)
        for k in row:
            with self.assertRaises(AssertionError):
                c.difference(row,{**row,k:0})
