"""Boundary tests and independent count checks, without private historical data."""
import gzip
import unittest
from collections import Counter,defaultdict
from io import BytesIO
from zipfile import ZipFile

import market_coverage as c
import market_coverage_registry as registry


def read(name,pin):
    return c.records(c.local(c.HERE/("market_coverage_"+name+".csv"),pin))


class MarketCoverage(unittest.TestCase):
    def test_precedence(self):
        for args,status in [((False,False,False,False),"inputs"),((True,False,False,False),"no_track"),
                            ((True,True,False,True),"line"),((True,True,True,False),"prices"),
                            ((True,True,True,True),"issuance"),((True,True,True),"issuance")]:
            self.assertEqual(c.failure(*args),status)

    def test_no_cross_edition_match(self):
        self.assertEqual(c.deepest([],"price"),"no_quote")
        sample = [dict(price_first=c.failure(False,True,True,True)),
                  dict(price_first=c.failure(True,True,True,False))]
        self.assertEqual(c.deepest(sample,"price"),"prices")
        self.assertEqual(c.deepest(sample[::-1],"price"),"prices")

    def test_identity(self):
        r = {"game_id":"g","capture_utc":"c","response_sha256":"h","event_id":"id"}
        for bad in ([r,r],[r|{"event_id":""}]):
            with self.assertRaises(AssertionError):
                c.unique(bad,c.IDENTITY)

    def test_compressed(self):
        buf = BytesIO()
        with ZipFile(buf,"w") as z:
            z.writestr("inner",gzip.compress(b"SEGMENT_ROUTER"))
        hits,forms = defaultdict(list),Counter()
        registry.scan(buf.getvalue(),forms,hits)
        self.assertEqual(forms,dict(zip=1,gzip=1,payloads=1))
        self.assertEqual(hits,{b"segment_router":[c.sha256(b"SEGMENT_ROUTER").hexdigest()]})

    def test_counts(self):
        rows = read("games","f4b0cf68bd78b04eb68a5cd3cf6182dd9aef4487470958b241ec200afba3fc96")
        self.assertEqual(len(rows),12594)
        self.assertEqual(len(set((r["game_id"],r["market"]) for r in rows)),12594)
        self.assertEqual({r["replay"] for r in rows},{"BLOCKED"})
        for k,n,struct in [("ML",338,175),("PL",312,104),("OU",360,64)]:
            group = [r for r in rows if r["market"]==k]
            self.assertEqual(len(group),4198)
            self.assertEqual(sum(int(r["price_track"]) for r in group),n)
            self.assertEqual(sum(r["selected_s_first"]=="issuance" for r in group),struct)
            self.assertEqual(sum(r["left_quote"]==r["right_quote"]=="UNSCORED" for r in group),3980)
            self.assertEqual(sum(r["original_game"]=="0" and r["editions"]!="0" for r in group),194)
        exact = [r for r in rows if r["any_p_first"]=="issuance"]
        self.assertEqual(len(exact),12)
        self.assertEqual({(r["market"],r["week"],r["role"]) for r in exact},{("OU","2024-10-07","holdout_2025")})
        self.assertEqual(sum(r["selected_p_first"]=="issuance" for r in rows),4)

    def test_one_receipt(self):
        rows = read("editions","2aa1b68619ddc2e388079ead57aa7b0e0ceb7cdc8aa0e69b2186836b1671d2de")
        groups = defaultdict(set)
        for r in rows:
            groups[tuple(r[k] for k in c.IDENTITY)].add(r["market"])
        self.assertEqual(len(groups),272)
        self.assertTrue(all(v=={"ML","PL","OU"} for v in groups.values()))
        self.assertEqual(len({r["response_sha256"] for r in rows}),41)
        self.assertEqual(len({r["game_id"] for r in rows if r["v3_other_book_equal"]=="1"}),10)
        self.assertEqual(sum(r["price_first"]=="issuance" for r in rows),22)
        self.assertTrue(all(r["clock"]=="1" and r["price_line"]==r["left_price_equal"]==
                            r["right_price_equal"]=="1" for r in rows if r["price_first"]=="issuance"))

    def test_blocks(self):
        summary = read("summary","869079ead34df6c1780df66f80dc9f7f76b2680f5ace7972998e7288ac772735")
        weeks = read("weeks","3f5e8f487a3dade8a6b592630ef42ec12e22aa4951d4807af0ea784b8ac59101")
        self.assertEqual(len(weeks),112*6)
        for total in summary:
            rows = [r for r in weeks if total["season"] in (r["season"],"all") and
                    (r["cohort"],r["market"])==(total["cohort"],total["market"])]
            for col in list(total)[6:]:
                self.assertEqual(sum(int(r[col]) for r in rows),int(total[col]))
