"""Independent settlement, selection and metric checks for the historical Day-0 comparison."""
from collections import Counter
from math import log
from statistics import mean
import unittest

import direct_day0 as audit


def read(name):
    return audit.records((audit.frozen.HERE/name).read_bytes())


class MatchedNovember(unittest.TestCase):
    def test_signed_home_handicap(self):
        self.assertEqual(audit.outcomes(3,4,-1.5,6.5),{"ML":1,"PL":0,"OU":1})
        self.assertEqual(audit.outcomes(4,3,1.5,7),{"ML":0,"PL":1,"OU":None})
        self.assertEqual(audit.outcomes(4,2,1.5,6.5),{"ML":0,"PL":0,"OU":0})
        self.assertEqual(audit.outcomes(2,4,-1.5,6),{"ML":1,"PL":1,"OU":None})
        with self.assertRaises(AssertionError):
            audit.outcomes(3,3,1.5,6)

    def test_mixed_captures_and_misdated_games_fail(self):
        r = audit.saved("direct_v15_games.csv",audit.GAMES)[0]
        clocks = audit.saved("nov22_clocks.csv",audit.CLOCKS)
        quotes = [x for x in clocks if x["nhl_id"]==r["nhl_id"]]
        source, = [s for s in audit.saved("direct_v15_sources_verified.csv",audit.SOURCE) if s["date"]==r["date"]]
        self.assertEqual(audit.board(r,quotes,source)["game_id"],r["event_id"])
        for field in ("event_id","capture_sha256","observed","book_start","date","official_start"):
            changed = [dict(quotes[0],**{field:"2026-11-20T01:00:00+00:00"}),*quotes[1:]]
            with self.assertRaises(AssertionError):
                audit.board(r,changed,source)

    def test_unique_games_and_original_prices(self):
        sample = read("direct_day0_games.csv")
        self.assertEqual(len(sample),60)
        self.assertEqual(Counter(x["market"] for x in sample),{"ML":20,"PL":20,"OU":20})
        self.assertEqual(len({(x["nhl_id"],x["market"]) for x in sample}),60)
        prices = read("nov22_clocks.csv")
        for x in sample:
            self.assertEqual((x["evidence"],x["native_pair"]),("RECONSTRUCTION_ONLY","BLOCKED"))
            a,h = x["game"].split("@")
            self.assertEqual(x["target"],"Over" if x["market"]=="OU" else h)
            q = [r for r in prices if r["nhl_id"]==x["nhl_id"] and r["market"]==x["market"]]
            self.assertEqual(len(q),2)
            odds = {r["side"]:int(r["american"]) for r in q}
            p = {s:100/(100+n) if n>0 else n/(n-100) for s,n in odds.items()}
            self.assertAlmostEqual(float(x["market_p"]),p[x["target"]]/sum(p.values()),places=13)
            target, = [r for r in q if r["side"]==x["target"]]
            self.assertEqual(audit.num(target["line"]),audit.num(x["line"]))
            away,home = int(x["away_goals"]),int(x["home_goals"])
            if x["market"]=="OU":
                self.assertEqual(int(x["outcome"]),int(away+home>float(x["line"])))
            else:
                self.assertEqual(int(x["outcome"]),int(home-away > -float(x["line"] or 0)))
                self.assertEqual(x["v15"],"")

    def test_three_way_push_exclusion(self):
        x = dict(date="a",market="OU",outcome=None,nhl_id=1,day0=.4,day0_push=.1,v15=.5,v15_push=.2,market_p=.45)
        self.assertAlmostEqual(audit.three_way(x,"v15"),-log(.2))
        y = dict(x,date="b",nhl_id=2,outcome=1)
        z = dict(y,date="a",nhl_id=3)
        out = audit.evaluate([x,y,z])
        d, = [r for r in out if r["method"]=="day0" and r["weight_or_omitted"]=="games"]
        self.assertEqual((d["games"],d["decisions"],d["actual_pushes"]),(3,2,1))
        self.assertAlmostEqual(d["log_loss"],-log(.4))
        self.assertAlmostEqual(d["three_way_log_loss"],-(log(.1)+2*log(.36))/3)
        with self.assertRaises(ValueError):
            audit.three_way(dict(x,day0_push=0),"day0")

    def test_prior_v15_and_market_metrics(self):
        current = read("direct_day0_metrics.csv")
        for old in read("direct_v15_metrics.csv"):
            model = "v15" if old["method"]=="conditional_over" else "market_p"
            new, = [r for r in current if r["market"]=="OU" and r["method"]==model and
                    r["weight_or_omitted"]==old["weight_or_date_omitted"]]
            for key in ("log_loss","bias","brier"):
                self.assertAlmostEqual(float(old[key]),float(new[key]),places=13)

    def test_all_losses_and_weights(self):
        summary = read("direct_day0_metrics.csv")
        self.assertEqual(len(summary),35)
        for m in summary:
            mode = m["weight_or_omitted"]
            rows = [r for r in read("direct_day0_games.csv") if r["market"]==m["market"] and r["date"]!=mode]
            self.assertEqual(len(rows),int(m["decisions"]))
            groups = [[r for r in rows if r["date"]==d] for d in sorted({r["date"] for r in rows})] if mode=="dates" else [rows]
            def errors(g):
                return [abs(float(r[m["method"]])-int(r["outcome"])) for r in g]
            self.assertAlmostEqual(float(m["brier"]),mean(mean(e*e for e in errors(g)) for g in groups),places=13)
            self.assertAlmostEqual(float(m["log_loss"]),mean(mean(-log(1-e) for e in errors(g)) for g in groups),places=13)
            if m["three_way_log_loss"]:
                key = m["method"]+"_push"
                full = mean(mean(-log((1-e)*(1-float(r[key]))) for e,r in zip(errors(g),g,strict=True)) for g in groups)
                self.assertAlmostEqual(full,float(m["three_way_log_loss"]),places=13)
                self.assertAlmostEqual(float(m["unweighted_expected_pushes"]),sum(float(r[key]) for r in rows))
