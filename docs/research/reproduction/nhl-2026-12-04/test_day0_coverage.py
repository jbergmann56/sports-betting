"""Independent coverage denominators, OLS cluster check and exclusion boundaries."""
from collections import defaultdict
from math import log
import unittest

import numpy as np

import day0_coverage as d

PINS = {
    "games":"5a86ff1af8548f3a8d2dd5fe0f9235250ba8519656a7e621a49c1bb6cd1da310",
    "primary":"772f03062f8260195e7218886d1126b350995ac87125fc1d756d1817c0fc36dc",
    "weeks":"115b43ee13c953a9a9094fb07b8e069d0da784dcf811cf03686368fe161f7ca1",
    "groups":"8744c6119c1005b7731b4fb106b9cf989471ea986d1ed597d94fa52093e2faec"
}


def read(name):
    return d.f.records(d.f.local(d.f.HERE/("day0_coverage_"+name+".csv"),PINS[name]))


class HistoricalSampling(unittest.TestCase):
    def test_transitive_links(self):
        links = {"one":{"3","2"},"two":{"1","2"},"three":{"4"}}
        self.assertEqual(d.blocks(links),{"1":"1","2":"1","3":"1","4":"4"})

    def test_loss(self):
        self.assertAlmostEqual(d.loss(0,.8),-log(.2))
        self.assertAlmostEqual(d.loss(1,.8),-log(.8))
        for p in (0,1,-1):
            with self.assertRaises(AssertionError):
                d.loss(0,p)

    def test_weights(self):
        rows = [dict(covered=c,week=w,delta=x,block=w) for c,w,x in
                [(1,"a",1),(1,"a",2),(0,"a",2),(1,"b",3),(0,"b",1),(0,"c",6)]]
        _,out = d.weekly(rows)
        self.assertEqual(out["shared_weeks"],2)
        self.assertAlmostEqual(out["within_week"],1/3)
        self.assertEqual(d.difference(rows),-1)

    def test_no_underpowered_test_or_repeated_games(self):
        rows = [dict(gid=(c,i),year=2025,market="ML",block=i,delta=i*(c+1),covered=c,push=0)
                for c in (1,0) for i in range(12)]
        self.assertIn("p",d.clustered(rows))
        self.assertNotIn("p",d.clustered(rows[1:]))
        for change in (dict(year=2023),dict(push=1),dict(market="OU"),dict(gid=rows[1]["gid"])):
            with self.assertRaises(AssertionError):
                d.clustered([rows[0]|change]+rows[1:])

    def test_ols_sandwich(self):
        # OLS on intercept and coverage has the same mean gap. Cluster residuals jointly.
        rows = [r for r in read("games") if r["market"]=="ML" and r["year"] in ("2024","2025")]
        self.assertEqual(len({r["game_id"] for r in rows}),len(rows))
        self.assertEqual(len(rows),2622)
        self.assertEqual(sum(int(r["covered"]) for r in rows),184)
        x = np.array([[1,int(r["covered"])] for r in rows])
        y = np.array([float(r["excess"]) for r in rows])
        b = np.linalg.lstsq(x,y,rcond=None)[0]
        bread = np.linalg.inv(x.T@x)
        scores = defaultdict(lambda:np.zeros(2))
        for r,s in zip(rows,x*(y-x@b)[:,None],strict=True):
            scores[r["block"]]+=s
        matrix = np.asarray(list(scores.values()))
        n = len(scores)
        self.assertEqual(n,54)
        var = bread@matrix.T@matrix@bread*(n/(n-1))
        result, = read("primary")
        self.assertAlmostEqual(float(result["gap"]),b[1],places=10)
        self.assertAlmostEqual(float(result["se"]),np.sqrt(var[1,1]),places=10)

    def test_contributions(self):
        rows = [r for r in read("groups") if r["season_end"]=="2024+2025"]
        refs = d.f.records(d.f.local(d.f.HERE/"day0_forward_metrics.csv",d.METRICS))
        for k in ("ML","PL","OU"):
            sub = [r for r in rows if r["market"]==k]
            ref, = [r for r in refs if r["season"]=="2024+2025" and r["market"]==k]
            for f in ("games","pushes","decisive"):
                self.assertEqual(sum(int(r[f]) for r in sub),int(ref[f]))
            self.assertAlmostEqual(sum(float(r["contribution"] or 0) for r in sub),float(ref["difference"]),places=10)
        self.assertAlmostEqual(sum(float(r["pooled_contribution"]) for r in read("weeks")),
                               sum(float(r["contribution"]) for r in rows if r["market"]=="ML"),places=10)

    def test_blocks_and_pushes(self):
        chosen,links = d.coverage()
        self.assertEqual(len(links),27)
        for r in read("games"):
            self.assertEqual(r["game_id"] in chosen,r["covered"]=="1")
            self.assertEqual(r["block"],links.get(r["week"],r["week"]))
            self.assertEqual(r["push"]=="1",not r["excess"])
