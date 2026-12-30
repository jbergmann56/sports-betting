"""Check the decomposition independently using raw first and second moments."""
import math
import unittest
from collections import defaultdict
from statistics import mean

import anchor_brier as b


class Brier(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = b.run()

    def test_cuts(self):
        self.assertEqual(b.band(0),0)
        self.assertEqual(b.band(1),9)
        for i in range(1,10):
            self.assertEqual(b.band(i/10),i)
            self.assertEqual(b.band(math.nextafter(i/10,0)),i-1)

    def test_bad(self):
        for p in (float("nan"),float("inf"),-1e-10,1.1):
            with self.assertRaises(AssertionError):
                b.band(p)
        for rows in ([],[(.4,2,"a")],[(.2,1,"")]):
            with self.assertRaises(AssertionError):
                b.decompose(rows)

    def test_perfect(self):
        summary,groups = b.decompose([(0,0,"a"),(1,1,"b")])
        self.assertEqual(len(groups),10)
        self.assertEqual(summary["resolution"],.25)
        self.assertEqual(summary["reliability"],0)
        self.assertEqual(summary["brier"],0)
        self.assertIsNone(groups[1]["observed"])
        self.assertEqual(groups[1]["weeks"],0)

    def test_constant(self):
        r,_ = b.decompose([(.6,1,"a"),(.6,0,"a")])
        self.assertAlmostEqual(r["brier"],.26)
        self.assertEqual(r["resolution"],0)
        self.assertAlmostEqual(r["bias_sq"],.01)
        self.assertEqual(r["remainder"],0)

    def test_within_bin(self):
        for y in (0,1):
            s,_ = b.decompose([(.41,y,"x"),(.49,1-y,"y")])
            self.assertAlmostEqual(s["remainder"],.0016+(.04 if y else -.04))
            self.assertAlmostEqual(s["resolution"],0.)

    def test_moments(self):
        raw = b.records(b.local(b.HERE/"anchor_season_games.csv",b.GAMES))
        names = {x:k for k,x in b.NAMES.items()}
        for s in self.result["summary"]:
            groups = defaultdict(list)
            for r in raw:
                if (r["year"],r["market"])!=(s["year"],s["market"]):
                    continue
                p = float(r[names[s["model"]]])
                groups[min(9,int(10*p))].append((p,int(r["observed"])))
            n = sum(map(len,groups.values()))
            rel,res,rem = 0.,0.,0.
            for pairs in groups.values():
                p,y = zip(*pairs)
                avg,rate,w = mean(p),mean(y),len(pairs)/n
                rel += w*(avg-rate)**2
                res += w*rate**2
                rem += w*(mean(x*x-2*x*z for x,z in pairs)-avg**2+2*avg*rate)
            self.assertAlmostEqual(s["resolution"],res-s["observed"]**2,places=13)
            self.assertAlmostEqual(s["reliability"],rel,places=13)
            self.assertAlmostEqual(s["remainder"],rem,places=13)

    def test_weekly(self):
        raw = b.records(b.local(b.HERE/"anchor_season_games.csv",b.GAMES))
        errors = defaultdict(lambda:defaultdict(list))
        for r in raw:
            for key,label in b.NAMES.items():
                errors[r["year"],r["market"],label][r["week"]].append((int(r["observed"])-float(r[key]))**2)
        def loo(x,label):
            groups = errors[x["year"],x["market"],label]
            return math.fsum(v for k,g in groups.items() if k!=x["omitted"] for v in g)/x["games"]
        for d in self.result["omissions"]:
            self.assertAlmostEqual(d["brier"],loo(d,d["model"]),places=13)
            self.assertLess(abs(d["residual"]),1e-12)
        for d in self.result["differences"]:
            self.assertAlmostEqual(d["brier"],loo(d,d["model"])-loo(d,b.NAMES["anchor"]),places=13)

    def test_direction(self):
        base = dict.fromkeys(b.METRICS,.01)
        s = b.ranges(base,[base,dict.fromkeys(base,-.01),dict.fromkeys(base,0)])
        self.assertEqual((s["reversals_brier"],s["ties_brier"]),(1,1))
        for row in self.result["ranges"]:
            if row["comparison"]=="minus_anchor":
                self.assertEqual(row["uncertainty"],0)
                self.assertEqual(row["ties_uncertainty"],row["weeks"])
