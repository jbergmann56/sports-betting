"""Independent tests for the two fixed Day-0 comparisons."""
from collections import defaultdict
import unittest

import numpy as np
from scipy.stats import t

import day0_pair as d


def read(label,pin):
    return d.f.records(d.f.local(d.f.HERE/("day0_pair_"+label+".csv"),pin))


class PairTests(unittest.TestCase):
    def setUp(self):
        self.rt = d.f.source.router()
        self.row = dict(date="2024-11-01",year="2025",game_id="g",away="A",home="B",
                        market="ML",model_p_push="0.0",push="0",book_source="test",odds="-110",p_market=".5")
        self.left = self.row|dict(outcome="1",side="away",model_p_win=".53")
        self.right = self.row|dict(outcome="0",side="home",model_p_win=".51")
        self.master = dict(game_id="g",date=self.row["date"],season_end="2025",away_abbr="A",
                           home_abbr="B",ml_away="-110",ml_home="-110")

    def test_overlapping(self):
        r = d.pair(self.left,self.right,self.master,self.rt)
        self.assertAlmostEqual(r["normalized"],.51/1.04)
        self.assertEqual((d.favorite(r["original"]),d.favorite(r["normalized"])),("home","away"))
        self.assertEqual(d.rank_check([r],2025)["both_above"],1)

    def test_equal_sides_and_valid_pair(self):
        for a,h,want in [(.48,.48,.5),(.51,.51,.5),(.6,.4,.4)]:
            p = d.pair(self.left|dict(model_p_win=a),self.right|dict(model_p_win=h),self.master,self.rt)
            self.assertAlmostEqual(p["normalized"],want)
        self.assertEqual(d.favorite(.5),"tie")

    def test_invalid(self):
        for bad in [dict(outcome="0"),dict(year="2024"),dict(game_id="z"),dict(push=1),
                    dict(model_p_push=.01),dict(odds=-111),dict(p_market=.52),
                    dict(model_p_win=0),dict(market="PL"),dict(side="home")]:
            with self.assertRaises(AssertionError):
                d.pair(self.left|bad,self.right,self.master,self.rt)

    def test_reject_rank_reversal(self):
        with self.assertRaises(AssertionError):
            d.rank_check([dict(original=.49,away_raw=.55,normalized=.51)],2025)

    def test_too_few_weeks_and_forbidden_year(self):
        rows = [dict(game_id=i,week=i,season=2024) for i in range(11)]
        parts = dict(normalized=np.arange(11)*.02,original=np.ones(11),market=np.ones(11)*.9)
        for r in d.contrasts(rows,parts)[0]:
            self.assertNotIn("p_holm",r)
        with self.assertRaises(AssertionError):
            d.contrasts(rows+[rows[0]],parts)
        with self.assertRaises(AssertionError):
            d.contrasts([rows[0]|dict(season=2023)]+rows[1:],parts)

    def test_cluster_inference_from_game_ledger(self):
        data = read("games","629f7a552766472b729b4cf7f7ec444c1359f99241bb462658fb2fd85f8efa2a")
        games = [r for r in data if r["season"]!="2023"]
        self.assertEqual(len(games),2622)
        self.assertEqual(len({r["game_id"] for r in games}),2622)
        self.assertEqual(sum(r["covered"]=="1" for r in games),184)
        contrasts = read("contrasts","5b8191bfffaaa1c9737019104642c63abedbc5e01b8a554e358eaa0d99479e01")
        raw = []
        for c in contrasts:
            by_week = defaultdict(list)
            for r in games:
                by_week[r["week"]].append(float(r["vs_"+c["comparator"]]))
            sums = np.array([sum(x) for x in by_week.values()])
            counts = np.array([len(x) for x in by_week.values()])
            self.assertEqual(len(counts),56)
            mu = sums.sum()/counts.sum()
            se = np.std(sums-counts*mu,ddof=1)*np.sqrt(56)/counts.sum()
            omit = (sums.sum()-sums)/(counts.sum()-counts)
            self.assertAlmostEqual(mu,float(c["difference"]),places=10)
            self.assertAlmostEqual(min(omit),float(c["omit_min"]),places=10)
            self.assertAlmostEqual(max(omit),float(c["omit_max"]),places=10)
            lo,hi = t.interval(.95,55,loc=mu,scale=se)
            self.assertAlmostEqual(lo,float(c["low"]),places=10)
            self.assertAlmostEqual(hi,float(c["high"]),places=10)
            raw.append((2*t.cdf(-abs(mu/se),55),float(c["p_holm"])))
        (p,small),(q,large) = sorted(raw)
        self.assertAlmostEqual(small,min(2*p,1))
        self.assertAlmostEqual(large,max(small,q))

    def test_adjustment_identity(self):
        adj = read("adjustments","2e1a2076c7d33403e2d2f07155339885a701b97e6c16176f81cf436a7c2390f7")
        ranks = read("orientation","fd33769d0597302926c6a68773e909ddcab578545ed8ded42fbac75103340942")
        metrics = read("metrics","c08c6c45ce60aa2643c074f9c2e29e271c486136017f00249c5580bfb104765f")
        for row in adj:
            subset = {r["method"]:r for r in metrics if r["covered"]==row["covered"] and r["season"]==row["season"]}
            self.assertAlmostEqual(float(subset["normalized"]["forecast"])-float(subset["original"]["forecast"]),
                                   float(row["mean_shift"]),places=8)
            if row["covered"]=="all":
                rank, = [r for r in ranks if r["season"]==row["season"]]
                self.assertEqual(rank["home_above_away_higher"],row["to_away"])
                self.assertEqual(rank["home_below_home_higher"],row["to_home"])
