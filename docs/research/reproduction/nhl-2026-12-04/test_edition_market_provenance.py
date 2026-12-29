"""Check every edition, counterexample and unique game count without private raw files."""
from collections import Counter,defaultdict
from datetime import datetime
import unittest

from edition_market_provenance import (BASE, HERE, build, compare, load, local, raw, records,
                                       rollup, table)


def artifact(key):
    return (HERE/f"edition_market_{key}.csv").read_text(encoding="utf8")


class MarketEditions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = build()
        cls.markets,cls.games = rollup(cls.rows)

    def test_published_records(self):
        for key,rows in (("pairs",self.rows),("markets",self.markets),("games",self.games)):
            self.assertEqual(table(rows),artifact(key))
            self.assertTrue(all(r["replay"]=="BLOCKED" for r in rows))
        original = {(r["game_id"],r["market"]):r for r in
                    records(local(HERE/"selected_market_provenance.csv",BASE))}
        sources = {(r["capture_utc"],r["response_sha256"]):r for r in load("sources")}
        self.assertEqual(len(sources),39)
        self.assertEqual(len(original),654)
        sides = {(r["capture_utc"],r["response_sha256"],r["book_event_id"],r["market_id"],r["side"]):r
                 for r in load("sides")}
        self.assertEqual(len(sides),1584)
        for row in self.rows:
            stamp,h = row["capture_utc"],row["response_sha256"]
            receipt = sources[stamp,h]
            self.assertLess(raw.utc(stamp),datetime.fromisoformat(row["cutoff_utc"]))
            for f in ("request_utc","retrieved_utc","original_url","replay_url"):
                self.assertEqual(row[f],receipt[f])
            if row["edition"]=="selected":
                prev = original.pop((row["game_id"],row["market"]))
                self.assertEqual({k:row[k] for k in prev},prev)
            else:
                self.assertLess(stamp,row["selected_utc"])
            for label,pre in (("side",""),("other","other_")):
                s = sides.pop((stamp,h,row["event_id"],row["market_id"],row[label]))
                for field in ("price_id","outcome_id","handicap","american"):
                    self.assertEqual(row[pre+field],s[field])
                for field in ("game_id","away","home","book_start_ms","event_modified_ms"):
                    self.assertEqual(row[field],s[field])
        self.assertFalse(original or sides)

    def test_capture_level_intersection(self):
        matched = {(r["game_id"],r["capture_utc"],r["response_sha256"],r["book_event_id"],r["market_id"])
                   for r in load("totals") if r["timing_pass"]=="1"}
        exact = {(r["game_id"],r["capture_utc"],r["response_sha256"],r["event_id"],r["market_id"])
                 for r in self.rows if r["price_candidate"]=="1"}
        self.assertEqual(matched,exact)
        self.assertEqual((len(exact),len({k[0] for k in exact})),(20,12))
        common = {r["game_id"] for r in self.markets if r["same_capture_both"]}
        naive = {r["game_id"] for r in self.markets if r["price_candidate_captures"] and
                 r["structural_candidate_captures"]}
        self.assertEqual(len(common),6)
        self.assertEqual(naive-common,{"2024020009"})
        rows = [r for r in self.rows if r["game_id"]=="2024020009" and r["market"]=="OU"]
        self.assertEqual([(r["structural_candidate"],r["price_candidate"]) for r in rows],
                         [("0","1"),("1","0"),("1","0")])
        self.assertEqual({(float(r["forecast_line"]),float(r["price_track_line"])) for r in rows},{(6.5,6.)})

    def test_unique_markets_and_complete_boards(self):
        games = defaultdict(set)
        for r in self.rows:
            if r["structural_candidate"]=="1":
                games[r["game_id"],r["response_sha256"],r["capture_utc"],r["event_id"]].add(r["market"])
        pairs = {(key[0],market) for key,group in games.items() for market in group}
        self.assertEqual(Counter(m for _,m in pairs),{"ML":175,"PL":106,"OU":79})
        self.assertEqual(len({gid for gid,_ in pairs}),189)
        together = {key[0] for key,group in games.items() if group=={"ML","PL","OU"}}
        self.assertEqual(together,{r["game_id"] for r in self.games if r["structural_candidate_all_three_utc"]})
        self.assertEqual(len(together),40)
        new = {(r["game_id"],r["market"]) for r in self.markets if
               r["structural_candidate_captures"] and not r["structural_candidate_selected"]}
        self.assertEqual(new,{("2024020008","OU"),("2024020010","PL"),("2024020017","PL")})

    def test_comparison_rejects_false_matches(self):
        row = self.rows[0]
        self.assertEqual(compare(row,dict(row,price_id="new")),("PRICE_ID_CHANGED","SAME_TERMS"))
        self.assertEqual(compare(row,dict(row,event_id="new")),("EVENT_CHANGED","SAME_TERMS"))
        with self.assertRaises(AssertionError):
            compare(row,dict(row,american="-99999"))
        with self.assertRaises(AssertionError):
            rollup(self.rows[:-1])
        self.assertEqual(Counter((r["id_comparison"],r["term_comparison"]) for r in self.rows
                                 if r["edition"]!="selected" and r["term_comparison"]=="SAME_TERMS"),
                         {("SAME_IDS","SAME_TERMS"):43,("PRICE_ID_CHANGED","SAME_TERMS"):9,
                          ("EVENT_CHANGED","SAME_TERMS"):2})
