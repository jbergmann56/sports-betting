"""Independent calendar, score-grid variance, centering and paired interval checks."""
from collections import defaultdict
from datetime import date,timedelta
import json
from math import sqrt
import unittest
from zipfile import ZipFile

import numpy as np
from scipy.stats import t

import gs_count_dependence as study
from count_forward import HERE, records, local
from count_recency import PARENT
from test_count_tie import team_grid


def read(suffix):
    return records((HERE/f"gs_count_dependence_{suffix}.csv").read_bytes())


class SlateErrors(unittest.TestCase):
    def test_components(self):
        local(HERE/"../../decisions/2026-12-29-nhl-gs-count-dependence-protocol.md",study.PROTOCOL)
        scores = defaultdict(list)
        with ZipFile(HERE/"gs_v13_clubs.zip") as z:
            for name in z.namelist():
                for g in json.loads(z.read(name))["games"]:
                    if g["gameType"] in (2,3):
                        scores[str(g["id"])].append(g["awayTeam"]["score"]+g["homeTeam"]["score"])
        errors,variance = {},{}
        seasons = defaultdict(list)
        for g in records(local(HERE/"count_tie_predictions.csv",PARENT)):
            gid = g["game_id"]
            s1,s2 = scores[gid]
            self.assertEqual(s1,s2)
            p,_ = team_grid(float(g["EXP_reg"]))
            x = np.arange(len(p))
            errors[gid] = p@x-s1
            variance[gid] = p@(x**2)-(p@x)**2
            seasons[int(gid[:4])+1].append(errors[gid])
        parent = records(local(HERE/"gs_count_dates.csv",study.PINS["dates"]))
        rows = read("dates")
        self.assertEqual(len(rows),456)
        self.assertEqual(sum(r["games"]=="1" for r in rows),65)
        for r,ref in zip(rows,parent,strict=True):
            for k in ("date","week","year","games","phase","role","size"):
                self.assertEqual(r[k],ref[k])
            d = date.fromisoformat(r["date"])
            self.assertEqual(str(d-timedelta(days=d.weekday())),r["week"])
            ids = ref["game_ids"].split("|")
            e = np.array([errors[i] for i in ids])
            v = sum(variance[i] for i in ids)
            off = np.mean(seasons[int(r["year"])-1])
            self.assertAlmostEqual(off,float(r["prior_offset"]),10)
            self.assertAlmostEqual(v,float(r["variance"]),9)
            for pref,x in (("",e),("prior_",e-off)):
                matrix = np.outer(x,x)/v
                single = np.trace(matrix)-1
                cross = 2*np.triu(matrix,1).sum()
                actual = [float(r[pref+k]) for k in ("bias","aggregate","individual","cross")]
                np.testing.assert_allclose(actual,[x.sum(),single+cross,single,cross],atol=1e-10,rtol=0)

    def test_groups_and_family(self):
        rows = read("dates")
        stats = read("summary")
        self.assertEqual(len(stats),32)
        for r in stats:
            data = [s for s in rows if r["group"] in ("all",s["year"],s["phase"],s["size"])]
            self.assertEqual(len(data),int(r["dates"]))
            self.assertEqual(len({s["week"] for s in data}),int(r["weeks"]))
            means = [np.mean([float(s[p+r["measure"]]) for s in data]) for p in ("","prior_")]
            np.testing.assert_allclose(means,[float(r[k]) for k in ("mean","prior_mean")],rtol=0,atol=1e-12)
            self.assertEqual(str(means[0]*means[1]<0),r["sign_change"])
        w = np.array([r["week"] for r in rows])
        self.assertEqual(len(set(w)),75)
        tests = sorted(read("tests"),key=lambda q:float(q["p_raw"]))
        self.assertCountEqual([r["measure"] for r in tests],["bias","aggregate","individual","cross"])
        floor = 0.
        for j,r in enumerate(tests):
            x = np.array([float(s[r["measure"]]) for s in rows])
            u = x-x.mean()
            se = sqrt(75/74*(u@(w[:,None]==w[None,:])@u))/len(u)
            p = 2*t.cdf(-abs(x.mean())/se,74)
            floor = max(floor,min(1.,(4-j)*p))
            omitted = [x[w!=week].mean() for week in set(w)]
            np.testing.assert_allclose([float(r[k]) for k in ("mean","low","high","omit_min","omit_max","p_raw","holm")],
                [x.mean(),*t.interval(.95,74,loc=x.mean(),scale=se),min(omitted),max(omitted),p,floor],rtol=0,atol=1e-11)

    def test_prior_only_and_invalid_variance(self):
        games = records(local(HERE/"count_tie_predictions.csv",PARENT))
        for g in games:
            g["year"] = int(g["year"])
        errors = np.ones(len(games))
        for y in (2024,2025):
            x = np.where([g["year"]>=y for g in games],100.,errors)
            self.assertEqual(study.prior_errors(games,x)[y],1.)
        with self.assertRaises(AssertionError):
            study.decompose(np.array([1.,2.]),np.array([0.,1.]))
