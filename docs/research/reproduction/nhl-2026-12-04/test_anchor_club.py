"""Validate every club removal by direct game filtering independent of index sets."""
import math
import unittest
from collections import Counter

import anchor_club as a


class Influence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows,cls.parents = a.inputs()
        cls.result = a.run()

    def test_malformed(self):
        subset = self.rows[:2]
        for patch in (dict(away=subset[0]["home"]),dict(home=""),dict(block="")):
            with self.assertRaises(AssertionError):
                a.groups([{**subset[0],**patch},dict(subset[1],game_id="test")])
        with self.assertRaises(AssertionError):
            a.groups([subset[0],subset[0]])

    def test_boundary(self):
        for y,p in (("1",0.),("0",1.),("2",.6),("0",float("nan"))):
            with self.assertRaises(AssertionError):
                a.scores(dict(observed=y,p=p,q=.5),"p","q")
        with self.assertRaises(AssertionError):
            a.avg([],set(),"log_loss")

    def test_orientation(self):
        p = a.scores(dict(observed="1",p=.7,q=.5),"p","q")
        q = a.scores(dict(observed="0",p=.3,q=.5),"p","q")
        for k in ("log_loss","brier"):
            self.assertAlmostEqual(p[k],q[k])
            self.assertLess(p[k],0)
        for k in ("model_bias","reference_bias"):
            self.assertAlmostEqual(p[k],-q[k])

    def test_both_sides_once(self):
        teams,blocks = a.groups([dict(game_id=i,home=x,away=y,block="date")
                                 for i,(x,y) in enumerate(("AB","CA","BC"))])
        self.assertEqual(teams,{"A":{0,1},"B":{0,2},"C":{1,2}})
        self.assertEqual(blocks,{"date":{0,1,2}})

    def test_parent_checks(self):
        c = self.parents[0]
        subset = [r for r in self.rows if int(r["year"])==c["year"] and r["market"]==c["market"]]
        for key in ("mean","groups","games"):
            with self.assertRaises(AssertionError):
                a.audit(subset,{**c,key:c[key]+1})

    def test_all_exclusions(self):
        labels = {v:k for k,v in a.margin.am.anchor_season.NAMES.items()}
        details = self.result["detail"]
        self.assertEqual(len(details),1656)
        for d in details:
            sample = [r for r in self.rows if int(r["year"])==d["year"] and r["market"]==d["market"]
                      and d["omitted"] not in (r["away"],r["home"])]
            self.assertEqual(d["retained"],len(sample))
            self.assertEqual(d["retained_groups"],len({r["block"] for r in sample}))
            sums = Counter()
            for r in sample:
                p,q,y = float(r[labels[d["model"]]]),float(r[d["method"]]),int(r["observed"])
                sums["log_loss"] += math.log(q/p if y else (1-q)/(1-p))
                sums["brier"] += (p-q)*(p+q-2*y)
                sums["model_bias"] += p-y
                sums["reference_bias"] += q-y
            for k in a.METRICS:
                self.assertAlmostEqual(sums[k]/len(sample),d["retained_"+k],places=13)

    def test_aggregate(self):
        for s in self.result["summary"]:
            group = [r for r in self.result["detail"] if all(r[k]==s[k] for k in
                     ("year","model","market","method"))]
            self.assertEqual(len(group),len({r["omitted"] for r in group}))
            self.assertEqual(sum(x["removed"] for x in group),2*s["games"])
            for key in a.METRICS:
                values = [r["retained_"+key] for r in group]
                self.assertEqual(s["min_"+key],min(values))
                self.assertEqual(s["max_"+key],max(values))
                self.assertEqual(s["ties_"+key],sum(x==0 for x in values))
                self.assertEqual(s["reversals_"+key],sum((x<0<s["full_"+key] or
                                  s["full_"+key]<0<x) for x in values))

    def test_anchor_contrast(self):
        rows = [r for r in self.result["summary"] if r["market"]=="ML" and
                r["model"]=="Anchor_probability" and r["year"]==2025]
        self.assertEqual(len(rows),3)
        for r in rows:
            self.assertTrue(r["block_stable"])
            self.assertFalse(r["club_stable"])
            self.assertEqual(r["reversals_log_loss"],4)
            self.assertEqual(r["clubs"],32)
