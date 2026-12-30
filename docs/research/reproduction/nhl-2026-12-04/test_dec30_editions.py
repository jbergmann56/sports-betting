import unittest
from decimal import Decimal as D

import dec30_editions as e


class ExternalTests(unittest.TestCase):
    def test_receipt(self):
        start = "2026-12-30T21:00:00Z"
        self.assertEqual(e.horizon(start,"2026-12-30T14:30:00-06:00"),.5)
        with self.assertRaises(AssertionError):
            e.horizon(start,start)

    def test_probabilities(self):
        self.assertEqual(e.binary(D(".4"),D(".6")),D(".6"))
        for away,home in ((".4",".5"),("0","1"),("1.01","-.01")):
            with self.assertRaises(AssertionError):
                e.binary(D(away),D(home))

    def test_gap_and_favorite(self):
        rows = [dict(game_id="1",x=D(".60"),y=D(".42")),dict(game_id="2",x=D(".55"),y=D(".65"))]
        r = e.compare(rows,"x","y")
        self.assertEqual((r["signed_pp"],r["absolute_pp"],r["ids"]),(4,14,"1"))
        with self.assertRaises(AssertionError):
            e.compare(rows+rows,"x","y")
        with self.assertRaises(AssertionError):
            e.compare([dict(rows[0],x=D(".50"))],"x","y")

    def fixture(self):
        pair = dict(away="A",home="B",local_event="local",start_utc="2026-12-30T21:00:00Z")
        source,delivery = [],[]
        for team,w,l in (("A",".4",".6"),("B",".6",".4")):
            row = dict(market="ML",selection=team,game="A @ B",start_utc=pair["start_utc"],
                       line="",authorized_stake_usd="0",american_odds="-110")
            source.append(dict(row,date=e.native.DAY,model_version=e.DAY0,game_id="local",
                               model=e.DAY0,model_p_win=w,model_p_loss=l,model_p_push="0"))
            delivery.append(dict(row,p_win=w,p_push="0",role="CHAMPION",forecast_version=e.DAY0))
        return pair,source,delivery

    def test_version_and_identity(self):
        pair,src,out = self.fixture()
        self.assertEqual(e.matched(pair,e.DAY0,src,out),D(".6"))
        for k,v in (("model_version","shadow"),("game_id","other"),("line","1.5"),("market","PL"),
                    ("date","2026-12-29"),("model_p_push",".1"),("model_p_win",".51")):
            with self.assertRaises((AssertionError,ValueError)):
                e.matched(pair,e.DAY0,[dict(src[0],**{k:v}),src[1]],out)

    def test_challenger(self):
        pair,src,out = self.fixture()
        for r,x in zip(src,out):
            x.update(forecast_version=e.native.W8,role="RESEARCH_CHALLENGER")
            r.update(model=e.native.W8,family="ML",matchup=r["game"],event_id="local",handicap="",
                     probability_win=r["model_p_win"],probability_lose=r["model_p_loss"],probability_push="0",
                     feature_asof="2026-12-29",feature_cutoff_exclusive=e.native.DAY,model_package_sha256=e.W8HASH)
        self.assertEqual(e.matched(pair,e.native.W8,src,out),D(".6"))
        for k,v in (("feature_asof",e.native.DAY),("model_package_sha256","wrong"),("model","shadow")):
            with self.assertRaises((AssertionError,ValueError)):
                e.matched(pair,e.native.W8,[dict(src[0],**{k:v}),src[1]],out)

    def test_missing_side_and_duplicates(self):
        pair,src,out = self.fixture()
        for rows in (out[:1],out+out):
            with self.assertRaises(ValueError):
                e.matched(pair,e.DAY0,src,rows)
