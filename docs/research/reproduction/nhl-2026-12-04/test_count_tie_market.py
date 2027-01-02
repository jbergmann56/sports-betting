"""Check the matched-board comparison from archived prices, team grids and club finals."""
from collections import Counter,defaultdict
from datetime import date
import json
from math import exp, factorial, log, sqrt
import unittest
from zipfile import ZipFile

import numpy as np
from scipy.stats import t

from count_forward import HERE, PINS, local, records
from count_tie_market import METHODS, SCREEN, TIE, PARENT, PROTOCOL, sides
from test_count_tie import team_grid


def report(suffix):
    return records((HERE/f"count_tie_market_{suffix}.csv").read_bytes())


def decimal(s):
    a = int(s.replace("EVEN","100"))
    return 1+(a/100 if a>0 else -100/a)


class MatchedMarket(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = report("predictions")
        cls.games = {}
        with ZipFile(HERE/"gs_v13_clubs.zip") as z:
            for name in z.namelist():
                for g in json.loads(z.read(name))["games"]:
                    if g["gameType"] in (2,3):
                        score = g["homeTeam"]["score"]+g["awayTeam"]["score"]
                        assert cls.games.setdefault(str(g["id"]),score)==score

    def test_flow_and_frozen_rows(self):
        local(HERE/"../../decisions/2026-12-29-nhl-count-tie-market-protocol.md",PROTOCOL)
        screen = records(local(HERE/"count_forward_screen.csv",SCREEN))
        rows = records(local(HERE/"count_forward_predictions.csv",PARENT))
        self.assertEqual({r["game_id"] for r in screen if r["status"]=="ELIGIBLE"},
                         {r["game_id"] for r in self.rows})
        self.assertEqual(len(self.rows),175)
        for r,old in zip(self.rows,rows,strict=True):
            self.assertEqual({key:r[key] for key in old},old)
        boards = records(local(HERE/"selected_game_boards.csv",PINS["selected_game_boards.csv"]))
        totals = Counter((str(int(r["game_id"][:4])+1),r["population"]) for r in boards
                         if r["market"]=="Total" and r["side"]=="O")
        flow = report("flow")
        self.assertEqual(sum(totals.values()),218)
        self.assertEqual(totals,{(r["year"],r["population"]):int(r["boards"]) for r in flow})
        self.assertEqual((totals["2025","complete_date"],totals["2025","partial_date"]),(91,13))
        for r in flow:
            self.assertEqual(int(r["boards"]),sum(int(r[k]) for k in ("team_only","league_only","both","eligible")))

    def test_independent_team_grid_and_market(self):
        by_id = {r["game_id"]:r for r in records(local(HERE/"count_tie_predictions.csv",TIE))}
        prices = {(r["game_id"],r["side"]):r for r in records(local(HERE/"selected_game_boards.csv",
                  PINS["selected_game_boards.csv"])) if r["market"]=="Total"}
        for row in self.rows:
            gid = row["game_id"]
            line = float(row["line"])
            o,u = [prices[gid,s] for s in "OU"]
            for quote in (o,u):
                self.assertEqual(quote["capture_utc"],row["capture"])
                self.assertEqual(float(quote["handicap"]),line)
            market = decimal(u["american"])/(decimal(o["american"])+decimal(u["american"]))
            self.assertAlmostEqual(float(row["market"]),market,13)
            for k in ("EXP","ONE"):
                final,_ = team_grid(float(by_id[gid][k+"_reg"]))
                m = float(row[k+"_mu"])
                original = np.array([exp(-m)*m**j/factorial(j) for j in range(len(final))])
                for key,grid in ((k,original),("TIE_"+k,final)):
                    n = np.arange(len(grid))
                    a,b,p = [grid[mask].sum() for mask in (n>line,n<line,n==line)]
                    np.testing.assert_allclose([a,b,p,a/(a+b)],
                        [float(row[key+s]) for s in ("_over","_under","_push","")],rtol=0,atol=1e-12)
                    if line%1:
                        self.assertEqual(float(row[key+"_push"]),0.)
        with self.assertRaises(AssertionError):
            sides([0,.2,.3,.5],1.25)

    def test_metrics_and_uncertainty(self):
        rows = [r for r in self.rows if r["year"] in ("2024","2025")]
        diffs = defaultdict(list)
        seen = Counter()
        metrics = {r["model"]:r for r in report("metrics") if r["group"]=="primary"}
        for r in rows:
            week = date.fromisoformat(r["date"]).isocalendar()[:2]
            line = float(r["line"])
            y = self.games[r["game_id"]]
            side = "_over" if y>line else "_under" if y<line else "_push"
            for k in METHODS:
                if k!="market":
                    seen[k,"three"] -= log(float(r[k+side]))
                    if line.is_integer():
                        seen[k,line,"expected"] += float(r[k+"_push"])
                        seen[k,line,"actual"] += int(y==line)
                if y!=line:
                    p = float(r[k])
                    seen[k,"binary"] -= log(p if y>line else 1-p)
                    seen[k,"brier"] += (p-(y>line))**2
            for k in ("EXP","ONE"):
                a = "TIE_"+k
                diffs["three_"+a+"-"+k].append((week,log(float(r[k+side])/float(r[a+side]))))
                if y!=line:
                    def win(name):
                        p = float(r[name])
                        return p if y>line else 1-p
                    for ref in (k,"market"):
                        diffs["binary_"+a+"-"+ref].append((week,log(win(ref)/win(a))))
        self.assertEqual(len(rows),163)
        for k,m in metrics.items():
            self.assertAlmostEqual(seen[k,"binary"]/156,float(m["log_loss"]),13)
            self.assertAlmostEqual(seen[k,"brier"]/156,float(m["brier"]),13)
            if k!="market":
                self.assertAlmostEqual(seen[k,"three"]/163,float(m["three_loss"]),13)
            else:
                self.assertEqual(m["three_loss"],"")
        for r in report("pushes"):
            if r["group"]=="primary":
                k,l = r["model"],int(r["line"])
                self.assertAlmostEqual(seen[k,l,"expected"],float(r["expected"]),12)
                self.assertEqual(seen[k,l,"actual"],int(r["observed"]))
        tests = sorted(report("tests"),key=lambda a:float(a["p_raw"]))
        self.assertEqual(len(tests),6)
        self.assertEqual({r["test"] for r in tests},set(diffs))
        floor=0.
        for i,r in enumerate(tests):
            pairs = diffs[r["test"]]
            x = np.array([v for w,v in pairs])
            ids = np.array([100*w[0]+w[1] for w,v in pairs])
            self.assertEqual(len(set(ids)),19)
            self.assertEqual(len(x),int(r["n"]))
            z = x-x.mean()
            se = sqrt(19/18*(z@(ids[:,None]==ids[None,:])@z))/len(x)
            p = 2*t.cdf(-abs(x.mean())/se,18)
            floor = max(floor,min(1.,(6-i)*p))
            omitted = [x[ids!=w].mean() for w in set(ids)]
            np.testing.assert_allclose([float(r[c]) for c in ("mean","low","high","omit_min","omit_max","p_raw","holm")],
                [x.mean(),*t.interval(.95,18,loc=x.mean(),scale=se),min(omitted),max(omitted),p,floor],
                rtol=0,atol=1e-12)
