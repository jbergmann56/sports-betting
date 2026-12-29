"""Independent verification of original contracts, fitted probabilities and linked interval arithmetic."""
from collections import defaultdict
from datetime import date,datetime,timezone
from fractions import Fraction
import json
from math import exp,fsum,log,log1p,sqrt
import unittest
from zipfile import ZipFile

import numpy as np
from scipy.stats import t

import anchor_market as model
from count_forward import HERE,local,records,table


def read(name):
    return records((HERE/(name+".csv")).read_bytes())


def decimal(price):
    n = 100 if price=="EVEN" else int(price)
    return 1+(Fraction(n,100) if n>0 else Fraction(-100,n))


def loss(r,k):
    p = float(r[k])
    return -log(p) if r["observed"]=="1" else -log1p(-p)


def interval(group,model_name,by):
    bins = defaultdict(list)
    for r in group:
        bins[r[by]].append(loss(r,model_name)-loss(r,"market_fair"))
    n,g = len(group),len(bins)
    total = fsum(map(fsum,bins.values()))
    mean = total/n
    omit = [(total-fsum(v))/(n-len(v)) for v in bins.values()]
    var = g/(g-1)*fsum(((v-mean)*(1-len(b)/n))**2 for v,b in zip(omit,bins.values()))
    half = t.isf(.025,g-1)*sqrt(var)
    return dict(mean=mean,low=mean-half,high=mean+half,omit_min=min(omit),omit_max=max(omit),
                p_raw=2*t.cdf(-abs(mean)/sqrt(var),g-1))


class MarketStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        local(HERE/"../../decisions/2026-12-29-nhl-anchor-market-protocol.md",model.PROTOCOL)
        cls.rows = records(local(HERE/"anchor_market_pairs.csv",
            "79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419"))
        cls.samples = defaultdict(list)
        for r in cls.rows:
            cls.samples[r["year"],r["market"]].append(r)
        cls.keys = {v:k for k,v in model.NAMES.items()}

    def test_identity_contract_and_outcomes(self):
        clubs = defaultdict(list)
        with ZipFile(HERE/"gs_v13_clubs.zip") as z:
            for path in z.namelist():
                for g in json.loads(z.read(path))["games"]:
                    if g["gameType"] in (2,3):
                        h,a = g["homeTeam"],g["awayTeam"]
                        clubs[str(g["id"])].append((g["gameDate"],g["startTimeUTC"],a["abbrev"],h["abbrev"],
                                                   a["score"],h["score"]))
        quotes = {(r["game_id"],r["market"]):r for r in read("edition_market_pairs") if
                  r["edition"]=="selected" and r["structural_candidate"]=="1" and r["season"]!="2022-23"}
        self.assertCountEqual([(r["game_id"],r["market"]) for r in self.rows],list(quotes))
        self.assertEqual(len({r["game_id"] for r in self.rows}),174)
        for r in self.rows:
            gid,k = r["game_id"],r["market"]
            q = quotes[gid,k]
            for field in ("side","other","handicap","other_handicap","american","other_american","price_id",
                          "other_price_id","event_id","market_id","outcome_id","other_outcome_id","original_url",
                          "replay_url","retrieved_utc","request_utc","response_sha256","capture_utc","cutoff_utc"):
                self.assertEqual(q[field],r[field])
            dt = datetime.strptime(r["capture_utc"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            self.assertLess(dt,datetime.fromisoformat(r["cutoff_utc"]))
            self.assertLess(dt.timestamp()*1000,int(q["book_start_ms"]))
            one,two = clubs[gid]
            self.assertEqual(one,two)
            self.assertEqual(one[:4],(r["date"],r["start_utc"],r["away"],r["home"]))
            a,h = one[-2:]
            self.assertEqual((r["side"],r["handicap"]),dict(ML=("H",""),PL=("H","-1.5"),OU=("O","6.5"))[k])
            self.assertEqual(r["observed"]=="1",dict(ML=h>a,PL=h>a+1.5,OU=h+a>6.5)[k])
            self.assertEqual((r["forecast_issuance"],r["replay"]),("UNVERIFIED","BLOCKED"))
            self.assertEqual(int(r["fit_through"]),int(r["year"])-1)
            self.assertLessEqual((date.fromisoformat(r["through"])-date.fromisoformat(r["date"])).days,-7)

    def test_probabilities_and_bands(self):
        inputs = {(r["game_id"],r["market"]):r for r in read("structural_anchor_games")}
        shifts = {(r["date"],r["market"]):r for r in read("anchor_season_dates")}
        for r in self.rows:
            a,b = decimal(r["american"]),decimal(r["other_american"])
            fair = b/(a+b)
            self.assertAlmostEqual(float(fair),float(r["market_fair"]),14)
            self.assertEqual(r["band"],"below40" if fair*5<2 else "40to60" if fair*5<3 else "60plus")
            original = inputs[r["game_id"],r["market"]]
            self.assertEqual(r["anchor"],original["anchor"])
            f = shifts[r["date"],r["market"]]
            self.assertEqual((r["current_games"],r["through"]),(f["current_games"],f["through"]))
            for label in ("prior","update"):
                p = float(original["anchor"])
                odds = p/(1-p)*exp(float(f[label+"_shift"]))
                self.assertAlmostEqual(odds/(1+odds),float(r[label]),14)
        bands = read("anchor_market_bands")
        self.assertEqual(len(bands),54)
        for s in bands:
            group = [r for r in self.samples[s["year"],s["market"]] if r["band"]==s["band"]]
            self.assertEqual(len(group),int(s["games"]))
            for name,key in (("predicted",self.keys[s["model"]]),("observed","observed")):
                if group:
                    mean = fsum(float(r[key]) for r in group)/len(group)
                    market = fsum(float(r["market_fair"]) for r in group)/len(group)
                    self.assertAlmostEqual(float(s[name]),mean,13)
                    self.assertAlmostEqual(float(s["market_fair"]),market,13)
                    self.assertAlmostEqual(float(s[name+"_minus_market"]),mean-market,13)
                else:
                    self.assertEqual((s[name],s[name+"_minus_market"],s["market_fair"]),("","",""))

    def test_metrics(self):
        summaries = read("anchor_market_summary")
        self.assertCountEqual([(s["year"],s["market"],s["model"]) for s in summaries],
                              [(y,k,m) for y,k in self.samples for m in self.keys])
        for s in summaries:
            group = self.samples[s["year"],s["market"]]
            label = self.keys[s["model"]]
            y = np.array([int(r["observed"]) for r in group])
            p = np.array([float(r[label]) for r in group])
            self.assertAlmostEqual(float(s["brier"]),np.dot(y-p,y-p)/len(y),13)
            self.assertAlmostEqual(float(s["log_loss"]),fsum(loss(r,label) for r in group)/len(y),13)
            self.assertAlmostEqual(float(s["bias"]),fsum(p-y)/len(y),13)
            self.assertAlmostEqual(float(s["predicted"]),fsum(p)/len(y),13)
            self.assertAlmostEqual(float(s["observed"]),fsum(y)/len(y),13)
            x = np.log(p/(1-p))
            residual = y-1/(1+np.exp(-float(s["intercept"])-float(s["slope"])*x))
            self.assertAlmostEqual(fsum(residual),0,8)
            self.assertAlmostEqual(np.dot(x,residual),0,8)

    def test_linked_inference_and_holm(self):
        cases = read("anchor_market_tests")
        self.assertCountEqual([(s["year"],s["market"],self.keys[s["model"]]) for s in cases],
            [("2025",k,m) for k in ("ML","PL","OU") for m in ("anchor","prior","update")])
        for s in cases:
            group = self.samples[s["year"],s["market"]]
            self.assertEqual(len({r["block"] for r in group}),6 if s["market"]=="OU" else 8)
            self.assertEqual(s["fragile"],"True")
            for r in group:
                expected = "2024-09-30" if r["week"]=="2024-10-07" else r["week"]
                self.assertEqual(expected,r["block"])
            for key,val in interval(group,self.keys[s["model"]],"block").items():
                self.assertAlmostEqual(float(s[key]),val,11)
            alt = interval(group,self.keys[s["model"]],"week")
            for key in ("low","high"):
                self.assertAlmostEqual(float(s["week_only_"+key]),alt[key],11)
        ordered = sorted(cases,key=lambda r:float(r["p_raw"]))
        for i,s in enumerate(ordered):
            p = min(1.,max(float(a["p_raw"])*(9-j) for j,a in enumerate(ordered[:i+1])))
            self.assertAlmostEqual(float(s["holm"]),p,12)

    def test_mismatched_contract_evidence(self):
        pairs,forecasts,clocks,blocks = map(read,("structural_calibration_pairs","anchor_season_games",
                                                 "anchor_quote_clock","edition_blocks_blocks"))
        self.assertEqual(table(model.join(pairs,forecasts,clocks,blocks)),table(self.rows))
        for changes in (dict(gap_seconds="86400"),dict(capture_utc=""),dict(block="other"),dict(issuance="ISSUED")):
            with self.assertRaises(AssertionError):
                model.join(pairs,forecasts,[dict(clocks[0],**changes),*clocks[1:]],blocks)
        with self.assertRaises(AssertionError):
            model.join(pairs+pairs[:1],forecasts,clocks,blocks)
