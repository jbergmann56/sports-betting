"""Independent archival joins, final scores, market math and clustered inference."""
from collections import defaultdict
from datetime import date,datetime,timedelta,timezone
from fractions import Fraction
import json
from math import sqrt
import unittest
from zipfile import ZipFile

import numpy as np
from scipy.stats import t

import structural_calibration as study
from count_forward import HERE, PINS, local, records


def read(name):
    return records((HERE/f"structural_calibration_{name}.csv").read_bytes())


def decimal(price):
    x = 100 if price=="EVEN" else int(price)
    return 1+(Fraction(x,100) if x>0 else Fraction(-100,x))


class StructuralCalibration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        local(HERE/"../../decisions/2026-12-29-nhl-structural-calibration-protocol.md",study.PROTOCOL)
        cls.rows = records(local(HERE/"structural_calibration_pairs.csv",
            "561e1b89347d14159738bab08c795a66486f8a13d29f769b939c6d00470cb2f8"))
        cls.clubs = defaultdict(list)
        with ZipFile(HERE/"gs_v13_clubs.zip") as archive:
            for name in archive.namelist():
                for g in json.loads(archive.read(name))["games"]:
                    if g["gameType"] in (2,3):
                        a,h = g["awayTeam"],g["homeTeam"]
                        cls.clubs[str(g["id"])].append((g["gameDate"],a["abbrev"],h["abbrev"],
                            a["score"],h["score"],g["startTimeUTC"],g["gameType"]))

    def test_membership_sides_and_finals(self):
        clocks = records(local(HERE/"edition_24h_boards.csv",study.PINS["edition_24h_boards"]))
        expected = {(c["game_id"],k,c["capture_utc"],c["response_sha256"]) for c in clocks
                    if c["edition"]=="selected" and c["season"] in ("2023-24","2024-25")
                    for k in c["structural_candidate"].split()}
        self.assertCountEqual([(r["game_id"],r["market"],r["capture_utc"],r["response_sha256"])
                               for r in self.rows],list(expected))
        self.assertEqual(len(expected),326)
        self.assertEqual(len({r["game_id"] for r in self.rows}),174)
        self.assertEqual(len({r["response_sha256"] for r in self.rows}),28)
        quotes = records(local(HERE/"selected_game_boards.csv",PINS["selected_game_boards.csv"]))
        sides = {(r["game_id"],r["market"],r["side"]):r for r in quotes}
        for r in self.rows:
            gid,k = r["game_id"],r["market"]
            a,b = self.clubs[gid]
            self.assertEqual(a,b)
            day,away,home,x,y,start,kind = a
            self.assertEqual((r["date"],r["away"],r["home"],r["start_utc"],r["phase"]),
                             (day,away,home,start,{2:"R",3:"P"}[kind]))
            dt = date.fromisoformat(day)
            self.assertEqual(r["week"],str(dt-timedelta(days=dt.weekday())))
            self.assertEqual(int(r["year"]),int(gid[:4])+1)
            self.assertEqual(int(r["fit_through"]),int(gid[:4]))
            self.assertEqual((r["feature_before"],r["forecast_issuance"],r["replay"]),(day,"UNVERIFIED","BLOCKED"))
            if r["pending_league"]:
                self.assertEqual(k,"OU")
            name,left,right = {"ML":("Moneyline","H","A"),"PL":("Puck Line","H","A"),
                               "OU":("Total","O","U")}[k]
            self.assertEqual((r["side"],r["other"]),(left,right))
            for side,pre in ((left,""),(right,"other_")):
                q = sides[gid,name,side]
                for field in ("price_id","outcome_id","handicap","american"):
                    self.assertEqual(q[field],r[pre+field])
                for field in ("original_url","capture_utc","response_sha256","market_id","book_start_ms","cutoff_utc"):
                    self.assertEqual(q[field],r[field])
                self.assertEqual(q["book_event_id"],r["event_id"])
            self.assertEqual(r["handicap"],{"ML":"","PL":"-1.5","OU":"6.5"}[k])
            cap = datetime.strptime(r["capture_utc"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            self.assertLess(cap,datetime.fromisoformat(r["cutoff_utc"]))
            self.assertLess(cap.timestamp()*1000,int(r["book_start_ms"]))
            self.assertLessEqual(datetime.fromisoformat(r["request_utc"]),datetime.fromisoformat(r["retrieved_utc"]))
            p1,p2 = decimal(r["american"]),decimal(r["other_american"])
            fair = p2/(p1+p2)
            self.assertAlmostEqual(float(r["market_fair"]),float(fair),14)
            self.assertEqual(r["band"],"below40" if fair*5<2 else "40to60" if fair*5<3 else "60plus")
            result = x+y-6.5 if k=="OU" else y-x+float(r["handicap"] or 0.)
            self.assertNotEqual(result,0)
            self.assertEqual(result>0,r["observed"]=="1")

    def test_scores_band_and_coefficients(self):
        summary = read("summary")
        bands = read("bands")
        self.assertEqual((len(summary),len(bands)),(12,18))
        for r in summary:
            subset = [s for s in self.rows if s["year"]==r["year"] and s["market"]==r["market"]]
            key = "market_fair" if r["model"]=="market" else "forecast"
            p = np.array([float(s[key]) for s in subset])
            y = np.array([int(s["observed"]) for s in subset])
            self.assertEqual(len(y),int(r["games"]))
            self.assertEqual(len({s["week"] for s in subset}),int(r["weeks"]))
            self.assertEqual(len({s["date"] for s in subset}),int(r["dates"]))
            loss = -(y@np.log(p)+(1-y)@np.log1p(-p))/len(y)
            np.testing.assert_allclose([float(r[k]) for k in ("observed","predicted","bias","brier","log_loss")],
                [y.mean(),p.mean(),p.mean()-y.mean(),np.mean((p-y)**2),loss],rtol=0,atol=1e-13)
            logit = np.log(p/(1-p))
            fit = 1/(1+np.exp(-float(r["intercept"])-float(r["slope"])*logit))
            self.assertLess(abs(sum(fit-y))+abs((fit-y)@logit),1e-9)
        for r in bands:
            subset = [s for s in self.rows if all(s[k]==r[k] for k in ("market","year","band"))]
            self.assertEqual(len(subset),int(r["n"]))
            for key in ("market_fair","forecast","observed","forecast_minus_market","actual_minus_market"):
                if not subset:
                    self.assertEqual(r[key],"")
                    continue
                def mean(k):
                    return sum(float(s[k]) for s in subset)/len(subset)
                if key.endswith("_minus_market"):
                    value = mean("forecast" if key.startswith("forecast") else "observed")-mean("market_fair")
                else:
                    value = mean(key)
                self.assertAlmostEqual(float(r[key]),value,13)

    def test_test_season_only(self):
        tests = sorted(read("tests"),key=lambda r:float(r["p_raw"]))
        self.assertCountEqual([r["market"] for r in tests],["ML","PL","OU"])
        floor = 0.
        for i,r in enumerate(tests):
            self.assertEqual((r["year"],r["fragile"]),("2025","True"))
            rows = [s for s in self.rows if s["market"]==r["market"] and s["year"]=="2025"]
            w = np.array([s["week"] for s in rows])
            g = len(set(w))
            self.assertEqual(g,int(r["weeks"]))
            self.assertLess(g,12)
            def outcome_prob(k):
                return np.array([float(s[k]) if s["observed"]=="1" else 1-float(s[k]) for s in rows])
            x = np.log(outcome_prob("market_fair")/outcome_prob("forecast"))
            u = x-x.mean()
            se = sqrt(g/(g-1)*(u@(w[:,None]==w[None,:])@u))/len(x)
            p = 2*t.cdf(-abs(x.mean())/se,g-1)
            floor = max(floor,min(1.,(3-i)*p))
            omitted = [x[w!=week].mean() for week in set(w)]
            np.testing.assert_allclose([float(r[k]) for k in ("mean","low","high","omit_min","omit_max","p_raw","holm")],
                [x.mean(),*t.interval(.95,g-1,loc=x.mean(),scale=se),min(omitted),max(omitted),p,floor],rtol=0,atol=1e-11)
        audit = read("reproduction")
        self.assertEqual(len(audit),9)
        self.assertEqual(sum(int(r["games"]) for r in audit),12594)
        self.assertLess(max(float(r["max_error"]) for r in audit),1e-8)

    def test_exact_boundaries_and_missing_prices(self):
        self.assertEqual(study.band(Fraction(2,5)),"40to60")
        self.assertEqual(study.band(Fraction(3,5)),"60plus")
        with self.assertRaises(ValueError):
            study.implied("")
        with self.assertRaises(AssertionError):
            study.implied("-99")
        self.assertEqual(study.implied("EVEN"),Fraction(1,2))
