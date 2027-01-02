import math
from statistics import mean
import unittest

import earlier_november as e


def read(name):
    return e.records((e.common.frozen.HERE/(name+".csv")).read_bytes())


class EarlierNovember(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for name in ("games","metrics","sides","features","history"):
            setattr(cls,name,read("earlier_november_"+name))

    def test_evidence(self):
        hashes = {
            "games":"588e5397276ff55f6a2731d66dbd241d3295b3f4d0f22921efb5ce644b287db9",
            "metrics":"ee3baf54102bd709fc61afb6cc4d8a52f55aba34f9feaf77800440bb0b9e5c40",
            "sides":"3549a8d5f83ab5a240ed11b5f13de5393e64df2260c532a9230e87c32575c9db",
            "history":"57980623a706c80f5de387b89db7854aa529cb7b667e12b0ddcd1f5a695310ef",
            "features":"c8eb5e6f8c9695be9a88e824f4ae43de52c413937b9a18d62b7af457d87ec6f3"}
        for k,v in hashes.items():
            self.assertEqual(e.common.saved("earlier_november_"+k+".csv",v),getattr(self,k))

    def test_clocks_and_separation(self):
        ids = {r["nhl_id"] for r in self.games}
        self.assertEqual(len(ids),23)
        for other in ("direct_day0_games","nov_benchmark_games"):
            self.assertTrue(ids.isdisjoint(x["nhl_id"] for x in read(other)))
        self.assertEqual(len(self.history),9)
        for t in self.history:
            self.assertLess(e.utc(t["end_minute_utc"])+e.timedelta(minutes=1),e.utc(t["cutoff"]))
        for f in self.features:
            self.assertLess(f["history_through"],f["date"])
            self.assertEqual(int(f["history_games"]),264 if f["date"].endswith("07") else 298)
        self.assertEqual({x["nhl_id"] for x in self.features},ids)
        self.assertTrue(all(x["native_pair"]=="BLOCKED" for x in self.games))
        for r in self.sides:
            self.assertEqual(r["forecast_issuance"],"UNVERIFIED")
            self.assertLessEqual(e.utc(r["as_of"]),e.utc(r["captured"]))
            self.assertLess(e.utc(r["captured"]),e.utc(r["book_start"]))

    def test_markets(self):
        self.assertEqual(len({r["quote_id"] for r in self.sides}),138)
        for x in self.games:
            pair = [q for q in self.sides if q["nhl_id"]==x["nhl_id"] and e.MARKETS[q["market"]]==x["market"]]
            self.assertEqual(len(pair),2)
            pair.sort(key=lambda r:r["side"] not in ("Home","Over"))
            def implied(q):
                a = float(q["american"])
                return (100 if a>0 else abs(a))/(100+abs(a))
            self.assertAlmostEqual(implied(pair[0])/sum(map(implied,pair)),float(x["market_p"]))
            ag,hg = int(x["away_goals"]),int(x["home_goals"])
            self.assertEqual(x["line"],str(float(pair[0]["line"])) if pair[0]["line"] else "")
            margin = hg-ag+float(x["line"] or 0) if x["market"]!="OU" else hg+ag-float(x["line"])
            self.assertEqual(x["outcome"],str(int(margin>0)) if margin else "")
            for i,r in enumerate(pair):
                p = float(x["day0"])
                self.assertAlmostEqual(float(r["day0_saved_win"]),(1-p if i else p)*(1-float(x["day0_push"])))

    def test_reject_wrong_contract_or_conditional_win(self):
        q = dict(market="Total",side="Over",line="6",american="-102")
        hit = dict(line="6.0",game="A @ B",selection="Over")
        x = dict(market="OU",release="Day0",day0=.5,day0_push=.16)
        self.assertAlmostEqual(e.verify_side(q,hit,"Day0",.42,-102,x),0)
        for change,p in ((dict(line="6.5"),.42),(dict(american="-103"),.42),({},.50)):
            with self.assertRaises(AssertionError):
                e.verify_side(q|change,hit,"Day0",p,-102,x)

    def test_metrics(self):
        self.assertEqual(len(self.metrics),28)
        for r in self.metrics:
            m,k,w = r["market"],r["method"],r["weight_or_omitted"]
            keep = [x for x in self.games if x["market"]==m and x["date"]!=w]
            groups = [[x for x in keep if x["date"]==d] for d in sorted({x["date"] for x in keep})] if w=="dates" else [keep]
            def avg(fn):
                return mean(mean(fn(x) for x in g) for g in groups)
            def observed(x):
                return float(x[k]) if x["outcome"]=="1" else 1-float(x[k])
            self.assertEqual(len(keep),int(r["decisions"]))
            self.assertAlmostEqual(float(r["log_loss"]),avg(lambda x:-math.log(observed(x))))
            self.assertAlmostEqual(float(r["brier"]),avg(lambda x:(1-observed(x))**2))
            self.assertAlmostEqual(float(r["bias"]),avg(lambda x:float(x[k])-int(x["outcome"])))
            if m=="OU" and k!="market_p":
                self.assertAlmostEqual(float(r["three_way_log_loss"]),
                                       avg(lambda x:-math.log(observed(x)*(1-float(x[k+"_push"])))))
            else:
                self.assertFalse(r["three_way_log_loss"])
