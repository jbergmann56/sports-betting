from fractions import Fraction
from hashlib import sha256
import unittest

import numpy as np
import earlier_ml as earlier
import gs_handicap as h
import gs_one_year as yr
import october_named_sources as names


class Sources(unittest.TestCase):
    def test_match_encodings(self):
        markers = names.prepare(["NHL_OU_OVER_W8PLUS","SEGMENT_ROUTER"])
        for enc in ("utf8","utf-16le","utf-16be"):
            self.assertEqual(names.matches("nhl_ou_over_w8plus_v0.1".encode(enc),markers),{"NHL_OU_OVER_W8PLUS"})
        self.assertFalse(names.matches(b"NHL_OU v0.1",markers))

    def test_chunks(self):
        digest = sha256(b"abc").hexdigest()
        self.assertEqual(names.checked([(0,b"a"),(1,b"bc")],digest,2,3),b"abc")
        for parts in ([],[(1,b"a"),(0,b"bc")],[(0,b"a"),(1,b"dc")],[(0,b"abc")]):
            with self.assertRaises(ValueError):
                names.checked(parts,digest,2,3)

    def test_prices(self):
        p,q = earlier.normalize("205.0","-230")
        self.assertEqual(p,Fraction(660,2063))
        self.assertEqual(p+q,1)
        self.assertEqual(earlier.normalize("-110","-110"),(Fraction(1,2),)*2)
        for bad in ("0","-98","10.5","150.5"):
            with self.assertRaises(ValueError):
                earlier.normalize(bad,"-110")

    def test_no_imputation(self):
        r = dict(ml_eligible="0",ml_away="",ml_home="",market_away_no_vig="",market_home_no_vig="")
        self.assertEqual(earlier.disposition(r),"BLOCKED")
        with self.assertRaises(ValueError):
            earlier.disposition(dict(r,market_home_no_vig=".5"))
        r.update(ml_eligible="1",ml_away="-110",ml_home="-110",
                 ml_away_audit_status="directly_recovered",ml_home_audit_status="directly_recovered")
        self.assertEqual(earlier.disposition(r),"CHECK_SOURCE")
        with self.assertRaises(AssertionError):
            earlier.disposition(dict(r,ml_away_audit_status="source_conflicted"))
        with self.assertRaises(AssertionError):
            earlier.disposition(dict(r,market_away_no_vig=".6",market_home_no_vig=".4"))

    def test_separate_supplement(self):
        rows = h.v.records(h.v.local(h.v.HERE/"earlier_ml_derived.csv",
            "7de1a2b7261312549e5b2457e2ed86e2ddfa841f48e50e4a702f9465a955224d"))
        self.assertEqual(len({r["game_id"] for r in rows}),7)
        self.assertEqual(sum(r["away"]=="SEA" for r in rows),6)
        for r in rows:
            self.assertEqual(r["replay"],"BLOCKED")
            self.assertEqual(r["capture"],"UNKNOWN")
            self.assertEqual(r["bookmaker"],"UNSPECIFIED")
            self.assertEqual(Fraction(r["away_fair_fraction"])+Fraction(r["home_fair_fraction"]),1)


class HandicapTests(unittest.TestCase):
    def test_home_thresholds(self):
        weights = {-2:1,-1:2,0:3,1:1,4:2,5:2,7:3,8:2}
        exact = {k:Fraction(v,16) for k,v in weights.items()}
        probs = [float(exact.get(i,0)) for i in range(-8,9)]
        self.assertEqual(h.tails(probs,exact,10/16),[15/16,10/16,7/16,2/16])
        with self.assertRaises(AssertionError):
            h.tails(probs,exact,10/13)

    def test_clusters(self):
        example = [dict(date=str(i),week=str(i//2),x=float(i%3)) for i in range(28)]
        r = h.paired(example,"x")
        self.assertEqual(r["weeks"],14)
        self.assertEqual(r["n"],28)
        self.assertEqual(r["status"],"OK")
        x = np.array([r["x"] for r in example])
        self.assertAlmostEqual(r["se"],np.std(x.reshape(-1,2).mean(axis=1),ddof=1)/14**.5)
        self.assertEqual(h.paired(example[:20],"x")["status"],"FEW_WEEKS")
        self.assertEqual(h.paired([dict(r,x=0) for r in example],"x")["status"],"ZERO_VARIANCE")
        with self.assertRaises(ValueError):
            h.paired(example+example,"x")

    def test_unavailable_test(self):
        tests = [{"p":.005},{"p":.009}]+[{} for _ in range(6)]
        h.adjust(tests)
        self.assertAlmostEqual(tests[0]["holm"],.04)
        self.assertAlmostEqual(tests[1]["holm"],.063)
        self.assertNotIn("holm",tests[2])
        with self.assertRaises(AssertionError):
            h.adjust(tests[:-1])

    def test_incomplete(self):
        with self.assertRaises(AssertionError):
            h.summarize([dict(date="a",home_handicap=1.5)])
        with self.assertRaises(ValueError):
            list(h.slate({"games":2},[{"game_id":1}],[],[],{}))


class AnnualTests(unittest.TestCase):
    def setUp(self):
        self.train = [dict(game_id=i,date="2023-04-12",season_end="2023",status="TRAIN",margin=i+1,
                           bucket=i,home_goals=i+1,away_goals=0) for i in range(5)]

    def test_no_overlap(self):
        with self.assertRaises(ValueError):
            yr.fit(self.train,"2023")
        with self.assertRaises(ValueError):
            yr.fit(self.train+[self.train[0]],"2024")
        with self.assertRaises(ValueError):
            yr.fit(self.train[1:],"2024")
        with self.assertRaises(ValueError):
            yr.verify_day(self.train,"2023","2023-04-12")

    def test_distribution(self):
        bins,pool,hist,size = yr.fit(self.train,"2024")
        self.assertEqual(sum(size),5)
        self.assertAlmostEqual(bins[0][11],21/101)
        self.assertAlmostEqual(pool[11],.2)
        scores,tails = yr.predict(self.train[:2],3,bins,pool,hist,False)
        self.assertAlmostEqual(scores["home"],1)
        self.assertAlmostEqual(tails[2],19/25)
        self.assertAlmostEqual(tails[3],6/25)

    def test_block_date(self):
        games = [dict(self.train[0],status="BLOCKED_MISSING_ML"),self.train[1]]
        self.assertEqual(yr.verify_day(games,"2023","2022-04-12"),[0])
        with self.assertRaises(ValueError):
            yr.verify_day(games+[games[0]],"2023","2022-04-12")

    def test_tie_handling(self):
        rows = [dict(year="2024",margin=0,one_decisive_log=None,pooled_decisive_log=None),
                dict(margin=1,date="d",week="w",one_decisive_log=.5,pooled_decisive_log=.8)]
        result = yr.compare(rows,"pooled","decisive_log")
        self.assertEqual(result["omitted"],1)
        self.assertAlmostEqual(result["estimate"],-.3)
        rows[1]["one_decisive_log"] = float("inf")
        self.assertEqual(yr.compare(rows,"pooled","decisive_log")["status"],"NONFINITE_OR_EMPTY")
