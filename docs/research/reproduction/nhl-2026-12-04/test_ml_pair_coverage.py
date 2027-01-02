import math
import unittest

from ml_pair_coverage import ROLES, MODELS, compute, mean_loss, reconcile, benchmark, NAMES, MARKET


def fixture():
    return [dict(game=(s,i),week=(s,i//2),block=(s,i//2),capture_day=(s,i//2),
                 response=(s,i//2),date=(s,i),season=s,won=int(i%2==0),paired=i<2,
                 market_fair=.50,**{k:.75 for k in MODELS})
            for s in ROLES for i in range(5)]


class MoneylineCoverage(unittest.TestCase):
    def test_binary_loss(self):
        g = fixture()
        self.assertAlmostEqual(mean_loss(g[:1],"anchor"),-math.log(.75))
        self.assertAlmostEqual(mean_loss(g[1:2],"anchor"),-math.log(.25))
        self.assertIsNone(mean_loss([],"anchor"))
        for p in (0,1,math.nan):
            with self.assertRaises(AssertionError):
                mean_loss([dict(g[0],anchor=p)],"anchor")

    def test_synchronous(self):
        rows,cuts = compute(fixture())
        self.assertEqual((len(rows),len(cuts)),(18,54))
        self.assertEqual([r["n"] for r in rows[:3]],[5,2,3])
        self.assertEqual([r["n"] for r in cuts[:9]],[3,0,3,3,2,1,4,2,2])
        self.assertEqual(rows[1]["empty"],1)
        self.assertEqual(rows[1]["unchanged"],2)
        self.assertEqual(cuts[1]["status"],"EMPTY")
        self.assertIsNone(cuts[1]["delta"])
        for i in range(0,len(cuts),3):
            self.assertEqual(len({r["omitted"] for r in cuts[i:i+3]}),1)

    def test_weighted(self):
        rows,_ = compute(fixture())
        a,p,r = rows[:3]
        self.assertAlmostEqual(a["delta"],(2*p["delta"]+3*r["delta"])/5)
        with self.assertRaises(AssertionError):
            reconcile(a,p,dict(r,market_loss=.4))

    def test_full_and_pair_pins(self):
        rows,_ = compute(fixture())
        a,p = rows[:2]
        full = {("2024",NAMES[k]):dict(games=5,groups=3,log_loss=v)
                for k,v in (("anchor",a["model_loss"]),(MARKET,a["market_loss"]))}
        pair = {("2023-24","anchor"):dict(n=2,home_wins=1,model_winner=p["model_loss"],
                                         market_winner=p["market_loss"],winner_delta=p["delta"])}
        benchmark(a,p,(full,pair))
        with self.assertRaises(AssertionError):
            benchmark(dict(a,model_loss=.9),p,(full,pair))
        with self.assertRaises(AssertionError):
            benchmark(a,dict(p,delta=1.),(full,pair))

    def test_shared_captures(self):
        g = fixture()
        g[0]["response"] = g[2]["response"]
        with self.assertRaises(AssertionError):
            compute(g)

    def test_input_identity(self):
        g = fixture()
        with self.assertRaises(AssertionError):
            compute(g+g[:1])
        g[0]["paired"] = None
        with self.assertRaises(AssertionError):
            compute(g)
