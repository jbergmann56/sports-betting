"""Independent checks from official finals, team grids, captured sides and time cutoffs."""
from collections import defaultdict
from datetime import date
import json
from math import log,sqrt
import unittest
from zipfile import ZipFile

import numpy as np
from scipy.stats import t

from count_forward import PINS
from count_recency_market import CLOCK, FORECAST, HERE, MODELS, PROTOCOL, eligible, local, records
from test_count_tie import team_grid


def read(suffix):
    return records((HERE/f"count_recency_market_{suffix}.csv").read_bytes())


class SeasonalMarkets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        local(HERE/"../../decisions/2026-12-29-nhl-count-recency-market-protocol.md",PROTOCOL)
        cls.rows = read("predictions")
        cls.goals = {}
        with ZipFile(HERE/"gs_v13_clubs.zip") as archive:
            for name in archive.namelist():
                for g in json.loads(archive.read(name))["games"]:
                    if g["gameType"] in (2,3):
                        total = g["awayTeam"]["score"]+g["homeTeam"]["score"]
                        assert cls.goals.setdefault(str(g["id"]),total)==total

    def test_clock_types_and_selection(self):
        raw = records(local(HERE/"count_recency_clock.csv",CLOCK))
        flags = ("parent_pass","prior_pass","pool_decay_pass")
        typed = [dict(r,**{k:int(r[k]) for k in flags}) for r in raw]
        expected = {r["game_id"] for r in self.rows}
        self.assertEqual(len(expected),163)
        self.assertEqual(len(self.rows),163)
        for data in (typed,raw):
            self.assertEqual(set(eligible(data)),expected)
        first = next(r for r in typed if r["edition"]=="selected" and r["parent_pass"])
        with self.assertRaises(AssertionError):
            eligible([first,first])
        with self.assertRaises(AssertionError):
            eligible([dict(first,pool_decay_pass=0)])
        with self.assertRaises(AssertionError):
            eligible([dict(first,**{k:"unknown" for k in flags})])

    def test_prices_and_distributions(self):
        f = {r["game_id"]:r for r in records(local(HERE/"count_recency_predictions.csv",FORECAST))}
        quoted = {(r["game_id"],r["side"]):r for r in records(local(HERE/"selected_game_boards.csv",
                   PINS["selected_game_boards.csv"])) if r["market"]=="Total"}
        for row in self.rows:
            gid = row["game_id"]
            line = float(row["line"])
            def decimal(side,prefix):
                b = quoted[gid,side]
                for field in ("date","capture_utc","response_sha256","market_id","event_id"):
                    label = {"date":"league_date","event_id":"book_event_id"}.get(field,field)
                    self.assertEqual(row[field],b[label])
                for field in ("price_id","outcome_id","american"):
                    self.assertEqual(row[prefix+field],b[field])
                self.assertEqual(line,float(b["handicap"]))
                a=int(b["american"].replace("EVEN","100"))
                return 1+(a/100 if a>0 else -100/a)
            o,u = decimal("O",""),decimal("U","other_")
            self.assertAlmostEqual(float(row["market"]),u/(o+u),13)
            self.assertEqual(row["role"],f[gid]["role"])
            for k in MODELS:
                grid,_ = team_grid(float(f[gid][k+"_reg"]))
                ix = np.arange(len(grid))
                a,b,q = (grid[mask].sum() for mask in (ix>line,ix<line,ix==line))
                np.testing.assert_allclose([float(row[k+s]) for s in ("_over","_under","_push","")],
                    [a,b,q,a/(a+b)],atol=1e-12,rtol=0)
                if line%1:
                    self.assertEqual(float(row[k+"_push"]),0.)

    def test_independent_loss_and_inference(self):
        y = np.array([np.sign(self.goals[r["game_id"]]-float(r["line"])) for r in self.rows])
        dec = y!=0
        self.assertEqual(dec.sum(),156)
        weeks = np.array([date.fromisoformat(r["date"]).toordinal() for r in self.rows])
        weeks = (weeks-1)//7
        metrics = {r["model"]:r for r in read("metrics") if r["group"]=="primary"}
        binary,three={},{}
        for k in ("market",*MODELS):
            p = np.array([float(r[k]) for r in self.rows])[dec]
            b = (y[dec]>0).astype(int)
            err = p-b
            binary[k] = -(b*np.log(p)+(1-b)*np.log1p(-p))
            m = metrics[k]
            np.testing.assert_allclose([float(m[f]) for f in ("binary_loss","bias","brier","forecast","observed")],
                [binary[k].mean(),err.mean(),(err**2).mean(),p.mean(),b.mean()],rtol=0,atol=1e-13)
            # Check the logistic score equations at the reported calibration parameters.
            x = np.log(p/(1-p))
            calibrated = 1/(1+np.exp(-float(m["intercept"])-float(m["slope"])*x))
            self.assertLess(abs((calibrated-b).sum())+abs((calibrated-b)@x),1e-9)
            if k=="market":
                self.assertEqual(m["three_loss"],"")
                continue
            three[k] = np.array([-log(float(r[k+{-1:"_under",0:"_push",1:"_over"}[v]]))
                                 for r,v in zip(self.rows,y,strict=True)])
            self.assertAlmostEqual(float(m["three_loss"]),three[k].mean(),13)
        for r in read("pushes"):
            if r["group"]=="primary":
                group = [s for s in self.rows if float(s["line"])==int(r["line"])]
                self.assertEqual(len(group),int(r["n"]))
                self.assertEqual(sum(self.goals[s["game_id"]]==int(r["line"]) for s in group),int(r["observed"]))
                self.assertAlmostEqual(sum(float(s[r["model"]+"_push"]) for s in group),float(r["expected"]),12)
        tests=sorted(read("tests"),key=lambda r:float(r["p_raw"]))
        expected = {f"{kind}_{a}-{b}" for a in ("PRIOR","POOL","DECAY60")
                    for kind,b in (("binary","EXP"),("binary","market"),("three","EXP"))}
        self.assertEqual({r["pair"] for r in tests},expected)
        self.assertEqual(len(tests),9)
        floor=0.
        for i,r in enumerate(tests):
            kind,pair=r["pair"].split("_")
            a,b=pair.split("-")
            scores,w = (three,weeks) if kind=="three" else (binary,weeks[dec])
            x=scores[a]-scores[b]
            self.assertEqual(len(set(w)),19)
            self.assertEqual(int(r["n"]),len(x))
            u=x-x.mean()
            se=sqrt(19/18*(u@(w[:,None]==w[None,:])@u))/len(u)
            p=2*t.cdf(-abs(x.mean())/se,18)
            floor=max(floor,min(1.,(9-i)*p))
            omissions=[x[w!=week].mean() for week in set(w)]
            np.testing.assert_allclose([float(r[f]) for f in ("mean","low","high","omit_min","omit_max","p_raw","holm")],
                 [x.mean(),*t.interval(.95,18,loc=x.mean(),scale=se),min(omissions),max(omissions),p,floor],
                 rtol=0,atol=1e-11)
