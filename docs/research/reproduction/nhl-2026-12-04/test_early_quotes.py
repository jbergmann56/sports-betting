"""Boundary and independent count checks for lead-time research."""
import unittest
from datetime import datetime as dt

import early_quotes as q
import early_quotes_linkage as e

SUMMARY = "b8d11f3164d6bbc1d3b225964bc90b98d319eeafee27b766cc0fb36d5ae6f521"
DATES = "a998a916fed6f03d39ebb6448f6c6533041638bd2507422231254cb0ce29859b"
LEADS = "9c03d6d7873326c341e3443497cdf3035fb0b2b3915f580ca49bf468668c220f"


def read(name,pin):
    return q.records(q.local(q.HERE/("early_quotes_"+name+".csv"),pin))


class HistoricalQuotes(unittest.TestCase):
    def test_exact_horizon(self):
        self.assertTrue(q.inside(21600,6))
        self.assertFalse(q.inside(21601,6))
        self.assertFalse(q.inside(0,None))
        self.assertFalse(q.inside(-60,12))

    def test_same_response(self):
        a = dict(game_id="1",capture_utc="t",first_seconds=380,response_sha256="a")
        b = a|dict(game_id="2")
        self.assertTrue(q.slate_matches({"1","2"},[a,b],6))
        for other in [a,b|dict(response_sha256="b"),b|dict(capture_utc="v"),b|dict(first_seconds=-1)]:
            self.assertFalse(q.slate_matches({"1","2"},[a,other],6))

    def test_no_history_gate(self):
        r = dict(away_abbr="A",home_abbr="H",date="2024-10-08",season_label="2024-25")
        s = {"2024020005":r,"2024020002":r|dict(game_id="2024020002",date="2024-10-05",start_time_utc="2024-10-05T17:00:00Z",
                                                    away_abbr="B",home_abbr="C")}
        cap = dt.fromisoformat("2024-08-03T14:04:17Z")
        end = dt.fromisoformat("2024-04-19T04:59:00Z")
        args = ("2024020005",cap,s,"previous_season",end)
        self.assertEqual(q.history(*args),"2024020002")
        with self.assertRaises(ValueError):
            q.history("2024020005",end,s,"previous_season",cap)
        with self.assertRaises(ValueError):
            q.history("2024020005",cap,s,"current_season_pregame",end)
        s["2024020002"]["away_abbr"]="A"
        with self.assertRaises(ValueError):
            q.history(*args)

    def test_matching_prices_require_both_sides_and_line(self):
        v = dict(total=6,over=-122,under=102)
        a,b = dict(side="O",american="-122",handicap="6"),dict(side="U",american="+102",handicap="6.0")
        self.assertEqual(q.book_status(v,"OU",a,b),q.ep.EXACT)
        self.assertEqual(q.book_status(v,"OU",a,b|{"american":"+103"}),"LINE_ONLY")
        self.assertEqual(q.book_status(v|{"total":6.5},"OU",a,b),"DIFFERENT_LINE")
        self.assertEqual(q.book_status(v,"PL",a,b),"NO_ARCHIVED_TRACK")
        self.assertEqual(q.book_status(None,"OU",a,b),"NO_ARCHIVED_TRACK")
        with self.assertRaises(AssertionError):
            q.book_status(v,"OU",b,a)

    def test_reject_split_pair(self):
        a = dict(side="H",capture_utc="t",book_event_id="v",response_sha256="s",market_id="m")
        b = a|{"side":"A"}
        self.assertEqual(q.paired([b,a],"ML"),(a,b))
        for k in a:
            with self.assertRaises(AssertionError):
                q.paired([a,b|{k:"x"}],"ML")

    def test_reproduce_counts_by_game(self):
        rows = read("boards",e.BOARDS)
        self.assertEqual(len(rows),272)
        self.assertEqual({(r["forecast_issuance"],r["replay"]) for r in rows},{("UNVERIFIED","BLOCKED")})
        self.assertEqual(sum(int(r["common_clock"]) for r in rows),219)
        for summary in read("summary",SUMMARY):
            limit = summary["max_hours"]
            maximum = int(limit)*3600 if limit!="any" else float("inf")
            subset = [r for r in rows if summary["season"] in ("all",r["season"]) and
                      0<(dt.fromisoformat(r["scheduled_utc"])-q.utc(r["capture_utc"])).total_seconds()<=maximum]
            for label in ("selected","any"):
                part = [r for r in subset if label=="any" or r["edition"]==label]
                for field,key in [("games",None),("clock_games","common_clock"),("price_games","price_candidate")]:
                    ids = {r["game_id"] for r in part if key is None or r[key] not in ("0","")}
                    self.assertEqual(len(ids),int(summary[label+"_"+field]))

    def test_single_slate_vs_selected(self):
        summaries = read("summary",SUMMARY)
        for row in summaries:
            dates = [r for r in read("dates",DATES) if r["max_hours"]==row["max_hours"]
                     and row["season"] in ("all",r["season"])]
            for k in ("single_dates","single_games","single_clock_dates","single_clock_games","single_responses"):
                self.assertEqual(sum(int(r[k]) for r in dates),int(row[k]))
        self.assertEqual((summaries[-1]["single_dates"],summaries[-1]["single_responses"]),("30","44"))

    def test_reported_starts(self):
        audit = read("leads",LEADS)
        self.assertEqual(len(audit),272)
        for k,v in [("reported",518),("scheduled",38),("book",458)]:
            self.assertEqual(min(int(r[k]) for r in audit),v)
        self.assertTrue(all((int(r["first_scheduled"])>0)==(int(r["first_reported"])>0) for r in audit))

    def test_updated_linkage(self):
        rows = e.combine(read("boards",e.BOARDS),read("markets",e.MARKETS))
        info,groups = e.memberships(rows)
        self.assertEqual((info[0]["cross_week"],info[0]["linked_groups"]),(7,24))
        self.assertEqual(sum(r["games"] for r in groups),218)
        rows[-1]["game_id"]=rows[0]["game_id"]
        with self.assertRaises(AssertionError):
            e.memberships(rows)
