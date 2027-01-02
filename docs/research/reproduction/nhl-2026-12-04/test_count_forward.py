"""Public checks on the historical Count forecasts, independent of private model archives."""
import json
import unittest
from datetime import date
from hashlib import sha256
from zipfile import ZipFile

import numpy as np
from scipy.stats import poisson, t

from count_forward import HERE, PINS, band, local, price, records, status


def read(name):
    return records((HERE/("count_forward_"+name+".csv")).read_bytes())


class CountForward(unittest.TestCase):
    def test_eligibility(self):
        for key, pin in PINS.items():
            local(HERE/key,pin)
        self.assertEqual(status(False,"123"),"BLOCKED_TEAM_AND_LEAGUE")
        self.assertEqual(status(True,"123"),"BLOCKED_LEAGUE")
        flow = read("screen")
        self.assertEqual(len(flow),218)
        self.assertEqual(len({r["game_id"] for r in flow}),218)
        eligible = {r["game_id"] for r in flow if r["status"] == "ELIGIBLE"}
        self.assertEqual(len(eligible),175)
        self.assertEqual(eligible,{r["game_id"] for r in read("predictions")})
        self.assertEqual([band(p) for p in (.47999,.48,.51999,.52)],["below48","48to52","48to52","52plus"])
        self.assertEqual(price("EVEN"),.5)
        with self.assertRaises(AssertionError):
            price("0")

    def test_fold_boundaries(self):
        manifest = json.loads((HERE/"count_forward_fits.json").read_text())
        self.assertEqual(manifest["pins"],PINS)
        raw = (HERE/"count_forward_predictions.csv").read_bytes().replace(b"\r\n",b"\n")
        self.assertEqual(sha256(raw).hexdigest(),manifest["prediction_sha256"])
        self.assertEqual(len(manifest["folds"]),6)
        for name,f in manifest["folds"].items():
            year = int(name[-4:])
            self.assertEqual(f["last"],year-1)
            start = 2022 if "-EXP-" in name else year-1
            self.assertEqual(f["first"],start)
            ids = set(f["train_ids"])
            expected = sum(1401 if y==2022 else 1400 for y in range(start,year))
            self.assertEqual(len(ids),expected)
            self.assertEqual(len(f["train_ids"]),expected)
            self.assertTrue(all(start <= i//1000000+1 < year for i in ids))
            self.assertEqual(len(f["coefficients"]),10)
            self.assertTrue(all(s[3]>0 for s in f["transform"]))
            self.assertEqual(f["alpha"],10)
        self.assertEqual(*[f for k,f in manifest["folds"].items() if k.endswith("/2023")])

    def test_tails_and_prices(self):
        prices = {(r["game_id"],r["side"]):r for r in records((HERE/"selected_game_boards.csv").read_bytes())
                  if r["market"] == "Total"}
        for r in read("predictions"):
            line = float(r["line"])
            def decimal(side):
                quote = prices[r["game_id"],side]
                self.assertEqual(float(quote["handicap"]),line)
                self.assertEqual(quote["capture_utc"],r["capture"])
                a = int(quote["american"].replace("EVEN","100"))
                return 1+(100/abs(a) if a<0 else a/100)
            u = decimal("U")
            self.assertAlmostEqual(u/(u+decimal("O")),float(r["market"]),13)
            for k in ("EXP","ONE"):
                mu = float(r[k+"_mu"])
                q = poisson.pmf(line,mu)
                p = poisson.sf(line,mu)
                np.testing.assert_allclose([p,1-p-q,q,p/(1-q)],
                    [float(r[k+s]) for s in ("_over","_under","_push","")],rtol=0,atol=1e-13)
            if r["year"] == "2023":
                self.assertEqual(r["EXP"],r["ONE"])

    def test_results_and_uncertainty(self):
        goals = {}
        with ZipFile(HERE/"gs_v13_clubs.zip") as z:
            for name in z.namelist():
                for g in json.loads(z.read(name))["games"]:
                    if g["gameType"] in (2,3):
                        goals[str(g["id"])] = g["homeTeam"]["score"]+g["awayTeam"]["score"]
        rows = [r for r in read("predictions") if r["year"] in ("2024","2025")
                and goals[r["game_id"]] != float(r["line"])]
        self.assertEqual(len(rows),156)
        weeks = np.array([date.fromisoformat(r["date"]).toordinal() for r in rows])
        weeks = (weeks-1)//7
        blocks = sorted(set(weeks))
        self.assertEqual(len(blocks),19)
        losses = {}
        y = np.array([goals[r["game_id"]] > float(r["line"]) for r in rows])
        for m in read("metrics"):
            if m["group"] != "primary":
                continue
            k = m["model"]
            p = np.array([float(r[k]) for r in rows])
            losses[k] = -np.log(np.where(y,p,1-p))
            self.assertAlmostEqual(losses[k].mean(),float(m["log_loss"]),13)
            self.assertAlmostEqual(np.mean((p-y)**2),float(m["brier"]),13)
        tests = sorted(read("tests"),key=lambda r:float(r["p_raw"]))
        self.assertEqual(len(tests),3)
        floor = 0
        for i,r in enumerate(tests):
            a,b = r["pair"].split("-")
            delta = losses[a]-losses[b]
            x = delta-delta.mean()
            membership = (weeks[:,None]==weeks[None,:]).astype(float)
            se = np.sqrt(19/18*(x@membership@x))/len(x)
            p = 2*t.cdf(-abs(delta.mean())/se,18)
            floor = max(floor,min(1,(3-i)*p))
            self.assertAlmostEqual(float(r["p_raw"]),p,11)
            self.assertAlmostEqual(float(r["holm"]),floor,11)
            omitted = [delta[weeks!=w].mean() for w in blocks]
            np.testing.assert_allclose([float(r[k]) for k in ("mean","low","high","omit_min","omit_max")],
                [delta.mean(),*t.interval(.95,18,loc=delta.mean(),scale=se),min(omitted),max(omitted)],
                rtol=0,atol=1e-12)
