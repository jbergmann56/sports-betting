import math
import unittest
import numpy as np
from scipy.stats import t

import complete_clock_totals as study


class ClockTotalsTests(unittest.TestCase):
    def test_cutoffs_on_last_game(self):
        self.assertTrue(study.qualifies((86400,86500),True,"scheduled24"))
        self.assertFalse(study.qualifies((86400,86500),True,"reported24"))
        self.assertTrue(study.qualifies((86400,86500),True,"unlimited"))
        for rule in study.SETS:
            self.assertFalse(study.qualifies((3,5),False,rule))
            self.assertFalse(study.qualifies((0,6),True,rule))
        with self.assertRaises(ValueError):
            study.qualifies((1,2),True,"wrong")

    def test_week_linkage(self):
        rows = [dict(week=k,response_sha256=v) for k,v in
                [("C","1"),("B","1"),("B","2"),("A","2"),("D","3")]]
        expected = dict(A="A",B="A",C="A",D="D")
        self.assertEqual(study.groups(rows),expected)
        self.assertEqual(study.groups(rows[::-1]),expected)

    def test_duplicate_or_missing(self):
        with self.assertRaises(ValueError):
            study.indexed([dict(g=1),dict(g=1)],"g")
        with self.assertRaises(ValueError):
            study.groups([dict(week="1",response_sha256="")])

    def test_market_normalization(self):
        self.assertEqual(study.fair("-118","-118"),.5)
        self.assertAlmostEqual(study.fair("EVEN","-120"),11/23)
        self.assertAlmostEqual(study.fair("+125","-135")+study.fair("-135","+125"),1.)

    def test_outcomes_and_probability_order(self):
        rows = [dict(date="x",actual=y,line=6.,EXP_over=.4,EXP_under=.5,EXP_push=.1,EXP=4/9,market=.5)
                for y in "OUP"]
        summary = study.summary(rows,"EXP")
        self.assertEqual(summary["decisions"],2)
        self.assertAlmostEqual(summary["predicted_pushes"],.3)
        self.assertAlmostEqual(summary["log_loss"],-math.log(20/81)/2)
        self.assertAlmostEqual(summary["three_loss"],-math.log(.02)/3)
        self.assertAlmostEqual(summary["bias"],-1/18)
        market = study.summary(rows,"market")
        self.assertEqual(market["brier"],.25)
        self.assertIsNone(market["three_loss"])
        self.assertIsNone(market["predicted_pushes"])

    def test_invalid_push_on_half(self):
        with self.assertRaises(AssertionError):
            study.summary([dict(actual="U",date="x",line=6.5,EXP_over=.4,EXP_under=.5,EXP_push=.1,EXP=4/9)],"EXP")

    def test_no_clipping(self):
        self.assertIsNone(study.loss(dict(actual="P"),"market"))
        self.assertAlmostEqual(study.loss(dict(actual="U",p=.999999),"p"),-math.log(1-.999999))

    def test_cluster_score(self):
        a = np.array([.1,.3,-.05,-.2,.4])
        r = study.clustered(a,["A","A","B","B","C"])
        x = .11
        se = math.sqrt(1.5*((.4-2*x)**2+(-.25-2*x)**2+(.4-x)**2))/5
        self.assertAlmostEqual(r["low"],x-t.ppf(.975,2)*se)
        self.assertAlmostEqual(r["p_raw"],2*t.cdf(-abs(x/se),2))
        self.assertAlmostEqual(r["omit_min"],.15/4)
        self.assertAlmostEqual(r["omit_max"],.8/3)
        self.assertEqual(study.clustered(a,["A"]*5),{})

    def test_holm_four(self):
        got = study.holm(dict(a=.02,b=.001,c=.023,d=.7))
        self.assertEqual(got,dict(a=.06,b=.004,c=.06,d=.7))

    def test_alternate_response_must_have_own_clock_and_exact_pair(self):
        same = dict(game_id="1",date="D",market_id="m")
        ref = dict(same,event_id="e",capture_utc="old",response_sha256="original",price_id="p",other_price_id="q",
                   outcome_id="i",other_outcome_id="j",american="-110",other_american="-110",line=6.,market=.5)
        c = dict(same,event_id="e",capture_utc="earlier",response_sha256="new",issuance="UNVERIFIED",replay="BLOCKED")
        o = dict(same,capture_utc="earlier",response_sha256="new",prior_capture="old",prior_sha256="original",
                 market="OU",side="O",book_event_id="e",outcome_id="i",price_id="p",american="-110",line="6",
                 original_url="url",request_utc="t1",retrieved_utc="t2",first_start="t3")
        u = dict(o,side="U",outcome_id="j",price_id="q")
        study.verify_pair(ref,(o,u),c)
        with self.assertRaises(AssertionError):
            study.verify_pair(ref,(o,u),dict(c,capture_utc="old"))
        for field in ("price_id","outcome_id","american","line","response_sha256","capture_utc","market_id"):
            with self.assertRaises(AssertionError):
                study.verify_pair(ref,(o,dict(u,**{field:"7"})),c)

class PublishedComparison(unittest.TestCase):
    def read(self,label):
        import csv
        with (study.HERE/("complete_clock_totals_"+label+".csv")).open() as file:
            return list(csv.DictReader(file))

    def test_all_contracts(self):
        import csv
        with (study.HERE/"slate_receipt_latest_sides.csv").open() as file:
            quotes = {(r["game_id"],r["side"]):r for r in csv.DictReader(file) if r["market"]=="OU"}
        with (study.HERE/"early_quotes_leads.csv").open() as file:
            clocks = {(r["game_id"],r["response_sha256"]):r for r in csv.DictReader(file)}
        games = self.read("games")
        days = {r["date"] for r in games}
        self.assertEqual(len(games),126)
        self.assertEqual({r["game_id"] for r in games},{gid for (gid,side),q in quotes.items() if q["date"] in days})
        for r in games:
            gid = r["game_id"]
            for side,prefix in (("O",""),("U","other_")):
                q = quotes[gid,side]
                self.assertEqual((r["response_sha256"],r["capture_utc"]),(q["response_sha256"],q["capture_utc"]))
                self.assertEqual(float(r["line"]),float(q["line"]))
                for field in ("outcome_id","price_id","american"):
                    self.assertEqual(r[prefix+field],q[field])
            d = [clocks[x["game_id"],x["response_sha256"]] for x in games if x["date"]==r["date"]]
            self.assertTrue(all(c["common_clock"]=="1" for c in d))
            for field in ("scheduled","reported"):
                self.assertEqual(r[field+"24"]=="1",all(0<int(c[field])<=86400 for c in d))

    def test_scores(self):
        games = self.read("games")
        for r in self.read("summary"):
            rows = [x for x in games if x[r["rule"]]=="1" and r["season"] in ("all",x["year"])]
            k = r["model"]
            self.assertEqual(len(rows),int(r["games"]))
            y = np.sign([int(x["goals"])-float(x["line"]) for x in rows])
            mask = y!=0
            labels = y[mask]>0
            prob = np.array([float(x[k]) for x in rows])[mask]
            self.assertAlmostEqual(float(r["bias"]),prob.mean()-labels.mean(),12)
            self.assertAlmostEqual(float(r["brier"]),np.mean((prob-labels)**2),12)
            self.assertAlmostEqual(float(r["log_loss"]),-np.log(np.where(labels,prob,1-prob)).mean(),12)
            if k!="market":
                pmf = np.array([[float(x[k+"_"+s]) for s in ("under","push","over")] for x in rows])
                observed = np.eye(3)[1+y.astype(int)]
                self.assertAlmostEqual(float(r["three_loss"]),-np.log((pmf*observed).sum(axis=1)).mean(),12)
                self.assertAlmostEqual(float(r["full_brier"]),((pmf-observed)**2).sum(axis=1).mean(),12)
                self.assertAlmostEqual(float(r["predicted_pushes"]),pmf[:,1].sum(),12)

    def test_paired_intervals(self):
        from scipy.special import stdtr
        games = self.read("games")
        for r in self.read("contrasts"):
            rows = [x for x in games if x[r["rule"]]=="1" and x["actual"]!="P"]
            def likelihood(row,k):
                v = float(row[k])
                return v if row["actual"]=="O" else 1-v
            diff = np.log([likelihood(x,"market")/likelihood(x,r["model"]) for x in rows])
            # No source spans multiple weeks within the verified sample.
            self.assertTrue(all(len({x["week"] for x in rows if x["response_sha256"]==h})==1
                                for h in set(x["response_sha256"] for x in rows)))
            labels = np.array([x["week"] for x in rows])
            g = len(set(labels))
            totals = np.array([(diff[labels==w]-diff.mean()).sum() for w in set(labels)])
            se = totals.std(ddof=1)*math.sqrt(g)/len(rows)
            self.assertEqual(g,int(r["groups"]))
            self.assertAlmostEqual(diff.mean(),float(r["delta"]),12)
            for k,tail in (("low",.025),("high",.975)):
                self.assertAlmostEqual(stdtr(g-1,(float(r[k])-diff.mean())/se),tail,9)
            if r["rule"]=="scheduled24":
                self.assertAlmostEqual(2*stdtr(g-1,-abs(diff.mean()/se)),float(r["p_raw"]),12)
                self.assertGreater(float(r["p_raw"]),.25)
                self.assertEqual(float(r["holm"]),1.)
