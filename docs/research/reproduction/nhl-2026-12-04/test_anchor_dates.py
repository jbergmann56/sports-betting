"""Independent within-date pairwise identities and calendar checks."""
from itertools import combinations
from math import fsum
import unittest

import anchor_dates as a


class DateStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = a.run()

    def test_one_game(self):
        rows = [dict(game_id="1",date="2023-12-01",week="2023-11-27",p=.4,y=1)]
        v = a.decompose(rows,a.calendar(rows))
        self.assertEqual((v["singles"],v["within"],v["between"]),(1,0.,0.))
        self.assertAlmostEqual(v["bias_sq"],v["brier"])

    def test_date_guard(self):
        r = dict(game_id="1",date="2025-01-01",week="2024-12-30",p=.5,y=1)
        self.assertEqual(a.calendar([r])[0]["week"],r["week"])
        for data in ([r,r],[dict(r,week="2025-01-01")],[]):
            with self.assertRaises(AssertionError):
                a.calendar(data)

    def test_invalid(self):
        for group in ([],[(float("nan"),0)],[(.2,2)],[(1.1,1)]):
            with self.assertRaises(AssertionError):
                a.moments(group)

    def test_uneven(self):
        rows = [dict(game_id=str(i),date="2025-01-0"+str(1+int(i>0)),week="2024-12-30",p=p,y=y)
                for i,(p,y) in enumerate(((1.,1),(.2,1),(.8,0)))]
        s = a.decompose(rows,a.calendar(rows))
        self.assertAlmostEqual(s["within_var"],.06)
        self.assertAlmostEqual(s["within_cov"],-.1)
        self.assertAlmostEqual(s["within"],.26)
        self.assertAlmostEqual(s["between_var"],1/18)
        self.assertAlmostEqual(s["between_cov"],1/18)

    def test_pairwise(self):
        raw = a.records(a.local(a.HERE/"anchor_season_games.csv",a.prior.GAMES))
        names = {v:k for k,v in a.prior.NAMES.items()}
        groups = a.defaultdict(list)
        for r in raw:
            groups[r["year"],r["market"],r["date"]].append(r)
        for d in self.d["calendar"]:
            group = groups[d["year"],d["market"],d["date"]]
            pairs = [(float(x[names[d["model"]]])-float(y[names[d["model"]]]),
                      int(x["observed"])-int(y["observed"])) for x,y in combinations(group,2)]
            self.assertEqual(d["games"],len(group))
            self.assertAlmostEqual(d["var"],fsum(x*x for x,y in pairs)/len(group)**2,places=13)
            self.assertAlmostEqual(d["cov"],fsum(x*y for x,y in pairs)/len(group)**2,places=13)

    def test_singletons(self):
        for year,n in (("2024",32),("2025",33)):
            for m in ("ML","PL","OU"):
                for model in a.prior.NAMES.values():
                    all_days,multi = [r for r in self.d["summary"] if
                        (r["year"],r["market"],r["model"])==(year,m,model)]
                    self.assertEqual(all_days["games"]-multi["games"],n)
                    self.assertEqual(multi["singles"],0)
                    for k in ("within","within_var","within_cov"):
                        self.assertAlmostEqual(all_days[k]*all_days["games"],multi[k]*multi["games"],places=12)

    def test_between(self):
        for r in self.d["summary"]:
            days = [x for x in self.d["calendar"] if all(x[k]==r[k] for k in ("year","market","model"))
                    and (r["scope"]=="full" or x["games"]>1)]
            self.assertAlmostEqual(r["between_cov"],fsum(x["games"]*x["predicted"]*x["observed"]
                for x in days)/r["games"]-r["predicted"]*r["observed"],places=13)
            self.assertAlmostEqual(r["between_var"],fsum(x["games"]*x["predicted"]**2
                for x in days)/r["games"]-r["predicted"]**2,places=13)

    def test_omissions(self):
        for r in self.d["ranges"]:
            source = self.d["omissions"] if r["comparison"]=="level" else self.d["differences"]
            rows = [x for x in source if x["omitted"] and all(x[k]==r[k] for k in ("year","market","model"))]
            self.assertEqual(len(rows),38 if r["year"]=="2024" else 37)
            for k in ("within","between","brier"):
                self.assertEqual(r["min_"+k],min(x[k] for x in rows))
                self.assertEqual(r["max_"+k],max(x[k] for x in rows))
                self.assertEqual(r["reversals_"+k],sum(x[k]<0<r[k] or r[k]<0<x[k] for x in rows))
