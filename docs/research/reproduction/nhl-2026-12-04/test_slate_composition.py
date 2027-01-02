"""Recheck archive identity, schedule boundaries and separation of external editions."""
import base64
from datetime import date
import gzip
import hashlib
import unittest

import slate_composition as sc
import summer_coupons as arc
import momentum_dec29_refresh as m

PINS = {
    "slate_composition_coverage":"fcef6125b78a21240af96f16cb80fdf3edb71132bee167bcbdf863a2c7ce1a1d",
    "slate_composition_blocks":"02ae48e26d742c2e9fbe73530691db7f97fecde1dfe27b8ed52f0b8a41b3d9d7",
    "slate_composition_gaps":"68b207ae53786c9f2f3d057d0017836f08b0ebc1729223562372e8ab2993e904",
    "slate_composition_targets":"8b49de9d1e7f948a4631e98a35782701e24098097a7fea2dda63c854ec3fa449",
    "summer_coupons_queries":"13cb6e26c5a52076c55479e38d16e6957fe3c9c0b33518eb68caadd54f2de116",
    "summer_coupons_sources":"eb89c52203f8b5b7c8827b864dd8081224b37d5d4b5650c43907c42a82138783",
    "summer_coupons_sides":"a7e922774e6b56b8278e3a33d7eebad5b9aec37b7da8f3ff5ed1985ac8fac9a2",
    "momentum_dec29_refresh":"db09bae4dfcd5da5f0b17929bab85acf79922881351aa2a970776248c455aed7",
}


def ledger(name):
    return sc.records(sc.local(sc.HERE/(name+".csv"),PINS[name]))


class Schedule(unittest.TestCase):
    def test_bands(self):
        self.assertEqual([sc.size_band(x) for x in (3,4,7,8,11,12)],
                         ["1_3","4_7","4_7","8_11","8_11","12_plus"])
        self.assertEqual([sc.slot(x) for x in (0,1,7200,7201)],["first","within_120","within_120","after_120"])
        with self.assertRaises(ValueError):
            sc.slot(-1)

    def test_weeks(self):
        self.assertEqual(sc.monday(date(2023,1,1)),"2022-12-26")
        self.assertEqual(sc.monday(date(2023,1,2)),"2023-01-02")
        self.assertEqual(sc.effective([1,3]),1.6)
        self.assertEqual(sc.effective([]),"")

    def test_omit_both(self):
        data = [dict(date=w,week=w,individual=x) for w,x in [("x",1),("x",0),("y",1),("z",0)]]
        item = sc.concentration(data,"individual")
        self.assertEqual(item["weeks"],2)
        self.assertAlmostEqual(item["omit_min_pct"],100/3)
        self.assertAlmostEqual(item["omit_max_pct"],200/3)
        self.assertEqual(sc.coverage([])["individual_pct"],"")

    def test_partitions(self):
        rows = ledger("slate_composition_coverage")
        for season in (*sc.SEASONS,"all"):
            data = [r for r in rows if r["season"]==season]
            for pool in sc.POOLS:
                k = pool+"_games"
                total, = [int(r[k]) for r in data if r["group"]=="all"]
                for field in sc.GROUPS:
                    self.assertEqual(sum(int(r[k]) for r in data if r["group"]==field),total)
        self.assertEqual(len(ledger("slate_composition_blocks")),16)

    def test_missing_vs_late(self):
        targets = ledger("slate_composition_targets")
        self.assertEqual(len({r["game_id"] for r in targets}),4012)
        old = sc.records(sc.local(sc.HERE/"selected_game_boards.csv",sc.BOARD))
        stamps = {r["game_id"]:r["capture_utc"] for r in old}
        self.assertEqual(sum(x["reason"]=="LATE_ONLY" for x in targets),32)
        for x in targets:
            gid = x["game_id"]
            self.assertEqual(gid in stamps,x["reason"]=="LATE_ONLY")
            if gid in stamps:
                self.assertGreaterEqual(sc.clock.utc(stamps[gid]),sc.datetime.fromisoformat(x["deadline"]))
        gaps = [r for r in ledger("slate_composition_gaps") if r["season"]=="all"]
        self.assertEqual(sum(int(r["partial_need_by_first"]) for r in gaps),119)


class Summer(unittest.TestCase):
    def test_paths(self):
        self.assertTrue(arc.candidate("https://www.bovada.lv/description/"))
        self.assertTrue(arc.candidate("https://www.bovada.lv/x?selectedPaths=1%2C2100%2C2"))
        self.assertFalse(arc.candidate("https://www.bovada.lv/x?selectedPaths=12100"))
        self.assertFalse(arc.candidate("https://www.bovada.lv/description/hockey/nhl?liveOnly=true"))

    def test_digest_before_unpacking(self):
        data = gzip.compress(b"[]")
        h = hashlib.sha256(data).hexdigest()
        key = base64.b32encode(hashlib.sha1(data).digest()).decode()
        self.assertEqual(arc.body(data,h,key),[])
        with self.assertRaises(AssertionError):
            arc.body(b"[]",h,key)
        with self.assertRaises(AssertionError):
            arc.body(data,h,"changed")

    def test_ambiguous_fixture(self):
        game = dict(away_abbr="NJD",home_abbr="BUF",start_time_utc="2024-10-04T17:00:00Z")
        e = dict(startTime=int(sc.datetime.fromisoformat(game["start_time_utc"]).timestamp()*1000),
                 description="New Jersey Devils @ Buffalo Sabres",
                 competitors=[dict(name="New Jersey Devils",home=False),dict(name="Buffalo Sabres",home=True)])
        self.assertEqual(arc.official_game(e,[game]),game)
        with self.assertRaises(ValueError):
            arc.official_game(e,[game,game])
        with self.assertRaises(ValueError):
            arc.official_game(e|{"startTime":e["startTime"]+1000},[game])

    def test_actual_responses(self):
        self.assertEqual(len(ledger("summer_coupons_queries")),13)
        meta = ledger("summer_coupons_sources")
        self.assertEqual(len(meta),46)
        self.assertEqual(sum(int(r["indexed_before"]) for r in meta),39)
        new = ledger("summer_coupons_sides")
        self.assertEqual(len({r["response_sha256"] for r in new}),2)
        for key in ("market_id","outcome_id","price_id","book_event_id"):
            self.assertTrue(all(r[key] for r in new))
        for t in {r["capture_utc"] for r in new}:
            r, = [r for r in meta if r["capture_utc"]==t]
            self.assertEqual((r["league_games"],r["live"]),("4","0"))
            self.assertEqual({g["response_sha256"] for g in new if g["capture_utc"]==t},{r["response_sha256"]})

    def test_distinct_editions(self):
        new = ledger("summer_coupons_sides")
        old = sc.records(sc.local(sc.HERE/"alternate_bovada_sides.csv",
                          "e68c5491a42e59b2a229506f8873ea9d0801428a8adef94a85f322ce0e0cd79d"))
        def index(rows):
            return {(r["game_id"],r["market"],r["side"]):r for r in rows}
        a,b,c = [index(r for r in new+old if r["capture_utc"]==t)
                 for t in ("20240803140417","20240821173833","20240830183136")]
        s = index(r for r in old if r["edition"]=="selected")
        self.assertEqual(len(a),24)
        self.assertEqual(a.keys(),b.keys())
        self.assertEqual(a.keys(),c.keys())
        def changes(x,k):
            return sum(a[j][k]!=x[j][k] for j in a)
        self.assertEqual([changes(b,k) for k in ("price_id","american","handicap")],[0,0,0])
        self.assertEqual([changes(c,k) for k in ("book_event_id","american","handicap")],[12,0,0])
        self.assertEqual([changes(s,k) for k in ("book_event_id","american","handicap")],[24,18,2])


class Publisher(unittest.TestCase):
    def test_frozen_edition(self):
        old = {r["game_id"]:r for r in sc.records(sc.local(sc.HERE/"momentum_dec29_pregame.csv",m.BASE))}
        new = ledger("momentum_dec29_refresh")
        self.assertEqual(len(old),11)
        self.assertEqual(old.keys(),{r["game_id"] for r in new})
        for row in new:
            self.assertEqual(row["first_home"],old[row["game_id"]]["momentum_p_home"])
            self.assertEqual((row["use"],row["favorite_changed"]),("DIAGNOSTIC_ONLY","0"))
            self.assertLess(row["received"],row["start"])
