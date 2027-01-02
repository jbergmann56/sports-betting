"""Independent checks of the direct-market evidence and date weighting."""
from collections import Counter
from datetime import datetime
from math import log
from statistics import mean
import unittest

import direct_v15 as audit


def rows(name):
    return audit.records((audit.src.HERE/("direct_v15_"+name+".csv")).read_bytes())


class DirectV15(unittest.TestCase):
    def test_raw_main_filter_retains_identifiers(self):
        def market(k,main,live):
            return dict(id=k,period=dict(main=main,live=live,description="Game"))
        main = dict(description="Game Lines",defaultType=True,alternateType=False,
                    markets=[market(i,True,False) for i in range(3)]+[market(4,True,True),market(5,False,False)])
        alt = dict(main,alternateType=True)
        full = dict(payload=[dict(events=[dict(displayGroups=[main,alt])])])
        filtered = audit.main_only(full)
        group, = filtered["payload"][0]["events"][0]["displayGroups"]
        self.assertEqual([m["id"] for m in group["markets"]],[0,1,2])
        self.assertEqual(len(main["markets"]),5)
        main["markets"].append(market(6,True,False))
        with self.assertRaises(AssertionError):
            audit.main_only(full)

    def test_side_lineage(self):
        source = {r["date"]:r for r in rows("sources_verified")}
        clocks = audit.records((audit.src.HERE/"nov22_clocks.csv").read_bytes())
        games = rows("games")
        self.assertEqual(len(set(r["nhl_id"] for r in games)),20)
        self.assertEqual(len(games),20)
        for r in games:
            q = [x for x in clocks if x["nhl_id"]==r["nhl_id"]]
            self.assertEqual(len(q),6)
            for x in q:
                self.assertEqual(x["capture_sha256"],source[r["date"]]["sqlite_capture_sha256"])
                self.assertEqual((x["event_id"],x["observed"]),(r["event_id"],r["observed"]))
                self.assertLess(datetime.fromisoformat(x["observed"]),datetime.fromisoformat(r["official_start"]))
            def implied(american):
                return 100/(100+american) if american>0 else -american/(100-american)
            pair = {x["side"]:implied(int(x["american"])) for x in q if x["market"]=="OU"}
            self.assertAlmostEqual(float(r["market_over"]),pair["Over"]/sum(pair.values()),places=13)
            self.assertEqual((r["sqlite_scores"],r["workbook"],r["issue_time"],r["native_pair"]),
                             ("UNSCORED","V15_ONLY","UNKNOWN","BLOCKED"))

    def test_two_feeds(self):
        other = rows("coupons")
        self.assertEqual(len({r["outcome_id"] for r in other}),90)
        self.assertEqual(Counter((r["market"],r["direct_price"]==r["coupon_price"]) for r in other
                                 if r["direct_id"]!=r["coupon_id"]),{("ML",True):2,("PL",True):2,("OU",False):4})
        self.assertTrue(all(r["direct_at"]!=r["coupon_at"] and r["used_for_scoring"]=="DIRECT_ONLY" for r in other))

    def test_probability_mass(self):
        g = rows("games")
        self.assertEqual(Counter(float(r["line"]) for r in g),{5.5:2,6.0:9,6.5:9})
        for r in g:
            o,p,u = [float(r[k]) for k in ("p_over","p_push","p_under")]
            self.assertAlmostEqual(o+p+u,1,places=13)
            self.assertAlmostEqual(o/(o+u),float(r["conditional_over"]),places=13)
            self.assertEqual(p>0,float(r["line"]).is_integer())
            self.assertLess(float(r["max_error"]),1e-12)
        self.assertAlmostEqual(sum(float(r["p_push"]) for r in g),1.4367100398438,places=11)

    def test_synthetic_push_exclusion(self):
        sample = [dict(date="a",line=6,final_total=6),dict(date="b",line=6,final_total=7,
                  market_over=0.5,conditional_over=0.6)]
        computed = audit.evaluate(sample)
        self.assertEqual(len(computed),4)
        self.assertTrue(all(r["games"]==1 and r["over_rate"]==1 for r in computed))
        self.assertEqual(audit.evaluate(sample[:1]),[])

    def test_metrics(self):
        data = rows("games")
        self.assertEqual(sum(int(x["final_total"])>float(x["line"]) for x in data),17)
        self.assertEqual(len(rows("metrics")),10)
        for m in rows("metrics"):
            active = [x for x in data if x["date"]!=m["weight_or_date_omitted"]]
            self.assertEqual(len(active),int(m["games"]))
            groups = [[x for x in active if x["date"]==d] for d in audit.SOURCES] if m["weight_or_date_omitted"]=="dates" else [active]
            def errors(group):
                return [abs(float(x[m["method"]])-int(int(x["final_total"])>float(x["line"]))) for x in group]
            brier = mean(mean(e*e for e in errors(g)) for g in groups)
            loss = mean(mean(-log(1-e) for e in errors(g)) for g in groups)
            self.assertAlmostEqual(brier,float(m["brier"]),places=13)
            self.assertAlmostEqual(loss,float(m["log_loss"]),places=13)
